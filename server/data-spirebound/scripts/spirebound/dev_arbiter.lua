-- Real-character checks for the Arbiter, version 2 (tools/arbiter/arbiter_play.py). Like dev_review.lua: only when the
-- server was started with SPIRE_LOADTEST=1 (the play tool does that on its own test copy; the live server never sets
-- it), and only for the loadbotN@localhost test accounts. Each command does one thing to a real, logged-in character
-- through the game's own code and logs a "[LOADTEST] arb <what> <name> key=value ..." line the tool reads.
--   /arb state                  log level, money, place, the Arbiter's band and running events
--   /arb pay <n>                put n gold in the bank (a starting balance, not income), then pay n for a service
--                               through the game's shared payment (Player.removeMoneyBank): gold out
--   /arb think                  the instinct layer decides now (as its 20-minute clock would); logs what it started
--   /arb endall                 end every running event now (their scorecards are written)
--   /arb lua <name>             run the named check from SpireArbiterDev (the later steps add theirs)
-- On Jay's PC (SPIRE_DEV=1) one more command, for Claude's client test characters only (the autopilot@localhost
-- accounts, like /pilot): /arb gm <why|undo|pause|resume|favour|dial|trust> ..., the same as Jay's /arbiter, so a
-- client test can see Jay's controls work without Jay's own account.
if os.getenv("SPIRE_LOADTEST") ~= "1" and os.getenv("SPIRE_DEV") ~= "1" then
	return
end

local A = SpireArbiter
SpireArbiterDev = SpireArbiterDev or {}

local function isBot(player)
	local q = db.storeQuery("SELECT `email` FROM `accounts` WHERE `id` = " .. player:getAccountId())
	local email = q and Result.getString(q, "email")
	if q then
		Result.free(q)
	end
	return email and email:match("^loadbot%d*@localhost$") ~= nil
end

local function isPilot(player)
	local q = db.storeQuery("SELECT `email` FROM `accounts` WHERE `id` = " .. player:getAccountId())
	local email = q and Result.getString(q, "email")
	if q then
		Result.free(q)
	end
	return email and email:match("^autopilot%d*@localhost$") ~= nil
end

local function out(what, player, kv)
	local parts = {}
	for k, v in pairs(kv or {}) do
		table.insert(parts, k .. "=" .. tostring(v):gsub("%s", "_"))
	end
	table.sort(parts)
	logger.info("[LOADTEST] arb {} {} {}", what, player:getName(), table.concat(parts, " "))
end
SpireArbiterDev.out = out

local cmd = TalkAction("/arb")
function cmd.onSay(player, words, param)
	param = (param or ""):gsub("^%s+", ""):gsub("%s+$", "")
	local sub, rest = param:match("^(%S*)%s*(.*)$")
	if sub == "gm" and isPilot(player) then
		local c, r = rest:match("^(%S*)%s*(.*)$")
		local fn = A.gmCommands[c]
		if fn then
			fn(player, r)
			logger.info("[Spirebound] Arbiter control /arbiter {} {} by test character {}", c, r, player:getName())
		else
			player:sendCancelMessage("/arb gm why | undo | pause | resume | favour <ground> <v> | dial <name> <v> | trust")
		end
		return true
	end
	if not isBot(player) or os.getenv("SPIRE_LOADTEST") ~= "1" then
		return true
	end
	if sub == "state" then
		local pos = player:getPosition()
		out("state", player, { level = player:getLevel(), money = player:getMoney() + player:getBankBalance(), place = A.placeOf(pos),
			band = A.band(A.onlineCount()).id, runs = #A.runs, online = A.onlineCount() })
	elseif sub == "pay" then
		local n = tonumber(rest) or 100
		player:setBankBalance(player:getBankBalance() + n)
		local ok = player:removeMoneyBank(n)
		out("pay", player, { ok = ok and 1 or 0, n = n })
	elseif sub == "think" then
		local run, why = A.think(true)
		out("think", player, { kind = run and run.kind or "none", ground = run and run.ground or "-", why = why or "" })
	elseif sub == "endall" then
		local n = #A.runs
		for i = #A.runs, 1, -1 do
			A.endEvent(A.runs[i])
		end
		A.flush(os.time())
		out("endall", player, { ended = n })
	elseif sub == "lua" then
		local name, arg = rest:match("^(%S+)%s*(.*)$")
		local fn = name and SpireArbiterDev[name]
		if not fn then
			out("lua", player, { error = "no_check_" .. tostring(name) })
		else
			local ok, kv = pcall(fn, player, arg)
			out(name, player, ok and kv or { error = tostring(kv) })
		end
	else
		player:sendCancelMessage("/arb state | pay <n> | think | endall | lua <name>")
	end
	return true
end
cmd:separator(" ")
cmd:groupType("normal")
cmd:register()

-- AI2e checks
SpireArbiterDev.favour = function(player)
	local gid = A.groundAt(player:getPosition())
	local paid = A.favourPaid[player:getGuid()] or {}
	return { ground = gid or "-", favour = string.format("%.2f", gid and A.favourOf(gid) or 0), kills = paid.kills or 0,
		extra = math.floor((paid.extra or 0) + 0.5), percent = string.format("%.2f", paid.percent or 0) }
end
SpireArbiterDev.grow = function(player)
	return { grew = A.growFavour(os.time()) }
end
SpireArbiterDev.dial = function(player, arg)
	local name, v = arg:match("^(%a+)%s+(%-?[%d.]+)$")
	local nv, why = A.setDial(name or "", v, "test move")
	return { name = name or "-", value = nv or "refused", why = why or "", now = name and A.dial(name) or "-" }
end
SpireArbiterDev.undo = function(player)
	local line, why = A.undo()
	return { undone = line or "nothing", why = why or "" }
end
SpireArbiterDev.setfavour = function(player, arg)
	local gid, v = arg:match("^([%w_]+)%s+([%d.]+)$")
	A.writeDial("favour:" .. gid, tonumber(v), A.day(os.time()), "test")
	return { ground = gid, favour = v }
end

-- AI2f checks
local function mkv(p)
	return p:kv():scoped("spirebound-arbiter")
end
SpireArbiterDev.kills = function(player, arg) -- "/arb lua kills <n> <monster name>": your count of that monster is n
	local n, name = arg:match("^(%d+)%s+(.+)$")
	mkv(player):set("k_" .. name, tonumber(n))
	return { monster = name, count = n }
end
SpireArbiterDev.waited = function(player, arg) -- "/arb lua waited <hours>": your last moment was that long ago
	mkv(player):set("mLast", os.time() - math.floor((tonumber(arg) or 1) * 3600))
	return { hours = arg }
end
SpireArbiterDev.moments = function(player)
	local count = mkv(player):get("mDay") == math.floor(os.time() / 86400) and (mkv(player):get("mCount") or 0) or 0
	local lines = A.ledgerLines(player)
	local listed = 0
	for _, l in ipairs(lines) do
		if l:match("^  %d%d %a%a%a %d%d:%d%d  ") then
			listed = listed + 1
		end
	end
	return { today = count, listed = listed, style = A.styleOf(player) }
end

-- AI2g checks
SpireArbiterDev.arcsauto = function(player, arg) -- "/arb lua arcsauto off|on": the Arbiter's own arc starts
	A.setState("arcs_auto", arg)
	return { auto = arg }
end
SpireArbiterDev.arc = function(player, arg) -- "/arb lua arc <kind> <ground|-> <threat>": start an arc
	local kind, ground, threat = arg:match("^(%a+)%s+(%S+)%s+(%d+)$")
	local a, why = A.startArc(kind, ground ~= "-" and ground or nil, tonumber(threat))
	return { kind = kind, ground = a and a.ground or "-", threat = threat, why = why or "" }
end
SpireArbiterDev.arcstate = function(player)
	local a = A.arc
	return { kind = a and a.kind or "none", threat = a and math.floor(a.threat) or 0, stage = a and a.stage or 0, mood = A.mood(),
		marching = a and a.leader and 1 or 0, scar = A.state("scar_pending") or "" }
end

-- AI2i2 checks: the boosted creature of a played day
SpireArbiterDev.boosted = function(player) -- "/arb lua boosted": today's boosted creature and the homes it was judged by
	local home = A.boostHomes()
	return { today = SpireBoost.today and SpireBoost.today() or "-", chosen = A.state("boosted_" .. SpireBoost.dayNumber()) or "none",
		wolf = home["Meadow Wolf"] or "none", sentinel = home["Ruin Sentinel"] or "none" }
end

-- AI2f2 checks: the four moments through real play (the client walks, fishes and forms parties itself)
SpireArbiterDev.attemple = function(player) -- "/arb lua attemple": stand on Hearthgate's temple (the scene, as a login there)
	local t = WorldPoints.temple_hearthgate
	player:teleportTo(Position(t.x, t.y, t.z), true)
	return { place = A.placeOf(player:getPosition()) }
end
-- "/arb lua walkplace <place> <file>": write the steps (n/e/s/w) from here to the nearest tile that counts as that place
-- in the ledger ("wilds", "town" or a ground id); the client walks them with its own step packets
SpireArbiterDev.walkplace = function(player, arg)
	local want, file = arg:match("^(%S+)%s+(%S+)$")
	local from = player:getPosition()
	local function key(x, y) return x * 4096 + y end
	local prev, queue, head, goal = { [key(from.x, from.y)] = false }, { { from.x, from.y } }, 1, nil
	while head <= #queue do
		local x, y = queue[head][1], queue[head][2]
		head = head + 1
		if A.placeOf(Position(x, y, from.z)) == want and (x ~= from.x or y ~= from.y) then
			goal = { x, y }
			break
		end
		for _, d in ipairs({ { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 } }) do
			local nx, ny = x + d[1], y + d[2]
			if math.abs(nx - from.x) <= 120 and math.abs(ny - from.y) <= 120 and prev[key(nx, ny)] == nil then
				local t = Tile(Position(nx, ny, from.z))
				if t and t:isWalkable(false, true, true, false, false) then
					prev[key(nx, ny)] = key(x, y)
					table.insert(queue, { nx, ny })
				end
			end
		end
	end
	local out = {}
	if goal then
		local LETTER = { [1] = { [0] = "e" }, [-1] = { [0] = "w" }, [0] = { [1] = "s", [-1] = "n" } }
		local k = key(goal[1], goal[2])
		-- a few steps further in, so a tick finds the character inside, not on the line
		while prev[k] do
			local px = prev[k]
			table.insert(out, 1, LETTER[math.floor(k / 4096) - math.floor(px / 4096)][(k % 4096) - (px % 4096)])
			k = px
		end
		local last = out[#out]
		for _ = 1, 4 do
			table.insert(out, last)
		end
	end
	local f = io.open(file, "w")
	if f then
		f:write(table.concat(out))
		f:close()
	end
	return { want = want, steps = #out, from = A.placeOf(from) }
end
SpireArbiterDev.place = function(player) -- "/arb lua place": where the ledger counts you, and your party
	local party = player:getParty()
	return { place = A.placeOf(player:getPosition()), party = party and (1 + #party:getMembers()) or 0, level = player:getLevel() }
end

-- AI2g2 checks: the scar seen in play
SpireArbiterDev.scarpend = function(player, arg) -- "/arb lua scarpend <ground>": a failed defence's scar waits for a yes
	A.setState("scar_pending", "breakout|" .. arg)
	return { pending = A.state("scar_pending") }
end
SpireArbiterDev.scaryes = function(player) -- "/arb lua scaryes": Jay's own "/arbiter scar yes", through the same command
	A.gmCommands.scar(player, "yes")
	return { scar = A.scar and A.scar.ground or "none", left = A.scar and A.scar.left or 0, mood = A.mood() }
end
SpireArbiterDev.scarstate = function(player)
	local s = A.scar
	return { scar = s and s.ground or "none", left = s and s.left or 0, mood = A.mood(), place = A.placeOf(player:getPosition()),
		pending = A.state("scar_pending") or "" }
end

-- AI2h checks
SpireArbiterDev["goto"] = function(player, arg) -- "/arb lua goto <ground>": stand at that ground's first spot
	-- (and count as having played three hours: test characters otherwise keep the new character's 2-hour shield)
	SpirePvP.setPlayTime(player, 3 * 3600)
	local g = A.ground(arg)
	local s = g and g.spots[1]
	if s then
		player:teleportTo(Position(s.x, s.y, s.z))
	end
	return { ground = arg, zone = SpirePvP.zoneAt(player:getPosition()) }
end
SpireArbiterDev.slay = function(player, arg) -- "/arb lua slay <name>": one real blow from you that kills that player
	local v = Player(arg)
	if not v then
		return { victim = arg, online = 0 }
	end
	local before = v:getHealth()
	doTargetCombatHealth(player, v, COMBAT_PHYSICALDAMAGE, -v:getMaxHealth() * 3, -v:getMaxHealth() * 3, CONST_ME_DRAWBLOOD)
	return { victim = arg, online = 1, before = before, after = Player(arg) and Player(arg):getHealth() or 0 }
end
SpireArbiterDev.flood = function(player, arg) -- "/arb lua flood <gold>": a fake flood of gold straight into the bank
	player:setBankBalance(player:getBankBalance() + (tonumber(arg) or 100000))
	return { gold = arg }
end
SpireArbiterDev.rc = function(player)
	local k = player:kv():scoped("spirebound-arbiter")
	return { misses = k:get("rcMiss") or 0, cut = A.rollcallCut[player:getGuid()] and 1 or 0, cavebot = SpireCavebot.active(player) and 1 or 0,
		xp = SpireCavebot.xpFactor(player) }
end
SpireArbiterDev.standing = function(player)
	return { standing = A.standingOf(player:getGuid()), warded = A.warded(player) and 1 or 0, skull = player:getSkull() }
end

-- AI2i checks
SpireArbiterDev.bag = function(player) -- a backpack on the back (new test characters have none)
	if not player:getSlotItem(CONST_SLOT_BACKPACK) then
		player:addItem(2854, 1, true, 1, CONST_SLOT_BACKPACK)
	end
	return { bag = player:getSlotItem(CONST_SLOT_BACKPACK) and 1 or 0 }
end
SpireArbiterDev.oneofakind = function(player, arg) -- "/arb lua oneofakind <chance>": the one-of-a-kind's chance a minute
	A.setState("oneofakind_chance", arg)
	return { chance = arg }
end
SpireArbiterDev.trophy = function(player) -- the engraved trophy in your backpack, if any, and the next name in the pool
	local bag = player:getSlotItem(CONST_SLOT_BACKPACK)
	local text
	if bag then
		for _, it in ipairs(bag:getItems(true)) do
			if it:getId() == A.WORKSHOP.trophyItem then
				text = it:getAttribute(ITEM_ATTRIBUTE_DESCRIPTION)
			end
		end
	end
	return { found = text and 1 or 0, text = text or "-", next = A.pickName(A.usedNames()) or "-" }
end


-- AI2d2 played checks (the ledger's last senses)
SpireArbiterDev.bossnear = function(player, arg) -- "/arb lua bossnear <name>": stand beside that boss; logs its creature id
	local name = arg ~= "" and arg or "Gate Hound"
	for cid in pairs(SpireBoss.fights or {}) do
		local c = Creature(cid)
		if c and c:getName() == name then
			local p = c:getPosition()
			for _, d in ipairs({ { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 }, { 1, 1 } }) do
				local to = Position(p.x + d[1], p.y + d[2], p.z)
				if A.walkable(to) then
					player:teleportTo(to)
					break
				end
			end
			return { boss = name, id = cid }
		end
	end
	if SpireBoss.spawn then
		SpireBoss.spawn(name)
	end
	return { boss = name, id = 0 }
end
SpireArbiterDev.marketgood = function(player, arg) -- "/arb lua marketgood <item> <n>": n of an item in the depot's inbox, market open
	local id, n = arg:match("^(%d+)%s+(%d+)$")
	local inbox = player:getInbox()
	local item = Game.createItem(tonumber(id), tonumber(n))
	local ok = inbox and item and inbox:addItemEx(item, INDEX_WHEREEVER, FLAG_NOLIMIT) == RETURNVALUE_NOERROR
	player:setBankBalance(player:getBankBalance() + 1000) -- the market's listing fee
	local moved = SpireMarket.openFor(player)
	return { item = id, n = n, inbox = ok and 1 or 0, moved = tostring(moved) }
end
SpireArbiterDev.offers = function(player) -- this character's market offers now (the real listing, as the database holds it)
	local q = db.storeQuery("SELECT COUNT(*) AS `n`, COALESCE(SUM(`amount`), 0) AS `a` FROM `market_offers` WHERE `player_id` = " .. player:getGuid())
	local n, a = 0, 0
	if q then
		n, a = Result.getNumber(q, "n"), Result.getNumber(q, "a")
		Result.free(q)
	end
	return { offers = n, amount = a }
end

-- AI2d3 played checks (more senses)
SpireArbiterDev.rentdue = function(player, arg) -- "/arb lua rentdue <tier>": an empty Floor 1 house of that tier is yours,
	-- its week's rent due now and the bank able to pay; then the real weekly rent pass runs
	for _, h in ipairs(Game.getHouses()) do
		if h:getOwnerGuid() == 0 and SpirePortals.tierOf(h:getId()) == arg and SpirePortals.floorAt(h:getExitPosition()) == 1 and h:getRent() > 0 then
			h:setHouseOwner(player:getGuid())
			kv.scoped(SpireHouseRent.STORE):set(tostring(h:getId()), { owner = player:getGuid(), paidUntil = os.time() - 10, warnings = 0 })
			player:setBankBalance(player:getBankBalance() + h:getRent() * 2)
			local done = SpireHouseRent.tick(os.time())
			return { tier = arg, house = h:getName(), rent = h:getRent(), paid = done.paid }
		end
	end
	return { tier = arg, house = "none" }
end
SpireArbiterDev.unhouse = function(player) -- give back every house this character owns (the test's end)
	local n = 0
	for _, h in ipairs(Game.getHouses()) do
		if h:getOwnerGuid() == player:getGuid() then
			h:setHouseOwner(0)
			n = n + 1
		end
	end
	return { released = n }
end
SpireArbiterDev.nearlevel = function(player) -- just short of the next level (the next kill or gain levels up)
	local lv = player:getLevel()
	local need = math.floor(50 / 3 * ((lv + 1) ^ 3 - 6 * (lv + 1) ^ 2 + 17 * (lv + 1) - 12))
	player:addExperience(need - player:getExperience() + 1, true) -- the real level-up (onAdvance runs)
	return { level = player:getLevel() }
end
SpireArbiterDev.nearrank = function(player, arg) -- "/arb lua nearrank <spell words>": one cast short of the next rank,
	-- and a real monster beside you to cast it on
	for _, row in ipairs(SpireSpells.list or {}) do
		if row.words == arg then
			local _, need = SpireRanks.toNext(row, 0)
			player:kv():scoped(SpireRanks.KV):set(row.words, (need or 1) - 1)
		end
	end
	local p = player:getPosition()
	local m = Game.createMonster("Meadow Wolf", Position(p.x + 1, p.y, p.z), true, true)
	if m then
		m:setMaxHealth(5000)
		m:addHealth(5000)
		player:setTarget(m) -- the spell's target, as a click on it would choose
	end
	return { words = arg, foe = m and m:getId() or 0 }
end
SpireArbiterDev.hirewindow = function(player) -- the companion window, as its NPC opens it
	player:setBankBalance(player:getBankBalance() + 20000)
	SpireCompanions.openWindow(player)
	return { window = SpireCompanions.WINDOW }
end
SpireArbiterDev.bosshp = function(player, arg) -- "/arb lua bosshp <name>": that boss's health now (percent) and its fight
	local name = arg ~= "" and arg or "Gate Hound"
	for cid, st in pairs(SpireBoss.fights or {}) do
		local c = Creature(cid)
		if c and c:getName() == name then
			return { boss = name, hp = math.floor(c:getHealth() * 100 / c:getMaxHealth()), started = st.started and 1 or 0 }
		end
	end
	return { boss = name, hp = -1 }
end
SpireArbiterDev.hurtboss = function(player, arg) -- "/arb lua hurtboss <name>": real blows from you, down to about two thirds
	local name = arg ~= "" and arg or "Gate Hound"
	for cid in pairs(SpireBoss.fights or {}) do
		local c = Creature(cid)
		if c and c:getName() == name then
			local hit = math.max(1, math.floor(c:getMaxHealth() * 0.02))
			for _ = 1, 40 do -- small real blows until it is down to about two thirds
				if c:getHealth() <= c:getMaxHealth() * 0.7 then
					break
				end
				doTargetCombatHealth(player, c, COMBAT_PHYSICALDAMAGE, -hit, -hit, CONST_ME_DRAWBLOOD)
			end
			return { boss = name, hp = math.floor(c:getHealth() * 100 / c:getMaxHealth()) }
		end
	end
	return { boss = name, hp = -1 }
end

-- AI2j2 C8: "/arb lua forgetgap": every past event moved back a day, so the director's gaps and daily counts let the
-- next phase of the evening test start an event (test servers only; the history is the director's memory)
SpireArbiterDev.forgetgap = function(player)
	for _, h in ipairs(A.history) do
		h.at = h.at - 86400
	end
	return { moved = #A.history }
end
