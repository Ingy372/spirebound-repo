-- QA5 weapon qualities (docs/superpowers/specs/2026-12-06-weapon-qualities-design.md): one word and one number on
-- class weapons only, stored beside the tier; refine and salvage at the Weaponsmith; the drop tables' rules.
local function bag()
	return Game.createItem(2853, 1, WorldPoints.temple_hearthgate)
end
local function wallet(counts, gold)
	local w = { counts = counts, gold = gold, taken = {}, paid = 0 }
	function w.count(id) return w.counts[id] or 0 end
	function w.remove(id, n) w.counts[id] = (w.counts[id] or 0) - n; w.taken[id] = (w.taken[id] or 0) + n; return true end
	function w.money() return w.gold end
	function w.pay(n) w.gold = w.gold - n; w.paid = w.paid + n; return true end
	return w
end
local T1 = SpireGearData.tokens[1]

SpireTest.add("quality: one multiplier on the power number, Average as today", function()
	local base = { floor = 1, tier = 3, fam = 4 }
	local avg = SpireGear.power(base)
	for q, m in pairs(SpireGearData.QUALITY) do
		local s = { floor = 1, tier = 3, fam = 4, quality = q }
		SpireTest.eq(math.abs(SpireGear.power(s) - avg * m) < 1e-9, true, q .. " multiplies by " .. m)
	end
	SpireTest.eq(SpireGear.power({ floor = 1, tier = 3, fam = 4, quality = "average" }), avg, "Average is the weapon as it was")
	SpireTest.eq(SpireGear.power({ floor = 1, tier = 5, fam = 0, quality = "average" }) > SpireGear.power({ floor = 1, tier = 2, fam = 0, quality = "masterwork" }),
		true, "an Average tier 5 beats a Masterwork tier 2")
end)

SpireTest.add("quality: stored on the weapon, in the name and look text; old weapons count as Average", function()
	local b = bag()
	local old = SpireGear.make(b, "f1_vanguard_sword")
	old:removeCustomAttribute(SpireGear.A_QUAL) -- a weapon made before qualities
	SpireTest.eq(SpireGear.state(old).quality, "average", "no attribute: Average")
	SpireGear.setState(old, {})
	SpireTest.eq(old:getName(), "Average Hearthguard Sword", "Average shows its word too (Jay, 2026-12-06)")
	local fine = SpireGear.make(b, "f1_vanguard_sword", "fine")
	SpireGear.setState(fine, { tier = 3 })
	SpireTest.eq(fine:getName(), "Fine Hearthguard Sword", "Fine in front of the name")
	SpireTest.eq(SpireGear.state(fine).quality, "fine", "Fine stored")
	SpireTest.eq(SpireGear.state(fine).tier, 3, "tier kept beside it")
	local desc = fine:getAttribute(ITEM_ATTRIBUTE_DESCRIPTION)
	SpireTest.eq(desc:find("Fine quality", 1, true) ~= nil and desc:find("Tier 3/5", 1, true) ~= nil, true, "look text: " .. desc)
	local mw = SpireGear.make(b, "f1_ranger_bow", "masterwork")
	SpireGear.setState(mw, { awakened = true })
	SpireTest.eq(mw:getName(), "Masterwork Stair-Iron Longbow", "the awakened name keeps the quality in front")
	local axe = SpireGear.make(b, "f1_vanguard_axe", "fine")
	SpireTest.eq(SpireGear.articleFor(axe:getName()), "a", "a Fine Hearthguard Axe")
	SpireTest.eq(SpireGear.articleFor(SpireGear.make(b, "f1_vanguard_axe"):getName()), "an", "an Average Hearthguard Axe")
	SpireTest.eq(ITEM_ATTRIBUTE_ARTICLE ~= nil, true, "the engine has the article attribute")
	if ITEM_ATTRIBUTE_ARTICLE then
		SpireTest.eq(axe:getAttribute(ITEM_ATTRIBUTE_ARTICLE), "a", "the axe's article follows its new name")
	end
	SpireTest.eq(SpireGear.state(SpireGear.make(b, "f1_vanguard_armour")).quality, nil, "armour has no quality")
	SpireTest.eq(SpireGear.state(SpireGear.make(b, "shop_weapon_4")).quality, nil, "shop gear has no quality")
	b:remove()
end)

SpireTest.add("quality: a melee weapon's attack follows it, at least 1 apart", function()
	local d = SpireGear.def("f1_vanguard_axe")
	for tier = 0, SpireGearData.MAX_TIER do
		local last
		for _, q in ipairs(SpireGearData.QUALITY_ORDER) do
			local a = SpireGear.attackOf(d, tier, q)
			if last then
				SpireTest.eq(a - last >= 1, true, string.format("tier %d %s: %d after %d", tier, q, a, last))
			end
			last = a
		end
	end
	SpireTest.eq(SpireGear.attackOf(d, 0, "average"), d.attack, "Average keeps the attack")
end)

SpireTest.add("quality: refine goes Poor to Average to Fine, never fails, never to Masterwork", function()
	local b = bag()
	local item = SpireGear.make(b, "f1_mystic_rod", "poor")
	SpireGear.setState(item, { tier = 2, famPoints = 50 })
	local w = wallet({ [T1.rough] = 3, [T1.flawless] = 3 }, 99999)
	SpireTest.eq((SpireGear.refineWith(item, w)), true, "Poor to Average")
	SpireTest.eq(SpireGear.state(item).quality, "average", "now Average")
	SpireTest.eq(w.taken[T1.rough], 3, "three rough shards")
	SpireTest.eq(w.paid, SpireGearData.TIER_COST[2].gold, "the tier 2 fee")
	SpireTest.eq(SpireGear.state(item).tier, 2, "tier kept")
	SpireTest.eq(SpireGear.state(item).famPoints, 50, "familiarity kept")
	SpireTest.eq((SpireGear.refineWith(item, w)), true, "Average to Fine")
	SpireTest.eq(SpireGear.state(item).quality, "fine", "now Fine")
	SpireTest.eq(w.taken[T1.flawless], 3, "three flawless shards")
	local ok, msg = SpireGear.refineWith(item, wallet({ [T1.flawless] = 9 }, 99999))
	SpireTest.eq(ok, false, "Fine is as far as it goes")
	SpireTest.eq(msg:find("never made", 1, true) ~= nil, true, "and says Masterwork is never made: " .. msg)
	local poor = SpireGear.make(b, "f1_mystic_rod", "poor")
	ok, msg = SpireGear.refineWith(poor, wallet({}, 99999))
	SpireTest.eq(ok, false, "no shards, no refine")
	SpireTest.eq(msg:find("rough Hearth Shard", 1, true) ~= nil, true, "names the shard: " .. msg)
	b:remove()
end)

SpireTest.add("quality: salvage gives the shards for its quality", function()
	for q, want in pairs(SpireGearData.SALVAGE) do
		local b = bag()
		local item = SpireGear.make(b, "f1_arcanist_wand", q)
		local ok, plan = SpireGear.salvageCheck(item)
		SpireTest.eq(ok, true, q .. " can be salvaged")
		SpireTest.eq(plan.shard, T1[want.grade], q .. " gives " .. want.grade)
		SpireTest.eq(plan.count, want.count, q .. " count")
		b:remove()
	end
	local b = bag()
	SpireTest.eq((SpireGear.salvageCheck(SpireGear.make(b, "f1_vanguard_armour"))), false, "armour is not salvaged")
	b:remove()
end)

SpireTest.add("quality: drop rules (which monsters, which class, the limit on bad luck)", function()
	SpireTest.eq(SpireGear.ordinaryQuality("Field Rat", { chance = 0, quality = 0 }), nil, "no weapons from the starter grounds")
	SpireTest.eq(SpireGear.ordinaryQuality("Bristle Boar", { chance = 0, quality = 0 }), "poor", "an easy ground: Poor")
	SpireTest.eq(SpireGear.ordinaryQuality("Bristle Boar", { chance = 0, quality = 0.99 }), "average", "or Average")
	SpireTest.eq(SpireGear.ordinaryQuality("Ruin Sentinel", { chance = 0, quality = 0 }), "fine", "a harder ground can give Fine")
	SpireTest.eq(SpireGear.ordinaryQuality("Ruin Sentinel", { chance = 0.5, quality = 0 }), nil, "mostly nothing")
	SpireTest.eq(SpireGear.ordinaryQuality("Moonhowl", { chance = 0, quality = 0 }), nil, "elites roll for Masterwork instead")
	SpireTest.eq(SpireGear.dropClass(3, 0.1), 3, "half the time your own class")
	local seen = {}
	for i = 0, 99 do
		local c = SpireGear.dropClass(3, 0.5 + i / 200)
		SpireTest.eq(c ~= 3, true, "the other half another class")
		seen[c] = true
	end
	SpireTest.eq(seen[1] and seen[2] and seen[4] or false, true, "all three other classes")
	SpireTest.eq(SpireGear.isDangerous("Moonhowl", 20, false), true, "an elite counts at its level")
	SpireTest.eq(SpireGear.isDangerous("Moonhowl", SpireGearData.masterworkFrom["Moonhowl"] + SpireGearData.OVERLEVEL + 1, false), false, "not when farmed far above it")
	SpireTest.eq(SpireGear.isDangerous("Gate Hound", 200, false), true, "the bosses always count")
	SpireTest.eq(SpireGear.isDangerous("Meadow Wolf", 15, false), false, "ordinary monsters never do")
	SpireTest.eq(SpireGear.isDangerous("Meadow Wolf", 15, true), true, "a one-of-a-kind or hidden beast does")
	local cap = SpireGearData.MASTERWORK_CAP
	SpireTest.eq(SpireGear.masterworkChance(1) < 0.01, true, "rare at first")
	SpireTest.eq(SpireGear.masterworkChance(cap - 1) > SpireGear.masterworkChance(1), true, "it grows with the count")
	SpireTest.eq(SpireGear.masterworkChance(cap), 1, "certain at the cap")
	SpireTest.eq(SpireGear.namedQuality(0.99), "fine", "a rare named weapon is Fine")
	SpireTest.eq(SpireGear.namedQuality(0.0), "masterwork", "or Masterwork")
end)

SpireTest.add("quality: the Next upgrade line", function()
	SpireTest.eq(SpireUpgrade.qualityLine({ quality = "average" }):find("finer copy", 1, true) ~= nil, true, "Average: a finer copy")
	SpireTest.eq(SpireUpgrade.qualityLine({ quality = "fine" }):find("most dangerous", 1, true) ~= nil, true, "Fine: Masterwork's source")
	SpireTest.eq(SpireUpgrade.qualityLine({ shop = true }), nil, "nothing for shop gear")
end)

SpireTest.add("quality: the Arbiter's Masterwork tripwire", function()
	SpireTest.eq(#SpireArbiter.masterworkTrips(1, 1), 0, "one drop is fine")
	SpireTest.eq(SpireArbiter.masterworkTrips(SpireArbiter.TRIPWIRE.masterworkPerDay, 1)[1], "masterwork", "too many for one character")
	SpireTest.eq(SpireArbiter.masterworkTrips(1, SpireArbiter.TRIPWIRE.masterworkServerPerDay)[1], "masterwork_flood", "a flood on the server")
end)
