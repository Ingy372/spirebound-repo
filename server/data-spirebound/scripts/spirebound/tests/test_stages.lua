-- Roadmap 1.12: experience stages match DESIGN.md 5.5.
SpireTest.add("xp stages match DESIGN 5.5", function()
	local expected = { [1] = 10, [8] = 10, [9] = 4, [20] = 4, [21] = 3, [50] = 3, [51] = 3, [60] = 3, [61] = 4, [75] = 4, [120] = 4, [175] = 4, [250] = 4, [350] = 4, [999] = 4 }
	for level, rate in pairs(expected) do
		SpireTest.eq(getRateFromTable(experienceStages, level, 1), rate, "xp rate at level " .. level)
	end
	SpireTest.eq(getRateFromTable(skillsStages, 80, 1), 10, "skill rate")
	SpireTest.eq(getRateFromTable(magicLevelStages, 40, 1), 5, "magic rate")
end)
