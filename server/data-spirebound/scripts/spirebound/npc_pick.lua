-- NF1 (Jay's first night run, 2026-12-06): neighbouring shopkeepers answered together. Every NPC within hearing
-- answered one "hi", and one "trade" then opened every greeted NPC's shop, the last window hiding the first: a new
-- player standing at Alchemist Ivo could see only Tailor Quill's goods. Fixed once, for every NPC, in the shared NPC
-- code (the engine's NpcHandler), not NPC by NPC:
--   * a greeting is a bid: every NPC that would answer it bids, and a moment later one of them answers;
--   * saying an NPC's name ("hi ivo", "hi alchemist") picks that one;
--   * otherwise a player already talking to an NPC within reach is not picked up by another one;
--   * otherwise the NPCs within reach (2 tiles: beside the player, or across a counter) come first, and among them
--     the one the player faces answers, failing that the nearest; ties go by name, the same every time;
--   * only when nobody is within reach does the one faced further off answer, failing that the nearest.
-- NR (night run 2026-12-23): the facing rule used to come first however far away the NPC stood: a tester right
-- beside Taskmaster Rhen, facing east, was answered by Bounty Warden Cass four tiles off, and Guildwarden Sela took
-- greetings meant for Banker Ansel the same way. And a conversation left open with an NPC four tiles off (Sela,
-- from Ansel's counter) kept every "hi" unanswered: now it only holds when that NPC is within reach.
--   * the one who answers takes the conversation over: other NPCs nearby let the player go (and close their shop
--     window), so a "trade" only ever opens one shop.
-- NPCs that speak up unasked (voices, a greeting when you walk up) do not go through greetings and are unchanged.

SpireNpcPick = SpireNpcPick or { bids = {}, handlers = {}, listeners = {}, tradeListeners = {} }
local P = SpireNpcPick
P.DELAY_MS = 40   -- long enough for every NPC in hearing to hear the same words (they hear them in one go)
P.HEAR = 7        -- how far to look for NPCs that may be talking to the player (an NPC hears 4 tiles, and walks)
P.REACH = 2       -- beside the player, or across a counter: the NPC a player stands at to talk

local FACING = {
	[DIRECTION_NORTH] = { 0, -1 }, [DIRECTION_EAST] = { 1, 0 }, [DIRECTION_SOUTH] = { 0, 1 }, [DIRECTION_WEST] = { -1, 0 },
}

-- Pure: the words of an NPC's name a player may say to pick it (three letters or more)
function P.nameWords(name)
	local out = {}
	for w in tostring(name or ""):lower():gmatch("%a+") do
		if #w >= 3 and w ~= "the" then
			out[#out + 1] = w
		end
	end
	return out
end

-- Pure: does the message name this NPC (a whole word of its name)?
function P.named(message, name)
	local said = {}
	for w in tostring(message or ""):lower():gmatch("%a+") do
		said[w] = true
	end
	for _, w in ipairs(P.nameWords(name)) do
		if said[w] then
			return true
		end
	end
	return false
end

local function closer(a, b, px, py)
	local da = math.max(math.abs(a.x - px), math.abs(a.y - py))
	local db = math.max(math.abs(b.x - px), math.abs(b.y - py))
	if da ~= db then
		return da < db
	end
	local ea = (a.x - px) ^ 2 + (a.y - py) ^ 2
	local eb = (b.x - px) ^ 2 + (b.y - py) ^ 2
	if ea ~= eb then
		return ea < eb
	end
	return a.name < b.name
end

local function best(list, px, py)
	local pick
	for _, c in ipairs(list) do
		if not pick or closer(c, pick, px, py) then
			pick = c
		end
	end
	return pick
end

local function reach(c, px, py)
	return math.max(math.abs(c.x - px), math.abs(c.y - py)) <= P.REACH
end

-- Pure: which candidate answers. cands = { { name, x, y }, ... } (the NPCs that would answer the greeting); the player
-- stands at (px, py) facing `dir`; busy = the player is already talking to another NPC nearby: true (within reach), or
-- a list of where those NPCs stand ({ x, y }), which holds only for one within reach; others = names of NPCs nearby
-- that did not hear it. Returns the chosen candidate and why ("named", "facing", "nearest"), or nil and "busy" or
-- "elsewhere" (the player named an NPC who is too far away to hear: the neighbours stay quiet).
function P.choose(px, py, dir, message, cands, busy, others)
	local named = {}
	for _, c in ipairs(cands) do
		if P.named(message, c.name) then
			named[#named + 1] = c
		end
	end
	if #named > 0 then
		return best(named, px, py), "named"
	end
	for _, name in ipairs(others or {}) do
		if P.named(message, name) then
			return nil, "elsewhere"
		end
	end
	if type(busy) == "table" then
		local held = false
		for _, c in ipairs(busy) do
			held = held or reach(c, px, py)
		end
		busy = held
	end
	if busy then
		return nil, "busy"
	end
	local near = {}
	for _, c in ipairs(cands) do
		if reach(c, px, py) then
			near[#near + 1] = c
		end
	end
	if #near > 0 then
		cands = near
	end
	local f = FACING[dir]
	if f then
		local ahead = {}
		for _, c in ipairs(cands) do
			local along = (c.x - px) * f[1] + (c.y - py) * f[2]
			local side = math.abs((c.x - px) * f[2] - (c.y - py) * f[1])
			if along > 0 and side <= along then
				ahead[#ahead + 1] = c
			end
		end
		if #ahead > 0 then
			return best(ahead, px, py), "facing"
		end
	end
	return best(cands, px, py), "nearest"
end

-- Pure: should a "hi" to an NPC the player is still talking to start the talk over? First-hours playtest 2026-12-22:
-- Registrar Maelis and Banker Tolliver "ignored hi". They had not: a talk left open (the player walked a step off, or
-- said "bye" in the ordinary chat, which an open talk does not hear: it listens only in the NPCs tab) kept every new
-- "hi" in the ordinary chat unanswered. Now a "hi" from within reach starts over, and a "bye" in the ordinary chat
-- ends the talk; from further off the open talk is left alone.
function P.restart(npcPos, playerPos)
	return reach(npcPos, playerPos.x, playerPos.y)
end

-- Pure: is the message a greeting ("hi", "hello ivo") or a goodbye ("bye", "farewell")? nil otherwise
function P.greetOrBye(msg)
	local first = tostring(msg or ""):lower():match("^%s*(%a+)")
	if first == "hi" or first == "hello" then
		return "greet"
	elseif first == "bye" or first == "farewell" then
		return "bye"
	end
end

-- the NPCs near a player (creatures that are NPCs, within P.HEAR tiles on the same floor)
local function npcsNear(pos)
	local out = {}
	for _, c in ipairs(Game.getSpectators(pos, false, false, P.HEAR, P.HEAR, P.HEAR, P.HEAR) or {}) do
		if c:isNpc() and c:getPosition().z == pos.z then
			local n = Npc(c:getId())
			if n then
				out[#out + 1] = n
			end
		end
	end
	return out
end

function P.resolve(pid)
	local b = P.bids[pid]
	P.bids[pid] = nil
	local player = Player(pid)
	if not b or not player then
		return
	end
	local pos = player:getPosition()
	local cands, bidder = {}, {}
	for _, e in ipairs(b.list) do
		local n = Npc(e.id)
		if n and not bidder[e.id] then
			local np = n:getPosition()
			bidder[e.id] = true
			cands[#cands + 1] = { name = n:getName(), x = np.x, y = np.y, npc = n, handler = e.handler }
		end
	end
	local near = npcsNear(pos)
	local busy, others = {}, {}
	for _, n in ipairs(near) do
		if not bidder[n:getId()] then
			others[#others + 1] = n:getName()
			if n:isInteractingWithPlayer(player) then
				local np = n:getPosition()
				busy[#busy + 1] = { x = np.x, y = np.y }
			end
		end
	end
	local pick, why = P.choose(pos.x, pos.y, player:getDirection(), b.message, cands, busy, others)
	for _, fn in pairs(P.listeners) do
		pcall(fn, player, pick and pick.name or nil, #cands, why)
	end
	if not pick then
		return
	end
	b.greet(pick.handler, pick.npc, player, b.message)
	-- one conversation at a time: the others nearby let go (and close their shop window)
	for _, n in ipairs(near) do
		if n:getId() ~= pick.npc:getId() and n:isInteractingWithPlayer(player) then
			local h = P.handlers[n:getId()]
			if h and h.removeInteraction then
				h:removeInteraction(n, player)
			else
				n:removePlayerInteraction(player)
			end
		end
	end
end

function P.install()
	if P.installed or not NpcHandler or type(NpcHandler.onGreet) ~= "function" then
		return P.installed == true
	end
	P.installed = true
	local onGreet, onSay, onTrade = NpcHandler.onGreet, NpcHandler.onSay, NpcHandler.onTradeRequest
	function NpcHandler:onSay(npc, player, msgtype, msg)
		P.handlers[npc:getId()] = self
		if self:checkInteraction(npc, player) and P.restart(npc:getPosition(), player:getPosition()) then
			local word = P.greetOrBye(msg)
			if word == "greet" then
				self:removeInteraction(npc, player) -- start over, quietly: the greeting says hello again
			elseif word == "bye" and msgtype ~= TALKTYPE_PRIVATE_PN then
				self:unGreet(npc, player) -- a goodbye in the ordinary chat ends the talk too
				return
			end
		end
		return onSay(self, npc, player, msgtype, msg)
	end
	function NpcHandler:onGreet(npc, player, message)
		P.handlers[npc:getId()] = self
		if self:checkInteraction(npc, player) or not npc:isInTalkRange(player:getPosition(), self:getTalkRange()) then
			return
		end
		local pid = player:getId()
		local b = P.bids[pid]
		if not b then
			b = { list = {}, message = message, greet = onGreet }
			P.bids[pid] = b
			addEvent(P.resolve, P.DELAY_MS, pid)
		end
		b.list[#b.list + 1] = { handler = self, id = npc:getId() }
		return true
	end
	function NpcHandler:onTradeRequest(npc, player, message)
		local r = onTrade(self, npc, player, message)
		if r then
			for _, fn in pairs(P.tradeListeners) do
				pcall(fn, player, npc:getName())
			end
		end
		return r
	end
	logger.info("[Spirebound] NPCs: one answers a greeting (NF1)")
	return true
end

-- the floors whose NPCs the tests and /rv npcspot check (Floor 2 opened 2026-12-07)
P.FLOORS = { [1] = true, [2] = true }

-- (for the tests and the test server's /rv npcspot) -- every NPC on the given floors (default Floor 1) with its home:
-- the map's NPCs at their spawn's centre (world/spirebound-npc.xml), and the people put out at start-up by script
-- (Highrest's, scripts/spirebound/highrest_people.lua, and Hearthgate's townsfolk, townlife.lua) where they were put.
-- Staff inside player houses are left out: nobody stands in a house to shop.
function P.homes()
	local homes = {}
	local f = io.open(DATA_DIRECTORY .. "/world/spirebound-npc.xml", "r")
	if f then
		local text = f:read("*a")
		f:close()
		for cx, cy, cz, name in text:gmatch('<npc centerx="(%d+)" centery="(%d+)" centerz="(%d+)"[^>]*>%s*<npc name="([^"]+)"') do
			homes[name] = homes[name] or Position(tonumber(cx), tonumber(cy), tonumber(cz))
		end
	end
	for _, placed in ipairs({ SpireHighrest and SpireHighrest.placed or {}, SpireTownlife and SpireTownlife.placed or {} }) do
		for name, pos in pairs(placed) do
			homes[name] = homes[name] or Position(pos.x, pos.y, pos.z)
		end
	end
	return homes
end

function P.townNpcs(floors)
	floors = floors or { [1] = true }
	local out = {}
	for name, home in pairs(P.homes()) do
		local n = Npc(name)
		if n and floors[Floors.at(home)] then
			out[#out + 1] = { name = name, pos = n:getPosition(), home = home }
		end
	end
	table.sort(out, function(x, y) return x.name < y.name end)
	return out
end

-- (test server only, /rv npcspot) every NPC on those floors back on its home tile, so the list of pairs is the same
-- from one test to the next however they have wandered
function P.sendHome(floors)
	for _, x in ipairs(P.townNpcs(floors)) do
		local n = Npc(x.name)
		if n and n:getPosition() ~= x.home then
			n:teleportTo(x.home, true)
		end
	end
end

-- Where a player would stand to talk to NPC A (next to it, or two tiles away across a counter) where NPC B hears them
-- too (the engine's own hearing check), and the direction that faces A. Nearest tile first, then a fixed order.
function P.spotNear(a, b)
	local aPos = a:getPosition()
	for r = 1, 2 do
		local ring = {}
		for dx = -r, r do
			for dy = -r, r do
				if math.max(math.abs(dx), math.abs(dy)) == r then
					ring[#ring + 1] = { dx, dy }
				end
			end
		end
		table.sort(ring, function(u, v)
			local du, dv = u[1] ^ 2 + u[2] ^ 2, v[1] ^ 2 + v[2] ^ 2
			if du ~= dv then
				return du < dv
			end
			return u[1] * 10 + u[2] < v[1] * 10 + v[2]
		end)
		for _, d in ipairs(ring) do
			local spot = Position(aPos.x + d[1], aPos.y + d[2], aPos.z)
			local t = Tile(spot)
			if t and t:isWalkable(false, false, false, false, true) and not t:getHouse() and a:isInTalkRange(spot) and b:isInTalkRange(spot) then
				local fx, fy = -d[1], -d[2] -- facing A
				local dir
				if math.abs(fx) >= math.abs(fy) then
					dir = fx > 0 and DIRECTION_EAST or DIRECTION_WEST
				else
					dir = fy > 0 and DIRECTION_SOUTH or DIRECTION_NORTH
				end
				return spot, dir
			end
		end
	end
	return nil
end

function P.floor1Npcs()
	return P.townNpcs({ [1] = true })
end

-- every pair where a player talking to A is heard by B too, with the spot they'd stand on (default Floor 1)
function P.npcPairs(floors)
	local list, pairs_ = P.townNpcs(floors), {}
	for _, a in ipairs(list) do
		for _, b in ipairs(list) do
			if a.name ~= b.name and a.pos.z == b.pos.z and a.pos:getDistance(b.pos) <= 9 then
				local na, nb = Npc(a.name), Npc(b.name)
				local spot, dir = nil, nil
				if na and nb then
					spot, dir = P.spotNear(na, nb)
				end
				if spot then
					pairs_[#pairs_ + 1] = { a = a, b = b, spot = spot, dir = dir }
				end
			end
		end
	end
	return pairs_
end

function P.floor1Pairs()
	return P.npcPairs({ [1] = true })
end

local startup = GlobalEvent("SpireNpcPickStartup")
function startup.onStartup()
	P.install()
	return true
end
startup:register()

local login = CreatureEvent("SpireNpcPickLogin")
function login.onLogin(player)
	P.install() -- in case the NPC library was not ready at startup
	return true
end
login:register()
