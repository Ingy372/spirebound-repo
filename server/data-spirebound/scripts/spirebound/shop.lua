-- !shop: the Spire Shop (lib/spirebound/shop.lua). Closed until launch (SpireShop.ENABLED). Owner command
-- /shopgrant <name>, <coins> for testing.
--   !shop                         the catalogue
--   !shop buy <id>                buy it with your account's Spire Coins
--   !shop gift <id> <name>, <note>  buy a look or a house piece for another account, with a short note
--   !shop tokens                  the unopened tokens you carry, and until when each can be returned
--   !shop return <id>             return an unopened token of that item for its coins (within 72 hours; the payer only)
-- Using a Spire token adds its look to the account for good (every character, every season) and the token is gone.
local function findHouse(name)
	for _, h in ipairs(Game.getHouses()) do
		if h:getName() == name then
			return h
		end
	end
end

function SpireShop.giveStarterSet(player)
	local set = SpireGearData.shop[player:getVocation():getBaseId()]
	if not set then
		return false
	end
	SpireGear.make(player, set.weapon.id)
	SpireGear.make(player, set.armour.id)
	return true
end

-- Into the Store Inbox (the box in the equipment); with no inbox, into the backpack. Returns true when it is there.
local function intoInbox(player, item)
	local inbox = player:getStoreInbox()
	if inbox and inbox:addItemEx(item, INDEX_WHEREEVER, FLAG_NOLIMIT) == RETURNVALUE_NOERROR then
		return true
	end
	return player:addItemEx(item, false, INDEX_WHEREEVER, FLAG_NOLIMIT) == RETURNVALUE_NOERROR
end

local function onlineOf(accountId)
	for _, p in ipairs(Game.getPlayers()) do
		if p:getAccountId() == accountId then
			return p
		end
	end
end

-- A house piece as the shop hands it over: its own name on the placeholder kit, marked as a shop item
local function makePiece(e)
	local item = Game.createItem(e.item, 1)
	if item then
		local article, bare = e.name:match("^(an?) (.+)$")
		item:setAttribute(ITEM_ATTRIBUTE_NAME, bare or e.name)
		if article then
			item:setAttribute(ITEM_ATTRIBUTE_ARTICLE, article)
		end
		item:setCustomAttribute("sb_shop", e.id)
	end
	return item
end

-- A new token for entry e. payer = the account that paid, holder = the account it goes to, price = its coins.
function SpireShop.makeToken(e, payer, holder, price, note, from)
	local store = kv.scoped(SpireShop.TOKEN_STORE)
	local no = (tonumber(store:get("next")) or 0) + 1
	store:set("next", no)
	local item = Game.createItem(SpireShop.TOKEN_ITEM, 1)
	if not item then
		return nil
	end
	SpireShop.setTokenRecord(no, { entry = e.id, payer = payer, holder = holder, price = price, boughtAt = os.time(),
		season = SpireSeason.current(), state = "sealed", gift = from ~= nil })
	item:setAttribute(ITEM_ATTRIBUTE_NAME, "Spire token: " .. e.name)
	local text = "Unopened: use it to add " .. e.name .. " to your account for good. " .. SpireShop.label(e)
		.. " It can be handed to another player or sold for gold, never bet."
	if from then
		text = text .. string.format(" A gift from %s%s.", from, note and (': "' .. note .. '"') or "")
	end
	item:setAttribute(ITEM_ATTRIBUTE_DESCRIPTION, text)
	item:setCustomAttribute("sb_token", no)
	item:setCustomAttribute("sb_entry", e.id)
	return item, no
end

-- Hand one bought thing to `to` (a player online on the receiving account). payer/holder = account ids.
-- Returns a short line of what arrived.
local function deliver(to, e, payer, holder, price, note, from)
	local kind = e.kind == "seasonal" and e.as or e.kind
	if e.kind == "seasonal" and e.as == "bundle" then
		local shares = SpireShop.bundleShares(e)
		for _, id in ipairs(e.bundle) do
			deliver(to, SpireShop.get(id), payer, holder, shares[id], note, from)
		end
		return
	end
	if SpireShop.isLook(e) then
		local token = SpireShop.makeToken(e, payer, holder, price, note, from)
		if token then
			intoInbox(to, token)
		end
	elseif SpireShop.isPiece(e) then
		local item = makePiece(e)
		if item then
			intoInbox(to, item)
		end
		SpireShop.noteBought(to, e.id, holder) -- review S-1: it comes back next season
	elseif kind == "set" then
		for _, p in ipairs(e.pieces) do
			local pe = SpireShop.get(p.id)
			for _ = 1, p.count do
				local item = makePiece(pe)
				if item then
					intoInbox(to, item)
				end
				SpireShop.noteBought(to, pe.id, holder)
			end
		end
	elseif kind == "gear" then
		SpireShop.giveStarterSet(to)
	elseif kind == "respec" then
		SpireGive.reward(to, e.item, 1) -- never onto the floor
	end
end

-- Buy (or trade up to) a paid house for the player's account. Returns ok, why. Also used by the tests.
function SpireShop.buyHouse(player, e)
	local h = findHouse(e.house)
	if not h then
		return false, "That house is not on this map."
	end
	local acc = player:getAccountId()
	local floor = e.floor or 1
	local onSale, notYet = SpirePaid.onSale(floor, Floors.isOpen(floor) and Floors.get(floor).openedAt or nil, os.time())
	if not onSale then -- HB9: a new floor's paid houses go on sale 24 hours after it opens
		return false, notYet
	end
	local held = SpirePaid.held(acc)
	local coins = SpireShop.coinsOf(player)
	local ok, why, cost, how = SpirePaid.buyCheck({ taken = h:getOwnerGuid() ~= 0 or SpirePaid.record(e.house) ~= nil,
		price = e.price, grade = e.grade, held = held, deed = SpirePaid.accountKv(acc):get("deed"), coins = coins,
		floor = floor, moveFree = SpirePaid.accountKv(acc):get("movedFor") ~= (floor .. ":" .. SpireSeason.current()) })
	if not ok then
		return false, why
	end
	SpireShop.setCoins(player, coins - cost)
	SpirePaid.grant(player, h, e, cost, how)
	SpireSave.now("shop house purchase")
	logger.info("[Spirebound] shop: {} took {} ({}) for {}", player:getName(), e.id, how, cost)
	local said = ({ new = "You bought ", tradeup = "You traded up to ", deed = "Your deed buys you ", move = "Your estate moves, free this once, to " })[how]
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, said .. e.house .. (cost > 0 and (" for " .. cost .. " " .. SpireShop.CURRENCY) or "")
		.. ". It belongs to your account: every character on it can live there. Say !house inside to see what it can do.")
	return true
end

-- Pure-ish checks on what the account already has. Returns ok, why.
local function accountAllows(player, e)
	local acc = player:getAccountId()
	if (e.id == "staff_livery" or e.id:match("^staff_outfit_")) and SpireShop.hasCredit(acc, e.id) then
		return false, "Your account already has " .. e.name .. (SpireWords.isMany(e.name) and ": they are kept for good." or ": it is kept for good.")
	end
	local used = SpireShop.accountScope(acc):get("used") or {}
	if e.limit and (SpireShop.credits(acc)[e.id] or 0) + (tonumber(used[e.id]) or 0) >= e.limit then
		return false, string.format("An account can have at most %d of those.", e.limit)
	end
	if e.kind == "guild" and not player:getGuild() then
		return false, "Guild things are bought by a member for the guild: join a guild first."
	end
	return true
end

-- Buy e for the player's own account. Returns ok, why. The talk command and the tests both use it.
function SpireShop.buy(player, e)
	if e and e.kind == "house" then
		-- paid houses (DESIGN.md 7.3): one per account, trade up for the difference, a deed buys one of its grade
		return SpireShop.buyHouse(player, e)
	end
	local coins = SpireShop.coinsOf(player)
	local ok, why = SpireShop.canBuy(coins, e, SpireSeason.current())
	if ok then
		ok, why = accountAllows(player, e)
	end
	if not ok then
		return false, why
	end
	local acc = player:getAccountId()
	SpireShop.setCoins(player, coins - e.price)
	if SpireShop.CREDIT_KINDS[e.kind] then
		SpireShop.addCredit(acc, e.id)
		if e.kind == "guild" then
			local g = kv.scoped("spirebound-guild-shop"):scoped(tostring(player:getGuild():getId()))
			g:set(e.id, (tonumber(g:get(e.id)) or 0) + 1)
			if e.id == "guild_emblems" then -- SH6: the guild's next emblem pack opens
				SpireBanners.openPack(player:getGuild():getId())
			end
		end
	else
		deliver(player, e, acc, acc, e.price)
	end
	SpireSave.now("shop purchase") -- R8: a bought item is never lost to a crash
	logger.info("[Spirebound] shop: {} bought {} for {}", player:getName(), e.id, e.price)
	local where = (SpireShop.isLook(e) or SpireShop.isPiece(e) or e.kind == "set" or e.kind == "seasonal")
		and ((SpireWords.isMany(e.name) and " They are" or " It is") .. " in your Store Inbox (the box in your equipment).") or ""
	if SpireShop.CREDIT_KINDS[e.kind] then
		where = " It is kept on your account until you use it."
	end
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "You bought " .. e.name .. "." .. where)
	return true
end

-- The account id of a character by name, and its exact name; nil if there is none
local function accountOfName(name)
	local q = db.storeQuery("SELECT `account_id`, `name` FROM `players` WHERE `name` = " .. db.escapeString(name))
	if not q then
		return nil
	end
	local acc, exact = Result.getNumber(q, "account_id"), Result.getString(q, "name")
	Result.free(q)
	return acc, exact
end

-- Gifts waiting for an account with no character online: delivered at its next login
local function pendingGifts(accountId)
	return SpireShop.accountScope(accountId):get("gifts") or {}
end

local function handGift(to, g)
	local e = SpireShop.get(g.id)
	if not e then
		return
	end
	deliver(to, e, g.payer, to:getAccountId(), g.price, g.note, g.from)
	to:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format("A gift from %s: %s, in your Store Inbox.%s", g.from, e.name,
		g.note and (' "' .. g.note .. '"') or ""))
end

-- Buy e for the account of character `name`. Returns ok, why.
function SpireShop.gift(player, e, name, note)
	if not e or not SpireShop.GIFT_KINDS[e.kind] then
		return false, "Only looks and house pieces can be bought as gifts."
	end
	local acc, exact = accountOfName(name or "")
	if not acc then
		return false, "There is no character called " .. tostring(name) .. "."
	end
	if acc == player:getAccountId() then
		return false, "That character is on your own account: buy it with !shop buy."
	end
	local coins = SpireShop.coinsOf(player)
	local ok, why = SpireShop.canBuy(coins, e, SpireSeason.current())
	if not ok then
		return false, why
	end
	note = SpireShop.cleanNote(note)
	SpireShop.setCoins(player, coins - e.price)
	local g = { id = e.id, payer = player:getAccountId(), price = e.price, note = note, from = player:getName(), at = os.time() }
	local to = onlineOf(acc)
	if to then
		handGift(to, g)
	else
		local list = pendingGifts(acc)
		table.insert(list, g)
		SpireShop.accountScope(acc):set("gifts", list)
	end
	SpireSave.now("shop gift")
	logger.info("[Spirebound] shop: {} gave {} to {} for {}", player:getName(), e.id, exact, e.price)
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format("You bought %s as a gift for %s.%s", e.name, exact,
		to and "" or (SpireWords.isMany(e.name) and " They wait for them at their next login." or " It waits for them at their next login.")))
	return true
end

-- Every Spire token the player carries: worn, in the backpack (and bags in it) and in the Store Inbox
function SpireShop.heldTokens(player)
	local out = {}
	local function look(item)
		if not item then
			return
		end
		if item:getId() == SpireShop.TOKEN_ITEM and item:getCustomAttribute("sb_token") then
			table.insert(out, item)
		end
		if item:isContainer() then
			for _, inner in ipairs(Container(item:getUniqueId()):getItems(true) or {}) do
				if inner:getId() == SpireShop.TOKEN_ITEM and inner:getCustomAttribute("sb_token") then
					table.insert(out, inner)
				end
			end
		end
	end
	for slot = CONST_SLOT_FIRST, CONST_SLOT_AMMO do -- (the Store Inbox is a slot too: read once, below)
		look(player:getSlotItem(slot))
	end
	local inbox = player:getStoreInbox()
	for _, item in ipairs(inbox and inbox:getItems(true) or {}) do
		if item:getId() == SpireShop.TOKEN_ITEM and item:getCustomAttribute("sb_token") then
			table.insert(out, item)
		end
	end
	return out
end

-- Return an unopened token of entry id for its coins. Returns ok, why.
function SpireShop.returnToken(player, id)
	local acc, now = player:getAccountId(), os.time()
	local why = "You carry no unopened token of that."
	for _, item in ipairs(SpireShop.heldTokens(player)) do
		local rec, no = SpireShop.tokenOf(item)
		if item:getCustomAttribute("sb_entry") == id then
			local ok, w = SpireShop.returnCheck(rec, acc, now)
			if ok then
				rec.state, rec.returnedAt = "returned", now
				SpireShop.setTokenRecord(no, rec)
				item:remove()
				SpireShop.setCoins(player, SpireShop.coinsOf(player) + rec.price)
				SpireSave.now("shop return")
				logger.info("[Spirebound] shop: {} returned token {} ({}) for {}", player:getName(), no, id, rec.price)
				player:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format("Returned: %d %s are back on your account.", rec.price, SpireShop.CURRENCY))
				return true
			end
			why = w
		end
	end
	return false, why
end

-- Open a token: the look joins the account for good. Returns ok, why.
function SpireShop.openToken(player, item)
	local rec, no = SpireShop.tokenOf(item)
	local ok, why = SpireShop.openCheck(rec)
	if not ok then
		return false, why
	end
	local e = SpireShop.get(rec.entry)
	if not e then
		return false, "This token's look is no longer sold; ask a gamemaster."
	end
	local acc = player:getAccountId()
	rec.state, rec.openedBy, rec.openedAt, rec.holder = "opened", acc, os.time(), acc
	SpireShop.setTokenRecord(no, rec)
	item:remove(1)
	SpireShop.owned(player):set(e.id, os.time())
	SpireShop.wearOwned(player, e)
	SpireSave.now("shop token opened")
	logger.info("[Spirebound] shop: {} opened token {} ({})", player:getName(), no, e.id)
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, e.name .. (SpireWords.isMany(e.name) and " are" or " is") .. " now your account's for good: every character on it, every season."
		.. (e.placeholder and " (Its art is still being made: it appears the day it is ready.)" or ""))
	player:getPosition():sendMagicEffect(CONST_ME_MAGIC_BLUE)
	return true
end

-- Give the character a look its account owns, where the look exists in the game yet (art installed by SH5)
function SpireShop.wearOwned(player, e)
	local as = e.kind == "seasonal" and e.as or e.kind
	if as == "outfit" and e.lookType then
		player:addOutfitAddon(e.lookType, 3)
		if e.lookTypeFemale then
			player:addOutfitAddon(e.lookTypeFemale, 3)
		end
	elseif as == "mount" and e.mountId then
		player:addMount(e.mountId)
	end
end

local tokenUse = Action()
function tokenUse.onUse(player, item, fromPosition, target, toPosition, isHotkey)
	if not item:getCustomAttribute("sb_token") then
		return false
	end
	local ok, why = SpireShop.openToken(player, item)
	if not ok then
		player:sendCancelMessage(why)
	end
	return true
end
tokenUse:id(SpireShop.TOKEN_ITEM)
tokenUse:register()

-- A token handed over in the trade window now belongs to the account that took it (it is redelivered there if a season
-- wipe takes it unopened)
local function noteHolder(item, accountId)
	if not item then
		return
	end
	local list = { item }
	if item:isContainer() then
		for _, inner in ipairs(Container(item:getUniqueId()):getItems(true) or {}) do
			table.insert(list, inner)
		end
	end
	for _, it in ipairs(list) do
		local rec, no = SpireShop.tokenOf(it)
		if rec and rec.state == "sealed" then
			rec.holder = accountId
			SpireShop.setTokenRecord(no, rec)
		end
	end
end

local trade = EventCallback("SpireShopTokenTrade")
function trade.playerOnTradeAccept(player, target, item, targetItem)
	noteHolder(item, target:getAccountId())
	noteHolder(targetItem, player:getAccountId())
	return true
end
trade:register()

-- At login: gifts that waited, looks the account owns, and (review S-1) after a new season the house pieces and any
-- unopened tokens a wipe took. Also used by the tests.
function SpireShop.onLogin(player)
	local acc, season = player:getAccountId(), SpireSeason.current()
	local gifts = pendingGifts(acc)
	if #gifts > 0 then
		SpireShop.accountScope(acc):set("gifts", {})
		for _, g in ipairs(gifts) do
			handGift(player, g)
		end
	end
	local owned = SpireShop.owned(player)
	for _, e in ipairs(SpireShop.catalog) do
		if SpireShop.isLook(e) and owned:get(e.id) then
			SpireShop.wearOwned(player, e)
		end
	end
	-- tokens this character carries are not lost: they belong to this account and to this season
	for _, item in ipairs(SpireShop.heldTokens(player)) do
		local rec, no = SpireShop.tokenOf(item)
		if rec and rec.state == "sealed" and (rec.holder ~= acc or rec.season ~= season) then
			rec.holder, rec.season = acc, season
			SpireShop.setTokenRecord(no, rec)
		end
	end
	local bought, deliveredSeason = SpireShop.bought(player)
	local names = {}
	local back = SpireShop.toRedeliver(bought, deliveredSeason, season)
	for _, r in ipairs(back) do
		for _ = 1, r.count do
			local it = makePiece(r.entry)
			if it then
				intoInbox(player, it)
			end
		end
		table.insert(names, r.count .. "x " .. r.entry.name)
	end
	if #back > 0 then
		SpireShop.markDelivered(player)
	end
	-- unopened tokens of an earlier season held by this account: a new token in their place (the old number is dead)
	if (SpireShop.accountScope(acc):get("tokenSeason") or 0) < season then
		local store = kv.scoped(SpireShop.TOKEN_STORE)
		for no = 1, tonumber(store:get("next")) or 0 do
			local rec = store:get("t" .. no)
			local e = rec and SpireShop.get(rec.entry)
			if e and rec.state == "sealed" and rec.holder == acc and (rec.season or 0) < season then
				rec.state = "replaced"
				store:set("t" .. no, rec)
				local token, newNo = SpireShop.makeToken(e, rec.payer, acc, rec.price)
				if token then
					local fresh = SpireShop.tokenRecord(newNo)
					fresh.boughtAt = rec.boughtAt -- the return window still runs from the purchase
					SpireShop.setTokenRecord(newNo, fresh)
					intoInbox(player, token)
					table.insert(names, "a Spire token: " .. e.name)
				end
			end
		end
		SpireShop.accountScope(acc):set("tokenSeason", season)
	end
	if #names > 0 then
		logger.info("[Spirebound] shop: {} got last season's items back ({})", player:getName(), table.concat(names, ", "))
		addEvent(function(pid)
			local p = Player(pid)
			if p then
				p:sendTextMessage(MESSAGE_EVENT_ADVANCE, "A new season: the shop items your account owns are back in your Store Inbox ("
					.. table.concat(names, ", ") .. ").")
			end
		end, 3000, player:getId())
	end
end

local login = CreatureEvent("SpireShopLogin")
function login.onLogin(player)
	-- always, even while the shop is closed: what an account bought is never lost
	SpireShop.onLogin(player)
	return true
end
login:register()

local function catalogueText(player)
	local lines = { SpireShop.CURRENCY .. ": " .. SpireShop.coinsOf(player),
		"Say !shop buy <name> to buy, !shop gift <name> <character>, <note> to give.", "Looks arrive as unopened tokens: use one to keep the look for good, or hand it over.", "" }
	local heads = { outfit = "Outfits", mount = "Mounts", tack = "Tack", wings = "Wings", aura = "Auras", trail = "Trails",
		effect = "Effects", namelook = "Name and identity", fishing = "Fishing", furniture = "House pieces",
		decoration = "House pieces", set = "Room sets", staff = "House staff", house = "Houses", service = "Services",
		gear = "Services", respec = "Services", memorial = "Death Game memorials", guild = "Guilds",
		seasonal = "This season only", supporter = "Supporter rewards (given, never sold)" }
	local last
	for _, e in ipairs(SpireShop.catalog) do
		local head = heads[e.kind]
		if head ~= last then
			table.insert(lines, "")
			table.insert(lines, "-- " .. head .. " --")
			last = head
		end
		table.insert(lines, SpireShop.line(e))
	end
	return table.concat(lines, "\n")
end

local cmd = TalkAction("!shop")
function cmd.onSay(player, words, param)
	if not SpireShop.ENABLED then
		player:sendTextMessage(MESSAGE_STATUS, "The shop opens when Spirebound launches. It sells cosmetics and house decorations only: never power.")
		return false
	end
	local verb, rest = param:match("^%s*(%a+)%s*(.-)%s*$")
	verb = verb and verb:lower()
	if verb == "buy" then
		local ok, why = SpireShop.buy(player, SpireShop.get(rest:lower()))
		if not ok then
			player:sendCancelMessage(why)
		end
		return false
	elseif verb == "gift" then
		local id, name, note = rest:match("^(%S+)%s+([^,]+),?%s*(.*)$")
		local ok, why = SpireShop.gift(player, SpireShop.get(id and id:lower()), name and name:match("^%s*(.-)%s*$"), note)
		if not ok then
			player:sendCancelMessage(why or "Say: !shop gift <name> <character>, <a short note>")
		end
		return false
	elseif verb == "return" then
		local ok, why = SpireShop.returnToken(player, rest:lower())
		if not ok then
			player:sendCancelMessage(why)
		end
		return false
	elseif verb == "tokens" then
		local lines, acc, now = { "Your unopened Spire tokens:" }, player:getAccountId(), os.time()
		for _, item in ipairs(SpireShop.heldTokens(player)) do
			local rec = SpireShop.tokenOf(item)
			local e = rec and SpireShop.get(rec.entry)
			if e then
				local left = SpireShop.RETURN_SECONDS - (now - rec.boughtAt)
				table.insert(lines, string.format("%s - %s%s", e.id, e.name, (SpireShop.returnCheck(rec, acc, now))
					and string.format(" (returnable for %s)", SpireWords.count(math.ceil(left / 3600), "more hour", "more hours")) or ""))
			end
		end
		player:showTextDialog(SpireShop.TOKEN_ITEM, table.concat(lines, "\n"))
		return false
	end
	player:showTextDialog(2821, catalogueText(player))
	return false
end
cmd:separator(" ")
cmd:groupType("normal")
cmd:register()

local grant = TalkAction("/shopgrant")
function grant.onSay(player, words, param)
	local name, n = param:match("^(.-)%s*,%s*(%d+)$")
	local target = name and Player(name)
	if not target then
		player:sendCancelMessage("/shopgrant <online player>, <coins>")
		return false
	end
	SpireShop.setCoins(target, SpireShop.coinsOf(target) + tonumber(n))
	player:sendTextMessage(MESSAGE_ADMINISTRATOR, "Gave " .. n .. " " .. SpireShop.CURRENCY .. " to " .. target:getName() .. ".")
	return false
end
grant:separator(" ")
grant:groupType("god")
grant:register()

-- GM testing while the shop is closed: /givegear <online player>, shop|respec
local give = TalkAction("/givegear")
function give.onSay(player, words, param)
	local name, what = param:match("^(.-)%s*,%s*(%a+)$")
	local target = name and Player(name)
	if not target or (what ~= "shop" and what ~= "respec") then
		player:sendCancelMessage("/givegear <online player>, shop|respec")
		return false
	end
	if what == "shop" then
		SpireShop.giveStarterSet(target)
	else
		target:addItem(SpireShop.RESPEC_ITEM, 1)
	end
	player:sendTextMessage(MESSAGE_ADMINISTRATOR, "Gave " .. what .. " gear to " .. target:getName() .. ".")
	return false
end
give:separator(" ")
give:groupType("god")
give:register()

-- Using the Mastery Respec Scroll
local scroll = Action()
function scroll.onUse(player, item, fromPosition, target, toPosition, isHotkey)
	local ok, msg = SpireStyle.respec(player, os.time())
	player:sendTextMessage(ok and MESSAGE_EVENT_ADVANCE or MESSAGE_STATUS, msg)
	if ok then
		item:remove(1)
		player:getPosition():sendMagicEffect(CONST_ME_MAGIC_BLUE)
	end
	return true
end
scroll:id(SpireShop.RESPEC_ITEM)
scroll:register()
