-- Floor 2's mounts (roadmap HL10): the engine events behind lib/spirebound/mounts.lua. Riding rules (design 4), The First
-- Saddle's oat cake and led pony (design 5), both stables opening (design 7) and the Crowned Calf (design 6).
local M = SpireMounts
local D = SpireMountData

-- ---------------------------------------------------------------- getting on and off (the engine's own mount key)
-- Every mount attempt passes through here: the mount key, the outfit window, stepping out of a protection zone. A
-- refused one is not shown, and the engine's "mounted" flag is put back straight after (its mount speed is 0, so there
-- is nothing else to undo).
local outfit = EventCallback("SpireMountOutfit")
function outfit.creatureOnChangeOutfit(creature, o)
	local player = creature and creature:getPlayer()
	if not player then
		return true
	end
	local pid = player:getId()
	if M.debug then
		logger.info("[LOADTEST] rv hl10outfit {} look={} rider={}", player:getName(), o.lookMount or -1, M.riders[pid] and 1 or 0)
	end
	if o.lookMount and o.lookMount ~= 0 then
		if M.riders[pid] then
			return true -- already riding (a new colour, another mount from the window)
		end
		local why = M.tryMount(player, o.lookMount)
		if why then
			addEvent(function(cid, reason)
				local p = Player(cid)
				if p then
					M.dismount(p, nil, true)
					p:sendCancelMessage(reason)
				end
			end, 0, pid, why)
			return false
		end
		return true
	end
	if M.riders[pid] then
		M.clearRider(player) -- on foot again (the mount key, a protection zone, a forced step-off)
	end
	return true
end
outfit:register()

-- ---------------------------------------------------------------- blows (design 4: never in a fight)
-- Attacking or casting at something: the engine asks this before every aggressive hit, and when you pick a target
local target = EventCallback("SpireMountAttack")
function target.creatureOnTargetCombat(creature, victim)
	if creature and victim and creature ~= victim then
		local p = creature:getPlayer() or (creature:getMaster() and creature:getMaster():getPlayer())
		if p and creature:isPlayer() then
			M.blow(p)
		end
		if p and victim:getPosition() then
			M.noteHitAt(victim:getPosition())
		end
	end
	return RETURNVALUE_NOERROR
end
target:register()

-- Being hit
local hit = CreatureEvent("SpireMountHit")
function hit.onHealthChange(creature, attacker, primaryDamage, primaryType, secondaryDamage, secondaryType, origin)
	if creature and creature:isPlayer() and primaryType ~= COMBAT_HEALING
		and math.abs(primaryDamage) + math.abs(secondaryDamage) > 0 then
		M.blow(creature)
		M.noteHitAt(creature:getPosition())
	end
	return primaryDamage, primaryType, secondaryDamage, secondaryType
end
hit:register()

local drain = CreatureEvent("SpireMountMana")
function drain.onManaChange(creature, attacker, primaryDamage, primaryType, secondaryDamage, secondaryType, origin)
	if creature and creature:isPlayer() and attacker and attacker ~= creature and primaryType ~= COMBAT_HEALING
		and primaryDamage < 0 then
		M.blow(creature)
	end
	return primaryDamage, primaryType, secondaryDamage, secondaryType
end
drain:register()

-- ---------------------------------------------------------------- once a second: where riders are, the led pony
local inside -- (below, with the stalls)
local think = CreatureEvent("SpireMountThink")
function think.onThink(creature, interval)
	local player = creature:getPlayer()
	if not player then
		return true
	end
	local pid = player:getId()
	if M.riders[pid] then
		M.checkRider(player)
		M.applyBonus(player) -- a Trail meal started or ended while riding: the larger of the two counts
	end
	if M.led[pid] or M.saddle(player).stage == "lead" then
		M.leadBeat(player)
	end
	if M.stalled.owner == pid or inside(player:getPosition(), M.STALL_IN) then
		M.stalls(player)
	end
	return true
end
think:register()

local login = CreatureEvent("SpireMountLogin")
function login.onLogin(player)
	player:registerEvent("SpireMountHit")
	player:registerEvent("SpireMountMana")
	player:registerEvent("SpireMountThink")
	player:registerEvent("SpireMountLogout")
	M.sync(player)
	local s = M.saddle(player)
	M.gentling[player:getId()] = s.stage == "herd" or nil
	local o = player:getOutfit()
	if o.lookMount ~= 0 then -- logged out riding: the same rules as getting on now
		local why = M.tryMount(player, o.lookMount)
		if why then
			M.dismount(player)
		end
	end
	return true
end
login:register()

local logout = CreatureEvent("SpireMountLogout")
function logout.onLogout(player)
	local pid = player:getId()
	local pony = M.ledPony(player)
	if pony then
		M.ledBy[pony:getId()] = nil
		pony:remove() -- the pony goes back to its meadow; the next login says so (M.leadBeat)
	end
	M.riders[pid], M.lastBlow[pid], M.led[pid], M.spooked[pid], M.homeSaid[pid], M.gentling[pid] = nil, nil, nil, nil, nil, nil
	M.offered[pid] = nil
	if M.stalled.owner == pid then
		M.clearStalls()
	end
	return true
end
logout:register()

-- the led pony is never killed (it is not attackable); if it dies anyway, it simply went home
local ponyGone = CreatureEvent("SpireLedPonyGone")
function ponyGone.onDeath(creature)
	local pid = M.ledBy[creature:getId()]
	M.ledBy[creature:getId()] = nil
	if pid then
		M.led[pid] = nil
	end
	return true
end
ponyGone:register()

-- ---------------------------------------------------------------- the oat cake (design 5.3)
local cake = Action()
function cake.onUse(player, item, fromPosition, target, toPosition, isHotkey)
	if M.debug then
		logger.info("[LOADTEST] rv hl10use_cake {} target={} creature={}", player:getName(), tostring(target),
			(target and type(target) == "userdata" and target.isCreature and target:isCreature()) and 1 or 0)
	end
	if target and type(target) == "userdata" and target.isCreature and target:isCreature() and target:isMonster() then
		M.offer(player, item, target)
		return true
	end
	local tile = toPosition and toPosition.x ~= 65535 and Tile(toPosition) -- held out over the tile a pony stands on
	local c = tile and tile:getTopCreature()
	if c and c:isMonster() then
		M.offer(player, item, c)
		return true
	end
	player:sendTextMessage(MESSAGE_STATUS, "Hold it out to a Fell Pony: use it on the pony.")
	return true
end
cake:id(D.OAT_CAKE)
cake:register()

-- ---------------------------------------------------------------- both stables open (design 7)
M.DOOR_AID = 59980                     -- the shut stable's door and gate while riding is closed
local HIGHREST_STABLE = { x1 = 2182, y1 = 1220, x2 = 2195, y2 = 1241, z = 7 }   -- maps/highrest_plan.py "stable" + its yard
local DOORS = { [1640] = 1641, [2177] = 2178 }                                     -- closed -> open (data/libs/tables/doors.lua)

local function itemsIn(rect, fn)
	for x = rect.x1, rect.x2 do
		for y = rect.y1, rect.y2 do
			local t = Tile(Position(x, y, rect.z))
			if t then
				for _, it in ipairs(t:getItems() or {}) do
					fn(it, Position(x, y, rect.z))
				end
			end
		end
	end
end

local function setSign(rect, startsWith, text)
	local n = 0
	itemsIn(rect, function(it)
		local cur = it:getAttribute(ITEM_ATTRIBUTE_TEXT)
		if type(cur) == "string" and cur:sub(1, #startsWith) == startsWith then
			it:setAttribute(ITEM_ATTRIBUTE_TEXT, text)
			n = n + 1
		end
	end)
	return n
end

local function odellRect()
	local p = WorldPoints and WorldPoints.keeper_stable
	return p and { x1 = p.x - 8, y1 = p.y - 6, x2 = p.x + 8, y2 = p.y + 8, z = p.z } or nil
end

-- Doors and signs as the tower stands: shut (with a word on the door) before Floor 2 opens, open after. Returns counts.
function M.setStables(open)
	local doors, signs = 0, 0
	itemsIn(HIGHREST_STABLE, function(it, pos)
		local id = it:getId()
		if DOORS[id] then
			if open then
				it:removeAttribute(ITEM_ATTRIBUTE_ACTIONID)
				it:transform(DOORS[id])
			else
				it:setActionId(M.DOOR_AID)
			end
			doors = doors + 1
		elseif open and id == 1641 then
			doors = doors + 1 -- already open
		end
	end)
	signs = signs + setSign(HIGHREST_STABLE, "Highrest Stable.", open and M.TEXT.sign or M.TEXT.signShut)
	local r = odellRect()
	if r then
		signs = signs + setSign(r, "Odell's Stable.", open and M.TEXT.odellSign or M.TEXT.odellSignShut)
	end
	return doors, signs
end

local shut = Action()
function shut.onUse(player, item, fromPosition, target, toPosition, isHotkey)
	if M.ridingOpen() then
		M.setStables(true)
		return true
	end
	player:sendTextMessage(MESSAGE_STATUS, M.TEXT.shutDoor)
	return true
end
shut:aid(M.DOOR_AID)
shut:register()

-- The day it opens: the server-wide line when the Axe-Lord first falls, and both stables open
function M.announceOpen()
	local g = kv.scoped(M.KV)
	if g:get("opened") then
		return false
	end
	g:set("opened", os.time())
	Game.broadcastMessage(M.TEXT.broadcast, MESSAGE_EVENT_ADVANCE)
	M.setStables(true)
	return true
end

function M.onAxeLord(name)
	if name ~= "Axe-Lord of the Stair" then
		return
	end
	addEvent(function() -- after the first-kill record is written (Floors.recordClear)
		if M.ridingOpen() then
			M.announceOpen()
		end
	end, 3000)
end

-- Your mounts in the stalls (design 7): while you stand in Highrest's stable, up to three of your account's mounts stand
-- in its stalls under your name; they go when you leave (one rider's beasts at a time: the first one in).
M.STALL_IN = { x1 = 2185, y1 = 1223, x2 = 2192, y2 = 1229, z = 7 }        -- the stable's floor (maps/highrest_plan.py "stable")
M.STALLS = { { 2186, 1224 }, { 2189, 1224 }, { 2192, 1224 } }              -- between the stall boards, by the troughs
M.stalled = M.stalled or { owner = nil, ids = {} }

function inside(pos, r)
	return pos.z == r.z and pos.x >= r.x1 and pos.x <= r.x2 and pos.y >= r.y1 and pos.y <= r.y2
end

function M.clearStalls()
	for _, id in ipairs(M.stalled.ids) do
		local c = Monster(id)
		if c then
			c:remove()
		end
	end
	M.stalled = { owner = nil, ids = {} }
end

function M.stalls(player)
	local pid = player:getId()
	local here = inside(player:getPosition(), M.STALL_IN)
	if M.stalled.owner == pid then
		if not here then
			M.clearStalls()
		end
		return
	end
	if not here or (M.stalled.owner and Player(M.stalled.owner)) then
		return
	end
	M.clearStalls()
	local n = 0
	for _, m in ipairs(D.MOUNTS) do
		if n < #M.STALLS and M.accountHas(player:getAccountId(), m.id) then
			n = n + 1
			local pos = Position(M.STALLS[n][1], M.STALLS[n][2], M.STALL_IN.z)
			local beast = Game.createMonster("Stabled Beast", pos, false, true)
			if beast then
				beast:setOutfit({ lookType = m.look })
				if beast.setName then
					beast:setName(m.name, player:getName() .. "'s " .. m.name:lower())
				end
				table.insert(M.stalled.ids, beast:getId())
			end
		end
	end
	if n > 0 then
		M.stalled.owner = pid
	end
end

local startup = GlobalEvent("SpireMountsStartup")
function startup.onStartup()
	M.setStables(M.ridingOpen())
	return true
end
startup:register()

-- ---------------------------------------------------------------- HL15: the other Floor 2 beasts (design 6)
-- Their creature types live here, beside the script that places them (the monster folder was held by another session
-- when they were written, 2026-12-22; they can move to monster/mounts/ as they are). Harmless, never attacked, never
-- attacking, standing where they are put: a beast you are gentling must not wander off between two offerings.
local function wildType(name, desc, look, voices)
	local mType = Game.createMonsterType(name)
	local monster = {}
	monster.description = desc
	monster.experience = 0
	monster.outfit = { lookType = look, lookHead = 0, lookBody = 0, lookLegs = 0, lookFeet = 0, lookAddons = 0, lookMount = 0 }
	monster.health, monster.maxHealth = 300, 300
	monster.race = "blood"
	monster.corpse = 0
	monster.speed = 0
	monster.manaCost = 0
	monster.changeTarget = { interval = 4000, chance = 0 }
	monster.strategiesTarget = { nearest = 100 }
	monster.flags = {
		summonable = false, attackable = false, hostile = false, convinceable = false, pushable = false,
		rewardBoss = false, illusionable = false, canPushItems = false, canPushCreatures = false,
		staticAttackChance = 90, targetDistance = 1, runHealth = 0, healthHidden = false, isBlockable = false,
		canWalkOnEnergy = false, canWalkOnFire = false, canWalkOnPoison = false,
	}
	monster.light = { level = 0, color = 0 }
	monster.voices = { interval = 9000, chance = 12 }
	for _, v in ipairs(voices) do
		table.insert(monster.voices, { text = v, yell = false })
	end
	monster.loot, monster.attacks, monster.elements = {}, {}, {}
	monster.defenses = { defense = 10, armor = 10 }
	monster.immunities = { { type = "paralyze", condition = true }, { type = "outfit", condition = true },
		{ type = "invisible", condition = true }, { type = "bleed", condition = true } }
	mType:register(monster)
end
-- (looks: the mounts' placeholder pictures, tools/gen_mounts.py, until our own art)
wildType(D.WILD.grazer_yearling.beast, "a horned grazer yearling", M.byKey("grazer_yearling").look, { "Mmmeh.", "*sniffs the air*" })
wildType(D.WILD.hornwater_steer.beast, "a hornwater steer", M.byKey("hornwater_steer").look, { "Mmmmrrh.", "*drinks*" })
wildType(D.WILD.chime_hart.beast, "a chime hart", M.byKey("chime_hart").look, { "*its antlers hum*" })

-- salt and reed, held out to a beast (used on it, or on the tile it stands on)
local hold = Action()
function hold.onUse(player, item, fromPosition, target, toPosition, isHotkey)
	local c = (target and type(target) == "userdata" and target.isCreature and target:isCreature()) and target or nil
	if not c then
		local tile = toPosition and toPosition.x ~= 65535 and Tile(toPosition)
		c = tile and tile:getTopCreature()
	end
	if c and c:isMonster() and M.wildKeyOf(c:getName()) then
		M.gentle(player, item, c)
		return true
	end
	return false -- (anything else: the item's ordinary use, if it has one)
end
hold:id(D.SALT, D.REED)
hold:register()

-- the salt-crusted stones on the Bone Mesa and the swamp reed at the Hornwater's fishing spots
M.SALT_AID, M.REED_AID = 59981, 59982
local gatherUse = Action()
function gatherUse.onUse(player, item, fromPosition, target, toPosition, isHotkey)
	M.gather(player, item:getActionId() == M.SALT_AID and "salt" or "reed")
	return true
end
gatherUse:aid(M.SALT_AID, M.REED_AID)
gatherUse:register()

-- Tag every one of ids within r tiles of each named point. Returns the positions tagged.
function M.tagAround(points, ids, aid, desc)
	local out = {}
	for _, pr in ipairs(points) do
		local c = WorldPoints and WorldPoints[pr[1]]
		if c then
			for dx = -pr[2], pr[2] do
				for dy = -pr[2], pr[2] do
					local pos = Position(c.x + dx, c.y + dy, c.z)
					local t = Tile(pos)
					for _, it in ipairs(t and t:getItems() or {}) do
						if table.contains(ids, it:getId()) then
							it:setActionId(aid)
							it:setAttribute(ITEM_ATTRIBUTE_DESCRIPTION, desc)
							table.insert(out, pos)
						end
					end
				end
			end
		end
	end
	return out
end

function M.tagGathering()
	M.saltStones = M.tagAround(D.SALT_FROM, D.SALT_STONES, M.SALT_AID,
		"A stone crusted white with salt. Something has licked one side of it smooth.")
	M.reedBeds = M.tagAround(D.REED_FROM, D.REED_PLANTS, M.REED_AID,
		"Tall swamp reed, thick at the water's edge. A bunch could be cut from it.")
	return #M.saltStones, #M.reedBeds
end

local function freeNear(c, r)
	for d = 0, r do
		for dx = -d, d do
			for dy = -d, d do
				if math.max(math.abs(dx), math.abs(dy)) == d then
					local q = Position(c.x + dx, c.y + dy, c.z)
					local t = Tile(q)
					if t and t:getGround() and t:isWalkable(false, true, false, false, false) and not t:getTopCreature()
						and not t:hasFlag(TILESTATE_PROTECTIONZONE) and not t:hasFlag(TILESTATE_FLOORCHANGE) then
						return q
					end
				end
			end
		end
	end
end

function M.wildOf(key)
	for id, k in pairs(M.wild) do
		if k == key and Monster(id) then
			return Monster(id)
		end
	end
end

-- the yearling at the edge of the Grazing Downs (another one comes a while after one is gentled)
function M.placeYearling()
	if M.wildOf("grazer_yearling") or os.time() < (M.yearlingBack or 0) then
		return M.wildOf("grazer_yearling")
	end
	local a = D.YEARLING_AT
	local c = WorldPoints and WorldPoints[a[1]]
	local at = c and freeNear(Position(c.x + a[2], c.y + a[3], c.z), 4)
	local y = at and Game.createMonster(D.WILD.grazer_yearling.beast, at, false, true)
	if y then
		M.wild[y:getId()] = "grazer_yearling"
	end
	return y
end

-- the steer comes down to drink at dusk and goes back up at dawn (Floor 2's evening, scripts/spirebound/floor2_evening.lua)
function M.steerClock(night)
	local s = M.wildOf("hornwater_steer")
	if night and not s and not M.steerGentled then
		local c = WorldPoints and WorldPoints.f2_dusk_drink
		local at = c and freeNear(Position(c.x, c.y, c.z), 5)
		s = at and Game.createMonster(D.WILD.hornwater_steer.beast, at, false, true)
		if s then
			M.wild[s:getId()] = "hornwater_steer"
			for _, p in ipairs(Game.getSpectators(at, false, true, 12, 12, 12, 12)) do
				p:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Dusk: a big steer with long, swept horns comes down to the Hornwater to drink.")
			end
		end
	elseif not night then
		M.steerGentled = nil
		if s then
			s:getPosition():sendMagicEffect(CONST_ME_POFF)
			M.wild[s:getId()] = nil
			s:remove()
		end
	end
	return M.wildOf("hornwater_steer")
end

function M.isDusk()
	if M.testDusk ~= nil then
		return M.testDusk
	end
	return SpireF2Evening and SpireF2Evening.isNight() or false
end

local wildClock = GlobalEvent("SpireMountsWildClock")
function wildClock.onThink(interval)
	if M.ridingOpen() then
		pcall(M.placeYearling)
		pcall(M.steerClock, M.isDusk())
	end
	return true
end
wildClock:interval(15000)
wildClock:register()

local wildStart = GlobalEvent("SpireMountsWildStartup")
function wildStart.onStartup()
	local salt, reed = M.tagGathering()
	logger.info("[Spirebound] mounts: {} salt stones on the Bone Mesa, {} reed beds at the Hornwater", salt, reed)
	return true
end
wildStart:register()
