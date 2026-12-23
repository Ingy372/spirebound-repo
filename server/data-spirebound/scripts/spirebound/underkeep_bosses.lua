-- The Underkeep's bosses that open on Floors 1 and 2 (roadmap FB1): each gets one thing a party must answer.
-- Until now they were stat blocks (tools/gen_monsters.py); their bodies and loot are unchanged.
--
--   Sluice Warden (Wing 1's mini-boss, sized for one or two climbers at level 30 to 40, Q89):
--     "opens the sluice": red water marks two rows of every three round it; a breath later the water rushes through
--     those rows. Every tile is at most one step from a dry row, so the answer is to read the marks and step.
--   Drain Matron (Wing 2's boss, opens with Floor 2, a party at about level 45 to 55):
--     "drain sickness": one climber glows green; after a few seconds it bursts and hits every OTHER climber within two
--     tiles of them. The answer is for the marked climber to walk away from the party (a lone climber is never hurt
--     by it). The Vault Warden (Wing 5, Floor 8) and the Underkeeper (Wing 6, Floor 10) wait for those floors' FX tasks.
--
-- Damage of each warned hit is on the Floor 2 scale (bosses_floor2.lua: at level 50 a caster has about 500 health and
-- a Vanguard about 900; Wing 1 is one band lower). Every hit waits at least 1 s after its marks (the Floor 2 rule).
-- (Claude's call, Jay can veto: QUESTIONS.md.)

SpireUkBoss = SpireUkBoss or {}
local U = SpireUkBoss

U.WARN_MS = 1000
U.DMG = { flood = { -90, -160 }, burst = { -180, -300 } }
U.FLOOD_EVERY, U.FLOOD_RADIUS = 14, 6   -- seconds between floods; how far round the Warden the water reaches
U.SICK_EVERY, U.SICK_MS, U.BURST_RADIUS = 16, 5000, 2
U.REACH = 9                              -- a boss only acts while a player it fights is this close

-- Can water run onto this tile? (ground, not solid)
function U.open(pos)
	local t = Tile(pos)
	return t ~= nil and t:getGround() ~= nil and not t:hasProperty(CONST_PROP_BLOCKSOLID)
end

-- Pure (isOpen may be given): the flooded tiles round c: rows where (y - c.y + roll) % 3 ~= 0, so the dry rows are
-- every third row and no tile is more than one row from one.
function U.floodTiles(c, r, roll, isOpen)
	isOpen = isOpen or U.open
	local tiles = {}
	for dy = -r, r do
		if (dy + roll) % 3 ~= 0 then
			for dx = -r, r do
				local p = Position(c.x + dx, c.y + dy, c.z)
				if isOpen(p) then
					table.insert(tiles, p)
				end
			end
		end
	end
	return tiles
end

-- Pure: who a burst at `at` hits: the others within radius (positions by name), never the carrier.
function U.burstVictims(at, carrier, where, radius)
	local hit = {}
	for name, p in pairs(where) do
		if name ~= carrier and p.z == at.z and math.max(math.abs(p.x - at.x), math.abs(p.y - at.y)) <= radius then
			table.insert(hit, name)
		end
	end
	table.sort(hit)
	return hit
end

U.state = U.state or {}   -- boss creature id -> { nextFlood, nextSick }
U.trace = U.trace or {}   -- read by the test copy's checks: the last flood and burst
local function st(boss)
	local s = U.state[boss:getId()]
	if not s then
		s = {}
		U.state[boss:getId()] = s
	end
	return s
end

local function fighting(boss)
	local t = boss:getTarget()
	if not t or not t:isPlayer() then
		return nil
	end
	local a, b = t:getPosition(), boss:getPosition()
	if a.z ~= b.z or math.max(math.abs(a.x - b.x), math.abs(a.y - b.y)) > U.REACH then
		return nil
	end
	return t
end

function U.flood(boss, roll)
	local tiles = U.floodTiles(boss:getPosition(), U.FLOOD_RADIUS, roll or math.random(0, 2))
	boss:say("The Sluice Warden opens the sluice!", TALKTYPE_MONSTER_YELL)
	-- through the shared marked hit, so the testers are told the marks as a player sees them (dev_pilot.lua)
	SpireBoss.markTiles(boss:getId(), tiles, U.DMG.flood[1], U.DMG.flood[2], U.WARN_MS, { type = COMBAT_DROWNDAMAGE,
		effect = CONST_ME_WATERSPLASH, onDone = function(hit)
			U.trace.flood = { at = os.time(), tiles = #tiles, hit = hit }
			U.trace.floodHits = U.trace.floodHits or {} -- everyone any flood has hit, and when (read by the test scenes)
			for _, name in ipairs(hit) do U.trace.floodHits[name] = os.time() end
		end })
	return tiles
end

function U.sicken(boss, carrier)
	local bossId, cname = boss:getId(), carrier:getName()
	boss:say("The Drain Matron spits drain sickness at " .. cname .. "!", TALKTYPE_MONSTER_YELL)
	carrier:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Drain sickness swells in you. Get away from your friends before it bursts!")
	U.sickUntil = U.sickUntil or {} -- who carries it now, and until when (read by the test scenes)
	U.sickUntil[cname] = systemTime() + U.SICK_MS
	local steps = math.floor(U.SICK_MS / 1000)
	for i = 0, steps - 1 do
		addEvent(function()
			local c = Player(cname)
			if c then c:getPosition():sendMagicEffect(CONST_ME_GREEN_RINGS) end
		end, i * 1000)
	end
	addEvent(function()
		local b, c = Creature(bossId), Player(cname)
		if not b or not c then
			return
		end
		local at = c:getPosition()
		local where = {}
		for _, p in ipairs(SpireSpells.around(at, U.BURST_RADIUS + 1, U.BURST_RADIUS + 1, true)) do
			where[p:getName()] = p:getPosition()
		end
		local hit = U.burstVictims(at, cname, where, U.BURST_RADIUS)
		for dx = -U.BURST_RADIUS, U.BURST_RADIUS do
			for dy = -U.BURST_RADIUS, U.BURST_RADIUS do
				Position(at.x + dx, at.y + dy, at.z):sendMagicEffect(CONST_ME_POISONAREA)
			end
		end
		for _, name in ipairs(hit) do
			local p = Player(name)
			if p then doTargetCombatHealth(b, p, COMBAT_EARTHDAMAGE, U.DMG.burst[1], U.DMG.burst[2], CONST_ME_HITBYPOISON) end
		end
		U.trace.burst = { at = os.time(), carrier = cname, hit = hit }
		U.trace.bursts = U.trace.bursts or {}
		U.trace.bursts[cname] = U.trace.burst
	end, U.SICK_MS)
end

-- the climber the sickness goes to: someone near the Matron other than the one she is hitting, if there is one
local function pickCarrier(boss, target)
	local others = {}
	for _, p in ipairs(SpireSpells.around(boss:getPosition(), U.REACH, U.REACH, true)) do
		if p ~= target and not p:getGroup():getAccess() then
			table.insert(others, p)
		end
	end
	return #others > 0 and others[math.random(#others)] or target
end

local sluice = CreatureEvent("SpireUkSluiceThink")
function sluice.onThink(creature, interval)
	local target = fighting(creature)
	local s = st(creature)
	local now = os.time()
	if s.quietUntil and now < s.quietUntil then -- (a test copy's scene plays one mechanic at a time)
		return true
	end
	if not target then
		s.nextFlood = nil
		return true
	end
	s.nextFlood = s.nextFlood or now + 6 -- the first flood comes a few seconds into the fight
	if now >= s.nextFlood then
		s.nextFlood = now + U.FLOOD_EVERY
		U.flood(creature)
	end
	return true
end
sluice:register()

local matron = CreatureEvent("SpireUkMatronThink")
function matron.onThink(creature, interval)
	local target = fighting(creature)
	local s = st(creature)
	local now = os.time()
	if s.quietUntil and now < s.quietUntil then -- (a test copy's scene plays one mechanic at a time)
		return true
	end
	if not target then
		s.nextSick = nil
		return true
	end
	s.nextSick = s.nextSick or now + 6
	if now >= s.nextSick then
		s.nextSick = now + U.SICK_EVERY
		U.sicken(creature, pickCarrier(creature, target))
	end
	return true
end
matron:register()
