-- The Arbiter: the AI that keeps the Spire (design: docs/superpowers/specs/2026-11-29-arbiter-design.md).
-- The game side has three jobs:
--   the ledger   : counts players per hunting ground every minute, kills, deaths, every PvP kill, every event's outcome
--   the director : the only part that changes the world. It carries out an order from the helper
--                  (tools/arbiter/arbiter.py) only if every hard limit below passes; the limits live here, in code,
--                  never in the AI's instructions ("two minds": the AI decides, the code checks)
--   local surprises: "Noticed" (a lone explorer far from everyone meets a rare roamer), decided here in seconds
-- With the helper offline (no AI key, helper stopped, or in dry run) the old 3-hour world-event timer runs instead.
-- Pure rules first (tested in scripts/spirebound/tests/test_arbiter.lua), game helpers after.

SpireArbiter = SpireArbiter or {
	TICK = 60, -- the ledger counts every minute
	FLUSH = 300, -- and writes to the database every 5 minutes
	ORDERS = 30, -- the director looks for new orders every 30 seconds
	HELPER_GONE = 30 * 60, -- no word from the helper for 30 minutes: the Arbiter is offline, the old timer takes over
	KEEP_DAYS = 60,

	-- The scale (design 4.2). Numbers are Claude's call, Jay can veto.
	-- gap = seconds after any level-2+ event before this one may start; perDay = most of this level in 24 hours
	LEVELS = {
		[1] = { perHour = 6 },
		[2] = { gap = 30 * 60, perDay = 12, minOnline = 1 },
		[3] = { gap = 2 * 3600, perDay = 6, minOnline = 4 }, -- v2 design 5.10: level 3 from the 4-10 band up
		[4] = { gap = 24 * 3600, perDay = 1, minOnline = 6, needsJay = false },
		[5] = { gap = 7 * 86400, perDay = 1, minOnline = 6, needsJay = true },
	},
	-- What the director may run, by kind. Levels 4 and 5 have no content yet (waits for Jay, Q124-Q126).
	CATALOGUE = {
		frenzy = { level = 2, minutes = 45, ground = true, title = "Frenzy" },
		fishing = { level = 2, minutes = 45, ground = false, title = "Fishing Frenzy" },
		incursion = { level = 3, minutes = 30, ground = true, title = "Incursion" },
		champion = { level = 3, minutes = 60, ground = true, title = "Wandering Champion" },
	},
	-- kinds that use the shared event state (SpireEvents.active: the Frenzy loot bonus, the fishing luck)
	SHARED = { frenzy = true, fishing = true },
	TEXT_MAX = 160,

	-- Noticed (design 4.3)
	NOTICED = {
		chance = 0.04, -- per qualifying minute; the helper may set 0.01 - 0.08
		chanceMin = 0.01, chanceMax = 0.08,
		alone = 40, -- tiles from every other player
		lonely = 10 * 60, -- seconds alone before it may happen
		fought = 5 * 60, -- must have hit or been hit by a monster this recently (no AFK farming)
		minLevel = 8,
		near = 4, -- the roamer appears this many tiles away
		above = 5, -- pick the roamer whose levels reach a little above the player's ("just outside your ability")
	},

	-- New-player protection and the watch (design 4.4; Jay, 2026-11-29: "level 20 but players can opt out ... the
	-- protection level can grow as the level cap grows"). Math: Claude's call, Jay can veto (Q123).
	PROTECT_BASE = 20,
	PROTECT_SHARE = 0.25, -- protected below a quarter of the highest open floor's top level, never below 20
	OPT_OUT_LEVEL = 10,
	OPT_LOCK = 24 * 3600,
	NEW_BAND = 1 / 3, -- "new players" for the watch: protected level up to a third above it (Floor 1: 20-27)
	PREY_GAP = 1.30, -- the killer is 30% or more above the victim
	PREDATOR_PLAYER = 3, -- preying kills in 24 hours
	PREDATOR_GUILD = 6, PREDATOR_GUILD_MEMBERS = 2,

	-- live state
	hours = {}, -- "hour|ground" -> { pm, players = { guid = true }, kills, deaths }
	online = {}, -- hour -> { peak, minutes }
	alone = {}, -- guid -> time first seen alone
	fought = {}, -- guid -> last time in a fight with a monster
	noticed = {}, -- guid -> day number last noticed
	noticedHour = {}, -- hour -> count
	history = {}, -- recent events { at, level, kind } (also reloaded from the database on start)
	running = nil, -- the event now running { kind, level, ground, at, id, players = {}, kills, deaths }
}

local A = SpireArbiter

-- Pure: which floor a hunting ground is on ("f3_..." is Floor 3, everything else Floor 1)
function A.floorOf(gid)
	return tonumber(tostring(gid):match("^f(%d+)_")) or 1
end

-- Pure: the top level of a floor's grounds (grounds = SpireWilds.grounds)
function A.floorTop(grounds, floor)
	local top = 0
	for _, g in ipairs(grounds) do
		if A.floorOf(g.id) == floor and (g.hi or 0) > top then
			top = g.hi
		end
	end
	return top
end

-- Pure: below this level a player is protected from PvP, given the highest open floor
function A.protectedBelow(grounds, highestOpen)
	return math.max(A.PROTECT_BASE, math.floor(A.floorTop(grounds, highestOpen) * A.PROTECT_SHARE))
end

-- Pure: is a victim of this level a "new player" for the watch? (protected level up to a third above it, or below it
-- having opted out)
function A.isNewPlayer(level, protectedBelow)
	return level < math.floor(protectedBelow * (1 + A.NEW_BAND) + 0.5)
end

-- Pure: does a PvP kill count as preying on a new player? k = { level }, v = { level }, zone, unjust
function A.isPreying(kLevel, vLevel, zone, unjust, protectedBelow)
	if not unjust or zone == "contested" or zone == "deadzone" then
		return false
	end
	return A.isNewPlayer(vLevel, protectedBelow) and kLevel >= vLevel * A.PREY_GAP
end

-- Pure: who is a predator? kills = { { at, killer, guild }, ... } preying kills; returns players = { [name] = n },
-- guilds = { [guild] = n } over the threshold in the 24 hours before now
function A.predators(kills, now)
	local byPlayer, byGuild, members = {}, {}, {}
	for _, k in ipairs(kills) do
		if now - k.at <= 86400 then
			byPlayer[k.killer] = (byPlayer[k.killer] or 0) + 1
			if k.guild and k.guild ~= "" then
				byGuild[k.guild] = (byGuild[k.guild] or 0) + 1
				members[k.guild] = members[k.guild] or {}
				members[k.guild][k.killer] = true
			end
		end
	end
	local players, guilds = {}, {}
	for name, n in pairs(byPlayer) do
		if n >= A.PREDATOR_PLAYER then
			players[name] = n
		end
	end
	for g, n in pairs(byGuild) do
		local m = 0
		for _ in pairs(members[g]) do
			m = m + 1
		end
		if n >= A.PREDATOR_GUILD and m >= A.PREDATOR_GUILD_MEMBERS then
			guilds[g] = n
		end
	end
	return players, guilds
end

-- Pure: the hour an instant falls in (unix hour start)
function A.hourOf(t)
	return t - t % 3600
end

-- Pure: may this order run? order = { kind, level, ground, text }, s = { now, online, history = { {at, level, kind} },
--   running (bool), groundOk = fn(gid) -> bool, why }, returns true or false + reason
function A.check(order, s)
	local c = A.CATALOGUE[order.kind or ""]
	if not c then
		return false, "not in the catalogue: " .. tostring(order.kind)
	end
	local level = c.level -- the catalogue sets the level; the AI can't promote or demote an event
	local L = A.LEVELS[level]
	if L.needsJay and not order.approved then
		return false, "level " .. level .. " needs Jay's approval"
	end
	-- one event at a time, except in the 31+ band (v2 design 5.10): a second one on a different ground, of a kind that
	-- doesn't use the shared event state (Frenzy and fishing bonuses read SpireEvents.active)
	local running = s.running == true and 1 or (tonumber(s.running) or 0)
	local band = s.band
	if band and level > band.maxLevel then
		return false, string.format("level %d is too big for %d climbers online (%s band)", level, s.online or 0, band.id)
	end
	if running > 0 then
		local allowed = band and band.concurrent or 1
		if running >= allowed then
			return false, "an event is already running"
		end
		if A.SHARED[order.kind] or not c.ground or (s.runningGrounds or {})[order.ground or ""] then
			return false, "only a different ground's incursion or champion may run beside another event"
		end
	end
	if (s.online or 0) < (L.minOnline or 0) then
		return false, string.format("level %d needs %d players online (%d)", level, L.minOnline, s.online or 0)
	end
	if c.ground then
		if not order.ground or not s.groundOk(order.ground) then
			return false, "not an allowed hunting ground: " .. tostring(order.ground)
		end
	end
	local sameDay = 0
	for _, h in ipairs(s.history or {}) do
		-- a bigger-or-equal event blocks this level for its own gap; any level 2+ blocks everything for 30 minutes
		local need = h.level >= level and L.gap or A.LEVELS[2].gap
		if h.level >= 2 and need and s.now - h.at < need then
			return false, string.format("too soon after the last event (%s, %d min ago)", h.kind, math.floor((s.now - h.at) / 60))
		end
		if h.level == level and s.now - h.at < 86400 then
			sameDay = sameDay + 1
		end
	end
	if L.perDay and sameDay >= L.perDay then
		return false, string.format("already %d level-%d events today", sameDay, level)
	end
	if order.text and #order.text > A.TEXT_MAX then
		return false, "announcement too long"
	end
	return true
end

-- Pure: may a hunting ground be an event's target? Not a starter (Guarded) training ground for level 3 events
-- (new players), never a ground that doesn't exist
function A.groundAllowed(g, level)
	if not g then
		return false
	end
	if level >= 3 and g.guarded then
		return false
	end
	return true
end

-- Pure: which roamer for a noticed player of this level? roamers = { { id, lo, hi } }; the one whose band reaches
-- a little above the player (lo <= level + above), the highest such; nil if none fits
function A.noticedRoamer(roamers, level)
	local best
	for _, r in ipairs(roamers) do
		if r.lo <= level + A.NOTICED.above and r.hi >= level then
			if not best or r.lo > best.lo then
				best = r
			end
		end
	end
	return best
end

-- Pure: is this player eligible for Noticed right now? p = { level, zone, guarded (in a starter ground), aloneSince,
-- lastFight, lastNoticedDay }, now, day
function A.noticedEligible(p, now, day)
	local N = A.NOTICED
	if p.level < N.minLevel or p.zone == "town" or p.zone == "guarded" or p.guarded then
		return false
	end
	if p.lastNoticedDay == day then
		return false
	end
	if not p.aloneSince or now - p.aloneSince < N.lonely then
		return false
	end
	return p.lastFight ~= nil and now - p.lastFight <= N.fought
end

-- Pure: keep the noticed chance inside its limits whatever the helper asks for
function A.clampChance(x)
	x = tonumber(x) or A.NOTICED.chance
	return math.max(A.NOTICED.chanceMin, math.min(A.NOTICED.chanceMax, x))
end

-- Pure: a safe announcement (no control characters, no quotes that break SQL logs, trimmed); nil if empty
function A.cleanText(t)
	if type(t) ~= "string" then
		return nil
	end
	t = t:gsub("[%c]", " "):gsub("%s+", " "):gsub("^%s+", ""):gsub("%s+$", "")
	if t == "" or #t > A.TEXT_MAX then
		return nil
	end
	return t
end

-- Game helpers ------------------------------------------------------------------------------------------------

function A.ground(gid)
	for _, g in ipairs(SpireWilds.grounds) do
		if g.id == gid then
			return g
		end
	end
end

-- The hunting ground a position is in (any level the ground covers), or nil
function A.groundAt(pos)
	for _, g in ipairs(SpireWilds.grounds) do
		local onLevel = pos.z == g.z or (g.zs ~= nil and g.zs[pos.z] == true)
		if onLevel and pos.x >= g.x1 and pos.x <= g.x2 and pos.y >= g.y1 and pos.y <= g.y2 then
			return g.id
		end
	end
end

-- Where a position counts in the ledger: a ground id, "town" or "wilds"
function A.placeOf(pos)
	local gid = A.groundAt(pos)
	if gid then
		return gid
	end
	return SpirePvP.zoneAt(pos) == "town" and "town" or "wilds"
end

function A.currentProtection()
	return A.protectedBelow(SpireWilds.grounds, Floors.highestOpen())
end

function A.state(key)
	local q = db.storeQuery("SELECT `v` FROM `arbiter_state` WHERE `k` = " .. db.escapeString(key))
	if not q then
		return nil
	end
	local v = Result.getString(q, "v")
	Result.free(q)
	return v
end

function A.setState(key, value)
	db.query("INSERT INTO `arbiter_state` (`k`, `v`) VALUES (" .. db.escapeString(key) .. ", " .. db.escapeString(tostring(value))
		.. ") ON DUPLICATE KEY UPDATE `v` = VALUES(`v`)")
end

-- Is the Arbiter in charge of world events? Version 2: yes unless Jay switched its brain off (`/arbiter brain off`);
-- with no AI key its instinct layer (lib/spirebound/arbiter_brain.lua) chooses. Only then does the old timer run.
-- Paused still counts as in charge: a paused Arbiter starts nothing, and neither does the old timer.
function A.inCharge(now)
	return A.state("brain") ~= "off"
end

-- Is the AI layer live? (helper seen recently, in live mode, with a key)
function A.aiLive(now)
	local seen = tonumber(A.state("helper_seen") or "0") or 0
	return A.state("mode") == "live" and (now or os.time()) - seen < A.HELPER_GONE
end

function A.paused()
	return A.state("paused") == "1"
end

A.TABLES = {
	[[CREATE TABLE IF NOT EXISTS `arbiter_ground_hours` (`hour` INT NOT NULL, `ground` VARCHAR(32) NOT NULL,
		`player_minutes` INT NOT NULL DEFAULT 0, `players` INT NOT NULL DEFAULT 0, `kills` INT NOT NULL DEFAULT 0,
		`deaths` INT NOT NULL DEFAULT 0, PRIMARY KEY (`hour`, `ground`)) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4]],
	[[CREATE TABLE IF NOT EXISTS `arbiter_online` (`hour` INT NOT NULL PRIMARY KEY, `peak` INT NOT NULL DEFAULT 0,
		`player_minutes` INT NOT NULL DEFAULT 0) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4]],
	[[CREATE TABLE IF NOT EXISTS `arbiter_pvp` (`id` INT NOT NULL AUTO_INCREMENT PRIMARY KEY, `at` INT NOT NULL,
		`killer` VARCHAR(64) NOT NULL, `killer_level` INT NOT NULL, `killer_guild` VARCHAR(64) NOT NULL DEFAULT '',
		`victim` VARCHAR(64) NOT NULL, `victim_level` INT NOT NULL, `victim_guild` VARCHAR(64) NOT NULL DEFAULT '',
		`zone` VARCHAR(16) NOT NULL, `place` VARCHAR(32) NOT NULL, `unjust` TINYINT NOT NULL DEFAULT 0,
		`preying` TINYINT NOT NULL DEFAULT 0, KEY (`at`)) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4]],
	[[CREATE TABLE IF NOT EXISTS `arbiter_events` (`id` INT NOT NULL AUTO_INCREMENT PRIMARY KEY, `at` INT NOT NULL,
		`ended` INT NOT NULL DEFAULT 0, `level` TINYINT NOT NULL, `kind` VARCHAR(32) NOT NULL,
		`place` VARCHAR(32) NOT NULL DEFAULT '', `source` VARCHAR(16) NOT NULL, `order_id` INT NOT NULL DEFAULT 0,
		`text` VARCHAR(255) NOT NULL DEFAULT '', `players` INT NOT NULL DEFAULT 0, `kills` INT NOT NULL DEFAULT 0,
		`deaths` INT NOT NULL DEFAULT 0, `result` VARCHAR(64) NOT NULL DEFAULT '', KEY (`at`))
		ENGINE=InnoDB DEFAULT CHARSET=utf8mb4]],
	[[CREATE TABLE IF NOT EXISTS `arbiter_orders` (`id` INT NOT NULL AUTO_INCREMENT PRIMARY KEY, `created` INT NOT NULL,
		`kind` VARCHAR(32) NOT NULL, `place` VARCHAR(32) NOT NULL DEFAULT '', `text` VARCHAR(255) NOT NULL DEFAULT '',
		`reason` VARCHAR(255) NOT NULL DEFAULT '', `approved` TINYINT NOT NULL DEFAULT 0,
		`status` VARCHAR(16) NOT NULL DEFAULT 'new', `handled` INT NOT NULL DEFAULT 0,
		`why` VARCHAR(255) NOT NULL DEFAULT '', KEY (`status`)) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4]],
	[[CREATE TABLE IF NOT EXISTS `arbiter_state` (`k` VARCHAR(32) NOT NULL PRIMARY KEY, `v` VARCHAR(255) NOT NULL)
		ENGINE=InnoDB DEFAULT CHARSET=utf8mb4]],
}

function A.createTables()
	for _, sql in ipairs(A.TABLES) do
		db.query((sql:gsub("%s+", " ")))
	end
end

-- Ledger: one minute of presence for a player at a place
function A.notePresence(hour, place, guid)
	local key = hour .. "|" .. place
	local h = A.hours[key] or { pm = 0, players = {}, kills = 0, deaths = 0 }
	A.hours[key] = h
	h.pm = h.pm + 1
	h.players[guid] = true
end

function A.noteKill(hour, place)
	local key = hour .. "|" .. place
	local h = A.hours[key] or { pm = 0, players = {}, kills = 0, deaths = 0 }
	A.hours[key] = h
	h.kills = h.kills + 1
end

function A.noteDeath(hour, place)
	local key = hour .. "|" .. place
	local h = A.hours[key] or { pm = 0, players = {}, kills = 0, deaths = 0 }
	A.hours[key] = h
	h.deaths = h.deaths + 1
end

-- Write what the ledger holds; counts are added, distinct players kept as the larger value. Old hours leave memory.
function A.flush(now)
	local thisHour = A.hourOf(now)
	for key, h in pairs(A.hours) do
		local hour, place = key:match("^(%d+)|(.+)$")
		local n = 0
		for _ in pairs(h.players) do
			n = n + 1
		end
		if h.pm > 0 or h.kills > 0 or h.deaths > 0 then
			db.query(string.format("INSERT INTO `arbiter_ground_hours` (`hour`, `ground`, `player_minutes`, `players`, `kills`, `deaths`) "
				.. "VALUES (%d, %s, %d, %d, %d, %d) ON DUPLICATE KEY UPDATE `player_minutes` = `player_minutes` + VALUES(`player_minutes`), "
				.. "`players` = GREATEST(`players`, VALUES(`players`)), `kills` = `kills` + VALUES(`kills`), `deaths` = `deaths` + VALUES(`deaths`)",
				tonumber(hour), db.escapeString(place), h.pm, n, h.kills, h.deaths))
		end
		if tonumber(hour) < thisHour then
			A.hours[key] = nil
		else
			h.pm, h.kills, h.deaths = 0, 0, 0 -- keep the players seen this hour for the distinct count
		end
	end
	for hour, o in pairs(A.online) do
		db.query(string.format("INSERT INTO `arbiter_online` (`hour`, `peak`, `player_minutes`) VALUES (%d, %d, %d) "
			.. "ON DUPLICATE KEY UPDATE `peak` = GREATEST(`peak`, VALUES(`peak`)), `player_minutes` = `player_minutes` + VALUES(`player_minutes`)",
			hour, o.peak, o.minutes))
		if hour < thisHour then
			A.online[hour] = nil
		else
			o.minutes = 0
		end
	end
end

-- Thin the ledger: hours older than KEEP_DAYS go (the daily report has already summed them)
function A.prune(now)
	local cut = now - A.KEEP_DAYS * 86400
	db.query("DELETE FROM `arbiter_ground_hours` WHERE `hour` < " .. cut)
	db.query("DELETE FROM `arbiter_online` WHERE `hour` < " .. cut)
	db.query("DELETE FROM `arbiter_pvp` WHERE `at` < " .. cut)
	db.query("DELETE FROM `arbiter_orders` WHERE `created` < " .. cut)
end

-- Preying kills of the last 24 hours, for the watch
function A.recentPreying(now)
	local out = {}
	local q = db.storeQuery("SELECT `at`, `killer`, `killer_guild` FROM `arbiter_pvp` WHERE `preying` = 1 AND `at` >= " .. (now - 86400))
	if q then
		repeat
			table.insert(out, { at = Result.getNumber(q, "at"), killer = Result.getString(q, "killer"), guild = Result.getString(q, "killer_guild") })
		until not Result.next(q)
		Result.free(q)
	end
	return out
end

-- Record a PvP kill (from the death script); returns whether it counted as preying
function A.recordPvp(killer, victim, zone, unjust, now)
	local prot = A.currentProtection()
	local kg = killer:getGuild() and killer:getGuild():getName() or ""
	local vg = victim:getGuild() and victim:getGuild():getName() or ""
	local preying = A.isPreying(killer:getLevel(), victim:getLevel(), zone, unjust, prot)
	db.query(string.format("INSERT INTO `arbiter_pvp` (`at`, `killer`, `killer_level`, `killer_guild`, `victim`, `victim_level`, `victim_guild`, `zone`, `place`, `unjust`, `preying`) "
		.. "VALUES (%d, %s, %d, %s, %s, %d, %s, %s, %s, %d, %d)", now, db.escapeString(killer:getName()), killer:getLevel(), db.escapeString(kg),
		db.escapeString(victim:getName()), victim:getLevel(), db.escapeString(vg), db.escapeString(zone), db.escapeString(A.placeOf(victim:getPosition())),
		unjust and 1 or 0, preying and 1 or 0))
	if preying then
		logger.info("[Spirebound] Arbiter: {} (level {}) preyed on {} (level {})", killer:getName(), killer:getLevel(), victim:getName(), victim:getLevel())
	end
	return preying
end

-- Load the last week's events (for the limits) after a restart
function A.loadHistory(now)
	A.history = {}
	local q = db.storeQuery("SELECT `at`, `level`, `kind` FROM `arbiter_events` WHERE `level` >= 2 AND `at` >= " .. (now - 7 * 86400) .. " ORDER BY `at`")
	if q then
		repeat
			table.insert(A.history, { at = Result.getNumber(q, "at"), level = Result.getNumber(q, "level"), kind = Result.getString(q, "kind") })
		until not Result.next(q)
		Result.free(q)
	end
end

-- Start recording an event; returns its row id
function A.eventStarted(kind, level, place, source, orderId, text, now)
	db.query(string.format("INSERT INTO `arbiter_events` (`at`, `level`, `kind`, `place`, `source`, `order_id`, `text`) VALUES (%d, %d, %s, %s, %s, %d, %s)",
		now, level, db.escapeString(kind), db.escapeString(place or ""), db.escapeString(source), orderId or 0, db.escapeString(text or "")))
	local id = 0
	local q = db.storeQuery("SELECT MAX(`id`) AS `id` FROM `arbiter_events`")
	if q then
		id = Result.getNumber(q, "id")
		Result.free(q)
	end
	if level >= 2 then
		table.insert(A.history, { at = now, level = level, kind = kind })
	end
	return id
end

function A.eventEnded(id, players, kills, deaths, result, now)
	db.query(string.format("UPDATE `arbiter_events` SET `ended` = %d, `players` = %d, `kills` = %d, `deaths` = %d, `result` = %s WHERE `id` = %d",
		now, players, kills, deaths, db.escapeString(result or ""), id))
end
