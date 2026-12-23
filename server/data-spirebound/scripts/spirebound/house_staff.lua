-- !staff: house staff bought in the Spire Shop (roadmap SH3; rules in lib/spirebound/staff.lua). One of each per house.
--   !staff                     who works in this house, and what your account can still place
--   !staff place <kind>        stand inside your house: that staff member comes to stand beside you (cook, doorkeeper,
--                              bard, gardener); one already placed here moves to the new spot
--   !staff dismiss <kind>      sends them away; your account can place them again
--   !staff outfit <kind>       switch that staff member to the outfit bought for them (staff_outfit_<kind>)
--   !staff livery              every staff member here takes your outfit's colours (staff_livery)
-- The staff stand where they were placed after every restart; a house that changes hands sends its staff back to the
-- account that placed them.
local St = SpireStaff
St.live = St.live or {} -- house id -> { [kind] = creature id }

local function staffLook(k, rec)
	local base = (rec.outfit and k.alt) or k.look
	local o = { lookType = base.lookType, lookHead = base.lookHead, lookBody = base.lookBody, lookLegs = base.lookLegs,
		lookFeet = base.lookFeet, lookAddons = 0 }
	if rec.livery then
		o.lookHead, o.lookBody, o.lookLegs, o.lookFeet = rec.livery[1], rec.livery[2], rec.livery[3], rec.livery[4]
	end
	return o
end

function St.npcOf(houseId, kind)
	local id = (St.live[houseId] or {})[kind]
	local c = id and Creature(id)
	return c
end

function St.despawn(houseId, kind)
	local c = St.npcOf(houseId, kind)
	if c then
		c:remove()
	end
	if St.live[houseId] then
		St.live[houseId][kind] = nil
	end
end

function St.despawnHouse(houseId)
	for kind in pairs(St.KINDS) do
		St.despawn(houseId, kind)
	end
end

function St.spawn(houseId, kind, rec)
	St.despawn(houseId, kind)
	local k = St.KINDS[kind]
	local npc = Game.createNpc(k.npc, Position(rec.x, rec.y, rec.z), false, true)
	if not npc then
		logger.warn("[Spirebound] staff: could not place the {} of house {}", kind, houseId)
		return nil
	end
	npc:setMasterPos(npc:getPosition())
	npc:setOutfit(staffLook(k, rec))
	St.live[houseId] = St.live[houseId] or {}
	St.live[houseId][kind] = npc:getId()
	return npc
end

-- Does the one who placed the staff still own the house? (gold house: the character; paid house: the account)
local function stillOwned(h, rec)
	if not h then
		return false
	end
	if rec.guid and h:getOwnerGuid() == rec.guid then
		return true
	end
	local paid = SpirePaid and SpirePaid.record(h:getName())
	return paid ~= nil and paid.account == rec.account
end

-- Bring back every house's staff (startup), sending staff of houses that changed hands back to their account
function St.restoreAll()
	local n = 0
	for _, h in ipairs(Game.getHouses()) do
		local recs = St.record(h:getId())
		local keep = {}
		for kind, rec in pairs(recs) do
			if St.KINDS[kind] and stillOwned(h, rec) then
				keep[kind] = rec
				if St.spawn(h:getId(), kind, rec) then
					n = n + 1
				end
			elseif St.KINDS[kind] then
				SpireShop.addCredit(rec.account, St.KINDS[kind].credit)
				logger.info("[Spirebound] staff: house {} changed hands: its {} went back to account {}", h:getId(), kind, rec.account)
			end
		end
		if next(recs) then
			St.setRecord(h:getId(), keep)
		end
	end
	return n
end

local function myHouse(player)
	local t = Tile(player:getPosition())
	local h = t and t:getHouse()
	if not h or not St.isOwner(player, h) then
		return nil
	end
	return h
end

-- a free tile of the house next to the player
local function spotBeside(player, h)
	local p = player:getPosition()
	for _, d in ipairs({ { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 }, { 1, 1 }, { -1, -1 }, { 1, -1 }, { -1, 1 } }) do
		local q = Position(p.x + d[1], p.y + d[2], p.z)
		local t = Tile(q)
		if t and t:getHouse() and t:getHouse():getId() == h:getId() and t:isWalkable(false, false, false, false, true)
			and not t:getTopCreature() then
			return q
		end
	end
end

function St.place(player, kind)
	local k = St.KINDS[kind or ""]
	if not k then
		return false, "Say !staff place cook, doorkeeper, bard or gardener."
	end
	local h = myHouse(player)
	if not h then
		return false, "Stand inside a house you own to place your staff."
	end
	local spot = spotBeside(player, h)
	if not spot then
		return false, "There is no free spot beside you in the house."
	end
	local recs = St.record(h:getId())
	local acc = player:getAccountId()
	if not recs[kind] and not SpireShop.useCredit(acc, k.credit) then
		return false, "Your account has no " .. kind .. " to place. Buy one with !shop buy " .. k.credit .. "."
	end
	local rec = recs[kind] or { account = acc }
	rec.x, rec.y, rec.z, rec.guid = spot.x, spot.y, spot.z, h:getOwnerGuid() ~= 0 and h:getOwnerGuid() or nil
	recs[kind] = rec
	St.setRecord(h:getId(), recs)
	St.spawn(h:getId(), kind, rec)
	SpireSave.now("staff placed")
	logger.info("[Spirebound] staff: {} placed the {} in house {}", player:getName(), kind, h:getId())
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Your " .. kind .. " takes up a place in " .. h:getName() .. ".")
	return true
end

function St.dismiss(player, kind)
	local h = myHouse(player)
	local recs = h and St.record(h:getId())
	if not recs or not recs[kind or ""] then
		return false, "No " .. tostring(kind) .. " works in this house."
	end
	SpireShop.addCredit(recs[kind].account, St.KINDS[kind].credit)
	recs[kind] = nil
	St.setRecord(h:getId(), recs)
	St.despawn(h:getId(), kind)
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Your " .. kind .. " leaves; you can place them again with !staff place " .. kind .. ".")
	return true
end

function St.dress(player, kind)
	local h = myHouse(player)
	local recs = h and St.record(h:getId())
	local k = St.KINDS[kind or ""]
	if not recs or not k or not recs[kind] then
		return false, "No " .. tostring(kind) .. " works in this house."
	end
	if not SpireShop.hasCredit(player:getAccountId(), k.outfit) then
		return false, "Your account has no outfit for the " .. kind .. ". Buy one with !shop buy " .. k.outfit .. "."
	end
	recs[kind].outfit = not recs[kind].outfit
	St.setRecord(h:getId(), recs)
	local npc = St.npcOf(h:getId(), kind)
	if npc then
		npc:setOutfit(staffLook(k, recs[kind]))
	end
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Your " .. kind .. " changes outfit.")
	return true
end

function St.livery(player)
	local h = myHouse(player)
	if not h then
		return false, "Stand inside a house you own."
	end
	if not SpireShop.hasCredit(player:getAccountId(), St.LIVERY) then
		return false, "Your account has no staff livery. Buy it with !shop buy staff_livery."
	end
	local o = player:getOutfit()
	local recs, n = St.record(h:getId()), 0
	for kind, rec in pairs(recs) do
		rec.livery = { o.lookHead, o.lookBody, o.lookLegs, o.lookFeet }
		local npc = St.npcOf(h:getId(), kind)
		if npc then
			npc:setOutfit(staffLook(St.KINDS[kind], rec))
		end
		n = n + 1
	end
	St.setRecord(h:getId(), recs)
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, SpireWords.count(n, "staff member now wears", "staff members now wear") .. " your colours.")
	return true
end

local cmd = TalkAction("!staff")
function cmd.onSay(player, words, param)
	local verb, rest = param:match("^%s*(%a+)%s*(%a*)")
	verb, rest = verb and verb:lower(), rest and rest:lower()
	local ok, why
	if verb == "place" then
		ok, why = St.place(player, rest)
	elseif verb == "dismiss" then
		ok, why = St.dismiss(player, rest)
	elseif verb == "outfit" then
		ok, why = St.dress(player, rest)
	elseif verb == "livery" then
		ok, why = St.livery(player)
	else
		local acc = player:getAccountId()
		local lines = { "House staff (company and comfort only: no bank, depot or trade)." }
		local h = myHouse(player)
		if h then
			table.insert(lines, "Working in " .. h:getName() .. ":")
			for kind in pairs(St.record(h:getId())) do
				table.insert(lines, "  " .. kind)
			end
		end
		table.insert(lines, "Your account can still place:")
		for kind, k in pairs(St.KINDS) do
			table.insert(lines, string.format("  %s: %d", kind, SpireShop.credits(acc)[k.credit] or 0))
		end
		table.insert(lines, "")
		table.insert(lines, "!staff place <kind> | dismiss <kind> | outfit <kind> | livery")
		player:showTextDialog(2821, table.concat(lines, "\n"))
		return false
	end
	if not ok then
		player:sendCancelMessage(why)
	end
	return false
end
cmd:separator(" ")
cmd:groupType("normal")
cmd:register()

local startup = GlobalEvent("SpireStaffStartup")
function startup.onStartup()
	local n = St.restoreAll()
	if n > 0 then
		logger.info("[Spirebound] staff: {} house staff back at their places", n)
	end
	return true
end
startup:register()
