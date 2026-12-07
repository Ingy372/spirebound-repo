-- Rewards worth keeping, part 1: the Floor 1 armour drops as the engine loaded them from the monster files.

SpireTest.add("rewards: Floor 1 monsters drop ordinary Tibia armour, loaded by the engine", function()
	local checked = 0
	for name, rows in pairs(SpireRewardData.armour) do
		local mt = MonsterType(name)
		SpireTest.eq(mt ~= nil, true, name .. " exists")
		if mt then
			local have = {}
			for _, l in ipairs(mt:getLoot()) do
				have[l.itemId] = l.chance
			end
			for _, r in ipairs(rows) do
				SpireTest.eq(have[r[1]], r[2], string.format("%s drops %s at %d in 100,000", name, ItemType(r[1]):getName(), r[2]))
				checked = checked + 1
			end
		end
	end
	SpireTest.eq(checked > 40, true, "the whole ladder is in the monster files (" .. checked .. " drops)")
	SpireTest.eq(ItemType(3357):getName(), "plate armor", "plate armor keeps its Tibia name")
end)
