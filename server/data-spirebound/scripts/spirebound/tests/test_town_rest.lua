-- Resting in town heals (scripts/spirebound/town_rest.lua). The real game path (a hurt character standing in
-- Hearthgate's temple getting health and mana back) is played with tools/claude_play.py; see
-- docs/playtests/beta/first-hours-2026-12-22.md.
local function fakePlayer(tag, start)
	local store = { scoped = function(_, name) return kv.scoped("spiretest-townrest-" .. tag .. "-" .. name) end }
	local p = {}
	function p:kv() return store end
	local s = store:scoped("daily-reward")
	if start == nil then s:remove("streak") else s:set("streak", start) end
	return p, s
end

SpireTest.add("town rest: the streak gives health and mana regeneration in safe zones and nothing bigger", function()
	SpireTest.eq(SpireTownRest.STREAK >= DAILY_REWARD_HP_REGENERATION, true, "health comes back in a safe zone")
	SpireTest.eq(SpireTownRest.STREAK >= DAILY_REWARD_MP_REGENERATION, true, "mana comes back in a safe zone")
	SpireTest.eq(SpireTownRest.STREAK < DAILY_REWARD_STAMINA_REGENERATION, true, "no stamina, soul or double bonus")
end)

SpireTest.add("town rest: a new player (no streak), an old 0 and Canary's 7 all become the rest streak", function()
	for _, start in ipairs({ false, 0, 7 }) do
		local p, s = fakePlayer("s" .. tostring(start), start ~= false and start or nil)
		SpireTownRest.apply(p)
		SpireTest.eq(tonumber(s:get("streak")), SpireTownRest.STREAK, "streak after login from " .. tostring(start))
		s:remove("streak")
	end
end)
