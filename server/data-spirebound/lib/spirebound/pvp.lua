-- PvP and community health (DESIGN.md 6). Roadmap 2.1 - 2.4.
-- Pure rules first (tested in-game), game helpers after.

SpirePvP = {
	-- Below the protected level you can't attack or be attacked, boss rooms included (Jay, 2026-11-27, Q82: "yes").
	-- Jay, 2026-11-29: "level 50 is way to high ... have it as level 20 but players can opt out. also the protection
	-- level can grow as the level cap grows". 20 on Floor 1; SpirePvP.protectedBelow() grows it with the open floors
	-- (SpireArbiter.protectedBelow, Claude's math, Q123). From level 10 a protected player may opt out (!pvp).
	NEWBIE_LEVEL = 20,
	NEW_PLAY_TIME = 2 * 3600, -- DESIGN 6.4: a new character's first 2 hours of play are protected at any level, everywhere
	LEVEL_RANGE = 0.70, -- can't start a fight with someone below 70% of your level (outside Contested/Deadzone/boss rooms)
	BULLY_GAP = 30, -- unjust kill on someone 30+ levels lower counts double
	RED_DAY = 3, RED_WEEK = 5, RED_MONTH = 10,
	BLACK_DAY = 6, BLACK_WEEK = 10,
	RED_DAYS = 7, BLACK_DAYS = 14,
	GUARD_MARK = 30 * 60, -- seconds a Guarded-zone killer is hunted by town guards
	OUTNUMBER_WINDOW = 10, -- seconds
	SANCTUARY_KILLS = 2, SANCTUARY_WINDOW = 6 * 3600, SANCTUARY_TIME = 30 * 60,
	-- fair credit (roadmap R7, REVIEW 3.6)
	MEANINGFUL = 0.10, -- share of the victim's max health that makes you part of a kill (last 60 s)
	CREDIT_WINDOW = 60,
	REAL_HIT = 0.05, -- share of max health in the outnumbered window that makes an attacker count for the shield
	AID_TIME = 5 * 60, -- healing a skulled player drops your own protection for this long
	PARTNER_TIME = 24 * 3600, -- "partied together recently" for bounties
	damage = {}, -- victimGuid -> { [attackerGuid] = { {t, amount}, ... } }
	aidUntil = {}, -- guid -> time
}

local DAY, WEEK, MONTH = 86400, 7 * 86400, 30 * 86400

-- Which zone tier is a position in? (WorldZones from the generated world_points.lua; later entries win)
-- Later rectangles win (the map builders lay a floor's broad "open" first and its special places after), except that a
-- boss room, then a town, always wins over any other rectangle covering the same tile: the zone list mixes the builders'
-- output, and Floor 2's floor-wide "open" came after its underground boss room (found by the AI6 played check,
-- 2026-12-22) and Floor 1's "open" and "guarded" after the Estates quarter's town. FIRST: lower wins; nil = painter's order.
SpirePvP.ZONE_FIRST = { bossroom = 1, town = 2 }
function SpirePvP.tierOf(zones, pos)
	local tier, rank = nil, 99
	for _, z in ipairs(zones or {}) do
		if (z.z == -1 or z.z == nil or z.z == pos.z) and pos.x >= z.x1 and pos.x <= z.x2 and pos.y >= z.y1 and pos.y <= z.y2 then
			local r = SpirePvP.ZONE_FIRST[z.tier] or 99
			if r <= rank then
				tier, rank = z.tier, r
			end
		end
	end
	return tier
end

function SpirePvP.zoneAt(pos)
	return SpirePvP.tierOf(WorldZones, pos) or "open"
end

-- Fair credit (R7) ---------------------------------------------------------------------------------------------
function SpirePvP.noteDamage(victimGuid, attackerGuid, amount, now)
	local v = SpirePvP.damage[victimGuid] or {}
	SpirePvP.damage[victimGuid] = v
	local list = v[attackerGuid] or {}
	v[attackerGuid] = list
	table.insert(list, { now, amount })
	while #list > 0 and now - list[1][1] > SpirePvP.CREDIT_WINDOW do
		table.remove(list, 1)
	end
end

function SpirePvP.damageFrom(victimGuid, attackerGuid, now, window)
	local total = 0
	for _, h in ipairs((SpirePvP.damage[victimGuid] or {})[attackerGuid] or {}) do
		if now - h[1] <= (window or SpirePvP.CREDIT_WINDOW) then
			total = total + h[2]
		end
	end
	return total
end

-- Everyone who took part in a kill: the killing blow, plus anyone with meaningful damage in the last 60 s.
-- Returns { { guid, damage }, ... }, most damage first.
function SpirePvP.participants(victimGuid, killerGuid, maxHealth, now)
	local out, seen = {}, {}
	for guid, _ in pairs(SpirePvP.damage[victimGuid] or {}) do
		local d = SpirePvP.damageFrom(victimGuid, guid, now)
		if guid == killerGuid or d >= maxHealth * SpirePvP.MEANINGFUL then
			table.insert(out, { guid = guid, damage = d })
			seen[guid] = true
		end
	end
	if killerGuid and not seen[killerGuid] then
		table.insert(out, { guid = killerGuid, damage = 0 })
	end
	table.sort(out, function(a, b)
		return a.damage > b.damage or (a.damage == b.damage and a.guid < b.guid)
	end)
	return out
end

-- The outnumbered shield counts only outside attackers who did real damage in the last few seconds.
function SpirePvP.outnumberedCount(victimGuid, maxHealth, now, isOutsider)
	local n = 0
	for guid, _ in pairs(SpirePvP.damage[victimGuid] or {}) do
		if isOutsider(guid) and SpirePvP.damageFrom(victimGuid, guid, now, SpirePvP.OUTNUMBER_WINDOW) >= maxHealth * SpirePvP.REAL_HIT then
			n = n + 1
		end
	end
	return n
end

-- A bounty is shared by everyone in the kill who may claim it, by damage done (the killing blow counts as 1).
function SpirePvP.bountyShares(total, parts, mayClaim)
	local valid, weight = {}, 0
	for _, p in ipairs(parts) do
		if mayClaim(p.guid) then
			table.insert(valid, p)
			weight = weight + math.max(1, p.damage)
		end
	end
	local shares, given = {}, 0
	for i, p in ipairs(valid) do
		local s = (i == #valid) and (total - given) or math.floor(total * math.max(1, p.damage) / weight)
		shares[p.guid] = s
		given = given + s
	end
	return shares
end

function SpirePvP.noteAid(guid, now)
	SpirePvP.aidUntil[guid] = now + SpirePvP.AID_TIME
end

function SpirePvP.aiding(guid, now)
	return (SpirePvP.aidUntil[guid] or 0) > now
end

function SpirePvP.isSkulled(skull)
	return skull == SKULL_WHITE or skull == SKULL_RED or skull == SKULL_BLACK
end

-- Party partners in the last 24 hours (kept in the database, so they survive a restart)
local function partnersKv()
	return kv.scoped("spirebound-partners")
end

function SpirePvP.notePartners(guids, now)
	for _, a in ipairs(guids) do
		local rec = partnersKv():get(tostring(a)) or {}
		for _, b in ipairs(guids) do
			if a ~= b then
				rec[tostring(b)] = now
			end
		end
		partnersKv():set(tostring(a), rec)
	end
end

function SpirePvP.partnersOf(guid, now)
	local out = {}
	for g, t in pairs(partnersKv():get(tostring(guid)) or {}) do
		if now - t <= SpirePvP.PARTNER_TIME then
			out[tonumber(g)] = true
		end
	end
	return out
end

-- a = attacker, v = victim: { level, skull, guid, guildId, attackedMeRecently (bool), sanctuaryVsMyGuild (bool),
--   aidedSkull (bool: healed a skulled player in the last 5 minutes, so lost the newbie and level-range protection) }
-- returns true, or false + reason
-- The level below which players are protected right now (grows as floors open)
function SpirePvP.protectedBelow()
	if SpireArbiter and SpireArbiter.currentProtection and SpireWilds and Floors then
		return SpireArbiter.currentProtection()
	end
	return SpirePvP.NEWBIE_LEVEL
end

-- Pure: is someone of this level protected? (opted out from level 10: no)
function SpirePvP.isProtected(level, optedOut, protectedBelow)
	if level >= protectedBelow then
		return false
	end
	return not (optedOut and level >= SpireArbiter.OPT_OUT_LEVEL)
end

SpirePvP.NO_PVP_IN_BOSS_ROOM = "Players can't fight each other in a boss room."
function SpirePvP.canAttack(a, v, zone)
	if zone == "town" then
		return false, "You can't fight in town."
	end
	-- Jay, 2026-12-22: "i think there should be no PVP inside of a boss room. that doesnt make any sense and doesnt
	-- create any situations other than griefing" (either player standing in one is enough)
	if zone == "bossroom" or a.zone == "bossroom" then
		return false, SpirePvP.NO_PVP_IN_BOSS_ROOM
	end
	local prot = a.protectedBelow or v.protectedBelow or SpirePvP.protectedBelow()
	if not v.aidedSkull and (SpirePvP.isProtected(a.level, a.optedOut, prot) or SpirePvP.isProtected(v.level, v.optedOut, prot)) then
		return false, "Players below level " .. prot .. " are protected (unless they choose to fight with !pvp)."
	end
	-- RV6 (DESIGN 6.4): the first 2 hours of play protect a new character "regardless of level", boss rooms included.
	-- playSeconds is nil for anything that isn't a tracked player (then it doesn't apply).
	if (a.playSeconds or math.huge) < SpirePvP.NEW_PLAY_TIME then
		return false, "You are a new climber: you can't attack players during your first 2 hours of play."
	end
	if not v.aidedSkull and (v.playSeconds or math.huge) < SpirePvP.NEW_PLAY_TIME then
		return false, "That player is a new climber, protected for their first 2 hours of play."
	end
	if v.sanctuaryVsMyGuild or a.sanctuaryVsTheirGuild then
		return false, "Sanctuary: your guilds can't fight each other right now."
	end
	local skulled = v.skull == SKULL_WHITE or v.skull == SKULL_YELLOW or v.skull == SKULL_ORANGE or v.skull == SKULL_RED or v.skull == SKULL_BLACK
	if zone ~= "contested" and zone ~= "deadzone" and zone ~= "bossroom" and not skulled and not v.attackedMeRecently and not v.aidedSkull then
		if v.level < math.floor(a.level * SpirePvP.LEVEL_RANGE) then
			return false, "That player is far below your level. You can only fight back if they attack you first."
		end
	end
	return true
end

-- How many unjust kills is this kill worth?
function SpirePvP.unjustWeight(killerLevel, victimLevel, zone, victimDeathGame)
	if zone == "contested" or zone == "deadzone" then
		return 0
	end
	local w = zone == "guarded" and 3 or 1
	if killerLevel - victimLevel >= SpirePvP.BULLY_GAP then
		w = w * 2
	end
	if victimDeathGame then
		w = w * 2
	end
	return w
end

-- frags = { { t = time, w = weight }, ... } -> day, week, month totals
function SpirePvP.fragTotals(frags, now)
	local d, wk, m = 0, 0, 0
	for _, f in ipairs(frags) do
		local age = now - f.t
		if age <= DAY then d = d + f.w end
		if age <= WEEK then wk = wk + f.w end
		if age <= MONTH then m = m + f.w end
	end
	return d, wk, m
end

-- Returns the skull these frags earn: SKULL_BLACK, SKULL_RED or nil
function SpirePvP.skullFor(frags, now)
	local d, wk, m = SpirePvP.fragTotals(frags, now)
	if d >= SpirePvP.BLACK_DAY or wk >= SpirePvP.BLACK_WEEK then
		return SKULL_BLACK
	end
	if d >= SpirePvP.RED_DAY or wk >= SpirePvP.RED_WEEK or m >= SpirePvP.RED_MONTH then
		return SKULL_RED
	end
	return nil
end

-- Pure: how long a skull lasts, in SECONDS REMAINING. The engine's player:setSkullTime() takes a duration
-- (it counts down while the player is online), not a calendar time.
function SpirePvP.skullSeconds(skull)
	if skull == SKULL_BLACK then
		return SpirePvP.BLACK_DAYS * 86400
	elseif skull == SKULL_RED then
		return SpirePvP.RED_DAYS * 86400
	end
	return 0
end

function SpirePvP.deathLossMultiplier(skull)
	return (skull == SKULL_RED or skull == SKULL_BLACK) and 2 or 1
end

-- Outnumbered shield: 10% less player damage per attacker beyond 2, max 40%
function SpirePvP.outnumberedReduction(attackers)
	return math.min(40, math.max(0, 10 * (attackers - 2)))
end

-- Sanctuary: kills = list of times this victim was killed by one guild. True if a new Sanctuary starts.
function SpirePvP.sanctuaryDue(kills, now)
	local n = 0
	for _, t in ipairs(kills) do
		if now - t <= SpirePvP.SANCTUARY_WINDOW then
			n = n + 1
		end
	end
	return n >= SpirePvP.SANCTUARY_KILLS
end

function SpirePvP.cursor(skull)
	if skull == SKULL_RED then return "red" end
	if skull == SKULL_BLACK then return "black" end
	if skull == SKULL_WHITE or skull == SKULL_YELLOW or skull == SKULL_ORANGE then return "orange" end
	return "green"
end

-- Game helpers ---------------------------------------------------------
local function scope(player)
	return player:kv():scoped("spirebound-pvp")
end
SpirePvP.scope = scope

-- Play time (RV6): the engine adds each session to players.onlinetime when the character logs out; this session is
-- counted from login.
-- The autopilot's test characters (Floors.onlyTesters) count as past the 2 hours, so PvP tests keep working, unless a
-- test sets their play time with "/pilot playtime n" (SpirePvP.setPlayTime).
SpirePvP.playBase, SpirePvP.playLogin = SpirePvP.playBase or {}, SpirePvP.playLogin or {}
SpirePvP.playSet = SpirePvP.playSet or {}

function SpirePvP.notePlayLogin(player)
	local guid = player:getGuid()
	if SpirePvP.playSet[guid] then
		return
	end
	local base = 0
	local q = db.storeQuery("SELECT `onlinetime` FROM `players` WHERE `id` = " .. guid)
	if q then
		base = result.getNumber(q, "onlinetime") or 0
		result.free(q)
	end
	if base < SpirePvP.NEW_PLAY_TIME and Floors and Floors.onlyTesters({ player:getName() }) then
		base = SpirePvP.NEW_PLAY_TIME
	end
	SpirePvP.playBase[guid], SpirePvP.playLogin[guid] = base, os.time()
end

function SpirePvP.setPlayTime(player, seconds)
	local guid = player:getGuid()
	SpirePvP.playSet[guid] = true
	SpirePvP.playBase[guid], SpirePvP.playLogin[guid] = seconds, os.time()
end

function SpirePvP.playSeconds(player)
	local guid = player:getGuid()
	if not SpirePvP.playBase[guid] then
		SpirePvP.notePlayLogin(player)
	end
	return SpirePvP.playBase[guid] + (os.time() - SpirePvP.playLogin[guid])
end

function SpirePvP.isMurderer(player)
	local s = player:getSkull()
	return s == SKULL_RED or s == SKULL_BLACK
end
