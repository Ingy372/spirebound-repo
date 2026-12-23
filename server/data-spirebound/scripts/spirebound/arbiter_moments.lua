-- The Arbiter, version 2, game side of step 3 (roadmap AI2f; rules: lib/spirebound/arbiter_moments.lua).
-- Spots the moments, queues them, serves them through the attention budget, and answers !ledger.

local A = SpireArbiter

local function now()
	return os.time()
end

local function T(seconds)
	-- fast test servers (SPIRE_ARBITER_FAST): every waiting time shrinks thirtyfold, so a played test fits in minutes
	return A.FAST_MINUTES and math.max(20, math.floor(seconds / 30)) or seconds
end

local function kv(p)
	return p:kv():scoped("spirebound-arbiter")
end

local function day(t)
	return math.floor(t / 86400)
end

-- per-player counters (kept in the player's own key-value store, so they survive restarts)
local function counter(p, key, add)
	local k = kv(p)
	local v = (k:get(key) or 0) + (add or 0)
	if add then
		k:set(key, v)
	end
	return v
end

local function momentsToday(p)
	local k = kv(p)
	if k:get("mDay") ~= day(now()) then
		return 0, {}
	end
	return k:get("mCount") or 0, k:get("mKinds") or {}
end

A.momentQueue = A.momentQueue or {}

-- Queue a moment for a player. fn(p) does it and returns the line it said (or nil: nothing happened after all).
A.refusedLogged = A.refusedLogged or {}

function A.wantMoment(p, kind, fn)
	-- the budget is checked again when served; here it only keeps the queue from refilling every minute
	local count, kinds = momentsToday(p)
	if kinds[kind] then
		return false
	end
	if count >= A.MOMENT.perDay then
		local key = p:getGuid() .. "|" .. kind .. "|" .. day(now())
		if not A.refusedLogged[key] then
			A.refusedLogged[key] = true
			logger.info("[Spirebound] Arbiter moment {} for {} refused: three moments today already", kind, p:getName())
		end
		return false
	end
	for _, c in ipairs(A.momentQueue) do
		if c.guid == p:getGuid() and c.kind == kind then
			return false
		end
	end
	table.insert(A.momentQueue, { guid = p:getGuid(), kind = kind, fn = fn, at = now() })
	return true
end

local function waited(p, t)
	local last = kv(p):get("mLast")
	if last then
		return t - last
	end
	return t - (A.firstSeenOf and A.firstSeenOf(p) or t) + 365 * 86400 -- never had one: first in line
end

local function allowedFor(p)
	local count, kinds = momentsToday(p)
	return count, kinds, function(kind)
		return A.momentAllowed({ count = count, cavebot = SpireCavebot and SpireCavebot.active(p), paused = A.paused(),
			kindToday = kinds[kind] == true, staff = p:getGroup():getAccess() })
	end
end

-- Serve the queue: longest wait first, the budget decides
function A.serveMoments(t)
	t = t or now()
	local cands, keep = {}, {}
	for _, c in ipairs(A.momentQueue) do
		local p = Player(c.guid)
		if t - c.at <= A.MOMENT.expires then
			if p then
				c.waited = waited(p, t)
				table.insert(cands, c)
			else
				table.insert(keep, c) -- offline for now (a death, a logout): kept until the moment passes
			end
		end
	end
	A.momentOrder(cands)
	local served = 0
	for _, c in ipairs(cands) do
		local p = Player(c.guid)
		local count, kinds, allowed = allowedFor(p)
		local ok, no = allowed(c.kind)
		if not ok then
			logger.info("[Spirebound] Arbiter moment {} for {} refused: {}", c.kind, p:getName(), no)
		elseif served >= (A.FAST_MINUTES and 1 or A.MOMENT.perTick) then
			table.insert(keep, c) -- next minute
		else
			local done, line = pcall(c.fn, p)
			if done and line then
				served = served + 1
				local k = kv(p)
				kinds[c.kind] = true
				k:set("mDay", day(t))
				k:set("mCount", count + 1)
				k:set("mKinds", kinds)
				k:set("mLast", t)
				A.recordMoment(p:getGuid(), c.kind, line, t)
				logger.info("[Spirebound] Arbiter moment {} for {} (waited {} min, {} today): {}", c.kind, p:getName(), math.floor(c.waited / 60),
					count + 1, line)
			elseif not done then
				logger.error("[Spirebound] Arbiter moment {} failed: {}", c.kind, tostring(line))
			end
		end
	end
	A.momentQueue = keep
	return served
end

local function say(p, line)
	p:sendTextMessage(MESSAGE_EVENT_ADVANCE, line)
	return line
end

local function direction(from, to)
	local dx, dy = to.x - from.x, to.y - from.y
	local ns = (dy < 0 and -dy * 2.4 > math.abs(dx)) and "north" or ((dy > 0 and dy * 2.4 > math.abs(dx)) and "south" or "")
	local ew = (dx > 0 and dx * 2.4 > math.abs(dy)) and "east" or ((dx < 0 and -dx * 2.4 > math.abs(dy)) and "west" or "")
	return ns ~= "" and ew ~= "" and (ns .. "-" .. ew) or (ns .. ew)
end
A.direction = direction

-- a stronger copy of a ground's own monster near a player (the long hunt's champion, the company's mini-boss); it
-- leaves after 10 minutes. Its drop is the monster's own loot table (never better than ordinary hunting allows).
local function strongerOne(p, gid, healthTimes, yell)
	local g = A.ground(gid)
	local d = g and A.deepSpot(g)
	if not d then
		return nil
	end
	local pos = p:getPosition()
	local spot
	for _ = 1, 20 do
		local c = Position(pos.x + math.random(-4, 4), pos.y + math.random(-4, 4), pos.z)
		if A.walkable(c) then
			spot = c
			break
		end
	end
	local m = spot and Game.createMonster(d.group[1][1], spot, true, false)
	if not m then
		return nil
	end
	m:setMaxHealth(m:getMaxHealth() * healthTimes)
	m:addHealth(m:getMaxHealth())
	m:say(yell, TALKTYPE_MONSTER_SAY)
	local id = m:getId()
	addEvent(function()
		local c = Creature(id)
		if c then
			c:getPosition():sendMagicEffect(CONST_ME_POFF)
			c:remove()
		end
	end, 10 * 60 * 1000)
	return m
end

-- The detectors -------------------------------------------------------------------------------------------------
A.deathsOf = A.deathsOf or {} -- guid -> { times }
A.groundStay = A.groundStay or {} -- guid -> { gid, since }
A.partyStay = A.partyStay or {} -- leader guid -> { gid, size, since }
A.placesToday = A.placesToday or {} -- guid -> { day, set, n }
A.fishTimes = A.fishTimes or {} -- guid -> { times }
A.loginAt = A.loginAt or {}

-- Hard lesson: three deaths to monsters in half an hour
A.onDeathDetail = function(p, killer)
	local g = p:getGuid()
	local list = A.deathsOf[g] or {}
	table.insert(list, now())
	A.deathsOf[g] = list
	if A.hardLesson(list, now()) then
		local where = A.ground(A.groundAt(p:getPosition()) or "")
		A.wantMoment(p, "hard_lesson", function(q)
			local wiki = "/wiki/monsters/" .. killer:lower():gsub("[^%w]+", "_") .. ".html"
			return say(q, string.format("Recorded: three falls in half an hour, the last to the %s%s. The ledger keeps a page on it in the wiki (%s). Read it, then return.",
				killer, where and (" " .. SpireWords.at(where.title)) or "", wiki))
		end)
	end
end

-- Milestones: the 100th and 1,000th of one monster; and kill counts for !ledger and play styles
SpireKills.on("arbiter_moments", function(player, target)
	local name = target:getName()
	local n = counter(player, "k_" .. name, 1)
	counter(player, "kills", 1)
	if A.isMilestone(n) then
		A.wantMoment(player, "milestone", function(q)
			return say(q, string.format("Recorded: your %s %s. The ledger notes it beside your name.", n == 100 and "hundredth" or "thousandth", name))
		end)
	end
end)

local function firstOf(p, key, line)
	if counter(p, key) == 0 then
		counter(p, key, 1)
		A.wantMoment(p, "milestone", function(q)
			return say(q, line)
		end)
	end
end

local function listenMilestones()
	A.listen(SpireBoss, "payCredited", function(_, credited, amount, bossName)
		for _, name in ipairs(credited or {}) do
			local p = Player(name)
			if p then
				firstOf(p, "firstBoss", string.format("Recorded: your first boss, the %s. The ledger will remember it.", bossName))
			end
		end
	end)
	A.listen(SpireSecrets, "record", function(_, player, secret)
		if type(player) == "userdata" then
			firstOf(player, "firstSecret", "Recorded: your first secret of the Spire. There are more.")
			counter(player, "secrets", 1)
		end
	end)
	-- Fisher's hour: twenty fish within the hour
	A.listen(SpirePath, "progress", function(_, player, track, n)
		if track ~= "fish" or type(player) ~= "userdata" then
			return
		end
		counter(player, "fish", 1)
		local g = player:getGuid()
		local list = A.fishTimes[g] or {}
		table.insert(list, now())
		local keep = {}
		for _, t in ipairs(list) do
			if now() - t <= T(A.MOMENT.fisher.within) then
				table.insert(keep, t)
			end
		end
		A.fishTimes[g] = keep
		if #keep >= (A.FAST_MINUTES and 2 or A.MOMENT.fisher.fish) then
			A.wantMoment(player, "fishers_hour", function(q)
				local floor = Floors.at(q:getPosition())
				local f
				for _ = 1, 8 do -- a real fish from the floor's own table, at the Fishing Frenzy's luck
					f = SpireFishing.roll(floor > 0 and floor or 1, false, math.random(), 3)
					if f and f.item and not (f.junk or f.bottle or f.treasure) then
						break
					end
					f = nil
				end
				if f then
					SpireGive.reward(q, f.item, f.count or 1)
				end
				return say(q, string.format("A rare shoal passes beneath you. Patience is recorded: you net %s.", f and f.name or "a fine fish"))
			end)
		end
	end)
end

-- Good deed: a much stronger party member helped someone level up
local function goodDeeds(p, newLevel)
	local party = p:getParty()
	if not party then
		return
	end
	local members = party:getMembers()
	table.insert(members, party:getLeader())
	for _, m in ipairs(members) do
		if m and m:getId() ~= p:getId() and m:getLevel() >= newLevel * A.MOMENT.goodDeedGap then
			counter(m, "helped", 1)
			if A.standingAdd then
				A.standingAdd(m, "helped", 1, "helped a newer climber to level " .. newLevel)
			end
			local helperName, newName = m:getName(), p:getName()
			A.wantMoment(m, "good_deed", function(q)
				Game.broadcastMessage(string.format("The ledger thanks %s for helping a newer climber reach level %d.", helperName, newLevel), MESSAGE_EVENT_ADVANCE)
				return say(q, string.format("Recorded: you helped %s reach level %d. That is written in your favour.", newName, newLevel))
			end)
		end
	end
end

local advance = CreatureEvent("SpireArbiterMomentsAdvance")
function advance.onAdvance(player, skill, oldLevel, newLevel)
	if skill == SKILL_LEVEL and newLevel > oldLevel then
		kv(player):set("climbedAt", now())
		pcall(goodDeeds, player, newLevel)
	end
	return true
end
advance:register()

-- Welcome back: the first login after a week away
local login = CreatureEvent("SpireArbiterMomentsLogin")
function login.onLogin(player)
	player:registerEvent("SpireArbiterMomentsAdvance")
	A.loginAt[player:getGuid()] = now()
	local before = A.prevSeen and A.prevSeen[player:getGuid()]
	if not before then
		local q = db.storeQuery("SELECT `last_seen` FROM `arbiter_players` WHERE `guid` = " .. player:getGuid())
		if q then
			before = Result.getNumber(q, "last_seen")
			Result.free(q)
		end
	end
	if before and before > 0 and now() - before >= A.MOMENT.welcomeBack then
		local away = before
		A.wantMoment(player, "welcome_back", function(q)
			local events = 0
			local r = db.storeQuery("SELECT COUNT(*) AS `n` FROM `arbiter_events` WHERE `level` >= 2 AND `at` >= " .. away)
			if r then
				events = Result.getNumber(r, "n")
				Result.free(r)
			end
			local g = A.bestGroundFor(q:getLevel(), SpireWilds.grounds, 1)
			return say(q, string.format("Welcome back, climber. %s away; the Spire ran %s meanwhile and Floor %d is the highest open. At your level, %s you now.",
				SpireWords.count(math.floor((now() - away) / 86400), "day", "days"), SpireWords.count(events, "event", "events"), Floors.highestOpen(),
				g and (g.title .. " suits") or "the higher grounds suit"))
		end)
	end
	return true
end
login:register()

-- every minute: the long hunt, company, first steps, wanderer's sign, rivals; then serve the queue
local tick = GlobalEvent("SpireArbiterMoments")
function tick.onThink(interval)
	local ok, err = pcall(function()
		local t = now()
		local climbers = A.climbers()
		local rivalsList = {}
		for _, p in ipairs(climbers) do
			local g = p:getGuid()
			local pos = p:getPosition()
			local gid = A.groundAt(pos)
			-- the long hunt
			local st = A.groundStay[g]
			if gid and (not st or st.gid ~= gid) then
				st = { gid = gid, since = t }
				A.groundStay[g] = st
			elseif not gid then
				A.groundStay[g] = nil
				st = nil
			end
			if st and t - st.since >= T(A.MOMENT.longHunt) then
				A.wantMoment(p, "long_hunt", function(q)
					local m = strongerOne(q, st.gid, 3, "You have hunted my kind long enough.")
					if not m then
						return nil
					end
					return say(q, string.format("Two hours %s are recorded. A champion of its %s comes for you.", SpireWords.at(A.ground(st.gid).title), m:getName()))
				end)
			end
			-- company: a party of 3 or 4 together in one ground for an hour (counted on the leader)
			local party = p:getParty()
			if party and party:getLeader() and party:getLeader():getId() == p:getId() and gid then
				local size = 1 + #party:getMembers()
				local together = true
				for _, m in ipairs(party:getMembers()) do
					if A.groundAt(m:getPosition()) ~= gid then
						together = false
					end
				end
				local ps = A.partyStay[g]
				if size >= 3 and size <= 4 and together then
					if not ps or ps.gid ~= gid then
						ps = { gid = gid, since = t }
						A.partyStay[g] = ps
					end
					if t - ps.since >= T(A.MOMENT.company) and A.ground(gid).type ~= "training" then
						A.wantMoment(p, "company", function(q)
							local m = strongerOne(q, ps.gid, 5, "A whole party? Then face me together.")
							if not m then
								return nil
							end
							return say(q, string.format("Your party is recorded: an hour together %s. %s comes for the group.", SpireWords.at(A.ground(ps.gid).title), m:getName()))
						end)
					end
				else
					A.partyStay[g] = nil
				end
			end
			-- first steps: a new player online a while without a level
			local climbed = kv(p):get("climbedAt") or 0
			local since = math.max(climbed, A.loginAt[g] or t)
			if p:getLevel() <= A.MOMENT.firstStepsLevel and t - since >= T(A.MOMENT.firstSteps) then
				A.wantMoment(p, "first_steps", function(q)
					local best = A.bestGroundFor(q:getLevel(), SpireWilds.grounds, 1)
					if not best then
						return nil
					end
					local here = A.groundAt(q:getPosition())
					local spot = best.spots and best.spots[1]
					local dir = spot and direction(q:getPosition(), spot) or ""
					return say(q, string.format("The ledger points the way: %s (levels %d-%d)%s suits you%s.", best.title, best.lo, best.hi,
						here == best.id and ", where you stand," or (dir ~= "" and (", to the " .. dir) or ""),
						here == best.id and " well: stay and climb" or ""))
				end)
			end
			-- wanderer's sign: many places today, few secrets found
			local place = A.placeOf(pos)
			local pl = A.placesToday[g]
			if not pl or pl.day ~= day(t) then
				pl = { day = day(t), set = {}, n = 0 }
				A.placesToday[g] = pl
			end
			if not pl.set[place] then
				pl.set[place] = true
				pl.n = pl.n + 1
				counter(p, "places", 1)
			end
			if pl.n >= (A.FAST_MINUTES and 3 or A.MOMENT.wanderer.places) and counter(p, "secrets") <= A.MOMENT.wanderer.secretsAtMost then
				A.wantMoment(p, "wanderers_sign", function(q)
					local here = q:getPosition()
					local best, bestD
					for _, s in ipairs(SpireSecrets.list) do
						local sp = s.floor == 1 and WorldPoints[s.point or ("secret_" .. s.id)]
						if sp and not SpireSecrets.hasFound(q, s.id) then
							local d = math.max(math.abs(sp.x - here.x), math.abs(sp.y - here.y))
							if d >= A.MOMENT.wanderer.far and (not best or d < bestD) then
								best, bestD = sp, d
							end
						end
					end
					if not best then
						return nil
					end
					return say(q, string.format("You wander far and find little. Recorded, and answered: something waits to the %s.", direction(here, best)))
				end)
			end
			table.insert(rivalsList, { guid = g, level = p:getLevel(), climbedAt = kv(p):get("climbedAt") })
		end
		-- rivals: same level, both climbing (no names unless both agree: none are given)
		for _, pair in ipairs(A.rivals(rivalsList, t, T(A.MOMENT.rivalWindow))) do
			for _, c in ipairs(pair) do
				local p = Player(c.guid)
				if p then
					A.wantMoment(p, "rival", function(q)
						return say(q, string.format("Recorded: another climber keeps pace with you at level %d. The ledger will note who pulls ahead.", q:getLevel()))
					end)
				end
			end
		end
		A.serveMoments(t)
	end)
	if not ok then
		logger.error("[Spirebound] Arbiter moments tick failed: {}", tostring(err))
	end
	return true
end
tick:interval((A.FAST_MINUTES and 20 or 60) * 1000) -- fast test servers serve every 20 seconds
tick:register()

-- Noticed goes through the same budget
local notice = A.notice
function A.notice(p, forced)
	local count, kinds, allowed = allowedFor(p)
	local ok, no = allowed("noticed")
	if not ok and not forced then
		return nil, "attention budget: " .. no
	end
	local m, why = notice(p)
	if m then
		local k = kv(p)
		kinds.noticed = true
		k:set("mDay", day(now()))
		k:set("mCount", count + 1)
		k:set("mKinds", kinds)
		k:set("mLast", now())
		A.recordMoment(p:getGuid(), "noticed", m:getName() .. " came for you", now())
	end
	return m, why
end

-- Play styles (design 5.2): from the player's own counters, written with the ledger flush
function A.styleOf(p)
	local c = { kills = counter(p, "kills"), places = counter(p, "places"), fish = counter(p, "fish"), helped = counter(p, "helped"),
		pvp = counter(p, "pvp"), partyMinutes = counter(p, "partyMinutes"), minutes = counter(p, "minutes") }
	return A.playStyle(c)
end

local styles = GlobalEvent("SpireArbiterStyles")
function styles.onThink(interval)
	pcall(function()
		for _, p in ipairs(A.climbers()) do
			counter(p, "minutes", 5)
			if p:getParty() then
				counter(p, "partyMinutes", 5)
			end
			db.query(string.format("UPDATE `arbiter_players` SET `style` = %s WHERE `guid` = %d", db.escapeString(A.styleOf(p)), p:getGuid()))
		end
	end)
	return true
end
styles:interval(5 * 60 * 1000)
styles:register()

-- !ledger: what the Arbiter has recorded about you (kills, deaths, firsts, moments, standing)
function A.ledgerLines(p)
	local lines = { "The Arbiter's ledger: " .. p:getName(), "" }
	local kills = counter(p, "kills")
	local top = {}
	for _, g in ipairs(SpireWilds.grounds) do
		for _, s in ipairs(g.spots or {}) do
			for _, e in ipairs(s.group or {}) do
				top[e[1]] = true
			end
		end
	end
	local list = {}
	for name in pairs(top) do
		local n = counter(p, "k_" .. name)
		if n > 0 then
			table.insert(list, { name = name, n = n })
		end
	end
	table.sort(list, function(a, b) return a.n > b.n end)
	local parts = {}
	for i = 1, math.min(4, #list) do
		table.insert(parts, list[i].name .. " " .. list[i].n)
	end
	table.insert(lines, string.format("Kills recorded: %d%s", kills, #parts > 0 and (" (" .. table.concat(parts, ", ") .. ")") or ""))
	local deaths = 0
	local q = db.storeQuery("SELECT COUNT(*) AS `n` FROM `arbiter_deaths` WHERE `guid` = " .. p:getGuid())
	if q then
		deaths = Result.getNumber(q, "n")
		Result.free(q)
	end
	table.insert(lines, "Falls recorded: " .. deaths)
	local firsts = {}
	if counter(p, "firstBoss") > 0 then
		table.insert(firsts, "a boss")
	end
	if counter(p, "firstSecret") > 0 then
		table.insert(firsts, "a secret")
	end
	table.insert(lines, "Firsts: " .. (#firsts > 0 and table.concat(firsts, ", ") or "none yet"))
	table.insert(lines, "Your way: " .. A.STYLES[A.styleOf(p)])
	if A.standingLine then
		table.insert(lines, A.standingLine(p))
	end
	local ms = A.momentsOf(p:getGuid(), 12)
	table.insert(lines, "")
	table.insert(lines, string.format("Moments (%d; at most three a day, longest wait first):", #ms))
	for _, m in ipairs(ms) do
		table.insert(lines, string.format("  %s  %s: %s", os.date("%d %b %H:%M", m.at), (A.MOMENTS[m.kind] or { title = m.kind }).title, m.line))
	end
	if #ms == 0 then
		table.insert(lines, "  none yet. The Arbiter serves whoever has waited longest.")
	end
	return lines
end

local ledgerCmd = TalkAction("!ledger")
function ledgerCmd.onSay(player, words, param)
	player:showTextDialog(2821, table.concat(A.ledgerLines(player), "\n"))
	return true
end
ledgerCmd:separator(" ")
ledgerCmd:groupType("normal")
ledgerCmd:register()

local startup = GlobalEvent("SpireArbiterMomentsStartup")
function startup.onStartup()
	A.createTables4()
	listenMilestones()
	return true
end
startup:register()
