-- The Spire Shop (DESIGN.md 11; the catalogue design docs/superpowers/specs/2026-12-08-spire-shop-catalogue-design.md,
-- approved by Jay 2026-12-08: "Approve as written"). OFF until public launch (SpireShop.ENABLED); tested with test coins.
-- It sells how you look, where you live and small comforts. Never power: tests/test_shop.lua fails the build if any
-- entry carries a combat or progress field, if a house staff member could bank, store or trade, or if a shop item could
-- be bet. Roadmap SH1: the catalogue as data, and tokens. The game side is scripts/spirebound/shop.lua.
SpireShop = {
	ENABLED = false,
	CURRENCY = "Spire Coins", -- account-wide; granted by the payment system (7.3) or by the owner with /shopgrant
	RESPEC_ITEM = 28650, -- the Mastery Respec Scroll (named by tools/gen_gear.py)
	-- Every look arrives in the Store Inbox as an unopened token (spec 2). The token's own picture is a placeholder
	-- (a Tibia certificate renamed by data/item_renames_shop.json) until its art is made (ART_REQUESTS.md, batch SH1).
	TOKEN_ITEM = 6498,
	TOKEN_STORE = "spirebound-shop-tokens", -- global kv: "next" and t<number> -> the token's record (kept by the wipe)
	RETURN_SECONDS = 72 * 3600, -- an unopened token goes back for its coins within 72 hours (the paid houses' window)
	NOTE_MAX = 60, -- a gift's note, in letters
}

-- Every kind the shop may hold. A kind not listed here fails the build.
SpireShop.KINDS = {
	outfit = true, mount = true, tack = true, wings = true, aura = true, trail = true, effect = true, namelook = true,
	fishing = true, furniture = true, decoration = true, set = true, staff = true, service = true, memorial = true,
	guild = true, seasonal = true, supporter = true, house = true, gear = true, respec = true,
}
-- Looks: delivered as a token, opened onto the ACCOUNT for good (kept across seasons). Fishing looks (rod, bobber) are
-- looks too (Claude's call).
SpireShop.LOOK_KINDS = { outfit = true, mount = true, tack = true, wings = true, aura = true, trail = true, effect = true,
	namelook = true, fishing = true }
-- Takeable house pieces: delivered as items to the Store Inbox, counted on the account and handed back each season
SpireShop.ITEM_KINDS = { furniture = true, decoration = true }
-- Bought onto the account and used later through their own path (services and staff: SH3; memorials and guild
-- things: SH6). Nothing is handed over now.
SpireShop.CREDIT_KINDS = { staff = true, service = true, memorial = true, guild = true }
-- What may be bought for another account (spec 2: "anything can be bought for another account, with a short note").
-- Houses, services, staff, memorials, guild things and the starter set are bought by the one who uses them (Claude's
-- call: each belongs to one character, house or guild, which the buyer picks when using it).
SpireShop.GIFT_KINDS = { outfit = true, mount = true, tack = true, wings = true, aura = true, trail = true, effect = true,
	namelook = true, fishing = true, furniture = true, decoration = true, set = true, seasonal = true }

-- Fields no entry may ever carry (the "never power" check, spec 1): strength, speed, progress, loot, protection.
SpireShop.POWER_FIELDS = { "attack", "defense", "defence", "armor", "armour", "damage", "crit", "speed", "haste", "xp",
	"exp", "experience", "skill", "skills", "loot", "drop", "heal", "healing", "health", "mana", "regen", "protection",
	"bless", "blessing", "capacity", "cap", "stamina", "boost", "bonus", "resist", "cooldown", "teleport", "power" }
-- A staff member may only do these (spec 3.6). Banking, storing, buying loot or selling supplies shortens every hunt's
-- round trip: that is power, kept to the manor.
SpireShop.STAFF_MAY = { cook = true, greet = true, guestbook = true, music = true, garden = true, livery = true, wear = true }
SpireShop.STAFF_NEVER = { "bank", "depot", "stash", "store", "storage", "trade", "buy", "sell", "supplies", "market",
	"mail", "inbox", "loot" }

-- ----------------------------------------------------------------------------------------------------------------
-- The catalogue. id = what players type (!shop buy <id>). Prices in Spire Coins, as approved (spec 3).
-- placeholder = true: no art yet; the look is listed in ART_REQUESTS.md (batch SH1) and installed by SH5 (outfits get a
-- lookType, mounts a mount id, house pieces their own item). Until then a placeholder look can still be bought, traded
-- and opened onto the account; it shows once its art is installed.
-- launch = true: in the launch set (spec 7). say = the one-line honest label (SH2's window shows it).
SpireShop.catalog = {}
local C = SpireShop.catalog
local function add(e)
	table.insert(C, e)
	return e
end

-- 3.1 Outfits: base look, addon 1 (worn on the body), addon 2 (the crown of the look); both sexes; any class
local function outfit(id, name, price, tier, look, a1, a2, launch)
	add({ id = "outfit_" .. id, kind = "outfit", name = name .. " outfit", price = price, tier = tier, look = look,
		addon1 = a1, addon2 = a2, launch = launch, placeholder = true })
end
outfit("gilded_duelist", "Gilded Duelist", 1500, "standard", "a slim long coat with gold piping, high boots, gloves",
	"a half-cape pinned at one shoulder", "a wide plumed hat", true)
outfit("ashen_knight", "Ashen Knight", 2000, "radiant", "blackened plate with seams that glow like banked coals",
	"a scorched, tattered war cloak", "a horned helm with a lit visor slit", true)
-- The Snowman Suit (Jay approved its art 2026-12-26; group: funny). Price and addons are Claude's call, Jay can veto.
outfit("snowman_suit", "Snowman Suit", 1500, "standard", "three stacked snowballs, a top hat, a carrot nose and a scarf that flaps",
	"a long knitted scarf", "a tall top hat with a red band")   -- not in the launch set (spec 7 fixes it at four outfits)
outfit("starweaver", "Starweaver", 2000, "radiant", "midnight robes stitched with constellations that twinkle",
	"a mantle of falling stars", "a crescent circlet and veil", true)
outfit("frostpelt_hunter", "Frostpelt Hunter", 1500, "standard", "layered white furs, bone toggles, snow boots",
	"a heavy pelt across the shoulders", "an antlered hood", true)
outfit("brasswright", "Brasswright", 1500, "standard", "a leather apron coat, brass buckles, rolled sleeves",
	"a tool harness with glowing vials", "goggles and a geared half-mask")
outfit("masquerade", "Masquerade", 1200, "standard", "a ball gown or tailcoat in velvet", "a feathered shoulder drape",
	"a jewelled mask")
outfit("lanternbearer", "Lanternbearer", 1200, "standard", "a hooded traveller's coat, patched and belted",
	"a lit lantern hung at the belt that lights your tile", "a deep hood with a glowing clasp")
outfit("spire_regent", "Spire Regent", 2500, "radiant", "white and gold court armour, a floor-length tabard",
	"a regent's train", "a tall open crown")

-- 3.2 Mounts: looks only, the same speed as a tamed Fell Pony (no speed field: every mount shares SpireMounts' speed)
local function mount(id, name, price, look, launch)
	add({ id = "mount_" .. id, kind = "mount", name = name .. " mount", price = price, look = look, launch = launch,
		placeholder = true })
end
mount("emberstag", "Emberstag", 2500, "a black stag whose antlers burn low like candle wicks", true)
mount("moonpelt_wolf", "Moonpelt Wolf", 2000, "a great silver wolf with a saddle of blue cloth", true)
mount("brass_strider", "Brass Strider", 2500, "a long-legged clockwork bird, gears turning as it walks")
mount("glacier_ram", "Glacier Ram", 2000, "a shaggy white ram with ice-blue curled horns")
mount("royal_charger", "Royal Charger", 3000, "a tall warhorse in full gold barding")
-- Tack sets for mounts you tamed yourself (the Fell Pony now, later herd mounts)
for _, t in ipairs({ { "parade", "Parade tack" }, { "war_barding", "War barding" }, { "festival", "Festival ribbons" } }) do
	add({ id = "tack_" .. t[1], kind = "tack", name = t[2] .. " (for a mount you tamed)", price = 600, fits = "Fell Pony",
		launch = true, placeholder = true })
end

-- 3.3 Wings, auras, trails, finisher and level-up effects. Never hide a player, a monster or a ground warning (SH4 draws
-- others' faint in boss rooms and contested grounds). Prices inside the approved ranges are Claude's call: the
-- flashier ones dearer (wings 1,000 to 1,500, auras 600 to 800).
for _, w in ipairs({ { "ember", "Ember wings", 1500, true }, { "glass", "Glass wings", 1500, true },
	{ "raven", "Raven wings", 1000, true }, { "autumn_leaf", "Autumn leaf wings", 1000 },
	{ "aurora", "Aurora wings", 1500 }, { "midnight", "Midnight wings", 1500 } }) do   -- Aurora: Jay approved its art 2026-12-26; not in the launch set (spec 7: three wings)
	add({ id = "wings_" .. w[1], kind = "wings", name = w[2], price = w[3], launch = w[4], placeholder = true })
end
for _, a in ipairs({ { "gold_motes", "Aura of slow gold motes", 800 }, { "snow", "Aura of drifting snow", 600 },
	{ "fireflies", "Aura of circling fireflies", 600 }, { "rune_ring", "Aura of a faint rune ring underfoot", 800 },
	{ "star_ring", "Aura of a turning ring of stars", 800, false }, { "sunwheel", "Aura of a golden sunwheel", 800, false },
	{ "spirits", "Aura of circling spirits", 800, false },
	{ "snow_crystals", "Aura of circling snow crystals", 800, false } }) do   -- the last four: Jay approved their art 2026-12, not in the launch set
	add({ id = "aura_" .. a[1], kind = "aura", name = a[2], price = a[3], launch = a[4] ~= false, placeholder = true })
end
for _, t in ipairs({ { "sparks", "Trail of sparks", true }, { "petals", "Trail of petals", true },
	{ "frost", "Trail of frost prints", true }, { "ink", "Trail of ink" }, { "storm", "Trail of storm prints" },
	{ "comet", "Trail of a comet" }, { "flowers", "Trail of flower prints" }, { "molten", "Trail of molten prints" },
	{ "ducklings", "Trail of ducklings" } }) do   -- the last four: Jay approved their art 2026-12-28
	add({ id = "trail_" .. t[1], kind = "trail", name = t[2], price = 400, launch = t[3], placeholder = true })
end
for _, f in ipairs({ { "glass", "Finisher: shattering glass" }, { "lightning", "Finisher: a lightning fork" },
	{ "bloom", "Finisher: a bloom of petals" }, { "star", "Finisher: a falling star", false },
	{ "blade", "Finisher: a blade from above", false },
	{ "scythe", "Finisher: a reaping scythe", false }, { "anvil", "Finisher: a falling anvil", false } }) do
	add({ id = "finisher_" .. f[1], kind = "effect", slot = "finisher", name = f[2], price = 600, launch = f[3] ~= false,
		placeholder = true })
end
for _, f in ipairs({ { "pillar", "Level-up: a pillar of light", true }, { "banners", "Level-up: a ring of banners", true },
	{ "coins", "Level-up: a shower of coins" } }) do
	add({ id = "levelup_" .. f[1], kind = "effect", slot = "levelup", name = f[2], price = 400, launch = f[3],
		placeholder = true })
end

-- 3.4 Name and identity. Name colours show on the website, in chat and on the Monument, never over your head in the
-- world (where name colour means PvP state). The eight colours, three title frames and three profile themes are
-- Claude's call.
for _, c in ipairs({ "amber", "rose", "sage", "sky", "lilac", "pearl", "copper", "mint" }) do
	add({ id = "namecolour_" .. c, kind = "namelook", slot = "colour", name = "Name colour: " .. c, price = 300, launch = true })
end
for _, f in ipairs({ { "gilt", "Title frame: gilt" }, { "silver", "Title frame: silver" }, { "ivy", "Title frame: ivy" } }) do
	add({ id = "frame_" .. f[1], kind = "namelook", slot = "frame", name = f[2], price = 300, launch = true, placeholder = true })
end
for _, m in ipairs({ "lantern", "sword", "tower", "star" }) do
	add({ id = "emblem_" .. m, kind = "namelook", slot = "emblem", name = "Chat emblem: " .. m, price = 200, launch = true,
		placeholder = true })
end
for _, t in ipairs({ "dawn", "dusk", "parchment" }) do
	add({ id = "profile_" .. t, kind = "namelook", slot = "profile", name = "Website profile theme: " .. t, price = 300,
		launch = true, placeholder = true })
end

-- 3.11 Fishing looks
add({ id = "rod_glowing", kind = "fishing", slot = "rod", name = "Rod look: glowing", price = 400, placeholder = true })
add({ id = "rod_carved", kind = "fishing", slot = "rod", name = "Rod look: carved", price = 400, placeholder = true })
add({ id = "bobber_lantern", kind = "fishing", slot = "bobber", name = "Bobber effect: a tiny lantern", price = 200, placeholder = true })
add({ id = "bobber_star", kind = "fishing", slot = "bobber", name = "Bobber effect: a falling star", price = 200, placeholder = true })

-- 3.5 House furniture. Each room set holds its pieces at about 25% off the pieces bought one by one; single pieces cost
-- 30 to 150. The design names each set's lead pieces; the extra pieces that fill the room out to the set's price are
-- Claude's call. item = a placeholder construction kit (Tibia's) until the piece's own art is made; the delivered item
-- carries the piece's own name.
local function piece(id, name, price, item, set)
	return add({ id = "piece_" .. id, kind = "furniture", name = name, price = price, item = item, set = set, placeholder = true })
end
local SETS = {
	{ id = "hearthside", name = "Hearthside", price = 600, launch = true, pieces = {
		{ piece("hearth_armchair", "a deep Hearthside armchair", 150, 2779, "hearthside"), 2 },
		{ piece("hearth_rug", "a Hearthside rug", 150, 2656, "hearthside"), 1 },
		{ piece("hearth_mantel", "a carved Hearthside mantel", 150, 2806, "hearthside"), 1 },
		{ piece("hearth_kettle", "a Hearthside kettle stand", 100, 2782, "hearthside"), 1 },
		{ piece("hearth_footstool", "a Hearthside footstool", 100, 2777, "hearthside"), 1 } } },
	{ id = "scholars_study", name = "Scholar's Study", price = 800, launch = true, pieces = {
		{ piece("study_desk", "a tall study desk", 150, 2785, "scholars_study"), 1 },
		{ piece("study_globe", "a study globe", 150, 2797, "scholars_study"), 1 },
		{ piece("study_starchart", "a star chart", 120, 2799, "scholars_study"), 1 },
		{ piece("study_ladder_shelf", "a ladder shelf", 150, 6372, "scholars_study"), 1 },
		{ piece("study_bookcase", "a study bookcase", 150, 6372, "scholars_study"), 2 },
		{ piece("study_lamp", "a reading lamp", 80, 2798, "scholars_study"), 1 },
		{ piece("study_chair", "a reading chair", 120, 2778, "scholars_study"), 1 } } },
	{ id = "hunters_lodge", name = "Hunter's Lodge", price = 800, launch = true, pieces = {
		{ piece("lodge_antler_rack", "an antler rack", 120, 6114, "hunters_lodge"), 1 },
		{ piece("lodge_pelt_rug", "a pelt rug", 100, 2656, "hunters_lodge"), 2 },
		{ piece("lodge_weapon_wall", "a lodge weapon wall", 150, 6115, "hunters_lodge"), 1 },
		{ piece("lodge_long_table", "a long lodge table", 150, 2785, "hunters_lodge"), 1 },
		{ piece("lodge_bench", "a lodge bench", 80, 2777, "hunters_lodge"), 2 },
		{ piece("lodge_hearth", "a lodge hearth", 150, 2806, "hunters_lodge"), 1 },
		{ piece("lodge_lantern", "a lodge lantern", 70, 2798, "hunters_lodge"), 1 },
		{ piece("lodge_stool", "a lodge stool", 70, 2777, "hunters_lodge"), 1 } } },
	{ id = "regents_hall", name = "Regent's Hall", price = 1200, pieces = {
		{ piece("regent_throne", "a regent's throne chair", 150, 2775, "regents_hall"), 1 },
		{ piece("regent_banner", "a regent's banner", 100, 2656, "regents_hall"), 4 },
		{ piece("regent_runner", "a red runner", 120, 2656, "regents_hall"), 2 },
		{ piece("regent_candelabrum", "a standing candelabrum", 120, 2911, "regents_hall"), 4 },
		{ piece("regent_chest", "a carved regent's chest", 150, 2794, "regents_hall"), 1 },
		{ piece("regent_vase", "a tall regent's vase", 90, 2805, "regents_hall"), 2 } } },
	{ id = "moon_garden", name = "Moon Garden", price = 1000, pieces = {
		{ piece("garden_fountain", "a stone garden fountain", 150, 2802, "moon_garden"), 1 },
		{ piece("garden_tree", "a pale flowering tree", 120, 2811, "moon_garden"), 4 },
		{ piece("garden_lantern_post", "a garden lantern post", 100, 2911, "moon_garden"), 4 },
		{ piece("garden_bench", "a moonstone garden bench", 100, 2777, "moon_garden"), 2 },
		{ piece("garden_flower_bed", "a moonflower bed", 50, 2811, "moon_garden"), 2 } } },
	{ id = "music_room", name = "Music Room", price = 900, pieces = {
		{ piece("music_piano", "a piano that plays a tune", 150, 2807, "music_room"), 1 },
		{ piece("music_harp", "a harp that plays a tune", 150, 2808, "music_room"), 1 },
		{ piece("music_box", "a music box that plays a tune", 150, 2801, "music_room"), 1 },
		{ piece("music_stand", "a music stand", 60, 2782, "music_room"), 2 },
		{ piece("music_chair", "a velvet music-room chair", 100, 2775, "music_room"), 4 },
		{ piece("music_rug", "a music-room rug", 120, 2656, "music_room"), 1 },
		{ piece("music_cabinet", "a sheet-music cabinet", 110, 2789, "music_room"), 1 } } },
}
SpireShop.SET_DISCOUNT = 0.25
for _, s in ipairs(SETS) do
	local pieces = {}
	for _, p in ipairs(s.pieces) do
		table.insert(pieces, { id = p[1].id, count = p[2] })
	end
	add({ id = "set_" .. s.id, kind = "set", name = "the " .. s.name .. (s.name:find("Room$") and " set" or " room set"), price = s.price, pieces = pieces,
		launch = s.launch, placeholder = true })
end
-- More house things (spec 3.5). House pets wander the house: their behaviour waits for SH3 with the staff.
add({ id = "mannequin", kind = "decoration", name = "a mannequin that wears one of your outfits", price = 150, item = 6579, placeholder = true })
add({ id = "trophy_stand", kind = "decoration", name = "a trophy stand for a boss trophy you earned", price = 100, item = 10398, placeholder = true })
add({ id = "room_style", kind = "decoration", name = "a wall and floor style for one room", price = 200, item = 35479, placeholder = true })
add({ id = "aquarium", kind = "decoration", name = "an aquarium that shows fish you have caught", price = 600, item = 23813, placeholder = true })
add({ id = "fish_plaque", kind = "decoration", name = "a mounted fish plaque", price = 150, item = 10419, placeholder = true })
for _, pet in ipairs({ "cat", "hound", "owl" }) do
	add({ id = "pet_" .. pet, kind = "decoration", pet = true, name = "a house " .. pet .. " that wanders your house",
		price = 500, item = 2796, placeholder = true })
end
-- The old placeholder decorations stay sellable as single pieces (they were on the list before SH1)
add({ id = "telescope", kind = "furniture", name = "a telescope kit", price = 80, item = 2799 })
add({ id = "goblin_statue", kind = "decoration", name = "a goblin statue kit", price = 60, item = 2804 })
add({ id = "minotaur_statue", kind = "decoration", name = "a minotaur statue kit", price = 60, item = 2803 })

-- 3.6 House staff: company and comfort only, one of each per house (each purchase is one staff member, placed in a
-- house its buyer owns with !staff place), each with its own outfit (bought once, kept). does = everything the member may do; tests/test_shop.lua fails the build if a staff entry
-- could bank, store, buy or sell. Their behaviour is SH3.
add({ id = "staff_cook", kind = "staff", name = "a Cook for your kitchen", price = 800, does = { "cook" }, launch = true,
	say = "Cooks your ingredients into the same dishes, at the same cost, as cooking yourself (houses with a kitchen)." })
add({ id = "staff_doorkeeper", kind = "staff", name = "a Doorkeeper", price = 500, does = { "greet", "guestbook" }, launch = true,
	say = "Greets visitors by name and keeps a guest book you can read." })
add({ id = "staff_bard", kind = "staff", name = "a Bard", price = 600, does = { "music" },
	say = "Plays one of a handful of tunes when asked; guests hear it." })
add({ id = "staff_gardener", kind = "staff", name = "a Gardener", price = 500, does = { "garden" },
	say = "The garden's beds flower through the season in colours you pick." })
add({ id = "staff_livery", kind = "staff", name = "staff livery", price = 300, does = { "livery" },
	say = "Looks only: a matching look for all your staff, and the manor's Steward and Housekeeper." })
for _, s in ipairs({ "cook", "doorkeeper", "bard", "gardener" }) do
	add({ id = "staff_outfit_" .. s, kind = "staff", name = "an outfit for your " .. s, price = 200, does = { "wear" },
		placeholder = true, say = "Looks only: another outfit for your " .. s .. "." })
end

-- 3.7 Houses: unchanged (Jay's price bands); house moving is a service below
-- Spire Manor: the only way to own it (Jay, 2026-11-11: "pay to obtain only"). Cosmetic: no stats, no bonuses.
-- Floor 1's manor: Jay, 2026-11-28: "$50-60" (100 coins = $1 assumed, Q116).
add({ id = "spire_manor", kind = "house", grade = "manor", name = "the deed to Spire Manor (Hearthgate)", price = 5500, house = "Spire Manor" })
-- Estates (Jay, 2026-11-28: "a good sized house varying in 1-3 stories", "$10-50"), the same price on every floor.
-- Grades: garden (1 storey, 2 portals), town (2 storeys, 3 portals), grand (3 storeys, 4 portals). DESIGN.md 7.3.
add({ id = "estate_rosewater", kind = "house", grade = "estate_garden", name = "the deed to Rosewater Estate (Hearthgate, garden estate)", price = 1500, house = "Rosewater Estate" })
add({ id = "estate_lindenhall", kind = "house", grade = "estate_garden", name = "the deed to Lindenhall Estate (Hearthgate, garden estate)", price = 1500, house = "Lindenhall Estate" })
add({ id = "estate_willowmere", kind = "house", grade = "estate_garden", name = "the deed to Willowmere Estate (Hearthgate, garden estate)", price = 1500, house = "Willowmere Estate" })
add({ id = "estate_ashcourt", kind = "house", grade = "estate_town", name = "the deed to Ashcourt Estate (Hearthgate, town estate)", price = 3000, house = "Ashcourt Estate" })
add({ id = "estate_brightwell", kind = "house", grade = "estate_town", name = "the deed to Brightwell Estate (Hearthgate, town estate)", price = 3000, house = "Brightwell Estate" })
add({ id = "estate_highcrest", kind = "house", grade = "estate_grand", name = "the deed to Highcrest Estate (Hearthgate, grand estate)", price = 5000, house = "Highcrest Estate" })
-- Floor 2 (HL11, maps/floor2_houses.py): Highrest's manor and six estates. On sale 24 hours after Floor 2 opens
-- (DESIGN.md 7.3, HB9: SpirePaid.saleOpensAt); the same estate prices as every floor, the manor at Floor 2's price.
add({ id = "spire_manor_2", kind = "house", grade = "manor", floor = 2, name = "the deed to Hornwater Manor (Floor 2's Spire Manor, Highrest)", price = 8500, house = "Hornwater Manor" })
add({ id = "estate_reedbank", kind = "house", grade = "estate_garden", floor = 2, name = "the deed to Reedbank Estate (Highrest, garden estate)", price = 1500, house = "Reedbank Estate" })
add({ id = "estate_mesashade", kind = "house", grade = "estate_garden", floor = 2, name = "the deed to Mesashade Estate (Highrest, garden estate)", price = 1500, house = "Mesashade Estate" })
add({ id = "estate_haybarn", kind = "house", grade = "estate_garden", floor = 2, name = "the deed to Haybarn Estate (Highrest, garden estate)", price = 1500, house = "Haybarn Estate" })
add({ id = "estate_chimefoot", kind = "house", grade = "estate_town", floor = 2, name = "the deed to Chimefoot Estate (Highrest, town estate)", price = 3000, house = "Chimefoot Estate" })
add({ id = "estate_larchgate", kind = "house", grade = "estate_town", floor = 2, name = "the deed to Larchgate Estate (Highrest, town estate)", price = 3000, house = "Larchgate Estate" })
add({ id = "estate_tarnside", kind = "house", grade = "estate_grand", floor = 2, name = "the deed to Tarnside Estate (Highrest, grand estate)", price = 5000, house = "Tarnside Estate" })

-- 3.8 Services (used through their own path in SH3). limit = most an account may own at once.
add({ id = "service_name_change", kind = "service", name = "a name change", price = 500,
	say = "A new name for one character; the old one is held for 30 days and shown on the website profile." })
add({ id = "service_change_sex", kind = "service", name = "a change of sex", price = 300, say = "Looks only: one character's sex changes." })
add({ id = "service_new_face", kind = "service", name = "a new face", price = 200, say = "Looks only: pick again from your class's faces." })
add({ id = "service_character_slot", kind = "service", name = "an extra character slot", price = 800, limit = 4,
	say = "One more character on your account (up to four extra)." })
add({ id = "service_depot_chest", kind = "service", name = "an extra depot chest", price = 400, limit = 5,
	say = "Storage only: one more chest in your depot (up to five extra)." })
add({ id = "service_guild_name", kind = "service", name = "a guild name change", price = 800, say = "A new name for your guild." })
add({ id = "service_house_move", kind = "service", name = "house moving", price = 500,
	say = "Swap to an equal free house; your furniture is carried over." })
-- Gear progression (Jay, 2026-11-23: "the shop should have some gear that gets outclassed later"; respecs "the only way to acquire one").
-- The starter set (weapon + armour for the buyer's class) cannot be upgraded and is beaten by the Floor 1 weapon at tier 2.
add({ id = "starter_set", kind = "gear", name = "the Climber's starter set (weapon and armour for your class, levels 1-15)", price = 300,
	say = "A weapon and armour for levels 1 to 15 that cannot be improved; the Floor 1 quest weapon beats it at tier 2." })
add({ id = "mastery_respec", kind = "respec", name = "a Mastery Respec Scroll (choose your style again)", price = 500, item = 28650,
	say = "Choose your Mastery style again; 7 days between respecs." })

-- 3.9 Death Game memorials (shown on the Memorial wall and the website: SH6). Gravestone prices inside 300 to 600 are
-- Claude's call.
add({ id = "grave_granite", kind = "memorial", name = "a weathered granite gravestone", price = 300, placeholder = true })
add({ id = "grave_marble", kind = "memorial", name = "a black marble gravestone", price = 450, placeholder = true })
add({ id = "grave_gilt", kind = "memorial", name = "a white stone gravestone with gilt letters", price = 600, placeholder = true })
add({ id = "memorial_epitaph", kind = "memorial", name = "an epitaph in your own words", price = 200,
	say = "Your own words on your memorial, checked for names and language." })
add({ id = "memorial_candles", kind = "memorial", name = "a candle ring that burns for one season", price = 200, placeholder = true })
add({ id = "memorial_statue", kind = "memorial", name = "a small statue of the character in its last outfit", price = 1500, placeholder = true })

-- 3.10 Guilds: bought by any member, for the guild
add({ id = "guild_banner", kind = "guild", name = "a guild banner (a field, a border and an emblem)", price = 800, placeholder = true })
add({ id = "guild_emblems", kind = "guild", name = "a banner emblem pack", price = 300, placeholder = true })
add({ id = "guild_castle_skin", kind = "guild", name = "a Spire Siege castle skin in your colours", price = 2000, placeholder = true })

-- 3.12 Each season's limited set: sold only in its season, never again; the four together at 20% off.
-- as = what the piece is. Season 1: First Ascent. The goat's and the leathers' prices are Claude's call (a standard
-- outfit and a 2,000 mount).
SpireShop.SEASON_BUNDLE_DISCOUNT = 0.20
add({ id = "fa_outfit", kind = "seasonal", as = "outfit", season = 1, name = "First Ascent climbing leathers (rope and pitons) outfit",
	price = 1500, launch = true, placeholder = true })
add({ id = "fa_goat", kind = "seasonal", as = "mount", season = 1, name = "First Ascent mountain goat mount", price = 2000,
	launch = true, placeholder = true })
add({ id = "fa_streamer", kind = "seasonal", as = "trail", season = 1, name = "First Ascent wind-streamer trail", price = 400,
	launch = true, placeholder = true })
add({ id = "fa_flag", kind = "seasonal", as = "furniture", season = 1, name = "a First Ascent summit flag for the house",
	price = 150, item = 8763, launch = true, placeholder = true })
add({ id = "fa_bundle", kind = "seasonal", as = "bundle", season = 1, name = "the whole First Ascent set (all four, 20% off)",
	bundle = { "fa_outfit", "fa_goat", "fa_streamer", "fa_flag" }, price = math.floor((1500 + 2000 + 400 + 150) * 0.8), launch = true })

-- 3.13 Supporter rewards: GIVEN, never sold (no price). at = coins bought on the account over its whole life. SH6
-- hands them out.
add({ id = "supporter_patron", kind = "supporter", given = true, at = 2500, name = "the title Patron and a Patron chat emblem" })
add({ id = "supporter_mantle", kind = "supporter", given = true, at = 10000, name = "the Patron's Mantle outfit", placeholder = true })
add({ id = "supporter_courser", kind = "supporter", given = true, at = 25000, name = "the Patron's Courser mount", placeholder = true })
add({ id = "supporter_plinth", kind = "supporter", given = true, at = 50000,
	name = "a statue plinth with your name in Hearthgate's square for one season", placeholder = true })
-- A loyalty title grows with each month an account has bought anything; titles only, never a bonus (names beyond the
-- design's three are Claude's call)
SpireShop.LOYALTY_TITLES = { "Supporter", "Steadfast", "Stalwart", "Devoted", "Unwavering" }

-- Spec 2: coin packs, the Founder's Pack and bonus weekends. Data only until the payment roadmap (7.3, 7.5).
SpireShop.PACKS = {
	{ id = "pouch", name = "Pouch", dollars = 5, coins = 500 },
	{ id = "purse", name = "Purse", dollars = 10, coins = 1000 },
	{ id = "satchel", name = "Satchel", dollars = 25, coins = 2625 },
	{ id = "coffer", name = "Coffer", dollars = 50, coins = 5500 },
	{ id = "strongbox", name = "Strongbox", dollars = 100, coins = 11500 },
}
SpireShop.FOUNDERS_PACK = { dollars = 30, coins = 3000, title = "Founder", days = 30, perAccount = 1,
	extras = { "a Founder's name badge", "the Founder's Lantern (a house piece)" } }
SpireShop.BONUS_WEEKEND = { percent = 20, perMonth = 1 }

-- ----------------------------------------------------------------------------------------------------------------
SpireShop.ESTATE_PRICES = { estate_garden = 1500, estate_town = 3000, estate_grand = 5000 }
-- The manor's price on each floor (Jay: Floor 1 "$50-60", Floor 2 "$75-100", "continues to increase"; spec 5)
SpireShop.MANOR_PRICES = { 5500, 8500, 11000, 13500, 16000, 19000, 22000, 26000, 30000, 37500 }

-- ----------------------------------------------------------------------------------------------------------------
-- SH2, the shop window: what the preview and the try-on show until a look's own art is installed (SH5). These are
-- Tibia outfits and mounts, as every placeholder on Jay's PC is; the window marks each one "placeholder picture" and
-- ART_REQUESTS.md (batch SH1) lists them. A preview look is shown only: it is never added to a character's outfits
-- or mounts (opening a token grants the real lookType / mountId, once installed).
SpireShop.PREVIEW = {
	outfit_gilded_duelist = { m = 132, f = 140 }, outfit_ashen_knight = { m = 268, f = 269 },
	outfit_starweaver = { m = 325, f = 324 }, outfit_frostpelt_hunter = { m = 251, f = 252 },
	outfit_brasswright = { m = 367, f = 366 }, outfit_masquerade = { m = 152, f = 156 },
	outfit_lanternbearer = { m = 151, f = 155 }, outfit_spire_regent = { m = 289, f = 288 },
	fa_outfit = { m = 367, f = 366 },
	mount_emberstag = { mount = 372 }, mount_moonpelt_wolf = { mount = 390 }, mount_brass_strider = { mount = 369 },
	mount_glacier_ram = { mount = 371 }, mount_royal_charger = { mount = 571 }, fa_goat = { mount = 371 },
	tack_parade = { mount = 2359 }, tack_war_barding = { mount = 2359 }, tack_festival = { mount = 2359 },
}
-- Jay, 2026-12-21 (Q165): mounts drawn on Tibia mounts' own frames are playtest only: "not sold or offered in the shop".
-- Their mount ids and pictures (tools/gen_mounts.py: the Horned Grazer Yearling, the Hornwater Steer, the Chime Hart,
-- the Crowned Calf) never appear in the shop, as a catalogue entry, a preview or a try-on (tests/test_shop_window.lua).
-- An entry may also carry playtestOnly = true to stay out of the window.
SpireShop.NEVER_IN_SHOP = { mountIds = { [4] = true, [5] = true, [6] = true, [7] = true },
	looks = { [673] = true, [1673] = true, [685] = true, [1672] = true },
	keys = { grazer_yearling = true, hornwater_steer = true, chime_hart = true, crowned_calf = true } }
SpireShop.TRYON = { SECONDS = 5 * 60, GAP = 24 * 3600, SUBID = 7735, STORE = "spirebound-tryon" }

SpireShop.byId = {}
for _, e in ipairs(SpireShop.catalog) do
	SpireShop.byId[e.id] = e
end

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

function SpireShop.get(id)
	return id and SpireShop.byId[id]
end

-- Pure: is this entry a look (delivered as a token)? Seasonal pieces count by what they are.
function SpireShop.isLook(e)
	return e ~= nil and (SpireShop.LOOK_KINDS[e.kind] or (e.kind == "seasonal" and SpireShop.LOOK_KINDS[e.as])) == true
end

-- Pure: is this entry a takeable house piece (an item, handed back each season)?
function SpireShop.isPiece(e)
	return e ~= nil and (SpireShop.ITEM_KINDS[e.kind] or (e.kind == "seasonal" and e.as == "furniture")) == true
end

-- Pure: the one-line honest label (spec 4: "looks only" or exactly what it does)
local LABELS = {
	outfit = "Looks only: a full outfit with both addons, for any class and both sexes.",
	mount = "Looks only: the same speed as every mount, and you are off its back the moment a fight starts.",
	tack = "Looks only: dresses a mount you tamed yourself.",
	wings = "Looks only; drawn faint in boss rooms and contested grounds.",
	aura = "Looks only; drawn faint in boss rooms and contested grounds.",
	-- (Jay, 2026-12-26: a trail and footprints are two things, "only one will be able to be equip at a time. make sure this
	-- is something players see and know when making purchases")
	trail = "Looks only: a trail falls through the air, footprints lie on the ground. You wear one trail or one set of footprints at a time, never both; drawn faint in boss rooms and contested grounds.",
	effect = "Looks only: a finisher bursts on your killing blow, a level-up effect when you level (Q157); never over a ground warning.",
	namelook = "Looks only: on the website, in chat and on the Monument, never over your head in the world.",
	fishing = "Looks only: your rod or bobber looks different; fish bite the same.",
	furniture = "A house piece; it comes back to your Store Inbox each new season.",
	decoration = "A house piece; it comes back to your Store Inbox each new season.",
	set = "A whole room of house pieces at about 25% off; they come back each new season.",
	memorial = "Looks only: for a retired character's place on the Memorial wall and the website.",
	guild = "Looks only: for your guild, bought by any member.",
	seasonal = "Looks only; sold this season only, never again.",
	supporter = "Given, never sold.",
	house = "A house for your account; no stats, no bonuses.",
}
function SpireShop.label(e)
	return e.say or LABELS[e.kind] or "Looks only."
end

-- Pure: can this balance buy it? Returns ok, reason. season = the current season (for seasonal pieces).
function SpireShop.canBuy(balance, entry, season)
	if not entry then
		return false, "There is no such item."
	end
	if entry.given or not entry.price then
		return false, "That is given to supporters, never sold."
	end
	if entry.season and season and entry.season ~= season then
		return false, "That piece was sold only in season " .. entry.season .. "."
	end
	if (balance or 0) < entry.price then
		return false, string.format("You need %d %s; you have %d.", entry.price, SpireShop.CURRENCY, balance or 0)
	end
	return true
end

-- Pure: one catalog line for the list
function SpireShop.line(entry)
	if entry.given then
		return string.format("%s - %s (given at %d coins bought, never sold)", entry.id, entry.name, entry.at)
	end
	return string.format("%s - %s (%d %s)%s", entry.id, entry.name, entry.price, SpireShop.CURRENCY,
		entry.placeholder and " [art coming]" or "")
end

-- Pure: what a bundle's pieces each cost inside it (their share of the bundle price; returns { [id] = coins })
function SpireShop.bundleShares(e)
	local full = 0
	for _, id in ipairs(e.bundle or {}) do
		full = full + SpireShop.get(id).price
	end
	local out = {}
	for _, id in ipairs(e.bundle or {}) do
		out[id] = math.floor(SpireShop.get(id).price * e.price / full)
	end
	return out
end

-- Pure: the sum of a room set's pieces bought one by one
function SpireShop.setFullPrice(e)
	local n = 0
	for _, p in ipairs(e.pieces or {}) do
		n = n + SpireShop.get(p.id).price * p.count
	end
	return n
end

-- Pure: a gift's note, cleaned (letters, digits, spaces and plain punctuation; at most NOTE_MAX letters). nil if empty.
function SpireShop.cleanNote(note)
	note = tostring(note or ""):gsub("[^%w%s%.,!%?'%-]", ""):gsub("%s+", " "):match("^%s*(.-)%s*$")
	if note == "" then
		return nil
	end
	return note:sub(1, SpireShop.NOTE_MAX)
end

-- Pure: may this token record be returned for its coins by this account now? Returns ok, why.
function SpireShop.returnCheck(rec, accountId, now)
	if not rec then
		return false, "That token is not one the shop knows."
	end
	if rec.state ~= "sealed" then
		return false, "Only an unopened token can be returned."
	end
	if rec.payer ~= accountId then
		return false, "Only the account that paid for a token can return it."
	end
	if (rec.price or 0) <= 0 then
		return false, "That token cost no coins, so there is nothing to return."
	end
	if now - (rec.boughtAt or 0) > SpireShop.RETURN_SECONDS then
		return false, "A token can only be returned within 72 hours of buying it."
	end
	return true
end

-- Pure: may this token record be opened? Returns ok, why.
function SpireShop.openCheck(rec)
	if not rec then
		return false, "This token is not one the shop knows."
	end
	if rec.state == "opened" then
		return false, "This token has already been opened."
	end
	if rec.state == "returned" then
		return false, "This token was returned to the shop."
	end
	if rec.state == "replaced" then
		return false, "This token was replaced by a new one at the start of a season."
	end
	return true
end

-- Review S-1: a season wipe deletes characters, so takeable shop items (furniture, decorations) would be lost with
-- them. Each purchase is counted on the ACCOUNT (kept by the wipe); the first character to log in in a new season gets
-- them all again in its Store Inbox. Pure: what to hand back. bought = { [id] = count }, deliveredSeason = the season
-- they were last handed over (or bought) in.
function SpireShop.toRedeliver(bought, deliveredSeason, season)
	if (deliveredSeason or 0) >= season then
		return {}
	end
	local out = {}
	for _, e in ipairs(SpireShop.catalog) do
		local n = bought and tonumber(bought[e.id]) or 0
		if SpireShop.isPiece(e) and e.item and n > 0 then
			table.insert(out, { entry = e, count = n })
		end
	end
	return out
end

local GOLD_COINS = { [3031] = true, [3035] = true, [3043] = true } -- gold, platinum, crystal

function SpireShop.isGold(itemId)
	return GOLD_COINS[itemId] == true
end

-- Is this item a shop item: a token, or a house piece the shop delivered? (the Fortune Hall refuses every one)
-- A number asks about the token's item id only (house pieces share their kit with ones sold for gold).
function SpireShop.isShopItem(item)
	if type(item) == "number" then
		return item == SpireShop.TOKEN_ITEM
	end
	if not item or not item.isItem or not item:isItem() then
		return false
	end
	return item:getCustomAttribute("sb_token") ~= nil or item:getCustomAttribute("sb_shop") ~= nil
end

-- The token's record and number, or nil
function SpireShop.tokenOf(item)
	local no = item and item.getCustomAttribute and tonumber(item:getCustomAttribute("sb_token"))
	if not no then
		return nil
	end
	return kv.scoped(SpireShop.TOKEN_STORE):get("t" .. no), no
end

function SpireShop.tokenRecord(no)
	return kv.scoped(SpireShop.TOKEN_STORE):get("t" .. no)
end

function SpireShop.setTokenRecord(no, rec)
	kv.scoped(SpireShop.TOKEN_STORE):set("t" .. no, rec)
end

-- ----------------------------------------------------------------------------------------------------------------
-- The account's shop store: coins, owned looks, bought house pieces, credits (services, staff, memorials), gifts
local function accountScope(accountId)
	return kv.scoped("account"):scoped(tostring(accountId)):scoped("spirebound-shop")
end
SpireShop.accountScope = accountScope

local function scope(player)
	return accountScope(player:getAccountId())
end

function SpireShop.coinsOf(player)
	return scope(player):get("coins") or 0
end

function SpireShop.setCoins(player, n)
	scope(player):set("coins", n)
end

-- Looks opened onto the account ({ [id] = when }); re-granted at login so they follow the account across seasons
function SpireShop.owned(player)
	return scope(player):scoped("owned")
end

-- Takeable items bought by the account: { [id] = count }, and the season they were last handed over in (review S-1)
function SpireShop.bought(player)
	return scope(player):get("bought") or {}, scope(player):get("deliveredSeason")
end

function SpireShop.noteBought(player, id, accountId)
	local s = accountId and accountScope(accountId) or scope(player)
	local b = s:get("bought") or {}
	b[id] = (tonumber(b[id]) or 0) + 1
	s:set("bought", b)
	s:set("deliveredSeason", SpireSeason.current())
end

function SpireShop.markDelivered(player)
	scope(player):set("deliveredSeason", SpireSeason.current())
end

-- Credits: services, staff, memorials and guild things bought and not yet used ({ [id] = count })
function SpireShop.credits(accountId)
	return accountScope(accountId):get("credits") or {}
end

function SpireShop.addCredit(accountId, id)
	local c = SpireShop.credits(accountId)
	c[id] = (tonumber(c[id]) or 0) + 1
	accountScope(accountId):set("credits", c)
end

-- Spend one credit (a service used, a staff member placed). Returns true if there was one. The count of used ones is
-- kept too, for the limits (character slots, depot chests).
function SpireShop.useCredit(accountId, id)
	local c = SpireShop.credits(accountId)
	if (tonumber(c[id]) or 0) < 1 then
		return false
	end
	c[id] = c[id] - 1
	accountScope(accountId):set("credits", c)
	local used = accountScope(accountId):get("used") or {}
	used[id] = (tonumber(used[id]) or 0) + 1
	accountScope(accountId):set("used", used)
	return true
end

-- Credits that are kept, not spent (staff outfits and livery: bought once, used as often as wanted)
function SpireShop.hasCredit(accountId, id)
	return (tonumber(SpireShop.credits(accountId)[id]) or 0) > 0
end

-- ----------------------------------------------------------------------------------------------------------------
-- SH2, the shop window (scripts/spirebound/shop_window.lua; client/modules/game_spirebound/shop.lua). Pure rules.
-- The window's categories, top to bottom, and which kinds sit in each
SpireShop.CATEGORIES = {
	{ id = "outfits", name = "Outfits", kinds = { outfit = true } },
	{ id = "mounts", name = "Mounts and tack", kinds = { mount = true, tack = true } },
	{ id = "wings", name = "Wings, auras, trails", kinds = { wings = true, aura = true, trail = true } },
	{ id = "effects", name = "Effects", kinds = { effect = true } },
	{ id = "identity", name = "Name and identity", kinds = { namelook = true } },
	{ id = "season", name = "This season only", kinds = { seasonal = true } },
	{ id = "house", name = "House pieces", kinds = { furniture = true, decoration = true } },
	{ id = "sets", name = "Room sets", kinds = { set = true } },
	{ id = "staff", name = "House staff", kinds = { staff = true } },
	{ id = "houses", name = "Houses", kinds = { house = true } },
	{ id = "services", name = "Services", kinds = { service = true, gear = true, respec = true } },
	{ id = "fishing", name = "Fishing", kinds = { fishing = true } },
	{ id = "memorials", name = "Memorials", kinds = { memorial = true } },
	{ id = "guild", name = "Guild", kinds = { guild = true } },
	{ id = "supporters", name = "Supporter rewards", kinds = { supporter = true } },
}

function SpireShop.categoryOf(e)
	for _, c in ipairs(SpireShop.CATEGORIES) do
		if c.kinds[e.kind] then
			return c
		end
	end
end

-- Pure: may this entry be shown in the window at all? (Q165's mounts never; another season's pieces not)
function SpireShop.inWindow(e, season)
	if not e or e.playtestOnly then
		return false
	end
	local N = SpireShop.NEVER_IN_SHOP
	if (e.mountId and N.mountIds[e.mountId]) or (e.key and N.keys[e.key]) then
		return false
	end
	local pv = SpireShop.PREVIEW[e.id]
	if pv and pv.mount and N.looks[pv.mount] then
		return false
	end
	if e.season and season and e.season ~= season then
		return false
	end
	return SpireShop.categoryOf(e) ~= nil
end

-- Pure: what the preview shows. sex = 0 female / 1 male. Returns { outfit = lookType } | { mount = look } |
-- { item = id } | { self = true } (your own character, the look's art not drawn yet), and whether it is a placeholder.
function SpireShop.previewOf(e, sex)
	local as = e.kind == "seasonal" and e.as or e.kind
	if (as == "outfit") and e.lookType then
		return { outfit = (sex == 0 and e.lookTypeFemale) or e.lookType }, false
	end
	if as == "mount" and e.mountLook then
		return { mount = e.mountLook }, false
	end
	local pv = SpireShop.PREVIEW[e.id]
	if pv and pv.mount then
		return { mount = pv.mount }, true
	end
	if pv and pv.m then
		return { outfit = sex == 0 and pv.f or pv.m }, true
	end
	if e.item then
		return { item = e.item }, e.placeholder == true
	end
	if e.kind == "set" and e.pieces and e.pieces[1] then
		local first = SpireShop.get(e.pieces[1].id)
		return { item = first and first.item }, true
	end
	return { self = true }, e.placeholder == true
end

-- Pure: can this look be tried on? (outfits and mounts with a picture; the rest has nothing to wear yet)
function SpireShop.canTryOn(e)
	local as = e and (e.kind == "seasonal" and e.as or e.kind)
	if as ~= "outfit" and as ~= "mount" and e and e.kind ~= "tack" then
		return false
	end
	local pv = SpireShop.previewOf(e, 1)
	return pv.outfit ~= nil or pv.mount ~= nil
end

-- Pure: may this character try it on now? zone = the town/guarded/... tier where they stand, last = when they last
-- tried this item on (or nil). Returns ok, why.
function SpireShop.tryOnCheck(e, zone, last, now)
	if not e or not SpireShop.canTryOn(e) then
		return false, "Only outfits and mounts can be tried on."
	end
	if zone ~= "town" then
		return false, "You can try looks on in a town only."
	end
	if last and now - last < SpireShop.TRYON.GAP then
		local left = SpireShop.TRYON.GAP - (now - last)
		return false, string.format("You tried that one on today. Again in %s.", SpireWords.wait(left))
	end
	return true
end
