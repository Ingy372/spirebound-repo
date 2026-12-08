-- Donation shop (DESIGN.md 11). Roadmap 7.2. OFF until public launch (SpireShop.ENABLED).
-- Only cosmetics, house decorations and conveniences. Never power: the catalog test fails the build if an item
-- has any attack, defense or armor, or if shop items could be bet. Prices are placeholders until Jay picks (7.3).
SpireShop = {
	ENABLED = false,
	CURRENCY = "Spire Coins", -- account-wide; granted by the payment system (7.3) or by the owner with /shopgrant
	KINDS = { furniture = true, outfit = true, mount = true, decoration = true, house = true, gear = true, respec = true },
	RESPEC_ITEM = 28650, -- the Mastery Respec Scroll (named by tools/gen_gear.py)
}

-- kind: furniture/decoration = a takeable item (item id); outfit = lookType (+addons 3); mount = mount id.
SpireShop.catalog = {
	{ id = "sofa_pair", kind = "furniture", name = "a sofa chair kit", price = 50, item = 2779 },
	{ id = "grand_piano", kind = "furniture", name = "a piano kit", price = 150, item = 2807 },
	{ id = "harp", kind = "furniture", name = "a harp kit", price = 100, item = 2808 },
	{ id = "telescope", kind = "furniture", name = "a telescope kit", price = 80, item = 2799 },
	{ id = "goblin_statue", kind = "decoration", name = "a goblin statue kit", price = 60, item = 2804 },
	{ id = "minotaur_statue", kind = "decoration", name = "a minotaur statue kit", price = 60, item = 2803 },
	{ id = "candelabrum", kind = "decoration", name = "a candelabrum", price = 40, item = 2911 },
	{ id = "red_tapestry", kind = "decoration", name = "a red tapestry", price = 30, item = 2656 },
	{ id = "outfit_hearth_cloak", kind = "outfit", name = "Hearth Cloak outfit", price = 400, lookType = 129 }, -- placeholder look until art arrives
	{ id = "outfit_tower_mantle", kind = "outfit", name = "Tower Mantle outfit", price = 400, lookType = 130 },
	{ id = "mount_stone_hound", kind = "mount", name = "Stone Hound mount", price = 500, mount = 1 },
	-- Gear progression (Jay, 2026-11-23: "the shop should have some gear that gets outclassed later"; respecs "the only way to acquire one").
	-- The starter set (weapon + armour for the buyer's class) cannot be upgraded and is beaten by the Floor 1 weapon at tier 2.
	{ id = "starter_set", kind = "gear", name = "the Climber's starter set (weapon and armour for your class, levels 1-15)", price = 300 },
	{ id = "mastery_respec", kind = "respec", name = "a Mastery Respec Scroll (choose your style again)", price = 500, item = 28650 },
	-- Spire Manor: the only way to own it (Jay, 2026-11-11: "pay to obtain only"). Cosmetic: no stats, no bonuses.
	-- Floor 1's manor: Jay, 2026-11-28: "$50-60" (100 coins = $1 assumed, Q116).
	{ id = "spire_manor", kind = "house", grade = "manor", name = "the deed to Spire Manor (Hearthgate)", price = 5500, house = "Spire Manor" },
	-- Estates (Jay, 2026-11-28: "a good sized house varying in 1-3 stories", "$10-50"), the same price on every floor.
	-- Grades: garden (1 storey, 2 portals), town (2 storeys, 3 portals), grand (3 storeys, 4 portals). DESIGN.md 7.3.
	{ id = "estate_rosewater", kind = "house", grade = "estate_garden", name = "the deed to Rosewater Estate (Hearthgate, garden estate)", price = 1500, house = "Rosewater Estate" },
	{ id = "estate_lindenhall", kind = "house", grade = "estate_garden", name = "the deed to Lindenhall Estate (Hearthgate, garden estate)", price = 1500, house = "Lindenhall Estate" },
	{ id = "estate_willowmere", kind = "house", grade = "estate_garden", name = "the deed to Willowmere Estate (Hearthgate, garden estate)", price = 1500, house = "Willowmere Estate" },
	{ id = "estate_ashcourt", kind = "house", grade = "estate_town", name = "the deed to Ashcourt Estate (Hearthgate, town estate)", price = 3000, house = "Ashcourt Estate" },
	{ id = "estate_brightwell", kind = "house", grade = "estate_town", name = "the deed to Brightwell Estate (Hearthgate, town estate)", price = 3000, house = "Brightwell Estate" },
	{ id = "estate_highcrest", kind = "house", grade = "estate_grand", name = "the deed to Highcrest Estate (Hearthgate, grand estate)", price = 5000, house = "Highcrest Estate" },
	-- Floor 2 (HL11, maps/floor2_houses.py): Highrest's manor and six estates. On sale 24 hours after Floor 2 opens
	-- (DESIGN.md 7.3, HB9: SpirePaid.saleOpensAt); the same estate prices as every floor, the manor at Floor 2's price.
	{ id = "spire_manor_2", kind = "house", grade = "manor", floor = 2, name = "the deed to Hornwater Manor (Floor 2's Spire Manor, Highrest)", price = 8500, house = "Hornwater Manor" },
	{ id = "estate_reedbank", kind = "house", grade = "estate_garden", floor = 2, name = "the deed to Reedbank Estate (Highrest, garden estate)", price = 1500, house = "Reedbank Estate" },
	{ id = "estate_mesashade", kind = "house", grade = "estate_garden", floor = 2, name = "the deed to Mesashade Estate (Highrest, garden estate)", price = 1500, house = "Mesashade Estate" },
	{ id = "estate_haybarn", kind = "house", grade = "estate_garden", floor = 2, name = "the deed to Haybarn Estate (Highrest, garden estate)", price = 1500, house = "Haybarn Estate" },
	{ id = "estate_chimefoot", kind = "house", grade = "estate_town", floor = 2, name = "the deed to Chimefoot Estate (Highrest, town estate)", price = 3000, house = "Chimefoot Estate" },
	{ id = "estate_larchgate", kind = "house", grade = "estate_town", floor = 2, name = "the deed to Larchgate Estate (Highrest, town estate)", price = 3000, house = "Larchgate Estate" },
	{ id = "estate_tarnside", kind = "house", grade = "estate_grand", floor = 2, name = "the deed to Tarnside Estate (Highrest, grand estate)", price = 5000, house = "Tarnside Estate" },
}
SpireShop.ESTATE_PRICES = { estate_garden = 1500, estate_town = 3000, estate_grand = 5000 }
-- The manor's price on each floor (Jay: Floor 1 "$50-60", Floor 2 "$75-100", "continues to increase"; spec 5)
SpireShop.MANOR_PRICES = { 5500, 8500, 11000, 13500, 16000, 19000, 22000, 26000, 30000, 37500 }

-- Houses that only the shop can hand out (!buyhouse refuses them): house name -> grade; and the floor each stands on
SpireShop.SHOP_HOUSES, SpireShop.HOUSE_FLOOR = {}, {}
for _, e in ipairs(SpireShop.catalog) do
	if e.kind == "house" then
		SpireShop.SHOP_HOUSES[e.house] = e.grade
		SpireShop.HOUSE_FLOOR[e.house] = e.floor or 1
	end
end

-- The shop entry for a house name
function SpireShop.houseEntry(name)
	for _, e in ipairs(SpireShop.catalog) do
		if e.kind == "house" and e.house == name then
			return e
		end
	end
end

-- Who may take a shop house, trade-ups, refunds and keeping it across seasons: lib/spirebound/paid_houses.lua
-- (replaces the manor's old 7-day first refusal: a paid house now simply stays with its account).

-- Review S-1: a season wipe deletes characters, so takeable shop items (furniture, decorations) would be lost with
-- them. Each purchase is counted on the ACCOUNT (kept by the wipe); the first character to log in in a new season gets
-- them all again in its Store Inbox. Pure: what to hand back. bought = { [id] = count }, deliveredSeason = the season
-- they were last handed over (or bought) in.
SpireShop.REDELIVER = { furniture = true, decoration = true }
function SpireShop.toRedeliver(bought, deliveredSeason, season)
	if (deliveredSeason or 0) >= season then
		return {}
	end
	local out = {}
	for _, e in ipairs(SpireShop.catalog) do
		local n = bought and tonumber(bought[e.id]) or 0
		if SpireShop.REDELIVER[e.kind] and n > 0 then
			table.insert(out, { entry = e, count = n })
		end
	end
	return out
end

local GOLD_COINS = { [3031] = true, [3035] = true, [3043] = true } -- gold, platinum, crystal

function SpireShop.get(id)
	for _, e in ipairs(SpireShop.catalog) do
		if e.id == id then
			return e
		end
	end
end

-- Pure: can this balance buy it? Returns ok, reason.
function SpireShop.canBuy(balance, entry)
	if not entry then
		return false, "There is no such item."
	end
	if (balance or 0) < entry.price then
		return false, string.format("You need %d %s; you have %d.", entry.price, SpireShop.CURRENCY, balance or 0)
	end
	return true
end

-- Pure: one catalog line for the list
function SpireShop.line(entry)
	return string.format("%s - %s (%d %s)", entry.id, entry.name, entry.price, SpireShop.CURRENCY)
end

-- Pure: could this item id be a shop item? (the Fortune Hall refuses to bet any of them)
function SpireShop.isShopItem(itemId)
	for _, e in ipairs(SpireShop.catalog) do
		if e.item == itemId then
			return true
		end
	end
	return false
end

local function scope(player)
	return kv.scoped("account"):scoped(tostring(player:getAccountId())):scoped("spirebound-shop")
end

function SpireShop.coinsOf(player)
	return scope(player):get("coins") or 0
end

function SpireShop.setCoins(player, n)
	scope(player):set("coins", n)
end

-- Outfits and mounts are re-granted at login so they follow the account
function SpireShop.owned(player)
	return scope(player):scoped("owned")
end

-- Takeable items bought by the account: { [id] = count }, and the season they were last handed over in (review S-1)
function SpireShop.bought(player)
	return scope(player):get("bought") or {}, scope(player):get("deliveredSeason")
end

function SpireShop.noteBought(player, id)
	local b = scope(player):get("bought") or {}
	b[id] = (tonumber(b[id]) or 0) + 1
	scope(player):set("bought", b)
	scope(player):set("deliveredSeason", SpireSeason.current())
end

function SpireShop.markDelivered(player)
	scope(player):set("deliveredSeason", SpireSeason.current())
end

function SpireShop.isGold(itemId)
	return GOLD_COINS[itemId] == true
end
