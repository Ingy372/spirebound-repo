-- Shop finishers and Forked Arc's fork (Jay, 2026-12-27): the pure rules. The real kills and casts are played by
-- tools/loadtest.py review --only SH4 and --only SP4.
SpireTest.add("finisher: a fall is held until the picture strikes, never longer than a second", function()
	SpireTest.eq(SpireFinisher.holdFor({ land = 600 }), 600, "as long as the picture needs")
	SpireTest.eq(SpireFinisher.holdFor({ land = 4000 }), 1000, "never over a second")
	SpireTest.eq(SpireFinisher.holdFor({}), 500, "half a second when a picture does not say")
end)

SpireTest.add("spells: Forked Arc forks over the eight tiles around its target when the dart lands", function()
	local seen = {}
	for _, d in ipairs(SpireSpells.FORK_TILES) do
		seen[d[1] .. "," .. d[2]] = true
	end
	local n = 0
	for _ in pairs(seen) do n = n + 1 end
	SpireTest.eq(n, 8, "eight different tiles")
	SpireTest.eq(seen["0,0"], nil, "never the target's own")
	SpireTest.eq(SpireSpells.flightTime({ x = 0, y = 0 }, { x = 4, y = 0 }), 300, "four tiles take 0.3 s")
	SpireTest.eq(SpireSpells.flightTime({ x = 0, y = 0 }, { x = 0, y = 0 }), 0, "no flight on one spot")
	for _, row in ipairs(SpireSpells.list) do
		if row.name == "Forked Arc" then
			SpireTest.eq(row.fork ~= nil and row.chain == nil, true, "Forked Arc forks, it no longer jumps")
		end
		SpireTest.eq(row.name ~= "Disengage", true, "Disengage is Hawk's Retreat now")
	end
end)
