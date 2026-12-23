-- Paid houses in the game (rules: lib/spirebound/paid_houses.lua; DESIGN.md 7.3).
--   !house             what the house you stand in can do (its tier's features), and your account's paid house
--   !house refund      within 72 hours of buying, once per account per season: hand the paid house back for its coins
-- At login: a character whose account owns a paid house gets it back after a season wipe, and every other character
-- of the account is put on the house's subowner list (one paid house per account, shared). A daily sweep frees the
-- houses of accounts quiet for 60 days (the account keeps a deed for the same grade). Signs: the manor's gate names
-- its owner, the Manor Lane plaque lists the estates' owners.

local function findHouse(name)
	for _, h in ipairs(Game.getHouses()) do
		if h:getName() == name then
			return h
		end
	end
end
SpirePaid.findHouse = findHouse

local function nameOf(guid)
	local p = Player(guid)
	if p then
		return p:getName()
	end
	local q = db.storeQuery("SELECT `name` FROM `players` WHERE `id` = " .. guid)
	local name = q and Result.getString(q, "name") or nil
	if q then
		Result.free(q)
	end
	return name
end
SpirePaid.nameOf = nameOf

local function accountCharacters(accountId)
	local out = {}
	local q = db.storeQuery("SELECT `name` FROM `players` WHERE `account_id` = " .. accountId)
	if q then
		repeat
			table.insert(out, Result.getString(q, "name"))
		until not Result.next(q)
		Result.free(q)
	end
	return out
end
SpirePaid.accountCharacters = accountCharacters

-- Does this player own this house: the engine's owner, or (a paid house) any character of the owning account?
function SpirePaid.isOwner(player, house)
	if not house then
		return false
	end
	if house:getOwnerGuid() ~= 0 and house:getOwnerGuid() == player:getGuid() then
		return true
	end
	local rec = SpireShop.SHOP_HOUSES[house:getName()] and SpirePaid.record(house:getName())
	return rec ~= nil and rec.account == player:getAccountId()
end

-- The account's characters other than the engine owner become subowners (keeps any subowners the owner added)
function SpirePaid.syncSubowners(house, accountId)
	local owner = (nameOf(house:getOwnerGuid()) or ""):lower()
	local have = house:getAccessList(SUBOWNER_LIST) or ""
	local lines, seen = {}, {}
	for line in have:gmatch("[^\n]+") do
		seen[line:lower()] = true
		table.insert(lines, line)
	end
	for _, n in ipairs(accountCharacters(accountId)) do
		if n:lower() ~= owner and not seen[n:lower()] then
			table.insert(lines, n)
		end
	end
	house:setAccessList(SUBOWNER_LIST, table.concat(lines, "\n"))
end

function SpirePaid.held(accountId)
	local name = SpirePaid.accountKv(accountId):get("house")
	local rec = name and SpirePaid.record(name)
	if rec and rec.account == accountId then
		return { house = name, price = rec.listPrice or rec.price, grade = rec.grade, floor = SpireShop.HOUSE_FLOOR[name] or 1 }
	end
	return nil
end

-- Give a shop house to the player's account. entry = the catalog entry, paid = coins taken, how = buyCheck's
function SpirePaid.grant(player, house, entry, paid, how)
	local acc = player:getAccountId()
	local old = SpirePaid.held(acc)
	if old and (how == "tradeup" or how == "move") then
		SpirePaid.release(old.house, how == "move" and "moved to a new floor" or "traded up")
	end
	if how == "move" then -- HB9: the free same-price move is used for this floor's opening
		SpirePaid.accountKv(acc):set("movedFor", (entry.floor or 1) .. ":" .. SpireSeason.current())
	end
	SpirePaid.registry():set(house:getName(), { account = acc, price = paid, listPrice = entry.price, grade = entry.grade,
		boughtAt = os.time(), season = SpireSeason.current(), refundable = how ~= "deed" and how ~= "move" })
	local a = SpirePaid.accountKv(acc)
	a:set("house", house:getName())
	if how == "deed" then
		a:remove("deed")
	end
	house:setHouseOwner(player:getGuid())
	SpirePaid.syncSubowners(house, acc)
	if house:getName() == SpireManor.HOUSE and SpireGuest then -- Floor 1's manor: its guest houses come with it, kept
		for n = 1, #SpireGuest.HOUSES do
			local rec = SpireGuest.get(n)
			rec.mode, rec.rent = "keep", nil
			SpireGuest.set(n, rec)
			SpireGuest.applyKeep(n)
		end
	end
	SpirePaid.refreshSigns()
	logger.info("[Spirebound] paid house: {} (account {}) took {} ({}, {} coins)", player:getName(), acc, house:getName(), how, paid)
end

-- Hand a paid house back: it goes on sale again (its !tour opens), the account no longer holds it
function SpirePaid.release(houseName, why)
	local rec = SpirePaid.record(houseName)
	SpirePaid.registry():remove(houseName)
	if rec then
		local a = SpirePaid.accountKv(rec.account)
		if a:get("house") == houseName then
			a:remove("house")
		end
	end
	local h = findHouse(houseName)
	if h then
		h:setAccessList(SUBOWNER_LIST, "")
		h:setAccessList(GUEST_LIST, "")
		h:setHouseOwner(0)
		if h:getName() == SpireManor.HOUSE and SpireGuest then -- kept guest houses go with the manor; a tenant stays to the end of the let
			for n = 1, #SpireGuest.HOUSES do
				if SpireGuest.get(n).mode == "keep" then
					SpireGuest.applyKeep(n)
				end
			end
		end
	end
	kv.scoped(SpirePortals.STORE):remove(tostring(h and h:getId() or 0))
	if h and SpireFixtureItems then -- the next owner finds the fixed furniture bare
		SpireFixtureItems.clear(h:getId())
	end
	SpirePaid.refreshSigns()
	logger.info("[Spirebound] paid house: {} back on sale ({})", houseName, why or "")
end

-- Signs: the manor's gate sign and the estates' plaque (HB8)
local function setSign(point, text)
	local p = WorldPoints[point]
	local t = p and Tile(p)
	if not t then
		return false
	end
	for _, it in ipairs(t:getItems() or {}) do
		if it:hasAttribute(ITEM_ATTRIBUTE_TEXT) then
			it:setAttribute(ITEM_ATTRIBUTE_TEXT, text)
			return true
		end
	end
	return false
end

function SpirePaid.refreshSigns()
	local byFloor = {}
	for _, e in ipairs(SpireShop.catalog) do
		if e.kind == "house" and e.grade ~= "manor" then
			local h = findHouse(e.house)
			local owner = h and h:getOwnerGuid() ~= 0 and nameOf(h:getOwnerGuid()) or nil
			local f = e.floor or 1
			byFloor[f] = byFloor[f] or {}
			table.insert(byFloor[f], { house = e.house, owner = owner })
		end
	end
	for f, rows in pairs(byFloor) do -- Floor 1: the Manor Lane plaque; Floor 2 on: estates_plaque_<n>
		setSign(f == 1 and SpirePaid.PLAQUE_POINT or ("estates_plaque_" .. f), SpirePaid.plaqueText(rows, SpirePaid.TOWNS[f]))
	end
	local m = findHouse("Spire Manor")
	local keeper = m and m:getOwnerGuid() ~= 0 and nameOf(m:getOwnerGuid()) or nil
	setSign("manor_gate_sign", keeper and ("Spire Manor. The home of " .. keeper .. ", Keeper of Spire Manor.")
		or "Spire Manor. For sale in the Spire Shop (!shop). Say !tour at the door to look inside.")
	for _, e in ipairs(SpireShop.catalog) do -- the other floors' manors: their own gate signs
		local h = e.kind == "house" and e.grade == "manor" and e.house ~= SpireManor.HOUSE and findHouse(e.house)
		if h then
			local k = h:getOwnerGuid() ~= 0 and nameOf(h:getOwnerGuid()) or nil
			setSign("manor_gate_sign_" .. h:getId(), k and (e.house .. ". The home of " .. k .. ", Keeper of Spire Manor.")
				or (e.house .. ", Floor " .. (e.floor or 1) .. "'s Spire Manor. For sale in the Spire Shop (!shop). Say !tour at the door to look inside."))
		end
	end
	return byFloor[1] or {}
end

-- HB9: each new floor's manor and estates go on sale 24 hours after the floor opens; two broadcasts per floor (the
-- hour when it opens, then "on sale now"), each once. Checked every minute.
function SpirePaid.saleTick(now)
	local said = {}
	for f = 2, Floors.LAUNCH_FLOORS do
		local has = false
		for _, e in ipairs(SpireShop.catalog) do
			if e.kind == "house" and (e.floor or 1) == f then
				has = true
				break
			end
		end
		local openedAt = Floors.isOpen(f) and Floors.get(f).openedAt or nil
		if has and openedAt then
			local store = kv.scoped(SpirePaid.SALE_STORE)
			local text, rec = SpirePaid.saleNews(f, openedAt, now, store:get("floor-" .. f))
			if text then
				store:set("floor-" .. f, rec)
				Game.broadcastMessage(text, MESSAGE_EVENT_ADVANCE)
				logger.info("[Spirebound] paid houses: {}", text)
				table.insert(said, text)
			end
		end
	end
	return said
end

local saleTick = GlobalEvent("SpirePaidSale")
function saleTick.onThink(interval)
	SpirePaid.saleTick(os.time())
	return true
end
saleTick:interval(60 * 1000)
saleTick:register()

-- Login: restore after a season wipe, and share with the account's characters
local login = CreatureEvent("SpirePaidLogin")
function login.onLogin(player)
	local acc = player:getAccountId()
	local name = SpirePaid.accountKv(acc):get("house")
	local rec = name and SpirePaid.record(name)
	local h = rec and findHouse(name)
	if h and rec.account == acc then
		if SpirePaid.needsRestore(rec, acc, h:getOwnerGuid()) then
			h:setHouseOwner(player:getGuid())
			rec.season, rec.refundable = SpireSeason.current(), false -- kept from last season: nothing to refund
			SpirePaid.registry():set(name, rec)
			SpirePaid.refreshSigns()
			addEvent(function(pid)
				local p = Player(pid)
				if p then
					p:sendTextMessage(MESSAGE_EVENT_ADVANCE, "A new season: " .. name .. " is still yours. What was inside went with the old world; your shop furniture is in your Store Inbox.")
				end
			end, 3000, player:getId())
		end
		SpirePaid.syncSubowners(h, acc)
	end
	return true
end
login:register()

-- Quiet owners: every day (and a minute after start-up)
function SpirePaid.sweepQuiet(now)
	local freed = {}
	for _, e in ipairs(SpireShop.catalog) do
		local rec = e.kind == "house" and SpirePaid.record(e.house)
		if rec then
			local q = db.storeQuery("SELECT MAX(`lastlogin`) AS `last` FROM `players` WHERE `account_id` = " .. rec.account)
			local last = q and Result.getNumber(q, "last") or 0
			if q then
				Result.free(q)
			end
			-- a season wipe deletes characters: then the account's own last-seen time counts
			local seen = SpirePaid.accountKv(rec.account):get("lastSeen") or 0
			if SpirePaid.quiet(math.max(last, seen, rec.boughtAt or 0), now) then
				SpirePaid.accountKv(rec.account):set("deed", rec.grade)
				SpirePaid.release(e.house, "quiet for 60 days")
				table.insert(freed, e.house)
			end
		end
	end
	return freed
end

local seen = CreatureEvent("SpirePaidSeen")
function seen.onLogin(player)
	SpirePaid.accountKv(player:getAccountId()):set("lastSeen", os.time())
	return true
end
seen:register()

local sweep = GlobalEvent("SpirePaidSweep")
function sweep.onThink(interval)
	SpirePaid.sweepQuiet(os.time())
	SpirePaid.refreshSigns()
	return true
end
sweep:interval(6 * 3600 * 1000)
sweep:register()

local startup = GlobalEvent("SpirePaidStartup")
function startup.onStartup()
	addEvent(function()
		SpirePaid.refreshSigns()
	end, 5000)
	return true
end
startup:register()

-- !house / !house refund
local cmd = TalkAction("!house")
function cmd.onSay(player, words, param)
	local p = (param or ""):lower()
	local acc = player:getAccountId()
	if p:match("^%s*refund") then
		local held = SpirePaid.held(acc)
		local rec = held and SpirePaid.record(held.house)
		local a = SpirePaid.accountKv(acc)
		local ok, why = SpirePaid.refundCheck(rec, os.time(), a:get("refundSeason"), SpireSeason.current())
		if not ok then
			player:sendCancelMessage(why)
			return true
		end
		SpireShop.setCoins(player, SpireShop.coinsOf(player) + rec.price)
		a:set("refundSeason", SpireSeason.current())
		SpirePaid.release(held.house, "refunded")
		SpireSave.now("house refund")
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format("You handed %s back. %d %s are back on your account.", held.house, rec.price, SpireShop.CURRENCY))
		return true
	end
	local tile = Tile(player:getPosition())
	local house = tile and tile:getHouse()
	local lines = {}
	if house then
		for _, l in ipairs(SpireHouseTier.lines(house)) do
			table.insert(lines, l)
		end
		table.insert(lines, "")
	end
	local held = SpirePaid.held(acc)
	if held then
		local rec = SpirePaid.record(held.house)
		table.insert(lines, "Your account's paid house: " .. held.house .. ".")
		if rec and rec.refundable and os.time() - rec.boughtAt <= SpirePaid.REFUND_SECONDS then
			table.insert(lines, string.format("You can hand it back for %d %s with !house refund for %s (once a season).",
				rec.price, SpireShop.CURRENCY, SpireWords.count(math.ceil((SpirePaid.REFUND_SECONDS - (os.time() - rec.boughtAt)) / 3600), "more hour", "more hours")))
		end
		table.insert(lines, "Trade up to a dearer one in the Spire Shop: you pay only the difference.")
	end
	local deed = SpirePaid.accountKv(acc):get("deed")
	if deed then
		table.insert(lines, "Your account holds a deed for a free " .. deed:gsub("_", " ") .. ": buy one in the Spire Shop for no coins.")
	end
	if #lines == 0 then
		table.insert(lines, "Stand inside a house to see what it can do. Gold houses: !buyhouse at the door. Estates and Spire Manor: the Spire Shop (!shop).")
	end
	player:showTextDialog(2821, table.concat(lines, "\n"))
	return true
end
cmd:separator(" ")
cmd:groupType("normal")
cmd:register()
