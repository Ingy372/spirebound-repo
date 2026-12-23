-- FB1: the Underkeep's Sluice Warden and Drain Matron (scripts/spirebound/underkeep_bosses.lua). Rule checks; the
-- played kills by test parties at level are tools/ai4_review.py --only UKBOSS.

SpireTest.add("FB1 the Sluice Warden's flood: two rows of three are water, and every tile is one step from a dry row", function()
	local U = SpireUkBoss
	SpireTest.eq(U ~= nil, true, "the Underkeep's boss rules are loaded")
	local c = Position(100, 100, 8)
	local open = function() return true end
	for roll = 0, 2 do
		local wet = {}
		for _, p in ipairs(U.floodTiles(c, U.FLOOD_RADIUS, roll, open)) do
			wet[p.y] = true
		end
		local rows, dry = 0, 0
		for y = c.y - U.FLOOD_RADIUS, c.y + U.FLOOD_RADIUS do
			rows = rows + 1
			if not wet[y] then
				dry = dry + 1
				SpireTest.eq(wet[y - 1] or wet[y + 1] or false, true, "a dry row sits between water rows (roll " .. roll .. ")")
			else
				SpireTest.eq(not wet[y - 1] or not wet[y + 1] or false, true, "a water row has a dry row next to it (roll " .. roll .. ")")
			end
		end
		SpireTest.eq(dry >= 4 and dry <= 5, true, dry .. " dry rows of " .. rows .. " (roll " .. roll .. ")")
	end
	local walls = U.floodTiles(c, 2, 1, function(p) return p.x ~= c.x end)
	for _, p in ipairs(walls) do
		SpireTest.eq(p.x ~= c.x, true, "no water on a blocked tile")
	end
end)

SpireTest.add("FB1 the Drain Matron's sickness bursts on the others within two tiles, never on the carrier", function()
	local U = SpireUkBoss
	local at = Position(50, 50, 8)
	local where = { Carrier = at, Near = Position(52, 49, 8), Far = Position(53, 50, 8), Below = Position(50, 50, 9) }
	local hit = U.burstVictims(at, "Carrier", where, U.BURST_RADIUS)
	SpireTest.eq(table.concat(hit, ","), "Near", "only the climber two tiles away is hit")
	SpireTest.eq(#U.burstVictims(at, "Carrier", { Carrier = at }, U.BURST_RADIUS), 0, "a lone climber is never hurt by it")
end)

SpireTest.add("FB1 both Underkeep bosses carry their fight, warn at least a second, and hit within the Floor 2 scale", function()
	local U = SpireUkBoss
	SpireTest.eq(U.WARN_MS >= 1000, true, "the warning is at least 1 s")
	for kind, d in pairs(U.DMG) do
		SpireTest.eq(d[1] < 0 and d[2] < d[1] and d[2] >= -320, true, kind .. " " .. d[1] .. " to " .. d[2])
	end
	SpireTest.eq(U.DMG.flood[2] > U.DMG.burst[2], true, "Wing 1's flood hits lighter than Wing 2's burst")
	for name, ev in pairs({ ["Sluice Warden"] = "SpireUkSluiceThink", ["Drain Matron"] = "SpireUkMatronThink" }) do
		local m = Game.createMonster(name, Position(WorldPoints.camp_wolf_copse.x, WorldPoints.camp_wolf_copse.y,
			WorldPoints.camp_wolf_copse.z), true, true)
		SpireTest.eq(m ~= nil, true, name .. " can be made")
		if m then
			local found = false
			for _, e in ipairs(m:getEvents(CREATURE_EVENT_THINK) or {}) do
				found = found or e == ev
			end
			SpireTest.eq(found, true, name .. " thinks with " .. ev)
			m:remove()
		end
	end
end)
