-- The zone rule (lib/spirebound/pvp.lua SpirePvP.zoneAt, 2026-12-22): later rectangles win, except that a boss room,
-- then a town, wins over any other rectangle covering the same tile. Found by the AI6 played check: Floor 2's
-- floor-wide "open" hid its underground boss room, and Floor 1's "open" and "guarded" hid the Estates quarter's town.
SpireTest.add("zones: a boss room or a town wins over a wider zone listed after it", function()
	local zones = {
		{ tier = "bossroom", x1 = 10, y1 = 10, x2 = 20, y2 = 20, z = 7 },
		{ tier = "town", x1 = 30, y1 = 30, x2 = 40, y2 = 40, z = 7 },
		{ tier = "open", x1 = 0, y1 = 0, x2 = 100, y2 = 100, z = -1 },
		{ tier = "guarded", x1 = 25, y1 = 25, x2 = 45, y2 = 45, z = 7 },
		{ tier = "contested", x1 = 60, y1 = 60, x2 = 70, y2 = 70, z = 7 },
	}
	SpireTest.eq(SpirePvP.tierOf(zones, Position(15, 15, 7)), "bossroom", "the boss room")
	SpireTest.eq(SpirePvP.tierOf(zones, Position(35, 35, 7)), "town", "the town under a later guarded ring")
	SpireTest.eq(SpirePvP.tierOf(zones, Position(27, 27, 7)), "guarded", "otherwise the later one")
	SpireTest.eq(SpirePvP.tierOf(zones, Position(65, 65, 7)), "contested", "a later special zone over open")
	SpireTest.eq(SpirePvP.tierOf(zones, Position(15, 15, 8)), "open", "another level")
	SpireTest.eq(SpirePvP.tierOf(zones, Position(500, 500, 7)), nil, "no zone at all")
end)

SpireTest.add("zones: on the real map, Floor 2's underground boss room and the Estates are what their builders made", function()
	SpireTest.eq(SpirePvP.zoneAt(Position(2020, 1189, 11)), "bossroom", "Floor 2's underground boss room")
	SpireTest.eq(SpirePvP.zoneAt(Position(1310, 1310, 7)), "town", "the Estates quarter")
	SpireTest.eq(SpirePvP.zoneAt(WorldPoints.temple_hearthgate), "town", "Hearthgate")
	SpireTest.eq(SpireMounts.zoneTier(Position(2020, 1189, 11)), "bossroom", "the riding rule reads the same zone")
end)

SpireTest.add("PvP rules are asked by the engine's own combat event (2026-12-22)", function()
	-- Canary 3.6.1 ignores what the creatureOnTargetCombat EventCallback returns: on a test copy a level 40 killed a level
	-- 15, a new climber and a player in the Estates with real swings. The engine's Creature:onTargetCombat asks first now.
	local f = io.open("data/events/scripts/creature.lua", "r")
	local text = f and f:read("*a") or ""
	if f then f:close() end
	SpireTest.eq(text:find("SpirePvP.attackResult", 1, true) ~= nil, true, "Creature:onTargetCombat calls SpirePvP.attackResult")
	SpireTest.eq(type(SpirePvP.outsideHit), "table", "Contested and Deadzone fights take the engine's white skull back off")
end)
