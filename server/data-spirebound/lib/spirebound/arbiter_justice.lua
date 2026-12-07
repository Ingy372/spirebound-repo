-- The Arbiter, version 2, step 5 (roadmap AI2h, takes over AI2a; design
-- docs/superpowers/specs/2026-11-29-arbiter-v2-design.md 5.6; Jay's answers Q126, Q130, Q131): standing and justice.
--   standing     : every climber's standing with the Arbiter, visible to all (on !ledger and when you look at them,
--                  Q130). Up for helping newer climbers, defending the gate, hunting a declared predator, reporting a
--                  breach; down for preying on new players and deserting arena events. Titles and a warmer tone only,
--                  never power in a fight.
--   the ward     : after a second preying death a new player is shielded from other players for an hour, before
--                  anything happens to the killer.
--   the ladder   : (Q126) first offence, a warning naming the guild and a bounty on its predators paid by the Arbiter;
--                  again within a week, a Hunt (level 4): the predators glow for 30 minutes, killing one pays and gives no
--                  skull; a third time, the Warden-Mage hunts the guild's members for an hour. Every step is logged with
--                  its evidence; /arbiter end cancels it.
--   roll call    : (Q131) when a character hunts like a hidden bot (hours of unbroken killing) a harmless wisp appears
--                  beside it and waits to be touched; three misses in a day and it gets the usual cavebot cut (45%
--                  experience, 50% loot) and is flagged for Jay. No bans.
--   tripwires    : (Q131) gold or levels arriving far faster than the best possible hunt alert Jay with the evidence;
--                  trading holds stay on the "watch" rung for the first season (alerts only).
-- Numbers: Claude's call, Jay can veto. Pure rules first (tests: scripts/spirebound/tests/test_arbiter_justice.lua).

local A = SpireArbiter

A.STANDING = {
	helped = 2, defended = 3, hunted = 5, breach = 5, petition = 3,
	preyed = -5, deserted = -2,
	titles = { { at = 50, title = "Honoured by the Arbiter", tone = "warm" }, { at = 20, title = "Trusted of the Arbiter", tone = "warm" },
		{ at = -14, title = nil, tone = "plain" }, { at = -math.huge, title = "Marked by the Arbiter", tone = "cold" } },
}

A.JUSTICE = {
	wardAfter = 2, -- the second preying death of the same new player within a day
	wardSeconds = 3600,
	again = 7 * 86400, -- "again within a week" climbs the ladder
	bountyPerLevel = 50, bountyMax = 5000, -- the Arbiter's bounty on a predator: 50 gold a level, at most 5,000
	huntMinutes = 30, huntPay = 2000,
	wardenMinutes = 60,
}

A.ROLLCALL = {
	pattern = 2 * 3600, -- two hours of unbroken killing (no 15-minute break)
	answer = 60, -- seconds to touch the wisp
	every = 30 * 60, -- at most one roll call each half hour
	misses = 3,
	-- CR5 open item O7: was 2177, which in this engine version is a closed fence gate (it blocked its tile). 3061 is the
	-- life crystal the comment meant; a crystal with the action id below can't be picked up or moved (the move guard in
	-- scripts/spirebound/arbiter_justice.lua). Its own picture is ART_REQUESTS.md "wisp".
	wispItem = 3061,
	wispAction = 48120,
}

A.TRIPWIRE = {
	goldPerMinute = 20000, -- Floor 1's best hunt brings well under 1,000 gold a minute; 20 times that is impossible
	expPerMinute = 40000, -- likewise for experience
	-- QA5 weapon qualities: the model gives one Masterwork per 40 hours of elite or group hunting (limit on bad luck at
	-- twice that), so three for one character in a day, or a server-wide flood, is treated like a flood of gold
	masterworkPerDay = 3,
	masterworkServerPerDay = 25,
}

-- Pure: the title and tone for a standing
function A.standingTitle(s)
	for _, t in ipairs(A.STANDING.titles) do
		if (s or 0) >= t.at then
			return t.title, t.tone
		end
	end
	return nil, "plain"
end

-- Pure: should a new player's death to a predator bring the ward? deaths = times of preying deaths of this victim
function A.wardDue(deaths, now)
	local n = 0
	for _, t in ipairs(deaths or {}) do
		if now - t <= 86400 then
			n = n + 1
		end
	end
	return n >= A.JUSTICE.wardAfter
end

-- Pure: the next step of the ladder for a target. rec = { step, lastAt } (nil: never punished); returns the step
-- (1 warning and bounty, 2 Hunt, 3 Warden-Mage). The caller only asks when enough NEW preying kills (since the last
-- step) were recorded, so the same kills are never punished twice.
function A.nextStep(rec, now)
	if not rec or not rec.step or rec.step == 0 then
		return 1
	end
	if now - (rec.lastAt or 0) <= A.JUSTICE.again then
		return math.min(3, rec.step + 1)
	end
	return 1 -- a clean week: back to a warning
end

-- Pure: the Arbiter's bounty on a predator of this level
function A.bountyFor(level)
	return math.min(A.JUSTICE.bountyMax, level * A.JUSTICE.bountyPerLevel)
end

-- Pure: roll call: does this hunt look like a hidden bot? rec = SpireCavebot track record
function A.rollcallDue(rec, now, lastCall, pattern, every)
	if not rec or not rec.huntStart or not rec.lastKill then
		return false
	end
	if now - rec.lastKill > 5 * 60 then
		return false -- not hunting right now
	end
	if lastCall and now - lastCall < (every or A.ROLLCALL.every) then
		return false
	end
	return now - rec.huntStart >= (pattern or A.ROLLCALL.pattern)
end

-- Pure: tripwires for one minute of one character: returns a list of { kind, amount }
function A.tripwires(goldDelta, expDelta, minutes)
	local out = {}
	minutes = math.max(1, minutes or 1)
	if (goldDelta or 0) / minutes > A.TRIPWIRE.goldPerMinute then
		table.insert(out, { kind = "gold", amount = goldDelta })
	end
	if (expDelta or 0) / minutes > A.TRIPWIRE.expPerMinute then
		table.insert(out, { kind = "experience", amount = expDelta })
	end
	return out
end

-- Pure: which Masterwork tripwires does a new drop set off? mine / server = drops today including this one
function A.masterworkTrips(mine, server)
	local out = {}
	if (mine or 0) >= A.TRIPWIRE.masterworkPerDay then
		table.insert(out, "masterwork")
	end
	if (server or 0) >= A.TRIPWIRE.masterworkServerPerDay then
		table.insert(out, "masterwork_flood")
	end
	return out
end

-- A Masterwork weapon dropped (lib/spirebound/gear.lua callers): count it for the character and the server today,
-- and alert Jay with the evidence when a tripwire is crossed (once per kind per day)
A.mwDay = A.mwDay or { day = -1, server = 0, alerted = {} }
function A.noteMasterwork(p, itemName)
	local t = os.time()
	local today = math.floor(t / 86400)
	if A.mwDay.day ~= today then
		A.mwDay = { day = today, server = 0, alerted = {} }
	end
	A.mwDay.server = A.mwDay.server + 1
	local k = p:kv():scoped("spirebound")
	local mine = (k:get("mw_day") == today and (k:get("mw_today") or 0) or 0) + 1
	k:set("mw_day", today)
	k:set("mw_today", mine)
	for _, kind in ipairs(A.masterworkTrips(mine, A.mwDay.server)) do
		local key = kind == "masterwork" and (kind .. p:getGuid()) or kind
		if not A.mwDay.alerted[key] then
			A.mwDay.alerted[key] = true
			A.alert("tripwire_" .. kind, p:getGuid(), p:getName(), string.format("%d Masterwork weapons today for this character, %d on the server (latest: %s, level %d)",
				mine, A.mwDay.server, tostring(itemName or "?"), p:getLevel()))
		end
	end
end

-- Database ------------------------------------------------------------------------------------------------------
A.TABLES6 = {
	[[CREATE TABLE IF NOT EXISTS `arbiter_standing` (`guid` INT NOT NULL PRIMARY KEY, `name` VARCHAR(64) NOT NULL,
		`standing` INT NOT NULL DEFAULT 0, `updated` INT NOT NULL DEFAULT 0) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4]],
	[[CREATE TABLE IF NOT EXISTS `arbiter_standing_log` (`id` INT NOT NULL AUTO_INCREMENT PRIMARY KEY, `at` INT NOT NULL,
		`guid` INT NOT NULL, `change` INT NOT NULL, `why` VARCHAR(255) NOT NULL DEFAULT '', KEY (`guid`)) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4]],
	[[CREATE TABLE IF NOT EXISTS `arbiter_justice` (`target` VARCHAR(64) NOT NULL PRIMARY KEY, `kind` VARCHAR(8) NOT NULL,
		`step` TINYINT NOT NULL DEFAULT 0, `last_at` INT NOT NULL DEFAULT 0, `evidence` VARCHAR(255) NOT NULL DEFAULT '')
		ENGINE=InnoDB DEFAULT CHARSET=utf8mb4]],
	[[CREATE TABLE IF NOT EXISTS `arbiter_alerts` (`id` INT NOT NULL AUTO_INCREMENT PRIMARY KEY, `at` INT NOT NULL,
		`kind` VARCHAR(24) NOT NULL, `guid` INT NOT NULL DEFAULT 0, `name` VARCHAR(64) NOT NULL DEFAULT '',
		`evidence` VARCHAR(255) NOT NULL DEFAULT '', `sent` TINYINT NOT NULL DEFAULT 0, KEY (`at`)) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4]],
}

function A.createTables6()
	for _, sql in ipairs(A.TABLES6) do
		db.query((sql:gsub("%s+", " ")))
	end
end

function A.standingOf(guid)
	local q = db.storeQuery("SELECT `standing` FROM `arbiter_standing` WHERE `guid` = " .. guid)
	if not q then
		return 0
	end
	local s = Result.getNumber(q, "standing")
	Result.free(q)
	return s
end

function A.changeStanding(guid, name, change, why)
	db.query(string.format("INSERT INTO `arbiter_standing` (`guid`, `name`, `standing`, `updated`) VALUES (%d, %s, %d, %d) "
		.. "ON DUPLICATE KEY UPDATE `standing` = `standing` + VALUES(`standing`), `name` = VALUES(`name`), `updated` = VALUES(`updated`)",
		guid, db.escapeString(name), change, os.time()))
	db.query(string.format("INSERT INTO `arbiter_standing_log` (`at`, `guid`, `change`, `why`) VALUES (%d, %d, %d, %s)", os.time(), guid, change,
		db.escapeString(tostring(why or ""):sub(1, 255))))
	return A.standingOf(guid)
end

-- an alert for Jay: the report's top section, and (AI2k) his Discord once there is an address
function A.alert(kind, guid, name, evidence)
	db.query(string.format("INSERT INTO `arbiter_alerts` (`at`, `kind`, `guid`, `name`, `evidence`) VALUES (%d, %s, %d, %s, %s)", os.time(),
		db.escapeString(kind), guid or 0, db.escapeString(name or ""), db.escapeString(tostring(evidence or ""):sub(1, 255))))
	logger.info("[Spirebound] Arbiter ALERT {} {}: {}", kind, name or "", evidence or "")
end

function A.justiceRec(target)
	local q = db.storeQuery("SELECT `step`, `last_at` FROM `arbiter_justice` WHERE `target` = " .. db.escapeString(target))
	if not q then
		return nil
	end
	local r = { step = Result.getNumber(q, "step"), lastAt = Result.getNumber(q, "last_at") }
	Result.free(q)
	return r
end

function A.setJustice(target, kind, step, evidence)
	db.query(string.format("INSERT INTO `arbiter_justice` (`target`, `kind`, `step`, `last_at`, `evidence`) VALUES (%s, %s, %d, %d, %s) "
		.. "ON DUPLICATE KEY UPDATE `step` = VALUES(`step`), `last_at` = VALUES(`last_at`), `evidence` = VALUES(`evidence`)",
		db.escapeString(target), db.escapeString(kind), step, os.time(), db.escapeString(tostring(evidence or ""):sub(1, 255))))
end
