-- The Arbiter, version 2, step 7 (roadmap AI2j): the journal's habits steer the instinct layer; petitions are stored.
-- The rest of the layered mind is in tools/arbiter/mind.py (its --selftest runs in the boot test) and the played check
-- is tools/arbiter/arbiter_play.py mind.

local A = SpireArbiter

SpireTest.add("arbiter v2: the journal's plan steers the next decision", function()
	local levels = { 14, 15 }
	local base = A.options({ levels = levels, grounds = SpireWilds.grounds, minutes = {}, band = A.band(2), floor = 1 })
	local top = base[1]
	A.setState("habit_avoid", top.ground or "")
	A.setState("habit_try", "fishing")
	local steered = A.options({ levels = levels, grounds = SpireWilds.grounds, minutes = {}, band = A.band(2), floor = 1 })
	SpireTest.eq(steered[1].ground ~= top.ground or steered[1].kind ~= top.kind, true, "resting " .. tostring(top.ground) .. ": it looks elsewhere")
	local fishing
	for i, o in ipairs(steered) do
		if o.kind == "fishing" then
			fishing = fishing or i
		end
	end
	local before
	for i, o in ipairs(base) do
		if o.kind == "fishing" then
			before = before or i
		end
	end
	SpireTest.eq(fishing <= before, true, "today's experiment (fishing) moves up")
	A.setState("habit_avoid", "")
	A.setState("habit_try", "")
end)

SpireTest.add("arbiter v2: petitions are stored for the weekly review", function()
	for _, sql in ipairs(A.TABLES8) do
		db.query((sql:gsub("%s+", " ")))
	end
	db.query("DELETE FROM `arbiter_petitions` WHERE `guid` = 990004")
	db.query(string.format("INSERT INTO `arbiter_petitions` (`at`, `guid`, `name`, `text`) VALUES (%d, 990004, 'Test', %s)", os.time(),
		db.escapeString("The bank is broken")))
	local q = db.storeQuery("SELECT `text`, `reviewed` FROM `arbiter_petitions` WHERE `guid` = 990004")
	SpireTest.eq(q and Result.getString(q, "text"), "The bank is broken", "stored as written, for the weekly review only")
	if q then
		SpireTest.eq(Result.getNumber(q, "reviewed"), 0, "waiting for the review")
		Result.free(q)
	end
	db.query("DELETE FROM `arbiter_petitions` WHERE `guid` = 990004")
end)
