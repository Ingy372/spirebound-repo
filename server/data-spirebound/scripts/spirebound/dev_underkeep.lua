-- Real-character checks for the Underkeep's bosses and Wing 2 (roadmap FB1; tools/ai4_review.py --only UK). Only when
-- the server was started with SPIRE_LOADTEST=1 (the test copies), and only for the loadbotN@localhost test accounts.
-- The commands set the scene and read; the fighting, stepping and walking are the test client's own packets.
--   /uk open                     Floor 2 open on this copy, so Wing 2's door is a portal; logs whether it is
--   /uk boss <sluice|matron> <file> <slot>   the boss at its own spawn (made if missing, the same one for the whole run,
--                                full health once per run); this character stands beside it (slot 0-7); its id into file
--   /uk flood <wet|dry>          this character stands three tiles from the Sluice Warden on a water row or a dry row of a
--                                flood with a fixed roll, and the flood is let go; /uk read names who the water hit
--   /uk sick <carrier|near|far|fire> [file]  Drain Matron: carrier 4 tiles east of her, near one tile from the carrier,
--                                far four tiles from the carrier; "fire" gives the carrier the sickness (and writes the
--                                three steps away from the party into file, for the client to walk)
--   /uk read                     the boss's health, this character's health, the last flood and burst
--   /uk join <name>              stay with a party partner: step to a free tile beside it (a follower who keeps up)
--   /uk answer                   if this climber carries the drain sickness, step 3+ tiles from every other climber
--                                (what the testers' 'leave' rule does; a follower does not rejoin while it carries it)
--   /uk walk <room|boss> <file>  Wing 2: the steps from here to room n's middle (1-6) or beside the Drain Matron
--   /uk wing                     where this character stands: wing 2 or not, health, monsters within 4 tiles
--   /uk leave                    to the temple: out of the next scene's way (a character in a fight cannot log out)
if os.getenv("SPIRE_LOADTEST") ~= "1" then
	return
end

local function isBot(player)
	local q = db.storeQuery("SELECT `email` FROM `accounts` WHERE `id` = " .. player:getAccountId())
	local email = q and Result.getString(q, "email")
	if q then
		Result.free(q)
	end
	return email and email:match("^loadbot%d*@localhost$") ~= nil
end

local function out(what, player, fields)
	local parts = {}
	for k, v in pairs(fields or {}) do
		table.insert(parts, k .. "=" .. tostring(v):gsub(" ", "_"))
	end
	table.sort(parts)
	logger.info("[LOADTEST] rv {} {} {}", what, player:getName(), table.concat(parts, " "))
end

local function write(file, text)
	local f = io.open(file, "w")
	if f then
		f:write(tostring(text))
		f:close()
	end
end

local function walkable(p)
	local t = Tile(p)
	return t and t:getGround() and not t:getTopCreature() and t:isWalkable(false, false, false, false, true)
end

local function free(pos)
	for r = 0, 4 do
		for dx = -r, r do
			for dy = -r, r do
				local p = Position(pos.x + dx, pos.y + dy, pos.z)
				if walkable(p) then
					return p
				end
			end
		end
	end
	return pos
end

local LETTER = { [1] = { [0] = "e" }, [-1] = { [0] = "w" }, [0] = { [1] = "s", [-1] = "n" } }
local function steps(from, to)
	local function key(x, y) return x * 4096 + y end
	local prev, queue, head = { [key(from.x, from.y)] = false }, { { from.x, from.y } }, 1
	local goal
	while head <= #queue do
		local x, y = queue[head][1], queue[head][2]
		head = head + 1
		if math.max(math.abs(x - to.x), math.abs(y - to.y)) <= 1 then
			goal = { x, y }
			break
		end
		for _, dd in ipairs({ { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 } }) do
			local nx, ny = x + dd[1], y + dd[2]
			if math.abs(nx - from.x) <= 70 and math.abs(ny - from.y) <= 50 and prev[key(nx, ny)] == nil then
				local t = Tile(Position(nx, ny, from.z))
				if t and t:isWalkable(false, true, true, false, false) and not t:hasFlag(TILESTATE_TELEPORT) then
					prev[key(nx, ny)] = key(x, y)
					table.insert(queue, { nx, ny })
				end
			end
		end
	end
	if not goal then
		return nil
	end
	local o, k = {}, key(goal[1], goal[2])
	while prev[k] do
		local px = prev[k]
		local dx, dy = math.floor(k / 4096) - math.floor(px / 4096), (k % 4096) - (px % 4096)
		table.insert(o, 1, LETTER[dx][dy])
		k = px
	end
	return table.concat(o)
end

-- the bosses' own spawn spots (maps/underkeep.py and maps/layout_floor1.py)
local function spot(which)
	if which == "sluice" then
		local p = WorldPoints.uk1_miniboss
		return p and Position(p.x, p.y, p.z), "Sluice Warden"
	end
	local e = WorldPoints.uk_wing2_entry -- the wing is 60 x 40 from entry - (3, 3); the boss stands 8 in from its far corner
	return e and Position(e.x - 3 + 52, e.y - 3 + 32, e.z), "Drain Matron"
end

local run = {} -- which -> boss creature id (one boss for the whole run)
local function boss(which, fresh)
	local at, name = spot(which)
	local b = run[which] and Creature(run[which])
	if not b and at then
		for _, c in ipairs(SpireSpells.around(at, 6)) do
			if c:isMonster() and c:getName() == name then b = c end
		end
		b = b or Game.createMonster(name, at, true, true)
		if b then
			run[which] = b:getId()
			b:addHealth(b:getMaxHealth())
			b:registerEvent("SpireDevFoeDeath")
		end
	end
	return b, at, name
end

local WING2 = function()
	local e = WorldPoints.uk_wing2_entry
	return e and { x = e.x - 3, y = e.y - 3, z = e.z, w = 60, h = 40 }
end

local SLOTS = { { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 }, { 1, 1 }, { -1, -1 }, { 1, -1 }, { -1, 1 } }

-- a test character's death, with what killed it (the engine logs none)
local death = CreatureEvent("SpireDevUkDeath")
function death.onDeath(creature, corpse, killer, mostDamageKiller)
	logger.info("[LOADTEST] rv ukdeath {} killer={}", creature:getName(), killer and (killer:getName():gsub(" ", "_")) or "none")
	return true
end
death:register()

-- the potion a climber of this class and level drinks (data/scripts/actions/items/potions.lua: strong health potion
-- for Vanguards and Rangers from level 14, health potion for the casters)
local function potion(player)
	local base = player:getVocation():getBaseId()
	if (base == 3 or base == 4) and player:getLevel() >= 14 then
		return 250, 350
	end
	return 125, 175
end

local cmd = TalkAction("/uk")
function cmd.onSay(player, words, param)
	if not isBot(player) then
		return false
	end
	local c, a, b = param:match("^%s*(%a+)%s*(%S*)%s*(%S*)")
	local U = SpireUkBoss
	if c == "open" then
		if not Floors.isOpen(2) then
			Floors.recordClear(1, { "Loadbot" }, nil, 0)
		end
		SpireUnderkeep_refresh()
		local src = WorldPoints.uk_door2
		local t = src and Tile(src)
		out("ukopen", player, { floortwo = Floors.isOpen(2) and 1 or 0, door = t and t:getItemById(1949) and 1 or 0 })
	elseif c == "boss" then
		local m, at = boss(a)
		-- the boss's corner is cleared of the wing's other monsters first, as a party that walked in would have done
		-- (a Chain Ghoul pack wandered into the Matron's fight and killed the test party, 2026-12-23)
		for _, o in ipairs(at and SpireSpells.around(at, 9) or {}) do
			if o:isMonster() and not o:getMaster() and (not m or o:getId() ~= m:getId()) then o:remove() end
		end
		local slot = SLOTS[(tonumber(param:match("(%d+)%s*$")) or 0) + 1]
		if m then
			local q = m:getPosition()
			player:teleportTo(free(Position(q.x + slot[1], q.y + slot[2], q.z)), true)
			write(b, m:getId())
		end
		player:addHealth(player:getMaxHealth())
		player:addMana(player:getMaxMana())
		player:registerEvent("SpireDevUkDeath")
		out("ukboss", player, { boss = m and m:getName() or "none", hp = m and m:getHealth() or 0, max = m and m:getMaxHealth() or 0,
			level = player:getLevel(), health = player:getMaxHealth() })
	elseif c == "flood" then
		local m = boss("sluice")
		if m then
			U.state[m:getId()] = U.state[m:getId()] or {}
			U.state[m:getId()].quietUntil = os.time() + 30
		end
		if m then
			local q = m:getPosition()
			-- roll 0: rows dy with dy % 3 ~= 0 are water; dy = 1 is water, dy = 3 is dry
			local want = a == "wet" and Position(q.x + 3, q.y + 1, q.z) or Position(q.x + 3, q.y + 3, q.z)
			player:teleportTo(want, true)
			player:addHealth(player:getMaxHealth())
			addEvent(function()
				local mm = Creature(m:getId())
				if mm then U.flood(mm, 0) end
			end, 500)
		end
		local p = player:getPosition()
		out("ukflood", player, { row = a, dy = m and p.y - m:getPosition().y or 99, wet = m and ((p.y - m:getPosition().y) % 3 ~= 0) and 1 or 0 })
	elseif c == "sick" then -- places are counted from her spawn spot, not from her (she walks while the scene is set)
		local m, at = boss("matron")
		if m then -- her own sickness waits while the scene is played, so the reading is this one's
			U.state[m:getId()] = U.state[m:getId()] or {}
			U.state[m:getId()].quietUntil = os.time() + 30
		end
		if m and a ~= "fire" then
			local q = at or m:getPosition()
			local off = ({ carrier = { 4, 0 }, near = { 5, 1 }, far = { 8, 0 } })[a] or { 4, 0 }
			local want = Position(q.x + off[1], q.y + off[2], q.z)
			player:teleportTo(walkable(want) and want or free(want), true)
			player:addHealth(player:getMaxHealth())
		elseif m then
			U.sicken(m, player)
			-- the steps away from the party (who stand south-east and east of the carrier): three north, else three west
			local p = player:getPosition()
			local north = walkable(Position(p.x, p.y - 1, p.z)) and walkable(Position(p.x, p.y - 2, p.z)) and walkable(Position(p.x, p.y - 3, p.z))
			local away = north and "nnn" or "www"
			if b ~= "" then write(b, away) end
		end
		local p, q = player:getPosition(), at or (m and m:getPosition())
		out("uksick", player, { role = a, dx = q and p.x - q.x or 99, dy = q and p.y - q.y or 99 })
	elseif c == "leave" then -- leave the scene for the temple: a character in a fight cannot log out, so a played scene's
		-- characters would stand in the next one's way (UKSICK, 2026-12-23)
		local town = player:getTown()
		if town then player:teleportTo(town:getTemplePosition(), true) end
		local p = player:getPosition()
		out("ukleave", player, { x = p.x, y = p.y, z = p.z })
	elseif c == "door" then -- stand just west of Wing 2's door (one step east walks onto it)
		local src = WorldPoints.uk_door2
		if src then player:teleportTo(Position(src.x - 1, src.y, src.z), true) end
		player:registerEvent("SpireDevUkDeath")
		local p = player:getPosition()
		out("ukdoor", player, { x = p.x, y = p.y, z = p.z })
	elseif c == "drink" then -- one health potion, as a player drinks when hurt (below 70%): the test party carries none
		local before = player:getHealth()
		if before < player:getMaxHealth() * 0.7 then
			local lo, hi = potion(player)
			player:addHealth(math.random(lo, hi))
			player:getPosition():sendMagicEffect(CONST_ME_MAGIC_BLUE)
		end
		out("ukdrink", player, { before = before, after = player:getHealth() })
	elseif c == "nearest" then -- the nearest monster within 6 tiles: its id into the file (the client attacks it)
		local p, best, bd = player:getPosition(), nil, 99
		for _, m in ipairs(SpireSpells.around(p, 6)) do
			if m:isMonster() then
				local q = m:getPosition()
				local d = math.max(math.abs(q.x - p.x), math.abs(q.y - p.y))
				if d < bd then best, bd = m, d end
			end
		end
		write(a, best and best:getId() or 0)
		out("uknearest", player, { found = best and 1 or 0, name = best and best:getName() or "none" })
	elseif c == "mana" then -- a mana potion's worth for a test party's casters (they carry no potions)
		player:addMana(player:getMaxMana())
		out("ukmana", player, { mana = player:getMana() })
	elseif c == "skill" then -- the fighting skill a character of this level has by now (fresh test characters start at 10)
		local n = tonumber(a) or 60
		for _, sk in ipairs({ SKILL_SWORD, SKILL_DISTANCE, SKILL_SHIELD }) do
			for _ = 1, 150 do
				local lv = player:getSkillLevel(sk)
				if lv >= n then break end
				player:addSkillTries(sk, player:getVocation():getRequiredSkillTries(sk, lv + 1))
			end
		end
		local ml = tonumber(b)
		while ml and player:getBaseMagicLevel() < ml do
			player:addManaSpent(player:getVocation():getRequiredManaSpent(player:getBaseMagicLevel() + 1))
		end
		out("ukskill", player, { sword = player:getSkillLevel(SKILL_SWORD), shield = player:getSkillLevel(SKILL_SHIELD), ml = player:getMagicLevel() })
	elseif c == "read" then
		local s, w = run.sluice and Creature(run.sluice), run.matron and Creature(run.matron)
		local fl = U.trace.flood or {}
		local bu = (U.trace.bursts or {})[player:getName()] or U.trace.burst or {} -- this character's own burst if it carried one
		out("ukread", player, { sluice = s and s:getHealth() or -1, matron = w and w:getHealth() or -1,
			health = player:getHealth(), maxhealth = player:getMaxHealth(), dead = player:getHealth() <= 0 and 1 or 0,
			flooded = table.concat(fl.hit or {}, ","):gsub(" ", "_"), floodtiles = fl.tiles or 0,
			mewet = (U.trace.floodHits or {})[player:getName()] and 1 or 0, -- did any flood hit this climber
			carrier = (bu.carrier or "-"):gsub(" ", "_"), bursthit = table.concat(bu.hit or {}, ","):gsub(" ", "_"),
			lvl = player:getLevel() })
	elseif c == "join" then -- the partner's name may hold a space ("Loadbot 920")
		local name = param:match("^%s*join%s+(.-)%s*$") or ""
		local mate = Player(name)
		local moved = 0
		local sick = (U.sickUntil or {})[player:getName()]
		if mate and not (sick and sick > systemTime()) then
			local m = mate:getPosition()
			local p = player:getPosition()
			if p.z ~= m.z or math.max(math.abs(p.x - m.x), math.abs(p.y - m.y)) > 1 then
				local to = free(m)
				if to then
					player:teleportTo(to, true)
					moved = 1
				end
			end
		end
		out("ukjoin", player, { found = mate and 1 or 0, moved = moved })
	elseif c == "answer" then
		local sick = (U.sickUntil or {})[player:getName()]
		local moved = 0
		if sick and sick > systemTime() then
			local p = player:getPosition()
			local others = {}
			for _, o in ipairs(SpireSpells.around(p, 8, 8, true)) do
				if o:getId() ~= player:getId() then table.insert(others, o:getPosition()) end
			end
			local best, bd = nil, -1
			for dx = -4, 4 do
				for dy = -4, 4 do
					local q = Position(p.x + dx, p.y + dy, p.z)
					local t = Tile(q)
					if t and t:getGround() and not t:hasProperty(CONST_PROP_BLOCKSOLID) and not t:getTopCreature() then
						local near = 99
						for _, o in ipairs(others) do
							near = math.min(near, math.max(math.abs(o.x - q.x), math.abs(o.y - q.y)))
						end
						if near >= 3 and near > bd then best, bd = q, near end
					end
				end
			end
			if best then
				player:teleportTo(best, true)
				moved = 1
			end
		end
		out("ukanswer", player, { sick = (sick and sick > systemTime()) and 1 or 0, moved = moved })
	elseif c == "walk" then
		local W = WING2()
		local to
		if a == "boss" then
			to = spot("matron")
		else
			local n = (tonumber(a) or 1) - 1
			to = free(Position(W.x + math.floor(W.w * ((n % 3) + 0.5) / 3), W.y + math.floor(W.h * (math.floor(n / 3) + 0.5) / 2), W.z))
		end
		local path = steps(player:getPosition(), to)
		write(b, path or "")
		out("ukwalk", player, { to = a, steps = path and #path or -1 })
	elseif c == "wing" then
		local W, p = WING2(), player:getPosition()
		local inside = W and p.z == W.z and p.x >= W.x and p.x < W.x + W.w and p.y >= W.y and p.y < W.y + W.h
		local near, kinds = 0, {}
		for _, m in ipairs(SpireSpells.around(p, 4)) do
			if m:isMonster() then
				near = near + 1
				kinds[m:getName()] = true
			end
		end
		local names = {}
		for k in pairs(kinds) do table.insert(names, k) end
		table.sort(names)
		out("ukwing", player, { wing2 = inside and 1 or 0, x = p.x, y = p.y, z = p.z, health = player:getHealth(),
			maxhealth = player:getMaxHealth(), near = near, kinds = #names > 0 and table.concat(names, ",") or "none" })
	end
	return true
end
cmd:separator(" ")
cmd:groupType("normal")
cmd:register()
