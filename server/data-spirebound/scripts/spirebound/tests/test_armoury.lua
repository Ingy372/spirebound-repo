-- AR1 the Armoury (docs/superpowers/specs/2026-12-09-armoury-weapons-and-gear-for-every-taste-design.md): every weapon
-- and armour piece has a kind, a level to wield and a source, and takes quality and tiers (weapons familiarity too).
local function spot()
	return WorldPoints.temple_hearthgate
end

local function wallet(counts, gold, level)
	local w = { counts = counts, gold = gold, taken = {}, paid = 0 }
	function w.count(id) return w.counts[id] or 0 end
	function w.remove(id, n) w.counts[id] = (w.counts[id] or 0) - n; w.taken[id] = (w.taken[id] or 0) + n; return true end
	function w.money() return w.gold end
	function w.pay(n) w.gold = w.gold - n; w.paid = w.paid + n; return true end
	function w.level() return level or 100 end
	return w
end

SpireTest.add("armoury: a plain Tibia sword is a tier 0, Average piece with a kind, a level and a source", function()
	local sword = Game.createItem(3264, 1, spot())
	local d, s = SpireGear.defOf(sword), SpireGear.state(sword)
	SpireTest.eq(d and d.id, "ar_3264", "known by its item id")
	SpireTest.eq(s.tier, 0, "tier 0")
	SpireTest.eq(s.quality, "average", "Average until something says otherwise (shop pieces are always Average)")
	SpireTest.eq(d.family .. "/" .. d.level .. "/" .. d.source, "sword/4/shop", "kind, level to wield and source")
	SpireTest.eq(SpireGear.kindText(d), "Sword (one-handed) for a Vanguard, level 4. Sold by Weaponsmith Garrick.", "the ladder's words")
	SpireTest.eq(SpireGear.power(s), 1, "shop steel adds no power at tier 0 (as before the Armoury)")
	sword:remove()
end)

SpireTest.add("armoury: the Weaponsmith's upgrade tiers an ordinary sword and writes its record on it", function()
	local sword = Game.createItem(3264, 1, spot())
	local rough = SpireGearData.tokens[1].rough
	local w = wallet({ [rough] = 3 }, 1000, 10)
	local ok, text = SpireGear.upgradeWith(sword, w)
	SpireTest.eq(ok, true, "upgraded: " .. tostring(text))
	local s = SpireGear.state(sword)
	SpireTest.eq(s.tier, 1, "tier 1")
	SpireTest.eq(sword:getCustomAttribute("sb_gear"), "ar_3264", "marked like any other piece")
	SpireTest.eq(sword:getName(), "Average sword", "its quality word in front (Tibia's name kept)")
	SpireTest.eq(sword:getAttribute(ITEM_ATTRIBUTE_ATTACK), SpireGearData.armoury[3264].attack + 1, "+1 attack for the tier")
	SpireTest.eq(math.abs(SpireGear.power(s) - (1 + SpireGearData.floor[1].step)) < 0.0001, true, "and the tier's power")
	SpireTest.eq(w.paid, SpireGearData.TIER_COST[1].gold, "paid tier 1's gold")
	SpireTest.eq(w.taken[rough], 3, "and three rough shards")
	SpireTest.eq((sword:getAttribute(ITEM_ATTRIBUTE_DESCRIPTION) or ""):find("Tier 1/5", 1, true) ~= nil, true, "the look text shows the tier")
	sword:remove()
end)

SpireTest.add("armoury: a piece's own level to wield and its tier's level both count", function()
	local jagged = Game.createItem(7774, 1, spot())
	SpireTest.eq(select(2, SpireGear.canWield(jagged, 19)), 20, "a jagged sword needs level 20")
	SpireTest.eq(SpireGear.canWield(jagged, 20), true, "level 20 may wield it")
	local sabre = Game.createItem(3273, 1, spot())
	SpireGear.setState(sabre, { tier = 3 })
	SpireTest.eq(select(2, SpireGear.canWield(sabre, 12)), SpireGearData.TIER_LEVEL[1][3], "a tier 3 sabre needs tier 3's level")
	local ok, msg = SpireGear.upgradeCheck(jagged, wallet({ [SpireGearData.tokens[1].rough] = 3 }, 1000, 15))
	SpireTest.eq(ok, false, "no tier for a piece its owner cannot wield yet: " .. tostring(msg))
	jagged:remove()
	sabre:remove()
end)

SpireTest.add("armoury: found rungs carry the power the generator gave them; two-handed weapons gain more per tier", function()
	local spike = Game.createItem(3271, 1, spot())
	local s = SpireGear.state(spike)
	SpireTest.eq(math.abs(SpireGear.power(s) - (1 + SpireGearData.armoury[3271].pbase)) < 0.0001, true, "spike sword's power")
	SpireTest.eq(SpireGearData.armoury[3271].pbase > SpireGearData.floor[1].base, true, "above the quest weapon's")
	local two = Game.createItem(3265, 1, spot())
	SpireGear.setState(two, { tier = 4 })
	SpireTest.eq(two:getAttribute(ITEM_ATTRIBUTE_ATTACK), SpireGearData.armoury[3265].attack + 5, "four tiers on a two-handed sword: +5 attack")
	spike:remove()
	two:remove()
end)

SpireTest.add("armoury: armour, shields and spellbooks take tiers and quality", function()
	local helmet = Game.createItem(3351, 1, spot())
	SpireGear.setState(helmet, { tier = 2 })
	SpireTest.eq(helmet:getAttribute(ITEM_ATTRIBUTE_ARMOR), ItemType(3351):getArmor() + 2 * SpireGearData.floor[1].armorStep, "a steel helmet at tier 2")
	local shield = Game.createItem(3410, 1, spot())
	SpireGear.setState(shield, { tier = 3, quality = "fine" })
	SpireTest.eq(shield:getAttribute(ITEM_ATTRIBUTE_DEFENSE), math.floor((ItemType(3410):getDefense() + 3) * 1.05 + 0.5), "a Fine plate shield at tier 3")
	SpireTest.eq(shield:getName(), "Fine plate shield", "with its quality word")
	helmet:remove()
	shield:remove()
end)

SpireTest.add("armoury: only the quest weapon reforges; common steel is never broken down for shards", function()
	local sword = Game.createItem(3264, 1, spot())
	local new, text = SpireGear.reforgeWith(sword, "axe", wallet({}, 5000), nil)
	SpireTest.eq(new, nil, "a shop sword is not reforged into the quest axe: " .. tostring(text))
	SpireTest.eq(SpireGear.salvageCheck(sword), false, "nor salvaged")
	local jagged = Game.createItem(7774, 1, spot())
	SpireTest.eq(SpireGear.salvageCheck(jagged), true, "an uncommon rung can be")
	sword:remove()
	jagged:remove()
end)

SpireTest.add("armoury: a keepsake another system named is not taken for a plain piece", function()
	local named = Game.createItem(3264, 1, spot())
	named:setAttribute(ITEM_ATTRIBUTE_NAME, "Grandfather's Sword")
	SpireTest.eq(SpireGear.defOf(named), nil, "left alone")
	named:remove()
end)

SpireTest.add("armoury: the market takes a plain piece but not a tiered one", function()
	local plain = Game.createItem(3264, 1, spot())
	SpireTest.eq(SpireMarket.ours(plain), false, "a plain sword can be listed (WA2)")
	SpireGear.setState(plain, { famPoints = 10 })
	SpireTest.eq(SpireMarket.ours(plain), false, "familiarity alone is no reason to keep it off")
	SpireGear.setState(plain, { tier = 1 })
	SpireTest.eq(SpireMarket.ours(plain), true, "a tier would be lost on the market")
	plain:remove()
end)

SpireTest.add("armoury: a wand's own shots are scaled to the starter wand, its spells are not", function()
	local decay = Game.createItem(3072, 1, spot())
	local s = SpireGear.state(decay)
	SpireTest.eq(s.scale ~= nil and s.scale < 1, true, "wand of decay hits harder than the starter wand, so it carries a scale")
	local v = SpireStyle.view(1, 0, nil, nil)
	local shot = SpireProgress.dealtPure(100, s, v, { distance = 3, wand = true }, 0)
	local spell = SpireProgress.dealtPure(100, s, v, { distance = 3, wand = false }, 0)
	SpireTest.eq(shot, math.floor(100 * SpireGear.power(s) * s.scale + 0.5), "a shot")
	SpireTest.eq(spell, math.floor(100 * SpireGear.power(s) + 0.5), "a spell gets the wand's full power")
	decay:remove()
end)

SpireTest.add("armoury: used-up pieces and our own unfinished ones are on the ladder, not tiered", function()
	local seen = {}
	for _, l in ipairs(SpireGearData.ladder) do
		seen[l.name] = l
	end
	SpireTest.eq(seen["royal spear"] and seen["royal spear"].usedUp, true, "a royal spear is used up")
	SpireTest.eq(SpireGearData.armoury[7378], nil, "so it takes no tiers")
	SpireTest.eq(seen["ashwood longbow"] and seen["ashwood longbow"].item, nil, "our own bow waits for its picture (AR5)")
end)

-- AR2: the ladders in the world
SpireTest.add("armoury: found ladder pieces are Poor or Average, and Fine a quarter of the time from elites", function()
	SpireTest.eq(SpireGear.ladderQuality(false, 0.1), "poor", "a ground monster: Poor below the Poor share")
	SpireTest.eq(SpireGear.ladderQuality(false, 0.9), "average", "or Average")
	SpireTest.eq(SpireGear.ladderQuality(false, 0.0), "poor", "never Fine from a ground monster")
	SpireTest.eq(SpireGear.ladderQuality(true, 0.1), "fine", "an elite: Fine below the Fine share")
	SpireTest.eq(SpireGear.ladderQuality(true, 0.99), "average", "or Average above it")
end)

SpireTest.add("armoury: each ground's monsters carry the ladder pieces of its level (the real loot tables)", function()
	local function drops(name, iid)
		local mt = MonsterType(name)
		for _, l in ipairs(mt and mt:getLoot() or {}) do
			if l.itemId == iid then
				return true
			end
		end
		return false
	end
	SpireTest.eq(drops("Bristle Boar", 3300), true, "Bristle Boars carry the katana (level 8)")
	SpireTest.eq(drops("Meadow Wolf", 7438), true, "Meadow Wolves the elvish bow (level 13)")
	SpireTest.eq(drops("Reed Snapper", 3075), true, "Reed Snappers the wand of dragonbreath (level 13)")
	SpireTest.eq(drops("Meadow Wolf", 3070), true, "and the moonlight rod")
	SpireTest.eq(drops("The Paymaster", 3271), true, "an elite carries a rare rung: the spike sword")
	SpireTest.eq(drops("Road Bandit", 3091), true, "bandits carry used-up rings")
end)

SpireTest.add("armoury: an untouched piece's look says its kind, class, level and where it comes from", function()
	local look = ItemType(3300):getDescription()
	SpireTest.eq(look:find("level 8", 1, true) ~= nil and look:find("Bristle Boars", 1, true) ~= nil, true, "katana: " .. look)
	SpireTest.eq(look:find(SpireGearData.armoury[3300].look, 1, true) ~= nil, true, "the same words the gear rules use")
	local bow = ItemType(3350):getDescription()
	SpireTest.eq(bow:find("Sold by", 1, true) ~= nil, true, "a shop piece names its sellers: " .. bow)
end)

-- AR4: Floor 2's ladders from the same generator
SpireTest.add("armoury: Floor 2's ladders are in the game, found on its monsters and sold in Highrest", function()
	local relic = SpireGearData.armoury[7383]
	SpireTest.eq(relic and relic.floor, 2, "the relic sword is a Floor 2 piece")
	SpireTest.eq(relic.level, 54, "for level 54")
	SpireTest.eq(SpireGearData.armoury[3295] and SpireGearData.armoury[3295].source, "shop", "the bright sword is sold")
	local function drops(monster, id)
		local mt = MonsterType(monster)
		for _, l in ipairs(mt and mt:getLoot() or {}) do
			if l.itemId == id then
				return true
			end
		end
		return false
	end
	SpireTest.eq(drops("Stonehide Bull", 7402), true, "a Stonehide Bull carries the dragon slayer")
	SpireTest.eq(drops("Hill Cutthroat", 8027), true, "a Hill Cutthroat carries the composite hornbow")
	SpireTest.eq(SpireGearData.ladderHard["Greymane"], true, "Greymane's drops can be Fine")
	SpireTest.eq(SpireGearData.armoury[7383].look:find("Dropped by", 1, true) ~= nil, true, "its look says where it drops")
end)
