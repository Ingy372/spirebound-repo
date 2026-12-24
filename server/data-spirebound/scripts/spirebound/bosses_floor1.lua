-- Floor 1 bosses (DESIGN.md 9.2): the Gate Hound (field boss at the Pass) and the Axe-Lord of the Stair (floor boss).
-- Uses lib/spirebound/bosses.lua and lib/spirebound/floors.lua.

local FLOOR = 1

-- Remove the boulders that seal a gate (positions come from the generated world_points.lua)
local function openGate(prefix)
	for name, pos in pairs(WorldPoints) do
		if name == prefix or name:sub(1, #prefix + 1) == prefix .. "_" then
			local tile = Tile(pos)
			local boulder = tile and tile:getItemById(1772)
			if boulder then
				boulder:remove()
				pos:sendMagicEffect(CONST_ME_POFF)
			end
		end
	end
end
SpireGates = { open = openGate }

-- MW1: the Gate Hound's howl strikes the ring two tiles round it, but not a tile hidden from it by a pillar (any solid
-- thing on the tile between: a pillar, a brazier, a wall): the hall's pillars are where a party shelters. (The pillars
-- block walking, not a thrown spear, so the engine's sight line would not see them.) `clear(from, to)` says whether the
-- tile is open to the howl; the tests pass their own.
local function half(v) -- the step halfway out, rounded away from the hound: (2, 1) has (1, 1) between
	return v > 0 and math.floor(v / 2 + 0.5) or -math.floor(-v / 2 + 0.5)
end
function SpireBoss.howlOpen(from, to)
	local mid = Tile(Position(from.x + half(to.x - from.x), from.y + half(to.y - from.y), from.z))
	return not (mid and mid:hasFlag(TILESTATE_BLOCKSOLID))
end
function SpireBoss.howlTiles(c, clear)
	clear = clear or SpireBoss.howlOpen
	local tiles = {}
	for dx = -2, 2 do
		for dy = -2, 2 do
			if math.max(math.abs(dx), math.abs(dy)) == 2 then
				local pos = Position(c.x + dx, c.y + dy, c.z)
				if clear(c, pos) then
					table.insert(tiles, pos)
				end
			end
		end
	end
	return tiles
end

-- The Gate Hound's four (boss mechanics design, 2026-12-23): the Howl (dodge), Lunge (get out of the lane), Scorch
-- Circle (close in) and Call the Pack (kill the wolves). Paid for by the random wolf calls going and his radius-2 bite
-- coming half as often (tools/gen_monsters.py), and no ordinary blow while Scorch Circle winds up. Numbers: BALANCE.md.
SpireBoss.HOUND = {
	HOWL_EVERY = 20, HOWL_MS = 2000, HOWL = { -120, -220 }, -- 1. the ring 2 tiles out; a pillar shelters you (MW1)
	LUNGE_EVERY = 15, LUNGE_MS = 2000, LUNGE = { -100, -180 }, LUNGE_MIN = 3, LUNGE_MAX = 8, -- 2. a lane to the furthest
	SCORCH_MS = 3000, SCORCH = { -90, -150 }, SCORCH_AT = { 0.50, 0.25 }, SCORCH_REACH = 5, -- 3. teal next to him
	PACK_AT = { 0.66, 0.33 }, PACK = 3, PACK_BONUS = 0.2, -- 4. three wolves; he hits 20% harder while one lives
}

-- Pure: the tiles from a to b in a straight line, a left out (Bresenham), stopping at the first tile clear() refuses
function SpireBoss.laneTiles(a, b, clear)
	local out = {}
	local x, y = a.x, a.y
	local dx, dy = math.abs(b.x - a.x), -math.abs(b.y - a.y)
	local sx, sy = a.x < b.x and 1 or -1, a.y < b.y and 1 or -1
	local err = dx + dy
	while x ~= b.x or y ~= b.y do
		local e2 = 2 * err
		if e2 >= dy then err = err + dy; x = x + sx end
		if e2 <= dx then err = err + dx; y = y + sy end
		local p = Position(x, y, a.z)
		if clear and not clear(p) then break end
		table.insert(out, p)
	end
	return out
end

-- Pure: how many wolves of the pack still stand (ids -> alive(id))
function SpireBoss.packAlive(ids, alive)
	local n = 0
	for _, id in ipairs(ids or {}) do
		if alive(id) then n = n + 1 end
	end
	return n
end

-- A boss's own damage bonus while something lives (the Gate Hound's pack): the enrage event multiplies by it
function SpireBoss.bonusOf(bossId)
	local st = SpireBoss.fights[bossId]
	if not st or not st.flags or not st.flags.pack then return 1 end
	local n = SpireBoss.packAlive(st.flags.pack, function(id) return Creature(id) ~= nil end)
	return n > 0 and (1 + SpireBoss.HOUND.PACK_BONUS) or 1
end

local function houndOpen(pos)
	local t = Tile(pos)
	return t and t:getGround() and not t:hasProperty(CONST_PROP_BLOCKSOLID) and not t:hasFlag(TILESTATE_FLOORCHANGE) and true or false
end

SpireBoss.houndTrace = {}
function SpireBoss.houndFire(boss, kind, target)
	local H, id, bp = SpireBoss.HOUND, boss:getId(), boss:getPosition()
	local function done(hit) SpireBoss.houndTrace[kind] = { hit = hit, at = os.time() } end
	if kind == "howl" then
		boss:say("The Gate Hound howls!", TALKTYPE_MONSTER_YELL) -- (the testers' party check reads this line; translated by the yell hook)
		SpireBoss.telegraph(id, { danger = SpireBoss.howlTiles(bp), ms = H.HOWL_MS, min = H.HOWL[1], max = H.HOWL[2],
			effect = CONST_ME_SOUND_RED, onDone = done })
	elseif kind == "lunge" then
		if not target then return end
		local lane = SpireBoss.laneTiles(bp, target:getPosition(), houndOpen)
		if #lane == 0 then return end
		local land = lane[math.max(1, #lane - 1)] -- he lands short of the one he leapt at
		SpireBoss.telegraph(id, { danger = lane, ms = H.LUNGE_MS, min = H.LUNGE[1], max = H.LUNGE[2], root = true,
			yell = "The Gate Hound crouches to spring!", effect = CONST_ME_DRAWBLOOD,
			onDone = function(hit)
				local b = Creature(id)
				if b and houndOpen(land) then b:teleportTo(land, true) end
				done(hit)
			end })
	elseif kind == "scorch" then
		local safe = {}
		for _, pos in ipairs(SpireBoss.squareAround(bp, 1)) do
			if (pos.x ~= bp.x or pos.y ~= bp.y) and houndOpen(pos) then table.insert(safe, pos) end
		end
		local reach = H.SCORCH_REACH
		SpireBoss.telegraph(id, { safe = safe, ms = H.SCORCH_MS, min = H.SCORCH[1], max = H.SCORCH[2], pause = true, root = true,
			type = COMBAT_FIREDAMAGE, effect = CONST_ME_FIREAREA, yell = "Fire wells up round the Gate Hound!",
			victims = function()
				local out = {}
				for _, c in ipairs(Game.getSpectators(bp, false, true, reach, reach, reach, reach)) do table.insert(out, c) end
				return out
			end, onDone = done })
	elseif kind == "pack" then
		local st = SpireBoss.fights[id]
		local gate = WorldPoints.gate_pass_1 or bp
		SpireBoss.yell(boss, "The Gate Hound calls its pack!")
		for i = 1, H.PACK do
			local w = Game.createMonster("Meadow Wolf", Position(gate.x + i - 2, gate.y + 2, gate.z), true, false)
			if w and st then
				st.flags.pack = st.flags.pack or {}
				table.insert(st.flags.pack, w:getId())
				local t = target or boss:getTarget()
				if t then w:setTarget(t) end
			end
		end
		done({})
	end
end

local function furthest(players, from, minD, maxD)
	local best, bd
	for _, pl in ipairs(players) do
		local d = from:getDistance(pl:getPosition())
		if d >= minD and d <= maxD and (not bd or d > bd) then best, bd = pl, d end
	end
	return best
end

function SpireBoss.houndMechanics(boss, state, now)
	local H, f = SpireBoss.HOUND, state.flags
	local id, bp = boss:getId(), boss:getPosition()
	local players = Game.getSpectators(WorldPoints.pass_arena, false, true, 12, 12, 12, 12)
	if #players == 0 then return end
	local hp = boss:getHealth() / boss:getMaxHealth()
	f.scorchDone, f.packDone = f.scorchDone or {}, f.packDone or {}
	for i, at in ipairs(H.PACK_AT) do
		if hp <= at and not f.packDone[i] then
			f.packDone[i] = true
			SpireBoss.houndFire(boss, "pack", boss:getTarget())
		end
	end
	if SpireBoss.windingUp(id) then return end
	for i, at in ipairs(H.SCORCH_AT) do
		if hp <= at and not f.scorchDone[i] then
			f.scorchDone[i] = true
			f.nextHowl = math.max(f.nextHowl or 0, now + 4)
			f.nextLunge = math.max(f.nextLunge or 0, now + 4)
			SpireBoss.houndFire(boss, "scorch")
			return
		end
	end
	if not f.nextHowl or now >= f.nextHowl then
		f.nextHowl = now + H.HOWL_EVERY
		f.nextLunge = math.max(f.nextLunge or 0, now + 3)
		SpireBoss.houndFire(boss, "howl")
		return
	end
	if not f.nextLunge then f.nextLunge = now + 8 end
	if now >= f.nextLunge then
		f.nextLunge = now + H.LUNGE_EVERY
		local far = furthest(players, bp, H.LUNGE_MIN, H.LUNGE_MAX)
		if far then SpireBoss.houndFire(boss, "lunge", far) end
	end
end

SpireBoss.register("Gate Hound", {
	floor = FLOOR, kind = "field", spawnPoint = "gate_hound_spawn",
	room = { nw = "pass_arena", radius = 12 },
	onThink = function(boss, state, now)
		SpireBoss.houndMechanics(boss, state, now)
	end,
	onFirstKill = function(credit, lastHit)
		if not Floors.onlyTesters(credit) and Floors.markFieldBoss(FLOOR, credit) then
			openGate("gate_pass")
			Game.broadcastMessage("The Gate Hound has fallen! The labyrinth of Floor 1 is open to all.", MESSAGE_EVENT_ADVANCE)
		end
	end,
	-- it comes back (10 minutes after a kill, SpireBoss.FIELD_RESPAWN): "Defeat the Gate Hound" is a step on every climber's Floor 1 path and pays
	-- its shards to everyone credited (gear progression spec; FLOOR1_REVIEW.md F1-46). The gate stays open for good.
	respawn = true,
})

-- The Axe-Lord's four (boss mechanics design, 2026-12-23; Jay: "things to dodge, times to move in closer to the boss,
-- times to move away"). No health or damage raise: each mechanic is paid for by the random marks coming every 8 s (was
-- 6) and by no melee or line attack while he winds up (SpireBoss.telegraph pause). Every number is in BALANCE.md.
SpireBoss.AXE = {
	CLEAVE_EVERY = 8, CLEAVE_MS = 2000, CLEAVE = { -150, -260 }, -- 1. Marked Cleave: a 3x3 under a random player
	CLOSER_MS = 3000, CLOSER = { -180, -280 }, CLOSER_R = 4, -- 2. Come Closer: teal within 4 of him (casters keep casting
	-- from it; was 2, and the back line crossed the hall), the rest of the hall is hit
	WHIRL_MS = 3000, WHIRL = { -250, -400 }, WHIRL_R = 2, -- 3. Whirl: orange within 2 of him
	CUT_MS = 2000, CUT = { -100, -160 }, CUT_WAVES = 2, CUT_GAP = 4, -- 4. The Stair Cut: diagonal stripes, two waves (was
	-- three at 200-320: with the enrage, the raid's wipe; one mistake must leave a level-30 caster alive)
	BIG_GAP = 25, -- seconds between big mechanics: phase 2 Come Closer, Whirl (each every 50 s); phase 3 Come Closer,
	-- Whirl, Stair Cut (each every 75 s). Was 15: the raid's eight at level 30 spent phase 2 walking in and out and lost
	-- two thirds of their damage
	FIRST_BIG = 5, -- the first big one comes this long after a phase starts
	CUT_NEAR = 7, -- stripes are drawn within this many tiles of a player (the hall is 28 by 22)
}

-- Pure: the tiles within r of c (a square), the centre included
function SpireBoss.squareAround(c, r)
	local out = {}
	for dx = -r, r do
		for dy = -r, r do
			table.insert(out, Position(c.x + dx, c.y + dy, c.z))
		end
	end
	return out
end

-- Pure: the Stair Cut's stripe of a tile in a wave: 0 is hit, 1 is the safe stripe (it is not hit next wave either)
function SpireBoss.cutStripe(x, y, wave)
	return (x + y + wave) % 3
end

-- Pure: which big mechanic comes next in this phase (step counts from 0)
function SpireBoss.axeBigOrder(phase, step)
	local order = phase >= 3 and { "closer", "whirl", "cut" } or { "closer", "whirl" }
	return order[(step % #order) + 1]
end

local function inRoom(pos, nw, se)
	return pos.x >= nw.x and pos.x <= se.x and pos.y >= nw.y and pos.y <= se.y and pos.z == nw.z
end

local function floorTile(pos)
	local t = Tile(pos)
	return t and t:getGround() and not t:hasProperty(CONST_PROP_BLOCKSOLID) and true or false
end

-- One of the four now (the fight's own timing calls it; the test copies' /axe fire too). target: the cleave's player.
-- SpireBoss.axeTrace[kind] = the names it hit, when it lands (the checks read it).
SpireBoss.axeTrace = {}
function SpireBoss.axeFire(boss, kind, target)
	local A, id = SpireBoss.AXE, boss:getId()
	local nw, se = WorldPoints["boss_room_floor1_nw"], WorldPoints["boss_room_floor1_se"]
	local function done(hit) SpireBoss.axeTrace[kind] = { hit = hit, at = os.time() } end
	if kind == "cleave" then
		local p = (target or boss):getPosition()
		local tiles = {}
		for _, pos in ipairs(SpireBoss.squareAround(p, 1)) do
			if floorTile(pos) then table.insert(tiles, pos) end
		end
		SpireBoss.telegraph(id, { danger = tiles, ms = A.CLEAVE_MS, min = A.CLEAVE[1], max = A.CLEAVE[2], onDone = done })
		return
	end
	local bp = boss:getPosition()
	if kind == "closer" then
		local safe = {}
		for _, pos in ipairs(SpireBoss.squareAround(bp, A.CLOSER_R)) do
			if (pos.x ~= bp.x or pos.y ~= bp.y) and floorTile(pos) then table.insert(safe, pos) end
		end
		SpireBoss.telegraph(id, { safe = safe, ms = A.CLOSER_MS, min = A.CLOSER[1], max = A.CLOSER[2], pause = true,
			root = true, yell = "Come closer!", effect = CONST_ME_GROUNDSHAKER,
			victims = function() return SpireBoss.playersInArea(nw, se) end, onDone = done })
	elseif kind == "whirl" then
		local danger = {}
		for _, pos in ipairs(SpireBoss.squareAround(bp, A.WHIRL_R)) do
			if floorTile(pos) then table.insert(danger, pos) end
		end
		SpireBoss.telegraph(id, { danger = danger, ms = A.WHIRL_MS, min = A.WHIRL[1], max = A.WHIRL[2], pause = true,
			root = true, yell = "Stand back from the blade!", effect = CONST_ME_HITAREA, onDone = done })
	else
		for wave = 0, A.CUT_WAVES - 1 do
			addEvent(function()
				local b = Creature(id)
				if not b then return end
				local danger, hint, seen = {}, {}, {}
				for _, pl in ipairs(SpireBoss.playersInArea(nw, se)) do
					for _, pos in ipairs(SpireBoss.squareAround(pl:getPosition(), A.CUT_NEAR)) do
						local k = pos.x .. ":" .. pos.y
						if not seen[k] and inRoom(pos, nw, se) and floorTile(pos) then
							seen[k] = true
							local s = SpireBoss.cutStripe(pos.x, pos.y, wave)
							if s == 0 then table.insert(danger, pos) elseif s == 1 then table.insert(hint, pos) end
						end
					end
				end
				SpireBoss.telegraph(id, { danger = danger, hint = hint, ms = A.CUT_MS, min = A.CUT[1], max = A.CUT[2],
					pause = true, yell = wave == 0 and "Down the stair!" or nil, effect = CONST_ME_HITAREA, onDone = done })
			end, wave * A.CUT_GAP * 1000)
		end
	end
end

function SpireBoss.axeLordMechanics(boss, state, now)
	local A, f = SpireBoss.AXE, state.flags
	local nw, se = WorldPoints["boss_room_floor1_nw"], WorldPoints["boss_room_floor1_se"]
	local players = SpireBoss.playersInArea(nw, se)
	if #players == 0 then
		return
	end
	local id = boss:getId()
	-- the big mechanics, from phase 2 on, one every BIG_GAP (25 s) in turn
	if state.phase >= 2 then
		if f.bigPhase ~= state.phase then
			f.bigPhase, f.nextBig = state.phase, now + A.FIRST_BIG
			f.bigStep = f.bigStep or 0
		end
		if now >= f.nextBig and not SpireBoss.windingUp(id) then
			f.nextBig = now + A.BIG_GAP
			local kind = SpireBoss.axeBigOrder(state.phase, f.bigStep)
			f.bigStep = f.bigStep + 1
			f.nextMark = math.max(f.nextMark or 0, now + 4) -- no cleave on top of a big one
			SpireBoss.axeFire(boss, kind)
			return
		end
	end
	-- 1. Marked Cleave: a 3x3 under a random player, every 8 s
	if (not f.nextMark or now >= f.nextMark) and not SpireBoss.windingUp(id) then
		f.nextMark = now + A.CLEAVE_EVERY
		SpireBoss.axeFire(boss, "cleave", players[math.random(#players)])
	end
end

SpireBoss.register("Axe-Lord of the Stair", {
	floor = FLOOR, kind = "floor", spawnPoint = "axe_lord_spawn",
	roomNW = "boss_room_floor1_nw", roomSE = "boss_room_floor1_se",
	onThink = function(boss, state, now)
		local hpPct = boss:getHealth() / boss:getMaxHealth()
		-- Phase 2 at 60%: summon four Sentinel guards (once; RV1: a raid boss, Q78); Come Closer and Whirl begin
		if state.phase == 1 and hpPct <= 0.60 then
			state.phase = 2
			SpireBoss.yell(boss, "Guards! To me!")
			for _ = 1, 4 do
				Game.createMonster("Ruin Sentinel", boss:getPosition(), true, false)
			end
		end
		-- Phase 3 below 25%: drops the axe, draws a long curved blade (the Stair Cut joins his big mechanics)
		if state.phase == 2 and hpPct <= 0.25 then
			state.phase = 3
			SpireBoss.yell(boss, "Enough! Face the blade!")
			local o = boss:getOutfit() -- the approved last-phase look (Jay, 2026-11-25: "Yep much better"): its own art
			o.lookType = 2207
			o.lookHead, o.lookBody, o.lookLegs, o.lookFeet, o.lookAddons = 0, 0, 0, 0, 0
			boss:setOutfit(o)
		end
		SpireBoss.axeLordMechanics(boss, state, now)
	end,
	onFirstKill = function(credit, lastHit, duration)
		if not Floors.onlyTesters(credit) and Floors.recordClear(FLOOR, credit, lastHit, duration) then
			openGate("gate_floor2")
			Floors.announceClear(FLOOR, credit)
			local town = SpireHouses.floorTown[FLOOR + 1]
			if town then
				local size = 0
				for _, h in ipairs(Game.getHouses()) do
					if h:getTown():getId() == town then size = size + 1 end
				end
				SpireHouses.startHeadStart(town, credit, size, os.time())
			end
			for _, name in ipairs(credit) do
				SpireBoss.grantTitle(name, Floors.titles[FLOOR])
			end
			if lastHit then
				SpireBoss.grantTitle(lastHit, "Last Blow (Floor " .. FLOOR .. ")")
			end
			if SpireFirstKill then -- FB8: the Last Blow Shard for the last hit (the boss glow was taken out, Q169)
				SpireFirstKill.grant(FLOOR, credit, lastHit)
			end
			for _, cid in ipairs(Game.getPlayers()) do
				cid:getPosition():sendMagicEffect(CONST_ME_FIREWORK_YELLOW)
			end
		end
	end,
	respawn = true,
	payEach = 1000, -- review A4-6: 10 platinum to each credited fighter's bank (the body keeps only a little)
	private = { spawn = "boss_private_floor1", nw = "boss_private_floor1_nw", se = "boss_private_floor1_se", door = "lab3_up" },
})

-- Wiring --------------------------------------------------------------

local health = CreatureEvent("SpireBossHealth")
function health.onHealthChange(creature, attacker, primaryDamage, primaryType, secondaryDamage, secondaryType, origin)
	local state = SpireBoss.fights[creature:getId()]
	local player = attacker and (attacker:getPlayer() or (attacker:getMaster() and attacker:getMaster():getPlayer()))
	if state and player and primaryType ~= COMBAT_HEALING then
		local now = os.time()
		if not state.started then
			state.started = now
		end
		-- the engine hands most hits over as negative numbers and some spells as positive ones: count the size of the
		-- hit (2026-11-26: summing the signs cancelled out and the Gate Hound credited nobody)
		SpireBoss.recordHit(state, player:getName(), math.abs(primaryDamage) + math.abs(secondaryDamage), now)
	end
	return primaryDamage, primaryType, secondaryDamage, secondaryType
end
health:register()

-- A fight given up: the boss heals and forgets it (a private hall empties instead)
local function resetFight(creature, def, state)
	if state.private then -- a private fight that was abandoned: the hall empties
		SpireBoss.privateBusy[def.floor] = nil
		SpireBoss.fights[creature:getId()] = nil
		creature:remove()
		return
	end
	creature:addHealth(creature:getMaxHealth())
	SpireBoss.fights[creature:getId()] = SpireBoss.newState()
	creature:say("The " .. creature:getName() .. " recovers.", TALKTYPE_MONSTER_SAY)
end

local think = CreatureEvent("SpireBossThink")
function think.onThink(creature, interval)
	local def = SpireBoss.defs[creature:getName()]
	local state = SpireBoss.fights[creature:getId()]
	if not def or not state then
		return true
	end
	local now = os.time()
	state.lastThink = now
	local players
	local nwName, seName = state.roomNW or def.roomNW, state.roomSE or def.roomSE
	if nwName then
		players = SpireBoss.playersInArea(WorldPoints[nwName], WorldPoints[seName])
	else
		local c = WorldPoints[def.room.nw]
		players = Game.getSpectators(c, false, true, def.room.radius, def.room.radius, def.room.radius, def.room.radius)
	end
	local out = WorldPoints.lab3_up and Position(WorldPoints.lab3_up.x + 1, WorldPoints.lab3_up.y, WorldPoints.lab3_up.z)
	-- (Q13, 2026-11-27: no calendar gate; the hall opens once the Stair Key is earned)
	-- 20 players at most: the latest to arrive are sent back out
	state.arrived = state.arrived or {}
	for _, p in ipairs(players) do
		state.arrived[p:getName()] = state.arrived[p:getName()] or now
	end
	if #players > SpireBoss.ROOM_CAP and out then
		table.sort(players, function(a, b)
			return state.arrived[a:getName()] < state.arrived[b:getName()]
		end)
		for i = SpireBoss.ROOM_CAP + 1, #players do
			players[i]:teleportTo(out)
			players[i]:sendCancelMessage("The hall holds " .. SpireBoss.ROOM_CAP .. " climbers at most.")
		end
	end
	-- headcount for enrage: the most players present at any time (more arrivals shorten the timer)
	if state.started then
		state.headcount = math.max(state.headcount, math.min(#players, SpireBoss.ROOM_CAP))
	end
	if SpireBoss.shouldReset(state, now, #players) then
		resetFight(creature, def, state)
		return true
	end
	if def.onThink and state.started then
		def.onThink(creature, state, now)
	end
	return true
end
think:register()

-- A monster only thinks while a player is near it, so when everyone walks away from a fight (or dies in it) the reset
-- above never runs and the boss stays wounded until someone returns, who then finds it half dead (AI2d3, 2026-12-22).
-- Every 10 seconds, a boss whose own think has gone quiet is checked here the same way, as a room with nobody in it.
SpireBoss.IDLE_CHECK = 10
local idle = GlobalEvent("SpireBossIdleReset")
function idle.onThink(interval)
	local now = os.time()
	for cid, state in pairs(SpireBoss.fights) do
		local creature = Creature(cid)
		local def = creature and SpireBoss.defs[creature:getName()]
		if def and state.started and now - (state.lastThink or 0) >= SpireBoss.IDLE_CHECK
			and SpireBoss.shouldReset(state, now, 0) then
			local name = creature:getName()
			local ok, err = pcall(resetFight, creature, def, state)
			if not ok then
				logger.error("[Spirebound] boss idle reset failed: {}", tostring(err))
			else
				logger.info("[Spirebound] {} recovered: its fight was abandoned", name)
			end
		end
	end
	return true
end
idle:interval(SpireBoss.IDLE_CHECK * 1000)
idle:register()

local death = CreatureEvent("SpireBossDeath")
function death.onDeath(creature, corpse, killer, mostDamageKiller, unjustified, mostDamageUnjustified)
	local def = SpireBoss.defs[creature:getName()]
	local state = SpireBoss.fights[creature:getId()]
	SpireBoss.fights[creature:getId()] = nil
	if not def then
		return true
	end
	local now = os.time()
	local summoned = SpireHouses and SpireHouses.summoned and SpireHouses.summoned[creature:getId()]
	if summoned then
		SpireHouses.summoned[creature:getId()] = nil
	end
	if not state then -- the fight record was lost (a script reload), or a house summon: credit from the engine's damage map
		state = SpireBoss.stateFromDamageMap(creature:getDamageMap(), function(cid)
			local c = Creature(cid)
			local p = c and (c:getPlayer() or (c:getMaster() and c:getMaster():getPlayer()))
			return p and p:getName() or nil
		end, now)
		if not summoned then
			logger.error("[Spirebound] {} died with no fight record (scripts reloaded?): credit rebuilt from the damage map", creature:getName())
		end
	end
	if summoned then -- a house Summoning Circle's copy (houses.lua !summon): as a private repeat, never a world kill
		local credit = SpireBoss.credited(state, now, SpireBoss.minShare(def.kind))
		SpireBoss.lastCredit = { boss = creature:getName(), names = credit, summoned = true }
		SpireGear.grantBoss(creature:getName(), credit)
		if def.payEach then
			SpireBoss.payCredited(credit, def.payEach, creature:getName())
		end
		for _, name in ipairs(credit) do -- helpers share the 20-hour lock the summoner took (offline ones too)
			SpireBoss.lockFor(name, def.floor or 1, now)
			SpireHouses.awardSigil(name, creature:getName())
		end
		logger.info("[Spirebound] summoned {} killed; credit: {}", creature:getName(), table.concat(credit, ", "))
		return true
	end
	-- QA19: the first Axe-Lord kill caps each guild at 10 of the 20 places
	local capped = def.kind == "floor" and def.floor == 1 and not state.private and not Floors.isOpen(2)
	local credit = SpireBoss.credited(state, now, SpireBoss.minShare(def.kind), capped and SpireBoss.guildOf or nil,
		capped and SpireBoss.FIRST_KILL_GUILD_CAP or nil)
	SpireBoss.lastCredit = { boss = creature:getName(), names = credit, capped = capped } -- read by the GM log and tests
	SpireGear.grantBoss(creature:getName(), credit) -- gear progression: shards and the awakening for every credited fighter
	if SpireAscension and SpireAscension.onBossDeath then -- WA6: off until the real Floor 2 boss (SpireAscension.LIVE)
		local ok, err = pcall(SpireAscension.onBossDeath, creature, def.floor, credit)
		if not ok then
			logger.error("[Spirebound] ascension at {} failed: {}", creature:getName(), tostring(err))
		end
	end
	if SpireFirstClimb and SpireFirstClimb.onBossKill then
		SpireFirstClimb.onBossKill(creature:getName(), credit) -- FD1: the Last Page (chapter 8)
	end
	if SpireHighrest and SpireHighrest.onBossKill then
		SpireHighrest.onBossKill(creature:getName(), credit) -- HL5: the Herd Road's Horn Brute and Crowned Aurochs
	end
	if SpireMounts then -- HL10: the Crowned Calf, and the day riding opens (the Axe-Lord's first fall)
		pcall(SpireMounts.onBossKill, creature:getName(), credit)
		if SpireMounts.onAxeLord then
			SpireMounts.onAxeLord(creature:getName())
		end
	end
	local lastHit = nil
	if killer then
		local kp = killer:getPlayer() or (killer:getMaster() and killer:getMaster():getPlayer())
		lastHit = kp and kp:getName() or nil
	end
	-- exploit review 2026-12-23: the Last Blow (its title and shard) goes only to someone credited with the fight, never
	-- to a stranger who waited by the first kill to land the final hit
	if lastHit and not table.contains(credit, lastHit) then
		lastHit = nil
	end
	logger.info("[Spirebound] {} killed; credit: {}; last hit: {}", creature:getName(), table.concat(credit, ", "), tostring(lastHit))
	if def.payEach then
		SpireBoss.payCredited(credit, def.payEach, creature:getName())
	end
	if state.private then -- a private repeat kill: lock the party out for 20 hours, no world-first actions
		SpireBoss.privateBusy[def.floor] = nil
		-- every member and everyone credited, online or not (exploit review CR8: a member who logged out after their last
		-- hit was paid at login and never locked)
		local locked = {}
		for _, list in ipairs({ state.private.members, credit }) do
			for _, name in ipairs(list) do
				if not locked[name] then
					locked[name] = true
					SpireBoss.lockFor(name, def.floor, now)
					local p = Player(name)
					if p then
						p:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Private victory! You may face this hall alone again in 20 hours.")
					end
				end
			end
		end
		for _, name in ipairs(credit) do
			SpireHouses.awardSigil(name, creature:getName())
		end
		return true
	end
	def.onFirstKill(credit, lastHit, state.started and (now - state.started) or 0)
	for _, name in ipairs(credit) do
		SpireHouses.awardSigil(name, creature:getName())
	end
	if def.respawn then
		local name = creature:getName()
		addEvent(function()
			SpireBoss.spawn(name)
		end, SpireBoss.respawnSeconds(def.kind) * 1000)
	end
	return true
end
death:register()

-- Enrage: bosses hit harder after the enrage timer (applies to damage players take from a boss)
SpireBoss.HEAL_REACH = 15 -- a healer this near the boss (any boss room fits in it) has its heals counted
SpireBoss.resolveMarks() -- (everything in lib/ is loaded by now: the bosses' own marks if spells.lua names them)

local enrage = CreatureEvent("SpireBossEnrage")
function enrage.onHealthChange(creature, attacker, primaryDamage, primaryType, secondaryDamage, secondaryType, origin)
	local state = attacker and SpireBoss.fights[attacker:getId()]
	local now = os.time()
	if primaryType == COMBAT_HEALING and attacker and attacker:isPlayer() and creature:isPlayer() then
		-- healing a fighter counts toward the healer's credit in that fight (R9). Exploit review 2026-12-23: only the
		-- health it really gives back (a potion on a player at full health counted in full), and only from a healer near
		-- that boss (a fighter who had walked to town was topped up there to farm the credit)
		local healed = math.min(math.abs(primaryDamage), math.max(0, creature:getMaxHealth() - creature:getHealth()))
		local hp = attacker:getPosition()
		for cid, st in pairs(SpireBoss.fights) do
			local h = st.started and st.hits[creature:getName()]
			local boss = Creature(cid)
			local near = boss and boss:getPosition().z == hp.z and boss:getPosition():getDistance(hp) <= SpireBoss.HEAL_REACH
			if h and near and healed > 0 and now - h.last <= SpireBoss.CREDIT_WINDOW then
				SpireBoss.recordHit(st, attacker:getName(), healed, now)
			end
		end
	end
	-- a boss winding up a telegraphed mechanic does not also land its ordinary blows (the mechanic is paid for by them;
	-- design docs/superpowers/specs/2026-12-23-boss-mechanics-floors-1-2-design.md); the mechanic's own blow still lands
	if attacker and attacker:isMonster() and primaryType ~= COMBAT_HEALING and creature:isPlayer() and not SpireBoss.landing
		and SpireBoss.windingUp(attacker:getId()) then
		return 0, primaryType, 0, secondaryType
	end
	if state and primaryType ~= COMBAT_HEALING and creature:isPlayer() then
		-- soaking the boss's hits counts half (R9)
		SpireBoss.recordHit(state, creature:getName(), math.floor((math.abs(primaryDamage) + math.abs(secondaryDamage)) * SpireBoss.TAKEN_WEIGHT), now)
	end
	if state and primaryType ~= COMBAT_HEALING then
		-- the enrage grows the boss's ordinary blows, never a warned mechanic's (those are dodged, and a mistake must be
		-- survivable however long the fight ran)
		local mult = (SpireBoss.landing and 1 or SpireBoss.enrageMultiplier(state, os.time())) * SpireBoss.bonusOf(attacker:getId())
		if mult ~= 1 then
			primaryDamage = math.floor(primaryDamage * mult)
			secondaryDamage = math.floor(secondaryDamage * mult)
		end
	end
	return primaryDamage, primaryType, secondaryDamage, secondaryType
end
enrage:register()

-- The private hall's 20-hour lock for a character, now if online, else at their next login (CR8)
SpireBoss.LOCK_PENDING = "spirebound-bosslock-pending"
function SpireBoss.lockFor(name, floor, when)
	local p = Player(name)
	if p then
		p:kv():scoped("spirebound-bosslock"):set(tostring(floor), when)
	else
		kv.scoped(SpireBoss.LOCK_PENDING):set(name .. ":" .. floor, when)
	end
end

function SpireBoss.applyPendingLocks(player)
	local store, name = kv.scoped(SpireBoss.LOCK_PENDING), player:getName()
	for floor = 1, 10 do
		local when = store:get(name .. ":" .. floor)
		if when then
			local mine = player:kv():scoped("spirebound-bosslock")
			mine:set(tostring(floor), math.max(tonumber(mine:get(tostring(floor))) or 0, tonumber(when) or 0))
			store:remove(name .. ":" .. floor)
		end
	end
end

local login = CreatureEvent("SpireBossLogin")
function login.onLogin(player)
	player:registerEvent("SpireBossEnrage")
	SpireBoss.applyPending(player) -- titles earned while offline
	SpireBoss.applyPendingLocks(player) -- a private hall's lock taken while offline
	return true
end
login:register()

-- Private repeat kills (R9): after a floor is cleared, a party of 1-5 can fight its boss in a hall of its own,
-- once per character every 20 hours. The party leader says !private at the top of the labyrinth.
SpireBoss.privateBusy = SpireBoss.privateBusy or {}
local private = TalkAction("!private")
function private.onSay(player, words, param)
	local floor, def, name = nil, nil, nil
	for n, d in pairs(SpireBoss.defs) do
		if d.private and WorldPoints[d.private.door] and player:getPosition():getDistance(WorldPoints[d.private.door]) <= 4
			and player:getPosition().z == WorldPoints[d.private.door].z then
			floor, def, name = d.floor, d, n
		end
	end
	if not def then
		player:sendCancelMessage("Say !private at the top of a labyrinth, by the way into the boss hall.")
		return false
	end
	local party = player:getParty()
	local members = { player }
	if party then
		if party:getLeader() ~= player then
			player:sendCancelMessage("Only the party leader can open the private hall.")
			return false
		end
		for _, m in ipairs(party:getMembers()) do
			table.insert(members, m)
		end
	end
	-- tester 2026-11-26 (Q92 assumed): the private hall needs the Stair Key too, for every member, like the public hall
	if floor == 1 then
		for _, m in ipairs(members) do
			if not SpireStairKey.has(m) then
				player:sendCancelMessage(m:getName() .. " has no Stair Key: " .. SpireStairKey.missingText(m))
				return false
			end
		end
	end
	local now, list, near = os.time(), {}, true
	for _, m in ipairs(members) do
		table.insert(list, { name = m:getName(), lockedAt = m:kv():scoped("spirebound-bosslock"):get(tostring(floor)) })
		if m:getPosition():getDistance(player:getPosition()) > 5 or m:getPosition().z ~= player:getPosition().z then
			near = false
		end
	end
	local ok, why = SpireBoss.privateCheck(list, near, Floors.isOpen(floor + 1), SpireBoss.privateBusy[floor] ~= nil, now)
	if not ok then
		player:sendCancelMessage(why)
		return false
	end
	local boss = Game.createMonster(name, WorldPoints[def.private.spawn], false, true)
	if not boss then
		player:sendCancelMessage("The private hall could not be prepared. Try again.")
		return false
	end
	local st = SpireBoss.newState()
	st.private = { floor = floor, members = {} }
	st.roomNW, st.roomSE = def.private.nw, def.private.se
	st.started = now
	st.lastPlayerDamage = now
	SpireBoss.fights[boss:getId()] = st
	SpireBoss.privateBusy[floor] = boss:getId()
	local entry = WorldPoints[def.private.spawn]
	for i, m in ipairs(members) do
		table.insert(st.private.members, m:getName())
		m:teleportTo(Position(entry.x - 2 + (i - 1), entry.y + 8, entry.z))
		m:sendTextMessage(MESSAGE_EVENT_ADVANCE, "The private hall seals behind your party.")
	end
	return false
end
private:groupType("normal")
private:register()

-- Startup: open gates that are already open, spawn bosses that should exist
local startup = GlobalEvent("SpireFloor1Startup")
function startup.onStartup()
	if Floors.isLabyrinthOpen(FLOOR) then
		openGate("gate_pass")
	end
	SpireBoss.spawn("Gate Hound") -- always: it guards the Pass even after the gate is open (F1-46)
	if Floors.isOpen(FLOOR + 1) then
		openGate("gate_floor2")
	end
	SpireBoss.spawn("Axe-Lord of the Stair")
	return true
end
startup:register()

-- a fighter who fell before the boss did gets their share on the next login (lib/spirebound/gear.lua)
local pendingLogin = CreatureEvent("SpireBossPendingLogin")
function pendingLogin.onLogin(player)
	addEvent(function(pid)
		local p = Player(pid)
		if p then
			SpireGear.collectPending(p)
		end
	end, 2000, player:getId())
	return true
end
pendingLogin:register()
