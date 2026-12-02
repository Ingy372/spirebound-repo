-- The Arbiter, version 2, step 2 (roadmap AI2e; design docs/superpowers/specs/2026-11-29-arbiter-v2-design.md 5.3,
-- 5.4 mood, 7): dials, the Arbiter's favour, the Spire's mood, the move log behind /arbiter why and undo, pause, and
-- the trust ladder. A dial is a number the Arbiter may move by itself, one step a day at most, inside a band written
-- here in code; outside the band it can only ask Jay. Monster strength, drop tables, prices and experience stages are
-- NOT dials (Q128). Pure rules first (tests: scripts/spirebound/tests/test_arbiter_dials.lua). Numbers: Claude's call.

local A = SpireArbiter

-- The bands. step = the most one move may change it; default = where it starts and where "undo" of the first move goes
A.DIALS = {
	noticed = { min = 1, max = 8, step = 1, default = 4, unit = "% a minute", text = "Noticed chance" },
	roamers = { min = 50, max = 200, step = 25, default = 100, unit = "% of the usual rhythm", text = "Rare roamer rhythm" },
	rhythm = { min = -2, max = 2, step = 1, default = 0, unit = " (busier is higher)", text = "Event rhythm" },
	bounty = { min = -20, max = 20, step = 5, default = 0, unit = "% bounty pay", text = "Bounty pay" },
}

-- The favour (a dial per hunting ground): an ignored ground gains +2% a day, up to +25% experience and loot, until
-- someone comes; each player-minute spent there drains a tenth of a percent.
A.FAVOUR = {
	max = 25, grow = 2, drain = 0.1,
	ignored = 30, -- fewer player-minutes than this in a day: ignored
}

-- The trust ladder (design 7): 1 watch (record only), 2 suggest (Jay says yes), 3 act and can be undone, 4 trusted.
-- Starting rungs: the design's, except where Jay's answers already decided (Q126 the justice ladder acts by itself,
-- cancelled with /arbiter end; Q131 the roll-call cut is automatic after three misses, trading holds only alert at
-- first; Q124 every level 5 needs Jay's yes).
A.TRUST = {
	ledger = 4, moments = 4, events = 4, favour = 4, watch = 4,
	dials = 3, arcs = 3, bounties = 3, oneofakind = 3, justice = 3, rollcall = 3,
	scars = 2,
	holds = 1,
}
A.RUNGS = { "watch", "suggest", "act", "trusted" }

-- The Spire's mood: one word that follows the threat of the arcs (0-100)
A.MOODS = { { below = 25, word = "Calm" }, { below = 50, word = "Stirring" }, { below = 75, word = "Restless" }, { below = math.huge, word = "Wrathful" } }

-- Pure: the mood word for a threat level
function A.moodFor(threat)
	for _, m in ipairs(A.MOODS) do
		if (threat or 0) < m.below then
			return m.word
		end
	end
	return "Wrathful"
end

-- Pure: may this dial go from current to want today? Returns the new value or nil + why. lastDay = the day it last
-- moved (one move a day), Jay's moves (byJay) may jump within the band but never leave it.
function A.dialMove(name, current, want, lastDay, today, byJay)
	local d = A.DIALS[name]
	if not d then
		return nil, "no such dial: " .. tostring(name)
	end
	want = tonumber(want)
	if not want then
		return nil, "not a number"
	end
	if want < d.min or want > d.max then
		return nil, string.format("%s stays between %s and %s%s (asked for %s): only Jay can change the band, in the code",
			d.text, d.min, d.max, d.unit, want)
	end
	if not byJay then
		if lastDay == today then
			return nil, d.text .. " already moved today"
		end
		if math.abs(want - current) > d.step then
			want = current + (want > current and d.step or -d.step)
		end
	end
	if want == current then
		return nil, d.text .. " is already there"
	end
	return want
end

-- Pure: a day of favour for one ground: grows when ignored by climbers it suits, never above the cap
function A.favourGrow(current, minutesLastDay, suitedSeen)
	if suitedSeen and (minutesLastDay or 0) < A.FAVOUR.ignored then
		return math.min(A.FAVOUR.max, (current or 0) + A.FAVOUR.grow)
	end
	return current or 0
end

-- Pure: favour after this many player-minutes of use
function A.favourDrain(current, playerMinutes)
	return math.max(0, (current or 0) - A.FAVOUR.drain * (playerMinutes or 0))
end

-- Pure: experience or loot with the favour bonus (percent)
function A.withFavour(amount, percent)
	return amount * (1 + math.max(0, math.min(A.FAVOUR.max, percent or 0)) / 100)
end

-- Pure: the boosted creature of the day from what is under-hunted (Q127). candidates = names, home = { [name] = gid },
-- minutes = { [gid] = player-minutes yesterday }, yesterday = yesterday's pick (never twice running). Ties: list order.
function A.pickBoosted(candidates, home, minutes, yesterday)
	local best, bestM
	for _, name in ipairs(candidates) do
		if name ~= yesterday then
			local m = (minutes or {})[home[name] or ""] or 0
			if not best or m < bestM then
				best, bestM = name, m
			end
		end
	end
	return best
end

-- Pure: the rung a power sits on and what it means
function A.rungOf(power, overrides)
	local r = tonumber((overrides or {})[power]) or A.TRUST[power] or 1
	return math.max(1, math.min(4, r)), A.RUNGS[math.max(1, math.min(4, r))]
end

-- Pure: the instinct layer's daily wish for a dial, from yesterday's numbers (or nil: leave it).
-- s = { avgScore (event scorecards, 0-100), lonely (climbers who hunted alone far out), rareKills, events }
function A.dialWish(name, current, s)
	if name == "rhythm" and (s.events or 0) >= 2 then
		if (s.avgScore or 50) >= 60 then
			return current + 1, string.format("events scored %d on average yesterday: a little busier", s.avgScore)
		elseif (s.avgScore or 50) <= 30 then
			return current - 1, string.format("events scored only %d on average yesterday: a little quieter", s.avgScore)
		end
	elseif name == "noticed" then
		if (s.lonely or 0) <= 2 and current < A.DIALS.noticed.max then
			return current + 1, string.format("only %d climbers hunted alone far out: Noticed a little more likely", s.lonely or 0)
		elseif (s.lonely or 0) >= 12 then
			return current - 1, string.format("%d climbers hunted alone far out: Noticed a little rarer", s.lonely)
		end
	elseif name == "roamers" then
		if (s.rareKills or 0) == 0 and (s.lonely or 0) > 0 then
			return current + 25, "no rare roamer was found yesterday: they walk a little more often"
		elseif (s.rareKills or 0) > 10 then
			return current - 25, string.format("%d rare roamers were killed yesterday: a little rarer", s.rareKills)
		end
	end
	return nil
end

-- Database ------------------------------------------------------------------------------------------------------

A.TABLES3 = {
	[[CREATE TABLE IF NOT EXISTS `arbiter_dials` (`name` VARCHAR(48) NOT NULL PRIMARY KEY, `value` DOUBLE NOT NULL,
		`moved_day` INT NOT NULL DEFAULT 0, `why` VARCHAR(255) NOT NULL DEFAULT '') ENGINE=InnoDB DEFAULT CHARSET=utf8mb4]],
	[[CREATE TABLE IF NOT EXISTS `arbiter_moves` (`id` INT NOT NULL AUTO_INCREMENT PRIMARY KEY, `at` INT NOT NULL,
		`kind` VARCHAR(16) NOT NULL, `target` VARCHAR(48) NOT NULL DEFAULT '', `before` VARCHAR(64) NOT NULL DEFAULT '',
		`after` VARCHAR(64) NOT NULL DEFAULT '', `why` VARCHAR(255) NOT NULL DEFAULT '', `undone` TINYINT NOT NULL DEFAULT 0,
		KEY (`at`)) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4]],
}

function A.createTables3()
	for _, sql in ipairs(A.TABLES3) do
		db.query((sql:gsub("%s+", " ")))
	end
end

A.dialCache = A.dialCache or {}

function A.dialRow(name)
	local q = db.storeQuery("SELECT `value`, `moved_day` FROM `arbiter_dials` WHERE `name` = " .. db.escapeString(name))
	if not q then
		return nil
	end
	local v, d = Result.getNumber(q, "value"), Result.getNumber(q, "moved_day")
	local s = Result.getString(q, "value")
	Result.free(q)
	return tonumber(s) or v, d
end

-- the dial's value now (cached for a minute: the hooks read it on every kill)
function A.dial(name)
	local c = A.dialCache[name]
	if c and os.time() - c.at < 60 then
		return c.v
	end
	local v = A.dialRow(name)
	if v == nil then
		local d = A.DIALS[name]
		v = d and d.default or 0
	end
	A.dialCache[name] = { v = v, at = os.time() }
	return v
end

-- record a move (the why behind /arbiter why, the way back for /arbiter undo)
function A.recordMove(kind, target, before, after, why)
	db.query(string.format("INSERT INTO `arbiter_moves` (`at`, `kind`, `target`, `before`, `after`, `why`) VALUES (%d, %s, %s, %s, %s, %s)",
		os.time(), db.escapeString(kind), db.escapeString(tostring(target or "")), db.escapeString(tostring(before or "")),
		db.escapeString(tostring(after or "")), db.escapeString(tostring(why or ""):sub(1, 255))))
end

function A.writeDial(name, value, day, why)
	db.query(string.format("INSERT INTO `arbiter_dials` (`name`, `value`, `moved_day`, `why`) VALUES (%s, %s, %d, %s) "
		.. "ON DUPLICATE KEY UPDATE `value` = VALUES(`value`), `moved_day` = VALUES(`moved_day`), `why` = VALUES(`why`)",
		db.escapeString(name), string.format("%.4f", value), day or 0, db.escapeString(tostring(why or ""):sub(1, 255))))
	A.dialCache[name] = { v = value, at = os.time() }
end

-- Move a dial (the Arbiter's rules, the AI layer through the same call, or Jay). Returns the new value or nil, why.
function A.setDial(name, want, why, byJay)
	if A.paused() and not byJay then
		return nil, "the Arbiter is paused"
	end
	if not byJay and A.rungOf("dials", A.trustOverrides()) < 3 then
		return nil, "dials are on the '" .. select(2, A.rungOf("dials", A.trustOverrides())) .. "' rung: suggest only"
	end
	local current, lastDay = A.dialRow(name)
	current = current or (A.DIALS[name] and A.DIALS[name].default)
	local today = A.day(os.time())
	local v, no = A.dialMove(name, current, want, lastDay, today, byJay)
	if not v then
		return nil, no
	end
	A.writeDial(name, v, today, why)
	A.recordMove("dial", name, current, v, why)
	if name == "noticed" then
		A.setState("noticed_chance", string.format("%.3f", v / 100))
	end
	return v
end

-- Favour of a ground (percent, 0 when none)
function A.favourOf(gid)
	if not gid then
		return 0
	end
	return A.dial("favour:" .. gid)
end

function A.favourAll()
	local out = {}
	for _, g in ipairs(SpireWilds.grounds) do
		local f = A.favourOf(g.id)
		if f > 0 then
			out[g.id] = f
		end
	end
	return out
end

function A.trustOverrides()
	local out = {}
	for power in pairs(A.TRUST) do
		local v = A.state("trust_" .. power)
		if v then
			out[power] = tonumber(v)
		end
	end
	return out
end

-- the arcs' threat (AI2g sets A.threatNow); 0 before any arc
function A.mood()
	return A.moodFor(A.threatNow and A.threatNow() or 0)
end

-- Undo the last move that can be undone. Returns a line saying what was undone, or nil, why.
function A.undo()
	local q = db.storeQuery("SELECT `id`, `kind`, `target`, `before`, `after`, `why` FROM `arbiter_moves` WHERE `undone` = 0 "
		.. "AND `kind` IN ('dial', 'favour', 'event', 'bounty', 'arc', 'justice', 'rollcall') ORDER BY `id` DESC LIMIT 1")
	if not q then
		return nil, "nothing to undo"
	end
	local m = { id = Result.getNumber(q, "id"), kind = Result.getString(q, "kind"), target = Result.getString(q, "target"),
		before = Result.getString(q, "before"), after = Result.getString(q, "after"), why = Result.getString(q, "why") }
	Result.free(q)
	local undoer = A.undoers and A.undoers[m.kind]
	local line
	if m.kind == "dial" or m.kind == "favour" then
		local v = tonumber(m.before) or 0
		local name = m.kind == "favour" and ("favour:" .. m.target) or m.target
		A.writeDial(name, v, A.day(os.time()), "undone by Jay")
		if name == "noticed" then
			A.setState("noticed_chance", string.format("%.3f", v / 100))
		end
		local g = m.kind == "favour" and A.ground(m.target)
		line = string.format("Undone: %s back from %s to %s.", g and ("the favour on " .. g.title) or (A.DIALS[m.target] and A.DIALS[m.target].text or m.target),
			m.after, m.before)
	elseif undoer then
		line = undoer(m)
	else
		return nil, "a " .. m.kind .. " move can't be undone here"
	end
	db.query("UPDATE `arbiter_moves` SET `undone` = 1 WHERE `id` = " .. m.id)
	A.recordMove("undo", m.kind .. ":" .. m.target, m.after, m.before, line)
	return line
end
A.undoers = A.undoers or {}
A.gmCommands = A.gmCommands or {} -- Jay's /arbiter controls, added by each step's script
