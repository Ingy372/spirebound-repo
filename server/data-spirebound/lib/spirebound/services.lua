-- Spire Shop services (roadmap SH3; catalogue design section 3.8, DESIGN.md 11). Bought with !shop buy (a credit on the
-- ACCOUNT), used with !service (scripts/spirebound/services.lua). Pure rules here; the game side does the work.
--   name change     a new name for one character; the old name is held for its account for 30 days and shown on the
--                   website profile (table spirebound_name_holds, read by tools/login_server.py and the website)
--   change of sex   the character's sex, and its class outfit's body with it
--   new face        pick again from the class's faces (ClassOutfits.FACES)
--   character slot  one more character on the account, up to four extra (table spirebound_account_extras, read by
--                   tools/login_server.py when it makes a character)
--   depot chest     one more storage chest in the depot, up to five extra; it never leaves the depot
--   guild name      a new name for the guild (its leader uses it)
--   house moving    swap a gold house for an equal free one; the furniture is carried over
SpireServices = {
	HOLD_DAYS = 30,
	MAX_SLOTS = 4,
	MAX_CHESTS = 5,
	CHEST_ITEM = 2472, -- placeholder look: a Tibia chest (ART_REQUESTS.md, batch SH3)
	CHEST_SIZE = 30,
	MOVE_PRICE_SLACK = 0.10, -- "an equal house": the same kind of house on the same floor, at most 10% dearer
	GOLD_TIERS = { house = true, mansion = true, grand_mansion = true },
	EXTRAS_TABLE = "CREATE TABLE IF NOT EXISTS `spirebound_account_extras` (`account_id` INT UNSIGNED NOT NULL PRIMARY KEY, "
		.. "`char_slots` INT NOT NULL DEFAULT 0, `depot_chests` INT NOT NULL DEFAULT 0)",
	HOLDS_TABLE = "CREATE TABLE IF NOT EXISTS `spirebound_name_holds` (`name` VARCHAR(255) NOT NULL PRIMARY KEY, "
		.. "`account_id` INT UNSIGNED NOT NULL, `player_id` INT NOT NULL, `new_name` VARCHAR(255) NOT NULL, "
		.. "`until` BIGINT NOT NULL)",
}

-- ---------------------------------------------------------------- the name checker (tools/name_rules.py, in Lua)
SpireNames = {}
local function unrot(s)
	return (s:gsub("%a", function(c)
		local base = c:match("%l") and 97 or 65
		return string.char((c:byte() - base + 13) % 26 + base)
	end))
end
local function decoded(list)
	local out, set = {}, {}
	for _, w in ipairs(list or {}) do
		local d = unrot(w)
		table.insert(out, d)
		set[d] = true
	end
	return out, set
end
local L = SpireNameLists or {}
SpireNames.banned = decoded(L.banned)
SpireNames.rude = decoded(L.rude)
SpireNames.ours = select(2, decoded(L.ours))
SpireNames.personal = select(2, decoded(L.personal))
SpireNames.staff = select(2, decoded(L.staff))
SpireNames.strong = select(2, decoded(L.strong))
SpireNames.sampleGood = decoded(L.sample_good)
SpireNames.sampleBad = decoded(L.sample_bad)
SpireNames.leet = L.leet or {}

local function words(s)
	local out = {}
	for w in s:gmatch("%S+") do
		table.insert(out, w)
	end
	return out
end

local function oneEdit(a, b)
	if a == b or math.abs(#a - #b) > 1 then
		return false
	end
	if #a == #b then
		local diff = 0
		for i = 1, #a do
			if a:sub(i, i) ~= b:sub(i, i) then
				diff = diff + 1
			end
		end
		return diff == 1
	end
	if #a > #b then
		a, b = b, a
	end
	local i, j, diff = 1, 1, 0
	while i <= #a and j <= #b do
		if a:sub(i, i) ~= b:sub(j, j) then
			diff = diff + 1
			j = j + 1
			if diff > 1 then
				return false
			end
		else
			i, j = i + 1, j + 1
		end
	end
	return true
end

-- b found in s with no letter just before or after it
local function bounded(s, b)
	local from = 1
	while true do
		local i, j = s:find(b, from, true)
		if not i then
			return false
		end
		local before, after = s:sub(i - 1, i - 1), s:sub(j + 1, j + 1)
		if not before:match("%a") and not after:match("%a") then
			return true
		end
		from = i + 1
	end
end

-- Pure: the rude word hidden in text, if any (name_rules._rude)
function SpireNames.rudeIn(text)
	local t = text:lower():gsub(".", function(c) return SpireNames.leet[c] or c end)
	local ws, set = {}, {}
	for w in t:gmatch("%a+") do
		table.insert(ws, w)
		set[w] = true
	end
	local joined = table.concat(ws)
	local squeezed = joined:gsub("(%a)%1+", "%1")
	for _, w in ipairs(SpireNames.rude) do
		local whole = w:sub(1, 1) == "="
		w = w:gsub("^=+", "")
		if set[w] then
			return w
		end
		if not whole and (#w >= 5 or SpireNames.strong[w]) and (joined:find(w, 1, true) or squeezed:find(w, 1, true)) then
			return w
		end
	end
	return nil
end

-- Pure: may a character be called this? Returns ok, why (name_rules.check_character)
function SpireNames.checkCharacter(name)
	name = table.concat(words(name or ""), " ")
	local ws = words(name)
	local shapeOk = #name >= 3 and #name <= 20 and #ws >= 1 and #ws <= 3
	for _, w in ipairs(ws) do
		if not w:match("^%u%l+$") then
			shapeOk = false
		end
	end
	if not shapeOk then
		return false, "The character name must be 3 to 20 letters, each word starting with a capital (e.g. Mira or Tom Reed)."
	end
	local low = name:lower()
	local lws = words(low)
	for _, w in ipairs(lws) do
		if #w < 2 then
			return false, "Each word of the name needs at least two letters."
		end
	end
	if low:find("(%a)%1%1") then
		return false, "The same letter three times in a row is not allowed in a name."
	end
	for _, w in ipairs(lws) do
		if SpireNames.staff[w] then
			return false, "That name is not allowed: it looks like a staff title (GM, Admin, Tutor...)."
		end
		if not w:find("[aeiouy]") then
			return false, "That does not look like a name. Each word needs a vowel."
		end
	end
	if SpireNames.rudeIn(name) then
		return false, "That name is not allowed: it contains a rude word. Please pick another."
	end
	local joined = table.concat(lws)
	for _, b in ipairs(SpireNames.banned) do
		if bounded(low, b) or (#b >= 6 and joined:find((b:gsub(" ", "")), 1, true)) then
			return false, "That name belongs to another game or its world. Please pick a name of your own."
		end
		if not b:find(" ") and #b >= 6 then
			for _, w in ipairs(lws) do
				if oneEdit(w, b) then
					return false, "That name is too close to a name from another game. Please pick a name of your own."
				end
			end
		end
	end
	if SpireNames.ours[low] then
		return false, "That is the name of someone (or something) in the tower. Please pick a name of your own."
	end
	for _, w in ipairs(lws) do
		if SpireNames.personal[w] then
			return false, "That name belongs to one of the tower's people. Please pick a name of your own."
		end
	end
	return true
end

-- Pure: may a guild be called this? 3 to 29 letters in words (short joining words like "of" may be lower case), no
-- rude word, staff title or name from another game. Returns ok, why. (Claude's call: the same lists as character names.)
local JOINING = { of = true, the = true, ["and"] = true }
function SpireNames.checkGuild(name)
	name = table.concat(words(name or ""), " ")
	if #name < 3 or #name > 29 or not name:match("^[%a ']+$") then
		return false, "A guild name is 3 to 29 letters (spaces and ' allowed)."
	end
	for i, w in ipairs(words(name)) do
		if not (w:match("^%u[%l']*$") or (i > 1 and JOINING[w])) then
			return false, "Each word of a guild name starts with a capital (of, the and and may stay small)."
		end
		if SpireNames.staff[w:lower()] then
			return false, "That guild name looks like a staff title."
		end
	end
	if SpireNames.rudeIn(name) then
		return false, "That guild name contains a rude word."
	end
	local low = name:lower()
	for _, b in ipairs(SpireNames.banned) do
		if bounded(low, b) then
			return false, "That guild name belongs to another game or its world."
		end
	end
	return true
end

-- ---------------------------------------------------------------- pure service rules
-- Pure: is this old name still held for its account? hold = { account, until } or nil
function SpireServices.heldFor(hold, accountId, now)
	return hold ~= nil and hold["until"] > now and hold.account ~= accountId
end

-- Pure: may a gold house be swapped for another? a = { fromTier, toTier, fromFloor, toFloor, fromPrice, toPrice,
-- toOwned, toPaid }. Returns ok, why.
function SpireServices.moveCheck(a)
	if not SpireServices.GOLD_TIERS[a.fromTier or ""] then
		return false, "House moving is for gold houses (paid houses move their own way)."
	end
	if a.toPaid or not SpireServices.GOLD_TIERS[a.toTier or ""] then
		return false, "You can only move to another gold house."
	end
	if a.toOwned then
		return false, "That house already has an owner."
	end
	if a.toTier ~= a.fromTier or a.toFloor ~= a.fromFloor then
		return false, "You can only move to the same kind of house on the same floor."
	end
	if a.toPrice > a.fromPrice * (1 + SpireServices.MOVE_PRICE_SLACK) then
		return false, "That house is dearer than yours: house moving swaps for an equal house (at most 10% dearer)."
	end
	return true
end

-- Pure: can the account still take one more of these? have = how many it owns (unused credits and used ones)
function SpireServices.underLimit(have, limit)
	return limit == nil or (have or 0) < limit
end

-- Pure: the character limit for an account (tools/login_server.py MAX_CHARACTERS + its extra slots)
SpireServices.BASE_CHARACTERS = 10
function SpireServices.characterLimit(extraSlots)
	return SpireServices.BASE_CHARACTERS + math.min(SpireServices.MAX_SLOTS, extraSlots or 0)
end

-- Every tile of a house. The engine's own list (House:getTiles) comes back with only the door tile on this map, so the
-- house is walked instead: from the tiles beside its door, across every tile of the same house, up and down storeys.
function SpireServices.houseTiles(h)
	local own = h:getTiles() or {}
	if #own > 1 then
		return own
	end
	local id, exit = h:getId(), h:getExitPosition()
	local seen, out, queue = {}, {}, {}
	local function try(x, y, z)
		local key = x .. ":" .. y .. ":" .. z
		if seen[key] then
			return
		end
		seen[key] = true
		local t = Tile(Position(x, y, z))
		local th = t and t:getHouse()
		if th and th:getId() == id then
			table.insert(out, t)
			table.insert(queue, { x, y, z })
		end
	end
	for dx = -1, 1 do
		for dy = -1, 1 do
			try(exit.x + dx, exit.y + dy, exit.z)
		end
	end
	local i = 1
	while i <= #queue and #out < 2000 do
		local x, y, z = queue[i][1], queue[i][2], queue[i][3]
		try(x + 1, y, z) try(x - 1, y, z) try(x, y + 1, z) try(x, y - 1, z)
		try(x, y, z - 1) try(x, y, z + 1)
		i = i + 1
	end
	return out
end

-- ================================================================ SH6 (server half): memorials, guild banners,
-- supporter rewards (catalogue design 3.9, 3.10, 3.13). The game side is scripts/spirebound/supporters.lua.

-- Death Game memorials: how a character's place on the Memorial (the Journal's Memorial tab, !memorial, the Monument
-- and the website's Memorial page) is dressed. Bought as credits; put on with !gravestone. store: global kv
-- "spirebound-memorial-style", character name -> { stone, epitaph, candles = the season they burn in, statue = look }
SpireMemorials = {
	STORE = "spirebound-memorial-style",
	EPITAPH_MAX = 80,
	STONES = {
		granite = { credit = "grave_granite", label = "weathered granite" },
		marble = { credit = "grave_marble", label = "black marble" },
		gilt = { credit = "grave_gilt", label = "white stone with gilt letters" },
	},
	EPITAPH = "memorial_epitaph", CANDLES = "memorial_candles", STATUE = "memorial_statue",
}

-- Pure: may this be an epitaph? Names from other games, staff titles and rude words are refused (design 3.9: "checked
-- for names and language"). Returns ok, the tidied text or why.
function SpireMemorials.checkEpitaph(text)
	text = table.concat(words(text or ""), " ")
	if #text < 2 or #text > SpireMemorials.EPITAPH_MAX then
		return false, "An epitaph is 2 to " .. SpireMemorials.EPITAPH_MAX .. " letters long."
	end
	if not text:match("^[%w%s%.,!%?'%-]+$") then
		return false, "An epitaph uses letters, numbers and plain punctuation only."
	end
	if text:lower():find("www") or text:lower():find("http") or text:lower():find("%.com") then
		return false, "No web addresses on a gravestone."
	end
	if SpireNames.rudeIn(text) then
		return false, "That epitaph has a rude word in it."
	end
	local low = text:lower()
	for _, w in ipairs(words(low)) do
		if SpireNames.staff[w:gsub("[^%a]", "")] then
			return false, "That epitaph uses a staff title (GM, Admin...)."
		end
	end
	for _, b in ipairs(SpireNames.banned) do
		if bounded(low, b) then
			return false, "That epitaph names something from another game."
		end
	end
	return true, text
end

-- Pure: the words added to a Memorial line for its dressing (season = the current season, for the candles)
function SpireMemorials.suffix(style, season)
	if type(style) ~= "table" then
		return ""
	end
	local parts = {}
	if style.stone and SpireMemorials.STONES[style.stone] then
		table.insert(parts, SpireMemorials.STONES[style.stone].label .. " stone")
	end
	if style.epitaph then
		table.insert(parts, '"' .. style.epitaph .. '"')
	end
	if style.candles and style.candles == season then
		table.insert(parts, "a ring of candles burns")
	end
	if style.statue then
		table.insert(parts, "a small statue stands by it")
	end
	return #parts > 0 and (" - " .. table.concat(parts, ", ")) or ""
end

-- Guild banners: a field, a border and an emblem. A banner emblem pack adds the next pack's emblems (Claude's call:
-- the packs come in order). store: global kv "spirebound-guild-shop" / guild id: guild_banner (owned), banner =
-- { field, border, emblem }, packs = how many emblem packs the guild has opened.
SpireBanners = {
	FIELDS = { "crimson", "azure", "forest", "gold", "violet", "black", "white", "rust" },
	BORDERS = { "plain", "gilt", "silver", "thorned" },
	EMBLEMS = { "lantern", "tower", "sword", "star", "boar", "key" },
	PACKS = {
		{ name = "Beasts", emblems = { "wolf", "stag", "raven", "serpent" } },
		{ name = "Sky", emblems = { "sun", "moon", "comet", "cloud" } },
		{ name = "Craft", emblems = { "anvil", "hammer", "quill", "wheel" } },
	},
}

-- Pure: the emblems a guild with `packs` opened packs may use (a set)
function SpireBanners.emblems(packs)
	local out = {}
	for _, e in ipairs(SpireBanners.EMBLEMS) do
		out[e] = true
	end
	for i = 1, math.min(packs or 0, #SpireBanners.PACKS) do
		for _, e in ipairs(SpireBanners.PACKS[i].emblems) do
			out[e] = true
		end
	end
	return out
end

local function inList(list, v)
	for _, x in ipairs(list) do
		if x == v then
			return true
		end
	end
	return false
end

-- Pure: may a guild fly this banner? Returns ok, why.
function SpireBanners.check(field, border, emblem, packs)
	if not inList(SpireBanners.FIELDS, field) then
		return false, "Fields: " .. table.concat(SpireBanners.FIELDS, ", ") .. "."
	end
	if not inList(SpireBanners.BORDERS, border) then
		return false, "Borders: " .. table.concat(SpireBanners.BORDERS, ", ") .. "."
	end
	if not SpireBanners.emblems(packs)[emblem or ""] then
		local list = {}
		for e in pairs(SpireBanners.emblems(packs)) do
			table.insert(list, e)
		end
		table.sort(list)
		return false, "Your guild's emblems: " .. table.concat(list, ", ") .. " (emblem packs in the Spire Shop add more)."
	end
	return true
end

-- Supporter rewards (design 3.13): GIVEN, never sold, by the coins an account has bought over its whole life; and a
-- loyalty title that grows with each month the account bought anything. Titles only, never a bonus.
SpireSupport = { STORE_LIFETIME = "lifetime", STORE_MONTHS = "months" }

-- Pure: the supporter rewards (catalogue entries, lowest first) an account has earned with `lifetime` coins bought
function SpireSupport.rewardsFor(lifetime)
	local out = {}
	for _, e in ipairs(SpireShop.catalog) do
		if e.kind == "supporter" and e.given and (lifetime or 0) >= e.at then
			table.insert(out, e)
		end
	end
	table.sort(out, function(a, b) return a.at < b.at end)
	return out
end

-- Pure: the rewards newly earned when lifetime coins go from `before` to `after`
function SpireSupport.newRewards(before, after)
	local had, out = {}, {}
	for _, e in ipairs(SpireSupport.rewardsFor(before)) do
		had[e.id] = true
	end
	for _, e in ipairs(SpireSupport.rewardsFor(after)) do
		if not had[e.id] then
			table.insert(out, e)
		end
	end
	return out
end

-- Pure: the loyalty title for this many months with a purchase (nil before the first)
function SpireSupport.loyaltyTitle(months)
	months = math.min(months or 0, #SpireShop.LOYALTY_TITLES)
	return months > 0 and SpireShop.LOYALTY_TITLES[months] or nil
end

-- the title each supporter reward gives (the first step's "Patron"; the others are looks and the plinth)
SpireSupport.TITLE = { supporter_patron = "Patron" }
SpireSupport.EMBLEM = { supporter_patron = "patron" } -- a chat emblem only supporters have
