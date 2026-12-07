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
	{ minlevel = 61, maxlevel = 100, multiplier = 15 },
	{ minlevel = 101, maxlevel = 150, multiplier = 10 },
	{ minlevel = 151, maxlevel = 200, multiplier = 7 },
	{ minlevel = 201, maxlevel = 300, multiplier = 5 },
	{ minlevel = 301, maxlevel = 400, multiplier = 3 },
	{ minlevel = 401, multiplier = 2 },
}

-- Skills (sword/axe/club/distance/shielding/fishing): flat 10x.
skillsStages = {
	{ minlevel = 0, multiplier = 10 },
}

-- Magic level: flat 5x.
magicLevelStages = {
	{ minlevel = 0, multiplier = 5 },
}
