-- Fable's spell looks (2026-12-25), waiting for Jay's yes: which new drawing each spell wears. Nothing in the game
-- reads this file. The filming server adds it to the end of its own copy of lib/spirebound/spells.lua
-- (FX_SP3=1 FX_LOOKS=looks_fable.lua); a batch he approves is written into the real table by hand and leaves this file.
-- Numbers: art/effects/hand/handfx.py FABLE (510 and up, in that order).
do
	local N = {}
	for i, name in ipairs({ "blossom_burst", "petal_pop", "winter_flake", "winter_gale", "winter_gale_b", "elder_tree", "elder_crown", "gold_leaves", "root_surge", "spore_burst", "rending_tear", "recoil_blast", "snare_noose", "mark_ribbon", "sap_draw", "spring_lap", "bark_plates", "fern_curl", "shield_slam", "second_breath", "field_bandage", "cinder_pop", "mend_spark", "hail_shards", "dew_cross" }) do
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
		-- Tracker's Mark: a marking arrow with a long red ribbon streaming beside the quarry
		["Tracker's Mark"] = { effect = N.mark_ribbon },
		-- Mystic. Sapdrain: amber sap wells out of the target in beads and is drawn up and away
		["Sapdrain"] = { effect = N.sap_draw },
		-- Springtide (a buff, small): spring water wells round the feet of each person healed
		["Springtide"] = { effect = N.spring_lap },
		-- Barkskin (a buff, small): plates of bark clap on at the sides from the ground up, hold, flake away
		["Barkskin"] = { effect = N.bark_plates },
		-- Verdant Surge (a buff, small): a fiddlehead uncurls into one fern frond beside the feet
		["Verdant Surge"] = { cast = NONE, effect = N.fern_curl },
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
	}
	for _, row in ipairs(SpireSpells.list) do
		for field, value in pairs(LOOKS[row.name] or {}) do
			row[field] = value or nil
		end
		LOOKS[row.name] = nil
	end
	assert(next(LOOKS) == nil, "Fable looks: no spell called " .. tostring(next(LOOKS)))
end
