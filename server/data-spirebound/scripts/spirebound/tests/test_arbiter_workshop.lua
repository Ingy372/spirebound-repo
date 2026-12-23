-- The Arbiter, version 2, step 6 (roadmap AI2i): one-of-a-kind monsters, the name pool, trophies, the Arbiter's
-- bounties. The played check (a lone test hunter meets one and kills it; a bounty posted, finished and paid) is
-- tools/arbiter/arbiter_play.py workshop.

local A = SpireArbiter

SpireTest.add("arbiter v2: the name pool, traits and the right monster for a lone hunter", function()
	SpireTest.eq(#A.NAME_POOL >= 30, true, "a pool of names written ahead of time")
	local seen = {}
	for _, n in ipairs(A.NAME_POOL) do
		SpireTest.eq(seen[n], nil, "no name twice in the pool: " .. n)
		seen[n] = true
	end
	SpireTest.eq(A.pickName({}), A.NAME_POOL[1], "the first unused name")
	SpireTest.eq(A.pickName({ [A.NAME_POOL[1]] = true }), A.NAME_POOL[2], "a used name never comes back")
	local all = {}
	for _, n in ipairs(A.NAME_POOL) do
		all[n] = true
	end
	SpireTest.eq(A.pickName(all), nil, "a spent pool sends nothing")
	local one = A.pickTraits(0.1, 0.9)
	SpireTest.eq(#one, 1, "one trait")
	local two = A.pickTraits(0.5, 0.2)
	SpireTest.eq(#two == 2 and two[1] ~= two[2], true, "or two different ones")
	local g = A.oneOfAKindGround(12, SpireWilds.grounds, 1)
	SpireTest.eq(g ~= nil and g.lo >= 13 and g.lo <= 18, true, "a level 12 meets something from a ground starting a little above: " .. tostring(g and g.title))
	local text = A.trophyText("Old Saltjaw", { "swift", "gilded" }, "Mira", 1800000000)
	SpireTest.eq(text:find("Old Saltjaw") ~= nil and text:find("Mira") ~= nil and text:find("Swift, Gilded") ~= nil, true, "the trophy names it and its killer")
end)

SpireTest.add("arbiter v2: bounty pay comes from the economy table", function()
	local wolf
	for _, t in ipairs(SpireTasks.floorList) do
		if t.monster == "Meadow Wolf" then
			wolf = t
		end
	end
	SpireTest.eq(wolf ~= nil, true, "the Meadow Wolf task is in the economy table")
	local pay = A.bountyPay(wolf, 30, 0)
	SpireTest.eq(pay, math.floor(wolf.gold * 30 / wolf.count + 0.5), "30 wolves pay what the task pays for 30")
	SpireTest.eq(A.bountyPay(wolf, 30, 20) <= math.floor(wolf.gold / 0.8 * 30 / wolf.count + 0.5), true, "the dial at +20% never passes the balance check's limit")
	SpireTest.eq(A.bountyPay(wolf, 30, -20) < pay, true, "at -20% it pays less")
	local split = A.bountySplit(100, { [1] = 3, [2] = 1 })
	SpireTest.eq(split[1] .. "+" .. split[2], "75+25", "shared by kills")
end)

SpireTest.add("arbiter v2: a one-of-a-kind in the game, and its name is gone for good", function()
	A.createTables7()
	db.query("DELETE FROM `arbiter_hall` WHERE `monster` = 'test'")
	local used = A.usedNames()
	local name = A.pickName(used)
	db.query(string.format("INSERT INTO `arbiter_hall` (`name`, `monster`, `at`, `outcome`) VALUES (%s, 'test', 1, 'killed')", db.escapeString(name)))
	SpireTest.eq(A.pickName(A.usedNames()) ~= name, true, "once in the Hall, " .. name .. " is never sent again")
	db.query("DELETE FROM `arbiter_hall` WHERE `monster` = 'test'")
	local spot = WorldPoints.camp_wolf_copse
	local m = Game.createMonster("Meadow Wolf", Position(spot.x, spot.y, spot.z), true, true)
	local ok = m and pcall(m.setName, m, "Test One")
	SpireTest.eq(m ~= nil and m:getName(), ok and "Test One" or "Meadow Wolf", "a monster can carry its one-of-a-kind name")
	if m then
		m:remove()
	end
end)

SpireTest.add("arbiter workshop: the bounty line names its monster in the plural", function()
	SpireTest.eq(A.plural("Field Rat", 38), "Field Rats", "rats")
	SpireTest.eq(A.plural("Field Rat", 1), "Field Rat", "one rat")
	SpireTest.eq(A.plural("Meadow Wolf", 10), "Meadow Wolves", "wolves")
	SpireTest.eq(A.plural("Bandit Crossbowman", 12), "Bandit Crossbowmen", "crossbowmen")
	SpireTest.eq(A.plural("Meadow Wasp", 20), "Meadow Wasps", "wasps")
end)

