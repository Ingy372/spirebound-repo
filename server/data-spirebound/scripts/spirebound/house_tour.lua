-- !tour: look inside an unsold estate or Spire Manor (DESIGN.md 7.6; Jay, 2026-11-28: "when a player walks up to the
-- fence they will be stopped by a message telling them to type !tour. they will be accepted in for a 5 minute window.")
-- Stepping up to an unsold paid house's door tells you to type !tour; !tour takes you inside for 5 minutes (signs at
-- each feature say what it does and the house's price); nothing inside can be used, moved or taken; you are put back
-- at the door when the time is up, when the house sells, or when you log out.

SpireTour = {
	SECONDS = 5 * 60,
	REACH = 3, -- how close to the door !tour works
	visitors = {}, -- player id -> { house = id, untilTime, back = {x, y, z} }
	told = {}, -- player id -> last time the door message was shown
}
SpireCleanup.add(function(pid)
	SpireTour.visitors[pid], SpireTour.told[pid] = nil, nil
end)

function SpireTour.active(player)
	return SpireTour.visitors[player:getId()] ~= nil
end

-- Pure: may a tour start? a = { shopHouse, owned, near, already }
function SpireTour.check(a)
	if not a.shopHouse then
		return false, "Stand at the door of an estate or Spire Manor that is for sale, then say !tour."
	end
	if a.owned then
		return false, "This house has an owner now: it opens only for its owner and guests (or an Open House)."
	end
	if not a.near then
		return false, "Step up to its door first."
	end
	if a.already then
		return false, "You are already on a tour."
	end
	return true
end

-- the unsold paid house whose door is within REACH, or nil
local function houseAtDoor(pos)
	for _, h in ipairs(Game.getHouses()) do
		if SpireShop.SHOP_HOUSES[h:getName()] then
			local e = h:getExitPosition()
			if e.z == pos.z and pos:getDistance(e) <= SpireTour.REACH then
				return h
			end
		end
	end
end
SpireTour.houseAtDoor = houseAtDoor

-- The engine only lets invited players stand on house tiles, and it ignores the guest list of a house nobody owns,
-- but it does honour "everyone" (*). So while somebody is touring an unsold house its list is "*", and the door guard
-- below sends anyone who is not on a tour back out with the !tour message. With no visitor left the list is emptied
-- (a restart empties the lists of every unsold paid house).
local function touringHouse(hid)
	for _, v in pairs(SpireTour.visitors) do
		if v.house == hid then
			return true
		end
	end
	return false
end

local function setOpen(h)
	if h:getOwnerGuid() == 0 then
		h:setAccessList(GUEST_LIST, touringHouse(h:getId()) and "*" or "")
	end
end
SpireTour.setOpen = setOpen

local function price(h)
	for _, e in ipairs(SpireShop.catalog) do
		if e.house == h:getName() then
			return e.price
		end
	end
	return 0
end

function SpireTour.start(player)
	local h = houseAtDoor(player:getPosition())
	local ok, why = SpireTour.check({ shopHouse = h ~= nil, owned = h ~= nil and h:getOwnerGuid() ~= 0, near = h ~= nil,
		already = SpireTour.active(player) })
	if not ok then
		return false, why
	end
	local t = SpirePortals.info(h:getId()).tour
	if not t then
		return false, "This house can't be toured yet."
	end
	local back = h:getExitPosition()
	SpireTour.visitors[player:getId()] = { house = h:getId(), untilTime = os.time() + SpireTour.SECONDS, back = { x = back.x, y = back.y, z = back.z } }
	setOpen(h)
	player:teleportTo(Position(t[1], t[2], t[3]))
	player:getPosition():sendMagicEffect(CONST_ME_TELEPORT)
	return true, string.format("Welcome to %s. You have 5 minutes to look around: the signs say what each feature does. It costs %d %s in the Spire Shop (!shop). Nothing here can be used or taken on a tour.",
		h:getName(), price(h), SpireShop.CURRENCY)
end

function SpireTour.finish(pid, why)
	local v = SpireTour.visitors[pid]
	SpireTour.visitors[pid] = nil
	local p = Player(pid)
	local h = v and House(v.house)
	if h then
		setOpen(h)
	end
	if not v or not p then
		return
	end
	p:teleportTo(Position(v.back.x, v.back.y, v.back.z))
	p:getPosition():sendMagicEffect(CONST_ME_TELEPORT)
	p:sendTextMessage(MESSAGE_EVENT_ADVANCE, why)
end

local cmd = TalkAction("!tour")
function cmd.onSay(player, words, param)
	local ok, msg = SpireTour.start(player)
	if ok then
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, msg)
	else
		player:sendCancelMessage(msg)
	end
	return true
end
cmd:groupType("normal")
cmd:register()

-- Every 2 seconds: end tours whose time is up or whose house sold; tell people at an unsold door about !tour
local tick = GlobalEvent("SpireTourTick")
function tick.onThink(interval)
	local now = os.time()
	for pid, v in pairs(SpireTour.visitors) do
		local h = House(v.house)
		if not Player(pid) then
			SpireTour.visitors[pid] = nil
			local h = House(v.house)
			if h then
				setOpen(h)
			end
		elseif not h or h:getOwnerGuid() ~= 0 then
			SpireTour.finish(pid, "The house has just been sold: your tour is over.")
		elseif now >= v.untilTime then
			SpireTour.finish(pid, "Your 5-minute tour is over. Say !tour at the door to look again.")
		end
	end
	for _, h in ipairs(Game.getHouses()) do
		if SpireShop.SHOP_HOUSES[h:getName()] and h:getOwnerGuid() == 0 then
			local e = h:getExitPosition()
			for _, c in ipairs(Game.getSpectators(e, false, true, 1, 1, 1, 1)) do
				local p = c:getPlayer()
				if p and not SpireTour.active(p) and now - (SpireTour.told[p:getId()] or 0) >= 60 then
					SpireTour.told[p:getId()] = now
					p:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format("%s is for sale (%d %s). Type !tour to look inside for 5 minutes.",
						h:getName(), price(h), SpireShop.CURRENCY))
				end
			end
		end
	end
	return true
end
tick:interval(2000)
tick:register()

-- Look, don't touch: a visitor on a tour can't move anything
local hands = EventCallback("SpireTourHands")
function hands.playerOnMoveItem(player, item, count, fromPosition, toPosition, fromCylinder, toCylinder)
	if SpireTour.active(player) then
		player:sendCancelMessage("You are on a tour: look, but don't touch.")
		return false
	end
	return true
end
hands:register()

-- A visitor who logs out on a tour wakes up at the door
local logout = CreatureEvent("SpireTourLogout")
function logout.onLogout(player)
	local v = SpireTour.visitors[player:getId()]
	if v then
		SpireTour.finish(player:getId(), "")
	end
	return true
end
logout:register()

local startup = GlobalEvent("SpireTourStartup")
function startup.onStartup()
	for _, h in ipairs(Game.getHouses()) do
		if SpireShop.SHOP_HOUSES[h:getName()] and h:getOwnerGuid() == 0 then
			h:setAccessList(GUEST_LIST, "")
		end
	end
	return true
end
startup:register()

-- The door guard: while an unsold house stands open for a tour, nobody else walks in. Stepping onto its doorway
-- without a tour sends you back out with the !tour message (the owner of a sold house never meets it).
local guard = MoveEvent()
function guard.onStepIn(creature, item, position, fromPosition)
	local player = creature:getPlayer()
	if not player or SpireTour.active(player) or player:getGroup():getAccess() then
		return true
	end
	local tile = Tile(position)
	local h = tile and tile:getHouse()
	if not h or h:getOwnerGuid() ~= 0 or not SpireShop.SHOP_HOUSES[h:getName()] then
		return true
	end
	player:teleportTo(h:getExitPosition(), true)
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, h:getName() .. " is for sale. Type !tour to look inside for 5 minutes.")
	return true
end
guard:type("stepin")
for _, info in pairs(HouseInfo or {}) do
	if info.door then
		guard:position(Position(info.door[1], info.door[2], info.door[3]))
	end
end
guard:register()
