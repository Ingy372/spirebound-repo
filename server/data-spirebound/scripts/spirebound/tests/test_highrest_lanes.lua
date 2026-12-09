-- HL14 (Q152): Highrest's outskirts, 25 ordinary gold houses on Wether Lane, Ridgeview Lane and the Pass Road
-- (maps/highrest_lanes.py, house ids 230-254). Each is a real house of Highrest's town, sold for gold at Floor 2's price
-- per tile (what !buyhouse charges), never a Spire Shop house.
SpireTest.add("Highrest outskirts: 25 gold houses of Highrest, sold at Floor 2's price per tile", function()
	local highrest = nil
	for _, t in ipairs(Game.getTowns()) do
		if t:getName() == "Highrest" then highrest = t end
	end
	SpireTest.eq(highrest ~= nil, true, "Highrest is a town")
	local n, wrong = 0, {}
	for hid = 230, 254 do
		local h = House(hid)
		if h then
			n = n + 1
			if not highrest or h:getTown():getId() ~= highrest:getId() then
				table.insert(wrong, hid .. " is not Highrest's")
			end
			local oven = WorldPoints["house_oven_" .. hid]       -- (the engine fills a house's tile list lazily)
			local tile = oven and Tile(oven)
			if not (tile and tile:getHouse() and tile:getHouse():getId() == hid) then
				table.insert(wrong, hid .. " has no tile of its own at its oven")
			end
			local tier = SpirePortals.tierOf(hid)
			if tier ~= "house" or SpirePortals.isPaid(tier) then
				table.insert(wrong, hid .. " is not an ordinary gold house")
			end
			local floor = SpireHouses.floorOfTown(h:getTown():getId())
			local price = SpireHouses.housePrice(h)
			if floor ~= 2 or price ~= SpireHouses.priceFor(h:getPrice(), 2) or price <= h:getPrice() then
				table.insert(wrong, string.format("%d: floor %d, price %d for %d engine gold", hid, floor, price, h:getPrice()))
			end
		end
	end
	SpireTest.eq(n, 25, "25 houses with ids 230-254")
	SpireTest.eq(table.concat(wrong, "; "), "", "each is Highrest's, an ordinary gold house, at Floor 2's price")
end)
