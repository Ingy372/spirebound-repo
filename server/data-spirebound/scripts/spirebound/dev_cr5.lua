-- CR5 part 3 (2026-12-21): item copying through the trade window and the mailbox, tried with two real, logged-in
-- characters (tools/loadtest.py review --only CR5). Like dev_review.lua: only on a server started with SPIRE_LOADTEST=1,
-- and only for the loadbotN@localhost test accounts.
--   /cr5 prep giver     in Hearthgate's temple, a bag at the front of the backpack holding a marked Hearthguard Sword and 100 gold coins (what is traded)
--   /cr5 prep taker     a rope at the front of the backpack (the counter offer)
--   /cr5 meet <name>    stand next to that character (trades need the two side by side)
--   /cr5 seal <point> <file>   stand on a free tile beside the sealed gate tile WorldPoints[<point>] and write into
--                       <file> three steps into it (the client's arrow-key walk); /cr5 sealcheck <point> then logs
--                       whether the character got onto or past the seal
--   /cr5 count          log how many marked swords this character holds anywhere (worn, bags, depot, inbox, store
--                       inbox) and its gold coins
--   /cr5 dbcount <name> log what the database holds right now for this character and <name>: swords and gold coins
--                       (shows whether the trade was saved at once, so a crash can't undo one side of it)
if os.getenv("SPIRE_LOADTEST") ~= "1" then
	return
end

local MARK = "cr5mark"
local SWORD = 3264   -- the Hearthguard Sword's base item (lib/spirebound/gear_data.lua)

local function isBot(player)
	local q = db.storeQuery("SELECT `email` FROM `accounts` WHERE `id` = " .. player:getAccountId())
	local email = q and Result.getString(q, "email")
	if q then
		Result.free(q)
	end
	return email and email:match("^loadbot%d*@localhost$") ~= nil
end

local function each(container, fn)
	if container then
		for _, it in ipairs(container:getItems(true) or {}) do
			fn(it)
		end
	end
end

local function holdings(player)
	local marks, gold = 0, 0
	local function look(it)
		if it:getCustomAttribute(MARK) then
			marks = marks + 1
		end
		if it:getId() == 3031 then
			gold = gold + it:getCount()
		end
	end
	for slot = CONST_SLOT_HEAD, CONST_SLOT_AMMO do
		local it = player:getSlotItem(slot)
		if it then
			look(it)
			if it:isContainer() then
				each(it, look)
			end
		end
	end
	each(player:getInbox(), look)
	each(player:getStoreInbox(), look)
	for town = 1, 12 do
		each(player:getDepotChest(town, false), look)
	end
	return marks, gold
end

local function dbItems(name)
	local swords, gold = 0, 0
	local q = db.storeQuery("SELECT i.`itemtype`, i.`count` FROM `player_items` i JOIN `players` p ON p.`id` = i.`player_id` WHERE p.`name` = "
		.. db.escapeString(name) .. " UNION ALL SELECT d.`itemtype`, d.`count` FROM `player_depotitems` d JOIN `players` p ON p.`id` = d.`player_id` WHERE p.`name` = "
		.. db.escapeString(name) .. " UNION ALL SELECT x.`itemtype`, x.`count` FROM `player_inboxitems` x JOIN `players` p ON p.`id` = x.`player_id` WHERE p.`name` = "
		.. db.escapeString(name))
	if q then
		repeat
			local t, c = Result.getNumber(q, "itemtype"), Result.getNumber(q, "count")
			if t == SWORD then
				swords = swords + 1
			elseif t == 3031 then
				gold = gold + math.max(1, c)
			end
		until not Result.next(q)
		Result.free(q)
	end
	return swords, gold
end

local cr5 = TalkAction("/cr5")
function cr5.onSay(player, words, param)
	if not isBot(player) then
		return false
	end
	local cmd, rest = param:match("^%s*(%a+)%s*(.*)$")
	local name = player:getName()
	if cmd == "prep" and rest == "giver" then
		-- in the temple (a safe zone): no monster can take a coin while the test counts them
		local t = WorldPoints.temple_hearthgate
		player:teleportTo(Position(t.x, t.y + 2, t.z), true)
		local bag = Game.createItem(2853, 1)
		local sword = SpireGear.create("f1_vanguard_sword", "average")
		sword:setCustomAttribute(MARK, player:getGuid())
		bag:addItemEx(sword)
		bag:addItem(3031, 100)
		player:getSlotItem(CONST_SLOT_BACKPACK):addItemEx(bag, 0, FLAG_NOLIMIT)
		local m, g = holdings(player)
		logger.info("[LOADTEST] rv cr5 {} step=prep marks={} gold={} bank={} first={}", name, m, g, player:getBankBalance(), player:getSlotItem(CONST_SLOT_BACKPACK):getItem(0) and player:getSlotItem(CONST_SLOT_BACKPACK):getItem(0):getId() or 0)
	elseif cmd == "prep" and rest == "taker" then
		player:getSlotItem(CONST_SLOT_BACKPACK):addItemEx(Game.createItem(3003, 1), 0, FLAG_NOLIMIT)
		local m, g = holdings(player)
		logger.info("[LOADTEST] rv cr5 {} step=prep marks={} gold={} bank={} first={}", name, m, g, player:getBankBalance(), player:getSlotItem(CONST_SLOT_BACKPACK):getItem(0) and player:getSlotItem(CONST_SLOT_BACKPACK):getItem(0):getId() or 0)
	elseif cmd == "meet" then
		local other = Player(rest)
		if other then
			local q = other:getPosition()
			player:teleportTo(Position(q.x + 1, q.y, q.z), true)
		end
		logger.info("[LOADTEST] rv cr5 {} step=meet found={}", name, other and 1 or 0)
	elseif cmd == "seal" then
		local point, file = rest:match("^(%S+)%s+(%S+)$")
		local seal = point and WorldPoints[point]
		local placed, dir = 0, ""
		for _, d in ipairs({ { 0, 1, "n" }, { 0, -1, "s" }, { 1, 0, "w" }, { -1, 0, "e" } }) do
			local q = seal and Position(seal.x + d[1], seal.y + d[2], seal.z)
			local t = q and Tile(q)
			if t and t:getGround() and t:isWalkable(false, false, false, false, true) then
				player:teleportTo(q, true)
				placed, dir = 1, d[3]
				break
			end
		end
		SpireCr5Start = SpireCr5Start or {}
		SpireCr5Start[player:getId()] = player:getPosition()
		local f = io.open(file, "w")
		if f then
			f:write(string.rep(dir, 3))
			f:close()
		end
		local boulder = seal and Tile(seal) and Tile(seal):getItemById(1772)
		logger.info("[LOADTEST] rv cr5 {} step=seal point={} placed={} sealed={} dir={}", name, point or "?", placed, boulder and 1 or 0, dir ~= "" and dir or "none")
	elseif cmd == "sealcheck" then
		local seal = WorldPoints[rest]
		local here, start = player:getPosition(), (SpireCr5Start or {})[player:getId()]
		local onSeal = seal and here.x == seal.x and here.y == seal.y and here.z == seal.z and 1 or 0
		local moved = start and (here.x ~= start.x or here.y ~= start.y or here.z ~= start.z) and 1 or 0
		local t = WorldPoints.temple_hearthgate -- the floor guard sends anyone on a sealed floor back to the temple
		local home = math.abs(here.x - t.x) <= 3 and math.abs(here.y - t.y) <= 3 and here.z == t.z and 1 or 0
		logger.info("[LOADTEST] rv cr5 {} step=sealcheck point={} onseal={} moved={} home={}", name, rest, onSeal, moved, home)
	elseif cmd == "count" then
		local m, g = holdings(player)
		logger.info("[LOADTEST] rv cr5 {} step=count marks={} gold={} bank={}", name, m, g, player:getBankBalance())
	elseif cmd == "dbcount" then
		local ms, mg = dbItems(player:getName())
		local os_, og = dbItems(rest)
		logger.info("[LOADTEST] rv cr5 {} step=db myswords={} mygold={} otherswords={} othergold={}", name, ms, mg, os_, og)
	end
	return false
end
cr5:separator(" ")
cr5:groupType("normal")
cr5:register()
