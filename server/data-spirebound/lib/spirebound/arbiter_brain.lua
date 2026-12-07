-- The Arbiter, version 2, step 1 (roadmap AI2d; design docs/superpowers/specs/2026-11-29-arbiter-v2-design.md 5.1,
-- 5.2, 5.10, 6): the free brain and the wider ledger.
--   the instinct layer : a rule-based event chooser with a stock of fixed lines, so the Arbiter runs world events with
--                        no AI key at all (the AI, when there is one, only picks among the same options and words them)
--   population bands   : how the Arbiter behaves with 1-3, 4-10, 11-30 and 31+ climbers online
--   scorecards         : every event's turnout, stay, deaths, worked out by the game's code
--   the wider ledger   : journeys (levels and quit points), deaths in detail, money in and out, content use
-- Pure rules first (tests: scripts/spirebound/tests/test_arbiter_brain.lua), database helpers after.
-- Numbers are Claude's call, Jay can veto.

local A = SpireArbiter

A.BRAIN = {
	every = 20 * 60, -- the instinct layer thinks every 20 minutes while someone is online
	firstAfter = 2 * 60, -- and not before someone has been online for 2 minutes
	aiGrace = 20 * 60, -- an AI order handled this recently means the AI is choosing: instinct waits its turn
	suitSlack = 3, -- a ground suits a climber whose level is within its band, give or take 3
}

-- Population bands (design 5.10). maxLevel = the biggest event level allowed; concurrent = events at once
A.BANDS = {
	{ id = "personal", upTo = 3, maxLevel = 2, concurrent = 1, text = "personal: moments and small events, nothing big" },
	{ id = "small", upTo = 10, maxLevel = 3, concurrent = 1, text = "level-3 events, small scaled arcs" },
	{ id = "full", upTo = 30, maxLevel = 4, concurrent = 1, text = "the full scale" },
	{ id = "crowd", upTo = math.huge, maxLevel = 4, concurrent = 2, text = "several events at once on different grounds" },
}

-- Pure: the band for this many climbers online
function A.band(online)
	for _, b in ipairs(A.BANDS) do
		if (online or 0) <= b.upTo then
			return b
		end
	end
	return A.BANDS[#A.BANDS]
end

-- The stock of fixed lines (instinct's own words; the AI layer may replace them, the game checks its text).
-- %s = the ground's title (or the floor number for fishing). Calm, brief, a little formal, never cruel.
A.LINES = {
	frenzy = {
		"The Arbiter stirs %s: its monsters gather, and their spoils are richer for a while.",
		"Recorded: %s is restless. More monsters, richer spoils, for those who answer.",
		"The ledger turns to %s. Its creatures crowd the paths and carry more than usual.",
	},
	fishing = {
		"The Arbiter calls the fish of Floor %d to the surface: rare catches are three times as likely.",
		"Recorded: the waters of Floor %d run thick. Patient climbers will be rewarded.",
		"The Spire stirs its waters. On Floor %d, rare fish rise three times as often.",
	},
	incursion = {
		"The Arbiter records an incursion: elite packs are pushing into %s.",
		"Elite packs move through %s. The ledger will note who holds them back.",
		"Recorded: %s is breached by stronger packs. Climbers of the right level, answer it.",
	},
	champion = {
		"The Arbiter has loosed a champion in %s. Recorded: it will not wait long.",
		"A champion walks %s. It leaves within the hour, with or without a challenger.",
		"The ledger names a champion in %s. Who will be written beside it?",
	},
}

-- Pure: a fixed line for an event (n picks the variant, e.g. a counter or a random number)
function A.line(kind, title, n)
	local set = A.LINES[kind]
	if not set then
		return nil
	end
	local fmt = set[((n or 1) - 1) % #set + 1]
	return string.format(fmt, title)
end

-- Pure: how well a ground suits the levels online (share of climbers whose level fits its band, with slack)
function A.suits(g, levels)
	if #levels == 0 then
		return 0
	end
	local n = 0
	for _, lv in ipairs(levels) do
		if lv >= (g.lo or 1) - A.BRAIN.suitSlack and lv <= (g.hi or 999) + A.BRAIN.suitSlack then
			n = n + 1
		end
	end
	return n / #levels
end

-- Pure: the instinct layer's options, best first. s = { levels = { ... } (online climbers' levels), grounds = list,
-- minutes = { [gid] = player-minutes in the last 24 hours }, last = { kind, ground } (the last event), floor = n,
-- band = A.band(...), favour = { [gid] = percent } (optional) }.
-- Each option: { kind, ground, score, why }. Only kinds whose level the band allows. The game still checks each one.
function A.options(s)
	local out = {}
	local band = s.band or A.band(#s.levels)
	local last = s.last or {}
	for kind, c in pairs(A.CATALOGUE) do
		if c.level <= band.maxLevel then
			if c.ground then
				for _, g in ipairs(s.grounds) do
					local suit = A.suits(g, s.levels)
					if suit > 0 and A.groundAllowed(g, c.level) and A.floorOf(g.id) == (s.floor or 1) then
						local mins = (s.minutes or {})[g.id] or 0
						local under = 1 / (1 + mins / 60) -- an hour of play in a day halves the pull
						local score = suit * 60 + under * 30 + c.level * 2
						local why = string.format("suits %d%% of those online; %d player-minutes in a day", math.floor(suit * 100 + 0.5), mins)
						if kind == last.kind then
							score = score - 25
						end
						if g.id == last.ground then
							score = score - 15
						end
						table.insert(out, { kind = kind, ground = g.id, score = score, why = why })
					end
				end
			else
				local score = 30 - (kind == last.kind and 25 or 0)
				table.insert(out, { kind = kind, score = score, why = "floor-wide, suits every level" })
			end
		end
	end
	table.sort(out, function(a, b)
		if a.score ~= b.score then
			return a.score > b.score
		end
		return (a.kind .. (a.ground or "")) < (b.kind .. (b.ground or ""))
	end)
	return out
end

-- Pure: may the instinct layer think now? s = { now, online, firstSeen (when someone came online), lastThought,
-- lastAiOrder, paused, brainOff }
function A.mayThink(s)
	if s.paused then
		return false, "paused"
	end
	if s.brainOff then
		return false, "brain switched off (the old timer runs)"
	end
	if (s.online or 0) < 1 then
		return false, "nobody online"
	end
	if not s.firstSeen or s.now - s.firstSeen < A.BRAIN.firstAfter then
		return false, "climbers only just arrived"
	end
	if s.lastThought and s.now - s.lastThought < A.BRAIN.every then
		return false, "thought recently"
	end
	if s.lastAiOrder and s.now - s.lastAiOrder < A.BRAIN.aiGrace then
		return false, "the AI layer is choosing"
	end
	return true
end

-- Pure: an event's scorecard. r = { eligible, came, stayMinutes = { [guid] = minutes }, deaths, kills }
-- turnout = came / eligible; stay = average minutes of those who came; score 0-100 (turnout weighs most, deaths
-- take a little off: an event that kills everyone is not a good evening)
function A.scorecard(r)
	local came, total = 0, 0
	for _, m in pairs(r.stayMinutes or {}) do
		came = came + 1
		total = total + m
	end
	came = math.max(came, r.came or 0)
	local eligible = math.max(r.eligible or 0, came)
	local turnout = eligible > 0 and came / eligible or 0
	local stay = came > 0 and total / came or 0
	local score = math.floor(turnout * 70 + math.min(stay, 30) + 0.5) - math.min(20, (r.deaths or 0) * 2)
	return { eligible = eligible, came = came, turnout = turnout, stay = stay, deaths = r.deaths or 0, kills = r.kills or 0,
		score = math.max(0, math.min(100, score)) }
end

-- Pure: the coin value of a stack of coins (gold 1, platinum 100, crystal 10,000), 0 for anything else
A.COINS = { [3031] = 1, [3035] = 100, [3043] = 10000 }
function A.coinValue(itemId, count)
	return (A.COINS[itemId] or 0) * (count or 1)
end

-- Pure: who counts as a climber online (not staff, not Claude's Pilot test characters: v2 design 7b rule 7)
function A.counts(name, isStaff)
	return not isStaff and not tostring(name):match("^Pilot ")
end

-- Pure: quit points from journeys. rows = { { level, place, lastSeen } }; returns { { band = "8-10", place, n } }
-- sorted by n, for characters not seen for `days` (7) days. Levels are grouped in threes.
function A.quitPoints(rows, now, days)
	local cut = now - (days or 7) * 86400
	local groups, keys = {}, {}
	for _, r in ipairs(rows) do
		if r.lastSeen > 0 and r.lastSeen < cut then
			local lo = math.floor((r.level - 1) / 3) * 3 + 1
			local key = string.format("%d-%d|%s", lo, lo + 2, r.place or "?")
			if not groups[key] then
				groups[key] = 0
				table.insert(keys, key)
			end
			groups[key] = groups[key] + 1
		end
	end
	local out = {}
	for _, key in ipairs(keys) do
		local band, place = key:match("^(.-)|(.*)$")
		table.insert(out, { band = band, place = place, n = groups[key] })
	end
	table.sort(out, function(a, b)
		if a.n ~= b.n then
			return a.n > b.n
		end
		return a.band < b.band
	end)
	return out
end

-- Database ------------------------------------------------------------------------------------------------------

A.TABLES2 = {
	[[CREATE TABLE IF NOT EXISTS `arbiter_players` (`guid` INT NOT NULL PRIMARY KEY, `name` VARCHAR(64) NOT NULL,
		`level` INT NOT NULL DEFAULT 1, `place` VARCHAR(32) NOT NULL DEFAULT '', `first_seen` INT NOT NULL DEFAULT 0,
		`last_seen` INT NOT NULL DEFAULT 0, `level_at` INT NOT NULL DEFAULT 0, `style` VARCHAR(16) NOT NULL DEFAULT '',
		KEY (`last_seen`)) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4]],
	[[CREATE TABLE IF NOT EXISTS `arbiter_levels` (`id` INT NOT NULL AUTO_INCREMENT PRIMARY KEY, `guid` INT NOT NULL,
		`level` INT NOT NULL, `at` INT NOT NULL, `seconds` INT NOT NULL DEFAULT 0, `place` VARCHAR(32) NOT NULL DEFAULT '',
		KEY (`guid`), KEY (`at`)) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4]],
	[[CREATE TABLE IF NOT EXISTS `arbiter_deaths` (`id` INT NOT NULL AUTO_INCREMENT PRIMARY KEY, `at` INT NOT NULL,
		`guid` INT NOT NULL, `level` INT NOT NULL, `killer` VARCHAR(64) NOT NULL, `place` VARCHAR(32) NOT NULL,
		KEY (`at`)) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4]],
	[[CREATE TABLE IF NOT EXISTS `arbiter_money` (`day` INT NOT NULL, `flow` VARCHAR(3) NOT NULL, `source` VARCHAR(48) NOT NULL,
		`amount` BIGINT NOT NULL DEFAULT 0, `times` INT NOT NULL DEFAULT 0, PRIMARY KEY (`day`, `flow`, `source`))
		ENGINE=InnoDB DEFAULT CHARSET=utf8mb4]],
	[[CREATE TABLE IF NOT EXISTS `arbiter_content` (`day` INT NOT NULL, `kind` VARCHAR(24) NOT NULL, `what` VARCHAR(64) NOT NULL,
		`n` INT NOT NULL DEFAULT 0, PRIMARY KEY (`day`, `kind`, `what`)) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4]],
	-- AI2d2: the market's going price for a short list of key goods, once a day per item and side (sell or buy offers)
	[[CREATE TABLE IF NOT EXISTS `arbiter_prices` (`day` INT NOT NULL, `item` INT NOT NULL, `name` VARCHAR(64) NOT NULL,
		`sale` TINYINT NOT NULL, `offers` INT NOT NULL DEFAULT 0, `amount` INT NOT NULL DEFAULT 0, `low` BIGINT NOT NULL DEFAULT 0,
		`high` BIGINT NOT NULL DEFAULT 0, `avg` BIGINT NOT NULL DEFAULT 0, PRIMARY KEY (`day`, `item`, `sale`)) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4]],
	[[CREATE TABLE IF NOT EXISTS `arbiter_company` (`hour` INT NOT NULL, `ground` VARCHAR(32) NOT NULL, `size` TINYINT NOT NULL,
		`minutes` INT NOT NULL DEFAULT 0, PRIMARY KEY (`hour`, `ground`, `size`)) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4]],
}

-- columns the scorecard adds to version 1's events table (MariaDB: ADD COLUMN IF NOT EXISTS)
A.EVENT_COLUMNS = {
	"`eligible` INT NOT NULL DEFAULT 0", "`stay` INT NOT NULL DEFAULT 0", "`score` INT NOT NULL DEFAULT -1",
}

function A.createTables2()
	for _, sql in ipairs(A.TABLES2) do
		db.query((sql:gsub("%s+", " ")))
	end
	for _, col in ipairs(A.EVENT_COLUMNS) do
		db.query("ALTER TABLE `arbiter_events` ADD COLUMN IF NOT EXISTS " .. col)
	end
end

-- in-memory buffers, written with the version 1 flush (every 5 minutes)
A.money = A.money or {} -- "day|flow|source" -> { amount, times }
A.content = A.content or {} -- "day|kind|what" -> n
A.company = A.company or {} -- "hour|ground|size" -> minutes

function A.day(t)
	return math.floor(t / 86400)
end

function A.noteMoney(t, flow, source, amount)
	amount = math.floor(tonumber(amount) or 0)
	if amount <= 0 then
		return
	end
	local key = A.day(t) .. "|" .. flow .. "|" .. source
	local m = A.money[key] or { amount = 0, times = 0 }
	A.money[key] = m
	m.amount = m.amount + amount
	m.times = m.times + 1
end

function A.noteContent(t, kind, what)
	local key = A.day(t) .. "|" .. kind .. "|" .. tostring(what or ""):sub(1, 64)
	A.content[key] = (A.content[key] or 0) + 1
end

function A.noteCompany(hour, ground, size)
	local key = hour .. "|" .. ground .. "|" .. math.min(size, 99)
	A.company[key] = (A.company[key] or 0) + 1
end

function A.flush2()
	for key, m in pairs(A.money) do
		local d, flow, source = key:match("^(%d+)|(%a+)|(.+)$")
		db.query(string.format("INSERT INTO `arbiter_money` (`day`, `flow`, `source`, `amount`, `times`) VALUES (%d, %s, %s, %d, %d) "
			.. "ON DUPLICATE KEY UPDATE `amount` = `amount` + VALUES(`amount`), `times` = `times` + VALUES(`times`)",
			tonumber(d), db.escapeString(flow), db.escapeString(source), m.amount, m.times))
	end
	A.money = {}
	for key, n in pairs(A.content) do
		local d, kind, what = key:match("^(%d+)|([%w_]+)|(.*)$")
		db.query(string.format("INSERT INTO `arbiter_content` (`day`, `kind`, `what`, `n`) VALUES (%d, %s, %s, %d) "
			.. "ON DUPLICATE KEY UPDATE `n` = `n` + VALUES(`n`)", tonumber(d), db.escapeString(kind), db.escapeString(what), n))
	end
	A.content = {}
	for key, minutes in pairs(A.company) do
		local hour, ground, size = key:match("^(%d+)|(.+)|(%d+)$")
		db.query(string.format("INSERT INTO `arbiter_company` (`hour`, `ground`, `size`, `minutes`) VALUES (%d, %s, %d, %d) "
			.. "ON DUPLICATE KEY UPDATE `minutes` = `minutes` + VALUES(`minutes`)", tonumber(hour), db.escapeString(ground), tonumber(size), minutes))
	end
	A.company = {}
end

-- AI2d2 (v2 design 5.1, "the market's going price for a short list of key goods"): potions, the Hearth Shards and the
-- Waycrystals. Spirebound gear never reaches the market (scripts/spirebound/market_guard.lua), so it is not listed.
A.KEY_GOODS = { 266, 236, 268, 237, 16124, 16119, 16120 }

function A.keyGoods()
	local list, seen = {}, {}
	for _, id in ipairs(A.KEY_GOODS) do
		list[#list + 1], seen[id] = id, true
	end
	for id in pairs((SpireCrystalData or {}).byItem or {}) do
		if not seen[id] then
			list[#list + 1], seen[id] = id, true
		end
	end
	table.sort(list)
	return list
end

-- Today's offers for the key goods, written over today's row (the flush runs every 5 minutes). Returns rows written.
function A.snapshotPrices(t)
	local ids = A.keyGoods()
	if #ids == 0 then
		return 0
	end
	local d, n = A.day(t), 0
	local q = db.storeQuery("SELECT `itemtype`, `sale`, COUNT(*) AS `n`, SUM(`amount`) AS `amt`, MIN(`price`) AS `lo`, MAX(`price`) AS `hi`, "
		.. "ROUND(AVG(`price`)) AS `av` FROM `market_offers` WHERE `itemtype` IN (" .. table.concat(ids, ",") .. ") GROUP BY `itemtype`, `sale`")
	if not q then
		return 0
	end
	repeat
		local item, sale = Result.getNumber(q, "itemtype"), Result.getNumber(q, "sale")
		local it = ItemType(item)
		db.query(string.format("REPLACE INTO `arbiter_prices` (`day`, `item`, `name`, `sale`, `offers`, `amount`, `low`, `high`, `avg`) "
			.. "VALUES (%d, %d, %s, %d, %d, %d, %d, %d, %d)", d, item, db.escapeString(it and it:getName() or tostring(item)), sale,
			Result.getNumber(q, "n"), Result.getNumber(q, "amt"), Result.getNumber(q, "lo"), Result.getNumber(q, "hi"), Result.getNumber(q, "av")))
		n = n + 1
	until not Result.next(q)
	Result.free(q)
	return n
end

-- AI2d2 health: every save the game makes on its own schedule or at a big moment, timed. Kept per day in the state
-- table (count, slowest in milliseconds, how many took a second or more); the report adds the server log's own lines.
A.SLOW_SAVE_MS = 1000
function A.noteSave(t, ms)
	local d = A.day(t)
	A.setState("saves_" .. d, (tonumber(A.state("saves_" .. d) or "0") or 0) + 1)
	if A.state("save_max_" .. d) == nil or ms > (tonumber(A.state("save_max_" .. d)) or 0) then
		A.setState("save_max_" .. d, math.floor(ms))
	end
	if ms >= A.SLOW_SAVE_MS then
		A.setState("save_slow_" .. d, (tonumber(A.state("save_slow_" .. d) or "0") or 0) + 1)
	end
end

-- a character seen (every flush for those online, and at logout)
function A.seen(guid, name, level, place, t)
	db.query(string.format("INSERT INTO `arbiter_players` (`guid`, `name`, `level`, `place`, `first_seen`, `last_seen`, `level_at`) "
		.. "VALUES (%d, %s, %d, %s, %d, %d, %d) ON DUPLICATE KEY UPDATE `name` = VALUES(`name`), `level` = VALUES(`level`), "
		.. "`place` = VALUES(`place`), `last_seen` = VALUES(`last_seen`)", guid, db.escapeString(name), level, db.escapeString(place), t, t, t))
end

-- a level reached: how long the last one took and where the character was
function A.levelUp(guid, level, place, t)
	local since = t
	local q = db.storeQuery("SELECT `level_at` FROM `arbiter_players` WHERE `guid` = " .. guid)
	if q then
		since = Result.getNumber(q, "level_at")
		Result.free(q)
	end
	db.query(string.format("INSERT INTO `arbiter_levels` (`guid`, `level`, `at`, `seconds`, `place`) VALUES (%d, %d, %d, %d, %s)",
		guid, level, t, math.max(0, t - (since > 0 and since or t)), db.escapeString(place)))
	db.query(string.format("UPDATE `arbiter_players` SET `level` = %d, `level_at` = %d WHERE `guid` = %d", level, t, guid))
end

function A.recordDeath(guid, level, killer, place, t)
	db.query(string.format("INSERT INTO `arbiter_deaths` (`at`, `guid`, `level`, `killer`, `place`) VALUES (%d, %d, %d, %s, %s)",
		t, guid, level, db.escapeString(tostring(killer):sub(1, 64)), db.escapeString(place)))
end

function A.saveScorecard(id, sc)
	db.query(string.format("UPDATE `arbiter_events` SET `eligible` = %d, `players` = %d, `stay` = %d, `score` = %d WHERE `id` = %d",
		sc.eligible, sc.came, math.floor(sc.stay + 0.5), sc.score, id))
end

function A.pruneMore(now)
	local cut = now - A.KEEP_DAYS * 86400
	db.query("DELETE FROM `arbiter_deaths` WHERE `at` < " .. cut)
	db.query("DELETE FROM `arbiter_money` WHERE `day` < " .. A.day(cut))
	db.query("DELETE FROM `arbiter_content` WHERE `day` < " .. A.day(cut))
	db.query("DELETE FROM `arbiter_company` WHERE `hour` < " .. cut)
	db.query("DELETE FROM `arbiter_prices` WHERE `day` < " .. A.day(cut))
	db.query("DELETE FROM `arbiter_levels` WHERE `at` < " .. (now - 180 * 86400)) -- journeys are kept a season
end

-- Wrap a function in a table so the ledger hears about it without editing that system's file. after(result, ...)
-- runs after the original; a failure in it never breaks the original call.
function A.listen(tbl, name, after)
	local orig = tbl and tbl[name]
	if type(orig) ~= "function" then
		logger.warn("[Spirebound] Arbiter ledger: nothing to listen to at {}", tostring(name))
		return false
	end
	local unpack = table.unpack or unpack
	local function pack(...)
		return { n = select("#", ...), ... }
	end
	tbl[name] = function(...)
		local r = pack(orig(...))
		local ok, err = pcall(after, r[1], ...)
		if not ok then
			logger.error("[Spirebound] Arbiter ledger listener {} failed: {}", name, tostring(err))
		end
		return unpack(r, 1, r.n)
	end
	return true
end

-- Money through the NPCs' shop windows, without editing the 69 NPC files: every NPC script sets npcType.onBuyItem /
-- onSellItem, which the engine's NpcType metatable turns into calls of the NpcType methods onBuyItem(fn) /
-- onSellItem(fn); the ledger replaces those two methods (this file loads before the NPC scripts) so each callback is
-- wrapped as it is registered. Selling to an NPC is gold in; buying is gold out (measured as the money that left).
if NpcType and type(NpcType.onBuyItem) == "function" and type(NpcType.onSellItem) == "function" and not A.npcWrapped then
	A.npcWrapped = true
	local setBuy, setSell = NpcType.onBuyItem, NpcType.onSellItem
	rawset(NpcType, "onSellItem", function(self, f)
		if type(f) ~= "function" then
			return setSell(self, f)
		end
		return setSell(self, function(npc, player, itemId, subtype, amount, ignore, name, totalCost, ...)
			pcall(A.noteMoney, os.time(), "in", "sold to NPCs", totalCost)
			return f(npc, player, itemId, subtype, amount, ignore, name, totalCost, ...)
		end)
	end)
	rawset(NpcType, "onBuyItem", function(self, f)
		if type(f) ~= "function" then
			return setBuy(self, f)
		end
		return setBuy(self, function(npc, player, ...)
			local before = player:getMoney() + player:getBankBalance()
			A.inNpcBuy = true
			local ok, r = pcall(f, npc, player, ...)
			A.inNpcBuy = false
			pcall(A.noteMoney, os.time(), "out", "NPC shops", before - (player:getMoney() + player:getBankBalance()))
			if not ok then
				error(r, 0)
			end
			return r
		end)
	end)
end
