-- The housing ladder's rules (DESIGN.md 7.3-7.6): portals, guests, paid houses, tiers. Pure functions.

SpireTest.add("housing: portal counts, free and paid moves by tier (DESIGN.md 7.5)", function()
	SpireTest.eq(SpirePortals.count("house", 1), 1, "a gold house: 1 portal")
	SpireTest.eq(SpirePortals.count("mansion", 1), 1, "a gold mansion: 1")
	SpireTest.eq(SpirePortals.count("estate_garden", 1) .. SpirePortals.count("estate_town", 1) .. SpirePortals.count("estate_grand", 1), "234", "estates 2, 3, 4")
	SpireTest.eq(SpirePortals.count("manor", 1), 6, "the Floor 1 manor: 6")
	SpireTest.eq(SpirePortals.count("manor", 10), 9, "the Floor 10 manor: 9")
	-- a gold house pays from its first move
	local rec = SpirePortals.normalise(nil, 1, "g7")
	local here = { x = 1, y = 2, z = 7 }
	local cost, kind = SpirePortals.moveCost(rec, 1, "house", 1, 1)
	SpireTest.eq(cost .. kind, "0first", "setting it the first time is free")
	SpirePortals.noteMove(rec, 1, kind, here, 1)
	local fees = {}
	for _ = 1, 6 do
		local c, k = SpirePortals.moveCost(rec, 1, "house", 1, 1)
		table.insert(fees, c)
		SpirePortals.noteMove(rec, 1, k, here, 1)
	end
	SpireTest.eq(table.concat(fees, ","), "550,1700,6700,17900,33500,33500", "then the rising fee, 15 hours from the 5th on")
	-- an estate: 2 free moves per portal, then pay; the other portal has its own count
	local e = SpirePortals.normalise(nil, 1, "a5")
	SpirePortals.noteMove(e, 1, "first", here, 1)
	local k1 = select(2, SpirePortals.moveCost(e, 1, "estate_garden", 1, 1))
	SpirePortals.noteMove(e, 1, k1, here, 1)
	local k2 = select(2, SpirePortals.moveCost(e, 1, "estate_garden", 1, 1))
	SpirePortals.noteMove(e, 1, k2, here, 1)
	SpireTest.eq(k1 .. k2, "freefree", "two free moves")
	SpireTest.eq((SpirePortals.moveCost(e, 1, "estate_garden", 1, 1)), 550, "the third move is paid")
	SpireTest.eq(select(2, SpirePortals.moveCost(e, 2, "estate_garden", 1, 1)), "first", "portal 2 counts on its own")
	-- a new floor opens: one free move each, not adding up
	SpireTest.eq(select(2, SpirePortals.moveCost(e, 1, "estate_garden", 1, 2)), "opening", "Floor 2 opened: a free move")
	SpirePortals.noteMove(e, 1, "opening", here, 2)
	SpireTest.eq(select(2, SpirePortals.moveCost(e, 1, "estate_garden", 1, 2)), "paid", "only one per opening")
	-- a new season resets the counters, keeps the spot; a new owner starts over
	local s2 = SpirePortals.normalise(e, 2, "a5")
	SpireTest.eq(s2.t["1"] ~= nil and select(2, SpirePortals.moveCost(s2, 1, "estate_garden", 1, 1)) == "free", true, "new season: free moves again")
	SpireTest.eq(SpirePortals.normalise(e, 2, "a6").t["1"], nil, "another owner: portals unset")
end)

SpireTest.add("housing: portal limits and guests", function()
	SpireTest.eq((SpirePortals.targetAllowed({ zone = "open", inFight = true })), false, "never in a fight")
	SpireTest.eq((SpirePortals.targetAllowed({ zone = "open", tutorial = true })), false, "never the tutorial")
	SpireTest.eq((SpirePortals.targetAllowed({ zone = "open", partyCave = true })), false, "never a party cave")
	SpireTest.eq((SpirePortals.targetAllowed({ zone = "open", house = true })), false, "never a house")
	SpireTest.eq((SpirePortals.targetAllowed({ zone = "guarded" })), true, "a hunting ground is fine")
	SpireTest.eq(SpirePortals.guestLimit("house") .. SpirePortals.guestLimit("mansion") .. SpirePortals.guestLimit("estate_town") .. SpirePortals.guestLimit("manor"), "24410", "guests 2, 4, 4, 10")
	local lists = { "Alt One", "#a note\nGuest A\n*\nGuest B\nGuest C" }
	SpireTest.eq(SpirePortals.guestRank("Guest A", lists, { ["alt one"] = true }), 1, "the owner's own account does not count")
	SpireTest.eq(SpirePortals.guestRank("Guest C", lists, { ["alt one"] = true }), 3, "third guest")
	SpireTest.eq(SpirePortals.guestRank("Stranger", lists, {}), nil, "not on the list")
	SpireTest.eq((SpirePortals.mayUse({ guestRank = 3, limit = 2 })), false, "the third guest of a gold house is refused")
	SpireTest.eq((SpirePortals.mayUse({ guestRank = 2, limit = 2, reached = 1, targetFloor = 1 })), true, "the second may go")
	SpireTest.eq((SpirePortals.mayUse({ guestRank = 1, limit = 4, reached = 1, targetFloor = 2 })), false, "never to a floor the guest has not reached")
	SpireTest.eq((SpirePortals.mayUse({ guestRank = 1, limit = 4, reached = 1, targetFloor = 1, levelOk = false })), false, "never into a ground above the guest's level")
	SpireTest.eq((SpirePortals.mayUse({ isOwner = true, inFight = true })), false, "the owner neither, in a fight")
	SpireTest.eq((SpirePortals.mayUse({ isOwner = true, touring = true })), false, "nobody on a tour")
end)

SpireTest.add("housing: paid houses belong to the account (DESIGN.md 7.3)", function()
	local ok, _w, cost, how = SpirePaid.buyCheck({ price = 1500, grade = "estate_garden", coins = 2000 })
	SpireTest.eq(tostring(ok) .. cost .. how, "true1500new", "a first estate")
	ok, _w, cost, how = SpirePaid.buyCheck({ price = 5000, grade = "estate_grand", coins = 3600, held = { house = "Rosewater Estate", price = 1500 } })
	SpireTest.eq(tostring(ok) .. cost .. how, "true3500tradeup", "trading up costs the difference")
	SpireTest.eq((SpirePaid.buyCheck({ price = 1500, coins = 9000, held = { house = "Highcrest Estate", price = 5000 } })), false, "one paid house per account: no second one, no trading down")
	ok, _w, cost, how = SpirePaid.buyCheck({ price = 3000, grade = "estate_town", coins = 0, deed = "estate_town" })
	SpireTest.eq(tostring(ok) .. cost .. how, "true0deed", "a quiet owner's deed buys the same grade")
	local now = 1000000
	local rec = { price = 1500, boughtAt = now - 3600, refundable = true }
	SpireTest.eq((SpirePaid.refundCheck(rec, now, nil, 3)), true, "within 72 hours: refund")
	SpireTest.eq((SpirePaid.refundCheck(rec, now + 72 * 3600, nil, 3)), false, "not after 72 hours")
	SpireTest.eq((SpirePaid.refundCheck(rec, now, 3, 3)), false, "once per account per season")
	SpireTest.eq((SpirePaid.refundCheck({ price = 1500, boughtAt = now, refundable = false }, now, nil, 3)), false, "nothing to refund on a house kept from last season")
	SpireTest.eq(SpirePaid.quiet(now - 61 * 86400, now), true, "60 days quiet: back on sale")
	SpireTest.eq(SpirePaid.quiet(now - 59 * 86400, now), false, "59 days: still theirs")
	SpireTest.eq(SpirePaid.needsRestore({ account = 4 }, 4, 0), true, "after a season wipe the account gets it back")
	SpireTest.eq(SpirePaid.needsRestore({ account = 4 }, 5, 0), false, "not another account")
end)

SpireTest.add("housing: what each tier has (DESIGN.md 7.6)", function()
	local t = SpireHouseTier.T
	SpireTest.eq(t.house.mannequins .. t.mansion.mannequins .. t.estate_town.mannequins .. t.manor.mannequins, "13310", "mannequins 1, 3, 3, 10")
	SpireTest.eq(t.house.stands .. "," .. t.estate_grand.stands .. "," .. t.manor.stands, "2,6,0", "trophy stands 2, 6, the whole gallery")
	SpireTest.eq(t.house.open .. t.mansion.open .. t.estate_garden.open .. t.manor.open, "2246", "Open House 2, 2, 4, 6 hours")
	SpireTest.eq((SpireHouseTier.openAllowed("manor", 1000, 1000 + 13 * 3600)), true, "the manor twice a day")
	SpireTest.eq((SpireHouseTier.openAllowed("estate_town", 1000, 1000 + 13 * 3600)), false, "an estate once a day")
	SpireTest.eq(t.house.circle, nil, "no Summoning Circle in a gold house")
	SpireTest.eq(t.mansion.circle .. t.estate_garden.circle .. t.manor.circle, "sigilsigilown", "sigils in mansions and estates, none in the manor")
	SpireTest.eq(#SpireHouseTier.onStands({ "a", "b", "c" }, 2), 3, "two stands show two trophies and a note")
	-- an inn room (QA24): the portal and the license, nothing else
	SpireTest.eq(t.room.mannequins .. "," .. t.room.stands .. "," .. t.room.open, "0,-1,0", "an inn room: no mannequin, stands or Open House")
	SpireTest.eq(#SpireHouseTier.onStands({ "a", "b" }, t.room.stands), 0, "an inn room shows no trophies")
	SpireTest.eq(SpirePortals.count("room", 1), 1, "an inn room has one portal")
	SpireTest.eq(SpirePortals.isPaid("room"), false, "an inn room is a gold rental")
	SpireTest.eq((SpireHouses.circleLockCheck(1000, 1000 + 3600)), false, "the private hall's boss lock blocks a house summon")
	SpireTest.eq((SpireHouses.circleLockCheck(1000, 1000 + 21 * 3600)), true, "after 20 hours it is free")
end)

SpireTest.add("housing: Spire Manor's guest houses and their letting rules (housing design 9)", function()
	SpireTest.eq(SpireGuest.cap(1), 2 * SpireLadder.GRADES[1].big.rent, "rent capped at twice a big house's weekly rent")
	SpireTest.eq((SpireGuest.letCheck({}, 5000, 1, true)), true, "the owner may let it within the cap")
	SpireTest.eq((SpireGuest.letCheck({}, SpireGuest.cap(1) + 1, 1, true)), false, "not above the cap")
	SpireTest.eq((SpireGuest.letCheck({}, 5000, 1, false)), false, "only the manor's owner")
	SpireTest.eq((SpireGuest.letCheck({ tenant = 5 }, 5000, 1, true)), false, "not while a tenant lives there")
	local burned, owed = SpireGuest.split(5000)
	SpireTest.eq(burned .. "/" .. owed, "750/4250", "15% destroyed, the rest to the owner")
	local ok = { mode = "let", bank = 9000, rent = 5000 }
	SpireTest.eq((SpireGuest.rentCheck(ok)), true, "to let, the gold is there: rent it")
	SpireTest.eq((SpireGuest.rentCheck({ mode = "let", bank = 9000, rent = 5000, hasGoldHouse = true })), false, "it counts as the tenant's one gold house")
	SpireTest.eq((SpireGuest.rentCheck({ mode = "keep", bank = 9000, rent = 5000 })), false, "not when the owner keeps it")
	local now = 1000000
	SpireTest.eq(SpireGuest.tick({ tenant = 5, nextDue = now + 10 }, now), "ok", "rent not due yet")
	SpireTest.eq(SpireGuest.tick({ tenant = 5, nextDue = now - 10 }, now), "due", "rent due")
	SpireTest.eq(SpireGuest.tick({ tenant = 5, nextDue = now - 10, graceUntil = now - 1 }, now), "evict", "out after 7 days' grace")
	SpireTest.eq(SpireGuest.tick({ tenant = 5, noticeEnds = now - 1 }, now), "notice_over", "the owner's notice ran out")
	SpireTest.eq(SpireGuest.normalise({ mode = "let", tenant = 5, season = 1 }, 2).tenant, nil, "tenancies end at the season reset")
	for n, hid in ipairs(SpireGuest.HOUSES) do
		local h = House(hid)
		SpireTest.eq(h ~= nil and SpirePortals.tierOf(hid), "guest_house", "guest house " .. n .. " is on the map")
		SpireTest.eq(#(SpirePortals.info(hid).portals or {}), 1, "with one portal")
		SpireTest.eq(SpireShop.SHOP_HOUSES[h:getName()], nil, "a gold house, not a shop house")
	end
end)

-- HL11 / HB9: Floor 2's paid houses (maps/floor2_houses.py) and their sale 24 hours after the floor opens
SpireTest.add("housing: a new floor's paid houses go on sale 24 hours after it opens (HB9)", function()
	local t0 = 2000000
	SpireTest.eq(SpirePaid.saleOpensAt(1, nil), 0, "Floor 1's are on sale from launch")
	SpireTest.eq(SpirePaid.saleOpensAt(2, nil), nil, "a closed floor's are not on sale")
	SpireTest.eq((SpirePaid.onSale(2, t0, t0 + 24 * 3600 - 60)), false, "a minute before the 24 hours: not yet")
	SpireTest.eq((SpirePaid.onSale(2, t0, t0 + 24 * 3600)), true, "at the announced hour: on sale")
	local text, rec = SpirePaid.saleNews(2, t0, t0 + 30, nil)
	SpireTest.eq(text ~= nil and text:find("Highrest", 1, true) ~= nil and rec.announced, true, "the opening announces the sale hour")
	SpireTest.eq((SpirePaid.saleNews(2, t0, t0 + 90, rec)), nil, "once")
	text, rec = SpirePaid.saleNews(2, t0, t0 + 24 * 3600 + 30, rec)
	SpireTest.eq(text ~= nil and rec.opened, true, "then the sale itself is announced")
	SpireTest.eq((SpirePaid.saleNews(2, t0, t0 + 25 * 3600, rec)), nil, "once")
	local ok, _w, cost, how = SpirePaid.buyCheck({ price = 1500, grade = "estate_garden", coins = 0, floor = 2, moveFree = true,
		held = { house = "Willowmere Estate", price = 1500, floor = 1 } })
	SpireTest.eq(tostring(ok) .. tostring(cost) .. tostring(how), "true0move", "the same-price estate on a newly opened floor: a free move")
	SpireTest.eq((SpirePaid.buyCheck({ price = 1500, grade = "estate_garden", coins = 0, floor = 2, moveFree = false,
		held = { house = "Willowmere Estate", price = 1500, floor = 1 } })), false, "only once per opening")
	SpireTest.eq((SpirePaid.buyCheck({ price = 1500, grade = "estate_garden", coins = 0, floor = 2, moveFree = true,
		held = { house = "Reedbank Estate", price = 1500, floor = 2 } })), false, "never sideways on the same floor")
end)

SpireTest.add("housing: Floor 2's houses are on the map (HL11)", function()
	local want = { [220] = "estate_grand", [221] = "estate_garden", [222] = "estate_town", [223] = "estate_garden", [224] = "estate_garden",
		[225] = "estate_town", [226] = "mansion", [227] = "grand_mansion", [229] = "manor" }
	for hid, tier in pairs(want) do
		local h = House(hid)
		SpireTest.eq(h ~= nil and SpirePortals.tierOf(hid), tier, "house " .. hid)
		if h then
			SpireTest.eq(#(SpirePortals.info(hid).portals or {}), SpirePortals.count(tier, 2), h:getName() .. ": its portal pads")
			SpireTest.eq(SpireHouses.floorOfTown(h:getTown():getId()), 2, h:getName() .. " belongs to Highrest")
			if SpirePortals.isPaid(tier) then
				SpireTest.eq(SpireShop.HOUSE_FLOOR[h:getName()], 2, h:getName() .. " is sold in the Spire Shop as a Floor 2 house")
			end
		end
	end
	SpireTest.eq(SpireHouses.housePrice(House(226)), SpireLadder.GRADES[2].mansion.buy, "Fleecegate at Floor 2's gold mansion price")
	SpireTest.eq(SpireHouses.housePrice(House(227)), SpireLadder.GRADES[2].grand_mansion.buy, "Ramsfold at Floor 2's grand price")
	SpireTest.eq(SpireShop.get("spire_manor_2").price, SpireShop.MANOR_PRICES[2], "Hornwater Manor at Floor 2's manor price")
	SpireTest.eq(SpireManor.is(House(229)), true, "Hornwater Manor is a Spire Manor")
	SpireTest.eq(SpireManor.point(House(229), "manor_portal_room") ~= nil and SpireManor.point(House(229), "manor_portal_room").x < 3000, true,
		"its own portal room")
	SpireTest.eq(SpireManor.point(House(229), "manor_boss_room") ~= WorldPoints.manor_boss_room, true, "its own boss room")
end)
