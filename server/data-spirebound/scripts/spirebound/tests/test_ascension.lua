-- WA6 Ascension (scripts/spirebound/ascension.lua): every requirement and every reward, with a GM-spawned stand-in boss
-- and stand-in holders carrying real weapons. The real characters' version is tools/loadtest.py review --only WA6.
local A = SpireAscension

local function weapon(guid, opts)
	opts = opts or {}
	local item = SpireGear.create(opts.id or "f1_vanguard_sword", "average")
	item:setCustomAttribute("sb_bond", guid)
	SpireGear.setState(item, { tier = opts.tier or 5, awakened = opts.awakened ~= false,
		famPoints = A.pointsFor(opts.fam or 10, 1) })
	return item
end

local function holder(tag, item)
	local guid = 0x7FFD0000 + #tag
	local p = { name = "Ascension Tester " .. tag, msgs = {}, hand = item, guid = guid }
	local store = { scoped = function(_, name) return kv.scoped("spiretest-ascension-" .. tag .. "-" .. name) end }
	function p:getName() return self.name end
	function p:getGuid() return self.guid end
	function p:kv() return store end
	function p:getSlotItem(slot) return slot == CONST_SLOT_LEFT and self.hand or nil end
	function p:sendTextMessage(_, text) table.insert(self.msgs, text) end
	store:scoped("spirebound-titles"):remove(A.TITLE)
	return p
end

SpireTest.add("WA6 ascension: each of the four requirements is checked (pure)", function()
	local guid = 4242
	local item = weapon(guid)
	local s = SpireGear.state(item)
	SpireTest.eq((A.check(s, 2, guid, 0.5, true)), true, "an awakened Floor 1 weapon at familiarity 10, bonded, 50% of the damage")
	SpireTest.eq(select(2, A.check(s, 3, guid, 0.5, true)), "not a weapon of the floor below", "rule 1: only at the next floor's boss")
	SpireTest.eq(select(2, A.check(s, 1, guid, 0.5, true)), "not a weapon of the floor below", "rule 1: not at its own floor's boss")
	local sleepy = SpireGear.state(weapon(guid, { awakened = false }))
	SpireTest.eq(select(2, A.check(sleepy, 2, guid, 0.5, true)), "not awakened", "rule 2: awakened")
	local young = SpireGear.state(weapon(guid, { fam = 9 }))
	SpireTest.eq(select(2, A.check(young, 2, guid, 0.5, true)), "familiarity below 10", "rule 3: familiarity 10")
	SpireTest.eq(select(2, A.check(s, 2, guid + 1, 0.5, true)), "not bonded to its holder", "rule 3: bonded to the holder")
	SpireTest.eq(select(2, A.check(s, 2, guid, 0.5, false)), "not on the credit list", "rule 4: on the credit list")
	SpireTest.eq(select(2, A.check(s, 2, guid, 0.09, true)), "less than 10% of the boss's damage", "rule 4: 10% of the damage")
	SpireTest.eq((A.check(s, 2, guid, 0.10, true)), true, "exactly 10% is enough")
	item:remove()
end)

SpireTest.add("WA6 ascension: damage shares come from the engine's damage map", function()
	local names = { [11] = "Aldra", [12] = "Bram", [13] = "Aldra" } -- 13: Aldra's summon
	local sh = A.shares({ [11] = { total = 600 }, [12] = { total = 300 }, [13] = { total = 100 }, [99] = { total = 0 } },
		function(cid) return names[cid] end)
	SpireTest.eq(math.floor(sh.Aldra * 100 + 0.5), 70, "Aldra and her summon: 70%")
	SpireTest.eq(math.floor(sh.Bram * 100 + 0.5), 30, "Bram: 30%")
end)

SpireTest.add("WA6 ascension: a stand-in Floor 2 boss's kill ascends the qualifying weapon and gives every reward", function()
	local spot = WorldPoints.temple_hearthgate
	local boss = Game.createMonster("Pen Rat", Position(spot.x + 3, spot.y + 3, spot.z), true, true)
	SpireTest.eq(boss ~= nil, true, "the GM stand-in boss is spawned")
	A.standIn(boss, 2)
	SpireTest.eq(A.standIns[boss:getId()], 2, "counted as the Floor 2 boss")
	local before = SpireGear.power(SpireGear.state(weapon(1)))
	local hero = holder("hero", nil)
	hero.hand = weapon(hero:getGuid())
	local rider = holder("rider", nil) -- on the credit list with 5% of the damage: carried, not ascended
	rider.hand = weapon(rider:getGuid())
	local find = function(n) return (n == hero.name and hero) or (n == rider.name and rider) or nil end
	local saved = A.LIVE
	local out = A.onBossKill(boss:getName(), A.standIns[boss:getId()], { hero.name, rider.name }, { [hero.name] = 0.95, [rider.name] = 0.05 }, find)
	A.LIVE = saved
	A.standIns[boss:getId()] = nil
	boss:remove()
	SpireTest.eq(out[hero.name] ~= nil, true, "the holder with 95% of the damage ascends")
	SpireTest.eq(out[rider.name], nil, "the one with 5% does not")
	local s = SpireGear.state(hero.hand)
	SpireTest.eq(hero.hand:getName(), "Fine Stairlord's Edge, Ascended", "reward 1: the new name (and its Fine quality)")
	local desc = hero.hand:getAttribute(ITEM_ATTRIBUTE_DESCRIPTION)
	SpireTest.eq(desc:find("Ascended by " .. hero.name .. " at the Floor 2 boss, Season", 1, true) ~= nil, true, "reward 2: the holder's name carved in it")
	SpireTest.eq(desc:find("hits come 5% sooner", 1, true) ~= nil, true, "reward 3: the faster hits, in its description")
	local top3 = (1 + SpireGearData.ascend[1].base + 5 * SpireGearData.ascend[1].step + SpireGearData.ascend[1].awaken) * (1 + SpireGearData.FAM_BONUS * 10)
	SpireTest.eq(math.abs(SpireGear.power(s) - top3 * SpireGearData.QUALITY.fine * (1 + SpireGearData.ASCEND_SPEED)) < 1e-6, true,
		"as strong as a Fine Floor 3 weapon, with the faster hits: " .. string.format("%.3f (was %.3f)", SpireGear.power(s), before))
	SpireTest.eq(SpireGear.power(s) < top3 * SpireGearData.QUALITY.masterwork, true, "below a Masterwork Floor 3 weapon")
	SpireTest.eq(hero:kv():scoped("spirebound-titles"):get(A.TITLE) ~= nil, true, "reward 5: the title Unbroken")
	SpireTest.eq(rider:kv():scoped("spirebound-titles"):get(A.TITLE), nil, "not for the passenger")
	local list = kv.scoped(A.KV):get("list") or {}
	SpireTest.eq(list[#list] and list[#list].name, hero.name, "the ascension is on record for the Discoveries page and the website")
	local page = table.concat(SpireDiscoveries.ascensionLines(SpireDiscoveries.ascensions()), "\n")
	SpireTest.eq(page:find(hero.name .. ": Stairlord's Edge, at the Floor 2 boss", 1, true) ~= nil, true, "WA8: it shows at the foot of the Discoveries page")
	SpireTest.eq(select(2, A.check(s, 2, hero:getGuid(), 1, true)), "already ascended", "once per weapon")
	-- a trade keeps the carving (familiarity starts again with the new owner, as for any weapon)
	SpireGear.setState(hero.hand, { famPoints = 0 })
	SpireTest.eq(hero.hand:getAttribute(ITEM_ATTRIBUTE_DESCRIPTION):find("Ascended by " .. hero.name, 1, true) ~= nil, true, "the carving stays")
	hero.hand:remove()
	rider.hand:remove()
	local l = kv.scoped(A.KV):get("list") or {}
	table.remove(l)
	kv.scoped(A.KV):set("list", l)
end)

SpireTest.add("WA9 ascension: the weapon becomes its ascended item (its own picture), plays the same and keeps every mark", function()
	for _, w in ipairs(SpireGearData.weapons) do
		if w.floor == 1 then
			SpireTest.eq(w.ascendedItem ~= nil, true, w.id .. " has an ascended item")
			local a, b = ItemType(w.ascendedItem), ItemType(w.base)
			SpireTest.eq(a:getId() ~= 0 and w.ascendedItem ~= w.base, true, w.id .. ": a real item of its own")
			SpireTest.eq(a:getAttack(), b:getAttack(), w.id .. ": same attack")
			SpireTest.eq(a:getDefense(), b:getDefense(), w.id .. ": same defence")
			SpireTest.eq(a:getWeight(), b:getWeight(), w.id .. ": same weight")
			SpireTest.eq(a:getWeaponType(), b:getWeaponType(), w.id .. ": same kind of weapon")
			SpireTest.eq(a:isStackable(), b:isStackable(), w.id .. ": stacks (or not) as before")
		end
	end
	local bag = Game.createItem(2854, 1) -- in a bag, as a real one sits somewhere: the engine moves only such an item
	local hero = holder("starmetal", nil)
	local item = bag:addItem(SpireGear.def("f1_vanguard_sword").base, 1)
	item:setCustomAttribute("sb_gear", "f1_vanguard_sword")
	item:setCustomAttribute("sb_bond", hero:getGuid())
	SpireGear.setState(item, { tier = 5, awakened = true, famPoints = A.pointsFor(10, 1), quality = "average" })
	A.ascend(item, hero, 2, "the Crowned Aurochs")
	item = bag:getItem(0)
	SpireTest.eq(item:getId(), SpireGear.def("f1_vanguard_sword").ascendedItem, "it is the ascended item now")
	SpireTest.eq(item:getName(), "Fine Stairlord's Edge, Ascended", "with its ascended name")
	local s = SpireGear.state(item)
	SpireTest.eq(s.ascended and s.awakened and s.tier == 5, true, "still tier 5, awakened and ascended")
	SpireTest.eq(tonumber(item:getCustomAttribute("sb_bond")), hero:getGuid(), "still bonded to its holder")
	SpireTest.eq(SpireOldCopies.fix(item), false, "old copies leaves it where it is")
	local plain = bag:addItem(SpireGear.def("f1_vanguard_sword").base, 1)
	plain:setCustomAttribute("sb_gear", "f1_vanguard_sword")
	SpireTest.eq(SpireOldCopies.fix(plain), false, "a weapon that has not ascended keeps its own item")
	local l = kv.scoped(A.KV):get("list") or {}
	table.remove(l)
	kv.scoped(A.KV):set("list", l)
	bag:remove()
end)

SpireTest.add("WA9 ascension: every Floor 1 class weapon ascends onto its own item, which carries its ascended name", function()
	local hero = holder("starmetal-all", nil)
	local seen, n = {}, 0
	for _, w in ipairs(SpireGearData.weapons) do
		if w.ascendedItem then
			n = n + 1
			SpireTest.eq(seen[w.ascendedItem], nil, w.id .. " shares its ascended item with " .. tostring(seen[w.ascendedItem]))
			seen[w.ascendedItem] = w.id
			SpireTest.eq(ItemType(w.ascendedItem):getName(), w.awakenedName .. ", Ascended", w.id .. ": every copy of its ascended item has its name")
			local bag = Game.createItem(2854, 1)
			local item = bag:addItem(w.base, 1)
			item:setCustomAttribute("sb_gear", w.id)
			item:setCustomAttribute("sb_bond", hero:getGuid())
			SpireGear.setState(item, { tier = 5, awakened = true, famPoints = A.pointsFor(10, w.floor), quality = "average" })
			A.ascend(item, hero, w.floor + 1, "a test boss")
			item = bag:getItem(0)
			SpireTest.eq(item:getId(), w.ascendedItem, w.id .. ": it is on its ascended item")
			SpireTest.eq(item:getCustomAttribute("sb_gear"), w.id, w.id .. ": still the same weapon")
			SpireTest.eq(item:getName():find(w.awakenedName .. ", Ascended", 1, true) ~= nil, true, w.id .. ": named " .. item:getName())
			SpireTest.eq(SpireGear.state(item).ascended and SpireGear.state(item).tier == 5, true, w.id .. ": ascended, still tier 5")
			local l = kv.scoped(A.KV):get("list") or {}
			table.remove(l)
			kv.scoped(A.KV):set("list", l)
			bag:remove()
		end
	end
	SpireTest.eq(n >= 8, true, n .. " weapons have an ascended item")
end)

SpireTest.add("WA6 ascension: the live switch is off until the real Floor 2 boss", function()
	SpireTest.eq(A.LIVE, false, "off")
	local spot = WorldPoints.temple_hearthgate
	local m = Game.createMonster("Pen Rat", Position(spot.x + 3, spot.y + 4, spot.z), true, true)
	local n = 0
	for _ in pairs(A.onBossDeath(m, 2, { "Nobody" })) do
		n = n + 1
	end
	SpireTest.eq(n, 0, "a boss death ascends nothing while the switch is off")
	m:remove()
end)

SpireTest.add("WA6 ascension: laid to rest, a trophy, and the weapon in hand gains 2 familiarity levels", function()
	local p = holder("rest", nil)
	local asc = weapon(p:getGuid())
	asc:setCustomAttribute(SpireGear.A_ASC, 2)
	SpireGear.setState(asc, { quality = "fine" })
	local cur = SpireGear.create("f1_vanguard_axe", "average")
	SpireGear.setState(cur, { famPoints = A.pointsFor(3, 1) })
	p.hand = cur
	local ok, text = A.layToRest(p, asc, cur)
	SpireTest.eq(ok, true, "laid to rest: " .. tostring(text))
	SpireTest.eq(SpireGear.state(asc).rested, true, "the ascended weapon is a trophy now")
	SpireTest.eq((SpireGear.canWield(asc, 500)), false, "and can't be wielded again")
	SpireTest.eq(SpireGear.state(cur).fam, 5, "the weapon in hand went from familiarity 3 to 5")
	SpireTest.eq((A.layToRest(p, nil, cur)), false, "nothing left to lay to rest")
	asc:remove()
	cur:remove()
end)

SpireTest.add("WA8 ascensions on show: the Discoveries page lists the newest five, and says when there are none", function()
	SpireTest.eq(SpireDiscoveries.ascensionLines({})[1], "Ascended weapons: none yet.", "none yet")
	local list = {}
	for i = 1, 7 do
		table.insert(list, { name = "Climber " .. i, weapon = "Stairlord's Edge", floor = 2, boss = "the Crowned Aurochs", season = 1, at = 1800000000 + i })
	end
	table.insert(list, { name = 5 }) -- a broken record is skipped
	local l = SpireDiscoveries.ascensionLines(list)
	SpireTest.eq(l[1], "Ascended weapons: 7 in the ledger.", "the count")
	SpireTest.eq(l[2]:find("Climber 7: Stairlord's Edge, at the Floor 2 boss (the Crowned Aurochs), Season 1", 1, true) ~= nil, true, "newest first: " .. l[2])
	SpireTest.eq(#l, 7, "five rows and the 'more' line")
	SpireTest.eq(l[7], "  ...and 2 more, all on the website's Hall of Fame.", "the rest point to the website")
end)
