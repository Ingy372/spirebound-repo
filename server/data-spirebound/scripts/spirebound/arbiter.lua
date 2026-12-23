-- The Arbiter, game side (rules: lib/spirebound/arbiter.lua; design: docs/superpowers/specs/2026-11-29-arbiter-design.md).
-- The ledger tick, PvP and death records, the director that carries out the helper's orders, "Noticed", !pvp, /arbiter.

local A = SpireArbiter

local function now()
	return os.time()
end

local function isStaff(p)
	return p:getGroup():getAccess()
end

local function day(t)
	return math.floor(t / 86400)
end

local function scope(p)
	return p:kv():scoped("spirebound-arbiter")
end

-- !pvp opt-out ---------------------------------------------------------------------------------------------------
function SpirePvP.optedOut(p)
	return scope(p):get("optedOut") == true
end

-- CR5 exploit review: "!pvp safe" worked mid-fight, so an opted-in fighter could strike first and switch protection on
-- before anyone hit back. Pure: why switching to safe is refused now, or nil. f = { inFight, pzLocked, skulled }
function SpirePvP.safeRefusal(f)
	if f.skulled then
		return "Not while you carry a skull. Let it fade first."
	end
	if f.inFight or f.pzLocked then
		return "Not in the middle of a fight. Wait until the fight is over."
	end
	return nil
end

local pvpCmd = TalkAction("!pvp")
function pvpCmd.onSay(player, words, param)
	param = (param or ""):lower():gsub("^%s+", ""):gsub("%s+$", "")
	local prot = SpirePvP.protectedBelow()
	local s = scope(player)
	local opted = s:get("optedOut") == true
	local lock = (s:get("optLock") or 0) - now()
	if param == "" then
		local lines
		if player:getLevel() >= prot then
			lines = string.format("You are level %d. Protection ends at level %d, so other players can fight you outside town.", player:getLevel(), prot)
		elseif opted then
			lines = string.format("You chose to fight: other players can attack you and you can attack them, although you are below level %d. Say !pvp safe to be protected again.", prot)
		else
			lines = string.format("You are protected: below level %d nobody can attack you and you can't attack anyone. From level %d you may say !pvp fight to give that up.", prot, A.OPT_OUT_LEVEL)
		end
		if lock > 0 then
			lines = lines .. string.format(" (You can change this again in %s.)", SpireWords.count(math.ceil(lock / 3600), "hour", "hours"))
		end
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, lines)
		return false
	end
	if param ~= "fight" and param ~= "safe" then
		player:sendCancelMessage("Say !pvp, !pvp fight or !pvp safe.")
		return false
	end
	if player:getLevel() >= prot then
		player:sendCancelMessage("You are past the protected levels already.")
		return false
	end
	if lock > 0 then
		player:sendCancelMessage(string.format("You changed this recently. Try again in %s.", SpireWords.count(math.ceil(lock / 3600), "hour", "hours")))
		return false
	end
	if param == "fight" then
		if player:getLevel() < A.OPT_OUT_LEVEL then
			player:sendCancelMessage("You can choose to fight from level " .. A.OPT_OUT_LEVEL .. ".")
			return false
		end
		if opted then
			player:sendCancelMessage("You already chose to fight.")
			return false
		end
		s:set("optedOut", true)
		s:set("optLock", now() + A.OPT_LOCK)
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "You chose to fight. Other players can now attack you outside town, and you them. This holds for at least 24 hours.")
	else
		if not opted then
			player:sendCancelMessage("You are already protected.")
			return false
		end
		local refusal = SpirePvP.safeRefusal({ inFight = player:getCondition(CONDITION_INFIGHT) ~= nil, pzLocked = player:isPzLocked(),
			skulled = SpirePvP.isSkulled and SpirePvP.isSkulled(player:getSkull()) or false })
		if refusal then
			player:sendCancelMessage(refusal)
			return false
		end
		s:remove("optedOut")
		s:set("optLock", now() + A.OPT_LOCK)
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format("You are protected again until level %d. This holds for at least 24 hours.", prot))
	end
	return false
end
pvpCmd:separator(" ")
pvpCmd:groupType("normal")
pvpCmd:register()

-- Ground events (the director runs them) ---------------------------------------------------------------------
-- Version 2: several may run at once in the 31+ band (A.runs); A.running is the first (the one the shared event
-- state, SpireEvents.active, describes). Each run keeps its own monsters and its scorecard.
A.runs = A.runs or {}

local function walkable(pos)
	local t = Tile(pos)
	return t and t:isWalkable(false, false, false, false, true) and not t:getTopCreature() and not t:hasFlag(TILESTATE_PROTECTIONZONE)
end
A.walkable = walkable

local function spotPos(s)
	return Position(s.x, s.y, s.z)
end

-- The ground's hardest group: a spot on a "deep" loop if it has one, else its last spot
local function deepSpot(g)
	local deep
	for _, s in ipairs(g.spots or {}) do
		if (g.starts or {})[s.loop] == "deep" then
			deep = s
		end
	end
	return deep or (g.spots or {})[#(g.spots or {})]
end
A.deepSpot = deepSpot

local function spawnGroup(group, pos, copies, list)
	for _ = 1, copies do
		for _, e in ipairs(group or {}) do
			for _ = 1, e[2] do
				local m = Game.createMonster(e[1], pos, true, false)
				if m then
					table.insert(list, m:getId())
				end
			end
		end
	end
end
A.spawnGroup = spawnGroup

local function clearSpawned(list)
	for _, id in ipairs(list or {}) do
		local c = Creature(id)
		if c then
			c:remove()
		end
	end
end

local function climbers()
	local out = {}
	for _, p in ipairs(Game.getPlayers()) do
		if A.counts(p:getName(), isStaff(p)) then
			table.insert(out, p)
		end
	end
	return out
end
A.climbers = climbers

local lineN = 0

-- Start an event from the catalogue at a ground (or a floor for fishing). Returns the running record.
function A.startEvent(kind, gid, text, source, orderId)
	local c = A.CATALOGUE[kind]
	local g = gid and A.ground(gid)
	local floor = g and A.floorOf(g.id) or 1
	local title = g and g.title or ("Floor " .. floor)
	lineN = lineN + 1
	local line = A.cleanText(text) or A.line(kind, kind == "fishing" and floor or title, lineN + math.random(0, 2))
	local t = now()
	local minutes = A.FAST_MINUTES or c.minutes
	local run = { kind = kind, level = c.level, ground = gid, at = t, untilTime = t + minutes * 60, players = {}, stay = {}, kills = 0,
		deaths = 0, source = source or "arbiter", spawned = {} }
	-- scorecard: who could have come (online climbers whose level suits the ground; everyone for floor-wide events)
	local eligible = 0
	for _, p in ipairs(climbers()) do
		if not g or A.suits(g, { p:getLevel() }) > 0 then
			eligible = eligible + 1
		end
	end
	run.eligible = eligible
	local primary = #A.runs == 0
	table.insert(A.runs, run)
	A.running = A.runs[1]
	if primary then
		-- the shared event state, so the loot bonus, fishing luck and login line work as for the old timer's events
		local row
		for _, k in ipairs(SpireEvents.KINDS) do
			if k.id == kind then
				row = k
			end
		end
		SpireEvents.active = { kind = row or { id = kind, name = c.title }, floor = floor, ground = gid, untilTime = run.untilTime }
	end
	if kind == "frenzy" and g then
		for _, s in ipairs(g.spots or {}) do
			if #run.spawned < 30 then
				spawnGroup(s.group, spotPos(s), 1, run.spawned)
			end
		end
	elseif kind == "incursion" and g then
		local d = deepSpot(g)
		local spots = g.spots or {}
		for _ = 1, math.min(4, #spots) do
			spawnGroup(d.group, spotPos(spots[math.random(#spots)]), 1, run.spawned)
		end
	elseif kind == "champion" and g then
		local d = deepSpot(g)
		local m = d and Game.createMonster(d.group[1][1], spotPos(d), true, false)
		if m then
			table.insert(run.spawned, m:getId())
			m:setMaxHealth(m:getMaxHealth() * 6)
			m:addHealth(m:getMaxHealth())
			m:say("I am the Wandering Champion! Who dares?", TALKTYPE_MONSTER_YELL)
			run.champion = m:getId()
		end
	end
	Game.broadcastMessage(line, MESSAGE_EVENT_ADVANCE)
	run.text = line
	run.id = A.eventStarted(kind, c.level, gid or ("floor" .. floor), run.source, orderId, line, t)
	logger.info("[Spirebound] Arbiter event {} at {} ({})", kind, gid or ("floor " .. floor), run.source)
	return run
end

-- End a run (default: the first). Its scorecard is worked out and saved.
function A.endEvent(run)
	run = run or A.running
	if not run then
		return
	end
	local c = A.CATALOGUE[run.kind]
	local result = "ended"
	if run.champion then
		result = Creature(run.champion) and "champion escaped" or "champion slain"
	end
	clearSpawned(run.spawned)
	local n = 0
	for _ in pairs(run.players) do
		n = n + 1
	end
	A.eventEnded(run.id, n, run.kills, run.deaths, result, now())
	local sc = A.scorecard({ eligible = run.eligible, came = n, stayMinutes = run.stay, deaths = run.deaths, kills = run.kills })
	A.saveScorecard(run.id, sc)
	run.scorecard = sc
	logger.info("[Spirebound] Arbiter scorecard {} at {}: {} of {} came, stayed {} min, {} kills, {} deaths, score {}", run.kind,
		run.ground or "floor", sc.came, sc.eligible, math.floor(sc.stay + 0.5), sc.kills, sc.deaths, sc.score)
	Game.broadcastMessage(string.format("%s%s has ended.", c.title, run.ground and (" " .. SpireWords.at(A.ground(run.ground).title)) or ""), MESSAGE_EVENT_ADVANCE)
	local wasPrimary = A.runs[1] == run
	for i, r in ipairs(A.runs) do
		if r == run then
			table.remove(A.runs, i)
			break
		end
	end
	A.running = A.runs[1]
	if wasPrimary then
		SpireEvents.active = nil
	end
	return sc
end

-- The director: carry out an order (the helper's or the instinct layer's), if the limits allow -------------------
local function onlineCount()
	return #climbers()
end
A.onlineCount = onlineCount

function A.directorState(level, online)
	local grounds = {}
	for _, r in ipairs(A.runs) do
		if r.ground then
			grounds[r.ground] = true
		end
	end
	local timer = SpireEvents.active ~= nil and #A.runs == 0 and os.time() < (SpireEvents.active.untilTime or 0)
	return {
		now = now(),
		online = online,
		history = A.history,
		running = #A.runs + (timer and 1 or 0),
		runningGrounds = grounds,
		band = A.band(online),
		groundOk = function(gid)
			return A.groundAllowed(A.ground(gid), level)
		end,
	}
end

function A.handleOrder(o)
	if A.paused() then
		return false, "the Arbiter is paused"
	end
	local c = A.CATALOGUE[o.kind]
	local ok, why = A.check(o, A.directorState(c and c.level or 2, o.forceOnline or onlineCount()))
	if ok then
		A.startEvent(o.kind, c.ground and o.ground or nil, o.text, o.source or "arbiter", o.id)
	end
	return ok, why
end

local function pollOrders()
	local q = db.storeQuery("SELECT `id`, `kind`, `place`, `text`, `approved` FROM `arbiter_orders` WHERE `status` = 'new' ORDER BY `id` LIMIT 5")
	if not q then
		return
	end
	local orders = {}
	repeat
		table.insert(orders, { id = Result.getNumber(q, "id"), kind = Result.getString(q, "kind"), ground = Result.getString(q, "place"),
			text = Result.getString(q, "text"), approved = Result.getNumber(q, "approved") == 1 })
	until not Result.next(q)
	Result.free(q)
	for _, o in ipairs(orders) do
		if o.ground == "" then
			o.ground = nil
		end
		local ok, why = A.handleOrder(o)
		db.query(string.format("UPDATE `arbiter_orders` SET `status` = %s, `handled` = %d, `why` = %s WHERE `id` = %d",
			db.escapeString(ok and "done" or "refused"), now(), db.escapeString(why or ""), o.id))
		if ok then
			A.setState("last_ai_order", now())
		else
			logger.info("[Spirebound] Arbiter order {} ({}) refused: {}", o.id, o.kind, why or "?")
		end
	end
end

A.pollOrders = pollOrders

local orders = GlobalEvent("SpireArbiterOrders")
function orders.onThink(interval)
	pollOrders()
	-- who is online, as the game sees it, for the helper (AI2j2 C8: the engine's players_online table stayed empty on a
	-- test server with five climbers in, so the helper thought nobody was there and never asked the AI)
	local lv = {}
	for _, p in ipairs(climbers()) do
		lv[#lv + 1] = p:getLevel()
	end
	A.setState("online_now", now() .. ":" .. table.concat(lv, ","))
	for i = #A.runs, 1, -1 do
		local run = A.runs[i]
		if run and now() >= run.untilTime then
			A.endEvent(run)
		end
	end
	return true
end
orders:interval(A.ORDERS * 1000)
orders:register()

-- Noticed --------------------------------------------------------------------------------------------------------
local NOTICED_LINES = {
	"The ledger notes a climber far from all others. Something has noticed you too.",
	"Far from the crowd, you are not unseen. The Arbiter sends you something rare.",
	"Recorded: one climber, alone, deep in the wilds. A rare thing stirs nearby.",
}

local function nearTile(pos, dist)
	for _ = 1, 24 do
		local a = math.random() * 2 * math.pi
		local p = Position(pos.x + math.floor(math.cos(a) * dist + 0.5), pos.y + math.floor(math.sin(a) * dist + 0.5), pos.z)
		if walkable(p) then
			return p
		end
	end
end

-- Try to notice this player (the chance roll is done by the caller). Returns the monster or nil, why.
function A.notice(p)
	local r = A.noticedRoamer(SpireRoamers.list(), p:getLevel())
	if not r then
		return nil, "no roamer fits level " .. p:getLevel()
	end
	local pos = nearTile(p:getPosition(), A.NOTICED.near)
	if not pos then
		return nil, "no free tile nearby"
	end
	local m, why = SpireRoamers.spawn(r.id, nil, pos)
	if not m then
		return nil, why
	end
	local t = now()
	scope(p):set("noticedDay", day(t))
	local h = A.hourOf(t)
	A.noticedHour[h] = (A.noticedHour[h] or 0) + 1
	p:sendTextMessage(MESSAGE_EVENT_ADVANCE, NOTICED_LINES[math.random(#NOTICED_LINES)])
	A.eventStarted("noticed", 1, A.placeOf(p:getPosition()), "local", 0, r.name .. " for a level " .. p:getLevel(), t)
	logger.info("[Spirebound] Arbiter noticed {} (level {}): {}", p:getName(), p:getLevel(), r.name)
	return m
end

local function noticedChance()
	return A.clampChance(A.state("noticed_chance"))
end

-- The ledger tick ------------------------------------------------------------------------------------------------
local lastFlush, lastPrune = 0, 0

local function tick()
	local t = now()
	local hour = A.hourOf(t)
	local players = {}
	for _, p in ipairs(Game.getPlayers()) do
		if A.counts(p:getName(), isStaff(p)) then
			table.insert(players, p)
		end
	end
	local o = A.online[hour] or { peak = 0, minutes = 0 }
	A.online[hour] = o
	o.peak = math.max(o.peak, #players)
	o.minutes = o.minutes + #players
	local chance = nil
	for _, p in ipairs(players) do
		local pos = p:getPosition()
		local place = A.placeOf(pos)
		A.notePresence(hour, place, p:getGuid())
		for _, run in ipairs(A.runs) do
			if run.ground and place == run.ground then
				run.players[p:getGuid()] = true
				run.stay[p:getGuid()] = (run.stay[p:getGuid()] or 0) + 1
			end
		end
		-- alone? (no other player within NOTICED.alone tiles, any level of the map)
		local alone = true
		for _, q in ipairs(players) do
			if q ~= p then
				local qp = q:getPosition()
				if math.max(math.abs(qp.x - pos.x), math.abs(qp.y - pos.y)) < A.NOTICED.alone then
					alone = false
					break
				end
			end
		end
		local guid = p:getGuid()
		if alone then
			A.alone[guid] = A.alone[guid] or t
		else
			A.alone[guid] = nil
		end
		local g = A.groundAt(pos) and A.ground(A.groundAt(pos))
		local info = { level = p:getLevel(), zone = SpirePvP.zoneAt(pos), guarded = g and g.guarded or false, aloneSince = A.alone[guid],
			lastFight = A.fought[guid], lastNoticedDay = scope(p):get("noticedDay") }
		if (A.noticedHour[hour] or 0) < A.LEVELS[1].perHour and A.noticedEligible(info, t, day(t)) then
			chance = chance or noticedChance()
			if math.random() < chance then
				local _, why = A.notice(p)
				if why then
					logger.info("[Spirebound] Arbiter could not notice {}: {}", p:getName(), why)
				end
			end
		end
	end
	if t - lastFlush >= A.FLUSH then
		lastFlush = t
		A.flush(t)
	end
	if t - lastPrune >= 86400 then
		lastPrune = t
		A.prune(t)
	end
end

local ledger = GlobalEvent("SpireArbiterLedger")
function ledger.onThink(interval)
	local ok, err = pcall(tick)
	if not ok then
		logger.error("[Spirebound] Arbiter ledger tick failed: {}", tostring(err))
	end
	return true
end
ledger:interval(A.TICK * 1000)
ledger:register()

local startup = GlobalEvent("SpireArbiterStartup")
function startup.onStartup()
	A.createTables()
	A.loadHistory(now())
	lastFlush, lastPrune = now(), 0
	return true
end
startup:register()

local shutdown = GlobalEvent("SpireArbiterShutdown")
function shutdown.onShutdown()
	A.flush(now() + 3600) -- write everything (pretend the hour is over so nothing is held back)
	return true
end
shutdown:register()

-- Kills, deaths, PvP ---------------------------------------------------------------------------------------------
SpireKills.on("arbiter", function(player, target)
	local t = now()
	local place = A.placeOf(target:getPosition())
	A.noteKill(A.hourOf(t), place)
	A.fought[player:getGuid()] = t
	for _, run in ipairs(A.runs) do
		if run.ground and place == run.ground then
			run.kills = run.kills + 1
		end
	end
end)

local death = CreatureEvent("SpireArbiterDeath")
function death.onDeath(player, corpse, killer, mostDamageKiller, unjustified, mostDamageUnjustified)
	local t = now()
	local pos = player:getPosition()
	local place = A.placeOf(pos)
	for _, run in ipairs(A.runs) do
		if run.ground and place == run.ground then
			run.deaths = run.deaths + 1
		end
	end
	local k = killer and (killer:getPlayer() or (killer:getMaster() and killer:getMaster():getPlayer()))
	if k and k ~= player then
		A.recordPvp(k, player, SpirePvP.zoneAt(pos), unjustified == true, t)
	else
		A.noteDeath(A.hourOf(t), place)
	end
	return true
end
death:register()

local login = CreatureEvent("SpireArbiterLogin")
function login.onLogin(player)
	player:registerEvent("SpireArbiterDeath")
	return true
end
login:register()

-- GM: /arbiter | /arbiter watch | /arbiter notice <name> | /arbiter order <kind> [ground] | /arbiter end
local gm = TalkAction("/arbiter")
function gm.onSay(player, words, param)
	param = (param or ""):gsub("^%s+", ""):gsub("%s+$", "")
	local cmd, rest = param:match("^(%S*)%s*(.*)$")
	if cmd == "" then
		local seen = tonumber(A.state("helper_seen") or "0") or 0
		local lines = {
			"The Arbiter",
			string.format("In charge of world events: %s (AI layer %s, helper last seen %s)", A.paused() and "PAUSED" or (A.inCharge() and "yes" or "no (old timer runs)"),
				A.aiLive() and "live" or ("off, rule-based: " .. (A.state("mode") or "no helper")), seen > 0 and (math.floor((now() - seen) / 60) .. " min ago") or "never"),
			string.format("Protected below level %d. Noticed chance %.0f%% a minute.", SpirePvP.protectedBelow(), noticedChance() * 100),
			A.running and string.format("Running: %s at %s, %d min left", A.running.kind, A.running.ground or "-", math.floor((A.running.untilTime - now()) / 60)) or "Running: nothing",
			"Last events:",
		}
		for i = math.max(1, #A.history - 4), #A.history do
			local h = A.history[i]
			table.insert(lines, string.format("  %s level %d, %d min ago", h.kind, h.level, math.floor((now() - h.at) / 60)))
		end
		player:showTextDialog(2821, table.concat(lines, "\n"))
		return false
	end
	if cmd == "watch" then
		local players, guilds = A.predators(A.recentPreying(now()), now())
		local lines = { "Preying on new players (last 24 hours)" }
		for name, n in pairs(players) do
			table.insert(lines, string.format("  player %s: %d kills", name, n))
		end
		for g, n in pairs(guilds) do
			table.insert(lines, string.format("  guild %s: %d kills", g, n))
		end
		if #lines == 1 then
			table.insert(lines, "  nobody")
		end
		player:showTextDialog(2821, table.concat(lines, "\n"))
		return false
	end
	if cmd == "notice" then
		local target = Player(rest ~= "" and rest or player:getName())
		if not target then
			player:sendCancelMessage("No such player online.")
			return false
		end
		local m, why = A.notice(target)
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, m and ("Noticed: " .. m:getName()) or ("Not noticed: " .. tostring(why)))
		return false
	end
	if cmd == "order" then
		local kind, gid = rest:match("^(%S+)%s*(%S*)$")
		db.query(string.format("INSERT INTO `arbiter_orders` (`created`, `kind`, `place`, `reason`) VALUES (%d, %s, %s, 'GM test')",
			now(), db.escapeString(kind or ""), db.escapeString(gid or "")))
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Order queued; the director looks every 30 seconds.")
		return false
	end
	if cmd == "end" then
		for i = #A.runs, 1, -1 do
			A.endEvent(A.runs[i])
		end
		return false
	end
	local extra = A.gmCommands and A.gmCommands[cmd]
	if extra then
		extra(player, rest)
		return false
	end
	player:sendCancelMessage("Usage: /arbiter [watch | notice <name> | order <kind> <ground> | end | why | undo | pause | resume | brain on|off | trust | dial <name> <v> | favour <ground> <v>]")
	return false
end
gm:separator(" ")
gm:groupType("god")
gm:register()
