-- FB10: Mentor mode (scripts/spirebound/mentor.lua)
local M = SpireMentor

SpireTest.add("mentor mode: a mentor is anyone above 1.5 times the party's lowest level", function()
	SpireTest.eq(M.isMentor(100, 20), true, "level 100 with a level 20")
	SpireTest.eq(M.isMentor(30, 20), false, "level 30 with a level 20 shares as usual")
	SpireTest.eq(M.isMentor(31, 20), true, "level 31 with a level 20 is past the rule")
	SpireTest.eq(M.isMentor(20, 20), false, "the lowest is never a mentor")
end)

SpireTest.add("mentor mode: half of a mentor's experience is split among the newer players near", function()
	SpireTest.eq(M.share(1000, 1), 500, "one newer player gets half")
	SpireTest.eq(M.share(1000, 2), 250, "two split the half")
	SpireTest.eq(M.share(1000, 0), 0, "nobody near, nothing handed on")
	SpireTest.eq(M.share(7, 2), 1, "rounded down")
end)
