-- Spire Manor: the one house sold only in the Spire Shop (DESIGN.md 7.6; Jay, 2026-11-26: "it needs to feel premium,
-- and also have features that players would want to pay for, but not be totally game breaking").
-- The rule every perk here follows: space, comfort, convenience and show. Never damage, defence, experience, loot,
-- skill speed, or a way out of a fight. Map: maps/manor.py. Commands and events: scripts/spirebound/manor.lua.
SpireManor = {
	HOUSE = "Spire Manor",
	TITLE = "Keeper of Spire Manor", -- kept for good, like every title (it follows the account into later seasons)
	MANNEQUINS = 10, -- an ordinary house has 3
	OPEN_HOUSE_TIME = 6 * 3600, -- an ordinary house: 2 hours
	OPEN_HOUSE_COOLDOWN = 12 * 3600, -- an ordinary house: 24 hours
	FIXTURE_AID = 59900, -- the manor's own furniture (maps/manor.py): it can't be moved, taken or sold
}

-- Every floor has its Spire Manor (HL11: Floor 2's is Hornwater Manor): a house of the "manor" tier
function SpireManor.is(house)
	return house ~= nil and (house:getName() == SpireManor.HOUSE or (SpirePortals and SpirePortals.tierOf(house:getId()) == "manor"))
end

-- The named point of one manor: Floor 1's keep their old names (manor_portal_room), the others end in their house id
function SpireManor.point(house, name)
	if house and house:getName() ~= SpireManor.HOUSE then
		return WorldPoints[name .. "_" .. house:getId()] or WorldPoints[name]
	end
	return WorldPoints[name]
end

-- Pure: how many mannequins a house holds
function SpireManor.mannequinSlots(isManor, ordinary)
	return isManor and SpireManor.MANNEQUINS or ordinary
end

-- Pure: may this house open to the public again? Returns ok, hours to wait.
function SpireManor.openHouseAllowed(lastOpened, now)
	if lastOpened and now - lastOpened < SpireManor.OPEN_HOUSE_COOLDOWN then
		return false, math.ceil((SpireManor.OPEN_HOUSE_COOLDOWN - (now - lastOpened)) / 3600)
	end
	return true
end

-- The Waystone (!manor travel / !manor home) is gone (2026-11-28): the manor's six portals and the recall from a
-- hunting ground's gate do that job now (lib/spirebound/house_portals.lua).

-- What the manor offers, for the !manor window and the shop page
function SpireManor.lines(house)
	local name = house and house:getName() or SpireManor.HOUSE
	local e = (SpireShop.houseEntry and SpireShop.houseEntry(name)) or (SpireShop.get and SpireShop.get("spire_manor")) or {}
	local out
	if name == "Hornwater Manor" then -- Floor 2's (HL11, maps/floor2_houses.py)
		out = {
			"HORNWATER MANOR, Floor 2's Spire Manor, on the Hornwater by Highrest. One account at a time. Sold only in the Spire Shop (" .. (e.price or 8500) .. " coins); no rent.",
			"",
			"The house: four floors and about 1,300 tiles (an ordinary house has about 40).",
			"  1  Great hall with a fountain, kitchen and dining hall (a back door to the kitchen garden), steward's office, pantry",
			"  2  Trophy and mannequin gallery, library, training hall",
			"  3  Master suite, sitting room, day room and the guest wing (two guest rooms)",
			"  4  Roof garden with a fish pond, a telescope and the portal room (six portals)",
			"     Outside: a walled forecourt, the larger kitchen garden, a landing stage on the river; its own boss room",
			"",
			"Only at the manor:",
			"- A private depot (two lockers) and mailbox in the steward's office.",
			"- Steward Bramwell: your bank, at home. Housekeeper Tansy: sells supplies and buys loot at the town's prices.",
		}
	else
		out = {
			"SPIRE MANOR, Hearthgate. One account at a time. Sold only in the Spire Shop (" .. (e.price or 5500) .. " coins); no rent.",
			"",
			"The house: four floors and nearly 900 tiles (an ordinary house has about 40).",
			"  1  Great hall with a fountain, dining hall, steward's office",
			"  2  Trophy and mannequin gallery, library, training hall",
			"  3  Master suite, lounge, two guest rooms",
			"  4  Roof garden with a fish pond, a telescope and the portal room (six portals)",
			"     Below the house: the manor's own boss room",
			"",
			"Only at the manor:",
			"- A private depot (two lockers) and mailbox in the steward's office.",
			"- Steward Aldous: your bank, at home. Housekeeper Mirelle: sells supplies and buys loot at the town's prices.",
		}
	end
	for _, l in ipairs({
		"- Three exercise dummies in the training hall (the same training as the town's).",
		"- " .. SpireManor.MANNEQUINS .. " mannequins for your outfits (other houses: 3).",
		"- A Fortune Hall license at no cost.",
		"- Open House for " .. (SpireManor.OPEN_HOUSE_TIME / 3600) .. " hours, twice a day (other houses: 2 hours, once a day).",
		"- Six portals on the roof: point each where you stand with !portal set <1-6> (2 free moves each a season, then a",
		"  rising fee). Up to 10 guests on your guest list may use them, to floors they have reached.",
		"- !manor recall at any hunting ground's gate: 3 seconds standing still, out of a fight, and you are home.",
		"- Your own boss room: !summon <boss> in the manor, no sigil needed (one fight per boss lock).",
		"- The title \"" .. SpireManor.TITLE .. "\", yours for good.",
		"",
		"Everything a house can do works here too: !portal, !summon, !trophies, !pond, !mannequin, !openhouse, !house.",
		"No experience, damage, defence or loot is sold with it.",
	}) do
		-- FB7: the license line only while the Fortune Hall is open
		if SpireHouses.FORTUNE_HALL_ENABLED or not l:find("Fortune Hall", 1, true) then
			table.insert(out, l)
		end
	end
	return out
end

-- HB19 (housing design 8): the great hall's three banners (map points manor_banner_1..3 on its west wall, maps/manor.py) hang in the
-- colour nearest the owner's outfit: the same tapestry in red, blue, green or white (maps/spire_foot.py TAPESTRY, the
-- north-wall pieces). Red with no owner, as the map lays them.
-- the tapestries' west-wall pieces: the great hall's banners hang on its west wall (maps/manor.py, 2026-12-23)
SpireManor.BANNERS = { red = 2655, blue = 2658, green = 2646, white = 2666 }
SpireManor.BANNER_POINTS = 3
-- the colour each name stands for, to measure "nearest" against
SpireManor.BANNER_RGB = { red = { 190, 35, 35 }, blue = { 45, 70, 185 }, green = { 50, 140, 55 }, white = { 225, 225, 215 } }

-- Pure: an outfit colour (0..132, the client's 19 hues x 7 tones) as red, green, blue 0..255 (OTClient's
-- Outfit::getColor, the same palette the client paints outfits with)
function SpireManor.outfitRGB(color)
	local steps, tones = 19, 7
	if color < 0 or color >= steps * tones then
		color = 0
	end
	local h, s, v
	if color % steps ~= 0 then
		h = (color % steps) / 18
		local row = math.floor(color / steps)
		s = ({ 0.25, 0.25, 0.5, 0.667, 1, 1, 1 })[row + 1]
		v = ({ 1, 0.75, 0.75, 0.75, 1, 0.75, 0.5 })[row + 1]
	else
		h, s = 0, 0
		v = 1 - color / steps / tones
	end
	if v == 0 then
		return 0, 0, 0
	end
	if s == 0 then
		local g = math.floor(v * 255)
		return g, g, g
	end
	local r, g, b
	if h < 1 / 6 then
		r = v; b = v * (1 - s); g = b + (v - b) * 6 * h
	elseif h < 2 / 6 then
		g = v; b = v * (1 - s); r = g - (v - b) * (6 * h - 1)
	elseif h < 3 / 6 then
		g = v; r = v * (1 - s); b = r + (v - r) * (6 * h - 2)
	elseif h < 4 / 6 then
		b = v; r = v * (1 - s); g = b - (v - r) * (6 * h - 3)
	elseif h < 5 / 6 then
		b = v; g = v * (1 - s); r = g + (v - g) * (6 * h - 4)
	else
		r = v; g = v * (1 - s); b = r - (v - g) * (6 * h - 5)
	end
	return math.floor(r * 255), math.floor(g * 255), math.floor(b * 255)
end

-- Pure: the banner colour ("red", "blue", "green" or "white") nearest an outfit's main colour (its body), or "red" for
-- no outfit (no owner)
function SpireManor.bannerColour(outfit)
	if not outfit or not outfit.lookBody then
		return "red"
	end
	local r, g, b = SpireManor.outfitRGB(outfit.lookBody)
	local best, bestD = "red", math.huge
	for _, name in ipairs({ "red", "blue", "green", "white" }) do
		local c = SpireManor.BANNER_RGB[name]
		local d = (r - c[1]) ^ 2 + (g - c[2]) ^ 2 + (b - c[3]) ^ 2
		if d < bestD then
			best, bestD = name, d
		end
	end
	return best
end
