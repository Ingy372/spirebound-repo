-- Fable's spell looks (2026-12-25), waiting for Jay's yes: which new drawing each spell wears. Nothing in the game
-- reads this file. The filming server adds it to the end of its own copy of lib/spirebound/spells.lua
-- (FX_SP3=1 FX_LOOKS=looks_fable.lua); a batch he approves is written into the real table by hand and leaves this file.
-- Numbers: art/effects/hand/handfx.py FABLE (510 and up, in that order).
do
	local N = {}
	for i, name in ipairs({ "blossom_burst", "petal_pop", "winter_flake", "winter_gale", "winter_gale_b", "elder_tree", "elder_crown", "gold_leaves", "root_surge", "spore_burst", "recoil_blast", "shield_slam", "second_breath", "field_bandage", "cinder_pop", "mend_spark", "hail_shards", "dew_cross", "crescent_edge", "rally_pennant", "ambush_burst", "keen_eye", "fork_arc", "ward_glass", "purify_wash" }) do
		N[name] = 509 + i
	end
	local NONE = false
	local LOOKS = {
		-- Floor 1 sample still waiting (the approved looks are in the real table since 2026-12-26)
		-- The next samples (2026-12-26), one item each on the approvals page
		-- Ranger. Recoil Shot: a hard white knock and tongues of driven air thrown outward
		["Recoil Shot"] = { shoot = 112, effect = N.recoil_blast }, -- 112: our own knocking bolt in place of the stock burst arrow (Jay, 2026-12-26)
		-- The next samples (2026-12-26 evening). Heals carry the green health sign Jay asked for on Mass Mend, each in its own version.
		-- Vanguard. Shield Bash: a white clang, a ring of steel light thrown out, daze stars round the head (the stock stun stars go)
		["Shield Bash"] = { effect = N.shield_slam, impact2 = NONE },
		-- Second Wind (a heal, small): three green chevrons of light climb the body, a small pale cross above
		["Second Wind"] = { effect = N.second_breath },
		-- Ranger. Field Dressing (a heal, small): a strip of linen whips round the body, a green cross stamped on it
		["Field Dressing"] = { effect = N.field_bandage },
		-- Arcanist. Cinder Burst: live coals burst out of the ground on each tile on tails of flame and drop back as cinders
		["Cinder Burst"] = { effect = N.cinder_pop },
		-- Mending Spark (a heal, small): a white spark draws a thin green cross of light, violet motes off its ends
		["Mending Spark"] = { effect = N.mend_spark },
		-- Mystic. Hailshards: three shards of ice stab in from three sides and burst into chips (one picture for the three hits)
		["Hailshards"] = { effect = N.hail_shards, hitOnce = true },
		-- Dewfall (a heal, small): two drops of dew slide onto the shoulders and open as a small green cross
		["Dewfall"] = { effect = N.dew_cross },
		-- The third round (2026-12-26 night)
		-- Vanguard. Crescent Cut: a pale moon-blade sweeps across each of the three tiles in front (the stock white whirl goes)
		["Crescent Cut"] = { cast = NONE, effect = N.crescent_edge },
		-- Rally Cry (a help, small): a small red pennant snaps out above the shoulder of each person hastened
		["Rally Cry"] = { cast = NONE, effect = N.rally_pennant },
		-- Ranger. Ambush Shot: leaves thrown open as if a bush had burst, a black-steel broadhead in the gap
		["Ambush Shot"] = { effect = N.ambush_burst },
		-- Keen Sight (a help, small): a small gold eye opens above the head, glints, closes
		["Keen Sight"] = { cast = NONE, effect = N.keen_eye },
		-- Arcanist. Forked Arc: one bolt forks in two above the target, both tines stabbing in
		["Forked Arc"] = { effect = N.fork_arc },
		-- Mana Ward (a help, small): three panes of blue glass click together into a shield at the chest
		["Mana Ward"] = { effect = N.ward_glass },
		-- Mystic. Purify (a help, small): a clear drop and a ring of clean water washing down the body
		["Purify"] = { cast = NONE, effect = N.purify_wash },
	}
	for _, row in ipairs(SpireSpells.list) do
		for field, value in pairs(LOOKS[row.name] or {}) do
			row[field] = value or nil
		end
		LOOKS[row.name] = nil
	end
	assert(next(LOOKS) == nil, "Fable looks: no spell called " .. tostring(next(LOOKS)))
end
