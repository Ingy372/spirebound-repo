-- Fable's spell looks (2026-12-25), waiting for Jay's yes: which new drawing each spell wears. Nothing in the game
-- reads this file. The filming server adds it to the end of its own copy of lib/spirebound/spells.lua
-- (FX_SP3=1 FX_LOOKS=looks_fable.lua); a batch he approves is written into the real table by hand and leaves this file.
-- Numbers: art/effects/hand/handfx.py FABLE (510 and up, in that order).
do
	local N = {}
	for i, name in ipairs({ "blossom_burst", "petal_pop", "leafwings", "winter_flake", "winter_gale", "winter_gale_b", "elder_tree",
		"elder_crown", "gold_leaves", "root_surge" }) do
		N[name] = 509 + i
	end
	local LOOKS = {
		-- Bloomburst: three blossoms open round the friend and one on each tile beside them, then all burst into petals
		["Bloomburst"] = { effect = N.blossom_burst, burstEffect = N.petal_pop },
		-- Rejuvenate: leaf-winged moths wind up round the friend
		["Rejuvenate"] = { effect = N.leafwings },
		-- Winter's Breath: a great ice flake over the caster shatters; snowy wind rolls outward and freezes the ground
		["Winter's Breath"] = { cast = N.winter_flake, effect = N.winter_gale, effects = { N.winter_gale, N.winter_gale_b } },
		-- Worldroot: a tree three tiles tall grows over the caster, roots heave round them, gold leaves fall on the healed
		["Worldroot"] = { cast = N.elder_tree, effect = N.gold_leaves,
			show = { { fx = N.elder_crown, at = "caster", tiles = { { 0, -1 } } }, { fx = N.root_surge, at = "caster", tiles = { { -1, 0 }, { 1, 0 }, { -1, 1 }, { 0, 1 }, { 1, 1 } }, ms = 150 } } },
	}
	for _, row in ipairs(SpireSpells.list) do
		for field, value in pairs(LOOKS[row.name] or {}) do
			row[field] = value or nil
		end
		LOOKS[row.name] = nil
	end
	assert(next(LOOKS) == nil, "Fable looks: no spell called " .. tostring(next(LOOKS)))
end
