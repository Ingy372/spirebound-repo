-- Real-character checks for Blood Marks (roadmap FB9; tools/ai4_review.py --only BM). Only when the server was started
-- with SPIRE_LOADTEST=1 (the test copies), and only for the loadbotN@localhost test accounts.
--   /bm prep              no marks, no titles from marks, no skull or murders, past the new-climber protection; for
--                         this run the test characters' shared connection does not count against a mark (they all play
--                         from this PC)
--   /bm go <slot> [file]  to Floor 1's Contested ground (the apex spawn, outside its Deadzone core; its monsters near
--                         the spot are cleared so only the killer can end the victim): slot 0 the killer,
--                         slot 1 the victim one step east; the file gets this character's id (the killer attacks it)
--   /bm load              (the victim) 36 plain torches in the backpack and a bag inside it, and 2 named torches that
--                         are bound and must stay; health down to 1 so one hit ends it
--   /bm cass              beside Bounty Warden Cass in Hearthgate
--   /bm grant <n>         n more marks (to reach a title's price)
--   /bm read [tag]        marks, titles, potions, torches carried, and the last Contested kill
if os.getenv("SPIRE_LOADTEST") ~= "1" then
	return
end

local TORCH = 2920
local BAG = 2854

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

local function free(pos)
	for r = 0, 4 do
		for dx = -r, r do
			for dy = -r, r do
				local p = Position(pos.x + dx, pos.y + dy, pos.z)
				local t = Tile(p)
				if t and t:getGround() and not t:getTopCreature() and t:isWalkable(false, false, false, false, true)
					and SpirePvP.zoneAt(p) == "contested" then
					return p
				end
			end
		end
	end
	return pos
end

-- a spot on Floor 1's Contested ground, outside the Deadzone core (world_points.lua: contested 1025-1078, deadzone 1042-1061)
local SPOT = Position(1033, 1050, 7)

local function torches(player)
	local loose, named = 0, 0
	local bag = player:getSlotItem(CONST_SLOT_BACKPACK)
	for _, it in ipairs(bag and bag:getItems(true) or {}) do
		if it:getId() == TORCH then
			if it:hasAttribute(ITEM_ATTRIBUTE_NAME) then named = named + 1 else loose = loose + 1 end
		end
	end
	return loose, named
end

local cmd = TalkAction("/bm")
function cmd.onSay(player, words, param)
	if not isBot(player) then
		return false
	end
	local B = SpireBloodMarks -- looked up here: the scripts load in no fixed order
	local c, a, b = param:match("^%s*(%a+)%s*(%S*)%s*(%S*)")
	if c == "prep" then
		B.ignoreIp = true
		local s = player:kv():scoped("spirebound-bloodmarks")
		s:remove("count")
		s:remove("last")
		for _, w in ipairs(B.WARES) do
			if w.title then player:kv():scoped("spirebound-titles"):remove(w.title) end
		end
		SpirePvP.scope(player):remove("frags")
		player:setSkull(SKULL_NONE)
		SpirePvP.setPlayTime(player, 10 * 3600)
		local bag = player:getSlotItem(CONST_SLOT_BACKPACK)
		for _, it in ipairs(bag and bag:getItems(true) or {}) do
			if it:getId() == TORCH or it:getId() == 236 or it:getId() == 237 or (it:getId() == BAG and it:getParent() == bag) then
				it:remove()
			end
		end
		player:addHealth(player:getMaxHealth())
		out("bmprep", player, { marks = B.count(player), level = player:getLevel(), protected = SpirePvP.protectedBelow() })
	elseif c == "go" then
		local slot = tonumber(a) or 0
		local p = free(Position(SPOT.x + slot, SPOT.y, SPOT.z))
		player:teleportTo(p, true)
		for _, m in ipairs(Game.getSpectators(p, false, false, 10, 10, 8, 8)) do -- the apex spawn's own monsters away
			if m:isMonster() and not m:getMaster() then
				m:remove()
			end
		end
		if b ~= "" then
			write(b, player:getId())
		end
		out("bmgo", player, { zone = SpirePvP.zoneAt(player:getPosition()), x = p.x, y = p.y })
	elseif c == "load" then
		local bag = player:getSlotItem(CONST_SLOT_BACKPACK)
		if bag then
			local inner = Game.createItem(BAG, 1)
			bag:addItemEx(inner, INDEX_WHEREEVER, FLAG_NOLIMIT)
			for i = 1, 36 do
				local t = Game.createItem(TORCH, 1)
				local into = (i <= 17) and bag or inner
				into:addItemEx(t, INDEX_WHEREEVER, FLAG_NOLIMIT)
			end
			for i = 1, 2 do
				local t = Game.createItem(TORCH, 1)
				t:setAttribute(ITEM_ATTRIBUTE_NAME, "keepsake torch")
				inner:addItemEx(t, INDEX_WHEREEVER, FLAG_NOLIMIT)
			end
		end
		player:addHealth(1 - player:getHealth())
		local loose, named = torches(player)
		out("bmload", player, { loose = loose, named = named, hp = player:getHealth() })
	elseif c == "cass" then
		local npc = Npc("Bounty Warden Cass")
		if npc then
			local q = npc:getPosition()
			player:teleportTo(Position(q.x, q.y + 1, q.z), true)
		end
		out("bmcass", player, { found = npc and 1 or 0 })
	elseif c == "grant" then
		out("bmgrant", player, { marks = B.add(player, tonumber(a) or 1) })
	elseif c == "read" then
		local loose, named = torches(player)
		local titles = player:kv():scoped("spirebound-titles")
		local t = B.trace or {}
		out("bmread", player, { tag = a ~= "" and a or "-", marks = B.count(player),
			blooded = titles:get("Blooded") and 1 or 0, health = player:getItemCount(236), mana = player:getItemCount(237),
			loose = loose, named = named, skull = player:getSkull(), victim = t.victim or "-",
			marked = t.marked and table.concat(t.marked, ",") or "-", dropped = t.dropped or -1 })
	end
	return true
end
cmd:separator(" ")
cmd:groupType("normal")
cmd:register()
