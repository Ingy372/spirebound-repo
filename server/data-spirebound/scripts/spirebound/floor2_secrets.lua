-- Floor 2's twelve secrets in the game (roadmap HL6). Places: maps/floor2_secrets.py; names, riddles, rewards and the
-- rules' numbers: lib/spirebound/floor2_secrets.lua. Each is found by doing something at its place, and recorded through
-- SpireSecrets.trigger (the same path as a stepped-on secret: the find, the purse once per account, what you keep, the
-- announcement). GM notes: never copy what happens here into anything a player reads.
local F = SpireFloor2Secrets
local AID = { pegs = 47260, nestrope = 47261, stone = 47262, chime = 47263, mouth = 47264, fir = 47265,
	pictures = 47266, heap = 47267, plank = 47268 }
F.AID = AID
F.woke = F.woke or {}        -- what wakes (the nest, the listener, the wasps) -> when it last woke
F.kneeling = F.kneeling or {} -- player id -> { done = n, at = time }
F.strikes = F.strikes or {}   -- player id -> strike times
F.lamb = F.lamb or { state = "home" }

local function P(name)
	local p = WorldPoints["f2_" .. name]
	return p and Position(p.x, p.y, p.z) or nil
end

local function same(a, b)
	return a and b and a.x == b.x and a.y == b.y and a.z == b.z
end

local function say(player, text)
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, text)
end

-- the find, through the shared secrets path
function F.find(player, id)
	local s = SpireSecrets.get(id)
	if not s then
		return false
	end
	return SpireSecrets.trigger(player, s)
end

-- something that wakes at a find comes again only after F.REST seconds
local function wakes(key)
	local now = os.time()
	if F.woke[key] and now - F.woke[key] < F.REST then
		return false
	end
	F.woke[key] = now
	return true
end

local function spawn(name, pos, exact)
	local m = Game.createMonster(name, pos, not exact, exact == true)
	if m then
		m:getPosition():sendMagicEffect(CONST_ME_TELEPORT)
	end
	return m
end

-- ---------------------------------------------------------------- 1 Dry Cistern: a shovel on the cracked flagstone
function F.dig(player, toPosition)
	if not same(toPosition, P("secret_1")) then
		return nil
	end
	local entry = P("cistern_entry")
	toPosition:sendMagicEffect(CONST_ME_POFF)
	player:teleportTo(entry)
	entry:sendMagicEffect(CONST_ME_POFF)
	say(player, "The cracked flagstone tips up on your spade. Under it a dry shaft drops into the dark, a knotted rope down its side. You climb down.")
	F.find(player, "f2s1")
	return true
end

-- ---------------------------------------------------------------- 2 Strider Nest: a rope on the pegs in the tor
local function wakeNest()
	if not wakes("nest") then
		return
	end
	local c = P("nest")
	for _, d in ipairs({ { -1, -1 }, { 1, -1 }, { -1, 1 }, { 1, 1 } }) do
		spawn("Dust Strider", Position(c.x + d[1], c.y + d[2], c.z))
	end
end

function F.rope(player, toPosition)
	if same(toPosition, P("secret_2")) then
		local top = P("nest_top")
		player:teleportTo(top)
		top:sendMagicEffect(CONST_ME_POFF)
		say(player, "Your rope catches on the old iron pegs. You haul yourself up the rock face onto the top of the tor. Straw, bones, and a hiss from the nest...")
		F.find(player, "f2s2")
		wakeNest()
		return true
	end
	if same(toPosition, P("nest_rope")) then
		return F.climbDown(player)
	end
	return nil
end

function F.climbDown(player)
	local foot = P("nest_foot")
	player:teleportTo(foot)
	foot:sendMagicEffect(CONST_ME_POFF)
	say(player, "You climb back down the rope and the iron pegs.")
	return true
end

-- ---------------------------------------------------------------- 3 Kneeling Stones: the worn stones, 1 to 5
local function touchStone(player, item)
	local k = item:getCustomAttribute("hollows")
	if not k then
		return false
	end
	local pid = player:getId()
	local st = F.kneeling[pid]
	if st and os.time() - st.at > F.KNEEL_WINDOW then
		st = nil
	end
	local done, finished = F.kneel(st and st.done or 0, k)
	item:getPosition():sendMagicEffect(done > 0 and CONST_ME_MAGIC_GREEN or CONST_ME_POFF)
	if finished then
		F.kneeling[pid] = nil
		local c = P("secret_3")
		c:sendMagicEffect(CONST_ME_HOLYAREA or CONST_ME_MAGIC_BLUE)
		say(player, "As your palm leaves the fifth stone, the whole ring hums, low, like many people kneeling at once.")
		F.find(player, "f2s3")
	elseif done > 0 then
		F.kneeling[pid] = { done = done, at = (st and st.at) or os.time() }
		say(player, "You lay your palm in the worn hollow. The stone is warm.")
	else
		F.kneeling[pid] = nil
		say(player, "You lay your palm on the stone. Nothing. The ring feels further away than before.")
	end
	return true
end

-- ---------------------------------------------------------------- 4 Lost Lamb: walk beside it to its herd's bones
local L = F.lamb

local function lambNpc()
	return L.id and Npc(L.id) or nil
end

-- the lamb's way from where it stands to the dell: a breadth-first search over the walkable tiles round both
local function lambPath(from, to)
	local x1, x2 = math.min(from.x, to.x) - 12, math.max(from.x, to.x) + 12
	local y1, y2 = math.min(from.y, to.y) - 12, math.max(from.y, to.y) + 12
	local function key(x, y) return x * 4096 + y end
	local prev, queue, head = { [key(from.x, from.y)] = false }, { { from.x, from.y } }, 1
	while head <= #queue do
		local x, y = queue[head][1], queue[head][2]
		head = head + 1
		if x == to.x and y == to.y then
			local path = {}
			local k = key(x, y)
			while prev[k] do
				table.insert(path, 1, Position(math.floor(k / 4096), k % 4096, from.z))
				k = prev[k]
			end
			return path
		end
		for _, d in ipairs({ { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 } }) do
			local nx, ny = x + d[1], y + d[2]
			if nx >= x1 and nx <= x2 and ny >= y1 and ny <= y2 and prev[key(nx, ny)] == nil then
				local t = Tile(Position(nx, ny, from.z))
				if t and t:isWalkable(true, false, true, true, false) then
					prev[key(nx, ny)] = key(x, y)
					table.insert(queue, { nx, ny })
				end
			end
		end
	end
	return nil
end
F.lambPath = lambPath

local function placeLamb()
	local n = lambNpc()
	if n then
		n:remove()
	end
	L.id, L.state, L.follower, L.path, L.alone = nil, "home", nil, nil, 0
	local home = P("lamb_home")
	if not home then
		return
	end
	local npc = Game.createNpc(F.LAMB, home, false, true)
	if npc then
		L.id = npc:getId()
	end
end
F.placeLamb = placeLamb

local function near(a, b, r)
	return a.z == b.z and math.abs(a.x - b.x) <= r and math.abs(a.y - b.y) <= r
end

-- one beat of the lamb: every F.LAMB_STEP_MS
function F.lambBeat()
	local npc = lambNpc()
	if L.state == "gone" then
		if os.time() >= (L.back or 0) then
			placeLamb()
		end
		return
	end
	if not npc then
		placeLamb()
		return
	end
	local here = npc:getPosition()
	local f = L.follower and Player(L.follower)
	if L.state == "home" then
		for _, c in ipairs(Game.getSpectators(here, false, true, 1, 1, 1, 1)) do
			if c:isPlayer() then
				L.path = lambPath(here, P("lamb_dell"))
				if L.path then
					L.state, L.follower, L.alone = "walking", c:getId(), 0
					npc:say("Baa?", TALKTYPE_SAY)
				end
				return
			end
		end
		if math.random(1, 40) == 1 then
			npc:say("Baaaa...", TALKTYPE_SAY)
		end
		return
	end
	-- walking: only while its follower is close
	if not f or not near(f:getPosition(), here, F.LAMB_NEAR) then
		L.alone = L.alone + F.LAMB_STEP_MS / 1000
		if L.alone >= F.LAMB_ALONE then
			npc:say("Baaa...", TALKTYPE_SAY)
			placeLamb()
		end
		return
	end
	L.alone = 0
	local nxt = L.path and L.path[1]
	if not nxt then
		-- at the dell: its herd's bones
		here:sendMagicEffect(CONST_ME_MAGIC_GREEN)
		say(f, "The lamb noses among the old bones in the hollow, lies down beside them and goes quiet. Somewhere a bell you cannot see rings once.")
		F.find(f, "f2s4")
		npc:remove()
		L.id, L.state, L.back = nil, "gone", os.time() + 120
		return
	end
	local t = Tile(nxt)
	if t and t:getTopCreature() then
		return -- someone stands in its way: it waits
	end
	table.remove(L.path, 1)
	npc:teleportTo(nxt, true)
end

-- ---------------------------------------------------------------- 5 Rotten Lip: step out onto it
local lip = MoveEvent()
function lip.onStepIn(creature, item, position, fromPosition)
	local player = creature:getPlayer()
	if not player then
		return true
	end
	local land = P("lip_landing")
	local dmg = F.fallDamage(player:getMaxHealth(), player:getHealth())
	position:sendMagicEffect(CONST_ME_POFF)
	player:teleportTo(land)
	land:sendMagicEffect(CONST_ME_WATERSPLASH or CONST_ME_LOSEENERGY)
	if dmg > 0 then
		player:addHealth(-dmg)
	end
	say(player, "The rotten lip crumbles under your boots! You fall with it, crash into the pool and drag yourself out onto the shore.")
	F.find(player, "f2s5")
	return true
end
lip:type("stepin")

-- ---------------------------------------------------------------- 6 Bone Chime: struck three times
local function strike(player, item)
	local pid = player:getId()
	local times, rang = F.strike(F.strikes[pid], os.time())
	F.strikes[pid] = times
	item:getPosition():sendMagicEffect(CONST_ME_SOUND_WHITE or CONST_ME_POFF)
	if not rang then
		say(player, "Clonk. The long bones knock together and swing.")
		return true
	end
	say(player, "Clonk... clonk... CLONK. The whole chime rings out together, long and low, across the mesas. Far off, something answers.")
	F.find(player, "f2s6")
	local l = P("chime_listener")
	if l and wakes("chime") then
		addEvent(function()
			spawn("Mesa Wyrmling", l)
		end, 2500)
	end
	return true
end

-- ---------------------------------------------------------------- 7 Hollow Bull: crawl in through the bone pile
local function crawl(player, item)
	local inside, outside = P("bull_inside"), P("bull_outside")
	local here = player:getPosition()
	if here.x > item:getPosition().x then -- (the mouth is the ribs' west end: east of it is inside)
		player:teleportTo(outside)
		say(player, "You crawl back out between the teeth.")
		return true
	end
	player:teleportTo(inside)
	inside:sendMagicEffect(CONST_ME_POFF)
	say(player, "You squeeze in through the bone pile, between teeth as long as your arm, into the dark of the ribs. Something in there starts to hum.")
	F.find(player, "f2s7")
	if wakes("bull") then
		local nest = P("bull_nest")
		for _, d in ipairs({ { 0, -1 }, { 0, 1 }, { -1, 1 } }) do
			spawn("Blight Wasp", Position(nest.x + d[1], nest.y + d[2], nest.z), true)
		end
	end
	return true
end

-- ---------------------------------------------------------------- 8 Barn Pedlar: placed at start-up (npc/f2_pedlar.lua)
local function placePedlar()
	local p = P("pedlar")
	if not p then
		return
	end
	for _, c in ipairs(Game.getSpectators(p, false, false, 1, 1, 1, 1)) do
		if c:isNpc() and c:getName() == F.PEDLAR then
			return
		end
	end
	Game.createNpc(F.PEDLAR, p, false, true)
end

-- the pedlar's first sale to you is the find (npc/f2_pedlar.lua calls this)
function F.sold(player)
	F.find(player, "f2s8")
end

-- ---------------------------------------------------------------- 9 Blazed Firs: wait beside the last one
local COMPASS = { [-1] = { [-1] = "north-west", [0] = "west", [1] = "south-west" },
	[0] = { [-1] = "north", [0] = "here", [1] = "south" }, [1] = { [-1] = "north-east", [0] = "east", [1] = "south-east" } }
local function way(a, b)
	local dx, dy = b.x - a.x, b.y - a.y
	local sx = (math.abs(dx) * 2 < math.abs(dy)) and 0 or (dx > 0 and 1 or (dx < 0 and -1 or 0))
	local sy = (math.abs(dy) * 2 < math.abs(dx)) and 0 or (dy > 0 and 1 or (dy < 0 and -1 or 0))
	return COMPASS[sx][sy]
end

local function waitAtFir(player, item)
	if item:getCustomAttribute("blaze") ~= 5 then
		return false
	end
	local pid, at = player:getId(), player:getPosition()
	say(player, "You stand by the fir with the ringed blaze, and wait.")
	addEvent(function()
		local p = Player(pid)
		if not p then
			return
		end
		if not same(p:getPosition(), at) then
			say(p, "You did not wait. The bark stays as it is.")
			return
		end
		item:getPosition():sendMagicEffect(CONST_ME_POFF)
		say(p, "In the stillness you notice a seam in the bark below the ring. It is a little door, cut and fitted back. Behind it, wrapped in oilcloth, the blazer left something for whoever was patient.")
		F.find(p, "f2s9")
		if SpireMounts and SpireMounts.hartWait then -- (HL15: the Chime Hart, for someone who has rung the bone chime)
			SpireMounts.hartWait(p, at)
		end
	end, F.BLAZE_WAIT * 1000)
	return true
end

-- ---------------------------------------------------------------- 10 Herd Pictures: fire held to the wall
local TORCHES = { 2920, 2921, 2922, 2923, 2924, 2925, 2926 }
local function hasFire(player)
	for _, id in ipairs(TORCHES) do
		if player:getItemCount(id) > 0 then
			return true
		end
	end
	return false
end

local function pictures(player, item)
	if not hasFire(player) then
		say(player, "Your hand finds scratches and something smooth daubed on the rock, but it is far too dark to see what they are.")
		return true
	end
	item:getPosition():sendMagicEffect(CONST_ME_HITBYFIRE or CONST_ME_FIREAREA)
	say(player, "You hold your torch up to the rock. In the flicker a whole herd of long-horned beasts runs along the wall in red earth, with tiny climbers among them, going up.")
	F.find(player, "f2s10")
	return true
end

-- ---------------------------------------------------------------- 11 Fallen Colours: lift the fallen tent
local function lift(player, item)
	item:getPosition():sendMagicEffect(CONST_ME_POFF)
	say(player, "You heave the fallen canvas up on its broken pole. Folded under it, mildewed but whole, lie an army's colours.")
	F.find(player, "f2s11")
	return true
end

-- ---------------------------------------------------------------- 12 Creaking Plank: it creaks, and it comes up
local creak = MoveEvent()
function creak.onStepIn(creature, item, position, fromPosition)
	local player = creature:getPlayer()
	if player then
		say(player, "The plank under your foot creaks, loud and loose.")
	end
	return true
end
creak:type("stepin")

local function prise(player, item)
	if same(player:getPosition(), item:getPosition()) then
		say(player, "You are standing on it. Step off first.")
		return true
	end
	item:getPosition():sendMagicEffect(CONST_ME_POFF)
	say(player, "You prise up the creaking plank. Wedged between the ropes underneath is a little oilcloth bundle.")
	F.find(player, "f2s12")
	return true
end

-- ---------------------------------------------------------------- the actions
local ACTS = {
	[AID.nestrope] = function(player) return F.climbDown(player) end,
	[AID.stone] = touchStone,
	[AID.chime] = strike,
	[AID.mouth] = crawl,
	[AID.fir] = function(player, item)
		local k = item:getCustomAttribute("blaze")
		if k == 5 then
			return waitAtFir(player, item)
		end
		say(player, item:getAttribute(ITEM_ATTRIBUTE_DESCRIPTION) or "A fir.")
		return true
	end,
	[AID.pictures] = pictures,
	[AID.heap] = lift,
	[AID.plank] = prise,
}
local act = Action()
function act.onUse(player, item, fromPosition, target, toPosition, isHotkey)
	local fn = ACTS[item:getActionId()]
	if not fn then
		return false
	end
	return fn(player, item, fromPosition, target, toPosition, isHotkey) ~= false
end
for id in pairs(ACTS) do
	act:aid(id)
end
act:register()

-- ---------------------------------------------------------------- start-up: tag the places, place the lamb and pedlar
local function tag(pos, ids, aid, desc, attrs)
	local t = pos and Tile(pos)
	if not t then
		return 0
	end
	local n = 0
	local things = t:getItems() or {}
	table.insert(things, t:getGround())
	for _, it in ipairs(things) do
		if it and (not ids or table.contains(ids, it:getId())) then
			if aid then
				it:setActionId(aid)
			end
			if desc then
				it:setAttribute(ITEM_ATTRIBUTE_DESCRIPTION, desc)
			end
			for k, v in pairs(attrs or {}) do
				it:setCustomAttribute(k, v)
			end
			n = n + 1
		end
	end
	return n
end

local HOLLOWS = { "one smooth hollow", "two smooth hollows", "three smooth hollows", "four smooth hollows", "five smooth hollows" }
function F.place()
	local n = 0
	n = n + math.min(1, tag(P("secret_2"), nil, AID.pegs, "Old iron pegs are hammered into the rock in a line up the face, rusted, each with a ring. Someone climbed here with a rope."))
	n = n + math.min(1, tag(P("nest_rope"), nil, AID.nestrope, "A rope tied off round an iron peg hangs down the face. Use it to climb down."))
	for k = 1, 5 do
		n = n + math.min(1, tag(P("kneel_" .. k), { 2152, 2263 }, AID.stone,
			"A standing stone. Low on its face, about where a kneeling hand would rest, the stone is worn into " .. HOLLOWS[k] .. ".", { hollows = k }))
	end
	n = n + math.min(1, tag(P("secret_6"), { 6972 }, AID.chime, "Long bones hung on sinew from an old totem. They knock together when the wind comes off the mesas."))
	n = n + math.min(1, tag(P("secret_7"), { 10336 }, AID.mouth, "A heap of bones and teeth where a great beast's jaws lie open. There is a gap between them, just wide enough to crawl into."))
	for k = 1, 5 do
		local here, nxt = P("blaze_" .. k), P("blaze_" .. (k + 1))
		local desc = nxt and ("A blaze is cut into the bark at eye height, an old notch with an arrow scratched under it, pointing " .. way(here, nxt) .. ".")
			or "A blaze cut right round the trunk in a ring. Whoever cut it stood here a long time."
		n = n + math.min(1, tag(here, { 3614 }, AID.fir, desc, { blaze = k }))
	end
	n = n + math.min(1, tag(P("secret_10"), nil, AID.pictures, "Scratches and smooth daubs on the rock, too dark to make out."))
	n = n + math.min(1, tag(P("secret_11"), { 22470 }, AID.heap, "A fallen tent of hide and canvas, slumped over its broken poles. Something is folded underneath."))
	n = n + math.min(1, tag(P("secret_12"), { 2259, 2260 }, AID.plank, nil))
	placePedlar()
	placeLamb()
	return n
end

local startup = GlobalEvent("SpireFloor2SecretsStartup")
function startup.onStartup()
	-- the shovel and the rope: their own actions run onUseShovel / onUseRope; the cistern and the nest come first
	if not F.wrapped and onUseRope and onUseShovel then
		local rope, shovel = onUseRope, onUseShovel
		function onUseRope(player, item, fromPosition, target, toPosition, isHotkey)
			local r = F.rope(player, toPosition)
			if r ~= nil then
				return r
			end
			return rope(player, item, fromPosition, target, toPosition, isHotkey)
		end
		function onUseShovel(player, item, fromPosition, target, toPosition, isHotkey)
			local r = F.dig(player, toPosition)
			if r ~= nil then
				return r
			end
			return shovel(player, item, fromPosition, target, toPosition, isHotkey)
		end
		F.wrapped = true
	end
	local n = F.place()
	logger.info("[Spirebound] Floor 2 secrets: {} places ready (of 17)", n)
	return true
end
startup:register()

local beat = GlobalEvent("SpireFloor2Lamb")
function beat.onThink(interval)
	F.lambBeat()
	return true
end
beat:interval(F.LAMB_STEP_MS)
beat:register()

-- the two step tiles (the rotten lip, the creaking plank)
for _, pair in ipairs({ { lip, "secret_5" }, { creak, "secret_12" } }) do
	local p = WorldPoints["f2_" .. pair[2]]
	if p then
		pair[1]:position(Position(p.x, p.y, p.z))
		pair[1]:register()
	end
end
