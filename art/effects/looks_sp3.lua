-- SP3's looks (2026-12-25), waiting for Jay's yes: which new drawing each spell wears. Nothing in the game reads this
-- file. The filming server adds it to the end of its own copy of lib/spirebound/spells.lua (FX_SP3=1); a batch he
-- approves is written into the real table by hand and its lines leave this file.
-- Numbers: art/effects/hand/handfx.py SP3 (601 and up, in that order).
do
	local N = {}
	for i, name in ipairs({ "bash_star", "rend_claws", "hammer_fall", "gold_crescent", "dust_devil", "chain_yank", "dust_rush", "blood_cross",
		"iron_plates", "armour_break", "spike_guard", "stone_heave", "war_horn", "breath_rise", "war_shout", "war_shout_red",
		"cinder_heart", "cinder_burst", "sunder_rift", "cinder_rock", "sky_rock", "fire_wash", "chaos_fire", "chaos_ice",
		"chaos_bolt", "chaos_cast", "chaos_core", "twin_shafts", "volley_hit", "scatter_shafts", "recoil_blast", "hunter_mark",
		"glance_hit", "mercy_feather", "pin_shaft", "lance_wake", "true_eye", "far_shot", "squall_arrow", "net_fall",
		"star_bow", "star_fall", "root_snare", "caltrops", "wind_swirl_green", "peak_split", "world_tree", "root_flower", "violet_glow",
		"shield_wall", "stone_keep", "crossed_swords", "red_axe", "red_verdict", "thunder_maul" }) do
		N[name] = 600 + i
	end
	local NONE = false -- takes a look away
	local LOOKS = {
		-- Vanguard
		["Second Wind"] = { effect = N.breath_rise },
		["Shield Bash"] = { effect = N.bash_star, impact2 = NONE },
		["Rending Blow"] = { effect = N.rend_claws, impact2 = NONE },
		["Hearthbreaker"] = { cast = NONE, effect = N.hammer_fall },
		["Crescent Cut"] = { cast = NONE, effect = N.gold_crescent, anim = "sweep", step = 70 },
		["Rally Cry"] = { cast = N.war_shout },
		["Whirlwind"] = { effect = N.dust_devil },
		["Iron Reach"] = { effect = N.chain_yank },
		["Charge"] = { cast = N.dust_rush },
		["Bloodoath Strike"] = { effect = N.blood_cross, impact2 = NONE },
		["Iron Hide"] = { cast = N.iron_plates, effect = NONE },
		["Counterguard"] = { cast = N.spike_guard, effect = NONE },
		["Intimidate"] = { cast = N.war_shout_red },
		["Sunder"] = { effect = N.armour_break, impact2 = NONE },
		["Tremor Stomp"] = { cast = N.dust_rush, effect = N.stone_heave },
		["Battle Hymn"] = { cast = N.war_horn, effect = CONST_ME_SOUND_YELLOW },
		["Mountainbreaker"] = { effect = N.peak_split, impact2 = NONE, ringFx = NONE, show = { { fx = N.stone_heave, area = "ring1", ms = 480 }, { fx = N.dust_rush, area = "ring2", ms = 620 } } },
		["Shieldwall Vow"] = { cast = N.shield_wall, effect = NONE },
		["Iron Bastion"] = { cast = N.stone_keep, effect = NONE },
		["Riposte Guard"] = { cast = N.crossed_swords, effect = NONE },
		["Red Reckoning"] = { cast = NONE, effect = N.red_axe },
		["Crimson Verdict"] = { cast = NONE, effect = N.red_verdict },
		["Thunder Cleave"] = { cast = NONE, effect = N.thunder_maul },
		-- Arcanist
		["Heart of Cinders"] = { cast = NONE, warn = N.cinder_heart, shoot = NONE, effect = N.cinder_burst },
		["Sundering Bolt"] = { cast = N.violet_glow, effect = N.sunder_rift },
		["Skybrand"] = { effect = N.fire_wash, show = { { fx = N.sky_rock, ms = 840 } } },
		["Meteor Rain"] = { shoot = NONE, effect = N.cinder_rock, lead = 360 },
		["Elemental Chaos"] = { cast = N.chaos_cast, effects = { N.chaos_fire, N.chaos_ice, N.chaos_bolt }, lead = 100, show = { { fx = N.chaos_core, ms = 950 } } },
		-- Ranger
		["Double Nock"] = { effect = N.twin_shafts, hitOnce = true },
		["Rapid Volley"] = { effect = N.volley_hit, hitOnce = true },
		["Scatter Shot"] = { effect = N.scatter_shafts },
		["Recoil Shot"] = { effect = N.recoil_blast },
		-- Snare became Pinning Shot (Jay, 2026-12-27): its rooted snare is not worn any more
		["Disengage"] = { cast = N.wind_swirl_green },
		["Tracker's Mark"] = { effect = N.hunter_mark },
		["Caltrops"] = { effect = N.caltrops },
		["Ricochet"] = { effect = N.glance_hit },
		["Mercy Shot"] = { effect = N.mercy_feather },
		["Scatterwind"] = { effect = N.wind_swirl_green },
		["Pinning Volley"] = { effect = N.pin_shaft },
		["Lance Shot"] = { effect = N.lance_wake },
		["Truesight Arrow"] = { effect = N.true_eye },
		["Farshot"] = { effect = N.far_shot },
		["Arrow Squall"] = { cast = CONST_ME_WHIRLWIND_BLOW_GREEN, effect = N.squall_arrow, lead = 200 },
		["Snare Net"] = { effect = N.net_fall },
		["Constellation"] = { cast = N.star_bow, effect = N.star_fall, lead = 270 },
		-- Mystic
		["Worldroot"] = { cast = N.world_tree, show = { { fx = N.root_flower, at = "caster", area = "ring2", ms = 380 } } },
	}
	local n = 0
	for _, row in ipairs(SpireSpells.list) do
		for field, value in pairs(LOOKS[row.name] or {}) do
			row[field] = value or nil
		end
		if LOOKS[row.name] then
			n, LOOKS[row.name] = n + 1, nil
		end
	end
	assert(next(LOOKS) == nil, "SP3 looks: no spell called " .. tostring(next(LOOKS)))
end
