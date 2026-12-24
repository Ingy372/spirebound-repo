-- Boss mechanics step 5 (scripts/spirebound/boss_one_mech.lua): rule checks. The played scenes on real characters are
-- tools/ai4_review.py --only "BOSSMECH One".

SpireTest.add("boss mechanics step 5: rings, lanes and steps have the right tiles", function()
	local O = SpireOneMech
	local open = function() return true end
	local c = Position(100, 100, 7)
	SpireTest.eq(#O.ringTiles(c, 2, 3, open), 49 - 9, "a ring 2 to 3 tiles out: the 7x7 without the 3x3")
	SpireTest.eq(#O.ringTiles(c, 2, 2, open), 16, "a ring exactly 2 out")
	SpireTest.eq(#O.ringTiles(c, 0, 1, open), 9, "his tile and the eight next to it")
	SpireTest.eq(#O.ringTiles(c, 0, 2, open), 25, "everything within 2")
	local lane = O.laneToward(c, Position(101, 100, 7), 6, open)
	SpireTest.eq(#lane, 6, "a lane of six through the player next to him")
	SpireTest.eq(lane[1].x .. "," .. lane[6].x, "101,106", "running east from him")
	local short = O.laneToward(c, Position(104, 104, 7), 6, function(p) return p.x < 103 end)
	SpireTest.eq(#short, 2, "a lane stops at the first tile that is blocked")
	SpireTest.eq(#O.laneToward(c, c, 6, open), 0, "no lane onto his own tile")
	local s = O.stepToward(Position(104, 98, 7), c)
	SpireTest.eq(s.x .. "," .. s.y, "103,99", "a pull steps one tile toward him on each axis")
end)

SpireTest.add("boss mechanics step 5: all eleven monsters carry the mechanic, warn at least 2 s (the 10% chances: tools/gen_monsters.py)", function()
	local O = SpireOneMech
	local n = 0
	for name, def in pairs(O.DEFS) do
		n = n + 1
		SpireTest.eq(def.ms >= 2000, true, name .. " warns at least 2 s")
		SpireTest.eq(type(def.yell) == "string" and #def.yell > 0, true, name .. " yells")
		local m = Game.createMonster(name, Position(WorldPoints.camp_wolf_copse.x, WorldPoints.camp_wolf_copse.y,
			WorldPoints.camp_wolf_copse.z), true, true)
		SpireTest.eq(m ~= nil, true, name .. " can be made")
		if m then
			local found = false
			for _, e in ipairs(m:getEvents(CREATURE_EVENT_THINK) or {}) do
				found = found or e == "SpireOneMechThink"
			end
			SpireTest.eq(found, true, name .. " thinks with SpireOneMechThink")
			m:remove()
		end
	end
	SpireTest.eq(n, 11, "eleven monsters")
	-- Old Tusk beat a level-15 Vanguard before: his random charge is gone, so the warned one is not on top of it
	local tusk = MonsterType("Old Tusk")
	SpireTest.eq(#tusk:getAttackList(), 1, "Old Tusk: only his bite is left besides the warned Gore Charge")
	SpireTest.eq(O.DEFS["Old Tusk"].dmg[1] == -60 and O.DEFS["Old Tusk"].dmg[2] == -160, true, "the Gore Charge hits as his old charge did")
end)

SpireTest.add("mini-bosses: nobody fighting for a minute, whole again (and not while fought, nor before the minute)", function()
	SpireTest.eq(SpireBoss.shouldRest(1000, 1059, 100, 1800), false, "59 s alone: still hurt")
	SpireTest.eq(SpireBoss.shouldRest(1000, 1060, 100, 1800), true, "60 s alone: whole")
	SpireTest.eq(SpireBoss.shouldRest(1000, 2000, 1800, 1800), false, "already whole")
	SpireTest.eq(SpireBoss.shouldRest(nil, 2000, 100, 1800), false, "never fought")
	local at = WorldPoints.camp_wolf_copse
	local m = Game.createMonster("Old Tusk", Position(at.x, at.y, at.z), true, true)
	if not m then error("no Old Tusk") end
	m:addHealth(-(m:getMaxHealth() - 108)) -- 6%
	SpireBoss.rested[m:getId()] = os.time() - 30
	SpireOneMech.restCheck(os.time())
	SpireTest.eq(m:getHealth(), 108, "fought 30 s ago: still at 6%")
	SpireBoss.rested[m:getId()] = os.time() - 61
	local healed = SpireOneMech.restCheck(os.time())
	SpireTest.eq(m:getHealth(), m:getMaxHealth(), "alone a minute: whole")
	SpireTest.eq(table.concat(healed, ","), "Old Tusk", "and logged")
	SpireBoss.rested[m:getId()] = nil
	m:remove()
end)
