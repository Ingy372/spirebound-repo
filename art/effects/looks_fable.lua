-- Fable's spell looks (2026-12-25), waiting for Jay's yes: which new drawing each spell wears. Nothing in the game
-- reads this file. The filming server adds it to the end of its own copy of lib/spirebound/spells.lua
-- (FX_SP3=1 FX_LOOKS=looks_fable.lua); a batch he approves is written into the real table by hand and leaves this file.
-- Numbers: art/effects/hand/handfx.py FABLE (510 and up, in that order).
do
	local N = {}
	for i, name in ipairs({ "blossom_burst", "petal_pop", "winter_flake", "winter_gale", "winter_gale_b", "elder_tree", "elder_crown", "gold_leaves", "root_surge", "spore_burst", "recoil_blast", "shield_slam", "rally_pennant", "fork_arc" }) do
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
	}
	for _, row in ipairs(SpireSpells.list) do
		for field, value in pairs(LOOKS[row.name] or {}) do
			row[field] = value or nil
		end
		LOOKS[row.name] = nil
	end
	assert(next(LOOKS) == nil, "Fable looks: no spell called " .. tostring(next(LOOKS)))
end
