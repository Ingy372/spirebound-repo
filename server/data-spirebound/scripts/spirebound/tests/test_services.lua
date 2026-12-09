-- Roadmap SH3: Spire Shop services and house staff (lib/spirebound/services.lua, lib/spirebound/staff.lua). The real
-- path (buying and using each one on real characters) is tools/loadtest.py review --only SH3.

SpireTest.add("services: the in-game name checker agrees with the sign-up pages' (tools/name_rules.py)", function()
	SpireTest.eq(#SpireNames.sampleGood > 10 and #SpireNames.sampleBad > 10, true, "the sample names were generated")
	SpireTest.eq(#SpireNames.banned > 10 and #SpireNames.rude > 50, true, "the lists were read")
	for _, n in ipairs(SpireNames.sampleGood) do
		local ok, why = SpireNames.checkCharacter(n)
		SpireTest.eq(ok, true, n .. " passes (" .. tostring(why) .. ")")
	end
	for i, n in ipairs(SpireNames.sampleBad) do
		SpireTest.eq((SpireNames.checkCharacter(n)), false, "refused sample name " .. i)
	end
	SpireTest.eq((SpireNames.checkCharacter("Hired Cook")), false, "a staff NPC's name is ours")
	SpireTest.eq((SpireNames.checkGuild("Knights of the Lantern")), true, "a guild name with joining words")
	SpireTest.eq((SpireNames.checkGuild("Gm Guild")), false, "a staff title")
	SpireTest.eq((SpireNames.checkGuild("ab")), false, "too short")
	SpireTest.eq((SpireNames.checkGuild("Lantern 42")), false, "letters only")
end)

SpireTest.add("services: held names, equal houses, the limits and the character slots", function()
	local now = 1000000
	SpireTest.eq(SpireServices.heldFor({ account = 7, ["until"] = now + 10 }, 8, now), true, "held for its old account")
	SpireTest.eq(SpireServices.heldFor({ account = 7, ["until"] = now + 10 }, 7, now), false, "its own account may take it back")
	SpireTest.eq(SpireServices.heldFor({ account = 7, ["until"] = now - 1 }, 8, now), false, "free after 30 days")
	SpireTest.eq(SpireServices.HOLD_DAYS, 30, "30 days (design 3.8)")
	local base = { fromTier = "house", toTier = "house", fromFloor = 1, toFloor = 1, fromPrice = 100000, toPrice = 105000 }
	SpireTest.eq((SpireServices.moveCheck(base)), true, "the same kind of house, 5% dearer")
	local function with(k, v)
		local a = {}
		for x, y in pairs(base) do a[x] = y end
		a[k] = v
		return a
	end
	SpireTest.eq((SpireServices.moveCheck(with("toPrice", 120000))), false, "20% dearer is not an equal house")
	SpireTest.eq((SpireServices.moveCheck(with("toTier", "mansion"))), false, "a different kind of house")
	SpireTest.eq((SpireServices.moveCheck(with("toFloor", 2))), false, "another floor")
	SpireTest.eq((SpireServices.moveCheck(with("toOwned", true))), false, "an owned house")
	SpireTest.eq((SpireServices.moveCheck(with("fromTier", "estate_garden"))), false, "paid houses move their own way")
	SpireTest.eq((SpireServices.moveCheck(with("toPaid", true))), false, "never into a paid house")
	SpireTest.eq(SpireServices.characterLimit(0), 10, "ten characters without extra slots")
	SpireTest.eq(SpireServices.characterLimit(9), 14, "at most four extra (design 3.8)")
	SpireTest.eq(SpireShop.get("service_character_slot").limit, SpireServices.MAX_SLOTS, "the shop sells at most four")
	SpireTest.eq(SpireShop.get("service_depot_chest").limit, SpireServices.MAX_CHESTS, "and at most five chests")
	SpireTest.eq(ItemType(SpireServices.CHEST_ITEM):isContainer(), true, "the depot chest is a container")
end)

SpireTest.add("staff: no staff member banks, stores or trades; one of each per house; the guest book", function()
	for kind, k in pairs(SpireStaff.KINDS) do
		SpireTest.eq(SpireShop.get(k.credit) ~= nil and SpireShop.get(k.credit).kind, "staff", kind .. " is sold as staff")
		SpireTest.eq(SpireShop.get(k.outfit) ~= nil, true, kind .. " has an outfit in the shop")
		for _, ask in ipairs({ "trade", "deposit all", "withdraw 100", "balance", "transfer 50 to Mira", "depot", "sell",
			"buy potions", "can you store this", "send a parcel", "bank" }) do
			SpireTest.eq(SpireStaff.asksForPower(ask), true, kind .. " refuses '" .. ask .. "'")
		end
	end
	SpireTest.eq(SpireStaff.asksForPower("play the long stair"), false, "a tune is fine")
	SpireTest.eq(SpireStaff.asksForPower("colour red"), false, "a colour is fine")
	-- the staff NPC files: no shop, no bank, no trade keyword
	for kind, k in pairs(SpireStaff.KINDS) do
		local f = io.open(DATA_DIRECTORY .. "/npc/house_" .. kind .. ".lua", "r")
		local text = f and f:read("*a") or ""
		if f then f:close() end
		SpireTest.eq(text:find(k.npc, 1, true) ~= nil, true, kind .. "'s NPC file names it")
		for _, bad in ipairs({ "shopItem", "ShopModule", "Bank", "deposit", "setBankBalance", "openShopWindow", "getDepotChest" }) do
			SpireTest.eq(text:find(bad, 1, true), nil, kind .. "'s NPC file has no " .. bad)
		end
	end
	local book, changed = SpireStaff.signBook({}, "Mira", 1000)
	SpireTest.eq(changed and #book, 1, "a visitor is written down")
	book, changed = SpireStaff.signBook(book, "Mira", 1100)
	SpireTest.eq(changed, false, "not twice in ten minutes")
	book = SpireStaff.signBook(book, "Mira", 1000 + SpireStaff.GREET_GAP + 1)
	SpireTest.eq(#book, 2, "again after ten minutes")
	for i = 1, 60 do
		book = SpireStaff.signBook(book, "Guest " .. i, 5000 + i)
	end
	SpireTest.eq(#book, SpireStaff.BOOK_SIZE, "the book keeps the newest fifty")
	SpireTest.eq(SpireStaff.bookText(book):find("Guest 60", 1, true) ~= nil, true, "the owner reads it")
	SpireTest.eq(SpireStaff.tuneFor("play 2"), 2, "a tune by number")
	SpireTest.eq(SpireStaff.tuneFor("the hearthgate reel please"), 2, "a tune by name")
end)
