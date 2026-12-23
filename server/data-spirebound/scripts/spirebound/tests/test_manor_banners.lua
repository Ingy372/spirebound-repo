-- HB19: the great hall's banners in the manor owner's colours (lib/spirebound/manor.lua SpireManor.bannerColour,
-- scripts/spirebound/manor.lua SpireManor.hangBanners). A real owner's outfit: tools/loadtest.py review --only HB19.
SpireTest.add("manor banners: the colour nearest the owner's outfit, hung on the great hall's banner points", function()
	local M = SpireManor
	local r, g, b = M.outfitRGB(94) -- the palette's pure red (19 hues x 7 tones, as the client paints outfits)
	SpireTest.eq(r == 255 and g == 0 and b == 0, true, "colour 94 is pure red")
	SpireTest.eq(M.bannerColour({ lookBody = 94 }), "red", "a red outfit: red banners")
	SpireTest.eq(M.bannerColour({ lookBody = 82 }), "green", "a green outfit: green banners")
	SpireTest.eq(M.bannerColour({ lookBody = 88 }), "blue", "a blue outfit: blue banners")
	SpireTest.eq(M.bannerColour({ lookBody = 0 }), "white", "a white outfit: white banners")
	SpireTest.eq(M.bannerColour({ lookBody = 77 }), "red", "orange is nearer red than the others")
	SpireTest.eq(M.bannerColour(nil), "red", "no owner: red, as the map lays them")
	for k = 1, M.BANNER_POINTS do
		SpireTest.eq(WorldPoints["manor_banner_" .. k] ~= nil, true, "banner point " .. k .. " is on the map")
	end
	SpireTest.eq(M.BANNER_POINTS, 3, "three banners on the hall's west wall")
	local n = M.hangBanners("blue")
	SpireTest.eq(n, M.BANNER_POINTS, "every banner found")
	local blue = 0
	for k = 1, M.BANNER_POINTS do
		local t = Tile(WorldPoints["manor_banner_" .. k])
		if t and t:getItemById(M.BANNERS.blue) then
			blue = blue + 1
		end
	end
	SpireTest.eq(blue, M.BANNER_POINTS, "every banner now hangs in blue")
	M.hangBanners() -- back to the owner's (no owner on the test copy: red)
	local red = 0
	for k = 1, M.BANNER_POINTS do
		local t = Tile(WorldPoints["manor_banner_" .. k])
		if t and t:getItemById(M.BANNERS[M.bannerNow]) then
			red = red + 1
		end
	end
	SpireTest.eq(red, M.BANNER_POINTS, "and back in the owner's colour")
end)
