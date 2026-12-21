-- The Arbiter, version 2, game side of step 2 (roadmap AI2e; rules: lib/spirebound/arbiter_dials.lua).
-- The favour on ignored grounds (bonus experience and loot, shown when you enter and in the floor label), the other
-- dials and their daily moves, the boosted creature of the day picked from what is under-hunted (Q127), the Spire's
-- mood word, and Jay's controls: /arbiter why | undo | pause | resume | brain on|off | trust | dial | favour.

local A = SpireArbiter

local function now()
	return os.time()
end

-- Favour bonus: experience (through the shared experience hooks) and an extra loot roll, on monsters killed inside a
-- ground the Arbiter favours
A.favourPaid = A.favourPaid or {} -- guid -> { kills, extra } (read by the played test)

SpireHooks.xp("arbiter", function(player, target, exp, rawExp)
	if not target or A.paused() then
		return exp
	end
	local gid = A.groundAt(target:getPosition())
	local f = gid and A.favourOf(gid) or 0
	if f <= 0 then
		return exp
	end
	local more = A.withFavour(exp, f)
	local rec = A.favourPaid[player:getGuid()] or { kills = 0, extra = 0, ground = gid, percent = 0 }
	rec.kills, rec.extra, rec.ground, rec.percent = rec.kills + 1, rec.extra + (more - exp), gid, f
	A.favourPaid[player:getGuid()] = rec
	return more
end)

local loot = EventCallback("SpireArbiterFavourLoot")
function loot.monsterOnDropLoot(monster, corpse)
	if A.paused() then
		return
	end
	local owner = Player(corpse:getCorpseOwner())
	local gid = owner and A.groundAt(monster:getPosition())
	local f = gid and A.favourOf(gid) or 0
	local mType = monster:getType()
	if f > 0 and mType then
		corpse:addLoot(mType:generateLootRoll({ factor = f / 100, gut = false }, {}, owner))
	end
end
loot:register()

-- The favour's daily growth (every minute on fast test servers): ignored grounds that suit someone seen that day
local function suitedLevels(t)
	local levels = {}
	local q = db.storeQuery("SELECT `level` FROM `arbiter_players` WHERE `last_seen` >= " .. (t - 86400))
	if q then
		repeat
			table.insert(levels, Result.getNumber(q, "level"))
		until not Result.next(q)
		Result.free(q)
	end
	for _, p in ipairs(A.climbers()) do
		table.insert(levels, p:getLevel())
	end
	return levels
end

function A.growFavour(t, occupied)
	if A.paused() then
		return 0
	end
	local minutes = {}
	local window = A.FAST_MINUTES and 180 or 86400
	local q = db.storeQuery("SELECT `ground`, SUM(`player_minutes`) AS `m` FROM `arbiter_ground_hours` WHERE `hour` >= " .. A.hourOf(t - window) .. " GROUP BY `ground`")
	if q then
		repeat
			minutes[Result.getString(q, "ground")] = Result.getNumber(q, "m")
		until not Result.next(q)
		Result.free(q)
	end
	-- what this minute's presence adds (the ledger writes to the database every 5 minutes)
	for key, h in pairs(A.hours) do
		local hour, place = key:match("^(%d+)|(.+)$")
		if tonumber(hour) >= A.hourOf(t - window) then
			minutes[place] = (minutes[place] or 0) + h.pm
		end
	end
	local levels = suitedLevels(t)
	local grew = 0
	for _, g in ipairs(SpireWilds.grounds) do
		if A.floorOf(g.id) == 1 and not (occupied or {})[g.id] then
			local before = A.favourOf(g.id)
			local suited = A.suits(g, levels) > 0
			local after = A.favourGrow(before, minutes[g.id] or 0, suited)
			if after ~= before then
				local why = string.format("%s was ignored (%d player-minutes) by climbers it suits", g.title, minutes[g.id] or 0)
				A.writeDial("favour:" .. g.id, after, A.day(t), why)
				A.recordMove("favour", g.id, before, after, why)
				grew = grew + 1
			end
		end
	end
	return grew
end

-- every minute: drain the favour where climbers hunt, tell those who walk into a favoured ground, keep the floor
-- label's mood and favour up to date
A.lastPlace = A.lastPlace or {}
A.labelSent = A.labelSent or {}

local function label(p, gid)
	local f = gid and A.favourOf(gid) or 0
	local msg = { t = "arbiter", mood = A.mood(), favour = math.floor(f + 0.5) }
	local key = msg.mood .. "|" .. msg.favour
	if A.labelSent[p:getId()] ~= key then
		A.labelSent[p:getId()] = key
		SpireClient.send(p, msg)
	end
end
A.sendLabel = label

local minute = GlobalEvent("SpireArbiterFavour")
function minute.onThink(interval)
	local ok, err = pcall(function()
		local t = now()
		local used = {}
		for _, p in ipairs(A.climbers()) do
			local gid = A.groundAt(p:getPosition())
			if gid then
				used[gid] = (used[gid] or 0) + 1
			end
			local last = A.lastPlace[p:getGuid()]
			if gid and gid ~= last then
				local f = A.favourOf(gid)
				if f >= 1 and not A.paused() then
					p:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format("The Arbiter's favour rests on %s: +%d%% experience and loot while it lasts. It fades as climbers return.",
						A.ground(gid).title, math.floor(f + 0.5)))
					logger.info("[Spirebound] Arbiter favour shown to {} at {} (+{}%)", p:getName(), gid, math.floor(f + 0.5))
				end
			end
			A.lastPlace[p:getGuid()] = gid
			label(p, gid)
		end
		if not A.paused() then
			for gid, n in pairs(used) do
				local before = A.favourOf(gid)
				if before > 0 then
					local after = A.favourDrain(before, n)
					A.writeDial("favour:" .. gid, after, A.day(t), "used by climbers")
				end
			end
		end
		if A.FAST_MINUTES then
			A.growFavour(t, used) -- fast test servers: a day of growth every minute, only where nobody stands
		end
	end)
	if not ok then
		logger.error("[Spirebound] Arbiter favour tick failed: {}", tostring(err))
	end
	return true
end
minute:interval(60 * 1000)
minute:register()

-- The daily turn: the favour grows, the dials take their one step, the boosted creature is chosen
local function homes()
	local home = {}
	for _, g in ipairs(SpireWilds.grounds) do
		for _, s in ipairs(g.spots or {}) do
			for _, e in ipairs(s.group or {}) do
				home[e[1]] = home[e[1]] or g.id
			end
		end
	end
	-- (AI2i2, 2026-12-21) a candidate that no spot lists had no home: the Ruin Sentinel stands in the Old Quarry's and the
	-- Fallen Bastion's built ruins, placed with their design and not a spot, so its ground always read as 0 minutes hunted
	-- and it won every day it was allowed to (every other day). Its home is the ground where most of its kind stand now.
	for _, name in ipairs(SpireBoost.candidates) do
		if not home[name] then
			local best, bestN = nil, 0
			for _, g in ipairs(SpireWilds.grounds) do
				local rx, ry = math.ceil((g.x2 - g.x1) / 2) + 1, math.ceil((g.y2 - g.y1) / 2) + 1
				local n = 0
				for _, c in ipairs(Game.getSpectators(Position(g.x1 + rx - 1, g.y1 + ry - 1, g.z), true, false, rx, rx, ry, ry)) do
					if c:isMonster() and c:getName() == name and A.groundAt(c:getPosition()) == g.id then
						n = n + 1
					end
				end
				if n > bestN then
					best, bestN = g.id, n
				end
			end
			home[name] = best
		end
	end
	return home
end
A.boostHomes = homes

function A.chooseBoosted(t)
	local day = SpireBoost.dayNumber(t)
	local key = "boosted_" .. day
	local have = A.state(key)
	if have then
		return have
	end
	local minutes = {}
	local q = db.storeQuery("SELECT `ground`, SUM(`player_minutes`) AS `m` FROM `arbiter_ground_hours` WHERE `hour` >= " .. (t - 86400) .. " GROUP BY `ground`")
	if q then
		repeat
			minutes[Result.getString(q, "ground")] = Result.getNumber(q, "m")
		until not Result.next(q)
		Result.free(q)
	end
	local pick = A.pickBoosted(SpireBoost.candidates, homes(), minutes, A.state("boosted_" .. (day - 1)))
	if pick then
		A.setState(key, pick)
		A.recordMove("boosted", pick, A.state("boosted_" .. (day - 1)) or "", pick, string.format("%s's ground was the least hunted yesterday (%d player-minutes)",
			pick, minutes[homes()[pick] or ""] or 0))
	end
	return pick
end

function A.dailyTurn(t)
	if A.paused() then
		return
	end
	A.growFavour(t)
	-- yesterday's numbers for the dials
	local s = { avgScore = 50, events = 0, lonely = 0, rareKills = 0 }
	local q = db.storeQuery("SELECT COUNT(*) AS `n`, COALESCE(AVG(`score`), 50) AS `a` FROM `arbiter_events` WHERE `score` >= 0 AND `at` >= " .. (t - 86400))
	if q then
		s.events, s.avgScore = Result.getNumber(q, "n"), math.floor(tonumber(Result.getString(q, "a")) or 50)
		Result.free(q)
	end
	q = db.storeQuery("SELECT COALESCE(SUM(`n`), 0) AS `n` FROM `arbiter_content` WHERE `kind` = 'rare_killed' AND `day` >= " .. A.day(t - 86400))
	if q then
		s.rareKills = Result.getNumber(q, "n")
		Result.free(q)
	end
	q = db.storeQuery("SELECT COUNT(*) AS `n` FROM `arbiter_events` WHERE `kind` = 'noticed' AND `at` >= " .. (t - 86400))
	if q then
		s.lonely = Result.getNumber(q, "n") * 3 -- each Noticed stands for a few lone hunters (instinct's rough count)
		Result.free(q)
	end
	-- a dial moved yesterday whose events scored worse since goes back by itself
	local back = tonumber(A.state("rhythm_score_at_move") or "")
	if back and s.events >= 2 and s.avgScore < back - 10 then
		local cur = A.dial("rhythm")
		local was = tonumber(A.state("rhythm_before") or "") or 0
		A.setDial("rhythm", was, string.format("moved back: events scored %d after the change, %d before", s.avgScore, back))
		A.setState("rhythm_score_at_move", "")
		return cur
	end
	for _, name in ipairs({ "rhythm", "noticed", "roamers" }) do
		local cur = A.dial(name)
		local want, why = A.dialWish(name, cur, s)
		if want then
			local v = A.setDial(name, want, why)
			if v and name == "rhythm" then
				A.setState("rhythm_score_at_move", s.avgScore)
				A.setState("rhythm_before", cur)
			end
		end
	end
	A.chooseBoosted(t)
end

local daily = GlobalEvent("SpireArbiterDaily")
function daily.onThink(interval)
	local t = now()
	local today = A.day(t)
	if A.state("daily_turn") ~= tostring(today) then
		A.setState("daily_turn", today)
		local ok, err = pcall(A.dailyTurn, t)
		if not ok then
			logger.error("[Spirebound] Arbiter daily turn failed: {}", tostring(err))
		end
	end
	return true
end
daily:interval(10 * 60 * 1000)
daily:register()

-- Every event is a move: /arbiter why says why, /arbiter undo ends it
local start = A.startEvent
function A.startEvent(kind, gid, text, source, orderId)
	local run = start(kind, gid, text, source, orderId)
	if run then
		A.recordMove("event", run.id, "", kind .. (gid and ("@" .. gid) or ""), A.pendingWhy or ((source or "arbiter") .. " order"))
	end
	return run
end

A.undoers.event = function(m)
	for _, run in ipairs(A.runs) do
		if tostring(run.id) == m.target then
			A.endEvent(run)
			return "Undone: the " .. run.kind .. " was ended early."
		end
	end
	return "That event had already ended; nothing more to undo."
end

-- Jay's controls ------------------------------------------------------------------------------------------------
A.gmCommands = A.gmCommands or {}

local function show(player, lines)
	player:showTextDialog(2821, table.concat(lines, "\n"))
end

A.gmCommands.why = function(player)
	local lines = { "The Arbiter's last moves, newest first (" .. (A.paused() and "PAUSED" or "running") .. ", the Spire is " .. A.mood() .. ")" }
	local q = db.storeQuery("SELECT `at`, `kind`, `target`, `before`, `after`, `why`, `undone` FROM `arbiter_moves` ORDER BY `id` DESC LIMIT 12")
	if q then
		repeat
			local before, after = Result.getString(q, "before"), Result.getString(q, "after")
			table.insert(lines, string.format("%s %s %s%s: %s%s", os.date("%H:%M", Result.getNumber(q, "at")), Result.getString(q, "kind"),
				Result.getString(q, "target"), (before ~= "" or after ~= "") and (" " .. before .. " -> " .. after) or "", Result.getString(q, "why"),
				Result.getNumber(q, "undone") == 1 and " (undone)" or ""))
		until not Result.next(q)
		Result.free(q)
	else
		table.insert(lines, "  nothing yet")
	end
	table.insert(lines, "Dials:")
	for name, d in pairs(A.DIALS) do
		table.insert(lines, string.format("  %s: %s (band %s to %s%s)", d.text, A.dial(name), d.min, d.max, d.unit))
	end
	local fav = {}
	for gid, f in pairs(A.favourAll()) do
		table.insert(fav, string.format("%s +%d%%", A.ground(gid).title, math.floor(f + 0.5)))
	end
	table.insert(lines, "Favour: " .. (#fav > 0 and table.concat(fav, ", ") or "none"))
	table.insert(lines, "Boosted today: " .. tostring(SpireBoost.today()))
	show(player, lines)
	return lines
end

A.gmCommands.undo = function(player)
	local line, why = A.undo()
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, line or ("Nothing undone: " .. tostring(why)))
	return line, why
end

A.gmCommands.pause = function(player)
	A.setState("paused", "1")
	A.recordMove("pause", "", "running", "paused", "by " .. player:getName())
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "The Arbiter is paused: no events, moments, dials or justice. The ledger keeps recording.")
end

A.gmCommands.resume = function(player)
	A.setState("paused", "0")
	A.recordMove("pause", "", "paused", "running", "by " .. player:getName())
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "The Arbiter is running again.")
end

A.gmCommands.brain = function(player, rest)
	if rest ~= "on" and rest ~= "off" then
		player:sendCancelMessage("/arbiter brain on|off")
		return
	end
	A.setState("brain", rest)
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, rest == "off" and "The Arbiter's brain is off: the old 3-hour timer runs world events." or "The Arbiter runs world events again.")
end

A.gmCommands.trust = function(player, rest)
	local power, rung = rest:match("^(%a+)%s+(%d)$")
	if power and A.TRUST[power] and tonumber(rung) >= 1 and tonumber(rung) <= 4 then
		A.setState("trust_" .. power, rung)
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format("%s is now on rung %s (%s).", power, rung, A.RUNGS[tonumber(rung)]))
		return
	end
	local lines = { "The trust ladder (1 watch, 2 suggest, 3 act and can be undone, 4 trusted). /arbiter trust <power> <1-4>" }
	local ov = A.trustOverrides()
	for p in pairs(A.TRUST) do
		local r, name = A.rungOf(p, ov)
		table.insert(lines, string.format("  %s: %d %s", p, r, name))
	end
	table.sort(lines)
	show(player, lines)
end

A.gmCommands.dial = function(player, rest)
	local name, v = rest:match("^(%a+)%s+(%-?[%d.]+)$")
	local nv, why = A.setDial(name or "", v, "set by Jay", true)
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, nv and string.format("%s set to %s.", A.DIALS[name].text, nv) or ("Refused: " .. tostring(why)))
	return nv, why
end

A.gmCommands.favour = function(player, rest)
	local gid, v = rest:match("^([%w_]+)%s+([%d.]+)$")
	local g = gid and A.ground(gid)
	v = tonumber(v)
	if not g or not v or v < 0 or v > A.FAVOUR.max then
		player:sendCancelMessage(string.format("/arbiter favour <ground id> <0-%d>", A.FAVOUR.max))
		return
	end
	local before = A.favourOf(gid)
	A.writeDial("favour:" .. gid, v, A.day(now()), "set by Jay")
	A.recordMove("favour", gid, before, v, "set by Jay")
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format("Favour on %s: +%d%%.", g.title, v))
end

local startup = GlobalEvent("SpireArbiterDialsStartup")
function startup.onStartup()
	A.createTables3()
	-- the boosted creature of the day comes from the Arbiter (from what is under-hunted) once it has chosen
	local pick = SpireBoost.today
	function SpireBoost.today()
		local chosen = A.state("boosted_" .. SpireBoost.dayNumber())
		return chosen or pick()
	end
	-- the rare roamer rhythm dial: 200% = twice as often
	local delay = SpireRoamers.delay
	function SpireRoamers.delay(roll)
		local d = delay(roll)
		local pct = A.dial("roamers") or 100
		return math.floor(d * 100 / math.max(50, math.min(200, pct)) + 0.5)
	end
	return true
end
startup:register()
