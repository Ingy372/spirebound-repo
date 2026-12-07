-- The Arbiter, version 2, game side of step 4 (roadmap AI2g; rules: lib/spirebound/arbiter_arcs.lua).
-- Runs the arcs: the threat meter every minute, the stages, the march on Hearthgate, the outcome, the scar after
-- Jay's yes (/arbiter scar yes|no), and the Spire's mood word.

local A = SpireArbiter

local function now()
	return os.time()
end

local FAST = os.getenv("SPIRE_ARBITER_FAST") == "1" -- (read here: this file loads before arbiter_brain.lua)
local SPEED = FAST and 1200 or 1 -- fast test servers: an hour of growth every 3 seconds
local ANSWER = FAST and 3 or 1

A.arc = A.arc or nil -- { id, kind, ground, threat, stage, top, leader, escort = {}, elites = {} }
A.arcKills, A.arcElites, A.arcBeacons, A.arcBounties = 0, 0, 0, 0

function A.threatNow()
	if A.scar then
		return 90 -- a scar on the map: the Spire is wrathful until players win it back
	end
	return A.arc and A.arc.threat or 0
end

local function arcText(key)
	local def = A.ARCS[A.arc.kind]
	local g = A.arc.ground and A.ground(A.arc.ground)
	local t = def[key] or ""
	return t:find("%%s") and string.format(t, g and g.title or "a ground") or t
end

local function saveArc()
	local a = A.arc
	if a then
		db.query(string.format("UPDATE `arbiter_arcs` SET `threat` = %.3f, `stage` = %d, `top_stage` = %d, `ground` = %s WHERE `id` = %d",
			a.threat, a.stage, a.top, db.escapeString(a.ground or ""), a.id))
	end
end

local lastMood
local function moodCheck()
	local m = A.mood()
	if m ~= lastMood then
		logger.info("[Spirebound] Arbiter mood {} (threat {})", m, math.floor(A.threatNow()))
		A.setState("mood_word", m) -- for the website (the Day's Ledger)
		lastMood = m
		for _, p in ipairs(A.climbers()) do
			if A.sendLabel then
				A.sendLabel(p, A.groundAt(p:getPosition()))
			end
		end
	end
end
A.moodCheck = moodCheck

local function clearMonsters(list)
	for _, id in ipairs(list or {}) do
		local c = Creature(id)
		if c then
			c:remove()
		end
	end
end

-- where a march ends: the edge of Hearthgate's town zone, along the line from `from` to the temple
local function townEdge(from)
	local temple = WorldPoints.temple_hearthgate
	local steps = math.max(math.abs(temple.x - from.x), math.abs(temple.y - from.y))
	for i = 0, steps do
		local p = Position(math.floor(from.x + (temple.x - from.x) * i / steps + 0.5), math.floor(from.y + (temple.y - from.y) * i / steps + 0.5), temple.z)
		if SpirePvP.zoneAt(p) == "town" then
			return p
		end
	end
	return temple
end
A.townEdge = townEdge

function A.endArc(result, line)
	local a = A.arc
	if not a then
		return
	end
	clearMonsters(a.escort)
	if a.leader and Creature(a.leader) then
		Creature(a.leader):remove()
	end
	clearMonsters(a.elites)
	db.query(string.format("UPDATE `arbiter_arcs` SET `ended` = %d, `result` = %s, `threat` = %.3f, `stage` = %d WHERE `id` = %d", now(),
		db.escapeString(result), a.threat, a.stage, a.id))
	A.setState("arc_last_ended", now())
	A.setState("arc_last_kind", a.kind)
	if line and line ~= "" then
		Game.broadcastMessage(line, MESSAGE_EVENT_ADVANCE)
	end
	logger.info("[Spirebound] Arbiter arc {} ended: {} (top stage {})", a.kind, result, a.top)
	A.recordMove("arc_end", a.id, "stage " .. a.stage, result, line or result)
	A.arc = nil
	moodCheck()
end

-- the most ignored Floor 1 ground that suits someone online (where the Blight takes hold)
local function blightGround()
	local levels = {}
	for _, p in ipairs(A.climbers()) do
		table.insert(levels, p:getLevel())
	end
	local minutes = {}
	local q = db.storeQuery("SELECT `ground`, SUM(`player_minutes`) AS `m` FROM `arbiter_ground_hours` WHERE `hour` >= " .. (now() - 86400) .. " GROUP BY `ground`")
	if q then
		repeat
			minutes[Result.getString(q, "ground")] = Result.getNumber(q, "m")
		until not Result.next(q)
		Result.free(q)
	end
	local best, bestM
	for _, g in ipairs(SpireWilds.grounds) do
		if A.floorOf(g.id) == 1 and not g.guarded and A.suits(g, levels) > 0 and WorldPoints["gate_" .. g.id] then
			local m = minutes[g.id] or 0
			if not best or m < bestM then
				best, bestM = g, m
			end
		end
	end
	return best and best.id
end

-- Start an arc (the Arbiter's rules, or Jay / a test). threat = where the meter starts (0 normally)
function A.startArc(kind, ground, threat)
	if A.arc then
		return nil, "one arc at a time per floor"
	end
	local def = A.ARCS[kind]
	if not def then
		return nil, "no such arc: " .. tostring(kind)
	end
	ground = ground or def.ground or blightGround()
	if not ground or not A.ground(ground) then
		return nil, "no ground for the arc"
	end
	db.query(string.format("INSERT INTO `arbiter_arcs` (`floor`, `kind`, `ground`, `started`, `threat`) VALUES (1, %s, %s, %d, %.3f)",
		db.escapeString(kind), db.escapeString(ground), now(), threat or 0))
	local id = 0
	local q = db.storeQuery("SELECT MAX(`id`) AS `id` FROM `arbiter_arcs`")
	if q then
		id = Result.getNumber(q, "id")
		Result.free(q)
	end
	A.arc = { id = id, kind = kind, ground = ground, threat = threat or 0, stage = 0, top = 0, escort = {}, elites = {} }
	A.arcKills, A.arcElites, A.arcBeacons, A.arcBounties = 0, 0, 0, 0
	A.recordMove("arc", id, "", kind .. "@" .. ground, A.pendingWhy or ("an arc begins: " .. def.title))
	logger.info("[Spirebound] Arbiter arc {} begins at {} (threat {})", kind, ground, threat or 0)
	return A.arc
end

-- the march (stage 4): the leader walks the road to Hearthgate, stopping to fight whoever meets it
local function march(leaderId, path, i, stuck)
	local a = A.arc
	local m = Creature(leaderId)
	if not a or not m or a.leader ~= leaderId then
		return
	end
	local goal = path[#path]
	local pos = m:getPosition()
	if math.max(math.abs(pos.x - goal.x), math.abs(pos.y - goal.y)) <= 4 then
		-- the defence failed: Hearthgate's gates are reached
		logger.info("[Spirebound] Arbiter march reached Hearthgate at {},{},{}", pos.x, pos.y, pos.z)
		local proposal = string.format("%s|%s", a.kind, a.ground)
		A.setState("scar_pending", proposal)
		A.recordMove("scar", a.ground, "", "proposed", string.format("%s reached Hearthgate: a scar on %s waits for Jay's yes (/arbiter scar yes)",
			A.ARCS[a.kind].title, A.ground(a.ground).title))
		A.endArc("failed", arcText("failed"))
		return
	end
	local mon = m:getMonster()
	if mon and mon:getTarget() then
		addEvent(march, A.ARC.march.step, leaderId, path, i, 0) -- fighting a defender: no walking
		return
	end
	local w = path[i]
	if math.max(math.abs(pos.x - w.x), math.abs(pos.y - w.y)) <= 2 and i < #path then
		i = i + 1
		w = path[i]
		logger.info("[Spirebound] Arbiter march waypoint {}/{} at {},{}", i, #path, pos.x, pos.y)
	end
	local to = Position(w.x, w.y, w.z)
	local way = m:getPathTo(to, 0, 1, true, true, 40)
	if way and way[1] then
		m:move(way[1])
		stuck = 0
	else
		stuck = stuck + 1
		if stuck >= A.ARC.march.stuck then
			-- no path found (a wall, a river): it finds the way round, as the load-test walkers do
			local spot
			for _ = 1, 12 do
				local c = Position(w.x + math.random(-2, 2), w.y + math.random(-2, 2), w.z)
				if A.walkable(c) then
					spot = c
					break
				end
			end
			if spot then
				pos:sendMagicEffect(CONST_ME_POFF)
				m:teleportTo(spot)
			end
			stuck = 0
		end
	end
	addEvent(march, A.ARC.march.step, leaderId, path, i, stuck)
end

local function breakout()
	local a = A.arc
	local def = A.ARCS[a.kind]
	local g = A.ground(a.ground)
	local from = def.from and WorldPoints[def.from] or WorldPoints["gate_" .. a.ground]
	local leaderName = def.leader or (A.deepSpot(g) and A.deepSpot(g).group[1][1])
	local m = from and leaderName and Game.createMonster(leaderName, from, true, true)
	if not m then
		logger.error("[Spirebound] Arbiter breakout could not start ({})", tostring(leaderName))
		return
	end
	local defenders = #A.climbers()
	m:setMaxHealth(A.breakoutHealth(m:getMaxHealth(), defenders))
	m:addHealth(m:getMaxHealth())
	m:say(a.kind == "breakout" and "Free! And Hearthgate will pay for every year below!" or "The grey spreads. The town is next.", TALKTYPE_MONSTER_YELL)
	a.leader = m:getId()
	for _, e in ipairs(def.escort or (A.deepSpot(g) and A.deepSpot(g).group) or {}) do
		for _ = 1, e[2] do
			local c = Game.createMonster(e[1], m:getPosition(), true, false)
			if c then
				table.insert(a.escort, c:getId())
			end
		end
	end
	local goal = townEdge(from)
	local path = A.waypoints(from, goal)
	logger.info("[Spirebound] Arbiter march begins: {} ({} health for {} defenders) from {},{} to Hearthgate at {},{} ({} waypoints)",
		leaderName, m:getMaxHealth(), defenders, from.x, from.y, goal.x, goal.y, #path)
	addEvent(march, A.ARC.march.step, a.leader, path, 1, 0)
end

local function enterStage(stage)
	local a = A.arc
	if stage == 1 then
		Game.broadcastMessage(arcText("omen"), MESSAGE_EVENT_ADVANCE)
	elseif stage == 2 then
		Game.broadcastMessage(arcText("stir"), MESSAGE_EVENT_ADVANCE)
		A.pendingWhy = "the arc's second stage"
		local ok = A.handleOrder({ kind = "frenzy", ground = a.ground, source = "arc", text = "" })
		A.pendingWhy = nil
		if not ok then
			logger.info("[Spirebound] Arbiter arc stirring without a Frenzy (the event limits said no)")
		end
	elseif stage == 3 then
		Game.broadcastMessage(arcText("incursion"), MESSAGE_EVENT_ADVANCE)
		local g = A.ground(a.ground)
		local d = A.deepSpot(g)
		for i = 1, math.min(3, #(g.spots or {})) do
			local s = g.spots[math.random(#g.spots)]
			local list = {}
			A.spawnGroup(d.group, Position(s.x, s.y, s.z), 1, list)
			for _, id in ipairs(list) do
				table.insert(a.elites, id)
			end
		end
	elseif stage == 4 then
		Game.broadcastMessage(arcText("breakout"), MESSAGE_EVENT_ADVANCE)
		breakout()
	end
end

local function arcTick(minutes)
	local a = A.arc
	if not a or A.paused() then
		return
	end
	local inGround = false
	for _, p in ipairs(A.climbers()) do
		if A.groundAt(p:getPosition()) == a.ground then
			inGround = true
		end
	end
	local band = A.band(A.onlineCount())
	local before = a.threat
	a.threat = A.threatStep({ threat = a.threat, minutes = minutes, ignored = not inGround, kills = A.arcKills, elites = A.arcElites,
		beacons = A.arcBeacons, bounties = A.arcBounties, cap = A.threatCap(band.id), speed = SPEED, answerSpeed = ANSWER })
	A.arcKills, A.arcElites, A.arcBeacons, A.arcBounties = 0, 0, 0, 0
	local stage = A.stageOf(a.threat)
	if stage > a.stage and not a.leader then
		for s = a.stage + 1, stage do
			A.recordMove("arc", a.id, "stage " .. (s - 1), "stage " .. s, string.format("%s was ignored: threat %d", A.ARCS[a.kind].title, math.floor(a.threat)))
			logger.info("[Spirebound] Arbiter arc {} stage {} (threat {})", a.kind, s, math.floor(a.threat))
			a.stage = s
			a.top = math.max(a.top, s)
			enterStage(s)
			if not A.arc then
				return
			end
		end
	elseif stage < a.stage and not a.leader then
		logger.info("[Spirebound] Arbiter arc {} falls back to stage {} (threat {})", a.kind, stage, math.floor(a.threat))
		a.stage = stage
	end
	if a.threat <= 0 and before > 0 and not a.leader then
		A.endArc("answered", string.format("Recorded: %s was answered. The Spire is calm again.", A.ARCS[a.kind].title))
		return
	end
	saveArc()
	moodCheck()
end

-- the scar (stage 5), only after Jay's yes
A.scar = A.scar or nil -- { ground, untilTime, left }

local function scarTick()
	local s = A.scar
	if not s then
		return
	end
	if now() >= s.untilTime or s.left <= 0 then
		Game.broadcastMessage(string.format("Recorded: %s is won back. The scar is gone.", A.ground(s.ground).title), MESSAGE_EVENT_ADVANCE)
		A.setState("scar", "")
		A.recordMove("scar", s.ground, "scarred", "won back", s.left <= 0 and "climbers won it back" or "the week is over")
		A.scar = nil
		moodCheck()
		return
	end
	-- the twisted ground: an elite pack walks it every half hour (every minute on fast test servers)
	A.setState("scar", string.format("%s|%d|%d", s.ground, s.untilTime, s.left))
	local g = A.ground(s.ground)
	local d = A.deepSpot(g)
	local spot = g.spots[math.random(#g.spots)]
	local list = {}
	A.spawnGroup(d.group, Position(spot.x, spot.y, spot.z), 1, list)
end

function A.applyScar(ground)
	A.scar = { ground = ground, untilTime = now() + A.ARC.scarDays * 86400, left = FAST and 20 or A.ARC.scarKills }
	A.setState("scar", string.format("%s|%d|%d", ground, A.scar.untilTime, A.scar.left))
	Game.broadcastMessage(string.format("The Arbiter marks its victory: %s is scarred for a week. Win it back: %d of its monsters must fall.",
		A.ground(ground).title, A.scar.left), MESSAGE_EVENT_ADVANCE)
	moodCheck()
end

A.gmCommands.scar = function(player, rest)
	local pending = A.state("scar_pending") or ""
	local kind, ground = pending:match("^(%w+)|([%w_]+)$")
	if rest == "yes" and ground then
		A.setState("scar_pending", "")
		A.recordMove("scar", ground, "proposed", "approved", "Jay said yes")
		A.applyScar(ground)
	elseif rest == "no" and ground then
		A.setState("scar_pending", "")
		A.recordMove("scar", ground, "proposed", "declined", "Jay said no")
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "No scar this time.")
	else
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, ground and string.format("A scar waits for your yes: %s after %s failed. /arbiter scar yes|no", ground, kind)
			or "No scar is waiting for your yes.")
	end
end

A.gmCommands.arc = function(player, rest)
	local kind, ground = rest:match("^(%a+)%s*([%w_]*)$")
	if kind == "end" then
		A.endArc("ended by Jay", "")
		return
	end
	if kind then
		local a, why = A.startArc(kind, ground ~= "" and ground or nil, 0)
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, a and ("Arc started: " .. kind .. " at " .. a.ground) or ("Refused: " .. tostring(why)))
		return
	end
	local a = A.arc
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, a and string.format("%s at %s: threat %d, stage %d. The Spire is %s.", A.ARCS[a.kind].title, a.ground,
		math.floor(a.threat), a.stage, A.mood()) or ("No arc. The Spire is " .. A.mood() .. "."))
end

A.undoers.arc = function(m)
	local a = A.arc
	if not a or tostring(a.id) ~= m.target then
		return "That arc has ended; nothing more to undo."
	end
	if a.leader then
		return "The march has begun; end it with /arbiter arc end."
	end
	local stage = math.max(0, a.stage - 1)
	a.threat = stage > 0 and A.ARC.stages[stage] or 0
	a.stage = stage
	saveArc()
	moodCheck()
	return string.format("Undone: %s back to stage %d.", A.ARCS[a.kind].title, stage)
end

-- answers: kills in the arc's ground and of its monsters; a lit Beacon; (AI2i) a finished bounty
SpireKills.on("arbiter_arcs", function(player, target)
	local a = A.arc
	local id = target:getId()
	if A.scar and A.groundAt(target:getPosition()) == A.scar.ground then
		A.scar.left = A.scar.left - 1
	end
	if not a then
		return
	end
	if a.leader == id then
		local near = {}
		for _, p in ipairs(Game.getSpectators(target:getPosition(), false, true, 12, 12, 12, 12)) do
			if A.standingAdd then
				A.standingAdd(p, "defended", 1, "held the road against " .. A.ARCS[a.kind].title)
			end
			table.insert(near, p:getName())
		end
		logger.info("[Spirebound] Arbiter march stopped: the leader fell ({} defenders near)", #near)
		a.threat = 0
		A.endArc("held", arcText("held"))
		return
	end
	for _, e in ipairs(a.elites) do
		if e == id then
			A.arcElites = A.arcElites + 1
			return
		end
	end
	if A.groundAt(target:getPosition()) == a.ground then
		A.arcKills = A.arcKills + 1
	end
end)

local tick = GlobalEvent("SpireArbiterArcs")
local lastTick = 0
function tick.onThink(interval)
	local ok, err = pcall(function()
		local t = now()
		local minutes = lastTick > 0 and (t - lastTick) / 60 or 1
		lastTick = t
		-- the Arbiter's own rules start an arc when none runs (a day after the last one)
		if not A.arc and not A.paused() and A.onlineCount() > 0 then
			local okStart = A.mayStartArc({ now = t, running = false, lastEnded = tonumber(A.state("arc_last_ended") or ""), online = A.onlineCount(),
				gap = FAST and 120 or A.ARC.gap })
			if okStart and A.state("arcs_auto") ~= "off" then
				local kind = A.state("arc_last_kind") == "breakout" and "blight" or "breakout"
				A.pendingWhy = "a day since the last arc"
				A.startArc(kind, nil, 0)
				A.pendingWhy = nil
			end
		end
		arcTick(minutes)
		scarTick()
	end)
	if not ok then
		logger.error("[Spirebound] Arbiter arcs tick failed: {}", tostring(err))
	end
	return true
end
tick:interval((FAST and 20 or 60) * 1000)
tick:register()

local startup = GlobalEvent("SpireArbiterArcsStartup")
function startup.onStartup()
	-- this file loads before arbiter.lua (alphabetical order), which makes the base tables: on a brand-new database
	-- `arbiter_state` did not exist yet when the scar was read below (an error in the first boot test). Make them here too.
	A.createTables()
	A.createTables5()
	local q = db.storeQuery("SELECT `id`, `kind`, `ground`, `threat`, `stage`, `top_stage` FROM `arbiter_arcs` WHERE `ended` = 0 ORDER BY `id` DESC LIMIT 1")
	if q then
		local stage = Result.getNumber(q, "stage")
		-- a march interrupted by a restart starts again from the breakout's stage, below the march
		A.arc = { id = Result.getNumber(q, "id"), kind = Result.getString(q, "kind"), ground = Result.getString(q, "ground"),
			threat = math.min(tonumber(Result.getString(q, "threat")) or 0, A.ARC.stages[4] - 1), stage = math.min(stage, 3),
			top = Result.getNumber(q, "top_stage"), escort = {}, elites = {} }
		Result.free(q)
	end
	local s = A.state("scar") or ""
	local ground, untilTime, left = s:match("^([%w_]+)|(%d+)|(%d+)$")
	if ground then
		A.scar = { ground = ground, untilTime = tonumber(untilTime), left = tonumber(left) }
	end
	A.listen(SpireBeacons, "light", function(r)
		if r ~= false and A.arc then
			A.arcBeacons = A.arcBeacons + 1
		end
	end)
	return true
end
startup:register()
