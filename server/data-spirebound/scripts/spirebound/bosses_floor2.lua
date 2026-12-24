-- Floor 2's bosses by hand (roadmap HL7; plan docs/superpowers/specs/2026-12-07-floor2-plan.md): the Horn Brute (field
-- boss at the Pass) and the Crowned Aurochs (floor boss). They replace the shared "stomp" and "charge" patterns of
-- bosses_floors.lua for this floor (SpireFloorBosses[2].handMade). Numbers for their bodies: tools/floor2_monsters.py.
-- Uses lib/spirebound/bosses.lua (credit, enrage, resets, telegraphed tiles) and lib/spirebound/floors.lua.
--
-- What each fight teaches (so a party can learn it):
--   Horn Brute     - "lowers its horns at <name>": a red lane shows; step out of it. A charge that ends in a wall or a
--                    tree stuns the Brute for a few seconds and it takes half again as much damage: stand with a wall
--                    behind you and bait it. "rears up": everyone gets a red square round them; stand apart, or the
--                    squares overlap and you are hit twice. At 70% and 35% it calls the herd (grazers run in).
--   Crowned Aurochs - Phase 1: a horn sweep in front of it (don't stand by the tank) and a wide crowned charge at the
--                    furthest climber that stops at the first wall or pillar in its way (hide behind one).
--                    Phase 2 (65%): two Herd Bulls come; while one lives the Aurochs takes half damage (green shimmer):
--                    kill the bulls. Stampedes cross the hall in bands with safe rows between: find a safe row.
--                    Phase 3 (30%): the crown cracks. Quake rings roll outward from it, one ring at a time: step in
--                    behind a passing ring. Charges come back, faster.
--
-- ARENA NOTES FOR HL4 (maps/floor2_spire.py; this script works in today's box arena and bare hall too):
--   Pass arena: about 24 x 20, open floor with three or four solid things to bait a charge into (boulders, a broken
--     wall stub, a dead tree), at least 4 tiles from the arena's middle, and no clutter that blocks the lanes between
--     them. The arena's named point stays "f2_pass_arena" (its middle) and the spawn "f2_field_spawn".
--   Aurochs hall: keep "f2_boss_nw"/"f2_boss_se" round the floor; 4 to 6 pillars (1 tile, solid) spread through the
--     middle so a climber can always reach the shadow of one within 3 steps; rows free of pillars along the walls so
--     the stampede's safe rows are reachable; no stairs or teleports inside the floor rectangle.

local FLOOR = 2
local F2 = SpireF2Bosses or {}
SpireF2Bosses = F2

F2.HERD_CAP = 8 -- the Brute never has more than this many grazers out at once

-- Damage of each telegraphed hit (min, max). At level 50 a caster has about 500 health and a Vanguard about 900.
-- Every one of these is avoidable; only the stamp hits twice where squares overlap.
-- Every warned hit on Floor 2 waits at least this long between its red tiles and the hit (lead's call after the third
-- walk, 2026-12-08: the Horn Brute's stamp gave 0.6 s, shorter than two steps). Damage is unchanged.
F2.WARN_MS = 2000 -- boss mechanics (2026-12-23): 2.0 s for every warned hit here (was 1 s)

F2.DMG = {
	brute_charge = { -240, -380 }, brute_stamp = { -140, -220 },
	sweep = { -200, -320 }, aurochs_charge = { -300, -460 }, stampede = { -260, -400 }, ring = { -180, -240 },
	rush_in = { -160, -240 }, shadow = { -200, -300 }, -- boss mechanics (2026-12-23): Bull Rush In, Crown's Shadow
}

-- Can a charge run onto this tile? (ground, not solid, no stairs or teleports)
function F2.open(pos)
	local t = Tile(pos)
	if not t or not t:getGround() or t:hasProperty(CONST_PROP_BLOCKSOLID) then
		return false
	end
	return not t:hasFlag(TILESTATE_FLOORCHANGE) and not t:hasFlag(TILESTATE_TELEPORT)
end

local function step(from, to)
	local dx = to.x == from.x and 0 or (to.x > from.x and 1 or -1)
	local dy = to.y == from.y and 0 or (to.y > from.y and 1 or -1)
	if dx == 0 and dy == 0 then
		dy = 1
	end
	return dx, dy
end

-- Pure (isOpen may be given): the lane a charge runs from `from` toward `to`, up to len tiles. It stops before the first
-- blocked tile. Returns tiles, blocked (true when a wall or pillar ended it early).
function F2.lane(from, to, len, isOpen)
	isOpen = isOpen or F2.open
	local dx, dy = step(from, to)
	local tiles = {}
	for i = 1, len do
		local p = Position(from.x + dx * i, from.y + dy * i, from.z)
		if not isOpen(p) then
			return tiles, true
		end
		table.insert(tiles, p)
	end
	return tiles, false
end

-- Pure: a three-wide lane; each of its three columns stops at its own first blocked tile (a pillar shadows the column
-- behind it). Returns all tiles and the middle column (the path the Aurochs runs).
function F2.wideLane(from, to, len, isOpen)
	local dx, dy = step(from, to)
	local sides
	if dx ~= 0 and dy ~= 0 then
		sides = { { 0, 0 }, { dx, 0 }, { 0, dy } }
	elseif dx ~= 0 then
		sides = { { 0, 0 }, { 0, -1 }, { 0, 1 } }
	else
		sides = { { 0, 0 }, { -1, 0 }, { 1, 0 } }
	end
	local all, middle = {}, nil
	for i, o in ipairs(sides) do
		local start = Position(from.x + o[1], from.y + o[2], from.z)
		local col = F2.lane(start, Position(start.x + dx, start.y + dy, start.z), len, isOpen)
		if i == 1 then
			middle = col
		end
		for _, p in ipairs(col) do
			table.insert(all, p)
		end
	end
	return all, middle
end

-- Pure: the 3 x 3 square round each position, each tile once. Round 7 (2026-12-08): until now a tile where two squares
-- overlapped was listed twice and hit twice, and a level 45 Healer (about 365 health) died to two stamp hits (149 and
-- 156) in one warning; two hits of up to 220 could kill one from full. Standing together still costs: the squares
-- join into one wider patch that is harder to step out of.
function F2.stampTiles(positions)
	local t, seen = {}, {}
	for _, c in ipairs(positions) do
		for dx = -1, 1 do
			for dy = -1, 1 do
				local k = (c.x + dx) .. ":" .. (c.y + dy) .. ":" .. c.z
				if not seen[k] then
					seen[k] = true
					table.insert(t, Position(c.x + dx, c.y + dy, c.z))
				end
			end
		end
	end
	return t
end

-- Pure: the ring of tiles at distance r round c
function F2.ring(c, r)
	local t = {}
	for dx = -r, r do
		for dy = -r, r do
			if math.max(math.abs(dx), math.abs(dy)) == r then
				table.insert(t, Position(c.x + dx, c.y + dy, c.z))
			end
		end
	end
	return t
end

-- Pure: the stampede's bands across lo..hi (rows or columns). The range is cut into stretches of 5; in each one a band
-- of 2 starts at roll(4) (0..3), so every stretch keeps at least 3 safe lines. roll(n) returns 0..n-1.
function F2.stampedeBands(lo, hi, roll)
	local bands = {}
	local s = lo
	while s + 4 <= hi do
		local a = s + roll(4)
		table.insert(bands, { a, a + 1 })
		s = s + 5
	end
	return bands
end

-- Pure: how much of a hit the boss takes. flags = its fight flags; herdAlive = Herd Bulls standing by it.
function F2.damageTaken(name, flags, now, herdAlive)
	if name == "Horn Brute" and flags.stunnedUntil and now < flags.stunnedUntil then
		return 1.5 -- dazed after running into a wall
	end
	if name == "Crowned Aurochs" and (herdAlive or 0) > 0 then
		return 0.5 -- its herd shields it
	end
	return 1.0
end

local function every(state, key, seconds, now)
	if not state.flags[key] or now >= state.flags[key] then
		state.flags[key] = now + seconds
		return true
	end
	return false
end

local function arenaPlayers()
	local c = WorldPoints["f2_pass_arena"]
	local out = {}
	for _, p in ipairs(Game.getSpectators(c, false, true, 12, 12, 12, 12)) do
		if p:getPosition().z == c.z then
			table.insert(out, p)
		end
	end
	return out
end
F2.arenaPlayers = arenaPlayers

local function hallPlayers()
	return SpireBoss.playersInArea(WorldPoints["f2_boss_nw"], WorldPoints["f2_boss_se"])
end
F2.hallPlayers = hallPlayers

local function farthest(boss, players, minDist)
	local bp, best, far = boss:getPosition(), -1, nil
	for _, p in ipairs(players) do
		local d = bp:getDistance(p:getPosition())
		if d > best and d >= (minDist or 0) then
			best, far = d, p
		end
	end
	return far
end

-- The boss runs along its lane tile by tile once the hit lands, stepping over anyone it tramples.
local function rush(bossId, tiles, onDone)
	local i = 0
	local function go()
		local b = Creature(bossId)
		if not b then
			return
		end
		i = i + 1
		if i > #tiles then
			if onDone then
				onDone(b)
			end
			return
		end
		local t = Tile(tiles[i])
		if t and t:getCreatureCount() == 0 then
			b:teleportTo(tiles[i], true)
		end
		addEvent(go, 60)
	end
	go()
end

local function trace(state, kind, info)
	state.flags.trace = state.flags.trace or {}
	info = info or {}
	info.kind = kind
	table.insert(state.flags.trace, info)
	if #state.flags.trace > 20 then
		table.remove(state.flags.trace, 1)
	end
	state.flags.last = info
end

-- ------------------------------------------------------------------ the Horn Brute

-- Stunned: rooted where it stands and takes half again as much damage for `seconds`
function F2.stun(boss, state, seconds, now)
	state.flags.stunnedUntil = now + seconds
	local slow = boss:getSpeed()
	if slow > 0 then
		boss:changeSpeed(-slow)
		state.flags.rooted = (state.flags.rooted or 0) + slow
	end
	boss:say("The Horn Brute crashes into the rock and staggers!", TALKTYPE_MONSTER_YELL)
	boss:getPosition():sendMagicEffect(CONST_ME_STUN)
	trace(state, "stunned", { seconds = seconds })
	local id = boss:getId()
	addEvent(function()
		local b, st = Creature(id), SpireBoss.fights[id]
		if b and st and st.flags.rooted then
			b:changeSpeed(st.flags.rooted)
			st.flags.rooted = nil
		end
	end, seconds * 1000)
end

-- The end of a charge (run by the timer once the hit lands; the in-game test calls it straight away)
function F2.landBruteCharge(boss, state, blocked, now)
	if blocked then
		F2.stun(boss, state, 5, now)
	else
		boss:say("The Horn Brute skids to a halt and snorts.", TALKTYPE_MONSTER_SAY)
		trace(state, "unharmed")
	end
end

function F2.bruteCharge(boss, state, target, now)
	local tiles, blocked = F2.lane(boss:getPosition(), target:getPosition(), 10)
	if #tiles == 0 then
		return nil
	end
	local d = F2.DMG.brute_charge
	boss:say("The Horn Brute lowers its horns at " .. target:getName() .. "!", TALKTYPE_MONSTER_YELL)
	SpireBoss.markTiles(boss:getId(), tiles, d[1], d[2], F2.WARN_MS)
	state.flags.busyUntil = now + 3
	trace(state, "charge", { tiles = #tiles, blocked = blocked, target = target:getName() })
	local id = boss:getId()
	addEvent(function()
		rush(id, tiles, function(b)
			local st = SpireBoss.fights[id]
			if st then
				F2.landBruteCharge(b, st, blocked, os.time())
			end
		end)
	end, SpireBoss.markWarningMs(tiles, d[1], d[2], F2.WARN_MS))
	return tiles, blocked
end

-- "rears up": a 3 x 3 square round everyone in the arena, orange for 2.0 s (boss mechanics, 2026-12-23: was 1.2 s of
-- yell and then 1 s of red smoke)
function F2.bruteStamp(boss, state, now)
	boss:say("The Horn Brute rears up! Spread out!", TALKTYPE_MONSTER_YELL)
	boss:getPosition():sendMagicEffect(CONST_ME_GROUNDSHAKER)
	trace(state, "stamp")
	local at = {}
	for _, p in ipairs(arenaPlayers()) do
		table.insert(at, p:getPosition())
	end
	if #at > 0 then
		local d = F2.DMG.brute_stamp
		SpireBoss.markTiles(boss:getId(), F2.stampTiles(at), d[1], d[2], F2.WARN_MS)
	end
end

-- Pure: the tiles within r of c (the centre left out) that open() allows: the teal ring of a "get in close" mechanic
function F2.closeRing(c, r, open)
	local out = {}
	for dx = -r, r do
		for dy = -r, r do
			local p = Position(c.x + dx, c.y + dy, c.z)
			if (dx ~= 0 or dy ~= 0) and (not open or open(p)) then table.insert(out, p) end
		end
	end
	return out
end

-- Bull Rush In (boss mechanics, 2026-12-23; at 50% and 20%): teal on the tiles within 2 of him for 3.0 s, then his horns
-- sweep everyone in the arena who is not on one. He stands still and lands no ordinary blow while it winds up.
F2.RUSH_IN_AT = { 0.50, 0.20 }
F2.RUSH_IN_MS = 3000
function F2.bruteRushIn(boss, state, now)
	local d = F2.DMG.rush_in
	trace(state, "rushin")
	state.flags.busyUntil = now + 4
	return SpireBoss.telegraph(boss:getId(), { safe = F2.closeRing(boss:getPosition(), 2, F2.open), ms = F2.RUSH_IN_MS,
		min = d[1], max = d[2], pause = true, root = true, yell = "The Horn Brute paws the ground! Get in close!",
		effect = CONST_ME_GROUNDSHAKER, victims = arenaPlayers,
		onDone = function(hit) state.flags.lastRushIn = hit end })
end

function F2.callHerd(boss, state, count)
	state.flags.herd = state.flags.herd or {}
	local alive = {}
	for _, cid in ipairs(state.flags.herd) do
		if Creature(cid) then
			table.insert(alive, cid)
		end
	end
	local c = WorldPoints["f2_pass_arena"] or boss:getPosition()
	local made = 0
	for i = 1, count do
		if #alive >= F2.HERD_CAP then
			break
		end
		local a = math.random() * 2 * math.pi
		local p = Position(c.x + math.floor(9 * math.cos(a) + 0.5), c.y + math.floor(7 * math.sin(a) + 0.5), c.z)
		local m = Game.createMonster("Horned Grazer", p, true, false)
		if m then
			table.insert(alive, m:getId())
			m:getPosition():sendMagicEffect(CONST_ME_POFF)
			made = made + 1
		end
	end
	state.flags.herd = alive
	boss:say("The Horn Brute bellows! The herd comes running!", TALKTYPE_MONSTER_YELL)
	trace(state, "herd", { made = made })
	return made
end

function F2.bruteThink(boss, state, now)
	local hp = boss:getHealth() / boss:getMaxHealth()
	state.flags.nextCharge = state.flags.nextCharge or (now + 6)
	state.flags.nextStamp = state.flags.nextStamp or (now + 12)
	if not state.flags.herd1 and hp <= 0.70 then
		state.flags.herd1 = true
		F2.callHerd(boss, state, 3)
	end
	if not state.flags.herd2 and hp <= 0.35 then
		state.flags.herd2 = true
		F2.callHerd(boss, state, 4)
		boss:changeSpeed(40)
		boss:say("The Horn Brute's eyes go red!", TALKTYPE_MONSTER_YELL)
		trace(state, "frenzy")
	end
	if state.flags.stunnedUntil and now < state.flags.stunnedUntil then
		boss:getPosition():sendMagicEffect(CONST_ME_STUN)
		return
	end
	if state.flags.busyUntil and now < state.flags.busyUntil then
		return
	end
	local ps = arenaPlayers()
	if #ps == 0 then
		return
	end
	state.flags.rushIn = state.flags.rushIn or {}
	for i, at in ipairs(F2.RUSH_IN_AT) do
		if hp <= at and not state.flags.rushIn[i] then
			state.flags.rushIn[i] = true
			state.flags.nextStamp = math.max(state.flags.nextStamp, now + 6)
			state.flags.nextCharge = math.max(state.flags.nextCharge, now + 6)
			F2.bruteRushIn(boss, state, now)
			return
		end
	end
	if now >= state.flags.nextCharge then
		state.flags.nextCharge = now + (hp <= 0.35 and 9 or 14)
		local t = farthest(boss, ps, 3) or ps[math.random(#ps)]
		F2.bruteCharge(boss, state, t, now)
		return
	end
	if now >= state.flags.nextStamp then
		state.flags.nextStamp = now + 20 -- boss mechanics (2026-12-23): was 17, the price of Bull Rush In
		F2.bruteStamp(boss, state, now)
	end
end

-- ------------------------------------------------------------------ the Crowned Aurochs

-- The three tiles in front of the boss toward its target
function F2.sweepTiles(bp, tp)
	local dx, dy = step(bp, tp)
	local t = {}
	for i = -1, 1 do
		if dx ~= 0 and dy == 0 then
			table.insert(t, Position(bp.x + dx, bp.y + i, bp.z))
		elseif dy ~= 0 and dx == 0 then
			table.insert(t, Position(bp.x + i, bp.y + dy, bp.z))
		end
	end
	if #t == 0 then -- diagonal: the corner and its two neighbours
		t = { Position(bp.x + dx, bp.y + dy, bp.z), Position(bp.x + dx, bp.y, bp.z), Position(bp.x, bp.y + dy, bp.z) }
	end
	return t
end

function F2.herdAlive(state)
	local n = 0
	for _, cid in ipairs(state.flags.herd or {}) do
		local c = Creature(cid)
		if c and c:getHealth() > 0 then
			n = n + 1
		end
	end
	return n
end

function F2.aurochsCharge(boss, state, target, now)
	local all, middle = F2.wideLane(boss:getPosition(), target:getPosition(), 14)
	if #all == 0 then
		return nil
	end
	local d = F2.DMG.aurochs_charge
	boss:say("The Crowned Aurochs lowers its crown at " .. target:getName() .. "!", TALKTYPE_MONSTER_YELL)
	SpireBoss.markTiles(boss:getId(), all, d[1], d[2], F2.WARN_MS)
	state.flags.busyUntil = now + 3
	trace(state, "charge", { tiles = #all, middle = #middle, target = target:getName() })
	local id = boss:getId()
	addEvent(function()
		rush(id, middle)
	end, SpireBoss.markWarningMs(all, d[1], d[2], F2.WARN_MS))
	return all, middle
end

function F2.stampede(boss, state, now)
	local nw, se = WorldPoints["f2_boss_nw"], WorldPoints["f2_boss_se"]
	state.flags.stampedes = (state.flags.stampedes or 0) + 1
	local rows = state.flags.stampedes % 2 == 1 -- odd: bands of rows (from the west), even: bands of columns (north)
	local bands = rows and F2.stampedeBands(nw.y, se.y, function(n) return math.random(n) - 1 end)
		or F2.stampedeBands(nw.x, se.x, function(n) return math.random(n) - 1 end)
	local tiles = {}
	for _, b in ipairs(bands) do
		for line = b[1], b[2] do
			if rows then
				for x = nw.x, se.x do
					local p = Position(x, line, nw.z)
					if F2.open(p) then table.insert(tiles, p) end
				end
			else
				for y = nw.y, se.y do
					local p = Position(line, y, nw.z)
					if F2.open(p) then table.insert(tiles, p) end
				end
			end
		end
	end
	boss:say(rows and "The herd stampedes from the west! Find a clear row!" or "The herd stampedes from the north! Find a clear lane!",
		TALKTYPE_MONSTER_YELL)
	trace(state, "stampede", { bands = #bands, tiles = #tiles, rows = rows })
	-- boss mechanics (2026-12-23): the bands orange and the lines between teal (near the climbers), for 2.0 s from the yell
	local d = F2.DMG.stampede
	local hit, hint = {}, {}
	for _, t in ipairs(tiles) do hit[t.x .. ":" .. t.y] = true end
	for _, pl in ipairs(hallPlayers()) do
		local pp = pl:getPosition()
		for dx = -5, 5 do
			for dy = -5, 5 do
				local q = Position(pp.x + dx, pp.y + dy, pp.z)
				local k = q.x .. ":" .. q.y
				if not hit[k] and F2.inBox(q, nw, se) and F2.open(q) then
					hit[k] = true
					table.insert(hint, q)
				end
			end
		end
	end
	SpireBoss.markTiles(boss:getId(), tiles, d[1], d[2], F2.WARN_MS, { hint = hint })
	return bands, tiles
end

function F2.quakeRings(boss, state, now)
	boss:say("The cracked crown splits the ground! Step in behind the ring!", TALKTYPE_MONSTER_YELL)
	local c = boss:getPosition()
	local id = boss:getId()
	local d = F2.DMG.ring
	trace(state, "rings")
	for r = 1, 4 do
		addEvent(function()
			if Creature(id) then
				SpireBoss.markTiles(id, F2.ring(c, r), d[1], d[2], F2.WARN_MS)
			end
		end, (r - 1) * 700)
	end
end

-- Crown's Shadow (boss mechanics, 2026-12-23; phases 2 and 3, every 30 s): teal on the tiles within 2 of him for 3.0 s,
-- then his crown flares over everyone in the hall who is not on one. He stands still and lands no ordinary blow meanwhile.
F2.SHADOW_EVERY = 30
F2.SHADOW_MS = 3000
function F2.crownShadow(boss, state, now)
	local d = F2.DMG.shadow
	trace(state, "shadow")
	state.flags.busyUntil = now + 4
	return SpireBoss.telegraph(boss:getId(), { safe = F2.closeRing(boss:getPosition(), 2, F2.open), ms = F2.SHADOW_MS,
		min = d[1], max = d[2], pause = true, root = true, yell = "The crown's shadow spreads! Get in close!",
		type = COMBAT_HOLYDAMAGE, effect = CONST_ME_HOLYAREA, victims = hallPlayers,
		onDone = function(hit) state.flags.lastShadow = hit end })
end

function F2.callBulls(boss, state)
	local nw, se = WorldPoints["f2_boss_nw"], WorldPoints["f2_boss_se"]
	state.flags.herd = {}
	for _, p in ipairs({ Position(nw.x + 2, nw.y + 2, nw.z), Position(se.x - 2, se.y - 2, se.z) }) do
		local m = Game.createMonster("Herd Bull", p, true, false)
		if m then
			table.insert(state.flags.herd, m:getId())
			m:getPosition():sendMagicEffect(CONST_ME_TELEPORT)
		end
	end
	boss:say("The Crowned Aurochs bellows for its herd! While they stand, it cannot be hurt as easily.", TALKTYPE_MONSTER_YELL)
	trace(state, "bulls", { made = #state.flags.herd })
	return #state.flags.herd
end

function F2.aurochsThink(boss, state, now)
	local hp = boss:getHealth() / boss:getMaxHealth()
	local phase = hp > 0.65 and 1 or (hp > 0.30 and 2 or 3)
	if phase > (state.phase or 1) then
		for p = (state.phase or 1) + 1, phase do
			state.phase = p
			if p == 2 then
				F2.callBulls(boss, state)
				state.flags.nextStampede = now + 6
			else
				boss:say("The crown cracks! The Crowned Aurochs goes wild!", TALKTYPE_MONSTER_YELL)
				boss:changeSpeed(40)
				boss:getPosition():sendMagicEffect(CONST_ME_EXPLOSIONHIT)
				state.flags.nextRings = now + 4
				state.flags.nextCharge = now + 9
				trace(state, "crown")
			end
		end
	end
	phase = state.phase or 1
	if phase == 2 and F2.herdAlive(state) > 0 and every(state, "shimmer", 3, now) then
		boss:getPosition():sendMagicEffect(CONST_ME_MAGIC_GREEN)
	end
	if state.flags.busyUntil and now < state.flags.busyUntil then
		return
	end
	local ps = hallPlayers()
	if #ps == 0 then
		return
	end
	state.flags.nextCharge = state.flags.nextCharge or (now + 8)
	if phase ~= 2 and now >= state.flags.nextCharge then
		state.flags.nextCharge = now + (phase == 3 and 10 or 15)
		local tgt = boss:getTarget()
		local others = {}
		for _, p in ipairs(ps) do
			if not tgt or p:getId() ~= tgt:getId() then table.insert(others, p) end
		end
		local t = farthest(boss, #others > 0 and others or ps, 2)
		if t then
			F2.aurochsCharge(boss, state, t, now)
			return
		end
	end
	if phase >= 2 then
		state.flags.nextShadow = state.flags.nextShadow or (now + 12)
		if now >= state.flags.nextShadow then
			state.flags.nextShadow = now + F2.SHADOW_EVERY
			F2.crownShadow(boss, state, now)
			return
		end
	end
	if phase == 2 and now >= (state.flags.nextStampede or now) then
		state.flags.nextStampede = now + 18
		F2.stampede(boss, state, now)
		return
	end
	if phase == 3 and now >= (state.flags.nextRings or now) then
		state.flags.nextRings = now + 10
		F2.quakeRings(boss, state, now)
		return
	end
	local t = boss:getTarget()
	if t and every(state, "sweep", phase == 3 and 8 or 9, now) then -- boss mechanics (2026-12-23): was 6 / 7, Crown's Shadow's price
		local tiles = F2.sweepTiles(boss:getPosition(), t:getPosition())
		local d = F2.DMG.sweep
		boss:say("The Crowned Aurochs swings its horns!", TALKTYPE_MONSTER_SAY)
		SpireBoss.markTiles(boss:getId(), tiles, d[1], d[2], F2.WARN_MS)
		trace(state, "sweep", { tiles = #tiles })
	end
end

-- A fight is on while the boss has a climber in its sights in its own arena or hall: it does not "recover" (the 60 s
-- unhurt reset, SpireBoss.RESET_NO_DAMAGE) while it is still fighting someone, only when nobody fights it any more
-- (round 5, 2026-12-08: a charge or a vanish trick carries the boss out of everyone's reach for a moment, and a small
-- party whose damage dealers are down while the tank holds would otherwise lose the whole fight). The Axe-Lord keeps
-- the shared rule.
function F2.stillFighting(boss, state, now)
	local t = boss:getTarget()
	if t and t:isPlayer() and t:getPosition().z == boss:getPosition().z
		and math.max(math.abs(t:getPosition().x - boss:getPosition().x), math.abs(t:getPosition().y - boss:getPosition().y)) <= 16 then
		state.lastPlayerDamage = now
	end
end

-- (PL2, 2026-12-23) the Aurochs' fight area is the whole hall down to the stair landing. f2_boss_nw .. f2_boss_se
-- cover only the hall floor; players come up the stairs into the antechamber at f2_boss_exit, 7 rows south of it,
-- and the Aurochs walked out to fight them there. Nobody counted as in its room, so the fight reset every 30 seconds
-- and it healed to full: eight Pilots at level 55 fought it 11 minutes and it never went below 65%. The point is made
-- here from the map's own points (the hall's east edge, one row past the landing), so no map file changes.
F2.HALL_SE = "f2_boss_hall_se"
function F2.hallBox()
	local nw, se, exit = WorldPoints.f2_boss_nw, WorldPoints.f2_boss_se, WorldPoints.f2_boss_exit
	if not (nw and se and exit) then
		return nil
	end
	if not WorldPoints[F2.HALL_SE] then
		WorldPoints[F2.HALL_SE] = Position(se.x, math.max(se.y, exit.y + 1), se.z)
	end
	return nw, WorldPoints[F2.HALL_SE]
end
F2.hallBox()

-- (PL2, 2026-12-23) the Horn Brute's fight area is the whole basin and the top of the canyon that leads up to it.
-- It was the 12 tiles round f2_pass_arena, which ends at row 1078, while parties come up the canyon from the south
-- and gather at its mouth (2155,1083): standing there, nobody counted as in its room. The box runs from the Pass
-- gate's row down to 19 rows below the arena's middle (the canyon's mouth, where the rock ends; further
-- south is open land), and 14 tiles each side
-- (the basin is about 26 wide). Made from the map's own points, so no map file changes.
F2.PASS_NW, F2.PASS_SE = "f2_pass_fight_nw", "f2_pass_fight_se"
F2.PASS_HALF_W, F2.PASS_SOUTH = 14, 19
-- 7 rows north of the gate: the strips beside the lane's walls run up to the tower's south wall, and a charge carried
-- the Brute there (2026-12-23); with them inside, a climber standing there counts too
F2.PASS_NORTH = 7
function F2.passBox()
	local c, gate = WorldPoints.f2_pass_arena, WorldPoints.f2_gate_pass_1
	if not (c and gate) then
		return nil
	end
	if not WorldPoints[F2.PASS_NW] then
		WorldPoints[F2.PASS_NW] = Position(c.x - F2.PASS_HALF_W, math.min(gate.y - F2.PASS_NORTH, c.y - 12), c.z)
		WorldPoints[F2.PASS_SE] = Position(c.x + F2.PASS_HALF_W, c.y + F2.PASS_SOUTH, c.z)
	end
	return WorldPoints[F2.PASS_NW], WorldPoints[F2.PASS_SE]
end
F2.passBox()

-- Pure: is pos inside the box nw .. se (same floor)?
function F2.inBox(pos, nw, se)
	return pos.z == nw.z and pos.x >= nw.x and pos.x <= se.x and pos.y >= nw.y and pos.y <= se.y
end

-- The Aurochs stays in its hall: if it is ever outside the fight area it is put back on its spawn point, so the count
-- of climbers in its room is right wherever a party stands. Returns true when it was moved.
function F2.holdInHall(boss)
	local nw, se = F2.hallBox()
	local home = WorldPoints.f2_boss_spawn
	if not (nw and home) or F2.inBox(boss:getPosition(), nw, se) then
		return false
	end
	boss:teleportTo(home)
	logger.info("[Spirebound] Crowned Aurochs left its hall: put back on its spawn point")
	return true
end

-- (PL2, 2026-12-23) the Horn Brute stays in his basin the same way: in a played fight a charge carried him to
-- (2161,1053), past the fight area's north edge and out of the party's sight, at 2% health, and the fight reset.
function F2.holdInPass(boss)
	local nw, se = F2.passBox()
	local home = WorldPoints.f2_field_spawn
	if not (nw and home) or F2.inBox(boss:getPosition(), nw, se) then
		return false
	end
	boss:teleportTo(home)
	logger.info("[Spirebound] Horn Brute left his basin: put back on his spawn point")
	return true
end

-- ------------------------------------------------------------------ registration

SpireBoss.register("Horn Brute", {
	floor = FLOOR, kind = "field", spawnPoint = "f2_field_spawn",
	roomNW = F2.PASS_NW, roomSE = F2.PASS_SE,
	onThink = function(boss, state, now)
		F2.holdInPass(boss)
		F2.stillFighting(boss, state, now); F2.bruteThink(boss, state, now)
	end,
	onFirstKill = function(credit)
		if not Floors.onlyTesters(credit) and Floors.markFieldBoss(FLOOR, credit) then
			SpireGates.open("f2_gate_pass")
			Game.broadcastMessage("Horn Brute has fallen! The labyrinth of Floor 2 is open to all.", MESSAGE_EVENT_ADVANCE)
		end
	end,
	-- like the Gate Hound (F1-46): it comes back 10 minutes after a kill and keeps the Pass; the gate stays open
	respawn = true,
})

SpireBoss.register("Crowned Aurochs", {
	floor = FLOOR, kind = "floor", spawnPoint = "f2_boss_spawn",
	roomNW = "f2_boss_nw", roomSE = F2.HALL_SE,
	onThink = function(boss, state, now)
		F2.holdInHall(boss)
		F2.stillFighting(boss, state, now); F2.aurochsThink(boss, state, now)
	end,
	-- the first kill does exactly what bosses_floors.lua did for Floor 2 before HL7
	onFirstKill = function(credit, lastHit, duration)
		local n = FLOOR
		if not Floors.onlyTesters(credit) and Floors.recordClear(n, credit, lastHit, duration) then
			SpireGates.open("f2_gate_next")
			Floors.announceClear(n, credit)
			for _, name in ipairs(credit) do
				if Floors.titles[n] then
					SpireBoss.grantTitle(name, Floors.titles[n])
				end
			end
			if lastHit then
				SpireBoss.grantTitle(lastHit, "Last Blow (Floor " .. n .. ")")
			end
			if SpireFirstKill then -- FB8: the Last Blow Shard for the last hit (the boss glow was taken out, Q169)
				SpireFirstKill.grant(n, credit, lastHit)
			end
			local town = SpireHouses.floorTown[n + 1]
			if town then
				local size = 0
				for _, h in ipairs(Game.getHouses()) do
					if h:getTown():getId() == town then size = size + 1 end
				end
				SpireHouses.startHeadStart(town, credit, size, os.time())
			end
		end
	end,
	respawn = true,
})

-- Damage the bosses take: half again while the Brute is dazed, half while the Aurochs' herd stands
local hurt = CreatureEvent("SpireF2BossHurt")
function hurt.onHealthChange(creature, attacker, primaryDamage, primaryType, secondaryDamage, secondaryType, origin)
	if primaryType == COMBAT_HEALING then
		return primaryDamage, primaryType, secondaryDamage, secondaryType
	end
	local state = SpireBoss.fights[creature:getId()]
	if not state then
		return primaryDamage, primaryType, secondaryDamage, secondaryType
	end
	local mult = F2.damageTaken(creature:getName(), state.flags, os.time(), F2.herdAlive(state))
	if mult ~= 1.0 then
		primaryDamage = math.floor(primaryDamage * mult)
		secondaryDamage = math.floor(secondaryDamage * mult)
	end
	return primaryDamage, primaryType, secondaryDamage, secondaryType
end
hurt:register()

-- The herd leaves with its leader: grazers and bulls it called are gone when it dies
local death = CreatureEvent("SpireF2BossDeath")
function death.onDeath(creature, corpse, killer, mostDamageKiller)
	local state = SpireBoss.fights[creature:getId()]
	for _, cid in ipairs(state and state.flags.herd or {}) do
		local c = Creature(cid)
		if c then
			c:getPosition():sendMagicEffect(CONST_ME_POFF)
			c:remove()
		end
	end
	return true
end
death:register()

local startup = GlobalEvent("SpireFloor2Startup")
function startup.onStartup()
	if not WorldPoints["f2_boss_spawn"] then
		return true -- no Floor 2 map
	end
	if Floors.isLabyrinthOpen(FLOOR) then
		SpireGates.open("f2_gate_pass")
	end
	SpireBoss.spawn("Horn Brute") -- always: it keeps the Pass even after the gate is open
	if Floors.isOpen(FLOOR + 1) then
		SpireGates.open("f2_gate_next")
	end
	SpireBoss.spawn("Crowned Aurochs")
	return true
end
startup:register()
