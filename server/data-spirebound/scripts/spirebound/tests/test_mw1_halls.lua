-- MW1 (2026-12-21): the redesigned Pass, played through the real map and the real Gate Hound (maps/spire_foot.py
-- hound_pit). Four stone pillars stand in the pit a few steps from the Hound's stake; the Hound standing next to one
-- of them cannot howl at the tile behind it, and the open ring round its spawn is still whole.
local PILLAR = 2152

local function pillarsInPit()
	local a = WorldPoints.pass_arena -- the pit's middle (layout_floor1: px + 12, py + 10)
	local found = {}
	for dx = -9, 9 do
		for dy = -7, 7 do
			local t = Tile(Position(a.x + dx, a.y + dy, a.z))
			if t and t:getItemById(PILLAR) then
				table.insert(found, Position(a.x + dx, a.y + dy, a.z))
			end
		end
	end
	return found
end

local function hasTile(list, pos)
	for _, p in ipairs(list) do
		if p.x == pos.x and p.y == pos.y then
			return true
		end
	end
	return false
end

SpireTest.add("map (MW1): the Pass has four pillars in its pit and an open ring round the Hound's stake", function()
	local pillars = pillarsInPit()
	SpireTest.eq(#pillars, 4, "four stone pillars stand in the pit")
	local s = WorldPoints.gate_hound_spawn
	SpireTest.eq(#SpireBoss.howlTiles(Position(s.x, s.y, s.z)), 16, "from its stake the howl strikes the whole ring")
	for dx = -2, 2 do
		for dy = -2, 2 do
			local t = Tile(Position(s.x + dx, s.y + dy, s.z))
			SpireTest.eq(t ~= nil and not t:hasFlag(TILESTATE_BLOCKSOLID), true,
				"nothing solid within two tiles of the stake (" .. dx .. "," .. dy .. ")")
		end
	end
end)

SpireTest.add("fight (MW1): the real Gate Hound beside each pillar spares the tile behind it", function()
	local s = WorldPoints.gate_hound_spawn
	local hound
	for _, c in ipairs(Game.getSpectators(Position(s.x, s.y, s.z), false, false, 12, 12, 12, 12)) do
		if c:getName() == "Gate Hound" then
			hound = c
		end
	end
	local made = false
	if not hound then -- the labyrinth already open on this database: the Hound may be dead and waiting; bring one
		hound = Game.createMonster("Gate Hound", Position(s.x, s.y, s.z), true, true)
		made = true
	end
	SpireTest.eq(hound ~= nil, true, "the Gate Hound is in the Pass")
	if not hound then
		return
	end
	local home = hound:getPosition()
	for i, p in ipairs(pillarsInPit()) do
		-- the Hound stands one tile west of the pillar: the tile one east of the pillar is in its ring and hidden
		local stand = Position(p.x - 1, p.y, p.z)
		local behind = Position(p.x + 1, p.y, p.z)
		local open = Position(p.x - 3, p.y, p.z)
		hound:teleportTo(stand, false)
		local at = hound:getPosition()
		SpireTest.eq(at.x == stand.x and at.y == stand.y, true, "pillar " .. i .. ": the Hound stands beside it")
		local ring = SpireBoss.howlTiles(at)
		SpireTest.eq(hasTile(ring, behind), false, "pillar " .. i .. ": the tile behind the pillar is spared")
		SpireTest.eq(hasTile(ring, open), true, "pillar " .. i .. ": the open tile on the Hound's own side is struck")
	end
	if made then
		hound:remove()
	else
		hound:teleportTo(home, false)
	end
end)

SpireTest.add("map (MW1): both Axe-Lord halls keep a clear floor round the boss and a way out", function()
	for _, name in ipairs({ "axe_lord_spawn", "boss_private_floor1" }) do
		local p = WorldPoints[name]
		SpireTest.eq(p ~= nil, true, name .. " is on the map")
		local t = Tile(Position(p.x, p.y, p.z))
		SpireTest.eq(t ~= nil and not t:hasFlag(TILESTATE_BLOCKSOLID), true, name .. ": the boss's tile is open")
	end
	for _, name in ipairs({ "boss_room_exit", "boss_private_floor1_exit" }) do
		SpireTest.eq(WorldPoints[name] ~= nil, true, name .. " (the way out) is on the map")
	end
end)
