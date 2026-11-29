-- The Arbiter (docs/superpowers/specs/2026-11-29-arbiter-design.md): protection math, the watch, the director's limits,
-- and the real path: an order in the database is refused or carried out by the director, which really spawns the
-- event's monsters on the map and records it in the ledger.

local A = SpireArbiter

SpireTest.add("arbiter: protection is level 20 on Floor 1 and grows with the floors (Jay, 2026-11-29)", function()
	SpireTest.eq(A.protectedBelow(SpireWilds.grounds, 1), 20, "Floor 1: below 20")
	local high = { { id = "f9_x", hi = 240 }, { id = "f9_y", hi = 300 } }
	SpireTest.eq(A.protectedBelow(high, 9), 75, "a floor whose top level is 300: below 75")
	SpireTest.eq(A.protectedBelow(high, 2), 20, "never below 20")
	SpireTest.eq(SpirePvP.isProtected(19, false, 20), true, "a level 19 is protected")
	SpireTest.eq(SpirePvP.isProtected(15, true, 20), false, "a level 15 who chose to fight is not")
	SpireTest.eq(SpirePvP.isProtected(9, true, 20), true, "below level 10 opting out does nothing")
	SpireTest.eq(SpirePvP.isProtected(20, false, 20), false, "level 20 is past the protected levels")
end)

SpireTest.add("arbiter: preying on new players and the watch list", function()
	SpireTest.eq(A.isNewPlayer(20, 20), true, "level 20 is a new player on Floor 1")
	SpireTest.eq(A.isNewPlayer(26, 20), true, "so is 26 (Jay: the first 5-7 levels)")
	SpireTest.eq(A.isNewPlayer(27, 20), false, "27 is not")
	SpireTest.eq(A.isPreying(30, 22, "open", true, 20), true, "a level 30 killing a level 22 unjustly is preying")
	SpireTest.eq(A.isPreying(26, 22, "open", true, 20), false, "a fair fight (less than 30% above) is not")
	SpireTest.eq(A.isPreying(30, 22, "open", false, 20), false, "a justified kill is not")
	SpireTest.eq(A.isPreying(30, 22, "contested", true, 20), false, "Contested ground is not")
	SpireTest.eq(A.isPreying(40, 30, "open", true, 20), false, "a level 30 victim is not new")
	local t = 1000000
	local kills = {
		{ at = t - 100, killer = "Ash", guild = "Red Hand" }, { at = t - 200, killer = "Ash", guild = "Red Hand" },
		{ at = t - 300, killer = "Ash", guild = "Red Hand" }, { at = t - 400, killer = "Bo", guild = "Red Hand" },
		{ at = t - 500, killer = "Bo", guild = "Red Hand" }, { at = t - 600, killer = "Cy", guild = "Red Hand" },
		{ at = t - 90000, killer = "Dee", guild = "" }, { at = t - 100, killer = "Dee", guild = "" },
	}
	local players, guilds = A.predators(kills, t)
	SpireTest.eq(players.Ash, 3, "three preying kills in a day: a predator")
	SpireTest.eq(players.Bo, nil, "two are not")
	SpireTest.eq(players.Dee, nil, "kills older than a day don't count")
	SpireTest.eq(guilds["Red Hand"], 6, "six by three members: a predator guild")
end)

SpireTest.add("arbiter: the director's hard limits", function()
	local t = 2000000
	local s = { now = t, online = 5, history = {}, running = false, groundOk = function(g) return g == "boar_meadow" end }
	SpireTest.eq((A.check({ kind = "frenzy", ground = "boar_meadow" }, s)), true, "a Frenzy at Boar Meadow may run")
	SpireTest.eq((A.check({ kind = "meteor", ground = "boar_meadow" }, s)), false, "nothing outside the catalogue")
	SpireTest.eq((A.check({ kind = "frenzy", ground = "the_moon" }, s)), false, "only real grounds")
	SpireTest.eq((A.check({ kind = "frenzy", ground = "boar_meadow", text = string.rep("x", 200) }, s)), false, "announcements stay short")
	s.running = true
	SpireTest.eq((A.check({ kind = "frenzy", ground = "boar_meadow" }, s)), false, "one event at a time")
	s.running, s.online = false, 2
	SpireTest.eq((A.check({ kind = "incursion", ground = "boar_meadow" }, s)), false, "level 3 needs 3 players online")
	s.online = 5
	s.history = { { at = t - 20 * 60, level = 2, kind = "frenzy" } }
	SpireTest.eq((A.check({ kind = "fishing" }, s)), false, "30 minutes between events")
	s.history = { { at = t - 40 * 60, level = 2, kind = "frenzy" } }
	SpireTest.eq((A.check({ kind = "fishing" }, s)), true, "after 30 minutes, a level 2 may follow")
	s.history = { { at = t - 60 * 60, level = 3, kind = "incursion" } }
	SpireTest.eq((A.check({ kind = "champion", ground = "boar_meadow" }, s)), false, "two hours between level-3 events")
	SpireTest.eq((A.check({ kind = "frenzy", ground = "boar_meadow" }, s)), true, "but a level 2 may run an hour after a level 3")
	SpireTest.eq(A.groundAllowed(A.ground("starter_west"), 3), false, "no level-3 events on the starter grounds")
	SpireTest.eq(A.groundAllowed(A.ground("starter_west"), 2), true, "a Frenzy there is fine")
	SpireTest.eq(A.cleanText("  The Spire\nstirs  "), "The Spire stirs", "announcements are cleaned")
	SpireTest.eq(A.clampChance(0.5), A.NOTICED.chanceMax, "the helper can't make Noticed too generous")
	SpireTest.eq(A.clampChance(0), A.NOTICED.chanceMin, "or switch it off")
end)

SpireTest.add("arbiter: Noticed picks a rare just above the player and only for lone hunters", function()
	local r = A.noticedRoamer(SpireRoamers.list(), 12)
	SpireTest.eq(r and r.id, "pale_stag", "a level 12 meets the Pale Stag (levels 14-24): just outside their ability")
	r = A.noticedRoamer(SpireRoamers.list(), 8)
	SpireTest.eq(r and r.id, "frenzied_boar", "a level 8 meets the Frenzied Boar")
	local t, d = 3000000, 34
	local p = { level = 15, zone = "open", guarded = false, aloneSince = t - 11 * 60, lastFight = t - 60 }
	SpireTest.eq(A.noticedEligible(p, t, d), true, "alone 11 minutes, fighting: eligible")
	p.aloneSince = t - 5 * 60
	SpireTest.eq(A.noticedEligible(p, t, d), false, "alone only 5 minutes: not yet")
	p.aloneSince, p.lastFight = t - 20 * 60, t - 20 * 60
	SpireTest.eq(A.noticedEligible(p, t, d), false, "standing still (no fight for 20 minutes): no")
	p.lastFight, p.zone = t - 60, "guarded"
	SpireTest.eq(A.noticedEligible(p, t, d), false, "not on the Guarded land by town")
	p.zone, p.lastNoticedDay = "open", d
	SpireTest.eq(A.noticedEligible(p, t, d), false, "once a day")
	-- the real roamer comes out at the spot Noticed would use
	local spot = WorldPoints.camp_wolf_copse
	local m = SpireRoamers.spawn("pale_stag", nil, Position(spot.x, spot.y, spot.z))
	SpireTest.eq(m ~= nil and m:getName(), "Pale Stag", "the Pale Stag really appears")
	if m then
		SpireRoamers.current = nil
		m:remove()
	end
end)

SpireTest.add("arbiter: an order goes through the database to the director, which runs the real event", function()
	A.createTables()
	local saved = A.history
	A.history = {}
	db.query("DELETE FROM `arbiter_orders` WHERE `reason` = 'test'")
	-- with nobody online the director refuses a level-2 order and records why
	db.query(string.format("INSERT INTO `arbiter_orders` (`created`, `kind`, `place`, `text`, `reason`) VALUES (%d, 'frenzy', 'boar_meadow', '', 'test')", os.time()))
	A.pollOrders()
	local q = db.storeQuery("SELECT `status`, `why` FROM `arbiter_orders` WHERE `reason` = 'test'")
	SpireTest.eq(q and Result.getString(q, "status"), "refused", "refused with nobody online")
	if q then
		SpireTest.eq(Result.getString(q, "why"):find("players online") ~= nil, true, "and says why")
		Result.free(q)
	end
	-- with players online it runs: monsters really appear at the ground and the event is in the ledger
	local ok = A.handleOrder({ kind = "frenzy", ground = "boar_meadow", text = "The meadow stirs. Recorded.", forceOnline = 4 })
	SpireTest.eq(ok, true, "carried out")
	SpireTest.eq(A.running and A.running.kind, "frenzy", "the Frenzy is running")
	SpireTest.eq(SpireEvents.active and SpireEvents.active.ground, "boar_meadow", "the shared event state knows the ground (loot bonus)")
	local boars = 0
	local g = A.ground("boar_meadow")
	for _, s in ipairs(g.spots) do
		for _, c in ipairs(Game.getSpectators(Position(s.x, s.y, s.z), false, false, 2, 2, 2, 2)) do
			if c:isMonster() and c:getName() == "Bristle Boar" then
				boars = boars + 1
			end
		end
	end
	SpireTest.eq(boars >= #g.spots, true, "extra boars stand at the meadow's spots")
	local id = A.running.id
	SpireTest.eq((A.handleOrder({ kind = "fishing", forceOnline = 4 })), false, "a second order waits")
	A.endEvent()
	SpireTest.eq(A.running, nil, "ended")
	q = db.storeQuery("SELECT `ended`, `kind`, `place`, `text` FROM `arbiter_events` WHERE `id` = " .. id)
	SpireTest.eq(q and Result.getString(q, "place"), "boar_meadow", "the event is in the ledger")
	if q then
		SpireTest.eq(Result.getNumber(q, "ended") > 0, true, "with its end")
		SpireTest.eq(Result.getString(q, "text"), "The meadow stirs. Recorded.", "and the Arbiter's own words")
		Result.free(q)
	end
	db.query("DELETE FROM `arbiter_events` WHERE `id` = " .. id)
	db.query("DELETE FROM `arbiter_orders` WHERE `reason` = 'test'")
	A.history = saved
end)

SpireTest.add("arbiter: the ledger writes presence, kills and deaths per ground and hour", function()
	A.createTables()
	local hour = 3600 * 7
	db.query("DELETE FROM `arbiter_ground_hours` WHERE `hour` = " .. hour)
	A.notePresence(hour, "wolf_copse", 1)
	A.notePresence(hour, "wolf_copse", 2)
	A.notePresence(hour, "wolf_copse", 1)
	A.noteKill(hour, "wolf_copse")
	A.noteDeath(hour, "wolf_copse")
	A.flush(hour + 7200)
	local q = db.storeQuery("SELECT * FROM `arbiter_ground_hours` WHERE `hour` = " .. hour .. " AND `ground` = 'wolf_copse'")
	SpireTest.eq(q and Result.getNumber(q, "player_minutes"), 3, "three player-minutes")
	if q then
		SpireTest.eq(Result.getNumber(q, "players"), 2, "two different players")
		SpireTest.eq(Result.getNumber(q, "kills"), 1, "one kill")
		SpireTest.eq(Result.getNumber(q, "deaths"), 1, "one death")
		Result.free(q)
	end
	SpireTest.eq(A.placeOf(WorldPoints.temple_hearthgate), "town", "the temple counts as town")
	SpireTest.eq(A.placeOf(WorldPoints.camp_wolf_copse), "wolf_copse", "a camp counts as its ground")
	db.query("DELETE FROM `arbiter_ground_hours` WHERE `hour` = " .. hour)
end)
