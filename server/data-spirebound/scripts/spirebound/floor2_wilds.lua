-- Floor 2's garrison, named elites and rare roamers (roadmap HL7). Numbers and names: tools/floor2_monsters.py
-- (lib/spirebound/floor2_data.lua). Everything here is placed by script, not by the map, so the map tasks (HL1, HL2,
-- HL4) can move the grounds and the labyrinth freely: places come from the map's own named points (the labyrinth's
-- stairs) and monster spots (SpireWilds).
--   Garrison: a Hornguard and a Hornguard Slinger at each of the labyrinth's stairs (sentries), back 6 minutes after
--             they fall.
--   Elites:   Greymane, the Hive Regent and Scarback, each at the deepest monster spot of its ground (furthest from
--             the gate), back 15 minutes after a kill, like Floor 1's elites.
--   Roamers:  once Floor 2 is open, one of the Old Bellwether and Sunscale comes out every 30-50 minutes on one of its
--             grounds for 15 minutes; sightings, kills and its escape are told to the server like Floor 1's (AD4).
dofile(DATA_DIRECTORY .. "/lib/spirebound/floor2_data.lua")
local D = SpireFloor2Data
local R = SpireRoamers
local W = SpireF2Wilds or { slots = {}, roamer = nil }
SpireF2Wilds = W

local CHECK_MS = 20 * 1000

local function free(pos)
	local t = Tile(pos)
	return t and t:getGround() and not t:hasProperty(CONST_PROP_BLOCKSOLID) and not t:hasFlag(TILESTATE_FLOORCHANGE)
		and not t:hasFlag(TILESTATE_TELEPORT) and not t:hasFlag(TILESTATE_PROTECTIONZONE) and t:getCreatureCount() == 0
end

-- Two free tiles 2-3 steps from a labyrinth stair (never on the stair itself)
function W.postSpots(c)
	local out = {}
	for r = 2, 3 do
		for dx = -r, r do
			for dy = -r, r do
				if math.max(math.abs(dx), math.abs(dy)) == r then
					local p = Position(c.x + dx, c.y + dy, c.z)
					if #out < 2 and free(p) then
						table.insert(out, p)
					end
				end
			end
		end
	end
	return out
end

-- Pure: the spot of a ground furthest from its gate (the deepest place). spots = { {x, y, z} }, gate = {x, y} or nil.
function W.deepest(spots, gate)
	if #spots == 0 then
		return nil
	end
	if not gate then
		return spots[1]
	end
	local best, far = -1, nil
	for _, s in ipairs(spots) do
		local d = math.max(math.abs(s.x - gate.x), math.abs(s.y - gate.y))
		if d > best then
			best, far = d, s
		end
	end
	return far
end

local function place(name, pos)
	local m = Game.createMonster(name, pos, true, false)
	if m then
		m:getPosition():sendMagicEffect(CONST_ME_TELEPORT)
	end
	return m
end

-- Slots: { key, name, where = function() -> Position, respawn = seconds, cid, deadAt }
local function addSlot(key, name, where, respawn)
	if not W.slots[key] then
		W.slots[key] = { key = key, name = name, where = where, respawn = respawn }
	end
	return W.slots[key]
end

-- Fill a slot if its monster is gone and its wait is over. Returns the monster when one was placed.
function W.fill(slot, now)
	local m = slot.cid and Creature(slot.cid)
	if m then
		return nil
	end
	if slot.cid and not slot.deadAt then
		slot.deadAt = now -- noticed it gone (killed): the wait starts now
	end
	if slot.deadAt and now - slot.deadAt < slot.respawn then
		return nil
	end
	local pos = slot.where()
	if not pos then
		return nil
	end
	m = place(slot.name, pos)
	if m then
		slot.cid, slot.deadAt = m:getId(), nil
	end
	return m
end

function W.setupSlots()
	for _, post in ipairs(D.garrisonPosts) do
		if WorldPoints[post] then
			for i, name in ipairs(D.garrison) do
				addSlot("garrison:" .. post .. ":" .. i, name, function()
					local spots = W.postSpots(WorldPoints[post])
					return spots[i] or spots[1]
				end, D.garrisonRespawn)
			end
		end
	end
	for _, e in ipairs(D.elites) do
		addSlot("elite:" .. e.name, e.name, function()
			local g = R.ground(e.ground)
			if not g then
				return nil
			end
			local gate = WorldPoints["gate_" .. e.ground]
			local s = W.deepest(R.spots(e.ground), gate)
			return s and Position(s.x, s.y, s.z) or nil
		end, D.eliteRespawn)
	end
end

local function tick()
	local now = os.time()
	for _, slot in pairs(W.slots) do
		W.fill(slot, now)
	end
	addEvent(tick, CHECK_MS)
end

-- ------------------------------------------------------------------ roamers

function W.roamerByName(name)
	for _, r in ipairs(D.roamers) do
		if r.name == name or r.id == name or r.name:lower() == tostring(name):lower() then
			return r
		end
	end
end

local roamerTimer = nil
local function schedule(seconds)
	if roamerTimer then
		stopEvent(roamerTimer)
	end
	local lo, hi = D.roamerEvery[1], D.roamerEvery[2]
	roamerTimer = addEvent(function()
		roamerTimer = nil
		W.spawnNext()
	end, (seconds or math.random(lo, hi)) * 1000)
end

local function removeRoamer(cur)
	for _, cid in ipairs(cur.guards or {}) do
		local g = Creature(cid)
		if g then
			g:getPosition():sendMagicEffect(CONST_ME_POFF)
			g:remove()
		end
	end
	local m = Creature(cur.cid)
	if m then
		m:getPosition():sendMagicEffect(CONST_ME_POFF)
		m:remove()
	end
end

local function watch()
	local cur = W.roamer
	if not cur then
		return
	end
	local m = Creature(cur.cid)
	if not m then
		W.roamer = nil
		return
	end
	if os.time() - cur.at >= D.roamerStays then
		removeRoamer(cur)
		W.roamer = nil
		Game.broadcastMessage(R.goneLine(cur.roamer), MESSAGE_EVENT_ADVANCE)
		schedule()
		return
	end
	if not cur.seen then
		local pos = m:getPosition()
		for _, p in ipairs(Game.getSpectators(pos, false, true, 7, 7, 7, 7)) do
			if p:getPosition().z == pos.z then
				cur.seen = p:getName()
				R.say("roamer_seen", nil, cur.roamer.name, R.groundTitle(cur.ground))
				break
			end
		end
	end
	addEvent(watch, 2000)
end

-- Bring a Floor 2 roamer out (name or id; ground and spot at random unless pos is given). Returns the monster or nil, why.
function W.spawnRoamer(id, pos)
	local r = W.roamerByName(id)
	if not r then
		return nil, "no such Floor 2 roamer"
	end
	if W.roamer and Creature(W.roamer.cid) then
		return nil, W.roamer.roamer.name .. " is already out"
	end
	local gid
	if not pos then
		local grounds = {}
		for _, g in ipairs(r.grounds) do
			if #R.spots(g) > 0 then
				table.insert(grounds, g)
			end
		end
		if #grounds == 0 then
			return nil, "no spot for " .. r.name
		end
		gid = grounds[math.random(#grounds)]
		local spots = R.spots(gid)
		local s = spots[math.random(#spots)]
		pos = Position(s.x, s.y, s.z)
	end
	gid = gid or R.groundAt(pos)
	local m = Game.createMonster(r.name, pos, true, true)
	if not m then
		return nil, "could not place " .. r.name
	end
	local cur = { roamer = r, cid = m:getId(), ground = gid or "?", at = os.time(), guards = {} }
	for _, g in ipairs(r.guards or {}) do
		for _ = 1, g.count do
			local gm = Game.createMonster(g.name, pos, true, false)
			if gm then
				table.insert(cur.guards, gm:getId())
			end
		end
	end
	W.roamer = cur
	pos:sendMagicEffect(CONST_ME_TELEPORT)
	logger.info("[Spirebound] Floor 2 roamer {} out in {} at {}", r.name, gid or "?", pos:toString())
	addEvent(watch, 2000)
	return m
end

function W.spawnNext()
	if not Floors.isOpen(2) then
		schedule() -- nobody can reach Floor 2 yet: try again later
		return
	end
	local r = D.roamers[math.random(#D.roamers)]
	local m, why = W.spawnRoamer(r.id)
	if not m then
		logger.warn("[Spirebound] Floor 2 roamer: {}", why or "?")
		schedule()
	end
end

local death = CreatureEvent("SpireF2RoamerDeath")
function death.onDeath(creature, corpse, killer, mostDamageKiller)
	local r = W.roamerByName(creature:getName())
	if not r then
		return true
	end
	local cur = W.roamer
	local gid = cur and cur.cid == creature:getId() and cur.ground or nil
	if cur and cur.cid == creature:getId() then
		W.roamer = nil
		schedule()
	end
	if corpse and corpse:isContainer() then
		local plat, gold = R.coins(r.purse)
		if plat > 0 then corpse:addItem(3035, plat) end
		if gold > 0 then corpse:addItem(3031, gold) end
	end
	local players = {}
	for cid in pairs(creature:getDamageMap()) do
		local p = Player(cid)
		if p then
			table.insert(players, p)
		end
	end
	if #players == 0 then
		return true
	end
	R.say("roamer_killed", players, r.name, gid and R.groundTitle(gid) or nil)
	for _, p in ipairs(players) do
		if SpireDiscoveries and SpireDiscoveries.mark then
			SpireDiscoveries.mark(p, "roamer", r.id)
		end
		if R.creditKill(p, r) and SpireFinds and SpireFinds.announce then
			local name, item = p:getName(), r.keepsakeName
			addEvent(function() SpireFinds.announce("rare_weapon", { Player(name) or name }, item, nil) end,
				((SpireFinds.GAP or 20) + 1) * 1000)
		end
	end
	return true
end
death:register()

local startup = GlobalEvent("SpireFloor2WildsStartup")
function startup.onStartup()
	if not WorldPoints["f2_temple"] then
		return true -- no Floor 2 map
	end
	if SpireDiscoveries and SpireDiscoveries.register then
		for _, r in ipairs(D.roamers) do
			SpireDiscoveries.register("roamer", r.id, r.name, 2)
		end
	end
	W.setupSlots()
	addEvent(tick, 3000)
	schedule()
	return true
end
startup:register()

-- GM: /roamer2 list | /roamer2 <name> [here] | /roamer2 away
local gm = TalkAction("/roamer2")
function gm.onSay(player, words, param)
	param = param:gsub("^%s+", ""):gsub("%s+$", "")
	if param == "" or param == "list" then
		local cur = W.roamer
		local lines = { cur and string.format("Out now: %s in %s (%d s left).", cur.roamer.name, cur.ground, D.roamerStays - (os.time() - cur.at)) or "No Floor 2 roamer out." }
		for _, r in ipairs(D.roamers) do
			table.insert(lines, string.format("%s (levels %d-%d): %s", r.name, r.lo, r.hi, table.concat(r.grounds, ", ")))
		end
		player:showTextDialog(3507, table.concat(lines, "\n"))
		return false
	end
	if param == "away" then
		if W.roamer then
			W.roamer.at = os.time() - D.roamerStays
		end
		return false
	end
	local here = param:match("%s+here$")
	local name = param:gsub("%s+here$", "")
	local m, why = W.spawnRoamer(name, here and player:getPosition() or nil)
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, m and ("Roamer out: " .. m:getName() .. " at " .. m:getPosition():toString()) or why)
	return false
end
gm:separator(" ")
gm:groupType("god")
gm:register()
