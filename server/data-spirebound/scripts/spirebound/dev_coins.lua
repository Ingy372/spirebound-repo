-- Real-character check for looted gold changing itself up (coin_change.lua; tools/ai4_review.py --only COINS). Only
-- when the server was started with SPIRE_LOADTEST=1 (the test copies), and only for the loadbotN@localhost accounts.
--   /coinsm kill   this character's backpack emptied and filled to the last slot with 100-coin gold stacks, then a
--                  Road Bandit beside it killed by this character's blow; its corpse is sure to hold 57 more gold
--   /coinsm read   gold, platinum and free slots in the backpack, the money carried, and gold left in the corpse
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

local corpseAt, before = {}, {}

local cmd = TalkAction("/coinsm")
function cmd.onSay(player, words, param)
	if not isBot(player) then
		return true
	end
	local bp = player:getSlotItem(CONST_SLOT_BACKPACK)
	if not bp or not bp:isContainer() then
		player:addItem(2854, 1, true, 1, CONST_SLOT_BACKPACK)
		bp = player:getSlotItem(CONST_SLOT_BACKPACK)
	end
	if param == "kill" then
		for i = bp:getSize() - 1, 0, -1 do
			local it = bp:getItem(i)
			if it then it:remove() end
		end
		for _ = 1, bp:getCapacity() do
			bp:addItem(ITEM_GOLD_COIN, 100, INDEX_WHEREEVER, FLAG_NOLIMIT)
		end
		local p = player:getPosition()
		local at = Position(p.x + 1, p.y, p.z)
		local m = Game.createMonster("Road Bandit", at, true, true)
		if not m then
			out("coinsread", player, { err = "nomonster" })
			return false
		end
		corpseAt[player:getId()] = m:getPosition()
		SpireCoins.testDrop[player:getId()] = 57
		before[player:getId()] = { slots = bp:getCapacity(), money = player:getMoney() }
		doTargetCombatHealth(player, m, COMBAT_PHYSICALDAMAGE, -100000, -100000, CONST_ME_DRAWBLOOD)
	elseif param == "read" then
		local gold, plat, left = 0, 0, -1
		for i = 0, bp:getSize() - 1 do
			local it = bp:getItem(i)
			if it and it:getId() == ITEM_GOLD_COIN then gold = gold + it:getCount() end
			if it and it:getId() == ITEM_PLATINUM_COIN then plat = plat + it:getCount() end
		end
		local at = corpseAt[player:getId()]
		local tile = at and Tile(at)
		for _, it in ipairs(tile and tile:getItems() or {}) do
			if it:isContainer() then
				left = math.max(left, 0) + it:getItemCountById(ITEM_GOLD_COIN)
			end
		end
		local b = before[player:getId()] or {}
		out("coinsread", player, { gold = gold, plat = plat, free = bp:getEmptySlots(false), money = player:getMoney(), left = left,
			slots = b.slots or -1, before = b.money or -1 })
	end
	return false
end
cmd:separator(" ")
cmd:groupType("normal")
cmd:register()
