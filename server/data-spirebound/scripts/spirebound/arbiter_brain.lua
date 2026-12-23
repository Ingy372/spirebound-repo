-- The Arbiter, version 2, game side of step 1 (roadmap AI2d; rules: lib/spirebound/arbiter_brain.lua).
-- The instinct layer (the rule-based event chooser that runs with no AI key) and the wider ledger: journeys, deaths in
-- detail, money in and out, content use and company.

local A = SpireArbiter

local function now()
	return os.time()
end

-- Test servers only (tools/arbiter/arbiter_play.py sets it; the live server never does): think every minute, short
-- events, so a played test fits in a few minutes.
if os.getenv("SPIRE_ARBITER_FAST") == "1" then
	A.BRAIN.every, A.BRAIN.firstAfter = 60, 20
	A.FAST_MINUTES = 2
end

-- The instinct layer ---------------------------------------------------------------------------------------------
A.firstSeen = A.firstSeen or nil

-- One decision by plain rules: list the options, try the best ones until the director accepts one.
-- Returns the run started (or nil) and a reason in plain English.
function A.think(force)
	local t = now()
	local players = A.climbers()
	local levels = {}
	for _, p in ipairs(players) do
		table.insert(levels, p:getLevel())
	end
	if A.dial and not A.FAST_MINUTES then
		A.BRAIN.every = (20 - 5 * (A.dial("rhythm") or 0)) * 60 -- the event rhythm dial: 10 to 30 minutes
	end
	local okThink, why = A.mayThink({ now = t, online = #players, firstSeen = A.firstSeen, lastThought = tonumber(A.state("last_thought") or ""),
		lastAiOrder = A.aiLive(t) and tonumber(A.state("last_ai_order") or "") or nil, paused = A.paused(), brainOff = not A.inCharge() })
	if not okThink and not force then
		return nil, why
	end
	-- an AI order waiting when the rules wake up goes first (AI2j2 C8: both came in the same second and the AI's was
	-- turned away as "an event is already running"); the rules then choose only if nothing started
	if A.aiLive(t) and A.pollOrders and not force then
		local before = #A.runs
		A.pollOrders()
		if #A.runs > before then
			A.setState("last_thought", t)
			return nil, "an AI order went first"
		end
	end
	A.setState("last_thought", t)
	local minutes = {}
	local q = db.storeQuery("SELECT `ground`, SUM(`player_minutes`) AS `m` FROM `arbiter_ground_hours` WHERE `hour` >= " .. (t - 86400) .. " GROUP BY `ground`")
	if q then
		repeat
			minutes[Result.getString(q, "ground")] = Result.getNumber(q, "m")
		until not Result.next(q)
		Result.free(q)
	end
	local last = A.history[#A.history] or {}
	local lastGround
	local lq = db.storeQuery("SELECT `kind`, `place` FROM `arbiter_events` WHERE `level` >= 2 ORDER BY `id` DESC LIMIT 1")
	if lq then
		lastGround = Result.getString(lq, "place")
		Result.free(lq)
	end
	local band = A.band(#players)
	local opts = A.options({ levels = levels, grounds = SpireWilds.grounds, minutes = minutes, last = { kind = last.kind, ground = lastGround },
		floor = 1, band = band, favour = A.favourAll and A.favourAll() or nil })
	local refused = {}
	for i = 1, math.min(#opts, 8) do
		local o = opts[i]
		A.pendingWhy = string.format("rule-based: %s (%d online, %s band)", o.why, #players, band.id)
		local ok, no = A.handleOrder({ kind = o.kind, ground = o.ground, source = "instinct" })
		A.pendingWhy = nil
		if ok then
			local reason = string.format("Rule-based choice: %s%s (%s; %d online, %s band).", o.kind, o.ground and (" at " .. o.ground) or "", o.why,
				#players, band.id)
			A.setState("last_decision", reason:sub(1, 250))
			logger.info("[Spirebound] Arbiter instinct: {}", reason)
			return A.running and A.runs[#A.runs], reason
		end
		table.insert(refused, o.kind .. (o.ground and ("@" .. o.ground) or "") .. ": " .. tostring(no))
	end
	local reason = #opts == 0 and "no option suits the levels online" or ("nothing allowed now (" .. (refused[1] or "?") .. ")")
	A.setState("last_decision", ("Rule-based: no event. " .. reason):sub(1, 250))
	return nil, reason
end

local brain = GlobalEvent("SpireArbiterBrain")
function brain.onThink(interval)
	local ok, err = pcall(function()
		if A.onlineCount() == 0 then
			A.firstSeen = nil
			return
		end
		A.firstSeen = A.firstSeen or now()
		A.think(false)
	end)
	if not ok then
		logger.error("[Spirebound] Arbiter brain failed: {}", tostring(err))
	end
	return true
end
brain:interval(30 * 1000)
brain:register()

-- The wider ledger -----------------------------------------------------------------------------------------------
A.wallet = A.wallet or {} -- guid -> money last minute (carried + bank)

local function wallet(p)
	return p:getMoney() + p:getBankBalance()
end

local function credit(p, amount)
	if type(p) ~= "userdata" then
		return -- a test's stand-in player
	end
	local g = p:getGuid()
	if A.wallet[g] then
		A.wallet[g] = A.wallet[g] + amount
	end
end

-- every minute: loot (money that arrived while out of town and that no reward explains), company
local money = GlobalEvent("SpireArbiterMoney")
function money.onThink(interval)
	local ok, err = pcall(function()
		local t = now()
		local hour = A.hourOf(t)
		if A.checkAbandoned then
			A.checkAbandoned(t) -- AI2d2: boss fights everyone walked away from
		end
		for _, p in ipairs(A.climbers()) do
			local g = p:getGuid()
			local w = wallet(p)
			local place = A.placeOf(p:getPosition())
			local before = A.wallet[g]
			if before and place ~= "town" and w > before then
				A.noteMoney(t, "in", "loot", w - before)
			end
			A.wallet[g] = w
			if place ~= "town" and place ~= "wilds" then
				local party = p:getParty()
				local size = 1
				if party then
					size = 1 + #party:getMembers()
				end
				A.noteCompany(hour, place, size)
			end
		end
	end)
	if not ok then
		logger.error("[Spirebound] Arbiter money tick failed: {}", tostring(err))
	end
	return true
end
money:interval(60 * 1000)
money:register()

-- the version 1 flush also writes the new buffers and who was seen where
local flush1 = A.flush
function A.flush(t)
	flush1(t)
	A.flush2()
	local ok, err = pcall(A.snapshotPrices, math.min(t, now())) -- AI2d2: the market's going prices
	if not ok then
		logger.error("[Spirebound] Arbiter ledger: market prices failed: {}", tostring(err))
	end
	for _, p in ipairs(A.climbers()) do
		A.seen(p:getGuid(), p:getName(), p:getLevel(), A.placeOf(p:getPosition()), math.min(t, now()))
	end
end

local login = CreatureEvent("SpireArbiterBrainLogin")
function login.onLogin(player)
	player:registerEvent("SpireArbiterBrainLogout")
	player:registerEvent("SpireArbiterAdvance")
	player:registerEvent("SpireArbiterDeathDetail")
	A.wallet[player:getGuid()] = wallet(player)
	-- when this character was last seen (read before it is updated: the welcome-back moment needs it)
	A.prevSeen = A.prevSeen or {}
	local q = db.storeQuery("SELECT `last_seen` FROM `arbiter_players` WHERE `guid` = " .. player:getGuid())
	if q then
		A.prevSeen[player:getGuid()] = Result.getNumber(q, "last_seen")
		Result.free(q)
	end
	if A.counts(player:getName(), player:getGroup():getAccess()) then
		A.seen(player:getGuid(), player:getName(), player:getLevel(), A.placeOf(player:getPosition()), now())
	end
	return true
end
login:register()

local logout = CreatureEvent("SpireArbiterBrainLogout")
function logout.onLogout(player)
	if A.counts(player:getName(), player:getGroup():getAccess()) then
		A.seen(player:getGuid(), player:getName(), player:getLevel(), A.placeOf(player:getPosition()), now())
	end
	A.wallet[player:getGuid()] = nil
	return true
end
logout:register()

local advance = CreatureEvent("SpireArbiterAdvance")
function advance.onAdvance(player, skill, oldLevel, newLevel)
	if skill == SKILL_LEVEL and newLevel > oldLevel and A.counts(player:getName(), player:getGroup():getAccess()) then
		local ok, err = pcall(A.levelUp, player:getGuid(), newLevel, A.placeOf(player:getPosition()), now())
		if not ok then
			logger.error("[Spirebound] Arbiter journey failed: {}", tostring(err))
		end
	end
	return true
end
advance:register()

-- deaths in detail: which monster killed a climber of which level, where (PvP deaths are in arbiter_pvp)
local death = CreatureEvent("SpireArbiterDeathDetail")
function death.onDeath(player, corpse, killer, mostDamageKiller, unjustified, mostDamageUnjustified)
	local k = killer or mostDamageKiller
	local byPlayer = k and (k:getPlayer() or (k:getMaster() and k:getMaster():getPlayer()))
	if not byPlayer then
		local name = k and k:getName() or "unknown"
		local ok, err = pcall(A.recordDeath, player:getGuid(), player:getLevel(), name, A.placeOf(player:getPosition()), now())
		if not ok then
			logger.error("[Spirebound] Arbiter death record failed: {}", tostring(err))
		end
		if A.onDeathDetail then
			pcall(A.onDeathDetail, player, name)
		end
	end
	return true
end
death:register()

-- Gold paid for services through the shared bank-or-carried payment (crafting, upgrades, houses...): gold out.
-- (Player.removeMoneyBank comes from the engine's own libraries, which load after ours, so it is wrapped here.)
if Player and type(Player.removeMoneyBank) == "function" and not A.payWrapped then
	A.payWrapped = true
	local pay = Player.removeMoneyBank
	function Player.removeMoneyBank(self, amount)
		local ok = pay(self, amount)
		if ok and not A.inNpcBuy then
			pcall(A.noteMoney, os.time(), "out", A.moneyLabel or "services", amount) -- AI2d3: labelled where the system is known
		end
		return ok
	end
end

-- content use and rewards, heard from the systems themselves (wrapped at startup, their files untouched)
-- the first file on the call stack that is not the ledger or the gold helper: the system that paid
local function rewardSource()
	for level = 3, 12 do
		local info = debug.getinfo(level, "S")
		if not info then
			break
		end
		local name = (info.short_src or ""):match("([%w_]+)%.lua")
		if name and name ~= "arbiter_brain" and name ~= "give" then
			return name:sub(1, 20)
		end
	end
	return "other"
end

local function listenAll()
	-- every gold reward the game hands out goes through SpireGive.gold: gold in, labelled by the system that paid
	A.listen(SpireGive, "gold", function(_, player, amount)
		if player and amount then
			A.noteMoney(now(), "in", "rewards: " .. rewardSource(), amount)
			credit(player, amount)
		end
	end)
	A.listen(SpireTasks, "take", function(r, player, id)
		if r then
			A.noteContent(now(), "task_taken", id)
		end
	end)
	A.listen(SpireTasks, "report", function(r, player)
		if r then
			A.noteContent(now(), "task_done", "")
		end
	end)
	A.listen(SpireSecrets, "record", function(_, player, secret)
		A.noteContent(now(), "secret_found", type(secret) == "table" and secret.id or secret)
	end)
	A.listen(SpireBeacons, "light", function(r, floor, i)
		if r ~= false then
			A.noteContent(now(), "beacon_lit", string.format("floor %s beacon %s", tostring(floor), tostring(i)))
		end
	end)
	A.listen(SpireBoss, "payCredited", function(_, credited, amount, bossName)
		A.noteContent(now(), "boss_beaten", bossName)
	end)
	A.listen(SpireRoamers, "creditKill", function(_, player, r)
		A.noteContent(now(), "rare_killed", r and r.id or "?")
	end)
	A.listen(SpireFishing, "roll", function(f)
		if f then
			A.noteContent(now(), "fish_caught", f.id or "?")
		end
	end)
	A.listen(SpireQuests, "payGold", function(_, player)
		A.noteContent(now(), "quest_reward", "")
	end)
	-- AI2d2: quests started. A quest starts in its giver's talk (the "yes"), so the ledger looks at the giver's quests
	-- before and after each line said to them: one that moved from "not started" to "started" is counted.
	if type(SpireQuests.talk) == "function" and not A.questTalkWrapped then
		A.questTalkWrapped = true
		local talk = SpireQuests.talk
		local unpack = table.unpack or unpack
		SpireQuests.talk = function(npc, handler, player, msg, giver)
			local before = {}
			local okBefore = pcall(function()
				for _, q in ipairs(SpireQuests.list) do
					if q.giver == giver then
						before[q.id] = player:getStorageValue(q.storage)
					end
				end
			end)
			local r = (function(...) return { n = select("#", ...), ... } end)(talk(npc, handler, player, msg, giver))
			if okBefore then
				local ok, err = pcall(function()
					for _, q in ipairs(SpireQuests.list) do
						if q.giver == giver and (before[q.id] or -1) < 1 and player:getStorageValue(q.storage) == 1 then
							A.noteContent(now(), "quest_started", q.id)
						end
					end
				end)
				if not ok then
					logger.error("[Spirebound] Arbiter ledger: quest start listener failed: {}", tostring(err))
				end
			end
			return unpack(r, 1, r.n)
		end
	end
	-- AI2d2: boss attempts. A fight's first recorded hit is an attempt; a fight the boss shrugs off (it recovers, or a
	-- private hall empties) is a failed one. Wins are counted as before (boss_beaten).
	A.listen(SpireBoss, "recordHit", function(_, state)
		if type(state) == "table" and state.ledgerFailed then
			state.ledgerAttempt, state.ledgerFailed = nil, nil -- blows after a failed attempt: a new attempt
		end
		if type(state) ~= "table" or state.ledgerAttempt ~= nil then
			return
		end
		local name
		for id, st in pairs(SpireBoss.fights or {}) do
			if st == state then
				local c = Creature(id)
				name = c and c:getName() or nil
			end
		end
		state.ledgerAttempt = name or false -- a fight record no boss owns (a rules test) is not an attempt
		if name then
			A.noteContent(now(), "boss_attempt", name)
		end
	end)
	A.listen(SpireBoss, "shouldReset", function(result, state)
		if result and type(state) == "table" and state.ledgerAttempt and not state.ledgerFailed then
			state.ledgerFailed = true
			A.noteContent(now(), "boss_failed", state.ledgerAttempt)
		end
	end)
	-- A monster only thinks while someone is near it, so a fight everyone walked away from (or died in) is never seen
	-- by the boss's own reset. The ledger notices it itself: no blow either way for the boss's reset time plus its
	-- empty-room time is an abandoned, failed attempt. (The boss is left as it is: this only reads.)
	A.abandonedAfter = SpireBoss.RESET_NO_DAMAGE + SpireBoss.RESET_EMPTY
	function A.checkAbandoned(t)
		local n = 0
		for _, state in pairs(SpireBoss.fights or {}) do
			if type(state) == "table" and state.ledgerAttempt and not state.ledgerFailed and state.started
				and t - (state.lastPlayerDamage or state.started) >= A.abandonedAfter then
				state.ledgerFailed = true
				A.noteContent(t, "boss_failed", state.ledgerAttempt)
				n = n + 1
			end
		end
		return n
	end
	-- AI2d2: health. Every save, timed.
	if SpireSave and type(SpireSave.now) == "function" and not A.saveWrapped then
		A.saveWrapped = true
		local save = SpireSave.now
		SpireSave.now = function(reason)
			local t0 = systemTime and systemTime() or os.time() * 1000
			local did = save(reason)
			if did then
				local ms = (systemTime and systemTime() or os.time() * 1000) - t0
				local ok, err = pcall(A.noteSave, now(), ms)
				if not ok then
					logger.error("[Spirebound] Arbiter ledger: save timing failed: {}", tostring(err))
				end
			end
			return did
		end
	end
end

local startup = GlobalEvent("SpireArbiterBrainStartup")
function startup.onStartup()
	A.createTables()
	A.createTables2()
	listenAll()
	A.setState("restarts_" .. A.day(now()), (tonumber(A.state("restarts_" .. A.day(now())) or "0") or 0) + 1)
	return true
end
startup:register()

local prune = GlobalEvent("SpireArbiterPrune2")
function prune.onThink(interval)
	pcall(A.pruneMore, now())
	return true
end
prune:interval(6 * 3600 * 1000)
prune:register()
