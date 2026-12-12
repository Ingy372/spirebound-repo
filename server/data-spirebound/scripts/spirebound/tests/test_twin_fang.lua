-- Roadmap 5.3 and SK2: the Twin Fang trial (sword kills since sword skills were shelved, 2026-12-11).
SpireTest.add("twin fang: eligibility, 3 holders per season, trial point", function()
	local e = SpireTwinFang.eligible
	SpireTest.eq((e(4, 90, 1200, 0)), true, "qualified vanguard")
	SpireTest.eq((e(3, 90, 1200, 0)), false, "rangers can't")
	SpireTest.eq((e(4, 70, 1200, 0)), false, "sword fighting too low")
	SpireTest.eq((e(4, 90, 999, 0)), false, "not enough sword kills")
	SpireTest.eq((e(4, 90, 1000, 0)), true, "1,000 sword kills is enough")
	SpireTest.eq((e(4, 90, 1200, 3)), false, "4th attempt refused: three holders already")
	local _, why = e(4, 90, 400, 0)
	SpireTest.eq(why, "Defeat 1000 monsters with a sword in your hand first (400 so far).", "it says what is missing")
	if not WorldPoints.twin_fang_trial then error("no trial point on floor 8") end
	SpireTest.eq(Floors.at(WorldPoints.twin_fang_trial), 8, "the trial is on floor 8")
	if not MonsterType("Twin Fang Warden") then error("no trial warden") end
	-- sword skills are shelved: nothing of them loads, and the Twin Fang has no abilities of its own
	SpireTest.eq(SwordSkills, nil, "the sword-skill tables are not loaded")
	for _, name in ipairs({ "Twin Fang Rush", "Crossed Fangs", "Fang Storm", "Arc Slash", "Quickdraw", "Spark Edge", "Thorn Edge" }) do
		SpireTest.eq(Spell(name), nil, name .. " is not a spell any more")
	end
end)
