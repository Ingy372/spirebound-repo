-- Fable's spell looks (2026-12-25), waiting for Jay's yes: which new drawing each spell wears. Nothing in the game
-- reads this file. The filming server adds it to the end of its own copy of lib/spirebound/spells.lua
-- (FX_SP3=1 FX_LOOKS=looks_fable.lua); a batch he approves is written into the real table by hand and leaves this file.
-- Numbers: art/effects/hand/handfx.py FABLE (510 and up, in that order).
do
	local N = {}
	for i, name in ipairs({ "blossom_burst", "petal_pop", "leafwings", "winter_flake", "winter_gale", "winter_gale_b", "elder_tree", "elder_crown", "gold_leaves", "root_surge", "green_bloom", "red_burst_a", "red_burst_b", "red_burst_c", "root_clasp", "winter_storm_00", "winter_storm_01", "winter_storm_02", "winter_storm_10", "winter_storm_11", "winter_storm_12", "winter_storm_20", "winter_storm_21", "winter_storm_22", "hearth_pop", "reed_splash", "bolt_punch", "spear_dust", "rending_saw", "twin_thunk", "sunder_break", "sunder_gather" }) do
		N[name] = 509 + i
	end
	local NONE = false
	local LOOKS = {
		-- Bloomburst (round 2): small green flowers at the friend's feet (the heal); on the eight tiles round them green
		-- shoots, then red flowers that burst as the hit lands. Three arrangements so neighbours differ.
		["Bloomburst"] = { effect = N.green_bloom, burstEffects = { N.red_burst_a, N.red_burst_b, N.red_burst_c }, burstDelay = 400 },
		-- Rejuvenate: leaf-winged moths wind up round the friend, below the name
		["Rejuvenate"] = { effect = N.leafwings },
		-- Winter's Breath (round 2): one storm drawn whole and shown as nine pieces round the caster
		["Winter's Breath"] = { cast = NONE, effect = NONE,
			show = { { fx = N.winter_storm_00, at = "caster", tiles = { { -2, -2 } } }, { fx = N.winter_storm_01, at = "caster", tiles = { { 0, -2 } } }, { fx = N.winter_storm_02, at = "caster", tiles = { { 2, -2 } } }, { fx = N.winter_storm_10, at = "caster", tiles = { { -2, 0 } } }, { fx = N.winter_storm_11, at = "caster", tiles = { { 0, 0 } } }, { fx = N.winter_storm_12, at = "caster", tiles = { { 2, 0 } } }, { fx = N.winter_storm_20, at = "caster", tiles = { { -2, 2 } } }, { fx = N.winter_storm_21, at = "caster", tiles = { { 0, 2 } } }, { fx = N.winter_storm_22, at = "caster", tiles = { { 2, 2 } } } } },
		-- Worldroot (round 2, a buff, so small): thin roots curl round the feet of each person healed, with a gold glint
		["Worldroot"] = { cast = NONE, effect = N.root_clasp },
		-- Floor 1 samples, one attack for each of the other classes (missiles: handfx.py NEW_MISSILES, 109 and 113)
		-- Rending Blow: a serrated edge dragged across the target and a ragged wound that drips; no steel arc, no stock blood
		["Rending Blow"] = { effect = N.rending_saw, impact2 = NONE },
		-- Double Nock: two arrows fly one after the other (the bow's own arrow) and stand side by side in the target
		["Double Nock"] = { shoot = 109, effect = N.twin_thunk, hitOnce = true },
		-- Sundering Bolt: sparks gather on the caster, a jagged bolt flies, a shell of violet glass round the target splits
		["Sundering Bolt"] = { cast = N.sunder_gather, shoot = 113, effect = N.sunder_break },
	}
	for _, row in ipairs(SpireSpells.list) do
		for field, value in pairs(LOOKS[row.name] or {}) do
			row[field] = value or nil
		end
		LOOKS[row.name] = nil
	end
	assert(next(LOOKS) == nil, "Fable looks: no spell called " .. tostring(next(LOOKS)))
end
