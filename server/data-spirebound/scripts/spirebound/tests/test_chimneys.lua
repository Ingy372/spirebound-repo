-- HB14: a chimney with its smoke stands on the topmost tile over every house-set hearth (tools/mapgen.py Map.chimneys).
-- The map build leaves them off while the piece waits for Jay (tools/make_house_set.py PENDING): then there are none to
-- check and the test says so. Built with SPIRE_HOUSESET_TEST=1 (a test copy), all 18 hearths have one.
local CHIMNEY, HEARTH = 33297, 33296

SpireTest.add("HB14 every chimney stands over a house-set hearth", function()
	local n = 0
	for name, pos in pairs(WorldPoints) do
		if name:find("^chimney_") then
			n = n + 1
			local tile = Tile(pos)
			SpireTest.eq(tile and tile:getItemById(CHIMNEY) ~= nil, true, name .. ": the chimney is on its tile")
			local below
			for z = pos.z + 1, 7 do
				local t = Tile(Position(pos.x, pos.y, z))
				if t and t:getItemById(HEARTH) then
					below = t
					break
				end
			end
			SpireTest.eq(below ~= nil, true, name .. ": a hearth stands under it")
			local house = below and below:getHouse()
			SpireTest.eq(house ~= nil, true, name .. ": the hearth is in a house")
		end
	end
	if n == 0 then
		logger.info("[SPIRETEST] note: HB14: no chimneys on this map (the piece waits for Jay's yes)")
	else
		SpireTest.eq(n, 18, "chimneys over the 18 house-set hearths")
	end
end)
