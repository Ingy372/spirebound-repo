-- Fable's spell looks (2026-12-25), waiting for Jay's yes: which new drawing each spell wears. Nothing in the game
-- reads this file. The filming server adds it to the end of its own copy of lib/spirebound/spells.lua
-- (FX_SP3=1 FX_LOOKS=looks_fable.lua); a batch he approves is written into the real table by hand and leaves this file.
-- Numbers: art/effects/hand/handfx.py FABLE (660 and up, in that order).
-- Never drawn (Tibia's own spells under a new name; list and Jay's words in art/effects/README.md): Mana Ward, Mist Veil,
-- Swift Foot, Gale Step, Camouflage, Challenge, the five Conjure Rune spells, the two Summons.
do
	local N = {}
	for i, name in ipairs({ "blossom_burst", "petal_pop", "winter_flake", "winter_gale", "winter_gale_b", "elder_tree", "elder_crown", "gold_leaves", "root_surge", "fork_strike", "fork_tine_e", "fork_tine_ne", "fork_tine_n", "fork_tine_nw", "fork_tine_w", "fork_tine_sw", "fork_tine_s", "fork_tine_se", "pin_stand" }) do
		N[name] = 659 + i
	end
	local LOOKS = {
		-- Waiting for Jay (2026-12-27, second set)
		-- Pinning Shot (was Snare): one more arrow of the Ranger's family, a black-iron stake; where it lands it stands in the ground at the target's feet
		["Pinning Shot"] = { shoot = 118, effect = N.pin_stand },
		-- Arc Bolt (was Forked Arc): a tight streak of lightning; where it lands one hard strike, and a fork thrown outward on each tile round it
		["Arc Bolt"] = { shoot = 115, effect = N.fork_strike, fork = { share = 0.6, looks = { N.fork_tine_nw, N.fork_tine_n, N.fork_tine_ne, N.fork_tine_w, N.fork_tine_e, N.fork_tine_sw, N.fork_tine_s, N.fork_tine_se } } },
	}
	for _, row in ipairs(SpireSpells.list) do
		local look = LOOKS[row.name] or {}
		if look.rankShoots then -- what a signature spell fires at rank 2 and rank 3
			for i, shoot in ipairs(look.rankShoots) do
				if shoot and row.evolve and row.evolve[i] then
					row.evolve[i].shoot = shoot
				end
			end
			look.rankShoots = nil
		end
		for field, value in pairs(look) do
			row[field] = value or nil
		end
		LOOKS[row.name] = nil
	end
	assert(next(LOOKS) == nil, "Fable looks: no spell called " .. tostring(next(LOOKS)))
end
