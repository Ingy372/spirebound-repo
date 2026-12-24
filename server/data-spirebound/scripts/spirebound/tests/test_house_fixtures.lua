-- Roadmap 3.5: house fixtures
SpireTest.add("house fixtures: kits, trophies, pond, mannequins, Housewright", function()
	SpireTest.eq(SpireHouses.canBuild(23398, true, true, true), true, "owner builds the dummy on the house floor")
	SpireTest.eq(select(2, SpireHouses.canBuild(23398, false, true, true)), "Put the kit on the floor of your house first.", "not from a backpack")
	SpireTest.eq(select(2, SpireHouses.canBuild(23398, true, false, true)), "You can only build this inside a house.", "houses only")
	SpireTest.eq(select(2, SpireHouses.canBuild(23398, true, true, false)), "Only the owner or a subowner can build here.", "owner only")
	SpireTest.eq(SpireHouses.canBuild(3031, true, true, true), false, "gold is not a kit")
	for kit, built in pairs(SpireHouses.KITS) do
		local k, b = ItemType(kit), ItemType(built)
		if k:getId() == 0 or not k:isPickupable() then error("kit " .. kit .. " is not a takeable item") end
		if b:getId() == 0 or b:isPickupable() then error("kit " .. kit .. " builds " .. built .. ", which is not furniture") end
	end
	for _, r in ipairs(SpirePath.REWARDS) do
		local name = r.name or ""
		if name:find(" kit$") and not SpireHouses.FURNITURE_KITS[r.item] then
			error("Season Path kit " .. r.item .. " can't be built")
		end
	end
	SpireTest.eq(ItemType(28559):getId(), 28559, "house exercise dummy exists")
	local lines = SpireHouses.trophyLines({ ["Gate Hound"] = { first = 100, kills = 3 }, ["Axe-Lord"] = { first = 200, kills = 1 } })
	SpireTest.eq(lines[1]:sub(1, 10), "Gate Hound", "oldest trophy first")
	SpireTest.eq(lines[2]:sub(-6), "1 time", "singular")
	SpireTest.eq(SpireHouses.pondBait(4, nil, 10), 9, "5 worms + 1 per fish kind")
	SpireTest.eq(SpireHouses.pondBait(4, 10, 10), 0, "once a day")
	SpireTest.eq(SpireHouses.pondBait(40, 9, 10), 20, "capped at 20")
	-- HB6b gardens (Jay, Q186: "not every house has to have a garden")
	SpireTest.eq(SpireGarden.planters("house"), 0, "a plain house has no garden")
	SpireTest.eq(SpireGarden.planters("mansion"), 0, "nor a plain gold mansion")
	SpireTest.eq(SpireGarden.planters("estate_garden"), 2, "a garden estate: 2 planters")
	SpireTest.eq(SpireGarden.planters("manor"), 4, "Spire Manor: 4 planters")
	SpireTest.eq(SpireGarden.state(nil, 100), "empty", "an empty planter")
	SpireTest.eq(SpireGarden.state({ crop = "truffle", at = 100 }, 100 + 3600), "growing", "growing an hour in")
	SpireTest.eq(SpireGarden.state({ crop = "truffle", at = 100 }, 100 + 20 * 3600), "ripe", "ripe after 20 hours")
	SpireTest.eq(SpireGarden.crop("berry").item, 3588, "berry: a bramble berry")
	SpireTest.eq(SpireGarden.crop("sling herb").item, 3738, "by its full name")
	SpireTest.eq(SpireGarden.crop("rose"), nil, "only the four crops")
	SpireTest.eq(SpireGarden.pondFish({ hearth_minnow = "Hearth Minnow", silver_carp = "Silver Carp" }), 3579, "the best stocked fish")
	SpireTest.eq(SpireGarden.pondFish({}), nil, "an empty pond gives no fish")
	for _, c in ipairs(SpireGarden.CROPS) do
		if ItemType(c.item):getId() == 0 then error("crop " .. c.key .. " is no item") end
	end
	SpireTest.eq(type(GUEST_LIST), "number", "house guest list constant")
	local found = Npc("Housewright Orla") ~= nil
	SpireTest.eq(found, true, "Housewright Orla stands in Hearthgate")
end)

-- Jay's playtest 2026-11-13: timber shops had a "gate of expertise" (level door) that refused everyone.
-- No level or quest door may stand in Hearthgate unless a script gave it a level/quest number.
SpireTest.add("hearthgate: every door is an ordinary door", function()
	local locked = {}
	for _, t in ipairs({ LevelDoorTable, QuestDoorTable }) do
		for _, d in ipairs(t) do
			if d.openDoor then locked[d.openDoor] = true end
			if d.closedDoor then locked[d.closedDoor] = true end
		end
	end
	local bad, doors = {}, 0
	for z = 5, 7 do
		for x = 1176, 1176 + 112 do
			for y = 1236, 1236 + 96 do
				local tile = Tile(Position(x, y, z))
				if tile then
					for _, item in ipairs(tile:getItems() or {}) do
						if item:getType():isDoor() then doors = doors + 1 end
						if locked[item:getId()] and item:getActionId() == 0 then
							table.insert(bad, string.format("%d at %d,%d,%d", item:getId(), x, y, z))
						end
					end
				end
			end
		end
	end
	if doors < 20 then error("only " .. doors .. " doors found in Hearthgate") end
	if #bad > 0 then error("locked doors: " .. table.concat(bad, "; ", 1, math.min(#bad, 5))) end
end)

SpireTest.add("fixture items keep their shop mark and their own name through a save and a restore (CR8)", function()
	local bag = Game.createItem(2854, 1)
	local it = bag:addItem(3031, 7)
	it:setCustomAttribute("sb_shop", "lantern_gold")
	it:setAttribute(ITEM_ATTRIBUTE_NAME, "festival coin")
	local m, a = SpireFixtureItems.marksOf(it)
	local store = kv.scoped("spirebound-test-fixture-marks")
	store:set("rec", { { i = 1, id = it:getId(), n = it:getCount(), m = m, a = a } })
	local e = store:get("rec")[1]
	local back = bag:addItem(e.id, e.n)
	SpireFixtureItems.putMarks(back, e.m, e.a)
	SpireTest.eq(back:getCustomAttribute("sb_shop"), "lantern_gold", "the shop mark is back")
	SpireTest.eq(back:getName(), "festival coin", "its own name is back")
	SpireTest.eq(back:getCount(), 7, "and its count")
	store:remove("rec")
	bag:remove()
end)
