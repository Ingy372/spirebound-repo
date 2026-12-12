-- The Twin Fang (DESIGN.md 5.6): the rare second-blade style, three holders a season. This file holds the pure rules;
-- scripts/spirebound/twin_fang.lua runs the trial, counts the kills and lands the off-hand strike.
-- Until 2026-12-11 these rules lived with the sword skills and the trial asked for 1,000 finished combos; sword skills
-- are shelved (legacy/sword_skills), so the trial asks for 1,000 monsters killed with a sword in hand and the
-- off-hand strike is the whole reward (design docs/superpowers/specs/2026-12-11-sword-skills-shelved-design.md).
-- R21 (Q18 assumed "style with a small edge"): the off-hand strike is 22% (was 50%), one-handed swords only, and the
-- trial is fought alone.
SpireTwinFang = { MAX_HOLDERS = 3, SWORD_SKILL = 80, KILLS = 1000, OFFHAND = 0.22, TRIAL_RADIUS = 8 }

-- Pure: does this hit earn the off-hand strike? facts = { sword, twoHanded, freeHand }
function SpireTwinFang.offhandAllowed(f)
	return f.sword == true and not f.twoHanded and f.freeHand == true
end

-- Pure: does this kill count toward the trial? kill = { vocationBase, sword, isMonster, isSummon, experience }
-- A Vanguard with a sword in hand, on a real monster (not a summon, not a training dummy).
function SpireTwinFang.killCounts(kill)
	return kill ~= nil and kill.vocationBase == 4 and kill.sword == true and kill.isMonster == true and not kill.isSummon
		and (kill.experience or 0) > 0
end

function SpireTwinFang.has(player)
	return player:kv():scoped("spirebound-twinfang"):get("holder") == true
end

function SpireTwinFang.kills(player)
	return player:kv():scoped("spirebound-twinfang"):get("kills") or 0
end

-- The sword in a player's hands, or nil
function SpireTwinFang.blade(player)
	for _, slot in ipairs({ CONST_SLOT_LEFT, CONST_SLOT_RIGHT }) do
		local item = player:getSlotItem(slot)
		if item and item:getType():getWeaponType() == WEAPON_SWORD then
			return item
		end
	end
	return nil
end

-- Pure: may this character take the trial?
function SpireTwinFang.eligible(baseVocation, swordSkill, kills, holders)
	if holders >= SpireTwinFang.MAX_HOLDERS then
		return false, "The trial is sealed until next season. Three already hold the Twin Fang."
	end
	if baseVocation ~= 4 then
		return false, "Only a Vanguard can hold two fangs."
	end
	if swordSkill < SpireTwinFang.SWORD_SKILL then
		return false, "Your sword fighting must reach " .. SpireTwinFang.SWORD_SKILL .. "."
	end
	if kills < SpireTwinFang.KILLS then
		return false, string.format("Defeat %d monsters with a sword in your hand first (%d so far).", SpireTwinFang.KILLS, kills)
	end
	return true
end
