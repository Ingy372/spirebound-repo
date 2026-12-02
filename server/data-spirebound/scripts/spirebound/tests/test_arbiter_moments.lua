-- The Arbiter, version 2, step 3 (roadmap AI2f): the moments, the attention budget, play styles. The played check
-- (test characters triggering moments through real play, !ledger) is tools/arbiter/arbiter_play.py moments.

local A = SpireArbiter

SpireTest.add("arbiter v2: the attention budget", function()
	SpireTest.eq((A.momentAllowed({ count = 2 })), true, "a third moment today: yes")
	SpireTest.eq((A.momentAllowed({ count = 3 })), false, "a fourth: no")
	SpireTest.eq((A.momentAllowed({ count = 0, cavebot = true })), false, "never while the cavebot is on")
	SpireTest.eq((A.momentAllowed({ count = 0, paused = true })), false, "never while the Arbiter is paused")
	SpireTest.eq((A.momentAllowed({ count = 1, kindToday = true })), false, "not the same kind twice a day")
	local order = A.momentOrder({ { guid = 1, waited = 3600, at = 5 }, { guid = 2, waited = 2 * 86400, at = 9 }, { guid = 3, waited = 3600, at = 2 } })
	SpireTest.eq(order[1].guid, 2, "the one who waited two days goes first")
	SpireTest.eq(order[2].guid, 3, "then, of two equal waits, the earlier")
end)

SpireTest.add("arbiter v2: what makes a moment", function()
	SpireTest.eq(A.isMilestone(100), true, "the hundredth of a monster")
	SpireTest.eq(A.isMilestone(1000), true, "the thousandth")
	SpireTest.eq(A.isMilestone(101), false, "not the 101st")
	local t = 100000
	SpireTest.eq(A.hardLesson({ t - 100, t - 900, t - 1700 }, t), true, "three deaths in half an hour")
	SpireTest.eq(A.hardLesson({ t - 100, t - 900, t - 2000 }, t), false, "not if one was earlier")
	local pairs_ = A.rivals({ { guid = 1, level = 20, climbedAt = t - 60 }, { guid = 2, level = 20, climbedAt = t - 600 },
		{ guid = 3, level = 20, climbedAt = t - 3 * 86400 }, { guid = 4, level = 23, climbedAt = t - 60 },
		{ guid = 5, level = 31, climbedAt = t - 60 }, { guid = 6, level = 32, climbedAt = t - 90 } }, t)
	SpireTest.eq(#pairs_, 2, "two pairs of rivals")
	SpireTest.eq(pairs_[1][1].guid .. "+" .. pairs_[1][2].guid, "1+2", "the two level 20s who both climbed today")
	SpireTest.eq(pairs_[2][1].guid .. "+" .. pairs_[2][2].guid, "5+6", "and a 31 and a 32: one level apart is the same pace")
	local g = A.bestGroundFor(12, SpireWilds.grounds, 1)
	SpireTest.eq(g ~= nil and g.lo <= 13 and g.hi >= 12, true, "a level 12 is pointed to a ground for its level: " .. tostring(g and g.title))
	SpireTest.eq(A.playStyle({ kills = 600, minutes = 300 }), "hunter", "two kills a minute: a hunter")
	SpireTest.eq(A.playStyle({ kills = 20, fish = 120, minutes = 300 }), "fisher", "120 fish: a fisher")
	SpireTest.eq(A.playStyle({ kills = 50, partyMinutes = 280, minutes = 300 }), "group", "mostly in a party: a group player")
	SpireTest.eq(A.playStyle({ kills = 30, helped = 4, minutes = 300 }), "helper", "helped four newer climbers: a helper")
end)

SpireTest.add("arbiter v2: moments are recorded for !ledger", function()
	A.createTables4()
	db.query("DELETE FROM `arbiter_moments` WHERE `guid` = 990002")
	A.recordMoment(990002, "milestone", "Recorded: your hundredth Bristle Boar.", 1000)
	A.recordMoment(990002, "welcome_back", "Welcome back, climber.", 2000)
	local ms = A.momentsOf(990002)
	SpireTest.eq(#ms, 2, "two moments")
	SpireTest.eq(ms[1].kind, "welcome_back", "newest first")
	db.query("DELETE FROM `arbiter_moments` WHERE `guid` = 990002")
	SpireTest.eq(A.MOMENTS.fishers_hour ~= nil and A.MOMENTS.wanderers_sign ~= nil and A.MOMENTS.rival ~= nil, true, "the catalogue has a dozen")
end)
