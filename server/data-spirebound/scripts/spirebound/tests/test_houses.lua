-- Phase 3: houses.
SpireTest.add("houses: head start, portal rules, dice", function()
	local now = 1000000
	local rec = { untilTime = now + 3600, credited = { "Hero" }, cap = 5, sold = 0 }
	SpireTest.eq((SpireHouses.headStartAllows(rec, "Hero", now)), true, "credited may buy")
	SpireTest.eq((SpireHouses.headStartAllows(rec, "Late", now)), false, "others wait")
	SpireTest.eq((SpireHouses.headStartAllows(rec, "Late", now + 3600)), true, "after the hour anyone may buy")
	rec.sold = 5
	SpireTest.eq((SpireHouses.headStartAllows(rec, "Hero", now)), false, "cap reached")
	SpireTest.eq((SpireHouses.headStartAllows(nil, "Anyone", now)), true, "no head start running")
	SpireTest.eq((SpirePortals.targetAllowed({ zone = "open" })), true, "a field is fine")
	SpireTest.eq((SpirePortals.targetAllowed({ zone = "bossroom" })), false, "boss rooms refused")
	SpireTest.eq((SpirePortals.targetAllowed({ zone = "deadzone" })), false, "deadzones refused")
	SpireTest.eq((SpirePortals.targetAllowed({ zone = "open", nearBoss = true })), false, "near a boss refused")
	SpireTest.eq((SpirePortals.targetAllowed({ zone = "open", secret = true })), false, "secret tiles refused")
	local win, cut = SpireHouses.dicePayout(1000)
	SpireTest.eq(win, 1900, "winner gets 2x minus 5%")
	SpireTest.eq(cut, 100, "100 gold destroyed")
	SpireTest.eq(SpireHouses.diceWins("high", 4), true, "4 is high")
	SpireTest.eq(SpireHouses.diceWins("low", 4), false, "4 is not low")
end)

SpireTest.add("houses: houses loaded with doorways, house spells use our words", function()
	local n = 0
	for _, h in ipairs(Game.getHouses()) do
		n = n + 1
		local entry = h:getExitPosition()
		if not Tile(entry) then error(h:getName() .. " has no entry tile") end
	end
	if n < 9 then error("only " .. n .. " houses") end
	SpireTest.eq(Spell("House Guest List") ~= nil, true, "house guest list spell")
end)

SpireTest.add("houses: relist announcements for houses that lost their owner", function()
	local freed = SpireHouses.freedHouses({ ["3"] = true, ["7"] = true, ["9"] = true }, { ["7"] = true, ["12"] = true })
	SpireTest.eq(#freed, 2, "two houses freed")
	SpireTest.eq(freed[1], "3", "house 3 freed")
	SpireTest.eq(SpireHouses.relistText({}), nil, "nothing freed: no message")
	SpireTest.eq(SpireHouses.relistText({ "Mill Row 1 (Hearthgate)" }), "Back on the market: Mill Row 1 (Hearthgate). Say !buyhouse at the door.", "one house")
	local many = SpireHouses.relistText({ "a", "b", "c", "d", "e" })
	SpireTest.eq(many:sub(1, 34), "5 houses are back on the market, i", "many houses summarised")
	SpireTest.eq(type(House) == "table" or type(House) == "userdata" or type(House) == "function", true, "House class exists")
	SpireTest.eq(#Game.getHouses() > 0, true, "the map has houses")
end)

-- R10c: house prices by floor
SpireTest.add("houses: a house costs more on higher floors", function()
	SpireTest.eq(SpireHouses.priceFor(43000, 1), 43000, "Floor 1: 1,000 a tile")
	SpireTest.eq(SpireHouses.priceFor(43000, 3) > 43000, true, "Floor 3 costs more")
	SpireTest.eq(SpireHouses.priceFor(43000, 10) > SpireHouses.priceFor(43000, 3), true, "Floor 10 costs most")
	SpireTest.eq(SpireHouses.floorOfTown(SpireHouses.floorTown[3]), 3, "Floor 3's town is on Floor 3")
	SpireTest.eq(SpireHouses.floorOfTown(1), 1, "Hearthgate is Floor 1")
end)
