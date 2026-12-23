-- Real-character checks for Floor 2's shops (roadmap FB5; tools/ai4_review.py --only SHOP2). Only when the server was
-- started with SPIRE_LOADTEST=1 (the test copies), and only for the loadbotN@localhost test accounts.
--   /shop2 open           opens Floor 2 on the test copy if it is sealed
--   /shop2 near <npc name>   one tile in front of that NPC (south, or the first free tile around)
--   /shop2 gold <n>          n gold coins in the backpack (the trade window pays from what is carried)
--   /shop2 read <tag>        gold carried and how many of each item checked here the character holds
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

-- the items FB5 added: rope and shovel (Iwan), quiver and poison arrows (Tavish), parcel, label and letter (Gethin)
local CHECK = { rope = 3003, shovel = 3457, quiver = 35562, poison = 3448, parcel = 3503, label = 3507, letter = 3505 }

local cmd = TalkAction("/shop2")
function cmd.onSay(player, words, param)
	if not isBot(player) then
		return false
	end
	local c, rest = param:match("^%s*(%a+)%s*(.-)%s*$")
	local fields = {}
	if c == "open" then -- the test copy's Floor 2 may be sealed (its boss never fell there): open it as a clear does
		if not Floors.isOpen(2) then
			Floors.recordClear(1, { player:getName() }, player:getName(), 0)
		end
		fields = { open = Floors.isOpen(2) and 1 or 0 }
	elseif c == "near" then
		local npc = Npc(rest)
		if npc then
			local p = npc:getPosition()
			for _, d in ipairs({ { 0, 1 }, { 1, 0 }, { -1, 0 }, { 0, -1 }, { 1, 1 }, { -1, 1 }, { 0, 2 } }) do
				local q = Position(p.x + d[1], p.y + d[2], p.z)
				local t = Tile(q)
				if t and t:getGround() and not t:getTopCreature() and t:isWalkable(false, false, false, false, true) then
					player:teleportTo(q, true)
					break
				end
			end
		end
		fields = { npc = npc and 1 or 0, name = rest }
	elseif c == "gold" then
		player:addItem(3031, math.min(100, tonumber(rest) or 0))
		fields = { gave = tonumber(rest) or 0 }
	elseif c == "read" then
		fields = { tag = rest ~= "" and rest or "-", money = player:getMoney() }
		for k, id in pairs(CHECK) do
			fields[k] = player:getItemCount(id)
		end
	end
	local parts = {}
	for k, v in pairs(fields) do
		table.insert(parts, k .. "=" .. tostring(v):gsub(" ", "_"))
	end
	table.sort(parts)
	logger.info("[LOADTEST] rv shop2 {} {}", player:getName(), table.concat(parts, " "))
	return true
end
cmd:separator(" ")
cmd:groupType("normal")
cmd:register()
