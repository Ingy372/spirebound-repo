-- Upper storeys, stairs, ladders and roofs (map task: "add the stairs and roofs").
-- Goes through the real game path: the real map tiles, the server's own floor-change flags, the ladder action's own
-- "climb up" rule, and a creature actually stepping onto the stairs.

local function walkable(pos)
	local t = Tile(pos)
	return t ~= nil and t:getGround() ~= nil and t:isWalkable(false, false, false, false, true)
end

local function checkStairs(name)
	local s = WorldPoints["stairs_" .. name]
	if not s then error("no stairs point " .. name) end
	local up = Tile(s)
	SpireTest.eq(up ~= nil and up:hasFlag(TILESTATE_FLOORCHANGE), true, name .. ": stairs tile changes floor")
	local hole = Tile(Position(s.x, s.y, s.z - 1))
	SpireTest.eq(hole ~= nil and hole:hasFlag(TILESTATE_FLOORCHANGE_DOWN), true, name .. ": the tile above leads back down")
	SpireTest.eq(walkable(Position(s.x, s.y - 1, s.z - 1)), true, name .. ": landing upstairs is clear")
	SpireTest.eq(walkable(Position(s.x, s.y + 1, s.z)), true, name .. ": landing downstairs is clear")
end

SpireTest.add("map: stairs in the Guild Hall, the Millcross inn and two-storey houses work both ways", function()
	checkStairs("guild_hall")
	checkStairs("millcross_inn")
	local houses = 0
	for k, _ in pairs(WorldPoints) do
		local n = k:match("^stairs_(house_%d+)$")
		if n then
			checkStairs(n)
			houses = houses + 1
		end
	end
	SpireTest.eq(houses >= 4, true, "at least four two-storey houses")
end)

SpireTest.add("map: a creature walking onto stairs arrives upstairs", function()
	local s = WorldPoints.stairs_guild_hall
	local start = Position(s.x, s.y + 1, s.z)
	local npc = Game.createNpc("Guildwarden Sela", start, false, true)
	if not npc then error("could not place a test walker") end
	npc:teleportTo(start)
	local ret = npc:move(DIRECTION_NORTH)
	local p = npc:getPosition()
	npc:remove()
	SpireTest.eq(p.z, s.z - 1, "went up one level (move returned " .. tostring(ret) .. ")")
	SpireTest.eq(p.y, s.y - 1, "arrived on the landing north of the stairs")
end)

SpireTest.add("map: the Hunters' Hall ladder climbs to the loft and the trapdoor leads back", function()
	local l = WorldPoints.ladder_hunters_hall
	local t = Tile(l)
	local found = false
	for _, item in ipairs(t:getItems() or {}) do
		if table.contains(Game.getLadderIds(), item:getId()) then found = true end
	end
	SpireTest.eq(found, true, "a ladder the server's ladder action knows")
	local top = Position(l):moveUpstairs()
	SpireTest.eq(top.z, l.z - 1, "climbing goes up one level")
	SpireTest.eq(walkable(top), true, "and lands on the loft floor")
	local trap = Tile(Position(l.x, l.y, l.z - 1))
	SpireTest.eq(trap ~= nil and trap:hasFlag(TILESTATE_FLOORCHANGE_DOWN), true, "the trapdoor leads back down")
end)

SpireTest.add("map: upstairs of a two-storey house belongs to the house; buildings have roofs", function()
	for k, s in pairs(WorldPoints) do
		if k:match("^stairs_house_") then
			local below = Tile(Position(s.x - 1, s.y, s.z)):getHouse()
			local above = Tile(Position(s.x - 1, s.y, s.z - 1)):getHouse()
			SpireTest.eq(below ~= nil and above ~= nil and below:getId() == above:getId(), true, k .. ": upstairs is part of the same house")
		end
	end
	local g = WorldPoints.stairs_guild_hall
	SpireTest.eq(SpirePvP.zoneAt(Position(g.x, g.y - 1, g.z - 1)), "town", "upstairs in town is still the town zone")
	-- the Hearth (depot, bank, Hearthstone) is the open court at the plaza's centre (Hearthgate v4.1); the Climbers'
	-- Temple north of it has the roof
	local chapel = WorldPoints.hearth_chapel
	local roof = Tile(Position(chapel.x, chapel.y, chapel.z - 1))
	SpireTest.eq(roof ~= nil and roof:getGround() ~= nil, true, "the Climbers' Temple has a roof over it")
end)

SpireTest.add("map: decoration never blocks a landing, start or entrance", function()
	local names = { "apex_watchtower", "pass_arena", "boss_room_floor1", "underkeep_entry", "arena_a", "arena_b",
		"arena_center", "siege_throne", "siege_gate_1", "siege_gate_2", "siege_gate_3", "siege_gate_4" }
	for k, _ in pairs(WorldPoints) do
		if k:match("^uk_door%d_dest$") then names[#names + 1] = k end
	end
	for _, n in ipairs(names) do
		local p = WorldPoints[n]
		if p then
			SpireTest.eq(walkable(p), true, n .. " is walkable")
		end
	end
	-- the apex cave: where the rope spot drops you
	local e = WorldPoints.apex_cave_exit
	SpireTest.eq(walkable(Position(e.x + 1, e.y + 1, e.z)), true, "apex cave landing is walkable")
end)

SpireTest.add("map: Spire Manor has four levels joined by stairs, and only the shop can hand it out", function()
	for i = 1, 3 do
		checkStairs("spire_manor_" .. i)
	end
	local h
	for _, house in ipairs(Game.getHouses()) do
		if house:getName() == "Spire Manor" then h = house end
	end
	if not h then error("Spire Manor is not on the map") end
	local p = WorldPoints.spire_manor
	for dz = 0, 3 do
		local found = false
		for dx = -8, 8 do
			local t = Tile(Position(p.x + dx, p.y + 4, p.z - dz))
			if t and t:getHouse() and t:getHouse():getId() == h:getId() then found = true end
		end
		SpireTest.eq(found, true, "the manor has rooms on level " .. (p.z - dz))
	end
	SpireTest.eq(SpireShop.SHOP_HOUSES["Spire Manor"], "manor", "!buyhouse refuses it")
	SpireTest.eq(SpireShop.get("spire_manor").kind, "house", "the shop sells its deed")
	-- who may take it: lib/spirebound/paid_houses.lua (test_housing.lua); it now stays with its account across seasons
	SpireTest.eq((SpirePaid.buyCheck({ taken = false, price = 5500, grade = "manor", coins = 6000 })), true, "free, and the coins are there")
	SpireTest.eq((SpirePaid.buyCheck({ taken = true, price = 5500, grade = "manor", coins = 6000 })), false, "already owned")
	-- furniture and decorations come back in a new season; outfits and mounts follow the account anyway
	local back = SpireShop.toRedeliver({ piece_regent_candelabrum = 2, outfit_gilded_duelist = 1 }, 1, 2)
	SpireTest.eq(#back == 1 and back[1].entry.id == "piece_regent_candelabrum" and back[1].count == 2, true, "two candelabra come back")
	SpireTest.eq(#SpireShop.toRedeliver({ piece_regent_candelabrum = 2 }, 2, 2), 0, "not twice in the same season")
end)
