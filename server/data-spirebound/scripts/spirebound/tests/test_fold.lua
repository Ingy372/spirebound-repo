-- The sword-skill fold (SK1): pure rules of lib/spirebound/fold.lua and the numbers tools/balance.py writes.
SpireTest.add("fold: the multiplier follows the class and the level step", function()
	local data = { [4] = { { 1, 1.2 }, { 60, 1.3 }, { 100, 1.4 } } }
	SpireTest.eq(SpireFold.mult(4, 1, data), 1.2, "level 1")
	SpireTest.eq(SpireFold.mult(4, 59, data), 1.2, "level 59")
	SpireTest.eq(SpireFold.mult(4, 60, data), 1.3, "level 60")
	SpireTest.eq(SpireFold.mult(4, 400, data), 1.4, "level 400")
	SpireTest.eq(SpireFold.mult(3, 50, data), 1, "a class with no numbers is left alone")
	SpireTest.eq(SpireFold.mult(0, 50, data), 1, "no class yet: left alone")
end)

SpireTest.add("fold: a hit is scaled and rounded, never lost", function()
	local data = { [1] = { { 1, 1.25 } } }
	SpireTest.eq(SpireFold.apply(100, 1, 10, data), 125, "100 becomes 125")
	SpireTest.eq(SpireFold.apply(1, 1, 10, data), 1, "a hit of 1 stays 1")
	SpireTest.eq(SpireFold.apply(0, 1, 10, data), 0, "nothing stays nothing")
end)

SpireTest.add("fold: the generated numbers cover the four classes and never weaken a hit", function()
	for voc = 1, 4 do
		local steps = SpireFoldData[voc]
		if not steps or #steps < 1 then
			error("class " .. voc .. " has no fold")
		end
		local last = 1
		for _, s in ipairs(steps) do
			if s[2] < last or s[2] > 3.0 then
				error("class " .. voc .. " from level " .. s[1] .. ": x" .. s[2])
			end
			last = s[2]
		end
	end
end)

SpireTest.add("fold: attack spells give Vanguards and Rangers a share of their mana back, casters none", function()
	local data = { [3] = 0.25 }
	SpireTest.eq(SpireFold.manaBack(40, 3, data), 10, "a quarter of 40")
	SpireTest.eq(SpireFold.manaBack(40, 1, data), 0, "a class with no number gets nothing")
	SpireTest.eq(SpireFold.manaBack(nil, 3, data), 0, "a spell without mana gives nothing")
	SpireTest.eq(SpireFold.manaBack(40, 1), 0, "the Arcanist's spells cost what they did")
	SpireTest.eq(SpireFold.manaBack(40, 2), 0, "the Mystic's spells cost what they did")
	if SpireFold.manaBack(40, 3) <= 0 or SpireFold.manaBack(40, 4) <= 0 or SpireFold.manaBack(40, 4) > 20 then
		error("the Vanguard and the Ranger get some mana back, never more than half")
	end
end)
