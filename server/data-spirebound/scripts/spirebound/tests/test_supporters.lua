-- Roadmap SH6 (server half): memorials, guild banners and supporter rewards (lib/spirebound/services.lua). The real
-- path on characters is tools/loadtest.py review --only SH6.

SpireTest.add("memorials: epitaphs are checked for names and language; the Memorial line shows the dressing", function()
	SpireTest.eq((SpireMemorials.checkEpitaph("She climbed higher than most.")), true, "a plain epitaph")
	SpireTest.eq(select(2, SpireMemorials.checkEpitaph("  She   climbed. ")), "She climbed.", "tidied")
	SpireTest.eq((SpireMemorials.checkEpitaph(string.rep("a", 81))), false, "too long")
	SpireTest.eq((SpireMemorials.checkEpitaph("visit www.goldshop.com")), false, "no web addresses")
	SpireTest.eq((SpireMemorials.checkEpitaph("Admin was here")), false, "no staff titles")
	SpireTest.eq((SpireMemorials.checkEpitaph("<b>bold</b>")), false, "plain letters only")
	SpireTest.eq((SpireMemorials.checkEpitaph("Here lies " .. SpireNames.banned[1])), false, "a name from another game is refused")
	local rude = SpireNames.rude[1]:gsub("^=+", "")
	SpireTest.eq((SpireMemorials.checkEpitaph("what a " .. rude)), false, "a rude word is refused")
	local s = SpireMemorials.suffix({ stone = "marble", epitaph = "He climbed.", candles = 3, statue = { lookType = 128 } }, 3)
	SpireTest.eq(s, ' - black marble stone, "He climbed.", a ring of candles burns, a small statue stands by it', "the line")
	SpireTest.eq(SpireMemorials.suffix({ candles = 2 }, 3), "", "last season's candles have burnt out")
	local lines = SpireBoards.memorialLines({ ["Pip Hollow"] = { level = 22, vocation = "Ranger", cause = "a wolf", time = 0,
		style = { stone = "gilt" } } })
	SpireTest.eq(lines[1]:find("white stone with gilt letters stone", 1, true) ~= nil, true, "the Memorial shows the stone")
	for _, st in pairs(SpireMemorials.STONES) do
		SpireTest.eq(SpireShop.get(st.credit) ~= nil and SpireShop.get(st.credit).kind, "memorial", st.credit .. " is sold")
	end
end)

SpireTest.add("guild banners: fields, borders and emblems; packs add emblems in order", function()
	SpireTest.eq((SpireBanners.check("azure", "gilt", "lantern", 0)), true, "a base emblem")
	SpireTest.eq((SpireBanners.check("azure", "gilt", "wolf", 0)), false, "a pack's emblem needs the pack")
	SpireTest.eq((SpireBanners.check("azure", "gilt", "wolf", 1)), true, "the first pack opens the beasts")
	SpireTest.eq((SpireBanners.check("azure", "gilt", "comet", 1)), false, "the second pack is not open yet")
	SpireTest.eq((SpireBanners.check("pink", "gilt", "lantern", 3)), false, "an unknown field")
	SpireTest.eq((SpireBanners.check("azure", "lace", "lantern", 3)), false, "an unknown border")
end)

SpireTest.add("supporter rewards: given by lifetime coins, never sold; loyalty titles by months", function()
	local got = {}
	for _, e in ipairs(SpireSupport.rewardsFor(10000)) do
		table.insert(got, e.id)
	end
	SpireTest.eq(table.concat(got, ","), "supporter_patron,supporter_mantle", "2,500 and 10,000")
	SpireTest.eq(#SpireSupport.rewardsFor(2499), 0, "nothing below 2,500")
	local new = SpireSupport.newRewards(2600, 26000)
	SpireTest.eq(#new == 2 and new[1].id == "supporter_mantle" and new[2].id == "supporter_courser", true, "only what is new")
	SpireTest.eq(#SpireSupport.rewardsFor(10 ^ 9), 4, "four rewards in all (design 3.13)")
	for _, e in ipairs(SpireSupport.rewardsFor(10 ^ 9)) do
		SpireTest.eq((SpireShop.canBuy(10 ^ 9, e)), false, e.id .. " is never sold")
	end
	SpireTest.eq(SpireSupport.loyaltyTitle(0), nil, "no title before a purchase")
	SpireTest.eq(SpireSupport.loyaltyTitle(1), "Supporter", "the first month")
	SpireTest.eq(SpireSupport.loyaltyTitle(3), "Stalwart", "the third")
	SpireTest.eq(SpireSupport.loyaltyTitle(99), SpireShop.LOYALTY_TITLES[#SpireShop.LOYALTY_TITLES], "it stops growing")
end)
