-- Roadmap HL6: Floor 2's twelve secrets as real places (lib/spirebound/floor2_secrets.lua,
-- scripts/spirebound/floor2_secrets.lua, maps/floor2_secrets.py). Found by real characters in
-- tools/loadtest.py review --only HL6; these check the rules and that every place is on the map and ready.
local F = SpireFloor2Secrets

SpireTest.add("floor 2 secrets: twelve riddled secrets, each found by doing something at a real place", function()
	local n = 0
	for _, s in ipairs(SpireSecrets.list) do
		if s.floor == 2 then
			n = n + 1
			SpireTest.eq(s.act, true, s.id .. " is found by doing, not by a bare tile")
			SpireTest.eq(F.ROWS[s.id] ~= nil and s.name == F.ROWS[s.id].name, true, s.id .. " has its real name")
			SpireTest.eq(type(s.reward), "table", s.id .. " has a reward to keep")
			SpireTest.eq(s.reward.gold == nil, true, s.id .. " pays only the floor's purse in gold")
			local p = WorldPoints[s.point]
			SpireTest.eq(p ~= nil and Tile(Position(p.x, p.y, p.z)) ~= nil, true, s.id .. "'s place is on the map")
			SpireTest.eq(SpireSecrets.byPos[p.x .. ":" .. p.y .. ":" .. p.z] == nil, true, s.id .. " is not a step trigger")
		end
	end
	SpireTest.eq(n, 12, "twelve Floor 2 secrets")
	SpireTest.eq(F.place(), 17, "every pegged rock, worn stone, chime, bone pile, fir, wall, tent and plank is tagged")
	SpireTest.eq(SpireKeepsakes.get("fallen_colours") ~= nil, true, "the Fallen Colours keepsake exists")
	for _, name in ipairs({ "cistern_entry", "cistern_exit", "nest_top", "nest_foot", "lamb_home", "lamb_dell", "lip_landing",
		"chime_listener", "bull_inside", "bull_outside", "pedlar", "grotto_stair", "grotto_pictures_floor" }) do
		SpireTest.eq(WorldPoints["f2_" .. name] ~= nil, true, "f2_" .. name .. " is on the map")
	end
end)

SpireTest.add("floor 2 secrets: the stones' order, the chime's strikes and the fall", function()
	local done, fin = 0, false
	for _, k in ipairs({ 1, 2, 3, 4, 5 }) do
		done, fin = F.kneel(done, k)
	end
	SpireTest.eq(fin, true, "one to five in order wakes the ring")
	done = F.kneel(2, 4)
	SpireTest.eq(done, 0, "out of order, the ring forgets")
	done = F.kneel(3, 1)
	SpireTest.eq(done, 1, "touching the first again starts over")
	local t, rang = F.strike({}, 100)
	t, rang = F.strike(t, 105)
	SpireTest.eq(rang, false, "two strikes are not enough")
	t, rang = F.strike(t, 110)
	SpireTest.eq(rang, true, "three within the window ring out")
	t, rang = F.strike({ 100, 101 }, 100 + F.CHIME_WINDOW + 5)
	SpireTest.eq(rang, false, "strikes too far apart do not")
	SpireTest.eq(F.fallDamage(1000, 1000), 150, "the fall costs 15% of your health")
	SpireTest.eq(F.fallDamage(1000, 40), 39, "the fall never kills")
end)

SpireTest.add("floor 2 secrets: the pedlar at her pitch and the lamb in its fold", function()
	local function npcNear(point, name)
		local p = WorldPoints["f2_" .. point]
		for _, c in ipairs(Game.getSpectators(Position(p.x, p.y, p.z), false, false, 2, 2, 2, 2)) do
			if c:isNpc() and c:getName() == name then
				return true
			end
		end
		return false
	end
	SpireTest.eq(npcNear("pedlar", F.PEDLAR), true, "the pedlar stands behind the barn")
	F.placeLamb()
	SpireTest.eq(npcNear("lamb_home", F.LAMB), true, "the lamb bleats in the fold")
	local path = F.lambPath(Position(WorldPoints.f2_lamb_home.x, WorldPoints.f2_lamb_home.y, 7),
		Position(WorldPoints.f2_lamb_dell.x, WorldPoints.f2_lamb_dell.y, 7))
	SpireTest.eq(path ~= nil and #path > 10, true, "the lamb has a way to the dell (" .. (path and #path or 0) .. " steps)")
end)
