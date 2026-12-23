-- Roadmap 1.18 / 1.19: boss credit, resets and enrage (pure rules) + map points exist.
SpireTest.add("bosses: credit needs a hit in the last 90 s, top contributors first", function()
	local s = SpireBoss.newState()
	SpireBoss.recordHit(s, "Early", 5000, 100) -- hit long ago only
	SpireBoss.recordHit(s, "Tank", 800, 920)
	SpireBoss.recordHit(s, "Mage", 3000, 950)
	SpireBoss.recordHit(s, "Healer", 300, 990) -- healing counts toward credit (R9)
	local credit = SpireBoss.credited(s, 1000)
	SpireTest.eq(#credit, 3, "three credited")
	SpireTest.eq(credit[1], "Mage", "biggest damage first")
	for _, n in ipairs(credit) do
		if n == "Early" then
			error("Early should not be credited (last hit 900 s before the kill)")
		end
	end
end)

SpireTest.add("bosses: reset after 60 s without damage or 30 s empty", function()
	local s = SpireBoss.newState()
	SpireTest.eq(SpireBoss.shouldReset(s, 100, 0), false, "never reset before the fight starts")
	s.started = 100
	SpireBoss.recordHit(s, "A", 10, 100)
	SpireTest.eq(SpireBoss.shouldReset(s, 150, 2), false, "50 s without damage is fine")
	SpireTest.eq(SpireBoss.shouldReset(s, 161, 2), true, "61 s without damage resets")
	local e = SpireBoss.newState()
	e.started = 100
	SpireBoss.recordHit(e, "A", 10, 100)
	SpireTest.eq(SpireBoss.shouldReset(e, 105, 0), false, "room just emptied")
	SpireTest.eq(SpireBoss.shouldReset(e, 136, 0), true, "empty for 31 s resets")
end)

SpireTest.add("bosses: enrage steps", function()
	local s = SpireBoss.newState()
	s.started = 0
	s.headcount = 8 -- 8 min enrage
	SpireTest.eq(SpireBoss.enrageMultiplier(s, 479), 1, "before enrage")
	SpireTest.eq(SpireBoss.enrageMultiplier(s, 480), 1.5, "first step")
	SpireTest.eq(SpireBoss.enrageMultiplier(s, 540), 2.5, "three steps after 60 s")
	s.headcount = 1
	SpireTest.eq(SpireBoss.enrageMultiplier(s, 3599), 1, "solo has 60 minutes")
end)

SpireTest.add("map: floor 1 has every named point the scripts need", function()
	for _, n in ipairs({ "temple_hearthgate", "gate_hound_spawn", "axe_lord_spawn", "gate_pass_1", "gate_pass_2", "gate_floor2",
		"boss_room_floor1_nw", "boss_room_floor1_se", "stair_floor2", "floor2_landing", "lab1_up", "lab2_up", "lab3_up" }) do
		if not WorldPoints[n] then
			error("missing world point " .. n)
		end
	end
	if not Tile(WorldPoints.temple_hearthgate) then
		error("temple tile missing from the map")
	end
end)

SpireTest.add("bosses: both floor 1 bosses exist and are scripted", function()
	for _, n in ipairs({ "Gate Hound", "Axe-Lord of the Stair" }) do
		if not MonsterType(n) then
			error(n .. " monster type missing")
		end
		if not SpireBoss.defs[n] then
			error(n .. " has no boss script")
		end
	end
end)

SpireTest.add("map: monsters, NPCs and the floor 1 bosses are in the world", function()
	local count = Game.getMonsterCount()
	if count < 80 then
		error("only " .. count .. " monsters spawned")
	end
	if Game.getNpcCount() < 7 then
		error("only " .. Game.getNpcCount() .. " NPCs spawned")
	end
	local function near(pointName, monsterName)
		for _, c in ipairs(Game.getSpectators(WorldPoints[pointName], false, false, 3, 3, 3, 3)) do
			if c:getName() == monsterName then
				return true
			end
		end
		return false
	end
	if not Floors.isLabyrinthOpen(1) and not near("gate_hound_spawn", "Gate Hound") then
		error("Gate Hound not at the Pass")
	end
	if not near("axe_lord_spawn", "Axe-Lord of the Stair") then
		error("Axe-Lord not in the boss room")
	end
	logger.info("[SPIRETEST] note: {} monsters and {} NPCs in the world", count, Game.getNpcCount())
end)

-- Full first-kill effects, then everything is put back so the real world state is untouched.
SpireTest.add("bosses: first kills open the labyrinth and the stair to floor 2", function()
	local function boulderAt(name)
		local t = Tile(WorldPoints[name])
		return t and t:getItemById(1772) ~= nil
	end
	local passWasOpen, floor2WasOpen = Floors.isLabyrinthOpen(1), Floors.isOpen(2)
	if passWasOpen or floor2WasOpen then
		logger.info("[SPIRETEST] note: floor 1 already progressed on this database, first-kill test skipped")
		return
	end
	SpireTest.eq(boulderAt("gate_pass_1"), true, "pass sealed before the Gate Hound dies")
	SpireBoss.defs["Gate Hound"].onFirstKill({ "Tester" }, "Tester", 100)
	SpireTest.eq(Floors.isLabyrinthOpen(1), true, "pass open in the saved state")
	SpireTest.eq(boulderAt("gate_pass_1") or boulderAt("gate_pass_2"), false, "pass boulders removed")
	SpireTest.eq(boulderAt("gate_floor2"), true, "stair sealed before the Axe-Lord dies")
	SpireBoss.defs["Axe-Lord of the Stair"].onFirstKill({ "Tester", "Helper" }, "Helper", 300)
	SpireTest.eq(Floors.isOpen(2), true, "floor 2 open in the saved state")
	SpireTest.eq(boulderAt("gate_floor2"), false, "stair boulder removed")
	SpireTest.eq(Floors.get(1).lastHit, "Helper", "last hit recorded")
	-- a second kill must not redo first-clear actions
	SpireTest.eq(Floors.recordClear(1, { "Late" }, "Late", 10), false, "second clear ignored")
	-- put the world back
	Floors.reset(1)
	Floors.reset(2)
	for _, n in ipairs({ "gate_pass_1", "gate_pass_2", "gate_floor2" }) do
		Game.createItem(1772, 1, WorldPoints[n])
	end
	SpireTest.eq(Floors.isOpen(2), false, "state restored")
end)

SpireTest.add("town: all Hearthgate NPCs are standing in town", function()
	local want = { "Ascendant Veyra", "Hunter Brannoch", "Housewright Orla", "Priest Odran", "Banker Tolliver", "Merchant Wenna", "Quartermaster Bryn", "Weaponsmith Garrick", "Armorer Hesta",
		"Vesper", "Bounty Warden Cass", "Guildwarden Sela", "Taskmaster Rhen", "Captain Dorrow" }
	local found = {}
	for _, c in ipairs(Game.getSpectators(WorldPoints.temple_hearthgate, true, false, 60, 60, 50, 50)) do
		if c:isNpc() then
			found[c:getName()] = true
		end
	end
	for _, n in ipairs(want) do
		if not found[n] then
			error(n .. " is not in Hearthgate")
		end
	end
end)

-- The telegraph (boss mechanics design, 2026-12-23): one warning language, at least 1.8 s, safe places, the wind-up pause
SpireTest.add("telegraph: a danger tile hits who stands on it; a safe place hits everyone off it", function()
	local P = function(x, y) return { x = x, y = y, z = 7 } end
	local people = { { name = "On", pos = P(1, 1) }, { name = "Off", pos = P(5, 5) }, { name = "Safe", pos = P(2, 2) } }
	local hit = SpireBoss.whoIsHit({ P(1, 1) }, nil, people)
	SpireTest.eq(table.concat(hit, ","), "On", "danger: only the one on the orange tile")
	hit = SpireBoss.whoIsHit(nil, { P(2, 2), P(1, 1) }, people)
	SpireTest.eq(table.concat(hit, ","), "Off", "safe: everyone not on a teal tile")
	hit = SpireBoss.whoIsHit({}, {}, people)
	SpireTest.eq(#hit, 0, "nothing marked, nobody hit")
end)

SpireTest.add("telegraph: never under 1.8 s, a Pathfinder adds its share, the circles are the hand-drawn 417 and 418", function()
	SpireTest.eq(SpireBoss.telegraphMs(600, false), 1800, "a short warning is raised to the floor")
	SpireTest.eq(SpireBoss.telegraphMs(3000, false), 3000, "a longer one is kept")
	SpireTest.eq(SpireBoss.telegraphMs(2000, true), 2000 + SpireBoss.PATHFINDER_WARN_MS, "a Pathfinder near adds 0.3 s")
	SpireTest.eq(SpireBoss.WARN_DANGER, 417, "orange: leave this tile")
	SpireTest.eq(SpireBoss.WARN_SAFE, 418, "teal: stand here")
end)

SpireTest.add("telegraph: the old marks go through it, and a winding-up boss lands no ordinary blow", function()
	local real, seen = SpireBoss.telegraph, nil
	SpireBoss.telegraph = function(id, spec) seen = spec; return 0 end
	local ok, err = pcall(SpireBoss.markTiles, 1, { Position(10, 10, 7) }, -150, -260)
	SpireBoss.telegraph = real
	if not ok then error(err) end
	SpireTest.eq(seen ~= nil and #seen.danger == 1 and seen.min == -150 and seen.max == -260, true, "markTiles hands its tiles and damage over")
	SpireBoss.fights[-77] = { windUntil = 5000 }
	SpireTest.eq(SpireBoss.windingUp(-77, 4999), true, "winding up until it lands")
	SpireTest.eq(SpireBoss.windingUp(-77, 5000), false, "then its blows come back")
	SpireTest.eq(SpireBoss.windingUp(-78, 1), false, "a boss with no fight is not winding up")
	SpireBoss.fights[-77] = nil
end)

-- The Axe-Lord's four (boss mechanics design, 2026-12-23)
SpireTest.add("Axe-Lord: Marked Cleave is a 3x3 every 8 s; Come Closer and Whirl from phase 2; the Stair Cut in phase 3", function()
	SpireTest.eq(#SpireBoss.squareAround({ x = 5, y = 5, z = 7 }, 1), 9, "a 3x3")
	SpireTest.eq(#SpireBoss.squareAround({ x = 5, y = 5, z = 7 }, 2), 25, "within 2: 25 tiles, 24 round him")
	SpireTest.eq(SpireBoss.cutStripe(10, 10, 0), 2, "a stripe")
	SpireTest.eq(SpireBoss.cutStripe(10, 10, 1), 0, "the next wave hits the stripe that was last before it")
	SpireTest.eq(SpireBoss.cutStripe(10, 11, 0) == 0 and SpireBoss.cutStripe(10, 11, 1) == 1, true, "a hit stripe is safe the next wave")
	SpireTest.eq(SpireBoss.cutStripe(9, 11, 0), SpireBoss.cutStripe(10, 10, 0), "stripes run diagonally, like steps")
	SpireTest.eq(SpireBoss.axeBigOrder(2, 0) .. "," .. SpireBoss.axeBigOrder(2, 1) .. "," .. SpireBoss.axeBigOrder(2, 2), "closer,whirl,closer", "phase 2: in turn")
	SpireTest.eq(SpireBoss.axeBigOrder(3, 2), "cut", "phase 3 adds the Stair Cut")
	local A = SpireBoss.AXE
	SpireTest.eq(A.CLEAVE_EVERY, 8, "the random mark every 8 s (was 6): part of the price")
	SpireTest.eq(A.CLOSER_MS >= 3000 and A.WHIRL_MS >= 3000 and A.CLEAVE_MS >= 2000 and A.CUT_MS >= 2000, true, "2 s for a step or two, 3 s for three or four tiles")
end)

SpireTest.add("Axe-Lord: the mechanics come in order, never two big ones at once, and the old random Sentinel calls are gone", function()
	local real, realPlayers = SpireBoss.telegraph, SpireBoss.playersInArea
	local seen = {}
	SpireBoss.telegraph = function(id, spec) table.insert(seen, spec); return spec.ms end
	local here = WorldPoints["axe_lord_spawn"]
	local fake = { getPosition = function() return Position(here.x + 3, here.y, here.z) end }
	SpireBoss.playersInArea = function() return { fake } end
	local boss = { getId = function() return -91 end, getPosition = function() return Position(here.x, here.y, here.z) end }
	local state = { phase = 1, flags = {} }
	local ok, err = pcall(function()
		SpireBoss.axeLordMechanics(boss, state, 1000)
		SpireTest.eq(#seen == 1 and seen[1].danger ~= nil and seen[1].safe == nil, true, "phase 1: a cleave")
		SpireBoss.axeLordMechanics(boss, state, 1004)
		SpireTest.eq(#seen, 1, "not again within 8 s")
		state.phase = 2
		SpireBoss.axeLordMechanics(boss, state, 1010)
		SpireBoss.axeLordMechanics(boss, state, 1015)
		local closer = seen[#seen]
		SpireTest.eq(closer.safe ~= nil and closer.yell == "Come closer!" and closer.pause and closer.root, true, "phase 2: Come Closer, 5 s in")
		SpireTest.eq(#closer.safe <= 24 and #closer.safe > 0, true, "teal round him (" .. #closer.safe .. " tiles)")
		local n = #seen
		SpireBoss.axeLordMechanics(boss, state, 1017)
		SpireTest.eq(#seen, n, "no cleave right on top of it")
		SpireBoss.axeLordMechanics(boss, state, 1030)
		SpireTest.eq(seen[#seen].yell == "Stand back from the blade!" and seen[#seen].danger ~= nil, true, "15 s later: Whirl")
	end)
	SpireBoss.telegraph, SpireBoss.playersInArea = real, realPlayers
	if not ok then error(err) end
	local mt = MonsterType("Axe-Lord of the Stair")
	SpireTest.eq(mt ~= nil and #(mt:getSummonList() or {}), 0, "no random Sentinel calls")
end)
