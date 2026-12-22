-- SP2: spell ranks and the mana shield's rules (lib/spirebound/spell_ranks.lua); real casts: loadtest review --only SP2.
local function rowNamed(name)
	for _, r in ipairs(SpireSpells.list) do
		if r.name == name then
			return r
		end
	end
end

SpireTest.add("spell ranks: a ranked spell reaches rank 2 and 3 by casts, others stay rank 1", function()
	local ward, plain = rowNamed("Mana Ward"), rowNamed("Kindle")
	SpireTest.eq(SpireRanks.rank(ward, 0), 1, "a new shield")
	SpireTest.eq(SpireRanks.rank(ward, SpireRanks.WARD_CASTS[1] - 1), 1, "one cast short of rank 2")
	SpireTest.eq(SpireRanks.rank(ward, SpireRanks.WARD_CASTS[1]), 2, "rank 2")
	SpireTest.eq(SpireRanks.rank(ward, SpireRanks.WARD_CASTS[2]), 3, "rank 3")
	SpireTest.eq(SpireRanks.rank(ward, 1000000), 3, "never past rank 3")
	SpireTest.eq(SpireRanks.rank(plain, 1000000), 1, "a spell without ranks stays rank 1")
	local left, need = SpireRanks.toNext(ward, 10)
	SpireTest.eq(left .. "/" .. need, (SpireRanks.WARD_CASTS[1] - 10) .. "/" .. SpireRanks.WARD_CASTS[1], "casts to the next rank")
	SpireTest.eq(SpireRanks.toNext(ward, SpireRanks.WARD_CASTS[2]), nil, "nothing after rank 3")
	SpireTest.eq(SpireRanks.toNext(plain, 0), nil, "nothing for a spell without ranks")
end)

SpireTest.add("spell ranks: the shield pays less mana per hit as it ranks up, and never nothing", function()
	SpireTest.eq(SpireRanks.wardCost(100, 1), 100, "rank 1: point for point")
	SpireTest.eq(SpireRanks.wardCost(100, 2), 90, "rank 2")
	SpireTest.eq(SpireRanks.wardCost(100, 3), 80, "rank 3")
	SpireTest.eq(SpireRanks.wardCost(1, 3), 1, "a hit of 1 still costs 1")
	SpireTest.eq(SpireRanks.wardCost(0, 3), 0, "nothing costs nothing")
	local paid, rest = SpireRanks.wardSplit(100, 500, 3)
	SpireTest.eq(paid .. "/" .. rest, "80/0", "enough mana: the shield takes it all")
	paid, rest = SpireRanks.wardSplit(100, 40, 3)
	SpireTest.eq(paid .. "/" .. rest, "40/50", "the last 40 mana covers 50 damage at rank 3; the rest reaches health")
	paid, rest = SpireRanks.wardSplit(100, 40, 1)
	SpireTest.eq(paid .. "/" .. rest, "40/60", "at rank 1 it covers 40")
	for rank = 2, 3 do
		SpireTest.eq(SpireRanks.WARD_COST[rank] < SpireRanks.WARD_COST[rank - 1] and SpireRanks.WARD_COST[rank] >= 0.75, true, "rank " .. rank .. " is cheaper, but never by more than a quarter")
	end
end)

SpireTest.add("spell ranks: the shield warns once when mana falls through a quarter", function()
	SpireTest.eq(SpireRanks.wardWarns(600, 450, 2000, nil, 100), true, "falls through the line")
	SpireTest.eq(SpireRanks.wardWarns(1500, 1400, 2000, nil, 100), false, "well above")
	SpireTest.eq(SpireRanks.wardWarns(400, 300, 2000, nil, 100), false, "already below")
	SpireTest.eq(SpireRanks.wardWarns(600, 450, 2000, 95, 100), false, "warned a moment ago")
	SpireTest.eq(SpireRanks.wardWarns(600, 450, 2000, 80, 100), true, "warned long enough ago")
end)

SpireTest.add("spell ranks: each caster has one shield at level 7, the fighters none", function()
	SpireTest.eq(SpireRanks.wardRow(1).name, "Mana Ward", "Arcanist")
	SpireTest.eq(SpireRanks.wardRow(2).name, "Mist Veil", "Mystic")
	SpireTest.eq(SpireRanks.wardRow(3), nil, "Ranger")
	SpireTest.eq(SpireRanks.wardRow(4), nil, "Vanguard")
	for voc = 1, 2 do
		local row = SpireRanks.wardRow(voc)
		SpireTest.eq(SpireSpells.levelFor(row, voc) .. "/" .. row.mana, "7/20", "Jay's rule (Q155): level 7 and cheap")
	end
end)

SpireTest.add("spell ranks: the casters' step is in the fold table, the fighters' fold untouched", function()
	for voc = 1, 2 do
		SpireTest.eq(SpireFold.mult(voc, 10), 1, "no step up to level 10")
		SpireTest.eq(SpireFold.mult(voc, 16) > 1 and SpireFold.mult(voc, 16) < SpireFold.mult(voc, 22), true, "it rises between 10 and 22")
		SpireTest.eq(SpireFold.mult(voc, 22), SpireFold.mult(voc, 60), "held from 22")
		SpireTest.eq(SpireFold.mult(voc, 22) <= 1.4, true, "short of parity")
	end
	SpireTest.eq(SpireFold.mult(4, 22) > 2, true, "the Vanguard keeps its fold")
end)
