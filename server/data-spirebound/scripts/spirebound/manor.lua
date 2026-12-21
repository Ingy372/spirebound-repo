-- Spire Manor in the game (rules: lib/spirebound/manor.lua; map: maps/manor.py).
--   !manor                 what the manor offers
--   !manor let <1|2> <gold> / !manor keep <1|2>   the guest houses (scripts/spirebound/guest_houses.lua)
--   !manor recall          the owner (any character of the owning account), at a hunting ground's gate: home to the
--                          portal room after 3 seconds standing still, never in a fight

local function manorHouse() -- Floor 1's manor
	for _, h in ipairs(Game.getHouses()) do
		if h:getName() == SpireManor.HOUSE then
			return h
		end
	end
end
SpireManor.house = manorHouse

-- Every floor's manor (HL11: Floor 2's is Hornwater Manor), Floor 1's first
function SpireManor.all()
	local out = {}
	for _, h in ipairs(Game.getHouses()) do
		if SpireManor.is(h) then
			table.insert(out, h)
		end
	end
	table.sort(out, function(a, b)
		if (a:getName() == SpireManor.HOUSE) ~= (b:getName() == SpireManor.HOUSE) then
			return a:getName() == SpireManor.HOUSE
		end
		return a:getId() < b:getId()
	end)
	return out
end

-- The manor this player's account owns (one paid house per account), or nil
function SpireManor.ownedBy(player)
	for _, h in ipairs(SpireManor.all()) do
		if SpirePaid.isOwner(player, h) then
			return h
		end
	end
end

-- The owner's name (the engine's house object only knows the owner's number)
function SpireManor.ownerName(house)
	local guid = house:getOwnerGuid()
	local online = Player(guid)
	if online then
		return online:getName()
	end
	local q = db.storeQuery("SELECT `name` FROM `players` WHERE `id` = " .. guid)
	local name = q and Result.getString(q, "name") or nil
	if q then
		Result.free(q)
	end
	return name
end

local function nearGate(pos)
	for name, p in pairs(WorldPoints) do
		if name:find("^gate_") and p.z == pos.z and pos:getDistance(p) <= SpirePortals.GATE_RADIUS then
			return true
		end
	end
	return false
end
SpireManor.nearGate = nearGate

SpireManor.recalling = {} -- player id -> true while the 3 seconds run

-- Used by the command and the tests (a real character, the real map). Returns ok, message (the trip itself happens
-- after RECALL_SECONDS if the player stood still and stayed out of a fight).
function SpireManor.recall(player)
	local house = SpireManor.ownedBy(player) or manorHouse()
	local a = { isOwner = SpirePaid.isOwner(player, house), nearGate = nearGate(player:getPosition()), inFight = SpirePortals.inFight(player), moved = false }
	local ok, why = SpirePortals.recallCheck(a)
	if not ok then
		return false, why
	end
	local pid, from = player:getId(), player:getPosition()
	SpireManor.recalling[pid] = true
	from:sendMagicEffect(CONST_ME_MAGIC_BLUE)
	addEvent(function()
		SpireManor.recalling[pid] = nil
		local p = Player(pid)
		if not p then
			return
		end
		local pos = p:getPosition()
		a.moved = pos.x ~= from.x or pos.y ~= from.y or pos.z ~= from.z
		a.inFight = SpirePortals.inFight(p)
		local ok2, why2 = SpirePortals.recallCheck(a)
		if not ok2 then
			p:sendCancelMessage(why2)
			return
		end
		local to = SpireManor.point(house, "manor_portal_room")
		pos:sendMagicEffect(CONST_ME_TELEPORT)
		p:teleportTo(Position(to.x, to.y, to.z))
		p:getPosition():sendMagicEffect(CONST_ME_TELEPORT)
		p:sendTextMessage(MESSAGE_EVENT_ADVANCE, house:getName() .. " calls you home.")
	end, SpirePortals.RECALL_SECONDS * 1000)
	return true, "Stand still: " .. house:getName() .. " calls you home in " .. SpirePortals.RECALL_SECONDS .. " seconds."
end

local cmd = TalkAction("!manor")
function cmd.onSay(player, words, param)
	local p = (param or ""):lower()
	if p:match("^%s*let") or p:match("^%s*keep") then -- the guest houses (scripts/spirebound/guest_houses.lua)
		local ok, text = SpireGuest.command(player, p)
		if ok then
			player:sendTextMessage(MESSAGE_EVENT_ADVANCE, text)
		else
			player:sendCancelMessage(text)
		end
	elseif p:match("^%s*recall") then
		local ok, text = SpireManor.recall(player)
		if ok then
			player:sendTextMessage(MESSAGE_EVENT_ADVANCE, text)
		else
			player:sendCancelMessage(text)
		end
	else
		local here = Tile(player:getPosition()) and Tile(player:getPosition()):getHouse()
		local house = (here and SpireManor.is(here) and here) or SpireManor.ownedBy(player) or manorHouse()
		local owner = house and house:getOwnerGuid() ~= 0 and SpireManor.ownerName(house) or nil
		player:showTextDialog(2821, table.concat(SpireManor.lines(house), "\n") .. "\n\n" .. (owner and ("Keeper this season: " .. owner .. ".") or "It has no Keeper this season. Say !tour at its door to look inside."))
	end
	return true
end
cmd:separator(" ")
cmd:groupType("normal")
cmd:register()

-- The Keeper's title: given the first time the owner logs in (it stays, like every title)
local login = CreatureEvent("SpireManorLogin")
function login.onLogin(player)
	local house = SpireManor.ownedBy(player)
	if house then
		local titles = player:kv():scoped("spirebound-titles")
		if not titles:get(SpireManor.TITLE) then
			titles:set(SpireManor.TITLE, os.time())
			player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "You hold the deed to " .. house:getName() .. ": you earned the title " .. SpireManor.TITLE .. ". Say !manor to see what your house can do.")
		end
	end
	return true
end
login:register()

-- Fixed furniture (the manor's, and the public rooms and halls of maps/furnish.py and maps/spire_foot.py): tables, racks, the exercise dummies and the rest stay where the map put them
local fixed = EventCallback("SpireManorFixtures")
function fixed.playerOnMoveItem(player, item, count, fromPosition, toPosition, fromCylinder, toCylinder)
	if item:getActionId() == SpireManor.FIXTURE_AID then
		player:sendCancelMessage("That is fixed in place.")
		return false
	end
	return true
end
fixed:register()

-- HB19: the great hall's banners in the owner's colours (lib/spirebound/manor.lua SpireManor.bannerColour). Hung again
-- when the owner changes outfit or logs in, at start-up, and once a minute (a new owner shows within a minute).
local function ownerOutfit(house)
	local guid = house and house:getOwnerGuid() or 0
	if guid == 0 then
		return nil
	end
	local online = Player(guid)
	if online then
		return online:getOutfit()
	end
	local q = db.storeQuery("SELECT `lookbody` FROM `players` WHERE `id` = " .. guid)
	local body = q and Result.getNumber(q, "lookbody") or nil
	if q then
		Result.free(q)
	end
	return body and { lookBody = body } or nil
end

-- Hang the banners in `colour` (default: the owner's); returns how many banners now show that colour (for the tests)
function SpireManor.hangBanners(colour)
	colour = colour or SpireManor.bannerColour(ownerOutfit(manorHouse()))
	local want = SpireManor.BANNERS[colour] or SpireManor.BANNERS.red
	local n = 0
	for k = 1, SpireManor.BANNER_POINTS do
		local p = WorldPoints and WorldPoints["manor_banner_" .. k]
		local tile = p and Tile(p)
		if tile then -- (a tapestry hangs on the wall as a top item: getItems does not list it, getItemById finds it)
			for _, id in pairs(SpireManor.BANNERS) do
				local it = tile:getItemById(id)
				if it then
					if id ~= want then
						it:transform(want)
					end
					n = n + 1
					break
				end
			end
		end
	end
	SpireManor.bannerNow = colour
	return n, colour
end

local banners = GlobalEvent("SpireManorBanners")
function banners.onThink(interval)
	pcall(SpireManor.hangBanners)
	return true
end
banners:interval(60000)
banners:register()

local bannersStart = GlobalEvent("SpireManorBannersStart")
function bannersStart.onStartup()
	pcall(SpireManor.hangBanners)
	return true
end
bannersStart:register()

local bannersLogin = CreatureEvent("SpireManorBannersLogin")
function bannersLogin.onLogin(player)
	local house = manorHouse()
	if house and house:getOwnerGuid() == player:getGuid() then
		addEvent(function() pcall(SpireManor.hangBanners) end, 1000)
	end
	return true
end
bannersLogin:register()

local bannersOutfit = EventCallback("SpireManorBannersOutfit")
function bannersOutfit.creatureOnChangeOutfit(creature, outfit)
	local player = creature and creature:getPlayer()
	local house = player and manorHouse()
	if house and house:getOwnerGuid() == player:getGuid() then
		addEvent(function() pcall(SpireManor.hangBanners) end, 100) -- (after the change is made)
	end
	return true
end
bannersOutfit:register()
