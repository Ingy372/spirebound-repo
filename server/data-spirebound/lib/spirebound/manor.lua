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

function SpireManor.is(house)
	return house ~= nil and house:getName() == SpireManor.HOUSE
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
function SpireManor.lines()
	return {
		"SPIRE MANOR, Hearthgate. One account at a time. Sold only in the Spire Shop (" .. ((SpireShop.get and SpireShop.get("spire_manor") or {}).price or 5500) .. " coins); no rent.",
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
		"- Three exercise dummies in the training hall (the same training as the town's).",
		"- " .. SpireManor.MANNEQUINS .. " mannequins for your outfits (other houses: 3).",
		"- A Fortune Hall license at no cost.",
		"- Open House for " .. (SpireManor.OPEN_HOUSE_TIME / 3600) .. " hours, twice a day (other houses: 2 hours, once a day).",
		"- Six portals on the roof: point each where you stand with !portal set <1-6> (2 free moves each a season, then a",
		"  rising fee). Up to 10 guests on your guest list may use them, to floors they have reached.",
		"- !manor recall at any hunting ground's gate: 3 seconds standing still, out of a fight, and you are home.",
		"- Your own boss room below the house: !summon <boss> in the manor, no sigil needed (one fight per boss lock).",
		"- The title \"" .. SpireManor.TITLE .. "\", yours for good.",
		"",
		"Everything a house can do works here too: !portal, !summon, !trophies, !pond, !mannequin, !openhouse, !house.",
		"No experience, damage, defence or loot is sold with it.",
	}
end
