-- Spire Manor's guest houses in the game (rules: lib/spirebound/guest_houses.lua; housing design section 9).
--   !manor let <1|2> <weekly gold>   the manor's owner: let a guest house (listed on the town board)
--   !manor keep <1|2>                the manor's owner: keep it (with a tenant: 7 days' notice first)
--   !rent                            at a guest house's door: rent it (the first week is paid at once)
-- Every hour: rent falls due weekly (15% destroyed, the rest to the owner's bank), 7 days' grace, notices run out.
-- A kept guest house belongs to the manor's owner and carries the manor's guest list.

local function store()
	return kv.scoped(SpireGuest.STORE)
end

function SpireGuest.get(n)
	return SpireGuest.normalise(store():get(tostring(n)), SpireSeason.current())
end

function SpireGuest.set(n, rec)
	store():set(tostring(n), rec)
end

function SpireGuest.house(n)
	return House(SpireGuest.HOUSES[n])
end

local function manor()
	return SpireManor.house and SpireManor.house()
end

-- the owner's bank: online, or straight in the database
local function credit(guid, amount)
	local p = Player(guid)
	if p then
		p:setBankBalance(p:getBankBalance() + amount)
	else
		db.query("UPDATE `players` SET `balance` = `balance` + " .. amount .. " WHERE `id` = " .. guid)
	end
end

local function take(guid, amount)
	local p = Player(guid)
	if p then
		return p:removeMoneyBank(amount)
	end
	local q = db.storeQuery("SELECT `balance` FROM `players` WHERE `id` = " .. guid)
	local bal = q and Result.getNumber(q, "balance") or 0
	if q then
		Result.free(q)
	end
	if bal < amount then
		return false
	end
	db.query("UPDATE `players` SET `balance` = `balance` - " .. amount .. " WHERE `id` = " .. guid)
	return true
end

-- Put a guest house in its kept state: owned by the manor's owner, with the manor's guest list
function SpireGuest.applyKeep(n)
	local h, m = SpireGuest.house(n), manor()
	if not h or not m then
		return
	end
	local owner = m:getOwnerGuid()
	if h:getOwnerGuid() ~= owner then
		h:setHouseOwner(owner)
	end
	if owner ~= 0 then
		h:setAccessList(GUEST_LIST, m:getAccessList(GUEST_LIST) or "")
		h:setAccessList(SUBOWNER_LIST, m:getAccessList(SUBOWNER_LIST) or "")
	end
end

function SpireGuest.evict(n, why)
	local rec = SpireGuest.get(n)
	local h = SpireGuest.house(n)
	local tenant = rec.tenant
	rec.tenant, rec.nextDue, rec.graceUntil, rec.noticeEnds = nil, nil, nil, nil
	if rec.backToKeep then
		rec.mode, rec.backToKeep = "keep", nil
	end
	SpireGuest.set(n, rec)
	if h then
		h:setAccessList(GUEST_LIST, "")
		h:setHouseOwner(0)
	end
	if rec.mode == "keep" then
		SpireGuest.applyKeep(n)
	end
	local p = tenant and Player(tenant)
	if p then
		p:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Your tenancy of Manor Guest House " .. n .. " has ended (" .. why .. ").")
	end
	logger.info("[Spirebound] guest house {}: tenant {} out ({})", n, tostring(tenant), why)
end

-- One payment of rent. Returns ok.
function SpireGuest.collect(n)
	local rec, m = SpireGuest.get(n), manor()
	if not rec.tenant or not m then
		return false
	end
	if not take(rec.tenant, rec.rent) then
		return false
	end
	local burned, owed = SpireGuest.split(rec.rent)
	if m:getOwnerGuid() ~= 0 then
		credit(m:getOwnerGuid(), owed)
	end
	rec.nextDue = (rec.nextDue or os.time()) + SpireGuest.WEEK
	rec.graceUntil = nil
	SpireGuest.set(n, rec)
	logger.info("[Spirebound] guest house {}: rent {} paid, {} destroyed, {} to the manor's owner", n, rec.rent, burned, owed)
	return true
end

function SpireGuest.think(now)
	for n = 1, #SpireGuest.HOUSES do
		local rec = SpireGuest.get(n)
		local what = SpireGuest.tick(rec, now)
		if what == "notice_over" then
			rec.backToKeep = true
			SpireGuest.set(n, rec)
			SpireGuest.evict(n, "the owner's notice ran out")
		elseif what == "evict" then
			SpireGuest.evict(n, "rent unpaid after 7 days' grace")
		elseif what == "due" and not SpireGuest.collect(n) then
			if not rec.graceUntil then
				rec.graceUntil = rec.nextDue + SpireGuest.GRACE
				SpireGuest.set(n, rec)
			end
		elseif rec.mode == "keep" then
			SpireGuest.applyKeep(n)
		end
	end
end

local tick = GlobalEvent("SpireGuestHouses")
function tick.onThink(interval)
	SpireGuest.think(os.time())
	return true
end
tick:interval(3600 * 1000)
tick:register()

local startup = GlobalEvent("SpireGuestHousesStartup")
function startup.onStartup()
	addEvent(function()
		SpireGuest.think(os.time())
	end, 6000)
	return true
end
startup:register()

-- !manor let / keep (scripts/spirebound/manor.lua sends these words here)
function SpireGuest.command(player, p)
	local n = tonumber(p:match("^%s*%a+%s+(%d)"))
	local m = manor()
	local isOwner = m ~= nil and SpirePaid.isOwner(player, m)
	if not n or not SpireGuest.HOUSES[n] then
		return false, "Say !manor let <1|2> <weekly gold>, or !manor keep <1|2>."
	end
	local rec = SpireGuest.get(n)
	local h = SpireGuest.house(n)
	if p:match("^%s*let") then
		local rent = tonumber(p:match("^%s*let%s+%d%s+(%d+)"))
		local floor = SpirePortals.floorAt(h:getExitPosition())
		local ok, why = SpireGuest.letCheck(rec, rent, floor, isOwner)
		if not ok then
			return false, why
		end
		rec.mode, rec.rent, rec.backToKeep = "let", rent, nil
		SpireGuest.set(n, rec)
		h:setAccessList(GUEST_LIST, "")
		h:setAccessList(SUBOWNER_LIST, "")
		h:setHouseOwner(0)
		return true, string.format("Manor Guest House %d is to let for %d gold a week. It is on the town board; a tenant says !rent at its door. (15%% of each payment is destroyed, the rest comes to your bank.)", n, rent)
	end
	if not isOwner then
		return false, "Only Spire Manor's owner can do that."
	end
	if rec.tenant then
		rec.noticeEnds = os.time() + SpireGuest.NOTICE
		SpireGuest.set(n, rec)
		return true, "Your tenant has 7 days' notice. Manor Guest House " .. n .. " comes back to you then."
	end
	rec.mode = "keep"
	SpireGuest.set(n, rec)
	SpireGuest.applyKeep(n)
	return true, "Manor Guest House " .. n .. " is yours again: part of the manor, open to the manor's guests."
end

local function guestHouseAtDoor(pos)
	for n, hid in ipairs(SpireGuest.HOUSES) do
		local h = House(hid)
		local e = h and h:getExitPosition()
		if e and e.z == pos.z and pos:getDistance(e) <= SpireGuest.DOOR_REACH then
			return n, h
		end
	end
end

function SpireGuest.rent(player)
	local n, h = guestHouseAtDoor(player:getPosition())
	if not n then
		return false, "Stand at the door of one of Spire Manor's guest houses."
	end
	local rec, m = SpireGuest.get(n), manor()
	local hasGold = false
	for _, other in ipairs(Game.getHouses()) do
		if other:getOwnerGuid() == player:getGuid() and not SpireShop.SHOP_HOUSES[other:getName()] then
			hasGold = true
		end
	end
	local ok, why = SpireGuest.rentCheck({ mode = rec.mode, tenant = rec.tenant, hasGoldHouse = hasGold,
		isManorAccount = m ~= nil and SpirePaid.isOwner(player, m), bank = player:getBankBalance() + player:getMoney(), rent = rec.rent or 0 })
	if not ok then
		return false, why
	end
	if not player:removeMoneyBank(rec.rent) then
		return false, "The first week's rent is " .. rec.rent .. " gold."
	end
	local burned, owed = SpireGuest.split(rec.rent)
	if m and m:getOwnerGuid() ~= 0 then
		credit(m:getOwnerGuid(), owed)
	end
	rec.tenant, rec.nextDue = player:getGuid(), os.time() + SpireGuest.WEEK
	SpireGuest.set(n, rec)
	h:setHouseOwner(player:getGuid())
	logger.info("[Spirebound] guest house {}: {} rents it for {} a week ({} destroyed, {} to the owner)", n, player:getName(), rec.rent, burned, owed)
	return true, string.format("You rent Manor Guest House %d for %d gold a week, paid from your bank. It counts as your gold house; its portal works like a gold house's (!portal). Spire Manor itself stays its owner's.", n, rec.rent)
end

local rent = TalkAction("!rent")
function rent.onSay(player, words, param)
	local ok, msg = SpireGuest.rent(player)
	if ok then
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, msg)
	else
		player:sendCancelMessage(msg)
	end
	return true
end
rent:groupType("normal")
rent:register()

-- the town board lists the guest houses to let
function SpireGuest.lets()
	local out = {}
	for n = 1, #SpireGuest.HOUSES do
		local rec = SpireGuest.get(n)
		if rec.mode == "let" and not rec.tenant then
			table.insert(out, { n = n, rent = rec.rent })
		end
	end
	return out
end
