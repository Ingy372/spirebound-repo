-- HL7: Floor 2's hand-made bosses, garrison, elites, roamers and materials, through the real monsters and scripts.
-- The fights' timed parts (a hit landing 0.6-1 s after its warning) are called straight away here; the played fight
-- with Pilots is the roadmap's "Done when".
local F2 = SpireF2Bosses

-- capture SpireBoss.markTiles calls while fn runs (the warnings and the hits they promise)
local function capture(fn)
	local real, marks = SpireBoss.markTiles, {}
	SpireBoss.markTiles = function(id, tiles, mn, mx)
		table.insert(marks, { id = id, tiles = tiles, min = mn, max = mx })
	end
	local ok, err = pcall(fn)
	SpireBoss.markTiles = real
	if not ok then
		error(err, 0)
	end
	return marks
end

-- a boss of our own for the test, with a fight already started (never the one players fight)
local function testBoss(name, pos)
	local m = Game.createMonster(name, pos, true, true)
	if not m then
		error("could not place a test " .. name)
	end
	local st = SpireBoss.newState()
	st.started = os.time()
	st.lastPlayerDamage = os.time()
	SpireBoss.fights[m:getId()] = st
	return m, st
end

local function cleanup(m, st)
	for _, cid in ipairs(st and st.flags.herd or {}) do
		local c = Creature(cid)
		if c then c:remove() end
	end
	if m and Creature(m:getId()) then
		SpireBoss.fights[m:getId()] = nil
		m:remove()
	end
end

-- how much of a 1,000-point energy hit the monster really loses (energy: no armour in the way)
local function hitFor(m)
	local before = m:getHealth()
	doTargetCombatHealth(0, m, COMBAT_ENERGYDAMAGE, -1000, -1000, CONST_ME_NONE)
	local lost = before - m:getHealth()
	m:addHealth(lost)
	return lost
end

SpireTest.add("floor 2 bosses: hand-made, registered, and out of the shared patterns", function()
	SpireTest.eq(SpireFloorBosses[2].handMade, true, "Floor 2 marked hand-made in bosses_floors.lua")
	for _, n in ipairs({ "Horn Brute", "Crowned Aurochs", "Hornguard", "Hornguard Slinger", "Greymane", "The Hive Regent",
		"Scarback", "Old Bellwether", "Sunscale" }) do
		if not MonsterType(n) then error(n .. " has no monster type") end
	end
	SpireTest.eq(SpireBoss.defs["Horn Brute"].kind, "field", "Horn Brute is the field boss")
	SpireTest.eq(SpireBoss.defs["Crowned Aurochs"].kind, "floor", "Crowned Aurochs is the floor boss")
	SpireTest.eq(SpireBoss.defs["Horn Brute"].spawnPoint, "f2_field_spawn", "Brute at the Pass")
	SpireTest.eq(SpireBoss.defs["Crowned Aurochs"].roomNW, "f2_boss_nw", "Aurochs in its hall")
end)

SpireTest.add("floor 2 bosses: lanes, squares, rings and stampede bands", function()
	local o = Position(100, 100, 7)
	local wallAt4 = function(p) return p.x < 104 end
	local t, blocked = F2.lane(o, Position(110, 100, 7), 10, wallAt4)
	SpireTest.eq(#t, 3, "a charge stops before the wall")
	SpireTest.eq(blocked, true, "and knows it hit the wall")
	t, blocked = F2.lane(o, Position(110, 100, 7), 10, function() return true end)
	SpireTest.eq(#t, 10, "open ground: the full lane")
	SpireTest.eq(blocked, false, "open ground: no wall")
	-- a pillar two tiles ahead in the middle column shadows only that column
	local pillar = function(p) return not (p.x == 102 and p.y == 100) end
	local all, middle = F2.wideLane(o, Position(120, 100, 7), 8, pillar)
	SpireTest.eq(#middle, 1, "the middle column stops at the pillar")
	SpireTest.eq(#all, 17, "the side columns run on (8 + 8 + 1)")
	-- two climbers side by side: the squares overlap, so each stands on a tile listed twice
	local sq = F2.stampTiles({ Position(100, 100, 7), Position(101, 100, 7) })
	local under = 0
	for _, p in ipairs(sq) do
		if p.x == 100 and p.y == 100 then under = under + 1 end
	end
	SpireTest.eq(under, 1, "one stamp hits a climber once, even where two squares overlap (round 7)")
	SpireTest.eq(#sq, 12, "two squares side by side make one patch of 12 tiles")
	SpireTest.eq(#F2.ring(o, 1), 8, "first quake ring")
	SpireTest.eq(#F2.ring(o, 4), 32, "fourth quake ring")
	for roll = 0, 3 do
		local bands = F2.stampedeBands(10, 31, function() return roll end)
		SpireTest.eq(#bands, 4, "four stretches of five in 22 rows")
		for i, b in ipairs(bands) do
			local lo = 10 + (i - 1) * 5
			if b[1] < lo or b[2] > lo + 4 then error("a band leaves its stretch") end
		end
	end
	SpireTest.eq(F2.damageTaken("Horn Brute", { stunnedUntil = 110 }, 100, 0), 1.5, "a dazed Brute takes half again")
	SpireTest.eq(F2.damageTaken("Horn Brute", { stunnedUntil = 90 }, 100, 0), 1.0, "the daze wears off")
	SpireTest.eq(F2.damageTaken("Crowned Aurochs", {}, 100, 2), 0.5, "the herd shields the Aurochs")
	SpireTest.eq(F2.damageTaken("Crowned Aurochs", {}, 100, 0), 1.0, "no herd, no shield")
end)

SpireTest.add("floor 2 bosses: the Horn Brute charges, is dazed by a wall, stamps and calls the herd", function()
	local c = WorldPoints["f2_pass_arena"]
	if not c then error("no Pass arena") end
	local m, st = testBoss("Horn Brute", Position(c.x - 4, c.y + 4, c.z))
	local bait
	local ok, err = pcall(function()
		bait = Game.createMonster("Horned Grazer", Position(m:getPosition().x + 6, m:getPosition().y, c.z), true, true)
		if not bait then error("could not place the bait") end
		local now = os.time()
		local marks = capture(function() F2.bruteCharge(m, st, bait, now) end)
		SpireTest.eq(#marks, 1, "the charge is telegraphed once")
		SpireTest.eq(#marks[1].tiles > 0, true, "on a lane of tiles")
		SpireTest.eq(marks[1].min, F2.DMG.brute_charge[1], "with the charge's damage")
		SpireTest.eq(st.flags.last.kind, "charge", "the fight records the charge")
		-- the charge ends in a wall: dazed, rooted, and hit for half again
		local plain = hitFor(m)
		F2.landBruteCharge(m, st, true, now)
		SpireTest.eq(st.flags.last.kind, "stunned", "a wall dazes it")
		SpireTest.eq(m:getSpeed(), 0, "rooted while dazed")
		local dazed = hitFor(m)
		if math.abs(dazed - plain * 1.5) > 2 then error("dazed hit " .. dazed .. ", plain " .. plain) end
		-- a charge that ends on open ground does not daze
		st.flags.stunnedUntil = nil
		m:changeSpeed(st.flags.rooted or 0)
		st.flags.rooted = nil
		F2.landBruteCharge(m, st, false, now)
		SpireTest.eq(st.flags.last.kind, "unharmed", "open ground: no daze")
		-- the stamp: its squares come with the yell (boss mechanics, 2026-12-23)
		F2.bruteStamp(m, st, now)
		SpireTest.eq(st.flags.last.kind, "stamp", "the stamp is called")
		-- 69%: the real think calls the herd once
		st.flags.nextCharge, st.flags.nextStamp = now + 100, now + 100
		m:addHealth(-math.floor(m:getMaxHealth() * 0.31))
		SpireBoss.defs["Horn Brute"].onThink(m, st, now)
		SpireTest.eq(st.flags.herd1, true, "the herd is called at 70%")
		SpireTest.eq(#st.flags.herd > 0, true, "grazers come running")
		local n = #st.flags.herd
		SpireBoss.defs["Horn Brute"].onThink(m, st, now)
		SpireTest.eq(#st.flags.herd, n, "only once at 70%")
	end)
	if bait and Creature(bait:getId()) then bait:remove() end
	cleanup(m, st)
	if not ok then error(err, 0) end
end)

SpireTest.add("floor 2 bosses: the Crowned Aurochs' three phases", function()
	local nw, se = WorldPoints["f2_boss_nw"], WorldPoints["f2_boss_se"]
	if not nw then error("no Aurochs hall") end
	local m, st = testBoss("Crowned Aurochs", Position(nw.x + 4, se.y - 4, nw.z))
	local ok, err = pcall(function()
		local now = os.time()
		local full = hitFor(m)
		-- 64%: phase 2, two Herd Bulls, the shield halves its damage
		m:addHealth(-math.floor(m:getMaxHealth() * 0.36))
		SpireBoss.defs["Crowned Aurochs"].onThink(m, st, now)
		SpireTest.eq(st.phase, 2, "phase 2 below 65%")
		SpireTest.eq(F2.herdAlive(st), 2, "two Herd Bulls answer")
		local shielded = hitFor(m)
		if math.abs(shielded - full * 0.5) > 2 then error("shielded hit " .. shielded .. ", full " .. full) end
		for _, cid in ipairs(st.flags.herd) do
			local c = Creature(cid)
			if c then c:remove() end
		end
		SpireTest.eq(F2.herdAlive(st), 0, "the bulls are down")
		SpireTest.eq(math.abs(hitFor(m) - full) <= 2, true, "no herd: full damage again")
		-- the stampede: bands of the hall with safe lines between
		local bands, tiles = F2.stampede(m, st, now)
		SpireTest.eq(#bands >= 3, true, "at least three bands")
		SpireTest.eq(#tiles > 0, true, "the bands cover floor")
		SpireTest.eq(st.flags.last.kind, "stampede", "the stampede is called")
		-- 29%: phase 3, the crown cracks, quake rings and charges
		m:addHealth(-math.floor(m:getMaxHealth() * 0.35))
		SpireBoss.defs["Crowned Aurochs"].onThink(m, st, now)
		SpireTest.eq(st.phase, 3, "phase 3 below 30%")
		local cracked = false
		for _, t in ipairs(st.flags.trace) do
			if t.kind == "crown" then cracked = true end
		end
		SpireTest.eq(cracked, true, "the crown cracks")
		F2.quakeRings(m, st, now)
		SpireTest.eq(st.flags.last.kind, "rings", "quake rings roll out")
		-- the crowned charge at a climber stand-in, a three-wide lane
		local target = Game.createMonster("Herd Bull", Position(m:getPosition().x + 8, m:getPosition().y, m:getPosition().z), true, true)
		if target then
			local marks = capture(function() F2.aurochsCharge(m, st, target, now) end)
			target:remove()
			SpireTest.eq(#marks, 1, "the charge is telegraphed")
			SpireTest.eq(#marks[1].tiles >= st.flags.last.middle, true, "a lane three wide (or cut short by a wall)")
			SpireTest.eq(marks[1].min, F2.DMG.aurochs_charge[1], "with the charge's damage")
		end
		-- the horn sweep is three tiles in front, toward the tank
		local sw = F2.sweepTiles(Position(10, 10, 7), Position(14, 10, 7))
		SpireTest.eq(#sw, 3, "three tiles in the sweep")
		SpireTest.eq(sw[1].x, 11, "in front of it")
	end)
	cleanup(m, st)
	if not ok then error(err, 0) end
end)

-- Full first-kill effects, then everything is put back (like Floor 1's test in test_bosses.lua)
SpireTest.add("floor 2 bosses: first kills open the labyrinth and the way to Floor 3, credit and titles", function()
	local function boulderAt(name)
		local t = WorldPoints[name] and Tile(WorldPoints[name])
		return t and t:getItemById(1772) ~= nil
	end
	if Floors.isLabyrinthOpen(2) or Floors.get(2).bossDeadAt then
		logger.info("[SPIRETEST] note: floor 2 already progressed on this database, first-kill test skipped")
		return
	end
	local passSealed, nextSealed = boulderAt("f2_gate_pass_1"), boulderAt("f2_gate_next")
	SpireBoss.defs["Horn Brute"].onFirstKill({ "Tester" }, "Tester", 100)
	SpireTest.eq(Floors.isLabyrinthOpen(2), true, "labyrinth open in the saved state")
	SpireTest.eq(boulderAt("f2_gate_pass_1") or boulderAt("f2_gate_pass_2"), false, "pass boulders removed")
	SpireBoss.defs["Crowned Aurochs"].onFirstKill({ "Tester", "Helper" }, "Helper", 300)
	local rec = Floors.get(2)
	SpireTest.eq(rec.bossDeadAt ~= nil, true, "Floor 2 cleared in the saved state")
	SpireTest.eq(rec.lastHit, "Helper", "last hit recorded")
	SpireTest.eq(#rec.credit, 2, "both credited")
	SpireTest.eq(boulderAt("f2_gate_next"), false, "the way to Floor 3 unsealed")
	SpireTest.eq(Floors.recordClear(2, { "Late" }, "Late", 10), false, "a second clear is ignored")
	-- put the world back
	Floors.reset(2)
	Floors.reset(3)
	if passSealed then
		Game.createItem(1772, 1, WorldPoints["f2_gate_pass_1"])
		Game.createItem(1772, 1, WorldPoints["f2_gate_pass_2"])
	end
	if nextSealed then
		Game.createItem(1772, 1, WorldPoints["f2_gate_next"])
	end
	SpireTest.eq(Floors.isLabyrinthOpen(2), false, "state restored")
end)

SpireTest.add("floor 2 wilds: the garrison holds the labyrinth's stairs, the elites their grounds", function()
	local W = SpireF2Wilds
	local now, garrison, elites = os.time(), 0, 0
	for key, slot in pairs(W.slots) do
		W.fill(slot, now)
		local m = slot.cid and Creature(slot.cid)
		if not m then error("nobody in slot " .. key) end
		if key:find("^garrison:") then
			garrison = garrison + 1
			local post = WorldPoints[key:match("^garrison:([^:]+)")]
			if m:getPosition():getDistance(post) > 4 or m:getPosition().z ~= post.z then
				error(m:getName() .. " stands away from its stair")
			end
		else
			elites = elites + 1
			local e
			for _, x in ipairs(SpireFloor2Data.elites) do
				if "elite:" .. x.name == key then e = x end
			end
			local g, p = SpireRoamers.ground(e.ground), m:getPosition()
			if p.x < g.x1 or p.x > g.x2 or p.y < g.y1 or p.y > g.y2 then
				error(m:getName() .. " is outside " .. e.ground)
			end
		end
	end
	SpireTest.eq(garrison, 2 * #SpireFloor2Data.garrisonPosts, "a pair at every stair")
	SpireTest.eq(elites, 3, "three named elites out")
	-- a killed elite waits its 15 minutes
	local slot = W.slots["elite:Greymane"]
	local cid = slot.cid
	Creature(cid):remove()
	SpireTest.eq(W.fill(slot, now), nil, "not back at once")
	SpireTest.eq(W.fill(slot, now + SpireFloor2Data.eliteRespawn - 1), nil, "not before 15 minutes")
	SpireTest.eq(W.fill(slot, now + SpireFloor2Data.eliteRespawn) ~= nil, true, "back after 15 minutes")
	-- the deepest spot is the one furthest from the gate
	local d = W.deepest({ { x = 1, y = 1 }, { x = 9, y = 2 }, { x = 4, y = 4 } }, { x = 0, y = 0 })
	SpireTest.eq(d.x, 9, "deepest spot")
end)

SpireTest.add("floor 2 wilds: a roamer comes out with its guards on one of its grounds", function()
	local W = SpireF2Wilds
	local was = W.roamer
	W.roamer = nil
	local m, why = W.spawnRoamer("old_bellwether")
	if not m then error(why) end
	local cur = W.roamer
	SpireTest.eq(cur.roamer.name, "Old Bellwether", "the Bellwether is out")
	SpireTest.eq(#cur.guards, 4, "with four grazers")
	local inOwn = false
	for _, g in ipairs(cur.roamer.grounds) do
		if g == cur.ground then inOwn = true end
	end
	SpireTest.eq(inOwn, true, "on one of its grounds")
	local again = W.spawnRoamer("sunscale")
	SpireTest.eq(again, nil, "one Floor 2 roamer at a time")
	for _, cid in ipairs(cur.guards) do
		local g = Creature(cid)
		if g then g:remove() end
	end
	m:remove()
	W.roamer = was
	SpireTest.eq(SpireFloor2Data.roamers[1].purse > 0, true, "a purse to carry")
end)

SpireTest.add("floor 2 materials: every Floor 2 monster drops one, named, sold to the Outfitter, with a corpse", function()
	local count = 0
	for name, mat in pairs(SpireFloor2Data.materials) do
		local mt = MonsterType(name)
		if not mt then error(name .. " has no monster type") end
		local found = false
		for _, l in ipairs(mt:getLoot()) do
			if l.itemId == mat.item then found = true end
		end
		if not found then error(name .. " does not drop its " .. mat.name) end
		SpireTest.eq(ItemType(mat.item):getName(), mat.name, "the material's own name")
		if mat.price <= 0 then error(mat.name .. " has no price") end
		local corpse = mt:corpseId()
		if not corpse or corpse == 0 or ItemType(corpse):getId() == 0 then error(name .. " has no corpse") end
		count = count + 1
	end
	SpireTest.eq(count >= 17, true, "a material on all " .. count .. " Floor 2 monsters")
end)

-- Lead's call after the Floor 2 third walk (2026-12-08): every warned hit on both Floor 2 bosses gives at least 1 s.
SpireTest.add("floor 2 bosses: every warned hit gives at least a second, even the lighter stamp and rings", function()
	local here = { Position(10, 10, 7) }
	for name, d in pairs(F2.DMG) do
		SpireTest.eq(SpireBoss.markWarningMs(here, d[1], d[2], F2.WARN_MS) >= 1000, true, name .. " waits at least 1 s")
	end
	SpireTest.eq(SpireBoss.markWarningMs(here, -120, -220) >= SpireBoss.MIN_WARN_MS, true, "every boss's warning is at least 1.8 s now (the telegraph floor, 2026-12-23)")
end)

-- Round 5 (2026-12-08): a Floor 2 boss with a climber in its sights is still fighting, so it never "recovers" mid-fight
SpireTest.add("floor 2 bosses: a boss still fighting someone does not count as unhurt", function()
	local fake = function(tx, ty)
		local me = Position(100, 100, 7)
		local tgt = { isPlayer = function() return true end, getPosition = function() return Position(tx, ty, 7) end }
		return { getTarget = function() return tgt end, getPosition = function() return me end }
	end
	local state = { lastPlayerDamage = 1000 }
	SpireF2Bosses.stillFighting(fake(105, 100), state, 1070)
	SpireTest.eq(state.lastPlayerDamage, 1070, "a target in reach keeps the fight on")
	SpireTest.eq(SpireBoss.shouldReset({ started = 1, lastPlayerDamage = state.lastPlayerDamage }, 1080, 3), false, "no reset while fighting")
	local far = { lastPlayerDamage = 1000 }
	SpireF2Bosses.stillFighting(fake(140, 100), far, 1070)
	SpireTest.eq(far.lastPlayerDamage, 1000, "a target out of the hall does not")
end)

-- (PL2, 2026-12-23) the Aurochs' fight area covers every tile a climber can stand on in its hall, the stair landing
-- included: eight Pilots fought it from the landing for 11 minutes and its fight reset six times (nobody counted as
-- in its room). Walks the real map from the landing over every open tile of level 4.
SpireTest.add("floor 2 bosses: the Crowned Aurochs' fight area holds the whole hall and the stair landing", function()
	local def = SpireBoss.defs["Crowned Aurochs"]
	local nw, se = WorldPoints[def.roomNW], WorldPoints[def.roomSE]
	local exit = WorldPoints.f2_boss_exit
	SpireTest.eq(nw ~= nil and se ~= nil and exit ~= nil, true, "the hall's points exist")
	SpireTest.eq(F2.inBox(exit, nw, se), true, "the stair landing is in the fight area")
	-- every open tile reachable on foot from the landing is inside it
	local seen, queue, outside, n = {}, { exit }, {}, 0
	local function key(p) return p.x .. ":" .. p.y end
	seen[key(exit)] = true
	while #queue > 0 and n < 4000 do
		local p = table.remove(queue)
		n = n + 1
		if not F2.inBox(p, nw, se) then
			table.insert(outside, p.x .. "," .. p.y)
		end
		for _, d in ipairs({ { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 } }) do
			local q = Position(p.x + d[1], p.y + d[2], p.z)
			local t = not seen[key(q)] and Tile(q)
			if t and t:getGround() and not t:hasProperty(CONST_PROP_BLOCKSOLID) then
				seen[key(q)] = true
				table.insert(queue, q)
			end
		end
	end
	SpireTest.eq(n > 300 and n < 4000, true, "the walk covered the hall (" .. n .. " tiles)")
	SpireTest.eq(#outside, 0, "open tiles outside the fight area: " .. table.concat(outside, " ", 1, math.min(#outside, 8)))
	-- a climber standing on the landing keeps the fight on (no reset), an empty hall still resets
	local inRoom = F2.inBox(exit, nw, se) and 1 or 0
	local now = os.time()
	local state = { started = now - 100, lastPlayerDamage = now - 5 }
	SpireTest.eq(SpireBoss.shouldReset(state, now, inRoom), false, "a climber on the landing: the fight goes on")
	SpireTest.eq(SpireBoss.shouldReset(state, now + SpireBoss.RESET_EMPTY + 1, inRoom), false, "and still after 30 s")
	local empty = { started = now - 100, lastPlayerDamage = now - 5 }
	SpireBoss.shouldReset(empty, now, 0)
	SpireTest.eq(SpireBoss.shouldReset(empty, now + SpireBoss.RESET_EMPTY + 1, 0), true, "an empty hall still resets")
end)

-- (PL2, 2026-12-23) a Crowned Aurochs outside its hall is put back on its spawn point; inside, it is left alone
SpireTest.add("floor 2 bosses: the Crowned Aurochs is held in its hall", function()
	local nw, se = F2.hallBox()
	local home = WorldPoints.f2_boss_spawn
	local moved
	local function fake(pos)
		return { getPosition = function() return pos end, teleportTo = function(_, to) moved = to end }
	end
	moved = nil
	SpireTest.eq(F2.holdInHall(fake(WorldPoints.f2_boss_exit)), false, "on the landing it stays")
	SpireTest.eq(moved, nil, "and is not moved")
	SpireTest.eq(F2.holdInHall(fake(Position(se.x + 5, se.y + 5, se.z))), true, "outside the hall it is moved")
	SpireTest.eq(moved and moved.x == home.x and moved.y == home.y and moved.z == home.z, true, "back to its spawn point")
	SpireTest.eq(F2.holdInHall(fake(Position(home.x, home.y, home.z - 1))), true, "on another level too")
end)

-- (PL2, 2026-12-23) the Horn Brute's fight area holds its basin and the canyon's top, where parties gather (2155,1083)
-- before going in: a climber standing there must count as in its room. Walks the real map from the arena's middle
-- over every open tile of its level between the gate's row and the area's south edge.
SpireTest.add("floor 2 bosses: the Horn Brute's fight area holds the basin and the way up from the south", function()
	local def = SpireBoss.defs["Horn Brute"]
	local nw, se = WorldPoints[def.roomNW], WorldPoints[def.roomSE]
	SpireTest.eq(nw ~= nil and se ~= nil, true, "the Pass's fight points exist")
	local c = WorldPoints.f2_pass_arena
	local door = Position(2155, 1083, c.z)
	SpireTest.eq(F2.inBox(door, nw, se), true, "where parties gather at its door is in the fight area")
	SpireTest.eq(F2.inBox(Position(2152, 1085, c.z), nw, se), true, "and the canyon's mouth below it")
	SpireTest.eq(F2.inBox(WorldPoints.f2_field_spawn, nw, se) and F2.inBox(WorldPoints.f2_gate_pass_1, nw, se), true,
		"its spawn and the Pass gate are in it")
	local seen, queue, outside, n = {}, { c }, {}, 0
	local function key(p) return p.x .. ":" .. p.y end
	seen[key(c)] = true
	while #queue > 0 and n < 6000 do
		local p = table.remove(queue)
		n = n + 1
		if not F2.inBox(p, nw, se) then
			table.insert(outside, p.x .. "," .. p.y)
		end
		for _, d in ipairs({ { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 } }) do
			local q = Position(p.x + d[1], p.y + d[2], p.z)
			-- every way out of the basin, north included (a charge once carried him to row 1053, past the old edge):
			-- the walk stops only at the canyon's mouth (open land below) and in the lane north of the Pass gate
			local gate = WorldPoints.f2_gate_pass_1
			local lane = q.y < gate.y and q.x >= gate.x - 1 and q.x <= gate.x + 2
			local t = not seen[key(q)] and not lane and q.y <= se.y and Tile(q)
			if t and t:getGround() and not t:hasProperty(CONST_PROP_BLOCKSOLID) then
				seen[key(q)] = true
				table.insert(queue, q)
			end
		end
	end
	SpireTest.eq(n > 300 and n < 6000, true, "the walk covered the basin (" .. n .. " tiles)")
	SpireTest.eq(seen[key(door)] == true, true, "the door spot is reached on foot from the basin")
	SpireTest.eq(#outside, 0, "open tiles beside the fight area: " .. table.concat(outside, " ", 1, math.min(#outside, 8)))
	local now = os.time()
	local state = { started = now - 100, lastPlayerDamage = now - 5 }
	local inRoom = F2.inBox(door, nw, se) and 1 or 0
	SpireBoss.shouldReset(state, now, inRoom)
	SpireTest.eq(SpireBoss.shouldReset(state, now + SpireBoss.RESET_EMPTY + 1, inRoom), false,
		"a climber at the door keeps the fight on")
end)

-- Boss mechanics (2026-12-23): Bull Rush In, Crown's Shadow, the stamp and stampede re-warned, 2.0 s everywhere
SpireTest.add("floor 2 bosses: Bull Rush In and Crown's Shadow put teal round the boss; the stamp and stampede warn at once", function()
	SpireTest.eq(F2.WARN_MS, 2000, "2.0 s for every warned hit on Floor 2")
	SpireTest.eq(#F2.closeRing(Position(10, 10, 7), 2), 24, "the ring within 2, the boss's own tile left out")
	local c = WorldPoints["f2_pass_arena"]
	local m, st = testBoss("Horn Brute", Position(c.x - 4, c.y + 4, c.z))
	local real, seen = SpireBoss.telegraph, {}
	SpireBoss.telegraph = function(id, spec) table.insert(seen, spec); return spec.ms end
	local ok, err = pcall(function()
		F2.bruteRushIn(m, st, os.time())
		SpireTest.eq(#seen == 1 and seen[1].safe ~= nil and #seen[1].safe > 0 and seen[1].pause and seen[1].root, true, "Bull Rush In: teal round him, he winds up")
		SpireTest.eq(seen[1].ms >= 3000 and seen[1].min == F2.DMG.rush_in[1] and seen[1].victims ~= nil, true, "3 s, its damage, the arena's climbers")
		SpireTest.eq(F2.RUSH_IN_AT[1] .. "," .. F2.RUSH_IN_AT[2], "0.5,0.2", "at 50% and 20%")
		local marks = capture(function() F2.bruteStamp(m, st, os.time()) end)
		SpireTest.eq(#marks, 0, "no climber in the arena: no squares (the squares now come with the yell, not 1.2 s after)")
	end)
	SpireBoss.telegraph = real
	cleanup(m, st)
	if not ok then error(err, 0) end
	local nw, se = WorldPoints["f2_boss_nw"], WorldPoints["f2_boss_se"]
	m, st = testBoss("Crowned Aurochs", Position(nw.x + 4, se.y - 4, nw.z))
	seen = {}
	SpireBoss.telegraph = function(id, spec) table.insert(seen, spec); return spec.ms end
	ok, err = pcall(function()
		F2.crownShadow(m, st, os.time())
		SpireTest.eq(#seen == 1 and seen[1].safe ~= nil and seen[1].pause and seen[1].type == COMBAT_HOLYDAMAGE, true, "Crown's Shadow: teal round him")
		SpireTest.eq(seen[1].min == F2.DMG.shadow[1] and seen[1].ms >= 3000 and F2.SHADOW_EVERY == 30, true, "3 s, its damage, every 30 s")
		local marks = capture(function() F2.stampede(m, st, os.time()) end)
		SpireTest.eq(#marks, 1, "the stampede's bands are marked with the yell, not 1.5 s after")
	end)
	SpireBoss.telegraph = real
	cleanup(m, st)
	if not ok then error(err, 0) end
end)

-- (PL2, 2026-12-23) a Horn Brute carried out of his basin by a charge is put back on his spawn point
SpireTest.add("floor 2 bosses: the Horn Brute is held in his basin", function()
	local nw, se = F2.passBox()
	local home = WorldPoints.f2_field_spawn
	local moved
	local function fake(pos)
		return { getPosition = function() return pos end, teleportTo = function(_, to) moved = to end }
	end
	moved = nil
	SpireTest.eq(F2.holdInPass(fake(Position(2155, 1083, home.z))), false, "at his door he stays")
	SpireTest.eq(moved, nil, "and is not moved")
	SpireTest.eq(F2.holdInPass(fake(Position(2161, nw.y - 1, home.z))), true, "north of his basin he is moved")
	SpireTest.eq(moved and moved.x == home.x and moved.y == home.y, true, "back to his spawn point")
end)
