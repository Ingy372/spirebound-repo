-- PL6 (2026-12-24): the papers, two keepsakes and Floor 1's six fish stand on items of their own for their pictures.
-- Nothing about how they play may change: each new item is its old item in everything but number, name and picture.
local FISH = { -- own item, the Tibia fish it was, its fishing id
	{ 3597, 3578, "hearth_minnow" }, { 3732, 7159, "river_perch" }, { 3594, 3579, "silver_carp" },
	{ 3731, 3581, "mudskipper" }, { 6574, 7158, "golden_trout" }, { 7373, 3580, "moonscale_eel" },
	-- Floor 2's seven (Jay approved the pictures, 2026-12-24)
	{ 7374, 3578, "f2_fish1", 2 }, { 7375, 7159, "f2_fish2", 2 }, { 7376, 3579, "f2_fish3", 2 }, { 7377, 3581, "f2_fish4", 2 },
	{ 6569, 7158, "f2_fish5", 2 }, { 3598, 3580, "f2_fish6", 2 }, { 8010, 3580, "f2_fish7", 2 },
}

-- a stand-in for a player's backpack: counts by item, as getItemCount and removeItem see it
local function bag(have)
	local b = { have = have }
	function b:getItemCount(id)
		return self.have[id] or 0
	end
	function b:removeItem(id, n)
		if (self.have[id] or 0) < n then
			return false
		end
		self.have[id] = self.have[id] - n
		return true
	end
	return b
end

local function foodLine(id)
	local f = io.open("data/scripts/actions/items/foods.lua", "r")
	if not f then
		return nil
	end
	local text = f:read("*a")
	f:close()
	return text:match("%[" .. id .. "%] = (%b{})")
end

for _, row in ipairs(FISH) do
	local own, plain, id = row[1], row[2], row[3]
	SpireTest.add("PL6 fish: the " .. id .. " on its own item eats, sells and cooks as the fish it was", function()
		local a, b = ItemType(own), ItemType(plain)
		local caught
		for _, r in ipairs(SpireFishing.tables[row[4] or 1]) do
			if r.id == id then
				caught = r
			end
		end
		SpireTest.eq(caught and caught.item, own, "fishing lands it on its own item")
		SpireTest.eq(a:getName(), (caught.name:lower()), "it carries its own name")
		SpireTest.eq(a:isStackable(), b:isStackable(), "it stacks as the old fish did")
		SpireTest.eq(a:isPickupable(), true, "it can be carried")
		SpireTest.eq(a:getWeight(), b:getWeight(), "it weighs the same")
		-- eats the same: the engine's food list gives it the old fish's line (tools/build_server.py)
		SpireTest.eq(foodLine(plain) ~= nil, true, "the old fish is a food")
		SpireTest.eq(foodLine(own), foodLine(plain), "it feeds the same and says the same")
		-- sells the same: no NPC buys any of the six fish, before or after (the inns only sell Tibia's fish, 3578, and
		-- still do); should one start to, it must name both numbers
		-- cooks the same: a recipe sees it as the old fish, counts it and takes it
		SpireTest.eq(SpireFishing.plain(own), plain, "it is the old fish to a recipe")
		SpireTest.eq(SpireCooking.recipeKey({ own }), SpireCooking.recipeKey({ plain }), "the same recipe key")
		SpireTest.eq(SpireCooking.isIngredient(own), SpireCooking.isIngredient(plain), "an ingredient exactly when the old fish is")
		local d = SpireCooking.byRecipe[SpireCooking.recipeKey({ plain })]
		SpireTest.eq(SpireCooking.byRecipe[SpireCooking.recipeKey({ own })], d, "it finds the same dish (or none) alone")
		local b1 = bag({ [own] = 1, [plain] = 1 })
		SpireTest.eq(SpireFishing.count(b1, plain), 2, "one of ours and one of Tibia's are two of the ingredient")
		SpireTest.eq(SpireFishing.take(b1, plain), true, "one is taken")
		SpireTest.eq(b1.have[own], 0, "ours goes into the pot first")
		SpireTest.eq(SpireFishing.take(b1, plain), true, "then Tibia's")
		SpireTest.eq(SpireFishing.take(b1, plain), false, "and then there is none")
	end)
end

SpireTest.add("PL6 fish: Tibia's own fish and the higher floors' fish are untouched", function()
	for _, row in ipairs(FISH) do
		SpireTest.eq(SpireFishing.plain(row[2]), row[2], "Tibia's " .. row[2] .. " is itself")
		SpireTest.eq(SpireFishing.OWN[row[2]], nil, "and no fish of ours")
	end
	for floor, rows in pairs(SpireFishing.tables) do
		if floor > 2 then
			for _, r in ipairs(rows) do
				SpireTest.eq(SpireFishing.OWN[r.item], nil, "floor " .. floor .. "'s " .. r.id .. " is not on a Floor 1 or 2 fish's item")
			end
		end
	end
end)

SpireTest.add("PL6 papers: each paper and keepsake stands on its own item and plays as the old one", function()
	local moved = { [641] = 2815, [637] = 2818, [2837] = 2821, [638] = 2815, [4050] = 3468 }
	for own, old in pairs(moved) do
		local a, b = ItemType(own), ItemType(old)
		SpireTest.eq(a:isPickupable(), b:isPickupable(), own .. " can be carried as " .. old .. " could")
		SpireTest.eq(a:getWeight(), b:getWeight(), own .. " weighs the same")
		SpireTest.eq(a:isStackable(), b:isStackable(), own .. " stacks the same")
	end
	local papers = { [641] = true, [637] = true, [2837] = true }
	for _, list in ipairs({ SpireFirstClimb.RECORDS or {}, SpireHighrest.RECORDS or {} }) do
		for _, r in ipairs(list) do
			SpireTest.eq(papers[r.item] == true, true, r.id .. " is on one of the three paper items")
		end
	end
	SpireTest.eq(SpireFirstClimb.record("letter").item, 637, "Vane's letter is a letter")
	SpireTest.eq(SpireFirstClimb.record("watchlog").item, 2837, "the watch log is a log book")
	SpireTest.eq(SpireFirstClimb.record("page1").item, 641, "a page of the record is a page")
	local keep = {}
	for _, k in ipairs(SpireRewardData.keepsakes) do
		keep[k.id] = k.item
	end
	SpireTest.eq(keep.monument_rubbing, 638, "the Monument Rubbing has its own item")
	SpireTest.eq(keep.agnas_flour_scoop, 4050, "the Flour Scoop is off Tibia's spoon")
end)

SpireTest.add("PL6 papers: one handed out before moves to its own item and keeps its name and mark", function()
	local box = Game.createItem(2854, 1)
	local old = box:addItem(2815, 1)
	old:setAttribute(ITEM_ATTRIBUTE_NAME, "a page of Ione's record (day 40)")
	old:setActionId(1234)
	old:setCustomAttribute("sb_record", "page1")
	SpireTest.eq(SpireOldCopies.fix(old), true, "the old scroll is moved")
	local now = box:getItem(0)
	SpireTest.eq(now:getId(), 641, "to the record page's item")
	SpireTest.eq(now:getName(), "a page of Ione's record (day 40)", "it keeps its name")
	SpireTest.eq(now:getCustomAttribute("sb_record"), "page1", "and its mark, so it still reads")
	SpireTest.eq(now:getActionId(), 1234, "and its action")
	local plain = box:addItem(2815, 1)
	SpireTest.eq(SpireOldCopies.fix(plain), false, "an ordinary scroll is left alone")
	box:remove()
end)

SpireTest.add("PL6 fish: Floor 2's waters give seven fish on seven items of their own, and its recipes still cook them", function()
	local seen, n = {}, 0
	for _, r in ipairs(SpireFishing.tables[2]) do
		if r.id:match("^f2_fish") then
			n = n + 1
			SpireTest.eq(SpireFishing.OWN[r.item] ~= nil, true, r.name .. " is on an item of its own")
			SpireTest.eq(seen[r.item], nil, r.name .. " shares its item with " .. tostring(seen[r.item]))
			seen[r.item] = r.name
			for _, f1 in ipairs(SpireFishing.tables[1]) do
				SpireTest.eq(f1.item ~= r.item, true, r.name .. " is not on " .. f1.name .. "'s item")
			end
		end
	end
	SpireTest.eq(n, 7, "seven fish")
	-- every fish a recipe of any floor asks for can still be met from Floor 2's catch where it could before
	local cooksAs = {}
	for own in pairs(seen) do
		cooksAs[SpireFishing.plain(own)] = true
	end
	for _, plain in ipairs({ 3578, 7159, 3579, 3581, 7158, 3580 }) do
		SpireTest.eq(cooksAs[plain], true, "a Floor 2 fish still cooks as " .. ItemType(plain):getName())
	end
end)
