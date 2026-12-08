-- Round 5 of the Floor 2 walk (2026-12-08): a sentry holds its post (scripts/spirebound/monster_sentry.lua)
SpireTest.add("sentry habit: a Hill Cutthroat gives up a chase far from its post, never a fight in its face", function()
	SpireTest.eq(SpireSentry.giveUp(5, 3), false, "near its post it chases")
	SpireTest.eq(SpireSentry.giveUp(9, 4), true, "pulled past its leash it walks back")
	SpireTest.eq(SpireSentry.giveUp(12, 1), false, "but not while a climber stands next to it")
	local mt = MonsterType("Hill Cutthroat")
	SpireTest.eq(mt ~= nil, true, "the Hill Cutthroat exists")
end)

-- Round 6: the leash once called a method this engine lacks (Monster:clearTargetList) and stopped with a script error
-- every time; this checks the methods it calls on a real Hill Cutthroat
SpireTest.add("sentry habit: every engine method the leash calls exists on a real monster", function()
	local land = WorldPoints.floor2_landing
	local m = land and Game.createMonster("Hill Cutthroat", Position(land.x, land.y + 3, land.z), false, true)
	SpireTest.eq(m ~= nil, true, "a Hill Cutthroat can be made")
	if m then
		for _, f in ipairs({ "getSpawnPosition", "getTarget", "teleportTo", "removeTarget", "setFollowCreature" }) do
			SpireTest.eq(type(m[f]), "function", "the leash's " .. f .. " exists")
		end
		m:remove()
	end
end)
