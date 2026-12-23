-- House portals in the game (rules: lib/spirebound/house_portals.lua; DESIGN.md 7.5).
--   !portal                 inside a house: its portals, where each points and what the next move costs
--   !portal set <n>         the owner, standing on the spot: point portal n here (first time free, then free/paid moves)
--   !portal <n>             inside the house: travel through portal n (owner, or one of the first guests on the list)
--   stepping on a portal pad in an estate or the manor does the same as !portal <n>
--   !manor recall           (scripts/spirebound/manor.lua) the manor's owner, at a hunting ground's gate
-- Replaces the old one-portal-per-character key ("3 changes per season").

-- the map's portal pads (maps/estates.py, maps/manor.py) carry SpirePortals.PAD_AID

local function houseHere(player)
	local tile = Tile(player:getPosition())
	return tile and tile:getHouse()
end

local function inFight(player)
	local t = player:getTile()
	if t and t:hasFlag(TILESTATE_PROTECTIONZONE) and not player:isPzLocked() then
		return false
	end
	return player:isPzLocked() or player:getCondition(CONDITION_INFIGHT, CONDITIONID_DEFAULT) ~= nil
end
SpirePortals.inFight = inFight

local function nearBossDoor(pos)
	for name, p in pairs(WorldPoints) do
		if (name:find("^boss_room") or name == "pass_arena" or name:find("boss_door")) and p.z == pos.z
			and pos:getDistance(p) <= SpirePortals.BOSS_DOOR_DISTANCE then
			return true
		end
	end
	return false
end

local function inBox(pos, nw, se)
	return nw and se and pos.z == nw.z and pos.x >= nw.x and pos.x <= se.x and pos.y >= nw.y and pos.y <= se.y
end

local function inTutorial(pos)
	return inBox(pos, WorldPoints.tutorial_yard_nw, WorldPoints.tutorial_yard_se)
		or inBox(pos, WorldPoints.tutorial_cellar_nw, WorldPoints.tutorial_cellar_se)
end

local function labyrinthAt(pos)
	local labs = {}
	for name, p in pairs(WorldPoints) do
		if name:find("lab%d_") then
			table.insert(labs, p)
		end
	end
	return SpireHouses.inLabyrinth(pos, labs)
end

-- the walled hunting ground a spot is in (SpireWilds.grounds), and the level its Waycrystal entry asks for
local function groundAt(pos)
	for _, g in ipairs((SpireWilds and SpireWilds.grounds) or {}) do
		if pos.x >= g.x1 and pos.x <= g.x2 and pos.y >= g.y1 and pos.y <= g.y2 and (pos.z == 7 or (g.zs and g.zs[pos.z])) then
			for _, c in ipairs(((SpireCrystalData and SpireCrystalData.grounds) or {})[SpirePortals.floorAt(pos)] or {}) do
				if c.id == g.id then
					return g.id, c.lo
				end
			end
			return g.id, nil
		end
	end
	return nil
end

-- The record for a house, keyed to its current owner (a paid house: the account; a gold house: the character)
function SpirePortals.load(house)
	local rec = kv.scoped(SpirePortals.STORE):get(tostring(house:getId()))
	local tier = SpirePortals.tierOf(house:getId())
	local key
	if SpirePortals.isPaid(tier) then
		local paid = SpirePaid.record(house:getName())
		key = "a" .. tostring(paid and paid.account or 0)
	else
		key = "g" .. tostring(house:getOwnerGuid())
	end
	return SpirePortals.normalise(rec, SpireSeason.current(), key), tier
end

function SpirePortals.save(house, rec)
	kv.scoped(SpirePortals.STORE):set(tostring(house:getId()), rec)
end

-- the newest floor the tower has opened (1 at launch)
function SpirePortals.latestOpening()
	return (Floors and Floors.highestOpen and Floors.highestOpen()) or 1
end

-- The highest floor a character has stood on (updated at login and every minute)
function SpirePortals.reached(player)
	local s = player:kv():scoped("spirebound-house")
	local f = SpirePortals.floorAt(player:getPosition())
	local r = s:get("reached") or 1
	if f > r then
		s:set("reached", f)
		r = f
	end
	return r
end

function SpirePortals.targetCheck(player, pos)
	local tile = Tile(pos)
	return SpirePortals.targetAllowed({
		zone = SpirePvP.zoneAt(pos), nearBoss = nearBossDoor(pos),
		secret = SpireSecrets.byPos[pos.x .. ":" .. pos.y .. ":" .. pos.z] ~= nil,
		house = tile ~= nil and tile:getHouse() ~= nil, labyrinth = labyrinthAt(pos), tutorial = inTutorial(pos),
		partyCave = SpireCrystals.inCave(pos), inFight = inFight(player),
	})
end

-- Point portal i of the player's house at where the player stands. Returns ok, message.
function SpirePortals.set(player, house, i)
	if not SpirePaid.isOwner(player, house) then
		return false, "Only the owner can set this house's portals."
	end
	local rec, tier = SpirePortals.load(house)
	local floor = SpirePortals.floorAt(house:getExitPosition())
	local n = SpirePortals.count(tier, floor)
	if not i or i < 1 or i > n then
		return false, "This house has " .. n .. " portal" .. (n == 1 and "" or "s") .. ": say !portal set 1" .. (n > 1 and (" to " .. n) or "") .. "."
	end
	local pos = player:getPosition()
	local ok, why = SpirePortals.targetCheck(player, pos)
	if not ok then
		return false, why
	end
	local latest = SpirePortals.latestOpening()
	local cost, kind = SpirePortals.moveCost(rec, i, tier, floor, latest)
	if cost > 0 and not player:removeMoneyBank(cost) then
		return false, string.format("Moving portal %d now costs %d gold (bank or backpack).", i, cost)
	end
	SpirePortals.noteMove(rec, i, kind, pos, latest)
	SpirePortals.save(house, rec)
	pos:sendMagicEffect(CONST_ME_TELEPORT)
	if cost > 0 then
		logger.info("[Spirebound] portal fee: {} paid {} gold (destroyed) to move portal {} of {}", player:getName(), cost, i, house:getName())
	end
	local nextCost, nextKind = SpirePortals.moveCost(rec, i, tier, floor, latest)
	local said = ({ first = "set here (the first setting is free)", free = "moved here (a free move)", opening = "moved here (the free move a new floor gives)", paid = "moved here for " .. cost .. " gold" })[kind]
	return true, string.format("Portal %d of %s %s. Next move: %s.", i, house:getName(), said, nextCost == 0 and "free" or (nextCost .. " gold"))
end

-- Travel through portal i of `house` (the player stands inside it). Returns ok, message.
function SpirePortals.use(player, house, i)
	local rec, tier = SpirePortals.load(house)
	local floor = SpirePortals.floorAt(house:getExitPosition())
	if not i or i < 1 or i > SpirePortals.count(tier, floor) then
		return false, "Which portal? Say !portal to see them."
	end
	local t = rec.t[tostring(i)]
	if not t then
		return false, "Portal " .. i .. " is not set yet. The owner stands at the spot and says !portal set " .. i .. "."
	end
	local isOwner = SpirePaid.isOwner(player, house)
	local skip = {}
	local paid = SpirePortals.isPaid(tier) and SpirePaid.record(house:getName())
	if paid then
		for _, nme in ipairs(SpirePaid.accountCharacters(paid.account)) do
			skip[nme:lower()] = true
		end
	end
	local to = Position(t.x, t.y, t.z)
	local _gid, lo = groundAt(to)
	local ok, why = SpirePortals.mayUse({
		isOwner = isOwner, touring = SpireTour and SpireTour.active(player) or false, inFight = inFight(player),
		guestRank = not isOwner and SpirePortals.guestRank(player:getName(), { house:getAccessList(SUBOWNER_LIST) or "", house:getAccessList(GUEST_LIST) or "" }, skip) or nil,
		limit = SpirePortals.guestLimit(tier), reached = SpirePortals.reached(player), targetFloor = SpirePortals.floorAt(to),
		levelOk = lo == nil or player:getLevel() >= lo,
	})
	if not ok then
		return false, why
	end
	player:getPosition():sendMagicEffect(CONST_ME_TELEPORT)
	player:teleportTo(to)
	to:sendMagicEffect(CONST_ME_TELEPORT)
	return true, nil
end

local cmd = TalkAction("!portal")
function cmd.onSay(player, words, param)
	local p = (param or ""):lower()
	local house = houseHere(player)
	local setN = p:match("^%s*set%s*(%d*)")
	if setN then
		-- you set a portal where you stand (outside); it belongs to the house your account owns
		-- the account's paid house first; "!portal set 1 gold" picks the character's gold house when it owns both
		local held = SpirePaid.held(player:getAccountId())
		local paidHouse = held and SpirePaid.findHouse(held.house)
		local goldHouse = nil
		for _, h in ipairs(Game.getHouses()) do
			if h:getOwnerGuid() == player:getGuid() and not SpireShop.SHOP_HOUSES[h:getName()] then
				goldHouse = h
			end
		end
		local own = (p:find("gold") and goldHouse) or paidHouse or goldHouse
		if not own then
			player:sendCancelMessage("You own no house, so there is no portal to set.")
			return true
		end
		local ok, msg = SpirePortals.set(player, own, tonumber(setN) or 1)
		if ok then
			player:sendTextMessage(MESSAGE_EVENT_ADVANCE, msg)
		else
			player:sendCancelMessage(msg)
		end
		return true
	end
	if not house then
		player:sendCancelMessage("Use the portals from inside the house. To point one here, its owner says !portal set <number>.")
		return true
	end
	local n = tonumber(p:match("^%s*(%d+)"))
	if n then
		local ok, msg = SpirePortals.use(player, house, n)
		if not ok then
			player:sendCancelMessage(msg)
		end
		return true
	end
	local rec, tier = SpirePortals.load(house)
	local floor = SpirePortals.floorAt(house:getExitPosition())
	local lines = SpirePortals.lines(rec, tier, floor, SpirePortals.latestOpening())
	table.insert(lines, "")
	table.insert(lines, "Travel: !portal <number> (or step on its pad). The owner sets one by standing at the spot: !portal set <number>.")
	table.insert(lines, string.format("Guests: the first %s on this house's guest list may use them, to floors they have reached.",
		SpirePortals.guestLimit(tier) == 1 and "name" or SpirePortals.guestLimit(tier) .. " names"))
	player:showTextDialog(2821, house:getName() .. " - portals\n\n" .. table.concat(lines, "\n"))
	return true
end
cmd:separator(" ")
cmd:groupType("normal")
cmd:register()

-- Portal pads: stepping on one travels through that portal
local pad = MoveEvent()
function pad.onStepIn(creature, item, position, fromPosition)
	local player = creature:getPlayer()
	if not player then
		return true
	end
	local tile = Tile(position)
	local house = tile and tile:getHouse()
	if not house then
		-- pads stand on fixed tiles beside the house's own tiles: find the house they belong to
		for hid, info in pairs(HouseInfo or {}) do
			for _, pp in ipairs(info.portals or {}) do
				if pp[1] == position.x and pp[2] == position.y and pp[3] == position.z then
					house = House(hid)
				end
			end
		end
	end
	if not house then
		return true
	end
	local idx = nil
	for i, pp in ipairs(SpirePortals.info(house:getId()).portals or {}) do
		if pp[1] == position.x and pp[2] == position.y and pp[3] == position.z then
			idx = i
		end
	end
	local ok, msg = SpirePortals.use(player, house, idx)
	if not ok then
		player:sendTextMessage(MESSAGE_STATUS, msg)
	end
	return true
end
pad:type("stepin")
pad:aid(SpirePortals.PAD_AID)
pad:register()

-- keep each character's highest floor reached up to date
local reach = CreatureEvent("SpirePortalReach")
function reach.onLogin(player)
	SpirePortals.reached(player)
	return true
end
reach:register()

local reachTick = GlobalEvent("SpirePortalReachTick")
function reachTick.onThink(interval)
	for _, p in ipairs(Game.getPlayers()) do
		SpirePortals.reached(p)
	end
	return true
end
reachTick:interval(60000)
reachTick:register()
