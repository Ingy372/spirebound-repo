-- Fable's spell looks (2026-12-25), waiting for Jay's yes: which new drawing each spell wears. Nothing in the game
-- reads this file. The filming server adds it to the end of its own copy of lib/spirebound/spells.lua
-- (FX_SP3=1 FX_LOOKS=looks_fable.lua); a batch he approves is written into the real table by hand and leaves this file.
-- Numbers: art/effects/hand/handfx.py FABLE (660 and up, in that order).
-- Never drawn (Tibia's own spells under a new name; list and Jay's words in art/effects/README.md): Mana Ward, Mist Veil,
-- Swift Foot, Gale Step, Camouflage, Challenge, the five Conjure Rune spells, the two Summons.
do
	local N = {}
	for i, name in ipairs({ "blossom_burst", "petal_pop", "winter_flake", "winter_gale", "winter_gale_b", "elder_tree", "elder_crown", "gold_leaves", "root_surge" }) do
		N[name] = 659 + i
	end
	local LOOKS = {
		-- nothing is waiting for Jay just now (Pinning Shot and Arc Bolt were installed on 2026-12-27)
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
