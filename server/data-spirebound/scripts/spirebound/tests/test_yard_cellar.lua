-- NR6 (a): the Arrival Yard's rat cellar must not kill a careful newcomer (the yard is the tutorial). These pin the
-- numbers the real fights were measured with (tools/loadtest.py review --only NR6: a classless level 1 with the
-- practice club, in offensive mode, held the safe doorway for 4 minutes against the real rats: 36 rats beaten, 20
-- damage taken in all, lowest health 134 of 150). If one of these changes, measure the cellar again.

SpireTest.add("NR6: the cellar's numbers stay where the careful newcomer was measured", function()
	local rat = MonsterType("Pen Rat")
	SpireTest.eq(rat ~= nil and rat:maxHealth(), 12, "a Pen Rat has 12 health")
	local hits = 0
	for _, a in ipairs(rat:getAttackList() or {}) do
		hits = math.max(hits, math.abs(a.minDamage or a.minCombatValue or 0), math.abs(a.maxDamage or a.maxCombatValue or 0))
	end
	SpireTest.eq(hits <= 3, true, "and bites for at most 3 (" .. hits .. ")")
	SpireTest.eq(ItemType(3270):getAttack() >= 7 and ItemType(3270):getDefense() >= 7, true, "the practice club: attack 7, defence 7")
	local nw, se = WorldPoints.tutorial_cellar_nw, WorldPoints.tutorial_cellar_se
	local rats = 0
	for _, c in ipairs(Game.getSpectators(Position((nw.x + se.x) / 2, (nw.y + se.y) / 2, nw.z), false, false, 14, 14, 8, 8) or {}) do
		if c:isMonster() and c:getName() == "Pen Rat" then
			rats = rats + 1
		end
	end
	SpireTest.eq(rats <= 13, true, "at most 13 rats in the cellar at once (" .. rats .. " now)")
	local door = Tile(WorldPoints.tutorial_cellar_door)
	SpireTest.eq(door ~= nil and door:hasFlag(TILESTATE_PROTECTIONZONE), true, "the stair room's doorway is safe: a hurt newcomer can step back")
	SpireTest.eq(Vocation(0):getHealthGainAmount() >= 1, true, "a classless character does heal (slowly)")
end)
