-- AI2d2, the ledger's last senses (v2 design 5.1): quests started, boss attempts (and failed ones), where Waycrystals
-- take people, the market's going price for key goods, and health (timed saves). Each test drives the sense through
-- the game's own code and leaves its rows in the test database, so the daily report can be run from them afterwards
-- (`tools/arbiter/arbiter.py --report` against the boot test's database).

local A = SpireArbiter

-- (2026-12-22) today and tomorrow together: the ledger's day is the UTC day (A.day), and the boss test notes its
-- abandoned fight at a time about 18 minutes ahead, so a boot test run in the last 18 minutes before midnight UTC filed
-- it under the next day and read "expected 2, got 1" (three sessions saw it between 23:42 and 00:00 UTC)
local function buffered(kind, what)
	local n, today = 0, A.day(os.time())
	for d = today, today + 1 do
		n = n + (A.content[d .. "|" .. kind .. "|" .. tostring(what or "")] or 0)
	end
	return n
end

SpireTest.add("arbiter senses: a quest started through its giver's talk is counted", function()
	local q
	for _, x in ipairs(SpireQuests.list) do
		if x.storage == 50121 then
			q = x
		end
	end
	if not q then
		error("First Blood (storage 50121) is not in the quest list")
	end
	local st = {}
	local p = {
		getId = function() return 424243 end,
		getStorageValue = function(_, k) return st[k] or -1 end,
		setStorageValue = function(_, k, v) st[k] = v end,
		addMoney = function() end,
		getLevel = function() return 1 end,
		kv = function() return { scoped = function() return { set = function() end, get = function() end } end } end,
		sendTextMessage = function() end,
	}
	local handler = { say = function() end }
	local before = buffered("quest_started", q.id)
	SpireQuests.talk(nil, handler, p, "quest", "Guide Pell")
	SpireTest.eq(buffered("quest_started", q.id), before, "being offered a quest is not starting it")
	SpireQuests.talk(nil, handler, p, "yes", "Guide Pell")
	SpireTest.eq(p:getStorageValue(50121), 1, "the quest is in the log")
	SpireTest.eq(buffered("quest_started", q.id), before + 1, "and the ledger counted one start of " .. q.id)
	SpireQuests.talk(nil, handler, p, "quest", "Guide Pell")
	SpireTest.eq(buffered("quest_started", q.id), before + 1, "talking on does not count it again")
end)

SpireTest.add("arbiter senses: a boss attempt that fails is counted (the real Gate Hound's fight)", function()
	local id
	for cid in pairs(SpireBoss.fights) do
		local c = Creature(cid)
		if c and c:getName() == "Gate Hound" then
			id = cid
		end
	end
	if not id then
		SpireBoss.spawn("Gate Hound")
		for cid in pairs(SpireBoss.fights) do
			local c = Creature(cid)
			if c and c:getName() == "Gate Hound" then
				id = cid
			end
		end
	end
	if not id then
		error("the Gate Hound is not on the map")
	end
	local state = SpireBoss.fights[id]
	local tries, fails = buffered("boss_attempt", "Gate Hound"), buffered("boss_failed", "Gate Hound")
	local now = os.time()
	state.started = now
	SpireBoss.recordHit(state, "Senses Tester", 40, now)
	SpireBoss.recordHit(state, "Senses Tester", 40, now + 1)
	SpireTest.eq(buffered("boss_attempt", "Gate Hound"), tries + 1, "the first hit of a fight is one attempt, not one per hit")
	SpireTest.eq(SpireBoss.shouldReset(state, now + 2, 1), false, "a fight going on is not a failure")
	SpireTest.eq(buffered("boss_failed", "Gate Hound"), fails, "nothing failed yet")
	SpireTest.eq(SpireBoss.shouldReset(state, now + SpireBoss.RESET_NO_DAMAGE + 5, 1), true, "nobody hits it for long: it recovers")
	SpireTest.eq(buffered("boss_failed", "Gate Hound"), fails + 1, "and the ledger counts a failed attempt")
	SpireBoss.shouldReset(state, now + SpireBoss.RESET_NO_DAMAGE + 9, 1)
	SpireTest.eq(buffered("boss_failed", "Gate Hound"), fails + 1, "once")
	-- a fight everyone walked away from: the hound never thinks again until someone comes, so the ledger notices
	local later = now + 1000
	state.ledgerAttempt, state.ledgerFailed, state.started, state.lastPlayerDamage = nil, nil, later, later
	SpireBoss.recordHit(state, "Senses Tester", 40, later)
	SpireTest.eq(buffered("boss_attempt", "Gate Hound"), tries + 2, "blows after the failed fight are a new attempt")
	state.lastPlayerDamage = later
	SpireTest.eq(A.checkAbandoned(later + 30), 0, "half a minute without blows is not yet abandoned")
	SpireTest.eq(A.checkAbandoned(later + A.abandonedAfter), 1, "no blow either way for the reset and empty-room time: abandoned")
	SpireTest.eq(buffered("boss_failed", "Gate Hound"), fails + 2, "counted as a failed attempt")
	SpireTest.eq(A.checkAbandoned(later + A.abandonedAfter + 60), 0, "once")
	SpireBoss.fights[id] = SpireBoss.newState() -- the hound as it was before the test
end)

SpireTest.add("arbiter senses: a Waycrystal trip is counted by where it went", function()
	local before = buffered("crystal_trip", "hearthgate")
	SpireCrystals.noteTrip({ name = "Waycrystal" }, { id = "hearthgate" })
	SpireTest.eq(buffered("crystal_trip", "hearthgate"), before + 1, "one trip to Hearthgate")
end)

SpireTest.add("arbiter senses: the market's going price for key goods", function()
	local q = db.storeQuery("SELECT `id` FROM `players` WHERE `name` = 'Climber'")
	if not q then
		error("the dev character Climber is missing")
	end
	local pid = Result.getNumber(q, "id")
	Result.free(q)
	local t = os.time()
	db.query(string.format("INSERT INTO `market_offers` (`player_id`, `sale`, `itemtype`, `amount`, `created`, `anonymous`, `price`) VALUES "
		.. "(%d, 1, 236, 5, %d, 1, 120), (%d, 1, 236, 10, %d, 1, 100), (%d, 0, 236, 3, %d, 1, 80)", pid, t, pid, t, pid, t))
	local ok, rows = pcall(A.snapshotPrices, t)
	db.query(string.format("DELETE FROM `market_offers` WHERE `player_id` = %d AND `created` = %d AND `itemtype` = 236", pid, t))
	SpireTest.eq(ok, true, "the snapshot runs: " .. tostring(rows))
	SpireTest.eq(rows >= 2, true, "sell and buy offers are both written")
	local r = db.storeQuery("SELECT `offers`, `amount`, `low`, `high`, `avg`, `name` FROM `arbiter_prices` WHERE `day` = " .. A.day(t)
		.. " AND `item` = 236 AND `sale` = 1")
	if not r then
		error("no price row written")
	end
	local got = string.format("%d offers, %d potions, %d-%d gold, about %d: %s", Result.getNumber(r, "offers"), Result.getNumber(r, "amount"),
		Result.getNumber(r, "low"), Result.getNumber(r, "high"), Result.getNumber(r, "avg"), Result.getString(r, "name"))
	Result.free(r)
	SpireTest.eq(got, "2 offers, 15 potions, 100-120 gold, about 110: strong health potion", "today's going price")
	SpireTest.eq(#A.keyGoods() >= 7, true, "the key goods are the potions, the shards and the Waycrystals")
end)

SpireTest.add("arbiter senses: every save is timed for the health report", function()
	local d = A.day(os.time())
	local before = tonumber(A.state("saves_" .. d) or "0") or 0
	SpireSave.lastTime = nil
	SpireTest.eq(SpireSave.now("ledger senses test"), true, "the save runs")
	SpireTest.eq(tonumber(A.state("saves_" .. d) or "0"), before + 1, "and is counted")
	SpireTest.eq(A.state("save_max_" .. d) ~= nil, true, "with its time")
	A.noteSave(os.time(), A.SLOW_SAVE_MS + 500)
	SpireTest.eq((tonumber(A.state("save_slow_" .. d) or "0") or 0) >= 1, true, "a save of a second or more is a slow one")
end)

SpireTest.add("arbiter senses: the counts reach the database for the daily report", function()
	A.flush2()
	local q = db.storeQuery("SELECT COUNT(DISTINCT `kind`) AS `n` FROM `arbiter_content` WHERE `day` = " .. A.day(os.time())
		.. " AND `kind` IN ('quest_started', 'boss_attempt', 'boss_failed', 'crystal_trip')")
	local n = q and Result.getNumber(q, "n") or 0
	if q then
		Result.free(q)
	end
	SpireTest.eq(n, 4, "quests started, boss attempts, failed attempts and crystal trips are all in the ledger")
end)

-- AI2d3: more senses
SpireTest.add("arbiter senses: houses counted per tier and hamlet, rent labelled", function()
	SpireTest.eq(A.placeOfHouse("Watchside 12"), "Watchside", "a hamlet house's place is its hamlet")
	SpireTest.eq(A.placeOfHouse("Millcross Cottage 3"), "Millcross Cottage", "a lane keeps its own name")
	SpireTest.eq(A.rentLabel("room"), "rent: inn rooms", "an inn room's rent")
	SpireTest.eq(A.rentLabel("house"), "rent: houses", "a house's rent")
	local n = A.snapshotHouses(os.time())
	SpireTest.eq(n > 5, true, "today's count has a row per floor, tier and hamlet (" .. n .. ")")
	local q = db.storeQuery("SELECT SUM(`owned`) + SUM(`empty`) AS `n` FROM `arbiter_houses` WHERE `day` = " .. A.day(os.time()))
	local total = q and Result.getNumber(q, "n") or 0
	if q then
		Result.free(q)
	end
	SpireTest.eq(total, #Game.getHouses(), "every house is counted once")
end)
