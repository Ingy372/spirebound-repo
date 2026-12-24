-- Real-character checks for the 2026-12-21 night queue (tools/loadtest.py review --only FG1 / NR15 / HB19). Like
-- dev_review.lua: only when the server was started with SPIRE_LOADTEST=1 (a test copy; the live server never sets it),
-- and only for the loadbotN@localhost test accounts. Each command logs a "[LOADTEST] rv nq<what> <name> ..." line the
-- tool reads.
--   /nq boardprep <file>   FG1: off the Company Board (no cooldown), the board's window closed; stand beside
--                          Hearthgate's Company Board (point company_board) and write its "x y z id stackpos" into
--                          <file> (for the bot's "usefile"); logs whether the board stands there
--   /nq boardstate         FG1: log whether you are listed, for what and with which note
--   /nq saddle <file>      NR15: <file> (what the test client heard) emptied; Floor 2 open; The First Saddle at its last oat cake (two taken long ago, this week's
--                          herd, the near meadow), with a halter and one oat cake in the bag (then /hl10 goto meadow and
--                          /hl10 cake: the third cake through the game's own path)
--   /nq box <lead|gentle>  NR15: Floor 2 open; "lead": you are leading your pony home, standing against the rocks at
--                          2264,1257, with herd ponies of all three coats on every free tile round you; "gentle": you
--                          are gentling the Dun herd, in the open beside Dun ponies, with room round you
--   /nq boxstate           NR15: log the free tiles round you, the herd ponies next to you and how many stepped aside
--   /nq boxclear           NR15: the ponies /nq box made are gone again
--   /nq manor own <file>   HB19: you own Spire Manor (Floor 1's), its banners back in red; the outfit window's packet
--                          for your own outfit with a blue body goes into <file> (the bot sends it: the real outfit change)
--   /nq manor ownonly      HB19: you own Spire Manor; the banners are left as they hang (the game's own passes change them)
--   /nq manor hang         HB19: hang the banners in the owner's colour now; logs what came of it
--   /nq manor state        HB19: log the banners' colours and your outfit's body colour
--   /nq manor clear        HB19: the manor has no owner again, banners red
--   /nq party lead          QA23: you lead a party for the check, with the Meadow Wolf hunting task at 0 kills
--   /nq party join <role>   QA23: you join that party (the engine's invite and join) with the same task; role: mate,
--                          low or idle (for the log)
--   /nq party wolf <file>   QA23 (the leader): a tough Meadow Wolf beside you, the party round it (each role on its own
--                          side), its id into <file> (the bots' "attackfile")
--   /nq party state         QA23: log your role, level, party, distance to the leader, the task's kill count and
--                          whether you count as active (attacked or healed in the last minute)
--   /nq party fight         KL1: you are in a fight for a minute (closing the client then leaves your character standing)
--   /nq party calm          KL1: you stand in your town's temple, where a fight does not hold up a logout
--   /nq party killlead      KL1: the party's leader drops dead
--   /nq party settle        KL1: a party leader no longer in the game reads as "no leader" from now on, as it does in the
--                          engine some minutes after such a death (this test server only)
--   /nq party leave         KL1: you leave the party, as the client's button does
--   /nq forget <file>      6.3: <file> (what the test client heard before) emptied
--   /nq heard <file>       NR15: log how many packets the test client wrote into <file> (its "listen" step), whether
--                          one describes a creature as "hidden" (05) followed by your own id (the engine's summon fault
--                          that OTClient cannot read), and whether your led pony hides its health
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

local function write(file, line)
	local f = file and file ~= "" and io.open(file, "w")
	if f then
		f:write(line .. "\n")
		f:close()
	end
end

local boxed = {} -- player id -> the ponies /nq box made
local qa23 = { roles = {} } -- the party check: leader id, roles by player id, the wolf

local function freeRound(pos) -- tiles round pos a person could step onto now
	local n = 0
	for _, d in ipairs(SpireHerds.DIRS) do
		local t = Tile(Position(pos.x + d[1], pos.y + d[2], pos.z))
		if t and t:getGround() and not t:hasFlag(TILESTATE_BLOCKSOLID) and not t:hasFlag(TILESTATE_BLOCKPATH)
			and not t:getTopCreature() then
			n = n + 1
		end
	end
	return n
end

local BOARD = 2597 -- the notice board item (maps/hearthgate.py)

local function boardItem(at)
	local tile = at and Tile(at)
	return tile and tile:getItemById(BOARD)
end

local nq = TalkAction("/nq")
function nq.onSay(player, words, param)
	if not isBot(player) then
		return false
	end
	local cmd, rest = param:match("^%s*(%a+)%s*(.*)$")
	local name = player:getName()
	if cmd == "boardprep" then
		local C = SpireCompany
		C.entries[player:getId()] = nil
		C.lastChange[player:getId()] = nil
		player:unregisterEvent("SpireCompanyWindow")
		local at = WorldPoints and WorldPoints.company_board
		local board = boardItem(at)
		local stood = 0
		if board then
			for _, d in ipairs({ { 0, 1, DIRECTION_NORTH }, { 0, -1, DIRECTION_SOUTH }, { 1, 0, DIRECTION_WEST }, { -1, 0, DIRECTION_EAST } }) do
				local p = Position(at.x + d[1], at.y + d[2], at.z)
				local t = Tile(p)
				if t and t:getGround() and not t:hasFlag(TILESTATE_BLOCKSOLID) and not t:getTopCreature() then
					player:teleportTo(p, true)
					player:setDirection(d[3])
					stood = 1
					break
				end
			end
			write(rest, string.format("%d %d %d %d %d", at.x, at.y, at.z, board:getId(), Tile(at):getThingIndex(board)))
		end
		logger.info("[LOADTEST] rv nqboardprep {} board={} stood={} first={}", name, board and 1 or 0, stood,
			C.contents()[1] and C.contents()[1].key or "none")
	elseif cmd == "saddle" then
		local M, D = SpireMounts, SpireMountData
		if rest ~= "" then
			os.remove(rest)
		end
		if not Floors.get(1).bossDeadAt then
			Floors.recordClear(1, { "Loadbot" }, nil, 0) -- Floor 2 open on this test copy (/rv floorsreset undoes it)
		end
		if player:getItemCount(D.HALTER) < 1 then
			player:addItem(D.HALTER, 1)
		end
		if player:getItemCount(D.OAT_CAKE) < 1 then
			player:addItem(D.OAT_CAKE, 1)
		end
		M.setSaddle(player, { stage = "herd", started = os.time(), herd = M.weekHerd(os.time()), meadow = 1,
			offers = D.OFFERINGS - 1, last = 0 })
		local s = M.saddle(player)
		logger.info("[LOADTEST] rv nqsaddle {} stage={} herd={} offers={}", name, s.stage, s.herd, s.offers)
	elseif cmd == "box" then
		local M, H = SpireMounts, SpireHerds
		if not Floors.get(1).bossDeadAt then
			Floors.recordClear(1, { "Loadbot" }, nil, 0) -- Floor 2 open on this test copy (/rv floorsreset undoes it)
		end
		H.madeWay[player:getId()] = 0
		boxed[player:getId()] = boxed[player:getId()] or {}
		local made = boxed[player:getId()]
		local coats = { "Dun Fell Pony", "Grulla Fell Pony", "Red Dun Fell Pony" }
		local at, want
		if rest == "gentle" then
			M.setSaddle(player, { stage = "herd", started = os.time(), herd = M.herdOfName("Dun Fell Pony"), meadow = 1, offers = 0, last = 0 })
			at, want = Position(2250, 1240, 7), 2
			for dx = -3, 3 do -- an open spot near the reported one: every tile round it free
				for dy = -3, 3 do
					local q = Position(2264 + dx * 2, 1250 + dy * 2, 7)
					local ok = true
					for _, d in ipairs(SpireHerds.DIRS) do
						local t = Tile(Position(q.x + d[1], q.y + d[2], 7))
						if not t or not t:getGround() or t:hasFlag(TILESTATE_BLOCKSOLID) or t:getTopCreature() then
							ok = false
						end
					end
					if ok and Tile(q) and not Tile(q):getTopCreature() then
						at = q
						break
					end
				end
				if at.x ~= 2250 then
					break
				end
			end
		else
			M.setSaddle(player, { stage = "lead", started = os.time(), herd = M.herdOfName("Dun Fell Pony"), meadow = 1, offers = 3, last = 0 })
			at, want = Position(2264, 1257, 7), 8
		end
		player:teleportTo(at, true)
		local me = player:getPosition()
		local n = 0
		for i, d in ipairs(SpireHerds.DIRS) do
			local q = Position(me.x + d[1], me.y + d[2], me.z)
			local t = Tile(q)
			if n < want and t and t:getGround() and not t:hasFlag(TILESTATE_BLOCKSOLID) and not t:getTopCreature() then
				local name = rest == "gentle" and coats[1] or coats[(i % 3) + 1]
				local c = Game.createMonster(name, q, false, true)
				if c then
					table.insert(made, c:getId())
					n = n + 1
				end
			end
		end
		logger.info("[LOADTEST] rv nqbox {} mode={} x={} y={} ponies={} free={}", name, rest, me.x, me.y, n, freeRound(me))
	elseif cmd == "boxstate" then
		local me = player:getPosition()
		local near = 0
		for _, c in ipairs(Game.getSpectators(me, false, false, 1, 1, 1, 1)) do
			if c:isMonster() and SpireMounts.herdOfName(c:getName()) then
				near = near + 1
			end
		end
		logger.info("[LOADTEST] rv nqboxstate {} free={} near={} stepped={}", name, freeRound(me), near,
			SpireHerds.madeWay[player:getId()] or 0)
	elseif cmd == "boxclear" then
		for _, cid in ipairs(boxed[player:getId()] or {}) do
			local c = Monster(cid)
			if c then
				c:remove()
			end
		end
		boxed[player:getId()] = nil
		player:kv():scoped(SpireMounts.PKV):remove("state")
		logger.info("[LOADTEST] rv nqboxclear {}", name)
	elseif cmd == "manor" then
		local what, file = rest:match("^(%a+)%s*(.*)$")
		local house = SpireManor.house()
		local function colours()
			local out = {}
			for k = 1, SpireManor.BANNER_POINTS do
				local t = Tile(WorldPoints["manor_banner_" .. k])
				local c = "none"
				for name, id in pairs(SpireManor.BANNERS) do
					if t and t:getItemById(id) then
						c = name
					end
				end
				table.insert(out, c)
			end
			return table.concat(out, ",")
		end
		if what == "own" and house then
			house:setHouseOwner(player:getGuid())
			SpireManor.hangBanners("red")
			local o = player:getOutfit()
			local function u16(v) return string.format("%02x%02x", v % 256, math.floor(v / 256) % 256) end
			write(file, "d300" .. u16(o.lookType) .. string.format("%02x%02x%02x%02x%02x", o.lookHead, 88, o.lookLegs, o.lookFeet,
				o.lookAddons) .. "0000" .. "00000000" .. "00" .. "0000" .. "00")
		elseif what == "ownonly" and house then
			house:setHouseOwner(player:getGuid())
		elseif what == "hang" then
			local ok, n, c = pcall(SpireManor.hangBanners)
			logger.info("[LOADTEST] rv nqhang {} ok={} n={} colour={}", name, ok and 1 or 0, tostring(n), tostring(c))
		elseif what == "clear" and house then
			house:setHouseOwner(0)
			SpireManor.hangBanners()
		end
		logger.info("[LOADTEST] rv nqmanor {} what={} owner={} banners={} body={}", name, what or "none",
			house and house:getOwnerGuid() == player:getGuid() and 1 or 0, colours(), player:getOutfit().lookBody)
	elseif cmd == "party" then
		local what, file = rest:match("^(%a+)%s*(.*)$")
		local function task()
			local sc = SpireTasks.scope(player)
			sc:set("active", "t1_meadowwolf")
			sc:set("kills", 0)
			sc:remove("botHalf")
			for _, q in ipairs(SpireQuests.list) do -- KL1: and Tempered in the Field (15 Meadow Wolves) running at 0
				if q.id == "q1_temper" then
					player:setStorageValue(q.storage, 1)
					player:setStorageValue(q.killStorage, 0)
				end
			end
		end
		if what == "lead" then
			qa23.lead, qa23.roles = player:getId(), { [player:getId()] = "lead" }
			local party = player:getParty()
			if party then
				party:removeMember(player)
			end
			task()
		elseif what == "join" then
			local lead = qa23.lead and Player(qa23.lead)
			qa23.roles[player:getId()] = file
			task()
			if lead then
				player:teleportTo(lead:getPosition(), true)
				SpireCompany.joinParty(lead, player)
			end
		elseif what == "wolf" then
			local me = player:getPosition()
			local w = Position(me.x + 1, me.y, me.z)
			local side = { mate = Position(w.x + 1, w.y, w.z), low = Position(w.x, w.y + 1, w.z), idle = Position(w.x, w.y - 1, w.z) }
			for pid, role in pairs(qa23.roles) do
				local p = Player(pid)
				if p and side[role] then
					p:teleportTo(side[role], true)
				end
			end
			local wolf = Game.createMonster("Meadow Wolf", w, false, true)
			if wolf then
				wolf:setMaxHealth(400)
				wolf:setHealth(400)
				qa23.wolf = wolf:getId()
				write(file, tostring(wolf:getId()))
			end
			logger.info("[LOADTEST] rv nqqa23wolf {} wolf={}", name, wolf and 1 or 0)
		elseif what == "fight" then
			local c = Condition(CONDITION_INFIGHT)
			c:setParameter(CONDITION_PARAM_TICKS, 60000)
			player:addCondition(c)
		elseif what == "calm" then
			player:teleportTo(player:getTown():getTemplePosition(), true)
			local tile = Tile(player:getPosition())
			logger.info("[LOADTEST] rv nqcalm {} safe={}", name, tile and tile:hasFlag(TILESTATE_PROTECTIONZONE) and 1 or 0)
		elseif what == "killlead" then
			local gone = qa23.lead and Player(qa23.lead)
			logger.info("[LOADTEST] rv nqkilllead {} found={} client={}", name, gone and 1 or 0, gone and gone:getClient() and gone:getIp() ~= 0 and 1 or 0)
			if gone then
				gone:addHealth(-gone:getHealth())
			end
		elseif what == "settle" then
			-- the engine drops a dead leader's character from memory only after some minutes (seen 2026-12-24 on the canyon
			-- test server); until then getLeader() still finds it. Here a leader no longer in the game reads as none at once.
			local real = Party.getLeader
			Party.getLeader = function(party)
				local l = real(party)
				return l and Player(l:getId()) and l or nil
			end
		elseif what == "leave" and player:getParty() then
			player:getParty():removeMember(player)
		end
		local lead = qa23.lead and Player(qa23.lead)
		local party = player:getParty()
		local dist = lead and player:getPosition():getDistance(lead:getPosition()) or -1
		logger.info("[LOADTEST] rv nqqa23 {} what={} role={} level={} party={} sameparty={} dist={} kills={} active={} wolfalive={} wolfhp={} quest={} leader={} members={} exp={} boss={} shared={}", name,
			what or "none", qa23.roles and qa23.roles[player:getId()] or "none", player:getLevel(), party and 1 or 0,
			(party and lead and lead:getParty() == party) and 1 or 0, dist, SpireTasks.scope(player):get("kills") or 0,
			(SpireProgress.activeAt[player:getId()] and os.time() - SpireProgress.activeAt[player:getId()] <= SpireProgress.ACTIVE_SECONDS) and 1 or 0,
			(qa23.wolf and Monster(qa23.wolf)) and 1 or 0, (qa23.wolf and Monster(qa23.wolf)) and Monster(qa23.wolf):getHealth() or 0,
			player:getStorageValue(50136), (party and party:getLeader()) and 1 or 0, party and #party:getMembers() or 0, player:getExperience(),
			(party and party:getLeader()) and qa23.roles[party:getLeader():getId()] or "none",
			(party and party:isSharedExperienceActive() and party:isSharedExperienceEnabled()) and 1 or 0)
	elseif cmd == "forget" then
		if rest ~= "" then
			os.remove(rest)
		end
	elseif cmd == "heard" then
		local n, first, wrong = 0, -1, 0
		local id = player:getId()
		local mine = "05" .. string.format("%02x%02x%02x%02x", id % 256, math.floor(id / 256) % 256,
			math.floor(id / 65536) % 256, math.floor(id / 16777216) % 256)
		local f = rest ~= "" and io.open(rest, "r")
		if f then
			for line in f:lines() do
				n = n + 1
				local at, hex = line:match("^(%d+)%s+(%x+)")
				if first < 0 then
					first = tonumber(at) or -1
				end
				local from = 1
				while hex do -- whole bytes only (an odd position would straddle two bytes)
					local s = hex:find(mine, from, true)
					if not s then
						break
					end
					if s % 2 == 1 then
						wrong = 1
						break
					end
					from = s + 1
				end
			end
			f:close()
		end
		local led = SpireMounts.ledPony and SpireMounts.ledPony(player)
		logger.info("[LOADTEST] rv nqheard {} packets={} offset={} wrong={} hidden={} led={}", name, n, first, wrong,
			led and led:isHealthHidden() and 1 or 0, led and 1 or 0)
	elseif cmd == "boardstate" then
		local e = SpireCompany.entries[player:getId()]
		local noteIndex = 0
		for i, n in ipairs(SpireCompany.NOTES) do
			if e and n == e.note then
				noteIndex = i
			end
		end
		logger.info("[LOADTEST] rv nqboard {} listed={} content={} note={}", name, e and 1 or 0, e and e.content or "none", noteIndex)
	end
	return true
end
nq:separator(" ")
nq:groupType("normal")
nq:register()
