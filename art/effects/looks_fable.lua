-- Fable's spell looks (2026-12-25), waiting for Jay's yes: which new drawing each spell wears. Nothing in the game
-- reads this file. The filming server adds it to the end of its own copy of lib/spirebound/spells.lua
-- (FX_SP3=1 FX_LOOKS=looks_fable.lua); a batch he approves is written into the real table by hand and leaves this file.
-- Numbers: art/effects/hand/handfx.py FABLE (510 and up, in that order).
-- Never drawn (Tibia's own spells under a new name; list and Jay's words in art/effects/README.md): Mana Ward, Mist Veil,
-- Swift Foot, Gale Step, Camouflage, Challenge, the five Conjure Rune spells, the two Summons.
do
	local N = {}
	for i, name in ipairs({ "blossom_burst", "petal_pop", "winter_flake", "winter_gale", "winter_gale_b", "elder_tree", "elder_crown", "gold_leaves", "root_surge", "seed_burst", "recoil_blast", "shield_slam", "rally_pennant", "fork_arc", "blink_fold", "hawk_feathers", "truesight_pierce", "force_pop", "dust_kick", "caltrops_a", "caltrops_b", "caltrops_c", "war_shout", "mercy_seal", "tail_gust", "lance_wake", "hymn_notes", "eagle_mark", "volley_pins", "empower_flare", "force_shards_a", "force_shards_b", "force_shards_c" }) do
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
		["Shield Bash"] = { shoot = 114, effect = N.shield_slam, impact2 = NONE }, -- 114: the shield itself, thrown forward (Jay, 2026-12-26)
		-- The third round (2026-12-26 night)
		-- Rally Cry (a help, small): a small red pennant snaps out above the shoulder of each person hastened
		["Rally Cry"] = { cast = NONE, effect = N.rally_pennant },
		-- Arcanist. Forked Arc: one bolt forks in two above the target, both tines stabbing in
		["Forked Arc"] = { shoot = 115, effect = N.fork_arc }, -- 115: our own lightning dart in place of the stock energy ball
		-- Movers, small and short (2026-12-26 late). The same picture where they leave and where they arrive.
		-- Arcanist. Blink: a thin upright seam of violet light opens into a narrow lens and snaps shut
		["Blink"] = { cast = N.blink_fold, effect = N.blink_fold },
		-- Ranger. Hawk's Path: a clap of wings and four barred hawk feathers left turning in the air
		["Hawk's Path"] = { cast = N.hawk_feathers, effect = N.hawk_feathers },
		-- The fourth round (2026-12-26 late): spells of ours learnt by level 60 that wore only stock pictures
		["Truesight Arrow"] = { effect = N.truesight_pierce }, -- a gold sighting ring snaps shut, a white needle through its middle
		["Repulse"] = { cast = N.force_pop, effect = N.force_shards_a, effects = { N.force_shards_a, N.force_shards_b, N.force_shards_c } }, -- one round ring of force on the Arcanist; three shard pictures laid round them so no two neighbours match
		["Disengage"] = { cast = N.dust_kick, effect = NONE }, -- (small) a fan of dust and two leaves where the Ranger kicked off
		["Caltrops"] = { cast = NONE, effect = N.caltrops_a, grounds = { N.caltrops_a, N.caltrops_b, N.caltrops_c }, bareCentre = true }, -- two dark iron caltrops a tile, three layouts, none under the Ranger
		["Intimidate"] = { cast = N.war_shout }, -- red arcs of sound thrown out from the Vanguard's mouth; the stun stars stay
		["Mercy Shot"] = { effect = N.mercy_seal }, -- one needle of pale light straight down, a gold flash at the heart
		["Tailwind"] = { cast = NONE, effect = N.tail_gust }, -- (small) three pale curls of air sweep past the feet
		["Lance Shot"] = { cast = NONE, effect = N.lance_wake }, -- a white slit torn across each tile the lance passes
		["Battle Hymn"] = { cast = NONE, effect = N.hymn_notes }, -- (small) red notes rise beside the shoulder
		["Eagle Eye"] = { cast = NONE, effect = N.eagle_mark }, -- (small) an eagle's head turns in, its eye flashes gold
		["Rapid Volley"] = { effect = N.volley_pins, hitOnce = true }, -- five arrows thud in and stand quivering (one picture)
		["Arcane Empower"] = { cast = NONE, effect = N.empower_flare }, -- (small) a wheel of violet light turns once
	}
	for _, row in ipairs(SpireSpells.list) do
		for field, value in pairs(LOOKS[row.name] or {}) do
			row[field] = value or nil
		end
		LOOKS[row.name] = nil
	end
	assert(next(LOOKS) == nil, "Fable looks: no spell called " .. tostring(next(LOOKS)))
end
