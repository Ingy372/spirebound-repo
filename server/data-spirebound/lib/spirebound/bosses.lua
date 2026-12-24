-- Field and floor boss framework (DESIGN.md 3.2, 9.2). Roadmap 1.18 / 1.19.
-- Pure helpers are separate from game wiring so in-game tests can check them.

SpireBoss = {
	CREDIT_WINDOW = 90, -- seconds: you need to have hit the boss this recently to be credited
	RESET_NO_DAMAGE = 60, -- seconds without player damage -> boss resets
	RESET_EMPTY = 30, -- seconds with no players in the room -> boss resets
	TELEGRAPH_MS = 600, -- warning before a marked-tile hit lands
	ENRAGE_STEP = 30, -- seconds between enrage damage steps
	ENRAGE_BONUS = 0.5, -- +50% boss damage per step
	REPEAT_RESPAWN = 30 * 60, -- floor boss respawn after a kill (repeat kills give no first-clear rewards)
	FIELD_RESPAWN = 10 * 60, -- field boss (the Gate Hound): every climber needs its credit for the Stair Key (review A4-3)
	FIELD_MIN_SHARE = 0.01, -- a field boss credits from 1% of the fight (a crowd at the Pass all gets the step)
	-- roadmap R9 (REVIEW 3.9, 1.4)
	MIN_SHARE = 0.02, -- you need at least 2% of the fight's total contribution to be credited
	TAKEN_WEIGHT = 0.5, -- damage you soak from the boss counts half
	ROOM_CAP = 20, -- players allowed in a boss room at once
	LETHAL_HIT = 250, -- a marked hit this strong may kill: it gets the longer warning (Q19)
	WARN_LETHAL_MS = 1000,
	LOCKOUT = 20 * 3600, -- private repeat kill: once per character every 20 hours
	PRIVATE_MAX = 5,
	defs = {}, -- boss name -> definition (registered in scripts/spirebound/bosses_floor1.lua)
	fights = {}, -- monster id -> live fight state
}

function SpireBoss.register(name, def)
	SpireBoss.defs[name] = def
end

-- Pure: fight state is { hits = { [playerName] = { total = n, last = t } }, ... }
function SpireBoss.recordHit(state, playerName, amount, now)
	local h = state.hits[playerName] or { total = 0, last = 0 }
	h.total = h.total + amount
	h.last = now
	state.hits[playerName] = h
	state.lastPlayerDamage = now
end

-- Pure: credited names at kill time: took part within the credit window and did at least MIN_SHARE of everything
-- (damage to the boss, healing of the fighters, half the damage soaked), top 20 by total contribution.
-- guildOf + guildCap (optional): at most guildCap places per guild (QA19: the Axe-Lord's first kill).
function SpireBoss.credited(state, now, minShare, guildOf, guildCap)
	local list, total = {}, 0
	for _, h in pairs(state.hits) do
		total = total + h.total
	end
	for name, h in pairs(state.hits) do
		if now - h.last <= SpireBoss.CREDIT_WINDOW and h.total >= total * (minShare or SpireBoss.MIN_SHARE) then
			table.insert(list, { name = name, amount = h.total })
		end
	end
	if guildOf and guildCap then
		return Floors.rankCreditCapped(list, guildOf, guildCap)
	end
	return Floors.rankCredit(list)
end

-- QA19 (Q91): one guild takes at most 10 of the 20 places at Floor 1's first Axe-Lord kill; later bosses have no cap.
SpireBoss.FIRST_KILL_GUILD_CAP = 10

-- a character's guild id (online or not), or nil
function SpireBoss.guildOf(name)
	local p = Player(name)
	if p then
		local g = p:getGuild()
		return g and g:getId() or nil
	end
	local q = db.storeQuery("SELECT `m`.`guild_id` FROM `guild_membership` `m` JOIN `players` `p` ON `p`.`id` = `m`.`player_id` WHERE `p`.`name` = " .. db.escapeString(name))
	if not q then
		return nil
	end
	local id = Result.getNumber(q, "guild_id")
	Result.free(q)
	return id
end

-- Pure: how long a marked hit waits before it lands (Q19: longer for hits that can kill)
function SpireBoss.warningMs(maxDamage)
	return math.abs(maxDamage or 0) >= SpireBoss.LETHAL_HIT and SpireBoss.WARN_LETHAL_MS or SpireBoss.TELEGRAPH_MS
end

-- No calendar on boss doors (Jay, 2026-11-27, Q13: "no set day when the boss doors open. its upon players being
-- ready."): a floor boss's hall opens as soon as its requirements (the Stair Key on Floor 1) are met. The old calendar
-- gate (day 3, then a floor every 6 days) is gone.

-- Pure: may this party start a private repeat kill? members = { { name, lockedAt } }, all = within reach of the leader
function SpireBoss.privateCheck(members, allNear, floorCleared, roomBusy, now)
	if not floorCleared then
		return false, "The private hall opens only after this floor has been cleared."
	end
	if roomBusy then
		return false, "Another party is in the private hall. Try again soon."
	end
	if #members < 1 or #members > SpireBoss.PRIVATE_MAX then
		return false, "Bring a party of 1 to " .. SpireBoss.PRIVATE_MAX .. "."
	end
	if not allNear then
		return false, "Your whole party must stand with you."
	end
	for _, m in ipairs(members) do
		if m.lockedAt and now - m.lockedAt < SpireBoss.LOCKOUT then
			local h = math.ceil((SpireBoss.LOCKOUT - (now - m.lockedAt)) / 3600)
			return false, m.name .. " fought here less than 20 hours ago (" .. h .. " h left)."
		end
	end
	return true
end

-- Titles and rewards for players who were offline at the kill wait for their next login (R9)
local function pending()
	return kv.scoped("spirebound-boss-pending")
end

function SpireBoss.grantTitle(name, title)
	local p = Player(name)
	if p then
		p:kv():scoped("spirebound-titles"):set(title, os.time())
		p:sendTextMessage(MESSAGE_EVENT_ADVANCE, "You earned the title " .. title .. ".")
		return true
	end
	local list = pending():get(name) or {}
	table.insert(list, title)
	pending():set(name, list)
	return false
end

function SpireBoss.applyPending(player)
	local list = pending():get(player:getName())
	if type(list) ~= "table" then
		return 0 -- nothing waiting, or an old boss reward saved here as text (SpireGear.collectPending takes those)
	end
	for _, title in ipairs(list) do
		player:kv():scoped("spirebound-titles"):set(title, os.time())
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "While you were away, the tower remembered you: title " .. title .. ".")
	end
	pending():remove(player:getName())
	return #list
end

-- Pure: should the boss reset?
function SpireBoss.shouldReset(state, now, playersInRoom)
	if not state.started then
		return false
	end
	if playersInRoom == 0 then
		state.emptySince = state.emptySince or now
		if now - state.emptySince >= SpireBoss.RESET_EMPTY then
			return true
		end
	else
		state.emptySince = nil
	end
	return now - (state.lastPlayerDamage or now) >= SpireBoss.RESET_NO_DAMAGE
end

-- Pure: enrage damage multiplier given the fight's start time and headcount.
function SpireBoss.enrageMultiplier(state, now)
	if not state.started then
		return 1
	end
	-- the time the boss spent winding up warned mechanics does not count (the raid's run of 2026-12-23: the mechanics
	-- stretched the fight and the enrage climbed to x4.5 before it ended)
	local enrageAt = state.started + Floors.enrageSeconds(state.headcount or 1) + math.floor((state.windSpent or 0) / 1000)
	if now < enrageAt then
		return 1
	end
	local steps = math.floor((now - enrageAt) / SpireBoss.ENRAGE_STEP) + 1
	return 1 + SpireBoss.ENRAGE_BONUS * steps
end

-- Pure: how soon a boss of this kind comes back after a kill, and the share of the fight that earns credit
function SpireBoss.respawnSeconds(kind)
	return kind == "field" and SpireBoss.FIELD_RESPAWN or SpireBoss.REPEAT_RESPAWN
end

function SpireBoss.minShare(kind)
	return kind == "field" and SpireBoss.FIELD_MIN_SHARE or SpireBoss.MIN_SHARE
end

-- A fight record rebuilt from the engine's own damage map (review A4-5: after a script reload the record is gone, and
-- the kill used to give no credit, no unlock and no return). damageMap = creature:getDamageMap(); nameOf(cid) -> the
-- player's name (summons count as their owner) or nil.
function SpireBoss.stateFromDamageMap(damageMap, nameOf, now)
	local state = SpireBoss.newState()
	state.started = now
	for cid, d in pairs(damageMap or {}) do
		local name = nameOf(cid)
		local amount = type(d) == "table" and (d.total or 0) or (tonumber(d) or 0)
		if name and amount > 0 then
			SpireBoss.recordHit(state, name, amount, now)
		end
	end
	return state
end

-- Review A4-6: a boss whose coins should reach every credited fighter, not whoever opens the body, pays each one into
-- the bank (online at once, offline through the database)
function SpireBoss.payCredited(credit, amount, bossName)
	for _, name in ipairs(credit) do
		local p = Player(name)
		if p then
			local bag, bank = SpireGive.gold(p, amount) -- Q76: coins go in the backpack (offline: the bank, below)
			p:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format("Your share of the %s's hoard: %d gold, %s.", bossName, amount, SpireGive.goldWhere(bag, bank)))
		else
			db.query("UPDATE `players` SET `balance` = `balance` + " .. amount .. " WHERE `name` = " .. db.escapeString(name))
		end
	end
end

function SpireBoss.newState()
	return { hits = {}, started = nil, headcount = 0, phase = 1, lastPlayerDamage = nil, emptySince = nil, flags = {} }
end

-- Game helpers ---------------------------------------------------------

function SpireBoss.playersInArea(nw, se)
	local list = {}
	local cx, cy = math.floor((nw.x + se.x) / 2), math.floor((nw.y + se.y) / 2)
	local rx, ry = math.ceil((se.x - nw.x) / 2) + 1, math.ceil((se.y - nw.y) / 2) + 1
	for _, c in ipairs(Game.getSpectators(Position(cx, cy, nw.z), false, true, rx, rx, ry, ry)) do
		local p = c:getPosition()
		if p.x >= nw.x and p.x <= se.x and p.y >= nw.y and p.y <= se.y and p.z == nw.z then
			table.insert(list, c)
		end
	end
	return list
end

-- ST1b Pathfinder (style spec 7.6): "0.3 seconds more warning before a boss's big hit" when a Pathfinder stands near
SpireBoss.PATHFINDER_WARN_MS, SpireBoss.PATHFINDER_RANGE = 300, 8
function SpireBoss.pathfinderNear(pos)
	if not pos or not SpireStyle or not SpireStyle.partyDodge then
		return false
	end
	local r = SpireBoss.PATHFINDER_RANGE
	for _, c in ipairs(Game.getSpectators(pos, false, true, r, r, r, r)) do
		if SpireStyle.partyDodge(SpireStyle.get(c)) > 0 then
			return true
		end
	end
	return false
end

-- Pure-ish: the warning before this marked hit (a Pathfinder near the first tile adds its share)
-- minMs (optional): a boss's own floor under the warning (Floor 2's bosses: never less than 1 s, lead's call after the
-- Floor 2 third walk, 2026-12-08: a 0.6 s warning is shorter than two steps).
function SpireBoss.markWarningMs(tiles, minDmg, maxDmg, minMs)
	local ms = math.max(SpireBoss.warningMs(math.max(math.abs(minDmg or 0), math.abs(maxDmg or 0))), minMs or 0)
	return SpireBoss.telegraphMs(ms, SpireBoss.pathfinderNear(tiles[1]))
end

-- Telegraphed mechanics (design docs/superpowers/specs/2026-12-23-boss-mechanics-floors-1-2-design.md; Jay, 2026-12-23:
-- "things to dodge, times to move in closer to the boss, times to move away"). One warning language for every boss:
-- a danger mark on a tile that is about to be hit, a safe mark on the place to stand, both drawn again every second
-- until it lands; never under 1.8 s (a level-30 character walks about 0.65 s a tile).
-- The bosses' own marks (the lead, 2026-12-23: Jay disliked the circles, and 418 is also the frost spells' warning) are
-- effects 448 (boss_danger: red fangs closing on the tile) and 449 (boss_safe: a lump of pale mint light), drawn by the
-- spell effects session and installed on Jay's yes. Until spells.lua names them SpireFx.BOSS_DANGER and BOSS_SAFE (at
-- that install), the old 417 and 418 are used, because a server without them sends nothing. (spells.lua loads after
-- this file, so the names are read again once everything is loaded: bosses_floor1.lua calls resolveMarks.)
function SpireBoss.resolveMarks()
	SpireBoss.WARN_DANGER = (SpireFx and (SpireFx.BOSS_DANGER or SpireFx.EMBER_SIGIL)) or 417
	SpireBoss.WARN_SAFE = (SpireFx and (SpireFx.BOSS_SAFE or SpireFx.FROST_SIGIL)) or 418
end
SpireBoss.resolveMarks()

-- A mini-boss nobody has fought for a minute is whole again, as a Tibia boss effectively is (the lead, 2026-12-23: one
-- sat at 6% for ten minutes after killing a climber, and the next one finished it in 4 seconds). Their think events
-- call noteFight; boss_one_mech.lua's global check heals the ones left alone (a monster stops thinking with nobody near).
SpireBoss.REST_S = 60
SpireBoss.rested = SpireBoss.rested or {} -- creature id -> os.time() it last had a climber to fight
function SpireBoss.noteFight(creature, fighting)
	local id = creature:getId()
	if fighting or not SpireBoss.rested[id] then
		SpireBoss.rested[id] = os.time()
	end
end

-- Pure: should a mini-boss left alone since `last` be made whole now
function SpireBoss.shouldRest(last, now, health, maxHealth)
	return last ~= nil and health < maxHealth and now - last >= SpireBoss.REST_S
end
SpireBoss.MIN_WARN_MS = 1800
SpireBoss.REDRAW_MS = 1000
SpireBoss.landing = false -- true while a telegraph's own blow lands (the wind-up pause does not stop it)

-- The Pilots cannot see an effect on a tile, so the server tells them: dev_pilot.lua fills this in (danger tiles come as
-- "pilot marks: x,y,z ... in ms", which the autopilot already steps off; safe tiles as "pilot safe: x,y,z ... in ms").
function SpireBoss.pilotNotify(kind, tiles, ms)
end

-- Pure: who a landing hits. people = { { name = , pos = {x,y,z} } }. danger: everyone on a danger tile. safe (with
-- victims given): everyone not standing on a safe tile. Both together: either.
local function key(p)
	return p.x .. ":" .. p.y .. ":" .. p.z
end
function SpireBoss.whoIsHit(danger, safe, people)
	local d, sf = {}, {}
	for _, t in ipairs(danger or {}) do d[key(t)] = true end
	for _, t in ipairs(safe or {}) do sf[key(t)] = true end
	local hasSafe = safe and #safe > 0
	local out = {}
	for _, who in ipairs(people or {}) do
		local k = key(who.pos)
		if d[k] or (hasSafe and not sf[k]) then
			table.insert(out, who.name)
		end
	end
	return out
end

-- Pure: the warning before a telegraph lands (the floor, then the Pathfinder's share where one stands near)
function SpireBoss.telegraphMs(ms, nearPathfinder)
	return math.max(ms or 0, SpireBoss.MIN_WARN_MS) + (nearPathfinder and SpireBoss.PATHFINDER_WARN_MS or 0)
end

-- Is this boss winding up (its ordinary blows stop while a big mechanic is warned: the enrage event reads it)
-- (a boss with no fight record, such as an Underkeep or hidden boss, keeps its wind-up in SpireBoss.winds)
SpireBoss.winds = SpireBoss.winds or {}
function SpireBoss.windingUp(bossId, nowMs)
	local st = SpireBoss.fights[bossId]
	local untilMs = (st and st.windUntil) or SpireBoss.winds[bossId]
	return untilMs ~= nil and (nowMs or systemTime()) < untilMs
end

-- A monster's yell, in each listener's language (boss mechanics, 2026-12-23: "every yell in all three languages").
-- Creature:say with TALKTYPE_MONSTER_YELL from a monster is sent to each player in hearing in their own language
-- (tools/i18n_bosses.py holds the Portuguese and Spanish, and its sweep fails a boss yell with none); English-only
-- listeners, and lines with no translation, get the line as written (one message per listener). Everything else
-- goes through untouched.
function SpireBoss.yell(boss, text)
	if boss then
		boss:say(text, TALKTYPE_MONSTER_YELL)
	end
end

function SpireBoss.hookYells()
	if SpireBoss.yellsHooked or not Creature or not Creature.say then
		return
	end
	SpireBoss.yellsHooked = true
	local origSay = Creature.say
	-- (the arguments go through exactly as given: the engine counts them, and an empty position it is handed is read)
	function Creature.say(self, ...)
		local text, talkType, _, target = ...
		if talkType ~= TALKTYPE_MONSTER_YELL or target or type(text) ~= "string" or not SpireI18n or not SpireI18n.t
			or not self:isMonster() then
			return origSay(self, ...)
		end
		local at = self:getPosition()
		for _, c in ipairs(Game.getSpectators(at, false, true, 18, 18, 14, 14)) do
			local ok, out = pcall(SpireI18n.t, c, text)
			if ok and out ~= text then
				out = SpireI18n.toLatin1 and SpireI18n.toLatin1(out) or out
			else
				out = text
			end
			origSay(self, out, talkType, false, c, at)
		end
		return true
	end
end
SpireBoss.hookYells()

-- The mechanic itself. spec = {
--   danger = { Position, ... }   tiles about to be hit (orange)
--   safe = { Position, ... }     the safe place (teal); everyone from victims() not on it is hit
--   victims = function() -> { players }   who a safe-place mechanic can hit (the boss's room)
--   hint = { Position, ... }     teal drawn only (a safe stripe beside danger tiles; it changes nobody's hit)
--   ms = warning, min = , max = (damage, negative), type = COMBAT_..., effect = CONST_ME_... (where it lands)
--   yell = "text", pause = true (the boss's ordinary blows stop until it lands), root = true (he stands where the
--   circles were drawn until it lands), onDone = function(namesHit) }
function SpireBoss.telegraph(bossId, spec)
	local boss = Creature(bossId)
	local first = (spec.danger and spec.danger[1]) or (spec.safe and spec.safe[1]) or (boss and boss:getPosition())
	local ms = SpireBoss.telegraphMs(spec.ms, first and SpireBoss.pathfinderNear(first))
	if boss and spec.yell then
		SpireBoss.yell(boss, spec.yell)
	end
	local landAt = systemTime() + ms
	if spec.pause and SpireBoss.fights[bossId] then
		local st = SpireBoss.fights[bossId]
		local from = math.max(systemTime(), st.windUntil or 0) -- (overlapping wind-ups are counted once)
		st.windSpent = (st.windSpent or 0) + math.max(0, landAt - from)
		st.windUntil = math.max(st.windUntil or 0, landAt)
	elseif spec.pause then
		SpireBoss.winds[bossId] = math.max(SpireBoss.winds[bossId] or 0, landAt)
		addEvent(function()
			if (SpireBoss.winds[bossId] or 0) <= systemTime() then SpireBoss.winds[bossId] = nil end
		end, ms + 100)
	end
	local function draw()
		for _, pos in ipairs(spec.danger or {}) do pos:sendMagicEffect(SpireBoss.WARN_DANGER) end
		for _, pos in ipairs(spec.safe or {}) do pos:sendMagicEffect(SpireBoss.WARN_SAFE) end
		for _, pos in ipairs(spec.hint or {}) do pos:sendMagicEffect(SpireBoss.WARN_SAFE) end
	end
	local rooted = 0
	if spec.root and boss and boss:getSpeed() > 0 then
		rooted = boss:getSpeed()
		boss:changeSpeed(-rooted)
	end
	draw()
	for t = SpireBoss.REDRAW_MS, ms - 400, SpireBoss.REDRAW_MS do
		addEvent(function()
			if Creature(bossId) then draw() end
		end, t)
	end
	local ok, err = pcall(function()
		if spec.danger and #spec.danger > 0 then SpireBoss.pilotNotify("danger", spec.danger, ms) end
		if spec.safe and #spec.safe > 0 then SpireBoss.pilotNotify("safe", spec.safe, ms) end
		if spec.hint and #spec.hint > 0 then SpireBoss.pilotNotify("safe", spec.hint, ms) end
	end)
	if not ok then
		logger.warn("[Spirebound] pilot notify: {}", tostring(err))
	end
	addEvent(function()
		local b = Creature(bossId)
		if not b then
			return
		end
		if rooted > 0 then
			b:changeSpeed(rooted)
		end
		local people, byName = {}, {}
		local seen = {}
		local function add(c)
			if c and c:isPlayer() and not seen[c:getId()] then
				seen[c:getId()] = true
				local p = c:getPosition()
				table.insert(people, { name = c:getName(), pos = { x = p.x, y = p.y, z = p.z } })
				byName[c:getName()] = c
			end
		end
		for _, pos in ipairs(spec.danger or {}) do
			local tile = Tile(pos)
			for _, c in ipairs(tile and tile:getCreatures() or {}) do add(c) end
			pos:sendMagicEffect(spec.effect or CONST_ME_HITAREA)
		end
		if spec.safe and #spec.safe > 0 and spec.victims then
			for _, c in ipairs(spec.victims() or {}) do add(c) end
		end
		local hit = SpireBoss.whoIsHit(spec.danger, spec.safe, people)
		SpireBoss.landing = true
		for _, name in ipairs(hit) do
			local c = byName[name]
			if c then
				pcall(doTargetCombatHealth, b, c, spec.type or COMBAT_PHYSICALDAMAGE, spec.min or 0, spec.max or 0,
					spec.type and CONST_ME_NONE or CONST_ME_DRAWBLOOD)
				if spec.effect and not (spec.danger and #spec.danger > 0) then c:getPosition():sendMagicEffect(spec.effect) end
			end
		end
		SpireBoss.landing = false
		if spec.onDone then
			spec.onDone(hit)
		end
	end, ms)
	return ms
end

-- Telegraphed hit on tiles (the older marks): now drawn and timed by SpireBoss.telegraph (the orange circle, at least
-- 1.8 s). opts (optional, FB1): { type = COMBAT_..., effect = CONST_ME_..., onDone = function(namesHit) } for a boss
-- whose marked hit is not a physical blow (the Sluice Warden's flood is water); hint = teal tiles (the safe lines)
function SpireBoss.markTiles(bossId, tiles, minDmg, maxDmg, minMs, opts)
	opts = opts or {}
	return SpireBoss.telegraph(bossId, { danger = tiles, min = minDmg, max = maxDmg,
		ms = math.max(SpireBoss.warningMs(math.max(math.abs(minDmg or 0), math.abs(maxDmg or 0))), minMs or 0),
		type = opts.type, effect = opts.effect, onDone = opts.onDone, hint = opts.hint })
end

function SpireBoss.spawn(name)
	local def = SpireBoss.defs[name]
	if not def or not WorldPoints[def.spawnPoint] then
		logger.error("[Spirebound] boss {} has no spawn point", name)
		return nil
	end
	local m = Game.createMonster(name, WorldPoints[def.spawnPoint], false, true)
	if m then
		SpireBoss.fights[m:getId()] = SpireBoss.newState()
	end
	return m
end
