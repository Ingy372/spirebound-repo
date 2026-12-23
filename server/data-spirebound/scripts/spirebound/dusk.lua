-- Dusk writs in the game (design: docs/superpowers/specs/2026-12-07-floor1-last-levels-design.md; rules and the last
-- story: lib/spirebound/dusk.lua; numbers: tools/gen_dusk.py). Claude's call, Jay can veto.
local K = SpireDusk
local D = SpireDuskData

-- ---------------------------------------------------------------- the band's tasks join Taskmaster Rhen's menu
for _, t in ipairs(D.tasks) do
	if not SpireTasks.get(t.id) then
		table.insert(SpireTasks.list, { id = t.id, floor = 1, monster = t.monster, count = t.count, gold = t.gold,
			points = t.points, xp = t.xp, killXp = t.killXp, minLevel = t.minLevel, dusk = t.kind })
	end
end

-- ---------------------------------------------------------------- helpers
local function now()
	return os.time()
end

local function stageFor(level)
	-- Canary has no Game.getExperienceStage (that was TFS 1.4): read the stages table as the engine does, so the bonus
	-- is paid at the stage tools/gen_dusk.py plans for (it paid stage 1 until 2026-12-23)
	if experienceStages and getRateFromTable then
		return getRateFromTable(experienceStages, level, 1)
	end
	if Game.getExperienceStage then
		local ok, v = pcall(Game.getExperienceStage, level)
		if ok and type(v) == "number" and v > 0 then
			return v
		end
	end
	return 1
end
K.stageFor = stageFor

local function group(owner)
	local out = { owner }
	local party = owner:getParty()
	if party then
		out = party:getMembers()
		table.insert(out, party:getLeader())
	end
	return out
end
K.group = group

-- Exploit review part 2 (2026-12-07): a writ is "for you and your party" only. Is this creature (a player, or a
-- player's summon) the writ's owner or in a party with the owner? Strangers in the same ground fight ordinary monsters:
-- no harder hits or tricks on them, and no extra experience, coins, task counts or Marks from a writ they did not buy.
local function inWrit(creature, ownerGuid)
	if creature and creature.getMaster and creature:getMaster() then
		creature = creature:getMaster()
	end
	if not creature or not creature.isPlayer or not creature:isPlayer() then
		return false
	end
	if creature:getGuid() == ownerGuid then
		return true
	end
	local party = creature.getParty and creature:getParty()
	if not party then
		return false
	end
	local members = party:getMembers() or {}
	table.insert(members, party:getLeader())
	for _, m in ipairs(members) do
		if m and m:getGuid() == ownerGuid then
			return true
		end
	end
	return false
end
K.inWrit = inWrit

local function inGroundPastGate(player, gid)
	local pos = player:getPosition()
	if SpireRoamers.groundAt(pos) ~= gid then
		return false
	end
	return K.pastGate(pos, WorldPoints and WorldPoints["gate_" .. gid])
end
K.inGroundPastGate = inGroundPastGate

local function freeSpot(gid, center, near)
	for _ = 1, 30 do
		local r = math.random(near[1], near[2])
		local dx, dy = math.random(-r, r), math.random(-r, r)
		if math.max(math.abs(dx), math.abs(dy)) >= near[1] then
			local pos = Position(center.x + dx, center.y + dy, center.z)
			local tile = Tile(pos)
			if tile and tile:getGround() and not tile:hasFlag(TILESTATE_BLOCKSOLID) and not tile:hasFlag(TILESTATE_PROTECTIONZONE)
				and not tile:getTopCreature() and SpireRoamers.groundAt(pos) == gid
				and K.pastGate(pos, WorldPoints and WorldPoints["gate_" .. gid]) then
				return pos
			end
		end
	end
end
K.freeSpot = freeSpot

local function alive(w)
	local n = 0
	for cid in pairs(w.spawned) do
		if Creature(cid) then
			n = n + 1
		else
			w.spawned[cid] = nil
		end
	end
	return n
end
K.alive = alive

local function save(w)
	local p = Player(w.name)
	if p then
		K.store(p):set("writ", { ground = w.ground, untilTime = w.untilTime, kills = w.kills, eliteDead = w.eliteDead or false })
	end
end

local function tellGroup(w, text)
	local owner = Player(w.name)
	if not owner then
		return
	end
	for _, m in ipairs(group(owner)) do
		m:sendTextMessage(MESSAGE_EVENT_ADVANCE, text)
	end
end

-- ---------------------------------------------------------------- spawning
-- One Dusk monster of a writ: the ground's own kind, more health, tagged for the hits, the tricks and the kill.
function K.spawnOne(w, name, pos, elite)
	local m = Game.createMonster(name, pos, true, false)
	if not m then
		return nil
	end
	local g = D.grounds[w.ground]
	if not elite then
		m:setMaxHealth(math.floor(m:getMaxHealth() * g.hpTimes))
		m:addHealth(m:getMaxHealth())
	end
	K.tag[m:getId()] = { owner = w.owner, ground = w.ground, elite = elite or false }
	w.spawned[m:getId()] = true
	m:registerEvent("SpireDuskDeath")
	m:registerEvent("SpireDuskHurt")
	if g.trick == "rockfall" then
		m:registerEvent("SpireDuskThink")
	end
	m:getPosition():sendMagicEffect(CONST_ME_MORTAREA or CONST_ME_POFF)
	return m
end

-- A pack near one of the writ's hunters inside the ground (never in the gate's quiet band). Returns monsters made.
function K.spawnPack(w, hunter)
	local g = D.grounds[w.ground]
	local room = K.packRoom(alive(w), g)
	if room <= 0 or w.eliteDead then
		return 0
	end
	local near = g.trick == "ambush" and { 1, 2 } or D.spawnNear
	local made = 0
	for i = 1, room do
		local kind = g.kinds[((i - 1) % #g.kinds) + 1]
		if i == 1 and #g.kinds > 1 and math.random(3) == 1 then
			kind = g.kinds[math.random(#g.kinds)]
		end
		local pos = freeSpot(w.ground, hunter:getPosition(), near)
		if pos and K.spawnOne(w, kind, pos, false) then
			made = made + 1
		end
	end
	if made > 0 and g.trick == "ambush" then
		hunter:sendTextMessage(MESSAGE_STATUS, "Ambush! Dusk-touched bandits come out right beside you.")
	end
	return made
end

function K.spawnElite(w, near)
	local g = D.grounds[w.ground]
	local pos = freeSpot(w.ground, near:getPosition(), D.spawnNear) or freeSpot(w.ground, near:getPosition(), { 2, 4 })
	local m = pos and K.spawnOne(w, g.elite, pos, true)
	if m then
		w.eliteOut = true
		m:say("The light is going.", TALKTYPE_MONSTER_YELL)
		tellGroup(w, string.format("%s comes out of the dusk %s!", g.elite, SpireWords.at(g.title)))
	end
	return m
end

local function clear(w)
	for cid in pairs(w.spawned) do
		local c = Creature(cid)
		if c then
			c:getPosition():sendMagicEffect(CONST_ME_POFF)
			c:remove()
		end
		K.tag[cid] = nil
	end
	w.spawned = {}
end

-- End a writ (it ran out, or its elite fell a minute ago)
function K.finish(w, why)
	clear(w)
	K.active[w.owner] = nil
	local p = Player(w.name)
	if p then
		K.store(p):remove("writ")
		if why == "time" then
			p:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Your Dusk writ for " .. D.grounds[w.ground].title .. " has run out. The light comes back to the wilds.")
		end
	end
end

-- Every few seconds: each writ whose owner is online gets a pack near a hunter of its group in its ground.
function K.tick()
	local t = now()
	for owner, w in pairs(K.active) do
		if w.untilTime <= t then
			K.finish(w, w.eliteDead and "done" or "time")
		else
			local p = Player(w.name)
			if p and not w.eliteDead then
				local inside = {}
				for _, m in ipairs(group(p)) do
					if inGroundPastGate(m, w.ground) then
						table.insert(inside, m)
					end
				end
				if #inside > 0 then
					K.spawnPack(w, inside[math.random(#inside)])
				end
			end
		end
	end
end

local ticking = false
local function loop()
	local ok, err = pcall(K.tick)
	if not ok then
		logger.error("[Spirebound] dusk tick failed: {}", tostring(err))
	end
	addEvent(loop, D.spawnEvery * 1000)
end

local startup = GlobalEvent("SpireDuskStartup")
function startup.onStartup()
	if not ticking then
		ticking = true
		addEvent(loop, D.spawnEvery * 1000)
	end
	return true
end
startup:register()

-- ---------------------------------------------------------------- buying a writ
function K.start(player, gid)
	local w = { ground = gid, untilTime = now() + D.writMinutes * 60, kills = 0, owner = player:getGuid(),
		name = player:getName(), spawned = {} }
	K.active[w.owner] = w
	K.store(player):set("last", now())
	save(w)
	K.errandEvent(player, "writ", gid)
	return w
end

local pending = {} -- player id -> "choose" | ground id
SpireCleanup.add(function(pid) pending[pid] = nil end)

local function groundList()
	local names = {}
	for _, gid in ipairs(D.order) do
		table.insert(names, "{" .. D.grounds[gid].title .. "}")
	end
	return table.concat(names, ", ")
end

-- Quartermaster Reyne's writ talk. True if handled.
function K.writTalk(npc, npcHandler, player, msg)
	local lower = msg:lower()
	local pid = player:getId()
	if MsgContains(lower, "dusk") or MsgContains(lower, "writ") then
		local w = K.active[player:getGuid()]
		if w and w.untilTime > now() then
			npcHandler:say(K.statusLine(w, now()), npc, player)
			return true
		end
		local ok, why = K.canBuy(player:getLevel(), K.store(player):get("last"), false, now())
		if not ok then
			npcHandler:say(why, npc, player)
			return true
		end
		pending[pid] = "choose"
		npcHandler:say(string.format("A Dusk writ: for %d minutes one ground turns to its evening self, for you and your party. Meaner packs, each ground with a trick of its own, and after %d Dusk kills its Dusk elite comes out. Bring it down for a Dusk Mark. %d gold. Which ground? %s.",
			D.writMinutes, D.eliteAfter, D.fee, groundList()), npc, player)
		return true
	end
	if MsgContains(lower, "mark") then
		local total, week = K.marks(player)
		npcHandler:say(string.format("You hold %d Dusk Mark%s this week and %d in all. Three in a week pay %s; six pay %s.",
			week, week == 1 and "" or "s", total, D.week[1].text, D.week[2].text), npc, player)
		return true
	end
	if pending[pid] == "choose" then
		local gid = K.matchGround(msg)
		if gid then
			local g = D.grounds[gid]
			pending[pid] = gid
			npcHandler:say(string.format("%s at dusk: %s. Its Dusk elite is %s. %d gold for the writ. Say {yes}.", g.title, g.trickText, g.elite, D.fee), npc, player)
			return true
		end
	end
	local gid = pending[pid]
	if gid and gid ~= "choose" and MsgContains(lower, "yes") then
		pending[pid] = nil
		local ok, why = K.canBuy(player:getLevel(), K.store(player):get("last"), K.active[player:getGuid()] ~= nil, now())
		if not ok then
			npcHandler:say(why, npc, player)
			return true
		end
		if not player:removeMoneyBank(D.fee) then
			npcHandler:say(string.format("The writ costs %d gold, in your backpack or the bank.", D.fee), npc, player)
			return true
		end
		K.start(player, gid)
		npcHandler:say(string.format("Here. %s is yours at dusk for %d minutes, and your party's. Past the gate the packs come; at the gate it stays quiet. Say {dusk} to me if you want to know how it goes.", D.grounds[gid].title, D.writMinutes), npc, player)
		return true
	end
	if gid and MsgContains(lower, "no") then
		pending[pid] = nil
		npcHandler:say("Another evening, then.", npc, player)
		return true
	end
	return false
end

-- ---------------------------------------------------------------- kills
-- The players (summons count as their owner) who hurt a monster, from the engine's damage map (the tests replace it)
function K.damagers(target)
	local out = {}
	local okMap, map = pcall(function() return target:getDamageMap() end)
	for cid in pairs(okMap and map or {}) do
		local c = Creature(cid)
		local p = c and (c:getMaster() or c)
		if p and p:isPlayer() then
			table.insert(out, p)
		end
	end
	return out
end

-- A Dusk kill: extra experience for the sharers, the band's tasks, the last story, and the elite's count.
function K.onKill(player, target)
	if not target or not target:isMonster() then
		return
	end
	local tag = K.tag[target:getId()]
	if not tag then
		return
	end
	local w = K.active[tag.owner]
	local g = D.grounds[tag.ground]
	local members = {}
	for _, m in ipairs(SpireProgress.killCredit("dusk", player, target)) do
		if inWrit(m, tag.owner) then
			table.insert(members, m)
		end
	end
	-- exploit review 2026-12-23: the Dusk task's kills count by the same fair-share rule as every task kill (QA23,
	-- progress.lua), so an idle party member in the writ is not handed the task; the bonus experience is shared as before
	local counted = {}
	for _, m in ipairs(SpireProgress.fairSharers(player, members, os.time())) do
		counted[m:getId()] = true
	end
	if not tag.elite then
		for _, m in ipairs(members) do
			local share = K.bonusShare(g.bonusXp, stageFor(m:getLevel()), #members)
			if share > 0 and not (SpireCavebot and SpireCavebot.blocksRewards(m)) then
				m:addExperience(share, true)
			end
			if counted[m:getId()] then
				SpireTasks.countKill(m, "Dusk-touched monster")
			end
			K.errandEvent(m, "grounds", tag.ground)
		end
		if w then
			w.kills = (w.kills or 0) + 1
			save(w)
			if w.kills >= D.eliteAfter and not w.eliteOut and not w.eliteDead then
				K.spawnElite(w, player)
			elseif w.kills < D.eliteAfter and w.kills % 10 == 0 then
				tellGroup(w, K.statusLine(w, now()))
			end
		end
		return
	end
	-- the Dusk elite: the writ is done; a Mark for everyone of the writ's group who helped and is level 30 or more
	local owner = w and Player(w.name)
	local inGroup = {}
	if owner then
		for _, m in ipairs(group(owner)) do
			inGroup[m:getGuid()] = true
		end
	end
	inGroup[tag.owner] = true
	-- the writ's group who hurt the elite share it even when a stranger landed the last blow (no sniping a writ's Mark)
	local seen = {}
	for _, m in ipairs(members) do
		seen[m:getId()] = true
	end
	for _, p in ipairs(K.damagers(target)) do
		if not seen[p:getId()] and inWrit(p, tag.owner) then
			seen[p:getId()] = true
			table.insert(members, p)
		end
	end
	for _, m in ipairs(members) do
		SpireTasks.countKill(m, "Dusk elite")
		K.errandEvent(m, "elites", target:getName())
		if inGroup[m:getGuid()] and m:getLevel() >= D.minLevel then
			K.addMark(m)
			K.errandEvent(m, "mark", tag.ground)
		end
	end
	if w then
		w.eliteDead = true
		w.untilTime = math.min(w.untilTime, now() + 60) -- a minute to loot; the rest of the pack goes with the light
		save(w)
		tellGroup(w, string.format("%s has fallen. The writ is done; the light comes back in a minute.", g.elite))
	end
end
SpireKills.on("SpireDuskKill", K.onKill)

-- ---------------------------------------------------------------- the bodies: coins, the loot line, two tricks
local function coins(corpse, n)
	local plat, gold = math.floor(n / 100), n % 100
	if plat > 0 then corpse:addItem(3035, plat) end
	if gold > 0 then corpse:addItem(3031, gold) end
end

local function sameWritNear(pos, owner, radius)
	local out = {}
	for _, c in ipairs(Game.getSpectators(pos, false, false, radius, radius, radius, radius)) do
		local t = c:isMonster() and K.tag[c:getId()]
		if t and t.owner == owner then
			table.insert(out, c)
		end
	end
	return out
end

local death = CreatureEvent("SpireDuskDeath")
local function onDuskDeath(creature, corpse, killer, mostDamageKiller)
	local cid = creature:getId()
	local tag = K.tag[cid]
	if not tag then
		return true
	end
	addEvent(function() K.tag[cid] = nil end, 2000) -- the kill counters read the tag after this
	local g = D.grounds[tag.ground]
	local pos = creature:getPosition()
	-- the extra coins and the loot line are the writ's: only when its group made the kill (exploit review part 2)
	local ours = inWrit(killer, tag.owner) or inWrit(mostDamageKiller, tag.owner)
	if not tag.elite and ours and corpse and corpse:isContainer() then
		coins(corpse, math.random(math.floor(g.bonusGold * 0.5), math.floor(g.bonusGold * 1.5)))
		for _, row in ipairs(D.lootLine) do
			if math.random() < row.chance then
				corpse:addItem(row.item, row.count)
			end
		end
	end
	if tag.elite then
		return true
	end
	if g.trick == "seeds" then -- Seed burst: poison where it fell, twice
		for i, delay in ipairs({ 800, 2600 }) do
			addEvent(function()
				local here = Position(pos.x, pos.y, pos.z)
				for dx = -1, 1 do
					for dy = -1, 1 do
						Position(here.x + dx, here.y + dy, here.z):sendMagicEffect(CONST_ME_GREEN_RINGS or CONST_ME_POISONAREA or 9)
					end
				end
				for _, p in ipairs(Game.getSpectators(here, false, true, 1, 1, 1, 1)) do
					if inWrit(p, tag.owner) then
						doTargetCombatHealth(0, p, COMBAT_EARTHDAMAGE, -25 * i, -45 * i, CONST_ME_HITBYPOISON or CONST_ME_POISONAREA)
					end
				end
			end, delay)
		end
	elseif g.trick == "rally" then -- Rally: the others near it heal
		for _, m in ipairs(sameWritNear(pos, tag.owner, 4)) do
			if m:getId() ~= cid then
				m:addHealth(math.floor(m:getMaxHealth() * 0.15))
				m:getPosition():sendMagicEffect(CONST_ME_MAGIC_BLUE)
			end
		end
		creature:say("Hold the line!", TALKTYPE_MONSTER_SAY)
	end
	return true
end
death.onDeath = onDuskDeath
death:register()
K.deathEvent = onDuskDeath -- (the tests call it with a real Dusk monster)

-- The elite's own event name (its monster file lists it): nothing to do but exist; its death is a kill like any other
local eliteEvent = CreatureEvent("SpireDuskElite")
function eliteEvent.onDeath(creature, corpse)
	return true
end
eliteEvent:register()

-- ---------------------------------------------------------------- hits taken by Dusk monsters: refract, howl, undermine
local used = {} -- monster id -> true once its one-time trick went off
local hurt = CreatureEvent("SpireDuskHurt")
function hurt.onHealthChange(creature, attacker, primaryDamage, primaryType, secondaryDamage, secondaryType, origin)
	local tag = K.tag[creature:getId()]
	if not tag or tag.elite or primaryType == COMBAT_HEALING then
		return primaryDamage, primaryType, secondaryDamage, secondaryType
	end
	local g = D.grounds[tag.ground]
	local dmg = math.abs(primaryDamage) + math.abs(secondaryDamage)
	if g.trick == "refract" and attacker and attacker:isPlayer() and dmg > 0 then
		local back = math.min(60, math.floor(dmg * 0.15))
		if back > 0 then
			local aid = attacker:getId()
			addEvent(function()
				local a = Creature(aid)
				if a then
					doTargetCombatHealth(0, a, COMBAT_ENERGYDAMAGE, -back, -back, CONST_ME_ENERGYHIT)
				end
			end, 50)
		end
	elseif g.trick == "howl" and not used[creature:getId()] and dmg > 0 then
		used[creature:getId()] = true
		creature:say("AWOOOO!", TALKTYPE_MONSTER_YELL)
		for _, m in ipairs(sameWritNear(creature:getPosition(), tag.owner, 6)) do
			local haste = Condition(CONDITION_HASTE)
			haste:setParameter(CONDITION_PARAM_TICKS, 8000)
			haste:setParameter(CONDITION_PARAM_SPEED, 80)
			m:addCondition(haste)
			m:getPosition():sendMagicEffect(CONST_ME_SOUND_RED or CONST_ME_MAGIC_RED)
		end
	elseif g.trick == "undermine" and not used[creature:getId()] and creature:getHealth() - dmg < creature:getMaxHealth() / 2 then
		local w = K.active[tag.owner]
		local owner = w and Player(w.name)
		local others = {}
		if owner then
			for _, m in ipairs(group(owner)) do
				if (not attacker or m:getId() ~= attacker:getId()) and m:getPosition():getDistance(creature:getPosition()) <= 8 then
					table.insert(others, m)
				end
			end
		end
		local to = #others > 0 and others[math.random(#others)] or (attacker and attacker:isPlayer() and attacker)
		if to then
			used[creature:getId()] = true
			local spot = freeSpot(tag.ground, to:getPosition(), { 1, 1 })
			if spot then
				creature:getPosition():sendMagicEffect(CONST_ME_GROUNDSHAKER or CONST_ME_POFF)
				creature:teleportTo(spot)
				spot:sendMagicEffect(CONST_ME_GROUNDSHAKER or CONST_ME_POFF)
			end
		end
	end
	return primaryDamage, primaryType, secondaryDamage, secondaryType
end
hurt:register()

-- ---------------------------------------------------------------- hits Dusk monsters give: harder, and the undertow
local hit = CreatureEvent("SpireDuskHit")
local function onHit(creature, attacker, primaryDamage, primaryType, secondaryDamage, secondaryType, origin)
	local tag = attacker and attacker:isMonster() and K.tag[attacker:getId()]
	if not tag or tag.elite or primaryType == COMBAT_HEALING or not inWrit(creature, tag.owner) then
		return primaryDamage, primaryType, secondaryDamage, secondaryType -- a stranger in the ground: an ordinary hit
	end
	local g = D.grounds[tag.ground]
	primaryDamage = math.floor(primaryDamage * g.hitTimes)
	secondaryDamage = math.floor(secondaryDamage * g.hitTimes)
	if g.trick == "undertow" and math.random(100) <= 15 then
		local slow = Condition(CONDITION_PARALYZE)
		slow:setParameter(CONDITION_PARAM_TICKS, 1500)
		slow:setParameter(CONDITION_PARAM_SPEED, -200)
		creature:addCondition(slow)
		creature:getPosition():sendMagicEffect(CONST_ME_WATERSPLASH or CONST_ME_LOSEENERGY)
	end
	return primaryDamage, primaryType, secondaryDamage, secondaryType
end
hit.onHealthChange = onHit
hit:register()
K.hitEvent = onHit -- (the tests call it with a real Dusk monster)

-- ---------------------------------------------------------------- Rockfall: a shadow, then stone (step off it)
local nextRock = {}
local think = CreatureEvent("SpireDuskThink")
function think.onThink(creature, interval)
	local tag = K.tag[creature:getId()]
	local target = creature:getTarget()
	if not tag or not target or not target:isPlayer() or not inWrit(target, tag.owner) then
		return true
	end
	local cid = creature:getId()
	if (nextRock[cid] or 0) > now() or math.random(100) > 25 then
		return true
	end
	nextRock[cid] = now() + 8
	local spot = target:getPosition()
	spot:sendMagicEffect(CONST_ME_GROUNDSHAKER or CONST_ME_POFF)
	local g = D.grounds[tag.ground]
	addEvent(function()
		local here = Position(spot.x, spot.y, spot.z)
		here:sendMagicEffect(CONST_ME_STONES or CONST_ME_HITAREA)
		for _, p in ipairs(Game.getSpectators(here, false, true, 0, 0, 0, 0)) do
			if inWrit(p, tag.owner) then
				doTargetCombatHealth(0, p, COMBAT_PHYSICALDAMAGE, -math.floor(50 * g.hitTimes), -math.floor(100 * g.hitTimes), CONST_ME_HITAREA)
			end
		end
	end, 1600)
	return true
end
think:register()

-- ---------------------------------------------------------------- login: the event, and a writ that is still running
local login = CreatureEvent("SpireDuskLogin")
function login.onLogin(player)
	player:registerEvent("SpireDuskHit")
	local rec = K.store(player):get("writ")
	if type(rec) == "table" and (rec.untilTime or 0) > now() and not K.active[player:getGuid()] then
		K.active[player:getGuid()] = { ground = rec.ground, untilTime = rec.untilTime, kills = rec.kills or 0,
			eliteDead = rec.eliteDead or nil, owner = player:getGuid(), name = player:getName(), spawned = {} }
	elseif type(rec) == "table" and (rec.untilTime or 0) <= now() then
		K.store(player):remove("writ")
	end
	return true
end
login:register()

-- ---------------------------------------------------------------- the last story's "read" step: Linnet's notes
local giveRecord = SpireFirstClimb.giveRecord
if giveRecord and not SpireFirstClimb.duskWrapped then
	SpireFirstClimb.duskWrapped = true
	SpireFirstClimb.giveRecord = function(player, id, ...)
		local r = giveRecord(player, id, ...)
		K.errandEvent(player, "read", id)
		return r
	end
end

-- ---------------------------------------------------------------- !dusk
local cmd = TalkAction("!dusk")
function cmd.onSay(player, words, param)
	local w = K.writFor(player)
	local total, week = K.marks(player)
	local lines = {}
	if w then
		table.insert(lines, K.statusLine(w, now()))
	elseif player:getLevel() < D.minLevel then
		table.insert(lines, string.format("Dusk writs open at level %d (Quartermaster Reyne at the Stair Camp).", D.minLevel))
	else
		local ok, why = K.canBuy(player:getLevel(), K.store(player):get("last"), false, now())
		table.insert(lines, ok and "No writ. Quartermaster Reyne at the Stair Camp sells one: say 'dusk' to Reyne." or why)
	end
	table.insert(lines, string.format("Dusk Marks: %d this week, %d in all.", week, total))
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, table.concat(lines, " "))
	return false
end
cmd:separator(" ")
cmd:groupType("normal")
cmd:register()
