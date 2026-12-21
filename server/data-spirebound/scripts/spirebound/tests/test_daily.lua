-- FLOOR1_REVIEW.md F1-60: a daily login streak (small, never power)
SpireTest.add("daily: the streak grows on consecutive days, resets after a gap, pays once a day", function()
	SpireTest.eq(SpireDaily.next(nil, nil, 100), 1, "first ever login: day 1")
	SpireTest.eq(SpireDaily.next(100, 1, 101), 2, "the next day: day 2")
	SpireTest.eq(SpireDaily.next(100, 3, 100), nil, "same day: nothing new")
	SpireTest.eq(SpireDaily.next(100, 5, 103), 1, "missed days: back to day 1")
	SpireTest.eq(SpireDaily.next(100, 7, 101), 1, "after day 7 the week starts again")
	SpireTest.eq(SpireDaily.reward(3).gold, 300, "day 3: 300 gold")
	SpireTest.eq(SpireDaily.reward(7).gold, 1000, "day 7: 1000 gold")
	SpireTest.eq(SpireDaily.reward(7).potions, 5, "day 7: five health potions")
end)

-- FLOOR1_REVIEW.md F1-63: an hourly lucky climber (chat moves, nobody is left out for long)
SpireTest.add("lucky: picks only real climbers, never the same one twice in a row, and pays by level", function()
	local list = { { name = "A", level = 5, staff = false }, { name = "B", level = 20, staff = false }, { name = "GM", level = 900, staff = true } }
	SpireTest.eq(SpireDaily.luckyPick(list, nil, 0.0), "B", "below level 8 doesn't count; staff never")
	SpireTest.eq(SpireDaily.luckyPick({ { name = "B", level = 20, staff = false } }, "B", 0.5), nil, "not the same one twice in a row")
	SpireTest.eq(SpireDaily.luckyGold(20), 400, "20 gold a level")
	SpireTest.eq(SpireDaily.luckyGold(500), 5000, "capped at 5000")
end)

-- P12: the tower's bounty on the strongest climber, and the Monument's leaderboards
SpireTest.add("daily: the tower's bounty only marks climbers in PvP range", function()
	local pick = SpireDaily.topBountyPick
	SpireTest.eq(pick({ { name = "A", level = 40 }, { name = "B", level = 49 } }), nil, "nobody below 50")
	SpireTest.eq(pick({ { name = "A", level = 80 }, { name = "B", level = 120 }, { name = "C", level = 300, staff = true } }), "B", "the highest non-staff")
	SpireTest.eq(SpireDaily.topBountyGold(120), 12000, "100 gold a level")
	SpireTest.eq(SpireDaily.topBountyGold(900), 50000, "capped")
	SpireTest.eq(SpireMonumentText():find("Top climbers") ~= nil, true, "the Monument shows the top climbers")
	local m = WorldPoints.monument
	local t = Tile(Position(m.x, m.y - 1, m.z))
	SpireTest.eq(t ~= nil and t:getTopDownItem() ~= nil or t:getTopTopItem() ~= nil or t:getItemCount() > 0, true, "the statue stands where the Monument is")
end)

SpireTest.add("monument: the first-clears stone at the foot of the Spire", function()
	SpireTest.eq(SpireFirstClearsText():find("Floor 1") ~= nil, true, "it lists Floor 1")
	local t = Tile(WorldPoints.yard_first_clears)
	SpireTest.eq(t ~= nil and t:getItemById(2199) ~= nil, true, "the stone stands in the yard")
	local d = Tile(WorldPoints.yard_spire_door)
	SpireTest.eq(d ~= nil and d:getItemById(1772) ~= nil, true, "the Spire's door is sealed")
end)

SpireTest.add("notice board: the Hearth Square's board shows live news (N3)", function()
	local text = SpireNoticeText()
	SpireTest.eq(text:find("HEARTHGATE NOTICE BOARD") ~= nil, true, "it has its heading")
	SpireTest.eq(text:find("Floor 1 Beacon") ~= nil, true, "it shows the beacon")
	SpireTest.eq(text:find("Wanted") ~= nil, true, "it shows the bounties")
	local t = Tile(WorldPoints.hearth_notice_board)
	SpireTest.eq(t ~= nil and t:getItemById(2597) ~= nil, true, "the board stands in the square")
end)

-- N5 (Q58): the login streak is a Season Path goal, and the two small extras are weekend-only
SpireTest.add("N5: the lucky climber and the Tower Quiz only run on weekends", function()
	SpireTest.eq(SpireDaily.extrasOn(1), true, "Sunday: on")
	SpireTest.eq(SpireDaily.extrasOn(7), true, "Saturday: on")
	for wday = 2, 6 do
		SpireTest.eq(SpireDaily.extrasOn(wday), false, "weekday " .. wday .. ": off")
	end
	local saved = SpireDaily.extrasForced
	SpireDaily.extrasForced = false
	SpireTest.eq(SpireDaily.extrasToday(), false, "a GM's test switch turns them off")
	SpireDaily.extrasForced = saved
end)

SpireTest.add("N5: coming back counts as the Season Path's first daily goal, once a day", function()
	local goal
	for _, g in ipairs(SpirePath.GOALS) do
		if g.track == "login" then
			goal = g
		end
	end
	SpireTest.eq(goal ~= nil and goal.period == "day" and goal.need == 1, true, "a daily login goal")
	local st, t0 = { points = 0, buckets = {} }, 1800000000
	local earned = SpirePath.advance(st, "login", 1, t0)
	SpireTest.eq(earned, goal.pts, "the first login of the day pays its points")
	SpireTest.eq((SpirePath.advance(st, "login", 1, t0 + 60)), 0, "a second login the same day pays nothing")
	SpireTest.eq((SpirePath.advance(st, "login", 1, t0 + 86400)), goal.pts, "the next day pays again")
end)
