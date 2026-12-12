-- The sword-skill fold (roadmap SK1, design docs/superpowers/specs/2026-12-11-sword-skills-shelved-design.md).
-- Sword skills are shelved (legacy/sword_skills). So that no class kills slower than it did with them, the damage they
-- dealt is folded into what a player still deals to monsters: the weapon's own hit and the class's attack spells are
-- multiplied by one number per class and level step. The numbers are in fold_data.lua, written by tools/balance.py
-- (the FOLD section), which also checks them; never edit them here. Applied in SpireProgress.onDealt (player hits on
-- monsters only; fights between players are not changed).
SpireFold = {}

-- Pure: the multiplier for a class (base vocation id) at a level. steps = { { fromLevel, multiplier }, ... } ascending.
function SpireFold.mult(vocBase, level, data)
	local steps = (data or SpireFoldData or {})[vocBase]
	local m = 1
	for _, s in ipairs(steps or {}) do
		if level >= s[1] then
			m = s[2]
		end
	end
	return m
end

-- Pure: the mana an attack spell gives back to this class (a Vanguard or Ranger casts more spells now that the free
-- sword skills no longer fill the gaps: measured, docs/playtests/measure/before_vs_after_first.md)
function SpireFold.manaBack(mana, vocBase, data)
	return math.floor((mana or 0) * ((data or SpireFoldMana or {})[vocBase] or 0))
end

-- Pure: a hit of this size, folded
function SpireFold.apply(amount, vocBase, level, data)
	return math.floor(amount * SpireFold.mult(vocBase, level, data) + 0.5)
end
