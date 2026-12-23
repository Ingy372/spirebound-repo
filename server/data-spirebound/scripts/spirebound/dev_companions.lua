-- Real-character checks for AI4 hireable companions, run by `python3 tools/ai4_review.py` on a test copy. Only when the
-- server was started with SPIRE_LOADTEST=1, and only for the loadbotN@localhost test accounts. Hiring itself goes through
-- the real Company Board windows (the bot answers them with its own packets); these commands set up and read.
--   /ai4 prep <gold>          bank gold, companions dismissed, full health
--   /ai4 state                hires (role:seconds left), how many are out, the party's out count, experience, money,
--                             each companion's health, the hits the companions dealt, the place rule where the hirer stands
--   /ai4 time <n>             every hire has n seconds left
--   /ai4 cavebot on|off       the client's cavebot report, as the Spirebound client sends it
--   /ai4 go <place>           temple (town), boss (the Axe-Lord's room), oath (the Oathroom), contested, cellar
--                             (the Smugglers' Cellar, a party cave), open (open country beside the cellar's camp)
--   /ai4 foe <monster> <hp>   a real monster 2 tiles away with that much health; its id goes to the spar file
--   /ai4 nearest              the nearest monster a companion may fight: its id to the spar file
--   /ai4 xp                   experience gained since the last foe
--   /ai4 compfile             the first companion's id to .build/server/ai4_comp.txt (for another bot to attack)
--   /ai4 die                  the character dies (the hirer-death rule)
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

local function sparfile(player)
	return "spar_" .. player:getName():gsub("%W", "_") .. ".txt"
end
local function writeId(name, id)
	local f = io.open(name, "w")
	if f then
		f:write(tostring(id))
		f:close()
	end
end

local xpAt = {}
-- (boss-room PvP) a 5x5 area for /ai4 blast: Canary makes combat areas only while scripts load
local BLAST_AREA = createCombatArea({ { 1, 1, 1, 1, 1 }, { 1, 1, 1, 1, 1 }, { 1, 1, 3, 1, 1 }, { 1, 1, 1, 1, 1 }, { 1, 1, 1, 1, 1 } })
local PLACES = {
	temple = function() return WorldPoints.temple_hearthgate end,
	boss = function() local p = WorldPoints.boss_room_floor1_nw return Position(p.x + 3, p.y + 3, p.z) end,
	oath = function() return WorldPoints.oath_arrival end,
	contested = function() return Position(1050, 1050, 7) end,
	cellar = function() return Position(1353, 1207, 8) end,
	open = function() return Position(1345, 1222, 7) end,
}

local function free(pos)
	for r = 0, 4 do
		for dx = -r, r do
			for dy = -r, r do
				local p = Position(pos.x + dx, pos.y + dy, pos.z)
				local t = Tile(p)
				if t and t:getGround() and not t:getTopCreature() and t:isWalkable(false, false, false, false, true) then
					return p
				end
			end
		end
	end
	return pos
end

local foeDeath = CreatureEvent("SpireDevFoeDeath")
function foeDeath.onDeath(creature, corpse, killer, mostDamageKiller)
	logger.info("[LOADTEST] rv ai4foedeath {} killer={} most={}", (creature:getName():gsub(" ", "_")),
		killer and (killer:getName():gsub(" ", "_")) or "none", mostDamageKiller and (mostDamageKiller:getName():gsub(" ", "_")) or "none")
	return true
end
foeDeath:register()

local cmd = TalkAction("/ai4")
function cmd.onSay(player, words, param)
	if not isBot(player) then
		return false
	end
	local SC = SpireCompanions
	local c, rest = param:match("^%s*(%a+)%s*(.*)$")
	if c == "prep" then
		SC.dismissAll(player, false)
		player:setBankBalance(tonumber(rest) or 20000)
		player:addHealth(player:getMaxHealth())
		out("ai4prep", player, { level = player:getLevel(), price = SC.price(player:getLevel()) })
	elseif c == "state" then
		local list, roles = SC.list(player), {}
		for _, h in ipairs(list) do
			table.insert(roles, h.role .. ":" .. math.floor(h.left))
		end
		local hp, hits, catch, stuck, far, leashed, selfHeals = {}, 0, 0, 0, 0, 0, 0
		local falls, down = 0, 0
		for _, h in ipairs(list) do
			falls = falls + #(h.falls or {})
			down = down + ((h.downUntil and h.downUntil > os.time()) and 1 or 0)
		end
		for _, m in ipairs(SC.out(player)) do
			table.insert(hp, m:getHealth() .. "/" .. m:getMaxHealth())
			local st = SC.lastCast[m:getId()] or {}
			hits, catch, stuck = hits + (st.hits or 0), catch + (st.catchups or 0), stuck + (st.stuck or 0)
			leashed, selfHeals = leashed + (st.leashed or 0), selfHeals + (st.selfHeals or 0)
			local q, p = m:getPosition(), player:getPosition()
			far = math.max(far, q.z ~= p.z and 99 or math.max(math.abs(q.x - p.x), math.abs(q.y - p.y)))
		end
		local pos = player:getPosition()
		local t = Tile(pos)
		out("ai4state", player, { hires = #list, roles = #roles > 0 and table.concat(roles, ",") or "none", out = #SC.out(player),
			party = SC.partyOut(player), exp = player:getExperience(), money = player:getMoney() + player:getBankBalance(),
			hp = #hp > 0 and table.concat(hp, ",") or "none", hits = hits, catchups = catch, stuck = stuck, far = far, leashed = leashed, selfheals = selfHeals, falls = falls, down = down,
			level = player:getLevel(), health = player:getHealth() .. "/" .. player:getMaxHealth(),
			wait = SC.placeReason(pos, t and t:hasFlag(TILESTATE_PROTECTIONZONE)) or "no", dead = player:getHealth() <= 0 and 1 or 0 })
	elseif c == "time" then
		for _, h in ipairs(SC.list(player)) do
			h.left = tonumber(rest) or 3
		end
		out("ai4time", player, { n = rest })
	elseif c == "cavebot" then
		SpireCavebot.setState(player:getGuid(), rest == "on", os.time())
		if rest ~= "on" then
			SpireCavebot.state[player:getGuid()] = nil -- off at once (no linger) so the test reads the change
		end
		out("ai4cavebot", player, { on = rest == "on" and 1 or 0 })
	elseif c == "go" then
		local f = PLACES[rest]
		local to = f and f() or WorldPoints[rest] -- or any world point by name (camp_wolf_copse, gate_bandit_road ...)
		local gx, gy = rest:match("^(%d+)x(%d+)$") -- or a tile on level 7: "1240x1270"
		if gx then
			to = Position(tonumber(gx), tonumber(gy), 7)
		end
		if rest == "bossf2" then -- Floor 2's underground boss room
			to = Position(2020, 1189, 11)
		end
		if rest == "bossf1" then -- the Axe-Lord's private hall (no boss in it unless summoned)
			local p = WorldPoints.boss_private_floor1_nw
			to = Position(p.x + 4, p.y + 4, p.z)
		end
		local gid = rest:match("^ground (%S+)$") -- or the middle of a hunting ground: "ground wolf_copse"
		for _, g in ipairs(gid and SpireWilds.grounds or {}) do
			if g.id == gid then
				to = Position(math.floor((g.x1 + g.x2) / 2), math.floor((g.y1 + g.y2) / 2), g.z)
			end
		end
		if to then
			player:teleportTo(free(to))
		end
		out("ai4go", player, { place = rest, ok = to and 1 or 0 })
	elseif c == "foe" then
		local name, hp = rest:match("^(.-)%s+(%d+)$")
		local p = player:getPosition()
		local m = Game.createMonster(name or rest, free(Position(p.x + 2, p.y, p.z)), true, true)
		if m then
			if tonumber(hp) then
				m:setMaxHealth(tonumber(hp))
				m:addHealth(tonumber(hp))
			end
			writeId(sparfile(player), m:getId())
		end
		xpAt[player:getId()] = player:getExperience()
		out("ai4foe", player, { made = m and 1 or 0, id = m and m:getId() or 0, raw = m and MonsterType(m:getName()):experience() or 0 })
	elseif c == "nearest" then
		local best, bd
		local p = player:getPosition()
		for _, cr in ipairs(Game.getSpectators(p, false, false, 7, 7, 5, 5) or {}) do
			if cr:isMonster() and SpireCompanions.mayFight(cr) then
				local q = cr:getPosition()
				local d = math.max(math.abs(q.x - p.x), math.abs(q.y - p.y))
				if not bd or d < bd then
					best, bd = cr, d
				end
			end
		end
		writeId(sparfile(player), best and best:getId() or 0)
		out("ai4nearest", player, { id = best and best:getId() or 0 })
	elseif c == "slay" then -- the last foe dies to the character's own hit (the engine's real kill and experience path)
		local f = io.open(sparfile(player), "r")
		local id = f and tonumber(f:read("*a"))
		if f then f:close() end
		local m = id and Monster(id)
		if m then
			doTargetCombatHealth(player, m, COMBAT_PHYSICALDAMAGE, -m:getMaxHealth() * 3, -m:getMaxHealth() * 3, CONST_ME_NONE)
		end
		out("ai4slay", player, { found = m and 1 or 0 })
	elseif c == "xp" then
		out("ai4xp", player, { gained = player:getExperience() - (xpAt[player:getId()] or player:getExperience()) })
	elseif c == "compfile" then
		local m = SC.out(player)[1]
		writeId("ai4_comp.txt", m and m:getId() or 0)
		out("ai4comp", player, { id = m and m:getId() or 0 })
	elseif c == "floors" then -- "fresh": no boss of Floors 1-2 ever killed; "cleared": both floors' first kills done
		for _, n in ipairs({ 1, 2 }) do
			if rest == "fresh" then
				Floors.reset(n)
			else
				Floors.markFieldBoss(n, {})
				Floors.recordClear(n, {}, nil, 0)
			end
		end
		out("ai4floors", player, { state = rest, open2 = Floors.isOpen(2) and 1 or 0, cleared1 = Floors.get(1).bossDeadAt and 1 or 0 })
	elseif c == "room" then -- the i-th boss room on Floors 1-2 (WorldZones "bossroom"; x below 2700 is Floors 1-2)
		local rooms = {}
		for _, z in ipairs(WorldZones or {}) do
			if z.tier == "bossroom" and z.x1 < 2700 then
				table.insert(rooms, z)
			end
		end
		local z = rooms[tonumber(rest) or 0]
		if z then
			player:teleportTo(free(Position(math.floor((z.x1 + z.x2) / 2), math.floor((z.y1 + z.y2) / 2), z.z == -1 and 7 or z.z)))
		end
		out("ai4room", player, { i = rest, of = #rooms, ok = z and 1 or 0 })
	elseif c == "special" then -- the i-th monster no companion may touch (SpireCompanionData.barred: every boss, hidden beast, roamer and named quarry)
		local names = {}
		for name in pairs(SpireCompanionData.barred) do
			table.insert(names, name)
		end
		table.sort(names)
		local name = names[tonumber(rest) or 0]
		local m
		if name then
			local p = player:getPosition()
			m = Game.createMonster(name, free(Position(p.x + 2, p.y, p.z)), true, true)
			if m then
				m:setMaxHealth(500000)
				m:addHealth(500000)
				writeId(sparfile(player), m:getId())
			end
		end
		out("ai4special", player, { i = rest, of = #names, name = name or "none", made = m and 1 or 0 })
	elseif c == "clear" then -- remove the monsters (not companions) within 9 tiles
		for _, cr in ipairs(Game.getSpectators(player:getPosition(), false, false, 9, 9, 9, 9) or {}) do
			if cr:isMonster() and not SC.body[cr:getId()] then
				cr:remove()
			end
		end
		out("ai4clear", player, {})
	elseif c == "newclimber" then -- (PvP by zone) inside the two-hour shield (test characters are past it by default)
		SpirePvP.setPlayTime(player, 0)
		out("ai4newclimber", player, {})
	elseif c == "veteran" then -- (zone checks) past the two-hour new-climber shield, so player fights are possible
		SpirePvP.setPlayTime(player, 3 * 3600)
		out("ai4veteran", player, {})
	elseif c == "crystal" then -- (zone checks) a Floor 2 Waycrystal in the ammunition slot (the bot uses it from there)
		local old = player:getSlotItem(CONST_SLOT_AMMO)
		if old then old:remove() end
		local it = Game.createItem(11454, 1)
		local ok = it and player:addItemEx(it, false, CONST_SLOT_AMMO) == RETURNVALUE_NOERROR
		out("ai4crystal", player, { ok = ok and 1 or 0, id = 11454 })
	elseif c == "where" then -- (zone checks) the zone, the riding rule and the position here
		local pos = player:getPosition()
		out("ai4where", player, { zone = SpirePvP.zoneAt(pos), ride = SpireMounts and SpireMounts.placeReasonAt and (SpireMounts.placeReasonAt(pos) or "ok") or "?",
			riding = player:getOutfit().lookMount ~= 0 and 1 or 0, skull = player:getSkull(), health = player:getHealth(),
			crystal = SpireCrystals.refusal({ zone = SpirePvP.zoneAt(pos), cave = SpireCrystals.inCave(pos), fight = player:isPzLocked(),
				floorOpen = Floors.isOpen(2) }) or "works",
			x = pos.x, y = pos.y, z = pos.z })
	elseif c == "heal" then -- (the Bandit Road measure) the hirer drinks back to full, as a player with potions would
		player:addHealth(player:getMaxHealth())
		out("ai4heal", player, {})
	elseif c == "strike" then -- (PvP by zone) one hit of n from this character to the named one, through the engine's combat
		local name, n = rest:match("^(.-)%s+(%d+)$")
		local v = name and Player(name)
		local before = v and v:getHealth() or -1
		if v then
			doTargetCombatHealth(player, v, COMBAT_PHYSICALDAMAGE, -tonumber(n), -tonumber(n), CONST_ME_HITAREA, ORIGIN_MELEE)
		end
		local after = v and not v:isRemoved() and v:getHealth() or -1
		out("ai4strike", player, { found = v and 1 or 0, before = before, after = after, skull = player:getSkull() })
	elseif c == "swordsman" then -- (PvP by zone) sword fighting at 90, so the attacker's real swings get through armour
		for _ = 1, 120 do
			local lv = player:getSkillLevel(SKILL_SWORD)
			if lv >= 90 then break end
			player:addSkillTries(SKILL_SWORD, player:getVocation():getRequiredSkillTries(SKILL_SWORD, lv + 1))
		end
		out("ai4swordsman", player, { sword = player:getSkillLevel(SKILL_SWORD) })
	elseif c == "blast" then -- (boss-room PvP) an area spell of n fire damage around this character, cast through the engine,
		-- with a monster standing beside the named player: who in the area is hurt?
		local name, n = rest:match("^(.-)%s+(%d+)$")
		local v = name and Player(name)
		local m
		if v then
			local q = v:getPosition()
			m = Game.createMonster("Bristle Boar", free(Position(q.x, q.y + 1, q.z)), true, true)
			if m then m:setMaxHealth(5000) m:addHealth(5000) end
		end
		local vb, mb = v and v:getHealth() or -1, m and m:getHealth() or -1
		doAreaCombatHealth(player, COMBAT_FIREDAMAGE, player:getPosition(), BLAST_AREA, -tonumber(n or 100), -tonumber(n or 100), CONST_ME_FIREAREA)
		out("ai4blast", player, { victim_before = vb, victim_after = v and v:getHealth() or -1, monster_before = mb,
			monster_after = m and not m:isRemoved() and m:getHealth() or -1 })
		if m and not m:isRemoved() then m:remove() end
	elseif c == "field" then -- (boss-room PvP) a fire field laid by this character under the named player
		local v = Player(rest)
		local before = v and v:getHealth() or -1
		if v then
			local f = Game.createItem(2118, 1, v:getPosition())
			if f and f.setOwner then pcall(f.setOwner, f, player) end
		end
		out("ai4field", player, { before = before })
	elseif c == "healp" then -- (boss-room PvP) a heal of n from this character on the named player, through the engine
		local name, n = rest:match("^(.-)%s+(%d+)$")
		local v = name and Player(name)
		local before = v and v:getHealth() or -1
		if v then
			doTargetCombatHealth(player, v, COMBAT_HEALING, tonumber(n), tonumber(n), CONST_ME_MAGIC_BLUE)
		end
		out("ai4healp", player, { before = before, after = v and v:getHealth() or -1 })
	elseif c == "clean" then -- (PvP by zone) no skull, no unjust kills, no guard mark, full health
		player:setSkull(SKULL_NONE)
		player:setSkullTime(0)
		SpirePvP.scope(player):remove("frags")
		SpirePvP.scope(player):remove("guardMarkUntil")
		player:addHealth(player:getMaxHealth())
		out("ai4clean", player, {})
	elseif c == "hpset" then -- (PvP by zone) health down to n, so one hit can kill
		player:addHealth((tonumber(rest) or 30) - player:getHealth())
		out("ai4hpset", player, { health = player:getHealth() })
	elseif c == "stuff" then -- (PvP by zone) ten numbered things in the backpack and plain armour worn, to see what a death takes
		local bp = player:getSlotItem(CONST_SLOT_BACKPACK)
		if not bp then
			player:addItemEx(Game.createItem(2854, 1), false, CONST_SLOT_BACKPACK)
			bp = player:getSlotItem(CONST_SLOT_BACKPACK)
		end
		for _ = 1, 10 do
			bp:addItem(3003, 1)
		end
		if not player:getSlotItem(CONST_SLOT_ARMOR) then
			player:addItemEx(Game.createItem(3359, 1), false, CONST_SLOT_ARMOR)
		end
		out("ai4stuff", player, { ropes = player:getItemCount(3003) })
	elseif c == "bless" then -- (PvP by zone) all of Tibia's blessings, or none
		for i = 1, 8 do
			if rest == "all" then
				if not player:hasBlessing(i) then player:addBlessing(i, 1) end
			elseif player:hasBlessing(i) then
				player:removeBlessing(i, 1)
			end
		end
		out("ai4bless", player, { all = rest == "all" and 1 or 0 })
	elseif c == "house" or c == "houseguest" or c == "housedoor" then -- (PvP by zone) "house" makes this character the owner
		-- of one ground-floor house and puts them inside; "houseguest" invites them into the same house and puts them inside
		-- too; "housedoor" stands them on the street tile in front of its door. The same house for everyone in the run.
		local hs
		if not SC.testHouse then
			for _, h in ipairs(Game.getHouses()) do
				local ex = h:getExitPosition()
				local tiles = h:getTiles() or {}
				if not hs and ex and ex.z == 7 and #tiles >= 6 and Tile(ex) and not Tile(ex):getHouse() then
					hs = h
				end
			end
			SC.testHouse = hs and hs:getId()
		end
		for _, h in ipairs(Game.getHouses()) do
			if h:getId() == SC.testHouse then hs = h end
		end
		local spot, moved, why = nil, false, "-"
		if hs and c == "housedoor" then
			spot = hs:getExitPosition()
		elseif hs then
			if c == "house" then
				hs:setHouseOwner(player:getGuid()) -- (test copy only) the victim owns it, so it may stand inside
			else
				-- invited by name only (the engine refuses a name with digits, which no player can have: a numbered test bot
				-- reads "refused" here, and the case that needs a guest inside plays it with a letters-only name)
				hs:setAccessList(GUEST_LIST, player:getName())
				SC.guestHow = hs:isInvited(player) and "name" or "refused"
				logger.info("[LOADTEST] rv ai4guest {} how={} list={}", player:getName():gsub(" ", "_"), SC.guestHow,
					(hs:getAccessList(GUEST_LIST) or ""):gsub("%s", "_"))
			end
			-- the house tile nearest its door that nobody stands on
			local ex, best = hs:getExitPosition(), nil
			for _, tl in ipairs(hs:getTiles() or {}) do
				local q = tl:getPosition()
				if tl:getGround() and not tl:getTopCreature() and not tl:hasFlag(TILESTATE_BLOCKSOLID) and q.z == ex.z then
					local d = math.max(math.abs(q.x - ex.x), math.abs(q.y - ex.y))
					if not best or d < best then best, spot = d, q end
				end
			end
		end
		if spot then
			local r = player:teleportTo(spot)
			moved = player:getPosition() == spot
			why = tostring(r)
		end
		local here = Tile(player:getPosition())
		out("ai4house", player, { house = hs and hs:getId() or 0, found = spot and 1 or 0, moved = moved and 1 or 0, why = why,
			inhouse = here and here:getHouse() and 1 or 0, pz = here and here:hasFlag(TILESTATE_PROTECTIONZONE) and 1 or 0,
			invited = hs and hs:isInvited(player) and 1 or 0, pzlock = player:isPzLocked() and 1 or 0 })
	elseif c == "guestname" then -- (house guests by name) the run's test house, owned by another character, gets this
		-- character on its guest list typed the ways a player types it in the house window (the engine reads the window's
		-- text with the same House:setAccessList); each form is logged with whether the engine then counts them invited
		local hs
		for _, h in ipairs(Game.getHouses()) do
			local ex = h:getExitPosition()
			if not hs and ex and ex.z == 7 and #(h:getTiles() or {}) >= 6 and Tile(ex) and not Tile(ex):getHouse() then hs = h end
		end
		local q = db.storeQuery("SELECT `id` FROM `players` WHERE `id` <> " .. player:getGuid() .. " ORDER BY `id` LIMIT 1")
		local other = q and Result.getNumber(q, "id") or 0
		if q then Result.free(q) end
		local n = player:getName()
		local forms = { exact = n, lower = n:lower(), upper = n:upper(), spaced = "  " .. n .. "  ",
			inlist = "Somebody One\n" .. n .. "\nSomebody Two", nobody = "Somebody One" }
		local res = { house = hs and hs:getId() or 0, owner = other }
		if hs and other > 0 then
			hs:setHouseOwner(other)
			for k, v in pairs(forms) do
				hs:setAccessList(GUEST_LIST, v)
				res[k] = hs:isInvited(player) and 1 or 0
			end
			hs:setAccessList(GUEST_LIST, "")
			hs:setHouseOwner(0)
		end
		out("ai4guestname", player, res)
	elseif c == "watchfoe" then -- (vanishing bosses) "<monster>|<hit 0/1>": the monster made 2 tiles east, 500000 health,
		-- read every second for 20 s (health, place, target); its death, if any, is logged with the killer
		local mname, hit = rest:match("^(.-)|(%d)$")
		local p = player:getPosition()
		local m = Game.createMonster(mname or rest, free(Position(p.x + 2, p.y, p.z)), true, true)
		if m then
			m:setMaxHealth(500000)
			m:addHealth(500000)
			m:registerEvent("SpireDevFoeDeath")
		end
		local mid, pid = m and m:getId() or 0, player:getId()
		out("ai4watchfoe", player, { made = m and 1 or 0, hp = m and m:getHealth() or 0, max = m and m:getMaxHealth() or 0 })
		for t = 1, 20 do
			addEvent(function()
				local mm, pl = Monster(mid), Player(pid)
				if not pl then return end
				pl:addHealth(pl:getMaxHealth())
				if not mm then
					out("ai4foeread", pl, { t = t, gone = 1 })
					return
				end
				local q = mm:getPosition()
				out("ai4foeread", pl, { t = t, gone = 0, hp = mm:getHealth(), x = q.x, y = q.y, z = q.z,
					target = mm:getTarget() and mm:getTarget():getName() or "none" })
				if t == 20 then mm:remove() end
			end, t * 1000)
		end
	elseif c == "areaprep" then -- (spell targets by tiles) a boar just made one tile east (inside every area tested) and one
		-- four tiles east (outside them all), this character at half health, then the spell is cast at once. "ext" makes them
		-- the way the Rally Cry test did (the engine's extended placement), which is when the old lookup missed one

		local A = SC.areaFoes and SC.areaFoes[player:getId()]
		for _, id in ipairs(A or {}) do
			local m = Monster(id)
			if m then m:remove() end
		end
		local p = player:getPosition()
		local made, rec = {}, { hp = player:getHealth() }
		for i, dx in ipairs({ 1, 4 }) do
			local q = Position(p.x + dx, p.y, p.z)
			local t = Tile(q)
			local m = t and not t:getTopCreature() and Game.createMonster("Bristle Boar", q, rest == "ext", true)
			if m then
				m:setMaxHealth(50000)
				m:addHealth(50000)
				made[i] = m:getId()
				rec[i] = { hp = m:getHealth(), speed = m:getSpeed() }
			end
		end
		player:addHealth(-math.floor(player:getHealth() / 2))
		rec.hp = player:getHealth()
		SC.areaFoes = SC.areaFoes or {}
		SC.areaFoes[player:getId()] = { made[1] or 0, made[2] or 0, rec = rec }
		out("ai4areaprep", player, { inside = made[1] and 1 or 0, outside = made[2] and 1 or 0 })
	elseif c == "arearead" then -- what the cast just did to the two boars and to this character; then clean up and reset
		local A = SC.areaFoes and SC.areaFoes[player:getId()]
		local f = {}
		for i, key in ipairs({ "in", "out" }) do
			local m = A and Monster(A[i])
			local r = A and A.rec[i]
			if m and r then
				f[key .. "_hit"] = (m:getHealth() < r.hp or m:getSpeed() < r.speed) and 1 or 0
				m:remove()
			else
				f[key .. "_hit"] = -1
			end
		end
		f.healed = A and (player:getHealth() > A.rec.hp) and 1 or 0
		f.spell = rest ~= "" and rest or "-"
		out("ai4area", player, f)
		if SC.areaFoes then SC.areaFoes[player:getId()] = nil end
		for id = 1, 600 do
			player:removeCondition(CONDITION_SPELLCOOLDOWN, CONDITIONID_DEFAULT, id)
		end
		for g = 1, 8 do
			player:removeCondition(CONDITION_SPELLGROUPCOOLDOWN, CONDITIONID_DEFAULT, g)
		end
		player:setMaxMana(math.max(player:getMaxMana(), 5000))
		player:addMana(5000)
		player:addHealth(player:getMaxHealth())
	elseif c == "tauntfoe" then -- (Rally Cry hold) "<monster>|<hitter>": a monster on the far side of the hitter from this
		-- character (the hitter is nearest), already on the hitter; then 34 one-second readings of whom it targets and follows.
		-- Both players are kept at full health so nobody dies during the reading.
		local mname, hname = rest:match("^(.-)|(.-)$")
		local b = hname and Player(hname)
		local m
		if b then
			local bp, tp = b:getPosition(), player:getPosition()
			local sx = bp.x > tp.x and 1 or (bp.x < tp.x and -1 or 0)
			local sy = bp.y > tp.y and 1 or (bp.y < tp.y and -1 or 0)
			m = Game.createMonster(mname, free(Position(bp.x + sx, bp.y + sy, bp.z)), true, true)
			player:registerEvent("SpireDevFoeDeath") -- a tank or hitter that dies says who killed it
			b:registerEvent("SpireDevFoeDeath")
			-- a Floor 1 boss hits a test character dead between the one-second heals: both get boss-proof health
			-- (played 2026-12-22: the Underkeeper, Twin Fang Warden and Vault Warden killed both, read as the boss "vanishing")
			for _, pl in ipairs({ player, b }) do
				pl:setMaxHealth(200000)
				pl:addHealth(200000)
			end
			if m then
				m:setMaxHealth(500000)
				m:addHealth(500000)
				m:addTarget(b, true)
				m:selectTarget(b)
				writeId(sparfile(b), m:getId())
			end
		end
		player:setMaxMana(math.max(player:getMaxMana(), 2000))
		player:addMana(2000)
		local mid, tid, bid = m and m:getId() or 0, player:getId(), b and b:getId() or 0
		out("ai4tauntfoe", player, { made = m and 1 or 0, monster = mname or "-" })
		for t = 0, 33 do
			addEvent(function()
				local mm, tk, hb = Monster(mid), Player(tid), Player(bid)
				if not mm or not tk then
					if t == 33 or not (SC.tauntGone or {})[mid] then
						SC.tauntGone = SC.tauntGone or {}
						SC.tauntGone[mid] = true
						logger.info("[LOADTEST] rv ai4twgone {} t={} monster={} tank={}", mname:gsub(" ", "_"), t, mm and 1 or 0, tk and 1 or 0)
					end
					return
				end
				local tankHp = tk:getHealth()
				for _, p in ipairs({ tk, hb }) do
					if p then p:addHealth(p:getMaxHealth()) end
				end
				local tg, fo = mm:getTarget(), mm.getFollowCreature and mm:getFollowCreature()
				local function who(c) return not c and "none" or (c == tk and "tank" or (hb and c == hb and "hitter" or c:getName())) end
				out("ai4tw", tk, { t = t, target = who(tg), follow = who(fo), dt = mm:getPosition():getDistance(tk:getPosition()),
					dh = hb and mm:getPosition():getDistance(hb:getPosition()) or -1, mana = tk:getMana(), monster = mm:getName(), putback = SpireSpells.holdPutBack or 0, tank_hp = tankHp, tank_max = tk:getMaxHealth() })
				if t == 33 then
					mm:remove()
				end
			end, t * 1000)
		end
	elseif c == "near" then -- (PvP by zone) stand next to that player
		local other = Player(rest)
		if other then
			local q = other:getPosition()
			for _, d in ipairs({ { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 }, { 1, 1 }, { -1, -1 }, { 1, -1 }, { -1, 1 } }) do
				local t = Tile(Position(q.x + d[1], q.y + d[2], q.z))
				if t and t:getGround() and not t:getTopCreature() and player:teleportTo(Position(q.x + d[1], q.y + d[2], q.z)) then
					break
				end
			end
		end
		out("ai4near", player, { found = other and 1 or 0 })
	elseif c == "pvp" then -- (PvP by zone) what the game says about this character now
		local pos = player:getPosition()
		local frags = 0
		for _, f in ipairs(SpirePvP.scope(player):get("frags") or {}) do
			frags = frags + (f.w or 1)
		end
		local bless = 0
		for i = 1, 8 do
			if player:hasBlessing(i) then bless = bless + 1 end
		end
		local hits = 0
		for _, m in ipairs(SpireCompanions.out(player)) do
			hits = hits + ((SpireCompanions.lastCast[m:getId()] or {}).hits or 0)
		end
		out("ai4pvp", player, { zone = SpirePvP.zoneAt(pos), skull = player:getSkull(), health = player:getHealth(), max = player:getMaxHealth(),
			ropes = player:getItemCount(3003), armor = player:getSlotItem(CONST_SLOT_ARMOR) and 1 or 0, level = player:getLevel(),
			frags = frags, bless = bless, pz = Tile(pos) and Tile(pos):hasFlag(TILESTATE_PROTECTIONZONE) and 1 or 0,
			companions = #SpireCompanions.out(player), comphits = hits, x = pos.x, y = pos.y, z = pos.z })
	elseif c == "tank" then -- (boss checks) the character survives standing beside any boss for a few seconds
		player:setMaxHealth(1000000)
		player:addHealth(1000000)
		out("ai4tank", player, { hp = player:getHealth() })
	elseif c == "die" then
		player:addHealth(-player:getHealth())
		out("ai4die", player, {})
	end
	return true
end
cmd:separator(" ")
cmd:groupType("normal")
cmd:register()
