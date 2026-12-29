-- The Proving (G2), first spells on the bar (G1) and the "you need a target" hint (G4). Grok playtest, 2026-11-24.
SpireTest.add("proving: the hall, the stone, three pits and Bramblejaw exist", function()
	for _, name in ipairs({ "proving_arrival", "proving_entry", "proving_skip" }) do
		if not WorldPoints[name] then
			error("missing map point " .. name)
		end
	end
	for i = 1, SpireProving.PITS do
		for _, part in ipairs({ "player", "boss", "nw", "se" }) do
			if not WorldPoints["proving_pit_" .. i .. "_" .. part] then
				error("pit " .. i .. " has no " .. part .. " point")
			end
		end
		local p = WorldPoints["proving_pit_" .. i .. "_player"]
		SpireTest.eq(SpireProving.pitAt(p), i, "the climber's spot is inside pit " .. i)
		SpireTest.eq(SpireProving.pitAt(WorldPoints["proving_pit_" .. i .. "_boss"]), i, "Bramblejaw's spot is inside pit " .. i)
	end
	SpireTest.eq(SpireProving.pitAt(WorldPoints.proving_arrival), nil, "the hall is not a pit")
	if not MonsterType("Bramblejaw") then
		error("Bramblejaw is not a monster")
	end
end)

SpireTest.add("proving: a pink and a blue portal always stand in the hall (Jay, 2026-12-28)", function()
	for name, id in pairs({ proving_entry = 12796, proving_skip = 1949 }) do
		local p = WorldPoints[name]
		local tile = p and Tile(Position(p.x, p.y, p.z))
		SpireTest.eq(tile ~= nil and tile:getItemById(id) ~= nil, true, name .. " has its portal")
	end
end)

SpireTest.add("proving: pits are handed out one climber each", function()
	SpireTest.eq(SpireProving.freePit({}, 3), 1, "empty: the first pit")
	SpireTest.eq(SpireProving.freePit({ [1] = {} }, 3), 2, "first taken: the second")
	SpireTest.eq(SpireProving.freePit({ [1] = {}, [3] = {} }, 3), 2, "a gap is reused")
	SpireTest.eq(SpireProving.freePit({ {}, {}, {} }, 3), nil, "all taken: wait")
end)

SpireTest.add("first spells: every path has an attack spell and a heal that exist", function()
	for voc, list in pairs(SpireClient.FIRST_SPELLS) do
		SpireTest.eq(#list, 2, "two first spells for vocation " .. voc)
		for _, words in ipairs(list) do
			local found = false
			for _, row in ipairs(SpireSpells.list or {}) do
				if row.words == words then
					found = true
				end
			end
			if not found then
				error("first spell '" .. words .. "' is not a Spirebound spell")
			end
		end
	end
end)

SpireTest.add("need a target: target spells are hinted, other words are not", function()
	SpireTest.eq(SpireSpells.isHinted(SpireSpells.hinted.frost, "frost strike"), true, "frost strike is a target spell")
	SpireTest.eq(SpireSpells.isHinted(SpireSpells.hinted.frost, "frost is cold"), false, "ordinary chat passes")
	SpireTest.eq(SpireSpells.isHinted(SpireSpells.hinted.dewfall, "dewfall"), false, "a heal needs no target")
end)

SpireTest.add("proving: Bramblejaw's stomp warns with the bosses' danger mark for 2.5 s and lands on the 3x3 (the lead, 2026-12-23)", function()
	SpireTest.eq(SpireProving.STOMP_WARN_MS, 2500, "a gentle 2.5 s warning")
	SpireTest.eq(SpireBoss.WARN_DANGER, SpireFx and SpireFx.BOSS_DANGER or SpireBoss.WARN_DANGER, "the same mark as every boss")
	local real, seen = SpireBoss.telegraph, nil
	SpireBoss.telegraph = function(id, spec) seen = spec end
	local ok, err = pcall(function()
		local c = WorldPoints["proving_pit_1_boss"]
		local boss = Game.createMonster("Bramblejaw", c, false, true)
		SpireTest.eq(boss ~= nil, true, "Bramblejaw made")
		SpireProving.stompNow(boss, {})
		boss:remove()
	end)
	SpireBoss.telegraph = real
	if not ok then error(err) end
	SpireTest.eq(seen ~= nil and #seen.danger == 9 and seen.ms == 2500 and seen.max == -SpireProving.STOMP_MAX, true, "the 3x3 marked, 2.5 s, its own damage")
end)
