-- Real-character checks for Floor 2's mounts (roadmap HL10; tools/loadtest.py review --only HL10). Like dev_hl6.lua:
-- only when the server was started with SPIRE_LOADTEST=1 (tools/loadtest.py does that on its own test copy; the live
-- server never sets it), and only for the loadbotN@localhost test accounts. The commands set the scene and write what
-- the test client should do next into a file; the client does the real thing (talks, buys, offers the oat cake to the
-- pony, walks, presses the mount key, attacks) and the game's own path does the rest. Each logs "[LOADTEST] rv ..." lines.
--   /hl10 prep            Floor 2 open, this character's First Saddle forgotten, the stables opened, 400 gold
--   /hl10 grant <key|all> the mount with that key (or all seven), to the whole account (rules tests that skip the quest)
--   /hl10 use <key> <file> the outfit window's packet picking that mount, into the file (the client sends it)
--   /hl10 goto <where>    town | wyn | iwan | meadow | nearhome | stable | under | lab1 | lab2 | boss  (the led pony comes along)
--   /hl10 state           what the game says now (riding, speed, quest stage, mounts, title, position)
--   /hl10 hitme           one real hit through the engine's combat (no attacker: a falling stone)
--   /hl10 roe <file>      a harmless roe beside you; its id into the file (the client attacks it)
--   /hl10 prowl / calm    a hostile ridge cat beside the led pony / gone again
--   /hl10 cake <file>     the oat cakes moved to the ammunition slot, and "use on creature" on the nearest pony of your herd
--   /hl10 walkwyn <file>  the steps from here to beside Stablehand Wyn
--   /hl10 trail           a Trail meal (the dish's speed against the mount's: the larger counts)
--   /hl10 calf            the Crowned Calf's roll, its bad-luck limit and its share across a party
--   /hl10 scan            covered tiles in both labyrinths and both stables' doors (read by the rules case)
--   /hl10 speedlevel      a level's worth of speed, measured (base speed at this level and the next)
if os.getenv("SPIRE_LOADTEST") ~= "1" then
	return
end

local M = SpireMounts
local D = SpireMountData
M.debug = true -- (test copy only) every mount attempt is logged

local function isBot(player)
	local q = db.storeQuery("SELECT `email` FROM `accounts` WHERE `id` = " .. player:getAccountId())
	local email = q and Result.getString(q, "email")
	if q then
		Result.free(q)
	end
	return email and email:match("^loadbot%d*@localhost$") ~= nil
end

local function write(file, text)
	local f = io.open(file, "w")
	if f then
		f:write(text)
		f:close()
	end
end

local function free(pos, r)
	for d = 0, r or 4 do
		for dx = -d, d do
			for dy = -d, d do
				if math.max(math.abs(dx), math.abs(dy)) == d then
					local q = Position(pos.x + dx, pos.y + dy, pos.z)
					local t = Tile(q)
					if t and t:isWalkable(false, true, false, false, false) and not t:getTopCreature() then
						return q
					end
				end
			end
		end
	end
	return pos
end

-- the steps from `from` to beside `to`: breadth-first over walkable tiles (as dev_hl6.lua)
local LETTER = { [1] = { [0] = "e" }, [-1] = { [0] = "w" }, [0] = { [1] = "s", [-1] = "n" } }
local function steps(from, to)
	local function key(x, y) return x * 4096 + y end
	local prev, queue, head = { [key(from.x, from.y)] = false }, { { from.x, from.y } }, 1
	local goal
	while head <= #queue do
		local x, y = queue[head][1], queue[head][2]
		head = head + 1
		if math.max(math.abs(x - to.x), math.abs(y - to.y)) == 1 then
			goal = { x, y }
			break
		end
		for _, dd in ipairs({ { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 } }) do
			local nx, ny = x + dd[1], y + dd[2]
			if math.abs(nx - from.x) <= 40 and math.abs(ny - from.y) <= 40 and prev[key(nx, ny)] == nil then
				local t = Tile(Position(nx, ny, from.z))
				if t and t:isWalkable(false, true, true, false, false) then
					prev[key(nx, ny)] = key(x, y)
					table.insert(queue, { nx, ny })
				end
			end
		end
	end
	if not goal then
		return ""
	end
	local out, k = {}, key(goal[1], goal[2])
	while prev[k] do
		local px = prev[k]
		local dx, dy = math.floor(k / 4096) - math.floor(px / 4096), (k % 4096) - (px % 4096)
		table.insert(out, 1, LETTER[dx][dy])
		k = px
	end
	return table.concat(out)
end

local function P(name)
	local p = WorldPoints[name]
	return p and Position(p.x, p.y, p.z) or nil
end

local function npcPos(name)
	local c = Creature(name)
	return c and c:getPosition() or nil
end

local function nearestPony(player, herd)
	local want = M.ponyOfHerd(herd).name
	local best, bd = nil, 99
	local pp = player:getPosition()
	for _, c in ipairs(Game.getSpectators(pp, false, false, 12, 12, 12, 12)) do
		if c:isMonster() and c:getName() == want then
			local q = c:getPosition()
			local d = math.max(math.abs(q.x - pp.x), math.abs(q.y - pp.y))
			if d < bd then
				best, bd = c, d
			end
		end
	end
	return best
end

local function moveLed(player, to)
	local pony = M.ledPony(player)
	if pony then
		pony:teleportTo(free(to, 3), true)
	end
end

local prowler = {}

local function logState(player, tag)
	local pid = player:getId()
	local s = M.saddle(player)
	local r = M.riders[pid]
	local pos = player:getPosition()
	local owned = 0
	for _ in pairs(M.accountMounts(player:getAccountId())) do
		owned = owned + 1
	end
	local pony = M.ledPony(player)
	logger.info("[LOADTEST] rv {} {} riding={} settled={} speed={} base={} bonus={} stage={} herd={} meadow={} offers={} "
		.. "owned={} has1={} has7={} title={} led={} ledspeed={} home={} lock={} x={} y={} z={} cakes={} halter={} gold={} stalls={} pz={} look={} px={} py={}",
		tag or "hl10state", player:getName(), M.isRiding(player) and 1 or 0, (r and r.settled) and 1 or 0, player:getSpeed(),
		player:getBaseSpeed(), r and r.bonus or 0, s.stage or "none", s.herd or 0, s.meadow or 0, s.offers or 0, owned,
		player:hasMount(1) and 1 or 0, player:hasMount(7) and 1 or 0,
		player:kv():scoped("spirebound-titles"):get(D.TITLE) and 1 or 0, pony and 1 or 0, pony and pony:getSpeed() or 0,
		M.ponyHome(player) and 1 or 0, M.lockLeft(M.lastBlow[pid], M.nowMs()), pos.x, pos.y, pos.z,
		player:getItemCount(D.OAT_CAKE), player:getItemCount(D.HALTER), player:getMoney() + player:getBankBalance(),
		M.stalled.owner == pid and #M.stalled.ids or 0, Tile(pos) and Tile(pos):hasFlag(TILESTATE_PROTECTIONZONE) and 1 or 0,
		player:getOutfit().lookMount, pony and pony:getPosition().x or 0, pony and pony:getPosition().y or 0)
end

local function scanBox(x1, y1, x2, y2, z)
	local walk, open = 0, 0
	for x = x1, x2 do
		for y = y1, y2 do
			local pos = Position(x, y, z)
			local t = Tile(pos)
			if t and t:getGround() and t:isWalkable(false, true, true, false, false) then
				walk = walk + 1
				if not M.placeReasonAt(pos) then
					open = open + 1
				end
			end
		end
	end
	return walk, open
end

local hl10 = TalkAction("/hl10")
function hl10.onSay(player, words, param)
	if not isBot(player) then
		return false
	end
	local cmd, a, b = param:match("^%s*(%a+)%s*(%S*)%s*(%S*)")
	local pid = player:getId()
	if cmd == "prep" then
		if not Floors.get(1).bossDeadAt then
			Floors.recordClear(1, { "Loadbot" }, nil, 0) -- Floor 2 open on this test copy (/rv floorsreset undoes it)
		end
		player:kv():scoped(M.PKV):remove("state")
		M.gentling[pid] = nil
		local acc, g = player:getAccountId(), kv.scoped(M.KV)            -- a fresh account: no mounts, never paid, no calf wait
		for _, k in ipairs({ "acc-", "paid-", "calf-" }) do
			g:remove(k .. acc)
		end
		for _, m in ipairs(D.MOUNTS) do
			player:removeMount(m.id)
		end
		player:kv():scoped("spirebound-titles"):remove(D.TITLE)
		player:setBankBalance(0)
		player:addMoney(400)
		local doors, signs = M.setStables(true)
		logger.info("[LOADTEST] rv hl10prep {} open={} doors={} signs={}", player:getName(), M.ridingOpen() and 1 or 0, doors, signs)
	elseif cmd == "grant" and a == "all" then
		for _, m in ipairs(D.MOUNTS) do
			M.grant(player, m.id)
		end
		logState(player, "hl10grant")
	elseif cmd == "use" then                                   -- the mount the mount key rides (as the outfit window sets it)
		-- the outfit window's packet (as the client sends it when a mount is picked, not ridden): written for the client
		local m = M.byKey(a)
		local o = player:getOutfit()
		local function u16(v) return string.format("%02x%02x", v % 256, math.floor(v / 256) % 256) end
		local hex = m and ("d300" .. u16(o.lookType) .. string.format("%02x%02x%02x%02x%02x", o.lookHead, o.lookBody, o.lookLegs,
			o.lookFeet, o.lookAddons) .. u16(m.look) .. "00000000" .. "00" .. "0000" .. "00") or ""
		write(b ~= "" and b or "/tmp/hl10_outfit.txt", hex)
		logger.info("[LOADTEST] rv hl10use {} mount={} packet={}", player:getName(), m and m.id or 0, hex)
	elseif cmd == "grant" then
		local m = M.byKey(a)
		if m then
			M.grant(player, m.id)
		end
		logState(player, "hl10grant")
	elseif cmd == "goto" then
		local to
		local wyn = M.wynPos()
		if a == "town" or a == "wyn" then
			to = wyn and free(Position(wyn.x, wyn.y + (a == "town" and 4 or 1), wyn.z), 3)
		elseif a == "iwan" then
			local q = npcPos(M.IWAN)
			to = q and free(q, 2)
		elseif a == "meadow" then
			local s = M.saddle(player)
			local q = M.meadowPos(s.herd or 1, s.meadow or 1)
			local pony = q and nil
			if q then
				player:teleportTo(free(q, 4), true)
				pony = nearestPony(player, s.herd or 1)
			end
			to = pony and free(pony:getPosition(), 1) or (q and free(q, 4))
		elseif a == "nearhome" then
			to = wyn and free(Position(wyn.x, wyn.y + 14, wyn.z), 4)
		elseif a == "under" then
			to = P("f2_cistern_entry")
		elseif a == "lab1" then
			to = free(P("f2_lab1_up"), 3)
		elseif a == "lab2" then
			to = free(P("f2_lab2_down"), 3)
		elseif a == "stable" then
			to = free(Position(2188, 1227, 7), 2)
		elseif a == "boss" then
			to = free(P("boss_room_floor1"), 3)
		end
		if to then
			local leading = M.saddle(player).stage == "lead"
			player:teleportTo(to, true)
			if leading then -- (a jump the player never makes: the engine drops a follower left far behind, so it is led again here)
				if M.ledPony(player) then
					moveLed(player, to)
				else
					M.startLead(player, nil)
				end
			end
		end
		logState(player, "hl10goto")
	elseif cmd == "state" then
		logState(player)
	elseif cmd == "plainlook" then                             -- a Tibia citizen's outfit, which has riding frames (ours do not yet)
		local o = player:getOutfit()
		o.lookType, o.lookAddons, o.lookMount = 128, 0, 0
		player:setOutfit(o)
		logState(player, "hl10plain")
	elseif cmd == "ride" then                                  -- (diagnosis) the mount shown through the script's outfit call
		local o = player:getOutfit()
		local m = M.byKey(a ~= "" and a or "fell_pony_dun")
		o.lookMount = m.look
		player:setOutfit(o)
		logState(player, "hl10ride")
	elseif cmd == "stalls" then
		logState(player, "hl10stalls")
	elseif cmd == "hitme" then
		doTargetCombatHealth(0, player, COMBAT_PHYSICALDAMAGE, -3, -3, CONST_ME_DRAWBLOOD)
		logState(player, "hl10hit")
	elseif cmd == "roe" then
		local m = Game.createMonster("Highland Roe", free(player:getPosition(), 1), false, true)
		if m then
			m:changeSpeed(-m:getSpeed()) -- it stands (a shy roe would run from a Vanguard's fists before the first swing)
		end
		write(a, m and tostring(m:getId()) or "0")
		logger.info("[LOADTEST] rv hl10roe {} id={}", player:getName(), m and m:getId() or 0)
	elseif cmd == "prowl" then
		local pony = M.ledPony(player)
		local at = pony and pony:getPosition() or player:getPosition()
		local m = Game.createMonster("Ridge Cat", free(Position(at.x + 2, at.y, at.z), 2), false, true)
		prowler[pid] = m and m:getId()
		logState(player, "hl10prowl")
	elseif cmd == "calm" then
		local m = prowler[pid] and Monster(prowler[pid])
		if m then
			m:remove()
		end
		prowler[pid] = nil
		logState(player, "hl10calm")
	elseif cmd == "cake" then
		-- one cake out of the bag onto the ground at your feet (the client then holds it out from there to the pony)
		local s = M.saddle(player)
		local pony = nearestPony(player, s.herd or 1)
		local line = ""
		if pony and player:removeItem(D.OAT_CAKE, 1) then
			local here = player:getPosition()
			local it = Game.createItem(D.OAT_CAKE, 1, here)
			local t = Tile(here)
			if it and t then
				line = string.format("%d %d %d %d %d %d", here.x, here.y, here.z, D.OAT_CAKE, t:getThingIndex(it), pony:getId())
			end
		end
		write(a, line)
		local dist = pony and player:getPosition():getDistance(pony:getPosition()) or -1
		if pony then -- the offering through the game's own oat-cake path (the headless client cannot aim at a creature)
			local it = Tile(player:getPosition()) and Tile(player:getPosition()):getItemById(D.OAT_CAKE)
			if it then
				M.offer(player, it, pony)
			end
		end
		logger.info("[LOADTEST] rv hl10cake {} dist={}", player:getName(), dist)
	elseif cmd == "walkwyn" then
		local wyn = npcPos(M.WYN) or M.wynPos()
		write(a, wyn and steps(player:getPosition(), wyn) or "")
		logState(player, "hl10walk")
	elseif cmd == "trail" then
		local dish
		for _, d in ipairs(SpireDepthData.cooking.dishes or {}) do
			if d.family == "trail" then
				dish = d
			end
		end
		if dish then
			SpireCooking.eat(player, dish, 1)
		end
		addEvent(function(cid)
			local p = Player(cid)
			if p then
				M.applyBonus(p)
				logger.info("[LOADTEST] rv hl10trail {} trail={} bonus={} speed={} base={}", p:getName(), M.trailSpeed(p),
					M.riders[cid] and M.riders[cid].bonus or 0, p:getSpeed(), p:getBaseSpeed())
				SpireCooking.stop(p, true)
			end
		end, 1500, pid)
	elseif cmd == "calf" then
		local acc = player:getAccountId()
		local g = kv.scoped(M.KV)
		local have = M.accountMounts(acc)                                         -- (the rules case owns every mount: forget the calf)
		have["m7"] = nil
		g:set("acc-" .. acc, have)
		player:removeMount(7)
		g:set("calf-" .. acc, 0)
		local miss = M.onBossKill("Crowned Aurochs", { player:getName() }, 0.99) -- a missed roll: one more kill waited
		local waited = g:get("calf-" .. acc)
		g:set("calf-" .. acc, D.CALF_PITY - 1)                                   -- at the bad-luck limit: it comes anyway
		local pity = M.onBossKill("Crowned Aurochs", { player:getName() }, 0.99)
		local again = M.onBossKill("Crowned Aurochs", { player:getName() }, 0.0) -- owned already: nobody rolls
		local share = M.calfWinner({ ["A"] = 3, ["B"] = 9, ["C"] = 0 }, 0.01)    -- a lucky party roll: the longest wait wins
		logger.info("[LOADTEST] rv hl10calf {} miss={} waited={} pity={} again={} share={} has7={}", player:getName(),
			miss or "none", waited or 0, pity or "none", again or "none", share or "none", player:hasMount(7) and 1 or 0)
	elseif cmd == "scan" then
		local w1, o1, w2, o2 = 0, 0, 0, 0
		for z = 5, 7 do
			local w, o = scanBox(1210, 1012, 1253, 1042, z) -- Floor 1's labyrinth (maps/layout_floor1.py, the Pass box)
			w1, o1 = w1 + w, o1 + o
		end
		for z = 5, 7 do
			local w, o = scanBox(2120, 1007, 2180, 1046, z) -- Floor 2's labyrinth (maps/floor2_spire.py TOWER)
			w2, o2 = w2 + w, o2 + o
		end
		local doors, signs = M.setStables(M.ridingOpen())
		logger.info("[LOADTEST] rv hl10scan {} lab1walk={} lab1open={} lab2walk={} lab2open={} doors={} signs={}",
			player:getName(), w1, o1, w2, o2, doors, signs)
	elseif cmd == "speedlevel" then
		local b0, l0 = player:getBaseSpeed(), player:getLevel()
		player:addExperience(Game.getExperienceForLevel(l0 + 1) - player:getExperience() + 1, false)
		logger.info("[LOADTEST] rv hl10speedlevel {} level={} base={} level2={} base2={}", player:getName(), l0, b0,
			player:getLevel(), player:getBaseSpeed())
	end
	return true
end
hl10:groupType("normal")
hl10:separator(" ")
hl10:register()
