-- Gardens at home (roadmap HB6b; Jay, 2026-12-23, Q186: "yes. and to specify not every house has to have a garden.
-- that will add another layer of 'luxury' to some homes."). Option B: a few planters in the better houses grow a
-- cooking ingredient a day, and Spire Manor's pond gives one fish a day. Every number is Claude's call, Jay can veto:
-- which houses (PLANTERS, by tier), the seed's price and the growing time.
-- The commands are in scripts/spirebound/house_fixtures.lua (!garden, !pond fish).

SpireGarden = {
	-- planters by house tier (house_tiers.lua); a tier missing here has no garden
	PLANTERS = { grand_mansion = 2, estate_garden = 2, estate_town = 3, estate_grand = 4, manor = 4 },
	-- what grows: the Floor 1 cooking ingredients that come from plants and hives (tools/gen_depth.py INGREDIENTS).
	-- A seed costs more than anything it grows sells for (10 gold at most), so a garden feeds cooking, never a purse.
	CROPS = {
		{ key = "truffle", item = 3728, one = "truffle", many = "truffles" },
		{ key = "herb", item = 3738, one = "sling herb", many = "sling herbs" },
		{ key = "berry", item = 3588, one = "bramble berry", many = "bramble berries" },
		{ key = "honeycomb", item = 5902, one = "honeycomb", many = "honeycombs" },
	},
	SEED_GOLD = 15,
	GROW_SECONDS = 20 * 3600, -- planted in the evening, picked the next evening
	-- the pond's daily fish (Spire Manor only): the best cooking fish its owner has stocked
	POND_FISH = { { id = "silver_carp", item = 3579 }, { id = "river_perch", item = 7159 }, { id = "hearth_minnow", item = 3578 } },
}

function SpireGarden.planters(tier)
	return SpireGarden.PLANTERS[tier] or 0
end

function SpireGarden.crop(word)
	word = (word or ""):lower()
	for _, c in ipairs(SpireGarden.CROPS) do
		if word ~= "" and (c.key == word or c.one == word or c.many == word or c.one:find(word, 1, true) == 1) then
			return c
		end
	end
end

-- Pure: one planter's state. bed = { crop = key, at = planted time } or nil. Returns "empty", "growing" (+ seconds
-- left) or "ripe".
function SpireGarden.state(bed, now)
	if not bed or not bed.crop then
		return "empty"
	end
	local left = (bed.at or 0) + SpireGarden.GROW_SECONDS - now
	if left > 0 then
		return "growing", left
	end
	return "ripe"
end

-- Pure: the item of the best cooking fish stocked in the pond (!pond stock keys it by fishing id), or nil
function SpireGarden.pondFish(stocked)
	for _, f in ipairs(SpireGarden.POND_FISH) do
		if (stocked or {})[f.id] then
			return f.item
		end
	end
end

function SpireGarden.dayNumber(now)
	return math.floor(((now or os.time()) - 10 * 3600) / 86400) -- the day turns at the 10:00 server save
end
