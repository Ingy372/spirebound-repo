-- Roadmap ST1b: the style pieces ST1 simplified (style trees v2, sections 7.5-7.7, 9.2).

SpireTest.add("ST1b: the Path Trial's waves come from the floor that fits the level", function()
	SpireTest.eq(select(2, SpireCalling.wavesFor(20)), 1, "level 20: Floor 1's harder monsters")
	SpireTest.eq(select(2, SpireCalling.wavesFor(40)), 2, "level 40: Floor 2's")
	SpireTest.eq(select(2, SpireCalling.wavesFor(85)), 3, "level 85 (Mastery 20): Floor 3's")
	SpireTest.eq(select(2, SpireCalling.wavesFor(900)), 10, "beyond the top band: Floor 10's")
	for _, w in ipairs(SpireCalling.wavesFor(85)) do
		SpireTest.eq(MonsterType(w[1]) ~= nil, true, w[1] .. " exists")
	end
end)

SpireTest.add("ST1b: Hex Spread is the Spellbreaker's own area spell; Sundering Bolt marks one monster", function()
	local hex, bolt
	for _, row in ipairs(SpireSpells.list) do
		if row.name == "Hex Spread" then hex = row elseif row.name == "Sundering Bolt" then bolt = row end
	end
	SpireTest.eq(hex and hex.final, "spellbreaker", "Hex Spread belongs to the Spellbreaker")
	SpireTest.eq(hex and hex.hexMark.pct == 10 and hex.hexMark.count == 3, true, "a 10% mark on up to three")
	SpireTest.eq(bolt and bolt.vuln.pct == 20 and bolt.vuln.spread == nil, true, "Sundering Bolt: 20% on one, no spread")
end)

SpireTest.add("ST1b: a boss's marked hit with no Pathfinder near keeps its usual warning", function()
	SpireTest.eq(SpireBoss.markWarningMs({ Position(10, 10, 7) }, -100, -200), SpireBoss.telegraphMs(SpireBoss.warningMs(200), false), "no Pathfinder: the usual warning")
	SpireTest.eq(SpireBoss.telegraphMs(600, true) - SpireBoss.telegraphMs(600, false), SpireBoss.PATHFINDER_WARN_MS, "a Pathfinder near adds its share on top")
	SpireTest.eq(SpireBoss.PATHFINDER_WARN_MS, 300, "a Pathfinder adds 0.3 s")
end)
