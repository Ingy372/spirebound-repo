-- Fable's spell looks (2026-12-25), waiting for Jay's yes: which new drawing each spell wears. Nothing in the game
-- reads this file. The filming server adds it to the end of its own copy of lib/spirebound/spells.lua
-- (FX_SP3=1 FX_LOOKS=looks_fable.lua); a batch he approves is written into the real table by hand and leaves this file.
-- Numbers: art/effects/hand/handfx.py FABLE (510 and up, in that order).
do
	local N = {}
	for i, name in ipairs({ "blossom_burst", "petal_pop", "winter_flake", "winter_gale", "winter_gale_b", "elder_tree", "elder_crown", "gold_leaves", "root_surge", "spore_burst", "rending_tear", "recoil_blast", "snare_noose", "scatter_stick_a", "scatter_stick_b", "mark_ribbon", "cinder_heart", "cinder_burst", "tempest_bolt", "sap_draw", "spring_lap", "briar_a", "briar_b", "briar_c", "bark_plates", "needle_thorns_a", "needle_thorns_b", "vine_shoots", "mend_cross", "fern_curl", "scatter_more", "scatter_most" }) do
		N[name] = 509 + i
	end
	local NONE = false
	local LOOKS = {
		-- Floor 1 sample still waiting (the approved looks are in the real table since 2026-12-26)
		-- Rending Blow: a serrated edge dragged across the target and a ragged wound that drips; no steel arc, no stock blood
		["Rending Blow"] = { effect = N.rending_tear, impact2 = NONE },
		-- The next samples (2026-12-26), one item each on the approvals page
		-- Ranger. Recoil Shot: a hard white knock and tongues of driven air thrown outward
		["Recoil Shot"] = { effect = N.recoil_blast },
		-- Snare: a rope noose jerks shut round the legs on a line to a stake
		["Snare"] = { effect = N.snare_noose },
		-- Scatter Shot: short arrows stand in the ground on each tile and shiver (two arrangements)
		["Scatter Shot"] = { effects = { N.scatter_stick_a, N.scatter_stick_b }, evolve = { { impact2 = N.scatter_more }, { impact2 = N.scatter_most } } },
		-- Tracker's Mark: a marking arrow with a long red ribbon streaming beside the quarry
		["Tracker's Mark"] = { effect = N.mark_ribbon },
		-- Arcanist (second drawings, 2026-12-26). Heart of Cinders: an ember swells into a beating coal for the two seconds
		-- of the charge until light breaks out of it, then a flash, a ball of fire and a ring thrown out. No fire missile
		-- flies in at the end: the coal itself goes off.
		-- The burst is sent a moment after the hit (as a second look): sent in the same instant as the hit, the client showed
		-- only the game's own fire and never the burst (filmed twice, 2026-12-26).
		["Heart of Cinders"] = { warn = N.cinder_heart, effect = NONE, impact2 = N.cinder_burst, rankDelay = 100, shoot = NONE },
		-- Eye of the Tempest: the client's own storm cloud (effect 188, by number, nothing copied) nine times over the
		-- area, from the middle outward, and our lightning in that cloud's white, cyan and blue. No violet anywhere.
		["Eye of the Tempest"] = { cast = NONE, warn = NONE, effect = N.tempest_bolt, show = { { fx = CONST_ME_STORM, tiles = { { 1, 1 } } }, { fx = CONST_ME_STORM, ms = 120, tiles = { { -1, 1 }, { 3, 1 }, { 1, -1 }, { 1, 3 } } }, { fx = CONST_ME_STORM, ms = 240, tiles = { { -1, -1 }, { 3, -1 }, { -1, 3 }, { 3, 3 } } } } },
		-- Mystic. Sapdrain: amber sap wells out of the target in beads and is drawn up and away
		["Sapdrain"] = { effect = N.sap_draw },
		-- Springtide (a buff, small): spring water wells round the feet of each person healed
		["Springtide"] = { effect = N.spring_lap },
		-- Bramble Patch (second drawing): a low thicket of briar on each tile, a loop of one second, three thickets laid
		-- so that no tile has the same one beside it (needs `grounds` in runZone: a list read through tileLook)
		["Bramble Patch"] = { effect = N.briar_a, grounds = { N.briar_a, N.briar_b, N.briar_c } },
		-- Barkskin (a buff, small): plates of bark clap on at the sides from the ground up, hold, flake away
		["Barkskin"] = { effect = N.bark_plates },
		-- The Mystic's second batch. Thornfield (second drawing): long needle thorns stab out of a knot of green vine
		-- in a fan, white points, red roots (two arrangements); nothing is drawn where the Mystic stands
		["Thornfield"] = { cast = NONE, effects = { N.needle_thorns_a, N.needle_thorns_b } },
		-- Vinewall: bright green shoots and leaves burst out of the top and front of the game's own vine wall and are gone in a second
		["Vinewall"] = { effect = N.vine_shoots },
		-- Mass Mend (a buff, small; second drawing): a bold green health cross pops up at the chest, lifts and breaks into sparks
		["Mass Mend"] = { cast = NONE, effect = N.mend_cross },
		-- Verdant Surge (a buff, small): a fiddlehead uncurls into one fern frond beside the feet
		["Verdant Surge"] = { cast = NONE, effect = N.fern_curl },
	}
	for _, row in ipairs(SpireSpells.list) do
		for field, value in pairs(LOOKS[row.name] or {}) do
			row[field] = value or nil
		end
		LOOKS[row.name] = nil
	end
	assert(next(LOOKS) == nil, "Fable looks: no spell called " .. tostring(next(LOOKS)))
end
