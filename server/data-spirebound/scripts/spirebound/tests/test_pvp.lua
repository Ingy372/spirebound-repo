-- Roadmap 2.1 - 2.4: PvP rules (DESIGN.md 6).
SpireTest.add("pvp: zone tiers from the map", function()
	SpireTest.eq(SpirePvP.zoneAt(WorldPoints.temple_hearthgate), "town", "temple")
	SpireTest.eq(SpirePvP.zoneAt(WorldPoints.camp_starter_west), "guarded", "starter field")
	SpireTest.eq(SpirePvP.zoneAt(WorldPoints.apex_watchtower), "contested", "apex approach")
	SpireTest.eq(SpirePvP.zoneAt(WorldPoints.boss_room_floor1), "bossroom", "boss room")
	SpireTest.eq(SpirePvP.zoneAt(WorldPoints.camp_shard_fields), "open", "a normal camp")
end)

SpireTest.add("pvp: newbie and level-range protection", function()
	local function can(al, vl, zone, extra)
		local v = { level = vl, skull = SKULL_NONE }
		for k, x in pairs(extra or {}) do v[k] = x end
		return (SpirePvP.canAttack({ level = al, skull = SKULL_NONE }, v, zone))
	end
	-- Jay, 2026-11-29: protected below level 20 on Floor 1 (was 50), opt-out from level 10
	SpireTest.eq(SpirePvP.protectedBelow(), 20, "Floor 1: protected below level 20")
	SpireTest.eq(can(200, 15, "contested"), false, "level 15 is protected")
	SpireTest.eq(can(15, 200, "contested"), false, "a level 15 can't attack either")
	SpireTest.eq(can(60, 15, "bossroom"), false, "QA7 (Q82): a level 15 is protected in boss rooms too")
	SpireTest.eq(can(15, 60, "bossroom"), false, "and can't attack there either")
	SpireTest.eq(can(25, 25, "bossroom"), false, "Jay, 2026-12-22: no PvP inside a boss room, not even two level 25s")
	SpireTest.eq((SpirePvP.canAttack({ level = 25, skull = SKULL_NONE, zone = "bossroom" }, { level = 25, skull = SKULL_NONE }, "open")), false,
		"nor from inside one to someone outside")
	SpireTest.eq(can(40, 30, "contested"), true, "a level 30 is no longer protected (was below 50)")
	SpireTest.eq(can(30, 15, "contested", { optedOut = true }), true, "a level 15 who chose to fight can be attacked")
	SpireTest.eq(can(30, 9, "contested", { optedOut = true }), false, "below level 10 opting out does nothing")
	-- RV6: the first 2 hours of play protect at any level, boss rooms included
	SpireTest.eq(can(200, 190, "bossroom", { playSeconds = 3600 }), false, "a new climber (1 hour played) is protected even in a boss room")
	SpireTest.eq(can(200, 190, "contested", { playSeconds = 7199 }), false, "and on Contested ground")
	SpireTest.eq(can(200, 190, "contested", { playSeconds = 7200 }), true, "from 2 hours of play, no longer")
	SpireTest.eq(can(200, 190, "contested", { playSeconds = 600, aidedSkull = true }), true, "healing a murderer drops it")
	SpireTest.eq((SpirePvP.canAttack({ level = 200, skull = SKULL_NONE, playSeconds = 60 }, { level = 190, skull = SKULL_NONE }, "bossroom")), false, "a new climber can't attack either")
	SpireTest.eq(can(200, 139, "open"), false, "level 200 can't start on 139")
	SpireTest.eq(can(200, 140, "open"), true, "140 is in range")
	SpireTest.eq(can(200, 139, "open", { attackedMeRecently = true }), true, "can fight back")
	SpireTest.eq(can(200, 139, "open", { skull = SKULL_RED }), true, "murderers are never protected")
	SpireTest.eq(can(200, 100, "contested"), true, "no level range in Contested")
	SpireTest.eq(can(200, 150, "town"), false, "never in town")
	SpireTest.eq(can(200, 150, "open", { sanctuaryVsMyGuild = true }), false, "sanctuary")
end)

SpireTest.add("pvp: unjust kill weights and skulls", function()
	SpireTest.eq(SpirePvP.unjustWeight(100, 90, "open", false), 1, "normal")
	SpireTest.eq(SpirePvP.unjustWeight(100, 90, "guarded", false), 3, "guarded counts triple")
	SpireTest.eq(SpirePvP.unjustWeight(100, 60, "open", false), 2, "bully doubles")
	SpireTest.eq(SpirePvP.unjustWeight(100, 90, "open", true), 2, "death game victim doubles")
	SpireTest.eq(SpirePvP.unjustWeight(100, 90, "contested", false), 0, "contested never counts")
	local now = 10000000
	local function frags(n, age)
		local t = {}
		for i = 1, n do table.insert(t, { t = now - age, w = 1 }) end
		return t
	end
	SpireTest.eq(SpirePvP.skullFor(frags(2, 100), now), nil, "2 kills today: no red")
	SpireTest.eq(SpirePvP.skullFor(frags(3, 100), now), SKULL_RED, "3 today: red")
	SpireTest.eq(SpirePvP.skullFor(frags(5, 3 * 86400), now), SKULL_RED, "5 this week: red")
	SpireTest.eq(SpirePvP.skullFor(frags(6, 100), now), SKULL_BLACK, "6 today: black")
	SpireTest.eq(SpirePvP.skullFor(frags(4, 40 * 86400), now), nil, "old kills expire")
	SpireTest.eq(SpirePvP.deathLossMultiplier(SKULL_RED), 2, "red death costs double")
end)

SpireTest.add("pvp: outnumbered shield and guild sanctuary", function()
	SpireTest.eq(SpirePvP.outnumberedReduction(2), 0, "2 attackers: fair fight")
	SpireTest.eq(SpirePvP.outnumberedReduction(3), 10, "3 attackers")
	SpireTest.eq(SpirePvP.outnumberedReduction(4), 20, "4 attackers")
	SpireTest.eq(SpirePvP.outnumberedReduction(10), 40, "capped at 40%")
	local now = 100000
	SpireTest.eq(SpirePvP.sanctuaryDue({ now - 100 }, now), false, "one kill")
	SpireTest.eq(SpirePvP.sanctuaryDue({ now - 100, now - 5 * 3600 }, now), true, "two kills in 6 hours")
	SpireTest.eq(SpirePvP.sanctuaryDue({ now - 100, now - 7 * 3600 }, now), false, "outside the window")
	SpireTest.eq(SpirePvP.cursor(SKULL_NONE), "green", "clean cursor")
	SpireTest.eq(SpirePvP.cursor(SKULL_WHITE), "orange", "aggressor cursor")
end)
