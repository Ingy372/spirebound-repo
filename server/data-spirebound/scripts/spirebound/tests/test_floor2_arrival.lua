-- Floor 2's arrival ledge (maps/floor2_arrival.py): the stair from Floor 1 comes out on the ledge on the Downs, and the
-- ledge itself is a safe zone as the old landing by the temple was (lead's call after the Floor 2 second walk,
-- 2026-12-08); the road beyond is not.
SpireTest.add("floor 2 arrival: the stair from Floor 1 lands on a safe ledge on the Downs, the road beyond is not safe", function()
	local land = WorldPoints.floor2_landing
	SpireTest.eq(land ~= nil, true, "a landing on Floor 2")
	SpireTest.eq(Floors.at(land), 2, "on Floor 2")
	SpireTest.eq(WorldPoints.f2_arrival_ledge ~= nil and WorldPoints.f2_arrival_ledge.x == land.x and WorldPoints.f2_arrival_ledge.y == land.y, true,
		"the landing is the arrival ledge")
	SpireTest.eq(SpirePvP.zoneAt(land), "town", "the ledge is a safe zone")
	SpireTest.eq(SpirePvP.zoneAt(Position(land.x, land.y + 5, land.z)) ~= "town", true, "the road below it is not")
	SpireTest.eq(Tile(land) ~= nil, true, "the landing tile exists")
	-- Jay, 2026-12-14 (Q153): "every floor should have at least 1 totally safe area from both monster and players"
	SpireTest.eq(Tile(land):hasFlag(TILESTATE_PROTECTIONZONE), true, "the ledge is a full protection zone: no monster can attack there")
	SpireTest.eq(Tile(Position(land.x, land.y + 5, land.z)):hasFlag(TILESTATE_PROTECTIONZONE), false, "the road below is not a protection zone")
	local temple = WorldPoints.f2_temple
	SpireTest.eq(math.max(math.abs(temple.x - land.x), math.abs(temple.y - land.y)) > 20, true, "the temple, the home point, is up in town")
end)
