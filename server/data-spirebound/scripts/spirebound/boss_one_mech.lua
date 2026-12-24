-- Boss mechanics step 5 (design docs/superpowers/specs/2026-12-23-boss-mechanics-floors-1-2-design.md): one warned
-- thing each for Floor 1's six hidden mini-bosses and Floor 2's three elites and two roamers. Orange (417) = leave that
-- tile, teal (418) = stand there, never under 2 s, drawn and timed by SpireBoss.telegraph (the testers are told the same
-- marks). While a mark is up the monster lands no ordinary blow (SpireBoss.winds). Each is paid for:
--   * Old Tusk, Hollowfang: the random charge is gone; the warned one hits the same and comes about as often, so a solo
--     climber at the posted level who ignores it is no worse off than before, and one who steps aside is better off
--     (Old Tusk already beat a level-15 Vanguard: it must not get harder).
--   * the others: the chance of their ranged or area attack drops by a third (15% to 10%, tools/gen_monsters.py and
--     tools/floor2_monsters.py); the Briar Mother and the Drowned Warden have none, so their mechanic is mild and a
--     melee climber beside them is never touched by it.
-- (Claude's call, Jay can veto: the approvals page's boss mechanics item.)

SpireOneMech = SpireOneMech or {}
local O = SpireOneMech

O.REACH = 8 -- acts only while a player it fights is this close
O.DEFS = {
	-- Floor 1's hidden mini-bosses (levels: docs/gm/floor1_minibosses.md)
	["Old Tusk"] = { kind = "lane", every = 13, ms = 2000, len = 6, dmg = { -60, -160 }, charge = true,
		yell = "Old Tusk lowers his tusks!" },
	["Hollowfang"] = { kind = "pounce", every = 12, ms = 2000, dmg = { -50, -140 }, yell = "Hollowfang crouches to pounce!" },
	["Briar Mother"] = { kind = "ring", every = 15, ms = 3000, inner = 2, outer = 3, dmg = { -60, -110 }, poison = 6,
		yell = "The Briar Mother's thorns rise! Get in close!" },
	["Drowned Warden"] = { kind = "pull", every = 16, ms = 3000, dmg = { -80, -130 }, pull = 2,
		yell = "The Drowned Warden calls the tide! Get in close!" },
	["Ironpurse"] = { kind = "caltrops", every = 18, ms = 2000, dmg = { -30, -50 }, patches = 4, stay = 10,
		yell = "Ironpurse scatters caltrops!" },
	["The Unfinished"] = { kind = "collapse", every = 16, ms = 3000, radius = 2, dmg = { -140, -220 },
		yell = "The Unfinished starts to come apart! Get away!" },
	-- Floor 2's elites and roamers
	["Greymane"] = { kind = "ring", every = 14, ms = 2000, inner = 2, outer = 2, dmg = { -60, -100 }, noSafe = true,
		yell = "Greymane howls!" },
	["The Hive Regent"] = { kind = "pools", every = 18, ms = 2000, pools = 3, dmg = { -40, -70 }, poison = 6,
		type = COMBAT_EARTHDAMAGE, yell = "The Hive Regent sends out the swarm!" },
	["Scarback"] = { kind = "ambush", every = 25, ms = 2000, most = 4, yell = "Scarback whistles for an ambush!" },
	["Old Bellwether"] = { kind = "lane", every = 15, ms = 2000, len = 6, dmg = { -80, -140 }, charge = true,
		yell = "The Old Bellwether lowers its head!" },
	["Sunscale"] = { kind = "glare", every = 18, ms = 3000, reach = 4, dmg = { -70, -120 }, type = COMBAT_FIREDAMAGE,
		yell = "Sunscale flares! Get in close!" },
}

-- Can a player stand here, and can a charge cross it
function O.open(pos)
	local t = Tile(pos)
	return t ~= nil and t:getGround() ~= nil and not t:hasProperty(CONST_PROP_BLOCKSOLID) and not t:hasFlag(TILESTATE_FLOORCHANGE)
		and not t:hasFlag(TILESTATE_PROTECTIONZONE)
end

local function cheb(a, b)
	return math.max(math.abs(a.x - b.x), math.abs(a.y - b.y))
end

-- Pure: the tiles whose distance from c is between inner and outer (a ring, or a filled square when inner is 0)
function O.ringTiles(c, inner, outer, isOpen)
	isOpen = isOpen or O.open
	local out = {}
	for dx = -outer, outer do
		for dy = -outer, outer do
			local d = math.max(math.abs(dx), math.abs(dy))
			local p = Position(c.x + dx, c.y + dy, c.z)
			if d >= inner and d <= outer and isOpen(p) then table.insert(out, p) end
		end
	end
	return out
end

-- Pure: a lane of len tiles from a toward b (through b and on), stopping at the first tile isOpen refuses
function O.laneToward(a, b, len, isOpen)
	isOpen = isOpen or O.open
	local dx, dy = b.x - a.x, b.y - a.y
	local m = math.max(math.abs(dx), math.abs(dy))
	if m == 0 then
		return {}
	end
	local e = Position(a.x + math.floor(dx * len / m + 0.5), a.y + math.floor(dy * len / m + 0.5), a.z)
	return SpireBoss.laneTiles(a, e, isOpen)
end

-- Pure: one step from p toward c (each axis at most one)
function O.stepToward(p, c)
	local sx = c.x > p.x and 1 or (c.x < p.x and -1 or 0)
	local sy = c.y > p.y and 1 or (c.y < p.y and -1 or 0)
	return Position(p.x + sx, p.y + sy, p.z)
end

O.state = O.state or {}
O.trace = O.trace or {} -- name -> { at, hit } of the last landing (read by the test copy's scenes)

local function nearPlayers(boss, reach)
	local out = {}
	for _, p in ipairs(SpireSpells.around(boss:getPosition(), reach or O.REACH, reach or O.REACH, true)) do
		if not p:getGroup():getAccess() then table.insert(out, p) end
	end
	return out
end

local function furthest(boss, target)
	local bp, best, far = boss:getPosition(), target, -1
	for _, p in ipairs(nearPlayers(boss)) do
		local d = cheb(p:getPosition(), bp)
		if d > far then best, far = p, d end
	end
	return best
end

local function free(pos)
	local t = Tile(pos)
	return O.open(pos) and t and t:getTopCreature() == nil
end

local function poison(name, n)
	local p = Player(name)
	if p and n then
		local c = Condition(CONDITION_POISON)
		c:setParameter(CONDITION_PARAM_DELAYED, true)
		c:addDamage(n, 2000, -6)
		p:addCondition(c)
	end
end

local function landed(name, def, hit)
	O.trace[name] = { at = os.time(), hit = hit or {} }
	for _, n in ipairs(hit or {}) do poison(n, def.poison) end
end

-- Fires this monster's mechanic now (target: the player it fights). Returns the warning in ms, or nil.
function O.fire(boss, target)
	local name, id, bp = boss:getName(), boss:getId(), boss:getPosition()
	local def = O.DEFS[name]
	if not def or not target then
		return nil
	end
	local spec = { ms = def.ms, pause = true, yell = def.yell, type = def.type,
		min = def.dmg and def.dmg[1] or 0, max = def.dmg and def.dmg[2] or 0,
		onDone = function(hit) landed(name, def, hit) end }
	if def.kind == "lane" then
		local lane = O.laneToward(bp, furthest(boss, target):getPosition(), def.len)
		if #lane == 0 then return nil end
		spec.danger, spec.root = lane, true
		spec.onDone = function(hit)
			landed(name, def, hit)
			local b = Creature(id)
			for i = #lane, 1, -1 do -- he ends his charge on the last free tile of the lane
				if b and free(lane[i]) then
					b:teleportTo(lane[i], true)
					break
				end
			end
		end
	elseif def.kind == "pounce" then
		local at = furthest(boss, target):getPosition()
		spec.danger = O.ringTiles(at, 0, 1)
		spec.onDone = function(hit)
			landed(name, def, hit)
			local b = Creature(id)
			for _, p in ipairs(spec.danger) do
				if b and free(p) then
					b:teleportTo(p, true)
					break
				end
			end
		end
	elseif def.kind == "ring" then
		spec.danger = O.ringTiles(bp, def.inner, def.outer)
		if not def.noSafe then spec.safe = O.ringTiles(bp, 0, def.inner - 1) end
		spec.root = true
	elseif def.kind == "collapse" then
		spec.danger, spec.root = O.ringTiles(bp, 0, def.radius), true
	elseif def.kind == "pull" or def.kind == "glare" then
		spec.safe, spec.root = O.ringTiles(bp, 0, 1), true
		local reach = def.kind == "glare" and def.reach or O.REACH
		spec.victims = function()
			local b = Creature(id)
			return b and nearPlayers(b, reach) or {}
		end
		if def.kind == "pull" then
			spec.onDone = function(hit)
				landed(name, def, hit)
				local b = Creature(id)
				if not b then return end
				for _, n in ipairs(hit) do
					local p = Player(n)
					local at = p and p:getPosition()
					for _ = 1, def.pull do
						local nxt = at and O.stepToward(at, b:getPosition())
						if not nxt or cheb(nxt, b:getPosition()) < 1 or not free(nxt) then break end
						at = nxt
					end
					if p and at and (at.x ~= p:getPosition().x or at.y ~= p:getPosition().y) then
						p:teleportTo(at, true)
						at:sendMagicEffect(CONST_ME_WATERSPLASH)
					end
				end
			end
		end
	elseif def.kind == "pools" then
		local centres = {}
		local people = nearPlayers(boss)
		for i = #people, 2, -1 do
			local j = math.random(i)
			people[i], people[j] = people[j], people[i]
		end
		for _, p in ipairs(people) do table.insert(centres, p:getPosition()) end
		spec.danger = SpireUkBoss.siltTiles(centres, def.pools, O.open)
		spec.effect = CONST_ME_POISONAREA
	elseif def.kind == "caltrops" then
		local tiles, seen = {}, {}
		local people = nearPlayers(boss)
		for i = 1, def.patches do
			local c = people[i] and people[i]:getPosition()
				or Position(bp.x + math.random(-3, 3), bp.y + math.random(-3, 3), bp.z)
			for dx = 0, 1 do
				for dy = 0, 1 do
					local p = Position(c.x + dx, c.y + dy, c.z)
					local k = p.x .. ":" .. p.y
					if not seen[k] and O.open(p) then
						seen[k] = true
						table.insert(tiles, p)
					end
				end
			end
		end
		spec.danger = tiles
		spec.onDone = function(hit)
			landed(name, def, hit)
			for s = 1, def.stay do -- the caltrops stay on the ground and hurt whoever stands on them
				addEvent(function()
					local b = Creature(id)
					if not b then return end
					for _, p in ipairs(tiles) do
						p:sendMagicEffect(SpireBoss.WARN_DANGER)
						local t = Tile(p)
						for _, c in ipairs(t and t:getCreatures() or {}) do
							if c:isPlayer() then
								SpireBoss.landing = true
								pcall(doTargetCombatHealth, b, c, COMBAT_PHYSICALDAMAGE, def.dmg[1], def.dmg[2], CONST_ME_DRAWBLOOD)
								SpireBoss.landing = false
							end
						end
					end
				end, s * 1000)
			end
		end
	elseif def.kind == "ambush" then
		local at = furthest(boss, target):getPosition()
		spec.danger = { at }
		local st = O.state[id] or {}
		O.state[id] = st
		spec.onDone = function(hit)
			landed(name, def, hit)
			local alive = {}
			for _, mid in ipairs(st.ambush or {}) do
				if Creature(mid) then table.insert(alive, mid) end
			end
			for _ = 1, 2 do
				if #alive < def.most then
					local m = Game.createMonster("Hill Cutthroat", at, true, false)
					if m then
						table.insert(alive, m:getId())
						m:getPosition():sendMagicEffect(CONST_ME_POFF)
					end
				end
			end
			st.ambush = alive
		end
	end
	if not (spec.danger and #spec.danger > 0) and not (spec.safe and #spec.safe > 0) then
		return nil
	end
	return SpireBoss.telegraph(id, spec)
end

local function fighting(boss)
	local t = boss:getTarget()
	if not t or not t:isPlayer() then
		return nil
	end
	local a, b = t:getPosition(), boss:getPosition()
	if a.z ~= b.z or cheb(a, b) > O.REACH then
		return nil
	end
	return t
end

local think = CreatureEvent("SpireOneMechThink")
function think.onThink(creature, interval)
	local def = O.DEFS[creature:getName()]
	if not def then
		return true
	end
	local id = creature:getId()
	local s = O.state[id] or {}
	O.state[id] = s
	local now = os.time()
	if s.quietUntil and now < s.quietUntil then -- (a test copy's scene plays one mechanic at a time)
		return true
	end
	local target = fighting(creature)
	SpireBoss.noteFight(creature, target ~= nil)
	if not target then
		s.nextAt = nil
		return true
	end
	s.nextAt = s.nextAt or now + 6 -- the first comes a few seconds into the fight
	if now >= s.nextAt then
		s.nextAt = now + def.every
		O.fire(creature, target)
	end
	return true
end
think:register()

local gone = CreatureEvent("SpireOneMechDeath")
function gone.onDeath(creature)
	O.state[creature:getId()] = nil
	SpireBoss.rested[creature:getId()] = nil
	return true
end
gone:register()

-- Every 10 s: a mini-boss nobody has fought for SpireBoss.REST_S is healed to full (bosses.lua noteFight)
function O.restCheck(now)
	local healed = {}
	for id, last in pairs(SpireBoss.rested) do
		local m = Creature(id)
		if not m then
			SpireBoss.rested[id] = nil
		elseif SpireBoss.shouldRest(last, now, m:getHealth(), m:getMaxHealth()) then
			m:addHealth(m:getMaxHealth() - m:getHealth())
			m:getPosition():sendMagicEffect(CONST_ME_MAGIC_GREEN)
			if O.state[id] then O.state[id].nextAt = nil end
			if SpireUkBoss and SpireUkBoss.state[id] then
				local u = SpireUkBoss.state[id]
				u.undertowDone, u.nextFlood, u.nextSick, u.nextSilt = nil, nil, nil, nil
			end
			table.insert(healed, m:getName())
		end
	end
	return healed
end

local rest = GlobalEvent("SpireMiniBossRest")
function rest.onThink(interval)
	local ok, healed = pcall(O.restCheck, os.time())
	if not ok then
		logger.warn("[Spirebound] mini-boss rest: {}", tostring(healed))
	elseif #healed > 0 then
		logger.info("[Spirebound] whole again after a minute alone: {}", table.concat(healed, ", "))
	end
	return true
end
rest:interval(10000)
rest:register()
