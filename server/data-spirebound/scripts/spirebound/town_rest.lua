-- Resting in town heals (first-hours playtest, 2026-12-23: health and mana stayed at 111/170 and 20/75 for ten minutes
-- inside Hearthgate, relog or not, and came back as soon as the player left the walls).
--
-- Why: Canary only lets food regeneration work inside a protection zone when the player's daily-reward streak (the
-- player's stored value "daily-reward" / "streak") is at least 2 (health) and 3 (mana). Spirebound switches Canary's
-- daily-reward streak off at login (the Season Path replaces it), so the streak stayed 0 and no town, temple or depot
-- ever healed. Here every player's streak is set to 3 at login: health and mana come back in safe zones as in Tibia,
-- and none of the streak's bigger bonuses (stamina, soul, double regeneration: 4 and up) are given.
SpireTownRest = SpireTownRest or {}
SpireTownRest.STREAK = 3 -- DAILY_REWARD_MP_REGENERATION: health (2) and mana (3) regeneration in safe zones

function SpireTownRest.apply(player)
	local kv = player:kv():scoped("daily-reward")
	local have = tonumber(kv:get("streak")) or 0
	if have ~= SpireTownRest.STREAK then
		kv:set("streak", SpireTownRest.STREAK) -- also lowers an old 7 (Canary's Lua default) to the plain rest bonus
	end
	return SpireTownRest.STREAK
end

local login = CreatureEvent("SpireTownRestLogin")
function login.onLogin(player)
	SpireTownRest.apply(player)
	return true
end
login:register()
