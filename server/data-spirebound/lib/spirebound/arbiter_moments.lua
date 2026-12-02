-- The Arbiter, version 2, step 3 (roadmap AI2f; design docs/superpowers/specs/2026-11-29-arbiter-v2-design.md 5.5,
-- 5.2 play styles): personal moments for every kind of player, the attention budget that keeps them fair, play styles,
-- and the !ledger page. The game's code spots each moment in seconds; no AI call is needed.
-- The attention budget (what stops favouritism): whoever has waited longest without a moment is served first, at most
-- three a day each, none while the cavebot is on, none that beats ordinary hunting for reward. Numbers: Claude's call.
-- Pure rules first (tests: scripts/spirebound/tests/test_arbiter_moments.lua).

local A = SpireArbiter

A.MOMENT = {
	perDay = 3,
	perTick = 2, -- moments served per minute across the server: with more waiting, the longest wait goes first
	expires = 10 * 60, -- a moment not served within 10 minutes is dropped (the moment has passed)
	longHunt = 2 * 3600, -- two hours in one ground
	company = 3600, -- a party of 3 or 4, an hour in one ground
	firstSteps = 30 * 60, -- a new player 30 minutes without a level
	firstStepsLevel = 12,
	hardLesson = { deaths = 3, within = 30 * 60 },
	milestones = { 100, 1000 }, -- the 100th and the 1,000th of one monster
	welcomeBack = 7 * 86400,
	rivalWindow = 86400, -- both climbed a level in the last day, same level
	fisher = { fish = 20, within = 3600 },
	wanderer = { places = 6, secretsAtMost = 2, far = 30 },
	goodDeedGap = 1.30, -- the helper is 30% or more above the one who levelled
}

-- The catalogue (design 5.5). title = how !ledger names it
A.MOMENTS = {
	noticed = { title = "Noticed" },
	oneofakind = { title = "The one-of-a-kind" },
	long_hunt = { title = "The long hunt" },
	company = { title = "Company" },
	first_steps = { title = "First steps" },
	hard_lesson = { title = "Hard lesson" },
	milestone = { title = "Milestone" },
	welcome_back = { title = "Welcome back" },
	rival = { title = "Rival" },
	good_deed = { title = "Good deed" },
	fishers_hour = { title = "Fisher's hour" },
	wanderers_sign = { title = "Wanderer's sign" },
}

-- Pure: may this player have a moment now? s = { count (moments today), cavebot, paused, kindToday (this kind already
-- today), staff }
function A.momentAllowed(s)
	if s.paused then
		return false, "the Arbiter is paused"
	end
	if s.staff then
		return false, "staff"
	end
	if s.cavebot then
		return false, "the cavebot is on"
	end
	if (s.count or 0) >= A.MOMENT.perDay then
		return false, "three moments today already"
	end
	if s.kindToday then
		return false, "this kind of moment already today"
	end
	return true
end

-- Pure: the order to serve candidates in: longest wait first (waited = seconds since the player's last moment, or
-- since they were first seen if they never had one); ties by the earliest candidate
function A.momentOrder(cands)
	table.sort(cands, function(a, b)
		if a.waited ~= b.waited then
			return a.waited > b.waited
		end
		return (a.at or 0) < (b.at or 0)
	end)
	return cands
end

-- Pure: is this a milestone count? (the 100th or the 1,000th of one monster)
function A.isMilestone(n)
	for _, m in ipairs(A.MOMENT.milestones) do
		if n == m then
			return true
		end
	end
	return false
end

-- Pure: three deaths within half an hour? deaths = list of times
function A.hardLesson(deaths, now)
	local n = 0
	for _, t in ipairs(deaths or {}) do
		if now - t <= A.MOMENT.hardLesson.within then
			n = n + 1
		end
	end
	return n >= A.MOMENT.hardLesson.deaths
end

-- Pure: rivals among climbers online: { { guid, level, climbedAt } } -> pairs { a, b } within one level of each other
-- ("climbing at your pace") who both climbed a level within the window. Each climber appears in at most one pair.
function A.rivals(list, now, window)
	local climbing, out = {}, {}
	for _, c in ipairs(list) do
		if c.climbedAt and now - c.climbedAt <= (window or A.MOMENT.rivalWindow) then
			table.insert(climbing, c)
		end
	end
	table.sort(climbing, function(a, b)
		if a.level ~= b.level then
			return a.level < b.level
		end
		return a.guid < b.guid
	end)
	local i = 1
	while i < #climbing do
		if climbing[i + 1].level - climbing[i].level <= 1 then
			table.insert(out, { climbing[i], climbing[i + 1] })
			i = i + 2
		else
			i = i + 1
		end
	end
	return out
end

-- Pure: the ground that suits a level best (its band's middle nearest the level), from a list of grounds
function A.bestGroundFor(level, grounds, floor)
	local best, bestD
	for _, g in ipairs(grounds) do
		if A.floorOf(g.id) == (floor or 1) and level >= g.lo - 1 and level <= g.hi then
			local d = math.abs((g.lo + g.hi) / 2 - level)
			if not best or d < bestD then
				best, bestD = g, d
			end
		end
	end
	return best
end

-- Pure: a play style from a week's counts { kills, places, fish, pvp, helped, partyMinutes, minutes }
A.STYLES = { hunter = "hunter", explorer = "explorer", fisher = "fisher", fighter = "fighter", helper = "helper", group = "group player" }
function A.playStyle(c)
	local minutes = math.max(1, c.minutes or 0)
	local scores = {
		hunter = (c.kills or 0) / minutes, -- kills a minute
		explorer = (c.places or 0) / 8, -- distinct places a week
		fisher = (c.fish or 0) / 40,
		fighter = (c.pvp or 0) / 3,
		helper = (c.helped or 0) / 2,
		group = (c.partyMinutes or 0) / minutes * 1.5,
	}
	local best, bestS = "hunter", -1
	for _, k in ipairs({ "hunter", "explorer", "fisher", "fighter", "helper", "group" }) do
		if scores[k] > bestS then
			best, bestS = k, scores[k]
		end
	end
	return best
end

-- Database ------------------------------------------------------------------------------------------------------

A.TABLES4 = {
	[[CREATE TABLE IF NOT EXISTS `arbiter_moments` (`id` INT NOT NULL AUTO_INCREMENT PRIMARY KEY, `at` INT NOT NULL,
		`guid` INT NOT NULL, `kind` VARCHAR(24) NOT NULL, `line` VARCHAR(255) NOT NULL DEFAULT '', KEY (`guid`), KEY (`at`))
		ENGINE=InnoDB DEFAULT CHARSET=utf8mb4]],
}

function A.createTables4()
	for _, sql in ipairs(A.TABLES4) do
		db.query((sql:gsub("%s+", " ")))
	end
end

function A.recordMoment(guid, kind, line, t)
	db.query(string.format("INSERT INTO `arbiter_moments` (`at`, `guid`, `kind`, `line`) VALUES (%d, %d, %s, %s)", t or os.time(), guid,
		db.escapeString(kind), db.escapeString(tostring(line or ""):sub(1, 255))))
end

-- moments of one player: { { at, kind, line } }, newest first
function A.momentsOf(guid, limit)
	local out = {}
	local q = db.storeQuery("SELECT `at`, `kind`, `line` FROM `arbiter_moments` WHERE `guid` = " .. guid .. " ORDER BY `id` DESC LIMIT " .. (limit or 20))
	if q then
		repeat
			table.insert(out, { at = Result.getNumber(q, "at"), kind = Result.getString(q, "kind"), line = Result.getString(q, "line") })
		until not Result.next(q)
		Result.free(q)
	end
	return out
end
