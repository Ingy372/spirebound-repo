-- Fable's spell looks (2026-12-25), waiting for Jay's yes: which new drawing each spell wears. Nothing in the game
-- reads this file. The filming server adds it to the end of its own copy of lib/spirebound/spells.lua
-- (FX_SP3=1 FX_LOOKS=looks_fable.lua); a batch he approves is written into the real table by hand and leaves this file.
-- Numbers: art/effects/hand/handfx.py FABLE (510 and up, in that order).
do
	local N = {}
	for i, name in ipairs({ "blossom_burst", "petal_pop", "winter_flake", "winter_gale", "winter_gale_b", "elder_tree", "elder_crown", "gold_leaves", "root_surge", "reed_splash", "rending_tear", "recoil_blast", "snare_noose", "scatter_stick_a", "scatter_stick_b", "mark_ribbon", "cinder_heart", "cinder_burst", "tempest_eye_00", "tempest_eye_01", "tempest_eye_10", "tempest_eye_11", "sap_draw", "spring_lap", "briar_a", "briar_b", "bark_plates", "thorn_tusks_a", "thorn_tusks_b", "vine_shoots", "mend_stitch", "fern_curl" }) do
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
		["Scatter Shot"] = { effects = { N.scatter_stick_a, N.scatter_stick_b } },
		-- Tracker's Mark: a marking arrow with a long red ribbon streaming beside the quarry
		["Tracker's Mark"] = { effect = N.mark_ribbon },
		-- Arcanist. Heart of Cinders: a black coal beats over the target for the two seconds, then splits into standing fire
		["Heart of Cinders"] = { warn = N.cinder_heart, effect = N.cinder_burst },
		-- Eye of the Tempest: a wheeling wall of cloud with an eye opens over the area before the lightning falls
		["Eye of the Tempest"] = { show = { { fx = N.tempest_eye_00, tiles = { { 0, 0 } } }, { fx = N.tempest_eye_01, tiles = { { 2, 0 } } }, { fx = N.tempest_eye_10, tiles = { { 0, 2 } } }, { fx = N.tempest_eye_11, tiles = { { 2, 2 } } } } },
		-- Mystic. Sapdrain: amber sap wells out of the target in beads and is drawn up and away
		["Sapdrain"] = { effect = N.sap_draw },
		-- Springtide (a buff, small): spring water wells round the feet of each person healed
		["Springtide"] = { effect = N.spring_lap },
		-- Bramble Patch: a low briar cane arches over each tile, hooked thorns and red hips (the second arrangement,
		-- briar_b, is drawn and waits: the ground spells show one picture on every tile today)
		["Bramble Patch"] = { effect = N.briar_a },
		-- Barkskin (a buff, small): plates of bark clap on at the sides from the ground up, hold, flake away
		["Barkskin"] = { effect = N.bark_plates },
		-- The Mystic's second batch. Thornfield: great hooked thorns drive up like tusks on each tile (two arrangements)
		["Thornfield"] = { cast = NONE, effects = { N.thorn_tusks_a, N.thorn_tusks_b } },
		-- Vinewall: bright green shoots and leaves burst out of the top and front of the game's own vine wall and are gone in a second
		["Vinewall"] = { effect = N.vine_shoots },
		-- Mass Mend (a buff, small): a needle of light draws three gold stitches across the chest
		["Mass Mend"] = { effect = N.mend_stitch },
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
