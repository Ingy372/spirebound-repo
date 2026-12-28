-- Roadmap 6.5c: Season Path
SpireTest.add("season path: goals reset by period, points unlock cosmetic tiers", function()
	local t0 = 1700000000
	local st = {}
	-- two daily goals count kills since sword skills were shelved (SK2): 60 (it was "land 25 combos") and 300
	SpireTest.eq(SpirePath.advance(st, "kill", 59, t0), 0, "not yet")
	local e1, fin1 = SpirePath.advance(st, "kill", 1, t0)
	SpireTest.eq(e1, 10, "60 monsters: +10, the points the combo goal gave")
	SpireTest.eq(fin1[1].id, "d_first", "the 60-monster goal finished")
	SpireTest.eq(SpirePath.advance(st, "kill", 239, t0), 0, "299 is not 300")
	local e2, fin = SpirePath.advance(st, "kill", 1, t0)
	SpireTest.eq(e2, 10, "daily hunt done: +10")
	SpireTest.eq(fin[1].id, "d_hunt", "the daily goal finished")
	SpireTest.eq(SpirePath.advance(st, "kill", 300, t0), 0, "done once per day")
	SpireTest.eq(SpirePath.advance(st, "kill", 300, t0 + 86400), 20, "next day both count again")
	SpireTest.eq(SpirePath.advance(st, "secret", 1, t0), 40, "weekly secret: +40")
	SpireTest.eq(SpirePath.advance(st, "secret", 1, t0 + 3600), 0, "once per week")
	SpireTest.eq(st.points, 80, "points add up")
	SpireTest.eq(SpirePath.periodOf("week", 0), 0, "week 0 contains 1970-01-01")
	SpireTest.eq(SpirePath.periodOf("week", 4 * 86400), 1, "Monday 1970-01-05 starts week 1")
	SpireTest.eq(SpirePath.tierFor(99), 0, "tier 0")
	SpireTest.eq(SpirePath.tierFor(250), 2, "tier 2")
	SpireTest.eq(SpirePath.tierFor(999999), #SpirePath.REWARDS, "capped")
	for i, r in ipairs(SpirePath.REWARDS) do
		if r.item then
			local it = ItemType(r.item)
			if not it or it:getId() == 0 or not it:isPickupable() then
				error("reward " .. i .. " is not a takeable item: " .. tostring(r.item))
			end
		elseif not r.title then
			error("reward " .. i .. " has no item or title")
		end
	end
	SpireTest.eq(#SpirePath.lines(st, t0), #SpirePath.GOALS, "one line per goal")
end)

-- (2026-12-28) the Store Inbox refused a reward that was too heavy for a full bag, and it fell on the ground
SpireTest.add("give: a reward goes to the Store Inbox however much the player carries", function()
	local got, flags
	local inbox = { addItemEx = function(_, item, _, f)
		got, flags = item:getId(), f
		return f == FLAG_NOLIMIT and RETURNVALUE_NOERROR or RETURNVALUE_NOTENOUGHCAPACITY
	end }
	local p = { getStoreInbox = function() return inbox end }
	local item, inInbox = SpireGive.toInbox(p, 3355)
	SpireTest.eq(item ~= nil and inInbox, true, "it is in the inbox")
	SpireTest.eq(got, 3355, "the right thing")
	SpireTest.eq(flags, FLAG_NOLIMIT, "weight does not matter")
end)
