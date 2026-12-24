-- Fishing (DESIGN.md 8.2). Roadmap 2.9.
-- Cast with a fishing rod on water (uses a worm when something bites). A few seconds later a fish may bite:
-- use the rod again within BITE_WINDOW seconds to land it. Unattended fishing catches nothing (anti-bot).
SpireFishing = {
	BITE_WINDOW = 3, -- seconds to react to a bite
	CAST_GAP = 2, -- review A7-1: seconds between casts (an empty cast could be repeated at once, a macro's gold source)
	WORM = 3492,
	TITLES = { { 5, "Angler" }, { 7, "Master Angler of Floor 1" } },
}

-- Catch tables per floor. weight = relative chance; night = only 20:00-05:00; item = what lands in your backpack.
SpireFishing.tables = {
	[1] = {
		{ id = "hearth_minnow", name = "Hearth Minnow", item = 3597, weight = 50, kg = { 0.1, 0.4 } },
		{ id = "river_perch", name = "River Perch", item = 3732, weight = 25, kg = { 0.3, 1.2 } },
		{ id = "silver_carp", name = "Silver Carp", item = 3594, weight = 12, kg = { 1.0, 4.0 } },
		{ id = "mudskipper", name = "Mudskipper", item = 3731, weight = 6, kg = { 0.1, 0.3 } },
		{ id = "golden_trout", name = "Golden Trout", item = 6574, weight = 4, kg = { 0.8, 2.5 } },
		{ id = "moonscale_eel", name = "Moonscale Eel", item = 7373, weight = 4, kg = { 1.5, 5.0 }, night = true },
		{ id = "old_whiskers", name = "Old Whiskers", item = 901, weight = 0.3, kg = { 12, 20 }, legendary = true },
		{ id = "sunken_purse", name = "a sunken purse", item = 3035, count = 2, weight = 1, treasure = true },   -- A7-1: was 5 platinum at weight 2
		{ id = "pearl", name = "a white pearl", item = 3026, weight = 1, treasure = true },
		{ id = "message_bottle", name = "a message in a bottle", item = 5802, weight = 1, treasure = true, bottle = true }, -- adventure layer 4.7: a secret's riddle
		{ id = "junk_boots", name = "old boots", item = 3123, weight = 8, junk = true },
	},
}

-- Pure: chance (percent) that a cast gets a bite at all, from fishing skill
function SpireFishing.biteChance(skill)
	return math.min(70, math.max(25, 20 + skill * 0.5))
end

-- Pure: pick a catch. r = random number in [0,1). Night-only entries are skipped by day.
-- luck (default 1) multiplies the weight of rare catches (weight 5 or less): Fishing Frenzy, weekend bonus.
function SpireFishing.roll(floor, isNight, r, luck)
	luck = luck or 1
	local list = SpireFishing.tables[floor] or SpireFishing.tables[1]
	local function w(f)
		return f.weight <= 5 and not f.junk and f.weight * luck or f.weight
	end
	local total = 0
	for _, f in ipairs(list) do
		if isNight or not f.night then
			total = total + w(f)
		end
	end
	local x = r * total
	for _, f in ipairs(list) do
		if isNight or not f.night then
			x = x - w(f)
			if x < 0 then
				return f
			end
		end
	end
	return list[1]
end

function SpireFishing.fishKinds(floor)
	local n = 0
	for _, f in ipairs(SpireFishing.tables[floor] or {}) do
		if not f.treasure and not f.junk then
			n = n + 1
		end
	end
	return n
end

function SpireFishing.titleFor(kinds)
	local t = nil
	for _, row in ipairs(SpireFishing.TITLES) do
		if kinds >= row[1] then
			t = row[2]
		end
	end
	return t
end

function SpireFishing.log(player)
	return player:kv():scoped("spirebound-fishing")
end

-- PL6 (Jay approved the pictures, 2026-12-24): Floor 1's six fish stand on items of their own, so each shows its own
-- picture and name and Tibia's fish keep theirs. own item -> the Tibia fish it was until then: it eats the same (the
-- build gives it that fish's food line), and cooks, counts and stocks a pond as that fish. A fish bought at the inn
-- or caught before this is still Tibia's fish and still cooks.
SpireFishing.OWN = { [3597] = 3578, [3732] = 7159, [3594] = 3579, [3731] = 3581, [6574] = 7158, [7373] = 3580,
	-- Floor 2's seven (Jay approved the pictures, 2026-12-24): trout, loach, char, minnow, silverjaw, grayling, hornback
	[7374] = 3578, [7375] = 7159, [7376] = 3579, [7377] = 3581, [6569] = 7158, [3598] = 3580, [8010] = 3580 }

-- Pure: the Tibia fish an item cooks as (itself when it is not one of our six)
function SpireFishing.plain(id)
	return SpireFishing.OWN[id] or id
end

-- how many of an ingredient a player holds, our own fish counted with the Tibia fish they cook as
function SpireFishing.count(player, id)
	local n = player:getItemCount(id)
	for own, plain in pairs(SpireFishing.OWN) do
		if plain == id then
			n = n + player:getItemCount(own)
		end
	end
	return n
end

-- take one of an ingredient: our own fish first, then Tibia's
function SpireFishing.take(player, id)
	for own, plain in pairs(SpireFishing.OWN) do
		if plain == id and player:getItemCount(own) > 0 then
			return player:removeItem(own, 1)
		end
	end
	return player:removeItem(id, 1)
end
