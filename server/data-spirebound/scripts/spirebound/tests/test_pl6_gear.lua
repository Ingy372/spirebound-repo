-- PL6 (Jay approved both sheets, 2026-12-24): Floor 1's eight class weapons, four class armours and the Climber's shop
-- set stand on items of their own for their pictures. Each must equip as before, keep its numbers, be what the shop
-- and the reward tables hand out, and a piece already owned must move to the new item at login.
local OLD = { -- new item -> the Tibia item the piece stood on
	[25930] = 3264, [25935] = 3274, [25940] = 3286, [8026] = 3350, [8023] = 3349, [17110] = 3347, [16115] = 3074, [28716] = 3066,
	[3397] = 3359, [3398] = 3372, [8040] = 3361, [8039] = 3361,
	[25931] = 3264, [16164] = 3350, [27457] = 3074, [25700] = 3066, [3404] = 3359, [9014] = 3372, [7993] = 3361, [8038] = 3361,
}

local function pieces()
	local out = {}
	for _, w in ipairs(SpireGearData.weapons) do
		if w.floor == 1 and w.source == "main" then
			table.insert(out, { id = w.id, name = w.name, base = w.base, weapon = true })
		end
	end
	for _, a in ipairs(SpireGearData.armour) do
		if a.floor == 1 then
			table.insert(out, { id = a.id, name = a.name, base = a.base })
		end
	end
	for _, s in pairs(SpireGearData.shop) do
		table.insert(out, { id = s.weapon.id, name = s.weapon.name, base = s.weapon.base, weapon = true })
		table.insert(out, { id = s.armour.id, name = s.armour.name, base = s.armour.base })
	end
	return out
end

SpireTest.add("PL6 gear: each of the twenty pieces is on an item of its own, and no two share one", function()
	local list, seen = pieces(), {}
	SpireTest.eq(#list, 20, "eight class weapons, four class armours and the shop's eight")
	for _, p in ipairs(list) do
		SpireTest.eq(OLD[p.base] ~= nil, true, p.name .. " stands on one of the new items (" .. p.base .. ")")
		SpireTest.eq(seen[p.base], nil, p.name .. " shares its item with " .. tostring(seen[p.base]))
		seen[p.base] = p.name
	end
end)

for _, p in ipairs(pieces()) do
	SpireTest.add("PL6 gear: the " .. p.name .. " equips as before, keeps its numbers and is what the game hands out", function()
		local old = OLD[p.base]
		local a, b = ItemType(p.base), ItemType(old)
		SpireTest.eq(a:getId() ~= 0, true, "a real item")
		-- equips: the same slot, hands and kind of weapon
		SpireTest.eq(a:getSlotPosition(), b:getSlotPosition(), "it goes in the same slot, in as many hands")
		SpireTest.eq(a:getWeaponType(), b:getWeaponType(), "the same kind of weapon")
		SpireTest.eq(a:getAmmoType(), b:getAmmoType(), "it takes the same ammunition")
		-- its numbers
		SpireTest.eq(a:getAttack(), b:getAttack(), "the same attack")
		SpireTest.eq(a:getDefense(), b:getDefense(), "the same defence")
		SpireTest.eq(a:getArmor(), b:getArmor(), "the same armour")
		SpireTest.eq(a:getWeight(), b:getWeight(), "the same weight")
		SpireTest.eq(a:isStackable(), b:isStackable(), "it stacks (or not) as before")
		SpireTest.eq(a:getShootRange(), b:getShootRange(), "the same reach")
		-- what the game hands out: the shop, the captain and the quest all make a piece from its definition
		local d = SpireGear.def(p.id)
		SpireTest.eq(d and d.base, p.base, "its definition names the new item")
		local made = SpireGear.create(p.id)
		SpireTest.eq(made ~= nil and made:getId(), p.base, "a new one is made on the new item")
		SpireTest.eq(made:getCustomAttribute("sb_gear"), p.id, "and carries its mark")
		local madeName = made:getName()
		made:remove()
		-- one already owned: the old Tibia item with our mark moves to the new item and keeps what it was
		local bag = Game.createItem(2854, 1)
		local owned = bag:addItem(old, 1)
		owned:setCustomAttribute("sb_gear", p.id)
		owned:setAttribute(ITEM_ATTRIBUTE_NAME, madeName)
		if p.weapon and not d.shop then
			SpireGear.setState(owned, { tier = 3, awakened = false, famPoints = 0, quality = "fine" })
		end
		local nameBefore = owned:getName()
		SpireTest.eq(SpireOldCopies.fix(owned), true, "the owned one is moved")
		local now = bag:getItem(0)
		SpireTest.eq(now:getId(), p.base, "to the new item")
		SpireTest.eq(now:getCustomAttribute("sb_gear"), p.id, "with its mark")
		SpireTest.eq(now:getName(), nameBefore, "and its name")
		if p.weapon and not d.shop then
			local st = SpireGear.state(now)
			SpireTest.eq(st.tier, 3, "and its tier")
			SpireTest.eq(st.quality, "fine", "and its quality")
		end
		local plain = bag:addItem(old, 1)
		SpireTest.eq(SpireOldCopies.fix(plain), false, "an ordinary " .. b:getName() .. " is left alone")
		bag:remove()
	end)
end

SpireTest.add("PL6 gear: the shop sells the Climber's set on its own items", function()
	for voc, s in pairs(SpireGearData.shop) do
		SpireTest.eq(OLD[s.weapon.base] ~= nil and OLD[s.armour.base] ~= nil, true, "class " .. voc .. "'s set")
		SpireTest.eq(s.weapon.base ~= s.armour.base, true, "weapon and armour are two items")
	end
end)
