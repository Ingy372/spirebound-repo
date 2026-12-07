-- The Arbiter, version 2, game side of step 5 (roadmap AI2h; rules: lib/spirebound/arbiter_justice.lua).
-- Standing (shown on !ledger and when you look at a player), the victim's ward, the justice ladder (warning and
-- bounty, the Hunt, the Warden-Mage), roll call, tripwires.

local A = SpireArbiter

local function now()
	return os.time()
end

local FAST = os.getenv("SPIRE_ARBITER_FAST") == "1"
local function T(seconds)
	return FAST and math.max(20, math.floor(seconds / 30)) or seconds
end

local function kv(p)
	return p:kv():scoped("spirebound-arbiter")
end

-- Standing ------------------------------------------------------------------------------------------------------
function A.standingAdd(p, reason, n, why)
	local per = A.STANDING[reason]
	if not per or type(p) ~= "userdata" then
		return
	end
	return A.changeStanding(p:getGuid(), p:getName(), per * (n or 1), why or reason)
end

function A.standingLine(p)
	local s = A.standingOf(p:getGuid())
	local title = A.standingTitle(s)
	return string.format("Standing with the Arbiter: %+d%s", s, title and (" (" .. title .. ")") or "")
end

local look = EventCallback("SpireArbiterLook")
function look.playerOnLook(player, thing, position, distance)
	if not thing or not thing.isPlayer or not thing:isPlayer() then
		return
	end
	if A.standingOf(thing:getGuid()) == 0 then
		return
	end
	local line = A.standingLine(thing)
	local pid = player:getId()
	addEvent(function()
		local p = Player(pid)
		if p then
			p:sendTextMessage(MESSAGE_LOOK, line)
		end
	end, 60)
end
look:register()

-- The ward ------------------------------------------------------------------------------------------------------
function A.warded(p)
	return (kv(p):get("wardUntil") or 0) > now()
end

local ward = CreatureEvent("SpireArbiterWard")
function ward.onHealthChange(creature, attacker, primaryDamage, primaryType, secondaryDamage, secondaryType, origin)
	local atk = attacker and (attacker:getPlayer() or (attacker:getMaster() and attacker:getMaster():getPlayer()))
	if atk and creature:isPlayer() and atk:getId() ~= creature:getId() and A.warded(creature) and primaryDamage < 0 then
		creature:getPosition():sendMagicEffect(CONST_ME_HOLYAREA)
		logger.info("[Spirebound] Arbiter ward blocked {} hitting {}", atk:getName(), creature:getName())
		return 0, primaryType, 0, secondaryType
	end
	return primaryDamage, primaryType, secondaryDamage, secondaryType
end
ward:register()

-- The justice ladder ----------------------------------------------------------------------------------------------
A.bounties = A.bounties or {} -- predator guid -> { amount, untilTime, target }
A.hunted = A.hunted or {} -- predator guid -> untilTime (a declared Hunt)
A.wardens = A.wardens or {} -- target -> { monster ids }

local function membersOf(guild)
	local out = {}
	for _, p in ipairs(Game.getPlayers()) do
		local g = p:getGuild()
		if g and g:getName() == guild then
			table.insert(out, p)
		end
	end
	return out
end

-- preying kills since a time: { killer = n }, total, how many different killers
local function preyingSince(target, kind, since)
	local q = db.storeQuery(string.format("SELECT `killer`, COUNT(*) AS `n` FROM `arbiter_pvp` WHERE `preying` = 1 AND `at` > %d AND %s = %s GROUP BY `killer`",
		since, kind == "guild" and "`killer_guild`" or "`killer`", db.escapeString(target)))
	local out, total, members = {}, 0, 0
	if q then
		repeat
			local n = Result.getNumber(q, "n")
			out[Result.getString(q, "killer")] = n
			total = total + n
			members = members + 1
		until not Result.next(q)
		Result.free(q)
	end
	return out, total, members
end

local function step1(target, kind, killers, total)
	local names = {}
	for name in pairs(killers) do
		table.insert(names, name)
		local p = Player(name)
		if p then
			A.bounties[p:getGuid()] = { amount = A.bountyFor(p:getLevel()), untilTime = now() + 86400, target = target }
		end
	end
	if kind == "guild" then
		Game.broadcastMessage(string.format("The Arbiter warns the guild %s: %d kills of new climbers in a day are recorded. A bounty now hangs on each of its hunters of the weak, paid by the Arbiter.",
			target, total), MESSAGE_EVENT_ADVANCE)
	else
		local p = Player(target)
		if p then
			p:sendTextMessage(MESSAGE_EVENT_ADVANCE, "The Arbiter warns you: you prey on new climbers. A bounty now hangs on you, paid by the Arbiter.")
		end
		Game.broadcastMessage("The Arbiter records a hunter of the weak. A bounty hangs on them for a day.", MESSAGE_EVENT_ADVANCE)
	end
	return "warning and bounty on " .. table.concat(names, ", ")
end

local function step2(target, kind, killers)
	local names = {}
	local untilTime = now() + (FAST and 300 or A.JUSTICE.huntMinutes * 60)
	for name in pairs(killers) do
		local p = Player(name)
		if p then
			A.hunted[p:getGuid()] = untilTime
			table.insert(names, name)
		end
	end
	-- a declared Hunt is the one punishment that names players (v2 design 5.6)
	Game.broadcastMessage(string.format("The Hunt is declared%s: %s prey on new climbers again. For %d minutes they glow; whoever brings one down is paid and carries no skull for it.",
		kind == "guild" and (" on " .. target) or "", #names > 0 and table.concat(names, ", ") or "its members", A.JUSTICE.huntMinutes), MESSAGE_EVENT_ADVANCE)
	return "the Hunt on " .. table.concat(names, ", ")
end

local function step3(target, kind)
	local list = {}
	local who = kind == "guild" and membersOf(target) or { Player(target) }
	for _, p in ipairs(who) do
		if p then
			local pos = p:getPosition()
			local m = Game.createMonster("Warden-Mage", Position(pos.x + 3, pos.y, pos.z), true, true)
			if m then
				m:setTarget(p)
				table.insert(list, m:getId())
			end
		end
	end
	A.wardens[target] = list
	Game.broadcastMessage(string.format("The Arbiter sends the Warden-Mage after %s. Its patience is spent.", kind == "guild" and target or "a hunter of the weak"),
		MESSAGE_EVENT_ADVANCE)
	addEvent(function()
		for _, id in ipairs(A.wardens[target] or {}) do
			local c = Creature(id)
			if c then
				c:remove()
			end
		end
		A.wardens[target] = nil
	end, T(A.JUSTICE.wardenMinutes * 60) * 1000)
	return "the Warden-Mage (" .. #list .. " sent)"
end

-- weigh one target's preying since its last step; climb the ladder when the threshold is met again
function A.judge(target, kind)
	if A.paused() then
		return nil
	end
	local rec = A.justiceRec(target)
	local since = math.max(rec and rec.lastAt or 0, now() - 86400)
	local killers, total, members = preyingSince(target, kind, since)
	local enough
	if kind == "guild" then
		enough = total >= A.PREDATOR_GUILD and members >= A.PREDATOR_GUILD_MEMBERS
	else
		enough = total >= A.PREDATOR_PLAYER
	end
	if not enough then
		return nil
	end
	local step = A.nextStep(rec, now())
	local parts = {}
	for n, c in pairs(killers) do
		table.insert(parts, n .. " " .. c)
	end
	local evidence = string.format("%d preying kills since %s by %s", total, os.date("%d %b %H:%M", since), table.concat(parts, ", "))
	if A.rungOf("justice", A.trustOverrides()) < 3 and step > 1 then
		A.recordMove("justice_suggest", target, rec and rec.step or 0, step, "waits for Jay (justice on the suggest rung): " .. evidence)
		A.setJustice(target, kind, rec and rec.step or 0, evidence)
		return nil
	end
	local what = step == 1 and step1(target, kind, killers, total) or (step == 2 and step2(target, kind, killers) or step3(target, kind))
	A.setJustice(target, kind, step, evidence)
	A.recordMove("justice", target, rec and rec.step or 0, step, string.format("step %d, %s: %s", step, what, evidence))
	logger.info("[Spirebound] Arbiter justice {} {} step {}: {}", kind, target, step, evidence)
	return step
end

A.undoers.justice = function(m)
	local target = m.target
	A.hunted = {}
	for _, id in ipairs(A.wardens[target] or {}) do
		local c = Creature(id)
		if c then
			c:remove()
		end
	end
	A.wardens[target] = nil
	for gid, b in pairs(A.bounties) do
		if b.target == target then
			A.bounties[gid] = nil
		end
	end
	A.setJustice(target, "guild", math.max(0, (tonumber(m.after) or 1) - 1), "cancelled by Jay")
	return "Cancelled: the justice step against " .. target .. " (bounties, the Hunt and the Warden-Mage are called off)."
end

-- the preying record (version 1) also brings the ward, standing, and the ladder
local record = A.recordPvp
function A.recordPvp(killer, victim, zone, unjust, t)
	local preying = record(killer, victim, zone, unjust, t)
	if preying then
		A.standingAdd(killer, "preyed", 1, "killed a new climber")
		local k = kv(victim)
		local keep = {}
		for _, x in ipairs(k:get("preyedAt") or {}) do
			if t - x <= 86400 then
				table.insert(keep, x)
			end
		end
		table.insert(keep, t)
		k:set("preyedAt", keep)
		-- the victim is shielded first
		if A.wardDue(keep, t) and not A.paused() then
			k:set("wardUntil", t + A.JUSTICE.wardSeconds)
			local vid = victim:getGuid()
			A.recordMove("ward", victim:getName(), "", "warded 1h", string.format("killed twice by stronger players in a day (last by %s)", killer:getName()))
			logger.info("[Spirebound] Arbiter ward for {} (preyed on {} times today)", victim:getName(), #keep)
			addEvent(function()
				local v = Player(vid)
				if v then
					v:sendTextMessage(MESSAGE_EVENT_ADVANCE, "The Arbiter shields you. For an hour no other player can harm you. The ledger has noted who did this.")
				end
			end, 1000)
		end
		local g = killer:getGuild()
		if g then
			A.judge(g:getName(), "guild")
		else
			A.judge(killer:getName(), "player")
		end
	end
	-- a bounty or a declared Hunt on the victim: whoever brought them down is paid (not their own guild)
	local vg = victim:getGuid()
	local kg = killer:getGuild()
	local b = A.bounties[vg]
	local h = A.hunted[vg]
	if (b and b.untilTime > t) or (h and h > t) then
		local sameGuild = kg and victim:getGuild() and kg:getId() == victim:getGuild():getId()
		if not sameGuild then
			local pay = (h and h > t) and A.JUSTICE.huntPay or b.amount
			SpireGive.gold(killer, pay)
			A.standingAdd(killer, "hunted", 1, "brought down a hunter of the weak")
			killer:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format("The Arbiter pays you %d gold for bringing down a hunter of the weak.", pay))
			logger.info("[Spirebound] Arbiter paid {} gold to {} for {}", pay, killer:getName(), victim:getName())
			A.bounties[vg] = nil
		end
	end
	return preying
end

-- Roll call -------------------------------------------------------------------------------------------------------
A.wisps = A.wisps or {} -- guid -> { pos, untilTime }
A.rollcallCut = A.rollcallCut or {} -- guid -> day

local active = SpireCavebot.active
function SpireCavebot.active(player)
	if A.rollcallCut[player:getGuid()] == math.floor(now() / 86400) then
		return true
	end
	return active(player)
end

local function removeWisp(w)
	local tile = Tile(w.pos)
	local item = tile and tile:getItemById(A.ROLLCALL.wispItem)
	if item and item:getActionId() == A.ROLLCALL.wispAction then
		item:remove()
	end
end

local function rollcall(p, t)
	local pos = p:getPosition()
	for _, d in ipairs({ { 1, 0 }, { 0, 1 }, { -1, 0 }, { 0, -1 }, { 1, 1 } }) do
		local c = Position(pos.x + d[1], pos.y + d[2], pos.z)
		local tile = Tile(c)
		if tile and tile:isWalkable(false, false, false, false, true) then
			local item = Game.createItem(A.ROLLCALL.wispItem, 1, c)
			if item then
				item:setActionId(A.ROLLCALL.wispAction)
				A.wisps[p:getGuid()] = { pos = c, untilTime = t + T(A.ROLLCALL.answer) }
				kv(p):set("rcLast", t)
				p:sendTextMessage(MESSAGE_EVENT_ADVANCE, "A wisp of the Arbiter waits beside you. Touch it (use it) within a minute: the ledger is taking a roll call.")
				c:sendMagicEffect(CONST_ME_MAGIC_BLUE)
				logger.info("[Spirebound] Arbiter roll call for {} at {},{},{}", p:getName(), c.x, c.y, c.z)
				return true
			end
		end
	end
	return false
end

local wisp = Action()
function wisp.onUse(player, item, fromPosition, target, toPosition, isHotkey)
	local w = A.wisps[player:getGuid()]
	local ip = item:getPosition()
	if w and w.pos.x == ip.x and w.pos.y == ip.y then
		item:remove()
		A.wisps[player:getGuid()] = nil
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Recorded: you answered the roll call. Hunt on.")
		logger.info("[Spirebound] Arbiter roll call answered by {}", player:getName())
	else
		player:sendCancelMessage("This wisp waits for someone else.")
	end
	return true
end
wisp:aid(A.ROLLCALL.wispAction)
wisp:register()

local function missed(p, t)
	local k = kv(p)
	local today = math.floor(t / 86400)
	local n = (k:get("rcDay") == today) and (k:get("rcMiss") or 0) or 0
	n = n + 1
	k:set("rcDay", today)
	k:set("rcMiss", n)
	logger.info("[Spirebound] Arbiter roll call missed by {} ({} today)", p:getName(), n)
	if n >= A.ROLLCALL.misses and A.rollcallCut[p:getGuid()] ~= today then
		if A.rungOf("rollcall", A.trustOverrides()) >= 3 then
			A.rollcallCut[p:getGuid()] = today
			k:set("rcCut", today)
			p:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Three roll calls missed today. The ledger treats you as hunting with a helper until tomorrow (the usual cut). If this is wrong, write a !petition.")
		end
		A.alert("rollcall", p:getGuid(), p:getName(), string.format("missed %d roll calls today, hunting unbroken since %s", n,
			os.date("%H:%M", (SpireCavebot.track[p:getGuid()] or {}).huntStart or t)))
		A.recordMove("rollcall", p:getName(), "", "cut", "missed three roll calls in a day")
	end
end

-- Tripwires -------------------------------------------------------------------------------------------------------
A.trip = A.trip or {} -- guid -> { money, exp, at, alerted = { kind = time } }

local tick = GlobalEvent("SpireArbiterJustice")
function tick.onThink(interval)
	local ok, err = pcall(function()
		local t = now()
		local today = math.floor(t / 86400)
		for _, p in ipairs(A.climbers()) do
			local g = p:getGuid()
			-- tripwires
			local money, exp = p:getMoney() + p:getBankBalance(), p:getExperience()
			local tr = A.trip[g]
			if tr then
				for _, hit in ipairs(A.tripwires(money - tr.money, exp - tr.exp, (t - tr.at) / 60)) do
					tr.alerted = tr.alerted or {}
					if not tr.alerted[hit.kind] or t - tr.alerted[hit.kind] > 3600 then
						tr.alerted[hit.kind] = t
						A.alert("tripwire_" .. hit.kind, g, p:getName(), string.format("%d %s in %d seconds at %s (level %d)", hit.amount, hit.kind,
							t - tr.at, A.placeOf(p:getPosition()), p:getLevel()))
					end
				end
			end
			A.trip[g] = { money = money, exp = exp, at = t, alerted = tr and tr.alerted }
			-- roll call
			if kv(p):get("rcCut") == today then
				A.rollcallCut[g] = today
			end
			local w = A.wisps[g]
			if w and t >= w.untilTime then
				removeWisp(w)
				A.wisps[g] = nil
				missed(p, t)
			elseif not w and not A.paused() and A.rollcallCut[g] ~= today
				and A.rollcallDue(SpireCavebot.track[g], t, kv(p):get("rcLast"), T(A.ROLLCALL.pattern), T(A.ROLLCALL.every)) then
				rollcall(p, t)
			end
		end
		-- the glow of the hunted
		for gid, untilTime in pairs(A.hunted) do
			local p = Player(gid)
			if untilTime <= t then
				A.hunted[gid] = nil
			elseif p then
				p:getPosition():sendMagicEffect(CONST_ME_MAGIC_RED)
			end
		end
	end)
	if not ok then
		logger.error("[Spirebound] Arbiter justice tick failed: {}", tostring(err))
	end
	return true
end
tick:interval((FAST and 20 or 60) * 1000)
tick:register()

local login = CreatureEvent("SpireArbiterJusticeLogin")
function login.onLogin(player)
	player:registerEvent("SpireArbiterWard")
	-- the tripwires' starting point: what the character has as it logs in
	A.trip[player:getGuid()] = { money = player:getMoney() + player:getBankBalance(), exp = player:getExperience(), at = now() }
	return true
end
login:register()

local startup = GlobalEvent("SpireArbiterJusticeStartup")
function startup.onStartup()
	A.createTables6()
	-- no skull for killing a hunted predator during the Hunt (wrapped at startup: scripts/spirebound/pvp.lua loads after
	-- this file)
	local credit = SpirePvP.creditUnjust
	function SpirePvP.creditUnjust(k, player, zone, t)
		local h = A.hunted[player:getGuid()]
		if h and h > (t or now()) then
			return
		end
		return credit(k, player, zone, t)
	end
	return true
end
startup:register()

-- CR5 open item O7: a roll-call wisp stays where it appeared (nobody can carry it off or push it away to make its
-- climber miss the roll call)
function A.wispMoveRefusal(item)
	if item and item.getActionId and item:getActionId() == A.ROLLCALL.wispAction then
		return "The wisp can't be moved. Touch it (use it) if it waits for you."
	end
	return nil
end

local wispHands = EventCallback("SpireArbiterWispHands")
function wispHands.playerOnMoveItem(player, item, count, fromPosition, toPosition, fromCylinder, toCylinder)
	local why = A.wispMoveRefusal(item)
	if why then
		player:sendCancelMessage(why)
		return false
	end
	return true
end
wispHands:register()
