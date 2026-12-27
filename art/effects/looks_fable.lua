-- Fable's spell looks (2026-12-25), waiting for Jay's yes: which new drawing each spell wears. Nothing in the game
-- reads this file. The filming server adds it to the end of its own copy of lib/spirebound/spells.lua
-- (FX_SP3=1 FX_LOOKS=looks_fable.lua); a batch he approves is written into the real table by hand and leaves this file.
-- Numbers: art/effects/hand/handfx.py FABLE (660 and up, in that order).
-- Never drawn (Tibia's own spells under a new name; list and Jay's words in art/effects/README.md): Mana Ward, Mist Veil,
-- Swift Foot, Gale Step, Camouflage, Challenge, the five Conjure Rune spells, the two Summons.
do
	local N = {}
	for i, name in ipairs({ "blossom_burst", "petal_pop", "winter_flake", "winter_gale", "winter_gale_b", "elder_tree", "elder_crown", "gold_leaves", "root_surge", "recoil_blast", "rally_pennant", "mercy_seal", "volley_pins", "fork_strike", "fork_tine_e", "fork_tine_ne", "fork_tine_n", "fork_tine_nw", "fork_tine_w", "fork_tine_sw", "fork_tine_s", "fork_tine_se", "hawk_shove_e", "hawk_shove_ne", "hawk_shove_n", "hawk_shove_nw", "hawk_shove_w", "hawk_shove_sw", "hawk_shove_s", "hawk_shove_se" }) do
		N[name] = 659 + i
	end
	local NONE = false
	-- A look for each way out of a tile, in the order the spell code reads them (row by row, north-west first; the
	-- middle is never asked for): (dy + 1) * 3 + dx + 2
	local function eight(stem)
		return { N[stem .. "nw"], N[stem .. "n"], N[stem .. "ne"], N[stem .. "w"], 0, N[stem .. "e"], N[stem .. "sw"], N[stem .. "s"], N[stem .. "se"] }
	end
	local LOOKS = {
		-- Waiting for Jay (2026-12-27). The Ranger's arrows are one family of our own (missiles 112, 116 to 118 and 120 to 124; Ambush Shot is folded into Piercing Shot and fires nothing).
		["Recoil Shot"] = { shoot = 112, effect = N.recoil_blast }, -- the heavy arrow; a hard white knock and driven air
		["Rapid Volley"] = { shoot = 116, effect = N.volley_pins, hitOnce = true }, -- five light quick arrows; five stings of steel light
		["Mercy Shot"] = { shoot = 117, effect = N.mercy_seal }, -- the pale arrow; the gold flash Jay accepted
		["Snare"] = { shoot = 118 }, -- the vine-bound barbed arrow (its noose is installed)
		["Tracker's Mark"] = { shoot = 120 }, -- the red-feathered arrow with a ribbon (its ribbon mark is installed)
		["Ricochet"] = { shoot = 121, rankShoots = { false, 122 } }, -- the steel arrow; gold-banded at rank 3
		["Piercing Shot"] = { rankShoots = { 123, 124 } }, -- the plain arrow grows a steel bodkin head at rank 2, a gold one at rank 3
		-- Hawk's Retreat (was Disengage): a wing-beat of hawk feathers shoves the way the Ranger goes, on the tile he
		-- leaves; Hawk's Path's own feathers where he lands
		["Hawk's Retreat"] = { cast = NONE, shoves = eight("hawk_shove_"), effect = SpireFx.HAWK_FEATHERS or 509 },
		-- Rally Cry (a help, small): the red pennant, a fifth larger, nothing at the heels
		["Rally Cry"] = { cast = NONE, effect = N.rally_pennant },
		-- Forked Arc: our lightning dart; where it lands one hard strike, and a fork thrown outward on each tile round it
		["Forked Arc"] = { shoot = 115, effect = N.fork_strike, fork = { share = 0.6, looks = { N.fork_tine_nw, N.fork_tine_n, N.fork_tine_ne, N.fork_tine_w, N.fork_tine_e, N.fork_tine_sw, N.fork_tine_s, N.fork_tine_se } } },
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
