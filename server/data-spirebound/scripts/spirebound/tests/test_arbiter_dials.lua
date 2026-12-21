-- The Arbiter, version 2, step 2 (roadmap AI2e): dials and their bands, the favour, the mood, undo, pause, the trust
-- ladder. The played check (a test hunter on a favoured ground) is tools/arbiter/arbiter_play.py dials.

local A = SpireArbiter

SpireTest.add("arbiter v2: a dial never leaves its band and moves one step a day", function()
	SpireTest.eq((A.dialMove("noticed", 4, 20, nil, 100)), nil, "Noticed can't go to 20%")
	local _, why = A.dialMove("noticed", 4, 20, nil, 100)
	SpireTest.eq(why:find("between 1 and 8") ~= nil, true, "and says its band: " .. tostring(why))
	SpireTest.eq((A.dialMove("noticed", 4, 0, nil, 100, true)), nil, "not even Jay can switch it below 1 (the band is in the code)")
	SpireTest.eq(A.dialMove("noticed", 4, 8, nil, 100), 5, "asked for 8, it moves one step to 5")
	SpireTest.eq((A.dialMove("noticed", 5, 6, 100, 100)), nil, "only one move a day")
	SpireTest.eq(A.dialMove("noticed", 4, 8, 100, 100, true), 8, "Jay may jump within the band")
	SpireTest.eq(A.dialMove("roamers", 100, 200, 99, 100), 125, "roamers move 25% at a time")
	SpireTest.eq((A.dialMove("bounty", 0, 30, nil, 100)), nil, "bounty pay stays within 20%")
	SpireTest.eq((A.dialMove("strength", 1, 2, nil, 100)), nil, "monster strength is not a dial")
end)

SpireTest.add("arbiter v2: the favour grows on ignored grounds, drains with use, and pays a bonus", function()
	SpireTest.eq(A.favourGrow(0, 0, true), 2, "an ignored ground that suits someone: +2% a day")
	SpireTest.eq(A.favourGrow(24, 0, true), 25, "never above +25%")
	SpireTest.eq(A.favourGrow(6, 200, true), 6, "a busy ground gains nothing")
	SpireTest.eq(A.favourGrow(0, 0, false), 0, "a ground nobody online could use gains nothing")
	SpireTest.eq(math.floor(A.favourDrain(10, 30) * 100 + 0.5), 700, "30 player-minutes drain 3%")
	SpireTest.eq(A.favourDrain(1, 30), 0, "never below 0")
	SpireTest.eq(math.floor(A.withFavour(100, 12) + 0.5), 112, "+12% on 100 experience")
	SpireTest.eq(math.floor(A.withFavour(100, 90) + 0.5), 125, "the bonus is capped at 25% whatever is stored")
end)

SpireTest.add("arbiter v2: the mood word, the boosted creature and the trust ladder", function()
	SpireTest.eq(A.moodFor(0), "Calm", "no threat: Calm")
	SpireTest.eq(A.moodFor(30), "Stirring", "30: Stirring")
	SpireTest.eq(A.moodFor(60), "Restless", "60: Restless")
	SpireTest.eq(A.moodFor(90), "Wrathful", "90: Wrathful")
	local home = { ["Field Rat"] = "starter_west", ["Meadow Wolf"] = "wolf_copse", ["Bristle Boar"] = "boar_meadow" }
	local pick = A.pickBoosted({ "Field Rat", "Meadow Wolf", "Bristle Boar" }, home, { starter_west = 300, wolf_copse = 10, boar_meadow = 90 })
	SpireTest.eq(pick, "Meadow Wolf", "the least hunted monster's ground wins")
	SpireTest.eq(A.pickBoosted({ "Field Rat", "Meadow Wolf" }, home, { wolf_copse = 0 }, "Meadow Wolf"), "Field Rat", "never twice running")
	SpireTest.eq(select(2, A.rungOf("scars")), "suggest", "a scar needs Jay's yes (Q124)")
	SpireTest.eq(select(2, A.rungOf("holds")), "watch", "trading holds only alert at first (Q131)")
	SpireTest.eq(select(2, A.rungOf("dials")), "act", "dials act and can be undone")
	SpireTest.eq(select(2, A.rungOf("dials", { dials = 2 })), "suggest", "Jay can move a power down the ladder")
end)

SpireTest.add("arbiter v2: dials, favour and undo through the database; pause stops the Arbiter", function()
	A.createTables3()
	db.query("DELETE FROM `arbiter_dials` WHERE `name` IN ('noticed', 'favour:reed_marsh')")
	db.query("DELETE FROM `arbiter_moves`")
	A.dialCache = {}
	local v = A.setDial("noticed", 6, "test: few lone hunters")
	SpireTest.eq(v, 5, "the Arbiter moves Noticed one step, 4 to 5")
	SpireTest.eq(A.state("noticed_chance"), "0.050", "Noticed really uses it")
	SpireTest.eq((A.setDial("noticed", 6, "again")), nil, "a second move the same day is refused")
	local nv, why = A.setDial("noticed", 50, "Jay", true)
	SpireTest.eq(nv, nil, "and 50% is refused even for Jay: " .. tostring(why))
	local line = A.undo()
	SpireTest.eq(line ~= nil and line:find("from 5 to 4") ~= nil, true, "undo puts it back: " .. tostring(line))
	SpireTest.eq(A.dial("noticed"), 4, "Noticed is 4 again")
	SpireTest.eq(A.state("noticed_chance"), "0.040", "and the chance follows")
	-- the favour of a ground, undone too
	A.writeDial("favour:reed_marsh", 8, A.day(os.time()), "test")
	A.recordMove("favour", "reed_marsh", 6, 8, "test growth")
	SpireTest.eq(A.favourOf("reed_marsh"), 8, "Reedmarsh is favoured +8%")
	line = A.undo()
	SpireTest.eq(A.favourOf("reed_marsh"), 6, "undo takes it back to +6%: " .. tostring(line))
	-- an event is a move too: undo ends it
	local saved = A.history
	A.history = {}
	local run = A.startEvent("frenzy", "reed_marsh", nil, "test", 0)
	SpireTest.eq(#A.runs, 1, "a Frenzy runs")
	line = A.undo()
	SpireTest.eq(#A.runs, 0, "undo ended it: " .. tostring(line))
	db.query("DELETE FROM `arbiter_events` WHERE `id` = " .. run.id)
	A.history = saved
	-- pause
	A.setState("paused", "1")
	SpireTest.eq((A.setDial("roamers", 125, "test")), nil, "paused: no dial moves")
	SpireTest.eq((A.handleOrder({ kind = "fishing", forceOnline = 5 })), false, "paused: no events")
	A.setState("paused", "0")
	db.query("DELETE FROM `arbiter_dials` WHERE `name` IN ('noticed', 'favour:reed_marsh')")
	db.query("DELETE FROM `arbiter_moves`")
	A.dialCache = {}
end)

SpireTest.add("arbiter v2: every boosted-creature candidate has a home ground (AI2i2)", function()
	local home = SpireArbiter.boostHomes()
	for _, name in ipairs(SpireBoost.candidates) do
		SpireTest.eq(home[name] ~= nil, true, name .. " has a home ground")
	end
	local h = home["Ruin Sentinel"]
	SpireTest.eq(h == "old_quarry" or h == "fallen_bastion", true, "the Ruin Sentinel lives in the ruins (" .. tostring(h) .. ")")
end)
