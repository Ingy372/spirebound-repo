-- Spirebound experience, skill and magic stages (DESIGN.md 5.5).
-- Copied over Canary's data/stages.lua by tools/build_server.py.
-- Medium rates: faster early, slower later. No level cap.

experienceStages = {
	-- Floor 1 should last about 11-15 hours (Jay, Q30, 2026-11-12; FLOOR1_WILDS_PLAN.md 3.1)
	{ minlevel = 1, maxlevel = 8, multiplier = 10 },
	{ minlevel = 9, maxlevel = 20, multiplier = 4 },
	{ minlevel = 21, maxlevel = 50, multiplier = 3 },
	-- Floor 2 (levels 35-60) runs on one stage, so level 51 no longer goes five times faster than level 50 (HL8; Q149,
	-- assumed until Jay answers: Floor 2 lasts 16-20 hours with the jump smoothed). Floor 2's monsters give the
	-- experience that makes it last that long (tools/balance.py TARGETS, tools/gen_monsters.py).
	{ minlevel = 51, maxlevel = 60, multiplier = 3 },
	-- 4x from level 61 up (Q178, Jay 2026-12-23: "yes"). It was 15x at 61, then 10, 7, 5, 3 and 2: Floor 3's monsters were
	-- made weak in experience to fit the 15, so Floor 2 paid nearly twice as much an hour as Floor 3. Every floor's
	-- planned hours are unchanged: the generator works out what its monsters give (tools/balance.py TARGETS).
	{ minlevel = 61, multiplier = 4 },
}

-- Skills (sword/axe/club/distance/shielding/fishing): flat 10x.
skillsStages = {
	{ minlevel = 0, multiplier = 10 },
}

-- Magic level: flat 5x.
magicLevelStages = {
	{ minlevel = 0, multiplier = 5 },
}
