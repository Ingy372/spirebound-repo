-- Real-character checks for roadmap Step 0 (Jay's answers of 2026-11-27), run by `python3 tools/loadtest.py review
-- --only QA` on a test copy. Like dev_review.lua: only when the server was started with SPIRE_LOADTEST=1, and only for
-- the loadbotN@localhost test accounts. Each command sets up or reads one thing; the action itself (a trade, a death,
-- a move into the weapon hand, an attack, NPC talk) comes from the bot's own game packets. Results are "[LOADTEST] rv"
-- lines that tools/loadtest.py reads.
--   /s0 state                  level, experience, bag gold, bank gold, blessings, mode
--   /s0 secrets                wear the three secret pieces (and a backpack)
--   /s0 offer                  a backpack and a leather helmet on the head (to offer in a trade)
--   /s0 hold                   which secret pieces this character has
--   /s0 id <name>              log a player's creature id
--   /s0 level <n>              set the level (experience to match)
--   /s0 ground <gear id> <tier> a Spirebound weapon at that tier on the tile east of you
--   /s0 hand                   what is in the weapon hand
--   /s0 bossroom <hound|axe>   stand in the Gate Hound's arena or the Axe-Lord's hall (boss removed, PvP checks only)
--   /s0 hp                     log health
--   /s0 bonus <n>              the Death Game bonus experience earned so far (as if hunted)
--   /s0 goto <npc>             stand beside that NPC
--   /s0 style <path>           a chosen Mastery path (for the respec)
--   /s0 gold <n>               n gold into the bank
--   /s0 launch on|off          this season's launch started now / no launch
--   /s0 crowd <ground> <n>     the crowd tick for that ground as if n players were inside; logs the monsters out
--   /s0 bot on|off             the cavebot switch, as the client reports it
--   /s0 xp <monster>           kill one real monster here; logs the experience that arrived
--   /s0 jump x y z             stand there
--   /s0 windows on|off         count the test accounts like real players for the 3-windows rule
--   /s0 guildfight             the Axe-Lord's first kill with 12 of one guild and 12 others in the credit
--   /s0 bosshall               a started season (day 1): stand in the Axe-Lord's hall with the Stair Key
--   /s0 where                  position
if os.getenv("SPIRE_LOADTEST") ~= "1" then
	return
end

-- AR1: these readings are about the class weapons; Tibia's own pieces a test character carries are gear now too and
-- are left out (the Armoury's own checks are in dev_review.lua)
local function classState(it)
	local s = SpireGear.state(it)
	if s and s.ordinary then
		return nil
	end
	return s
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

local function blessings(player)
	local n = 0
	for b = 1, 8 do
		if player:hasBlessing(b) then
			n = n + 1
		end
	end
	return n
end

local function wear(player, slot, id)
	local old = player:getSlotItem(slot)
	if old then
		old:remove()
	end
	local item = Game.createItem(id, 1)
	return item and player:addItemEx(item, false, slot, FLAG_NOLIMIT) == RETURNVALUE_NOERROR and item or nil
end

local function backpack(player)
	if not player:getSlotItem(CONST_SLOT_BACKPACK) then
		wear(player, CONST_SLOT_BACKPACK, 2854)
	end
end

local function secretsHeld(player)
	local held = {}
	for _, item in ipairs(SpireGear.carried(player)) do
		local g = SpireGear.secretOf(item)
		if g then
			table.insert(held, g.id)
		end
	end
	table.sort(held)
	return #held > 0 and table.concat(held, ",") or "none"
end

local sparring = {} -- player id -> { id = monster id, max = its health }

local s0 = TalkAction("/s0")
function s0.onSay(player, words, param)
	if not isBot(player) then
		return false
	end
	local cmd, rest = param:match("^%s*(%a+)%s*(.*)$")
	if cmd == "state" then
		out("s0state", player, { level = player:getLevel(), exp = player:getExperience(), bag = player:getMoney(),
			bank = player:getBankBalance(), bless = blessings(player), mode = Difficulty.get(player) })
	elseif cmd == "secrets" then
		backpack(player)
		for _, g in ipairs(SpireGearData.secretGear) do
			local slot = SpireGear.SECRET_SLOTS[g.slot]
			local old = player:getSlotItem(slot)
			if old then
				old:remove()
			end
			player:addItemEx(SpireGear.makeSecret(g), false, slot, FLAG_NOLIMIT)
		end
		out("s0secrets", player, { held = secretsHeld(player) })
	elseif cmd == "deathinfo" then
		out("s0deathinfo", player, { blesslist = #player:getBlessings(), noloot = player:hasFlag(PlayerFlag_NotGenerateLoot) and 1 or 0,
			group = player:getGroup():getId(), adv = configManager.getNumber(configKeys.ADVENTURERSBLESSING_LEVEL) })
	elseif cmd == "marketprep" then -- a tier 3, familiarity 5 Spirebound sword in the Store Inbox, and the market open
		local inbox = player:getInbox() -- the depot's inbox: one of the places the market sells from
		local item
		if rest == "plain" then
			item = Game.createItem(3264, 1)
		else
			item = SpireGear.create("f1_vanguard_sword")
			local T = SpireGearData.FAMILIARITY_POINTS[1]
			SpireGear.setState(item, { tier = 3, famPoints = T[5] })
		end
		local ok = inbox and inbox:addItemEx(item, INDEX_WHEREEVER, FLAG_NOLIMIT) == RETURNVALUE_NOERROR
		player:setBankBalance(player:getBankBalance() + 10000)
		local moved = SpireMarket.openFor(player) -- what the depot's market item does (market_guard.lua)
		out("s0marketprep", player, { inbox = ok and 1 or 0, moved = moved })
	elseif cmd == "nearlocker" then -- CR5 crowd: "/s0 nearlocker <n> <file>": stand by the n-th free spot beside a depot
		-- locker in Hearthgate's depot and write "x y z itemid stackpos" of that locker into <file> (the bot uses it)
		local want, file = rest:match("^(%d+)%s+(%S+)$")
		want = tonumber(want) or 0
		local c = WorldPoints.depot_hearthgate
		local spots = {}
		for dx = -15, 15 do
			for dy = -15, 15 do
				local lp = Position(c.x + dx, c.y + dy, c.z)
				local lt = Tile(lp)
				for _, id in ipairs({ 3497, 3498, 3499, 3500 }) do
					local locker = lt and lt:getItemById(id)
					if locker then
						for _, d in ipairs({ { 0, 1 }, { 0, -1 }, { 1, 0 }, { -1, 0 } }) do
							local sp = Position(lp.x + d[1], lp.y + d[2], lp.z)
							local st = Tile(sp)
							if st and st:getGround() and st:isWalkable(false, false, false, false, true) then
								table.insert(spots, { pos = sp, locker = lp, id = id, stack = lt:getThingIndex(locker) })
							end
						end
					end
				end
			end
		end
		local pick = spots[want % math.max(1, #spots) + 1]
		if pick then
			player:teleportTo(pick.pos, true)
			local f = io.open(file, "w")
			if f then
				f:write(string.format("%d %d %d %d %d", pick.locker.x, pick.locker.y, pick.locker.z, pick.id, pick.stack))
				f:close()
			end
		end
		out("s0nearlocker", player, { spots = #spots, found = pick and 1 or 0 })
	elseif cmd == "depotfind" then
		local c = WorldPoints.depot_hearthgate
		local found = {}
		for dx = -15, 15 do
			for dy = -15, 15 do
				local t = Tile(Position(c.x + dx, c.y + dy, c.z))
				for _, id in ipairs({ 3497, 3498, 3499, 3500 }) do
					if t and t:getItemById(id) then
						table.insert(found, string.format("%d,%d,%d:%d", c.x + dx, c.y + dy, c.z, id))
					end
				end
			end
		end
		out("s0depotfind", player, { lockers = table.concat(found, ";", 1, math.min(#found, 6)) })
	elseif cmd == "marketstate" then
		local inbox = player:getInbox()
		local held = "none"
		for _, it in ipairs(inbox and inbox:getItems(true) or {}) do
			local st = classState(it)
			if st then
				held = st.id .. ":t" .. st.tier .. ":f" .. st.fam
			elseif it:getId() == 3264 then
				held = "plain_sword"
			end
		end
		for _, it in ipairs(SpireGear.carried(player)) do
			local st = classState(it)
			if st then
				held = held .. "+carried:" .. st.id .. ":t" .. st.tier .. ":f" .. st.fam
			elseif it:getId() == 3264 then
				held = held .. "+carried:plain_sword"
			end
		end
		local store = player:getStoreInbox()
		for _, it in ipairs(store and store:getItems(true) or {}) do
			local st = classState(it)
			if st then
				held = held .. "+storeinbox:" .. st.id .. ":t" .. st.tier .. ":f" .. st.fam
			end
		end
		local q = db.storeQuery("SELECT COUNT(*) AS `n` FROM `market_offers` WHERE `player_id` = " .. player:getGuid())
		local n = q and Result.getNumber(q, "n") or -1
		if q then
			Result.free(q)
		end
		out("s0marketstate", player, { inbox = held, offers = n })
	elseif cmd == "retuneprep" then -- an axe at tier 1 in hand, a sword at tier 4 in the backpack, gold
		backpack(player)
		local axe = SpireGear.equip(player, "f1_vanguard_axe")
		if axe then
			SpireGear.setState(axe, { tier = 1 })
		end
		local sword = SpireGear.make(player, "f1_vanguard_sword")
		if sword then
			SpireGear.setState(sword, { tier = 4 })
		end
		player:setBankBalance(player:getBankBalance() + 20000)
		out("s0retuneprep", player, { axe = axe and 1 or 0, sword = sword and 1 or 0 })
	elseif cmd == "famsword" then -- the sword in the bag at full familiarity, bonded to this character
		for _, it in ipairs(SpireGear.carried(player)) do
			local st = classState(it)
			if st and st.id == "f1_vanguard_sword" then
				local T = SpireGearData.FAMILIARITY_POINTS[1]
				SpireGear.setState(it, { famPoints = T[#T] })
				SpireGear.claim(it, player)
			end
		end
		out("s0famsword", player, { ok = 1 })
	elseif cmd == "bosshit" or cmd == "bosskill" then -- a real hit on the Axe-Lord (bosskill: the last, small blow)
		local spot = WorldPoints.axe_lord_spawn
		local boss
		for _, c in ipairs(Game.getSpectators(spot, false, false, 14, 14, 14, 14)) do
			if c:getName() == "Axe-Lord of the Stair" then
				boss = c
			end
		end
		boss = boss or SpireBoss.spawn("Axe-Lord of the Stair")
		player:teleportTo(Position(spot.x, spot.y + 2, spot.z), true)
		if cmd == "bosshit" then
			doTargetCombatHealth(player, boss, COMBAT_PHYSICALDAMAGE, -3000, -3000, CONST_ME_NONE, ORIGIN_MELEE)
		else
			boss:addHealth(-(boss:getHealth() - 20))
			doTargetCombatHealth(player, boss, COMBAT_PHYSICALDAMAGE, -500, -500, CONST_ME_NONE, ORIGIN_MELEE)
		end
		out("s0" .. cmd, player, { boss = boss and 1 or 0 })
	elseif cmd == "bless" then
		for b = 1, 8 do
			if not player:hasBlessing(b) then
				player:addBlessing(b, 1)
			end
		end
		out("s0bless", player, { bless = blessings(player) })
	elseif cmd == "tiers" then -- every Spirebound weapon this character has: id, tier, awakened, where
		local list = {}
		local h = player:getSlotItem(CONST_SLOT_LEFT)
		for _, it in ipairs(SpireGear.carried(player)) do
			local st = classState(it)
			if st and SpireGear.defOf(it).kind == "weapon" then
				table.insert(list, string.format("%s:t%d:a%d:%s", st.id, st.tier, st.awakened and 1 or 0, it == h and "hand" or "bag"))
			end
		end
		table.sort(list)
		out("s0tiers", player, { list = table.concat(list, ","), bank = player:getBankBalance(), money = player:getBankBalance() + player:getMoney() })
	elseif cmd == "kit" then -- a backpack and a full leather set (helmet, armour, legs, boots)
		backpack(player)
		wear(player, CONST_SLOT_HEAD, 3355)
		wear(player, CONST_SLOT_ARMOR, 3361)
		wear(player, CONST_SLOT_LEGS, 3559)
		wear(player, CONST_SLOT_FEET, 3552)
		out("s0kit", player, { ok = 1 })
	elseif cmd == "offer" then
		backpack(player)
		wear(player, CONST_SLOT_HEAD, 3355)
		out("s0offer", player, { head = player:getSlotItem(CONST_SLOT_HEAD) and 1 or 0 })
	elseif cmd == "hold" then
		out("s0hold", player, { held = secretsHeld(player) })
	elseif cmd == "id" then
		local p = Player(rest)
		out("s0id", player, { me = player:getId(), myguid = player:getGuid(), other = p and p:getId() or 0 })
	elseif cmd == "level" then
		local n = tonumber(rest) or 1
		local exp = math.floor(((n - 1) ^ 3 * 50 - 150 * (n - 1) ^ 2 + 400 * (n - 1)) / 3)
		player:addExperience(math.max(0, exp - player:getExperience()), false)
		if player:getExperience() > exp then
			player:removeExperience(player:getExperience() - exp, false)
		end
		out("s0level", player, { level = player:getLevel(), exp = player:getExperience() })
	elseif cmd == "ground" then
		local id, tier = rest:match("^(%S+)%s+(%d+)")
		local pos = player:getPosition()
		local spot = Position(pos.x + 1, pos.y, pos.z)
		local item = SpireGear.create(id)
		if item then
			SpireGear.setState(item, { tier = tonumber(tier) })
			Tile(spot):addItemEx(item)
		end
		out("s0ground", player, { x = spot.x, y = spot.y, z = spot.z, item = item and item:getId() or 0 })
	elseif cmd == "hand" then
		local h = player:getSlotItem(CONST_SLOT_LEFT)
		local s = h and classState(h)
		out("s0hand", player, { item = h and h:getId() or 0, gear = s and s.id or "none", tier = s and s.tier or -1,
			level = player:getLevel(), carried = (function()
				for _, it in ipairs(SpireGear.carried(player)) do
					if classState(it) then return 1 end
				end
				return 0
			end)() })
	elseif cmd == "bossroom" then
		local which, shift = rest:match("^(%a+)%s*(%d*)")
		local name = which == "hound" and "Gate Hound" or "Axe-Lord of the Stair"
		local def = SpireBoss.defs[name]
		local nw, se = def.roomNW and WorldPoints[def.roomNW], def.roomSE and WorldPoints[def.roomSE]
		local c = nw and Position(math.floor((nw.x + se.x) / 2), math.floor((nw.y + se.y) / 2), nw.z) or WorldPoints[def.room.nw]
		for _, m in ipairs(Game.getSpectators(c, false, false, 12, 12, 12, 12)) do
			if m:isMonster() then
				m:remove()
			end
		end
		c = Position(c.x + (tonumber(shift) or 0), c.y, c.z) -- "1": the tile beside, so two characters stand side by side
		player:teleportTo(c, true)
		local tile = Tile(player:getPosition())
		out("s0bossroom", player, { zone = SpirePvP.zoneAt(player:getPosition()), x = player:getPosition().x, y = player:getPosition().y,
			z = c.z, level = player:getLevel(), pz = tile and tile:hasFlag(TILESTATE_PROTECTIONZONE) and 1 or 0,
			nopvp = tile and tile:hasFlag(TILESTATE_NOPVPZONE) and 1 or 0 })
	elseif cmd == "arm" then
		backpack(player)
		wear(player, CONST_SLOT_LEFT, 3264) -- a sword
		out("s0arm", player, { hand = player:getSlotItem(CONST_SLOT_LEFT) and 1 or 0 })
	elseif cmd == "strike" then -- one 100 physical hit through the engine's combat (its PvP checks included)
		local o = Player(rest)
		local before = o and o:getHealth() or 0
		if o then
			doTargetCombatHealth(player, o, COMBAT_PHYSICALDAMAGE, -100, -100, CONST_ME_NONE, ORIGIN_MELEE)
		end
		out("s0strike", player, { lost = o and (before - o:getHealth()) or -1 })
	elseif cmd == "canhit" then
		local o = Player(rest)
		local r = o and SpirePvP.attackResult(player, o)
		out("s0canhit", player, { result = r or -1, ok = r == RETURNVALUE_NOERROR and 1 or 0, skull = player:getSkull(),
			fight = player:getCondition(CONDITION_INFIGHT) and 1 or 0 })
	elseif cmd == "target" then
		local t = player:getTarget()
		out("s0target", player, { target = t and t:getId() or 0, name = t and t:getName() or "none" })
	elseif cmd == "hp" then
		out("s0hp", player, { hp = player:getHealth(), max = player:getMaxHealth() })
	elseif cmd == "bonus" then
		player:kv():scoped("spirebound"):set("bonusXp", tonumber(rest) or 0)
		out("s0bonus", player, { bonus = tonumber(rest) or 0 })
	elseif cmd == "goto" then
		local npc = Npc(rest)
		if npc then
			local p = npc:getPosition()
			player:teleportTo(Position(p.x, p.y + 1, p.z), true)
		end
		out("s0goto", player, { found = npc and 1 or 0 })
	elseif cmd == "style" then
		player:kv():scoped("spirebound"):set("style_path", rest)
		player:kv():scoped("spirebound"):remove("style_respec_at")
		out("s0style", player, { path = rest })
	elseif cmd == "gold" then
		player:setBankBalance(player:getBankBalance() + (tonumber(rest) or 0))
		out("s0gold", player, { bank = player:getBankBalance() })
	elseif cmd == "launch" then
		if rest == "on" then
			kv.scoped("spirebound-season"):set("startedAt", os.time())
		else
			kv.scoped("spirebound-season"):remove("startedAt")
		end
		out("s0launch", player, { week = SpireSeason.inLaunchWeek() and 1 or 0 })
	elseif cmd == "crowd" then
		local gid, n = rest:match("^(%S+)%s+(%d+)")
		local g = SpireCrowd.ground(gid)
		local state, spawned = SpireCrowd.update(g, os.time(), tonumber(n), function() return false end)
		local alive = 0
		for _, s in ipairs(g.spots) do
			local sr = SpireCrowd.spots[g.id .. ":" .. s.n]
			for _, cid in ipairs(sr and sr.alive or {}) do
				if Creature(cid) then
					alive = alive + 1
				end
			end
		end
		out("s0crowd", player, { state = state, spots = #g.spots, groups = spawned, monsters = alive,
			week = SpireSeason.inLaunchWeek() and 1 or 0 })
	elseif cmd == "bot" then
		SpireCavebot.setState(player:getGuid(), rest == "on", os.time())
		out("s0bot", player, { on = rest == "on" and 1 or 0 })
	elseif cmd == "xp" then
		local before = player:getExperience()
		local m = Game.createMonster(rest, player:getPosition(), true, true)
		if m then
			doTargetCombatHealth(player, m, COMBAT_PHYSICALDAMAGE, -m:getMaxHealth() * 3, -m:getMaxHealth() * 3, CONST_ME_NONE)
		end
		addEvent(function(pid)
			local p = Player(pid)
			if p then
				out("s0xp", p, { gained = p:getExperience() - before, ban = SpireCavebot.banReason(p) or "none",
					botting = SpireCavebot.botting(p) and 1 or 0 })
			end
		end, 500, player:getId())
	elseif cmd == "jump" then
		local x, y, z = rest:match("(%d+)%D+(%d+)%D+(%d+)")
		player:teleportTo(Position(tonumber(x), tonumber(y), tonumber(z)), true)
		out("s0jump", player, { x = x, y = y, z = z })
	elseif cmd == "windows" then
		SpireWindows.testers = {}
		if rest == "on" then
			setmetatable(SpireWindows.testers, { __index = function() return false end })
		end
		out("s0windows", player, { counting = rest == "on" and 1 or 0 })
	elseif cmd == "guildfight" then
		-- 12 offline characters of one guild and 12 others (written into the test database), each with a share of the
		-- fight; this bot deals the killing blow to the real Axe-Lord
		db.query("DELETE FROM `guild_membership` WHERE `guild_id` IN (SELECT `id` FROM `guilds` WHERE `name` = 'Step Zero Testers')")
		db.query("DELETE FROM `guilds` WHERE `name` = 'Step Zero Testers'")
		local names = {}
		for i = 1, 24 do
			local n = string.format("Credit Test %02d", i)
			table.insert(names, n)
			db.query("INSERT IGNORE INTO `players` (`name`, `account_id`, `level`, `vocation`, `conditions`) VALUES (" .. db.escapeString(n) .. ", " .. player:getAccountId() .. ", 60, 4, '')")
		end
		db.query("INSERT INTO `guilds` (`name`, `ownerid`, `creationdata`, `motd`) VALUES ('Step Zero Testers', (SELECT `id` FROM `players` WHERE `name` = 'Credit Test 01'), " .. os.time() .. ", '')")
		local rankQ = db.storeQuery("SELECT `r`.`id` AS `rid`, `g`.`id` AS `gid` FROM `guild_ranks` `r` JOIN `guilds` `g` ON `g`.`id` = `r`.`guild_id` WHERE `g`.`name` = 'Step Zero Testers' LIMIT 1")
		local rid, gid = 0, 0
		if rankQ then
			rid, gid = Result.getNumber(rankQ, "rid"), Result.getNumber(rankQ, "gid")
			Result.free(rankQ)
		else
			local gq = db.storeQuery("SELECT `id` FROM `guilds` WHERE `name` = 'Step Zero Testers'")
			gid = gq and Result.getNumber(gq, "id") or 0
			if gq then
				Result.free(gq)
			end
			db.query("INSERT INTO `guild_ranks` (`guild_id`, `name`, `level`) VALUES (" .. gid .. ", 'Member', 1)")
			local rq = db.storeQuery("SELECT `id` FROM `guild_ranks` WHERE `guild_id` = " .. gid .. " LIMIT 1")
			rid = rq and Result.getNumber(rq, "id") or 0
			if rq then
				Result.free(rq)
			end
		end
		for i = 1, 12 do
			db.query("INSERT IGNORE INTO `guild_membership` (`player_id`, `guild_id`, `rank_id`, `nick`) VALUES ((SELECT `id` FROM `players` WHERE `name` = " .. db.escapeString(names[i]) .. "), " .. gid .. ", " .. rid .. ", '')")
		end
		local boss
		for cid, st in pairs(SpireBoss.fights) do
			local c = Creature(cid)
			if c and c:getName() == "Axe-Lord of the Stair" then
				boss = c
			end
		end
		boss = boss or SpireBoss.spawn("Axe-Lord of the Stair")
		if not boss then
			for _, c in ipairs(Game.getSpectators(WorldPoints.boss_room_floor1, false, false, 15, 15, 15, 15)) do
				if c:getName() == "Axe-Lord of the Stair" then
					boss = c
				end
			end
		end
		local st = boss and SpireBoss.fights[boss:getId()]
		if st then
			local now = os.time()
			for i, n in ipairs(names) do
				SpireBoss.recordHit(st, n, 2000 - i, now) -- the guild's twelve did the most
			end
			player:teleportTo(Position(boss:getPosition().x, boss:getPosition().y + 2, boss:getPosition().z), true)
			boss:addHealth(-(boss:getHealth() - 20)) -- (unattributed) so this bot's own blow is a small share
			doTargetCombatHealth(player, boss, COMBAT_PHYSICALDAMAGE, -500, -500, CONST_ME_NONE)
		end
		out("s0guildfight", player, { boss = boss and 1 or 0, record = st and 1 or 0, guild = gid })
	elseif cmd == "credit" then
		local last = SpireBoss.lastCredit or { names = {} }
		local inGuild = 0
		for _, n in ipairs(last.names) do
			if SpireBoss.guildOf(n) then
				inGuild = inGuild + 1
			end
		end
		out("s0credit", player, { total = #last.names, guild = inGuild, capped = last.capped and 1 or 0, boss = last.boss or "none" })
	elseif cmd == "bosshall" then
		kv.scoped("spirebound-season"):set("startedAt", os.time()) -- a season started today: day 1
		player:kv():scoped("spirebound"):set("stair_key_pilot", 1)
		local c = WorldPoints.boss_room_floor1
		player:teleportTo(Position(c.x, c.y + 6, c.z), true)
		out("s0bosshall", player, { x = c.x, y = c.y + 6, z = c.z })
	elseif cmd == "loot" then
		-- kill n real monsters one by one; count the coins that reach the backpack and the bank, plus any left in the
		-- body (a full backpack), then clear the body away so the next kill starts clean
		-- "/s0 loot <monster> <n> [ms between kills]" (150 ms unless given; the crowd test uses a hunter's pace)
		local name, n, gap = rest:match("^(.-)%s+(%d+)%s+(%d+)$")
		if not name then
			name, n = rest:match("^(.-)%s+(%d+)$")
		end
		n = tonumber(n) or 1
		gap = tonumber(gap) or 150
		local pid = player:getId()
		local bag0, bank0, left = player:getMoney(), player:getBankBalance(), 0
		local COIN = { [3031] = 1, [3035] = 100, [3043] = 10000 }
		for i = 1, n do
			addEvent(function()
				local p = Player(pid)
				if not p then
					return
				end
				local pos = p:getPosition()
				local m = Game.createMonster(name, pos, true, true)
				if m then
					local at = m:getPosition()
					doTargetCombatHealth(p, m, COMBAT_PHYSICALDAMAGE, -m:getMaxHealth() * 3, -m:getMaxHealth() * 3, CONST_ME_NONE)
					addEvent(function()
						local t = Tile(at)
						for _, it in ipairs(t and t:getItems() or {}) do
							if it:isContainer() then
								for _, c in ipairs(it:getItems(true) or {}) do
									left = left + (COIN[c:getId()] or 0) * c:getCount()
								end
								it:remove()
							end
						end
						local pp = Player(pid)
						local bp = pp and pp:getSlotItem(CONST_SLOT_BACKPACK)
						if bp then -- keep only the coins: other loot would fill the backpack
							for _, c in ipairs(bp:getItems(false) or {}) do
								if not COIN[c:getId()] then
									c:remove()
								end
							end
						end
					end, 100)
				end
			end, i * gap)
		end
		addEvent(function()
			local p = Player(pid)
			if p then
				out("s0loot", p, { kills = n, bag = p:getMoney() - bag0, bank = p:getBankBalance() - bank0, left = left })
			end
		end, n * gap + 2500)
	elseif cmd == "events" then
		-- with only this character online: a world event (as the 3-hour scheduler picks one), this week's weekend bonus
		-- rule, and an arena event's start (which must wait for 4 fighters)
		local kind, floor = SpireEvents.pick(math.random(), Floors.highestOpen())
		SpireEvents.start(kind, floor)
		local arenaOk = SpireArena.start({ order = { player:getGuid() }, players = { [player:getGuid()] = {} }, kind = next(SpireArena.KINDS) }, os.time())
		out("s0events", player, { online = #Game.getPlayers(), event = SpireEvents.active and SpireEvents.active.kind.id or "none",
			arena = arenaOk and 1 or 0, weekend = SpireEvents.weekendBonus(7, 1) and 1 or 0 })
	elseif cmd == "bag" then
		out("s0bag", player, { bp = (player:getSlotItem(CONST_SLOT_BACKPACK) and player:getSlotItem(CONST_SLOT_BACKPACK):getId() == 2854) and 1 or 0, head = (player:getSlotItem(CONST_SLOT_HEAD) and 1 or 0) + (player:getSlotItem(CONST_SLOT_ARMOR) and 1 or 0)
				+ (player:getSlotItem(CONST_SLOT_LEGS) and 1 or 0) + (player:getSlotItem(CONST_SLOT_FEET) and 1 or 0),
			bless = blessings(player), level = player:getLevel(), mode = Difficulty.get(player) })
	elseif cmd == "fam" then -- the first Spirebound weapon this character has: familiarity, bond, where it is
		local found, where
		local h = player:getSlotItem(CONST_SLOT_LEFT)
		if h and classState(h) then
			found, where = h, "hand"
		else
			for _, it in ipairs(SpireGear.carried(player)) do
				if classState(it) and SpireGear.defOf(it).kind == "weapon" then
					found, where = it, "carried"
					break
				end
			end
		end
		local st = found and classState(found)
		out("s0fam", player, { where = where or "none", fam = st and st.fam or -1, bond = st and (SpireGear.bondName(st.bond) or "none") or "none",
			mine = st and st.bond == player:getGuid() and 1 or 0 })
	elseif cmd == "trialfast" then -- the Path Trial lasts a few seconds on this test server
		SpireCalling.TRIAL_SECONDS = tonumber(rest) or 8
		out("s0trialfast", player, { secs = SpireCalling.TRIAL_SECONDS })
	elseif cmd == "styleprep" then -- style points at Mastery n of the first stage, no choices, no trials, no letters
		local k = player:kv():scoped("spirebound")
		for _, key in ipairs({ "style_path", "style_final", "style_arrived2", "calling_letter_1", "calling_letter_2" }) do
			k:remove(key)
		end
		for _, key in ipairs({ "bulwark", "reaver", "ironwall", "bladeward", "bloodedge", "stormbreaker" }) do
			k:remove("style_trial_" .. key)
		end
		k:set("style_points", SpireGearData.STYLE_POINTS[tonumber(rest) or 10])
		if not Floors.isOpen(2) then
			Floors.recordClear(1, { "Loadbot" }, nil, 0) -- Floor 2 open on this test copy
		end
		out("s0styleprep", player, { open2 = Floors.isOpen(2) and 1 or 0 })
	elseif cmd == "stylestate" then
		local k = player:kv():scoped("spirebound")
		local letters = 0
		for _, it in ipairs(SpireGear.carried(player)) do
			if it:getId() == SpireCalling.LETTER then
				letters = letters + 1
			end
		end
		local v = SpireStyle.get(player)
		out("s0stylestate", player, { path = k:get("style_path") or "none", final = k:get("style_final") or "none",
			trialB = k:get("style_trial_bulwark") and 1 or 0, trialR = k:get("style_trial_reaver") and 1 or 0,
			arrived = k:get("style_arrived2") and 1 or 0, letters = letters, intrial = SpireCalling.inTrial(player) and 1 or 0,
			ready = v.choiceReady and 1 or 0, pit = SpireProving.pitAt(player:getPosition()) or 0 })
	elseif cmd == "key" then
		player:kv():scoped("spirebound"):set("stair_key_pilot", 1)
		out("s0key", player, { key = SpireStairKey.has(player) and 1 or 0 })
	elseif cmd == "spar" and rest ~= "end" then
		-- out of town, a monster two tiles away, and this character attacking it with whatever is in hand
		local name, here = rest:match("^(.-)%s+here$")
		local spot = Position(1250, 1060, 7)
		if here then
			rest, spot = name, player:getPosition()
		else
			player:teleportTo(spot, true)
		end
		local m = Game.createMonster(rest, Position(spot.x + 2, spot.y, spot.z), true, true)
		if m then
			sparring[player:getId()] = { id = m:getId(), max = m:getMaxHealth() }
			-- the bot attacks it with the client's own attack packet (loadbot "attackfile"): a target set from Lua alone
			-- is dropped by the engine within a second when no client asked for it (found 2026-12-06)
			local f = io.open("spar_" .. player:getName():gsub("%W", "_") .. ".txt", "w")
			if f then
				f:write(tostring(m:getId()))
				f:close()
			end
		end
		local t = player:getTarget()
		out("s0spar", player, { monster = m and 1 or 0, target = t and t:getName() or "none" })
	elseif cmd == "spar" then
		local s = sparring[player:getId()]
		local m = s and Creature(s.id)
		local dealt = s and (m and (s.max - m:getHealth()) or s.max) or 0
		local t = player:getTarget()
		local mp, pp = m and m:getPosition(), player:getPosition()
		local tile = Tile(pp)
		out("s0sparend", player, { dealt = dealt, target = t and t:getName() or "none", alive = m and 1 or 0,
			dist = mp and math.max(math.abs(mp.x - pp.x), math.abs(mp.y - pp.y)) or -1,
			pz = tile and tile:hasFlag(TILESTATE_PROTECTIONZONE) and 1 or 0, zone = SpirePvP.zoneAt(pp) })
		if m then
			m:remove()
		end
	elseif cmd == "final" then -- ST1b: "path final": both choices made, the style finished (its abilities learned), full mana
		local path, final = rest:match("^(%S+)%s+(%S+)")
		local k = player:kv():scoped("spirebound")
		k:set("style_points", SpireGearData.STYLE_POINTS[30])
		k:set("style_path", path)
		k:set("style_final", final)
		player:setMaxMana(math.max(player:getMaxMana(), 2000))
		player:addMana(player:getMaxMana())
		out("s0final", player, { final = SpireStyle.get(player).final or "none", dodge = SpireStyle.partyDodge(SpireStyle.get(player)) })
	elseif cmd == "pack" then -- ST1b: "name n": n monsters in a column two tiles east, the first one targeted
		local name, n = rest:match("^(.-)%s+(%d+)$")
		local p = player:getPosition()
		sparring[player:getId()] = { ids = {} }
		for k = 1, tonumber(n) do
			local m = Game.createMonster(name, Position(p.x + 2, p.y + k - 1, p.z), true, true)
			if m then
				if m.setMoveLocked then m:setMoveLocked(true) end
				table.insert(sparring[player:getId()].ids, m:getId())
				if k == 1 then
					player:setTarget(m)
				end
			end
		end
		out("s0pack", player, { n = #sparring[player:getId()].ids })
	elseif cmd == "packstate" then -- ST1b: the pack's marks and holds
		local marks, held, ten, twenty = 0, 0, 0, 0
		for _, id in ipairs((sparring[player:getId()] or {}).ids or {}) do
			local m = SpireBuffs.mark[id]
			if m and m.untilTime >= os.time() then
				marks = marks + 1
				ten = ten + (m.pct == 10 and 1 or 0)
				twenty = twenty + (m.pct == 20 and 1 or 0)
			end
			if SpireBuffs.monsterHolds[id] and next(SpireBuffs.monsterHolds[id]) ~= nil then
				held = held + 1
			end
		end
		out("s0packstate", player, { marks = marks, ten = ten, twenty = twenty, held = held })
	elseif cmd == "packclear" then
		for _, id in ipairs((sparring[player:getId()] or {}).ids or {}) do
			local c = Creature(id)
			if c then
				c:remove()
			end
		end
		sparring[player:getId()] = nil
		out("s0packclear", player, {})
	elseif cmd == "rangedhits" then -- ST1b: n small bow hits (as a ranged auto-attack lands) spread over the pack
		local ids = (sparring[player:getId()] or {}).ids or {}
		for k = 1, tonumber(rest) or 10 do
			local c = Creature(ids[(k - 1) % math.max(1, #ids) + 1] or 0)
			if c then
				doTargetCombatHealth(player, c, COMBAT_PHYSICALDAMAGE, -1, -1, CONST_ME_NONE, ORIGIN_RANGED)
			end
		end
		out("s0rangedhits", player, {})
	elseif cmd == "mp" then -- ST1b: mana, target, zone, and the Iron Bastion state
		local t = player:getTarget()
		out("s0mp", player, { mana = player:getMana(), max = player:getMaxMana(), target = t and t:getName() or "none", pz = Tile(player:getPosition()):hasFlag(TILESTATE_PROTECTIONZONE) and 1 or 0,
			bastion = (SpireBuffs.unpushable[player:getId()] or 0) - os.time(), ability = SpireStyle.hasAbility(player, 3) and 1 or 0 })
	elseif cmd == "warn" then -- ST1b: how long a boss's marked hit on this tile waits (Pathfinder near: +0.3 s)
		out("s0warn", player, { ms = SpireBoss.markWarningMs({ player:getPosition() }, -100, -200) })
	elseif cmd == "invis" then -- ST1b: an invisible monster three tiles away; "invis check": is it still invisible?
		if rest == "check" then
			local s = sparring[player:getId()]
			local c = s and s.invis and Creature(s.invis)
			out("s0invis", player, { alive = c and 1 or 0, invisible = c and c:getCondition(CONDITION_INVISIBLE) and 1 or 0 })
			if c then
				c:remove()
			end
		else
			local p = player:getPosition()
			local m = Game.createMonster("Field Rat", Position(p.x + 3, p.y, p.z), true, true)
			if m then
				if m.setMoveLocked then m:setMoveLocked(true) end
				local cond = Condition(CONDITION_INVISIBLE)
				cond:setParameter(CONDITION_PARAM_TICKS, 60000)
				m:addCondition(cond)
				sparring[player:getId()] = { invis = m:getId() }
			end
			out("s0invis", player, { made = m and 1 or 0, invisible = m and m:getCondition(CONDITION_INVISIBLE) and 1 or 0 })
		end
	elseif cmd == "pitmonsters" then -- ST1b: the monsters in this character's trial pit
		local names = {}
		for _, c in ipairs(Game.getSpectators(player:getPosition(), false, false, 12, 12, 12, 12)) do
			if c:isMonster() then
				names[c:getName()] = true
			end
		end
		local list = {}
		for nm in pairs(names) do
			table.insert(list, nm)
		end
		table.sort(list)
		out("s0pitmonsters", player, { names = #list > 0 and table.concat(list, ",") or "none", level = player:getLevel() })
	elseif cmd == "tileinfo" then -- QA1b: a tile's house and items
		local x, y, z = rest:match("(%d+)%s+(%d+)%s+(%d+)")
		local t = Tile(Position(tonumber(x), tonumber(y), tonumber(z)))
		local ids = {}
		for _, it in ipairs(t and t:getItems() or {}) do
			table.insert(ids, it:getId())
		end
		local h = t and t:getHouse()
		out("s0tileinfo", player, { house = h and h:getId() or 0, htiles = h and #h:getTiles() or 0, items = #ids > 0 and table.concat(ids, ",") or "none", ground = t and t:getGround() and t:getGround():getId() or 0 })
	elseif cmd == "houseoven" then -- QA1b: own house n and stand inside next to its oven
		local h = House(tonumber(rest))
		local oven, stack, fid = WorldPoints["house_oven_" .. rest], -1, 0
		local ntiles = 0
		if oven then
			local t = Tile(oven)
			for _, it in ipairs(t and t:getItems() or {}) do
				if SpireCooking.isFireId(it:getId()) then
					stack, fid = t:getThingIndex(it), it:getId()
				end
			end
		end
		if h then
			h:setHouseOwner(player:getGuid())
		end
		if oven then
			for _, d in ipairs({ { 0, 1 }, { -1, 0 }, { 1, 0 }, { 0, -1 }, { 1, 1 }, { -1, 1 } }) do
				local p = Position(oven.x + d[1], oven.y + d[2], oven.z)
				local tt = Tile(p)
				if tt and tt:getHouse() and tt:isWalkable() then
					player:teleportTo(p, true)
					break
				end
			end
		end
		local p = player:getPosition()
		out("s0houseoven", player, { fx = oven and oven.x or 0, fy = oven and oven.y or 0, fz = oven and oven.z or 0, id = fid or 0, stack = stack or -1, x = p.x, y = p.y,
			owner = h and h:getOwnerGuid() == player:getGuid() and 1 or 0, tiles = ntiles })
	elseif cmd == "cookfire" then -- QA1: stand next to the camp fire of a hunting ground (south of it when free)
		local camp = WorldPoints["camp_" .. rest]
		local fire = camp and SpireCooking.fireNear(camp, 4)
		local fx, stack, fid = 0, -1, 0
		if fire then
			local t = Tile(fire)
			for _, it in ipairs(t:getItems() or {}) do
				if SpireCooking.isFireId(it:getId()) then
					fid, stack = it:getId(), t:getThingIndex(it)
				end
			end
			for _, d in ipairs({ { 0, 1 }, { 1, 0 }, { -1, 0 }, { 0, -1 }, { 1, 1 }, { -1, 1 } }) do
				local p = Position(fire.x + d[1], fire.y + d[2], fire.z)
				local tt = Tile(p)
				if tt and tt:isWalkable() and not tt:getTopCreature() then
					player:teleportTo(p, true)
					break
				end
			end
		end
		local p = player:getPosition()
		out("s0cookfire", player, { fx = fire and fire.x or 0, fy = fire and fire.y or 0, fz = fire and fire.z or 0, id = fid, stack = stack, x = p.x, y = p.y, z = p.z })
	elseif cmd == "cookgive" then -- QA1: "id count id count ..." into the backpack
		backpack(player)
		for id, n in rest:gmatch("(%d+)%s+(%d+)") do
			player:addItem(tonumber(id), tonumber(n))
		end
		out("s0cookgive", player, {})
	elseif cmd == "cookxp" then -- QA1: Cooking level L, `need` experience short of L+1
		local lvl, need = rest:match("(%d+)%s*(%d*)")
		lvl, need = tonumber(lvl), tonumber(need) or 0
		local xp = 0
		for l = 0, lvl - 1 do
			xp = xp + SpireCooking.xpForNext(l)
		end
		if need > 0 then
			xp = xp + SpireCooking.xpForNext(lvl) - need
		end
		player:kv():scoped("spirebound-cooking"):set("xp", xp)
		out("s0cookxp", player, { level = SpireCooking.level(player), xp = xp })
	elseif cmd == "cookstate" then -- QA1: the skill, the Cookbook, the meal; counts of the item ids asked for
		local m = SpireCooking.current(player)
		local f = { level = SpireCooking.level(player), xp = SpireCooking.xp(player), book = SpireCooking.count(player),
			meal = m and m.id or "none", value = m and m.value or 0 }
		for id in rest:gmatch("%d+") do
			f["n" .. id] = player:getItemCount(tonumber(id))
		end
		out("s0cookstate", player, f)
	elseif cmd == "cookdish" then -- QA1: the best dish of this item id in the backpack: its name, quality, cook
		local found
		for _, it in ipairs(SpireGear.carried(player) or {}) do
			if it:getId() == tonumber(rest) then
				found = it
			end
		end
		if not found then
			local bp = player:getSlotItem(CONST_SLOT_BACKPACK)
			for i = 0, bp and bp:getSize() - 1 or -1 do
				local it = bp:getItem(i)
				if it and it:getId() == tonumber(rest) then
					found = it
				end
			end
		end
		out("s0cookdish", player, { name = found and found:getName() or "none", q = found and (found:getCustomAttribute("sb_dish_q") or 100) or 0,
			cook = found and found:getCustomAttribute("sb_cook") or "none", index = found and found:getParent() and found:getParent():isContainer() and found:getParent():getItemHoldingCount() or -1 })
	elseif cmd == "mealhit" then -- QA1: one 50 energy hit from this character on a fresh monster two tiles away: what it lost
		local p = player:getPosition()
		local m = Game.createMonster(rest ~= "" and rest or "Bristle Boar", Position(p.x + 2, p.y, p.z), true, true)
		local dealt, max = 0, 0
		if m then
			max = m:getHealth()
			doTargetCombatHealth(player, m, COMBAT_ENERGYDAMAGE, -50, -50, CONST_ME_NONE, ORIGIN_MELEE) -- (ORIGIN_NONE skips the damage events)
			dealt = max - m:getHealth()
			m:remove()
		end
		out("s0mealhit", player, { dealt = dealt, max = max, spiced = SpireCooking.boost(player, "spiced") })
	elseif cmd == "cooktile" then -- QA1: the item ids lying on a tile
		local x, y, z = rest:match("(%d+)%s+(%d+)%s+(%d+)")
		local t = Tile(Position(tonumber(x), tonumber(y), tonumber(z)))
		local ids = {}
		for _, it in ipairs(t and t:getItems() or {}) do
			table.insert(ids, it:getId())
		end
		out("s0cooktile", player, { items = #ids > 0 and table.concat(ids, ",") or "none" })
	elseif cmd == "where" then
		local p = player:getPosition()
		out("s0where", player, { x = p.x, y = p.y, z = p.z, zone = SpirePvP.zoneAt(p) })
	end
	return true
end
s0:separator(" ")
s0:groupType("normal")
s0:register()
