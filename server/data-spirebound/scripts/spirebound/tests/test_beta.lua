-- BT3: the friends' beta switch (lib/spirebound/beta.lua): the welcome line says the wipe, !rules and !report, the
-- Stair Camp's bar is 1,200 while it is on and 2,400 when it is off, and a GM-set target still wins. A real login on a
-- test copy reads the line through the network (tools/loadtest.py review --only BT3).

SpireTest.add("BT3: the beta welcome line and the Stair Camp bar follow the one switch", function()
	local line = SpireBeta.welcome("Monday 5 January")
	SpireTest.eq(line:find("wiped on Monday 5 January", 1, true) ~= nil, true, "the wipe date is said")
	SpireTest.eq(line:find("!rules", 1, true) ~= nil, true, "it points at !rules")
	SpireTest.eq(line:find("!report bug, <what happened>", 1, true) ~= nil, true, "it says how to report a bug")
	SpireTest.eq(SpireBeta.welcome(nil):find("wiped when the beta ends", 1, true) ~= nil, true, "no date yet: when the beta ends")
	for _, lang in ipairs({ "pt", "es" }) do
		for _, d in ipairs({ "Monday 5 January" }) do
			local t = SpireI18n.translate(lang, SpireBeta.welcome(d), 0)
			SpireTest.eq(t ~= SpireBeta.welcome(d) and t:find("!rules", 1, true) ~= nil, true, lang .. ": the line is translated, commands kept")
		end
		local t = SpireI18n.translate(lang, SpireBeta.welcome(nil), 0)
		SpireTest.eq(t ~= SpireBeta.welcome(nil), true, lang .. ": the no-date line is translated")
	end
	local was = SpireBeta.ON
	SpireBeta.ON = true
	SpireTest.eq(SpireCamp.target({}), 1200, "beta on: the bar is 1,200")
	SpireTest.eq(SpireCamp.target({ target = 600 }), 600, "beta on: a GM's /camp target still wins")
	SpireBeta.ON = false
	SpireTest.eq(SpireCamp.target({}), 2400, "beta off: the bar is 2,400 again")
	SpireBeta.ON = was
end)
