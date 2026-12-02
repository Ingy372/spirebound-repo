-- The Arbiter, version 2, step 1 (roadmap AI2d): the free brain, population bands, scorecards and the wider ledger.
-- The played check (real characters online, the instinct layer starting an event, the daily report) is
-- tools/arbiter/arbiter_play.py brain.

local A = SpireArbiter

SpireTest.add("arbiter v2: the four population bands", function()
	SpireTest.eq(A.band(1).id, "personal", "1 online: personal")
	SpireTest.eq(A.band(3).id, "personal", "3 online: personal")
	SpireTest.eq(A.band(4).id, "small", "4 online: level-3 events")
	SpireTest.eq(A.band(11).id, "full", "11 online: the full scale")
	SpireTest.eq(A.band(31).id, "crowd", "31 online: several events at once")
	SpireTest.eq(A.band(2).maxLevel, 2, "no big events for one or two climbers")
end)

SpireTest.add("arbiter v2: the instinct layer picks an event that suits the levels online", function()
	local levels = { 12, 13, 15 }
	local opts = A.options({ levels = levels, grounds = SpireWilds.grounds, minutes = {}, band = A.band(#levels), floor = 1 })
	SpireTest.eq(#opts > 0, true, "it has options")
	local top = opts[1]
	SpireTest.eq(A.CATALOGUE[top.kind].level <= 2, true, "three climbers: nothing above level 2")
	local g = top.ground and A.ground(top.ground)
	SpireTest.eq(g == nil or A.suits(g, levels) > 0, true, "the ground suits them (" .. tostring(top.ground) .. ")")
	for _, o in ipairs(opts) do
		if o.ground then
			SpireTest.eq(A.suits(A.ground(o.ground), levels) > 0, true, "every ground option suits someone online: " .. o.ground)
		end
	end
	-- an ignored ground pulls harder than a busy one of the same fit
	local busy = {}
	busy[top.ground or "x"] = 600
	local again = A.options({ levels = levels, grounds = SpireWilds.grounds, minutes = busy, band = A.band(3), floor = 1 })
	SpireTest.eq(again[1].ground ~= top.ground or again[1].kind ~= top.kind, true, "ten hours of play there: it looks elsewhere")
	-- variety: not the same kind twice
	local varied = A.options({ levels = levels, grounds = SpireWilds.grounds, minutes = {}, band = A.band(3), floor = 1,
		last = { kind = top.kind, ground = top.ground } })
	SpireTest.eq(varied[1].kind ~= top.kind or varied[1].ground ~= top.ground, true, "never the same kind at the same ground twice in a row")
	SpireTest.eq(#A.options({ levels = {}, grounds = SpireWilds.grounds, band = A.band(0) }) > 0, true, "fishing suits anyone (but nobody online means no thinking)")
	local l = A.line("frenzy", "Wolf Copse", 2)
	SpireTest.eq(l ~= nil and l:find("Wolf Copse") ~= nil and #l <= A.TEXT_MAX, true, "a fixed line names the ground and fits")
end)

SpireTest.add("arbiter v2: the director's bands and the second event in a crowd", function()
	local t = 2000000
	local ok = function(g) return g ~= "the_moon" end
	local s = { now = t, online = 3, history = {}, running = 0, band = A.band(3), groundOk = ok }
	SpireTest.eq((A.check({ kind = "incursion", ground = "wolf_copse" }, s)), false, "3 online: no incursion")
	s.online, s.band = 31, A.band(31)
	s.running, s.runningGrounds = 1, { boar_meadow = true }
	SpireTest.eq((A.check({ kind = "champion", ground = "wolf_copse" }, s)), true, "31 online: a champion beside a running event")
	SpireTest.eq((A.check({ kind = "champion", ground = "boar_meadow" }, s)), false, "but not on the same ground")
	SpireTest.eq((A.check({ kind = "frenzy", ground = "wolf_copse" }, s)), false, "and not a second Frenzy (shared bonus)")
	s.running = 2
	SpireTest.eq((A.check({ kind = "champion", ground = "wolf_copse" }, s)), false, "never a third")
	s.online, s.band, s.running = 10, A.band(10), 1
	SpireTest.eq((A.check({ kind = "champion", ground = "wolf_copse" }, s)), false, "10 online: one at a time")
end)

SpireTest.add("arbiter v2: when the instinct layer may think", function()
	local t = 5000000
	local s = { now = t, online = 2, firstSeen = t - 300 }
	SpireTest.eq((A.mayThink(s)), true, "someone online for 5 minutes: yes")
	SpireTest.eq((A.mayThink({ now = t, online = 0, firstSeen = t - 300 })), false, "nobody online: no")
	SpireTest.eq((A.mayThink({ now = t, online = 2, firstSeen = t - 30 })), false, "they only just arrived")
	SpireTest.eq((A.mayThink({ now = t, online = 2, firstSeen = t - 900, lastThought = t - 300 })), false, "thought 5 minutes ago")
	SpireTest.eq((A.mayThink({ now = t, online = 2, firstSeen = t - 900, lastAiOrder = t - 300 })), false, "the AI layer chose recently")
	SpireTest.eq((A.mayThink({ now = t, online = 2, firstSeen = t - 900, paused = true })), false, "paused")
	SpireTest.eq((A.mayThink({ now = t, online = 2, firstSeen = t - 900, brainOff = true })), false, "brain off: the old timer runs")
end)

SpireTest.add("arbiter v2: scorecards and quit points", function()
	local sc = A.scorecard({ eligible = 4, stayMinutes = { [1] = 20, [2] = 10 }, deaths = 1, kills = 30 })
	SpireTest.eq(sc.came, 2, "two came")
	SpireTest.eq(sc.turnout, 0.5, "half of those it suited")
	SpireTest.eq(sc.stay, 15, "stayed 15 minutes on average")
	SpireTest.eq(sc.score, 48, "score: 35 for turnout + 15 for staying - 2 for a death")
	SpireTest.eq(A.scorecard({ eligible = 3 }).score, 0, "nobody came: 0")
	local t = 9000000
	local q = A.quitPoints({ { level = 9, place = "wasp_fields", lastSeen = t - 9 * 86400 }, { level = 8, place = "wasp_fields", lastSeen = t - 8 * 86400 },
		{ level = 9, place = "wasp_fields", lastSeen = t - 3600 }, { level = 20, place = "town", lastSeen = t - 10 * 86400 } }, t)
	SpireTest.eq(q[1].band .. " " .. q[1].place .. " " .. q[1].n, "7-9 wasp_fields 2", "two stopped at levels 7-9 in the Fields")
	SpireTest.eq(#q, 2, "the one seen an hour ago is not a quitter")
	SpireTest.eq(A.counts("Pilot Vanguard", false), false, "Claude's test characters never count as climbers")
	SpireTest.eq(A.counts("Mira", true), false, "nor staff")
	SpireTest.eq(A.coinValue(3035, 3), 300, "three platinum are 300 gold")
end)

SpireTest.add("arbiter v2: the wider ledger writes journeys, deaths, money, content and scorecards", function()
	A.createTables()
	A.createTables2()
	local guid, t = 990001, 7200000
	db.query("DELETE FROM `arbiter_players` WHERE `guid` = " .. guid)
	db.query("DELETE FROM `arbiter_levels` WHERE `guid` = " .. guid)
	A.seen(guid, "Ledger Test", 8, "wasp_fields", t)
	A.levelUp(guid, 9, "wasp_fields", t + 1800)
	local q = db.storeQuery("SELECT `seconds`, `place` FROM `arbiter_levels` WHERE `guid` = " .. guid)
	SpireTest.eq(q and Result.getNumber(q, "seconds"), 1800, "level 9 took half an hour")
	if q then
		Result.free(q)
	end
	db.query("DELETE FROM `arbiter_deaths` WHERE `guid` = " .. guid)
	A.recordDeath(guid, 9, "Ember Wasp", "wasp_fields", t)
	q = db.storeQuery("SELECT `killer` FROM `arbiter_deaths` WHERE `guid` = " .. guid)
	SpireTest.eq(q and Result.getString(q, "killer"), "Ember Wasp", "the killer is recorded")
	if q then
		Result.free(q)
	end
	local d = A.day(t)
	db.query("DELETE FROM `arbiter_money` WHERE `day` = " .. d)
	db.query("DELETE FROM `arbiter_content` WHERE `day` = " .. d)
	A.noteMoney(t, "in", "loot", 120)
	A.noteMoney(t, "in", "loot", 30)
	A.noteMoney(t, "out", "NPC shops", 90)
	A.noteContent(t, "secret_found", "well_vein")
	A.flush2()
	q = db.storeQuery("SELECT `amount`, `times` FROM `arbiter_money` WHERE `day` = " .. d .. " AND `flow` = 'in' AND `source` = 'loot'")
	SpireTest.eq(q and Result.getNumber(q, "amount"), 150, "150 gold of loot in")
	if q then
		SpireTest.eq(Result.getNumber(q, "times"), 2, "in two parts")
		Result.free(q)
	end
	q = db.storeQuery("SELECT `n` FROM `arbiter_content` WHERE `day` = " .. d .. " AND `kind` = 'secret_found'")
	SpireTest.eq(q and Result.getNumber(q, "n"), 1, "a secret found")
	if q then
		Result.free(q)
	end
	SpireTest.eq(A.npcWrapped, true, "the NPC shop windows are heard")
	-- a real event's scorecard is saved when it ends
	local saved = A.history
	A.history = {}
	local run = A.startEvent("frenzy", "boar_meadow", nil, "test", 0)
	SpireTest.eq(run.text ~= nil and run.text:find("Boar") ~= nil, true, "a fixed line names the meadow: " .. tostring(run.text))
	run.players[1], run.stay[1], run.eligible = true, 12, 2
	local id = run.id
	local sc = A.endEvent(run)
	SpireTest.eq(sc.came, 1, "one came")
	q = db.storeQuery("SELECT `eligible`, `players`, `stay`, `score` FROM `arbiter_events` WHERE `id` = " .. id)
	SpireTest.eq(q and Result.getNumber(q, "eligible"), 2, "the scorecard is in the ledger")
	if q then
		SpireTest.eq(Result.getNumber(q, "stay"), 12, "with the stay")
		SpireTest.eq(Result.getNumber(q, "score"), sc.score, "and the score")
		Result.free(q)
	end
	db.query("DELETE FROM `arbiter_events` WHERE `id` = " .. id)
	db.query("DELETE FROM `arbiter_money` WHERE `day` = " .. d)
	db.query("DELETE FROM `arbiter_content` WHERE `day` = " .. d)
	A.history = saved
	SpireTest.eq(A.inCharge(), true, "with no AI key the Arbiter (not the old timer) runs world events")
end)
