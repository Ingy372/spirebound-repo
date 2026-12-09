-- Real-character checks for the Spire Shop's catalogue and tokens (roadmap SH1), run by
-- `python3 tools/loadtest.py review --only SH1` on a test copy. Like dev_housing.lua: only when the server was started
-- with SPIRE_LOADTEST=1 (the live server never sets it), and only for the loadbotN@localhost test accounts. These
-- commands only set up and read; the purchases, gifts, returns, the trade window, using a token and !dice come from the
-- test client's own game packets through the game's real path. Results are "[LOADTEST] rv sh1..." lines.
--   /sh1 reset             this account's shop store emptied (coins, looks, pieces, credits, gifts), the shop on,
--                          the season number back to 1 (the First Ascent set is season 1's)
--   /sh1 coins <n>         test coins on the account
--   /sh1 guild             this character joins a test guild (seen by the engine from the next login)
--   /sh1 pack <id>         move the unopened token of that item from the Store Inbox to the top of the backpack (a
--                          plain backpack is worn first if there is none); the client then opens the backpack
--   /sh1 offer             a leather helmet worn on the head (the counter-offer in the trade window)
--   /sh1 meet <name>       stand next to that character
--   /sh1 hall              own gold house 30, stand inside it, its Fortune Hall licensed
--   /sh1 age <id> <hours>  the newest held token of that item bought <hours> earlier
--   /sh1 token <id>        how many tokens of that item this character carries, and the first one's state
--   /sh1 state             coins, looks owned, credits, tokens and house pieces carried, the season
--   /sh1 owns <id>         does the account own that look (opened)?
--   /sh1 seasonnext        the season number +1 (as /season end does)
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

local function heldOf(player, id)
	local list = {}
	for _, item in ipairs(SpireShop.heldTokens(player)) do
		if item:getCustomAttribute("sb_entry") == id then
			table.insert(list, item)
		end
	end
	return list
end

local function pieces(player)
	local n = 0
	local inbox = player:getStoreInbox()
	for _, item in ipairs(inbox and inbox:getItems(true) or {}) do
		if item:getCustomAttribute("sb_shop") then
			n = n + 1
		end
	end
	return n
end

local function freeIn(h)
	local exit = h:getExitPosition()
	-- the tile just inside the door
	for _, d in ipairs({ { 0, 1 }, { 0, -1 }, { 1, 0 }, { -1, 0 } }) do
		local door = Tile(Position(exit.x + d[1], exit.y + d[2], exit.z))
		local inner = Tile(Position(exit.x + 2 * d[1], exit.y + 2 * d[2], exit.z))
		if door and door:getHouse() and door:getHouse():getId() == h:getId() and inner and inner:getHouse()
			and inner:getHouse():getId() == h:getId() and not inner:getTopCreature() then
			return inner:getPosition()
		end
	end
	local best
	for _, t in ipairs(h:getTiles() or {}) do
		local p = t:getPosition()
		local its = t:getItems()
		if p.z == exit.z and t:getGround() and (not its or #its == 0) and not t:getTopCreature() then
			if not best or p:getDistance(exit) < best:getDistance(exit) then
				best = p
			end
		end
	end
	return best
end

local sh = TalkAction("/sh1")
function sh.onSay(player, words, param)
	if not isBot(player) then
		return false
	end
	local cmd, rest = param:match("^%s*(%a+)%s*(.*)$")
	local args = {}
	for a in (rest or ""):gmatch("%S+") do
		table.insert(args, a)
	end
	local acc = player:getAccountId()
	local s = SpireShop.accountScope(acc)
	if cmd == "reset" then
		for _, key in ipairs({ "coins", "bought", "deliveredSeason", "credits", "gifts", "tokenSeason" }) do
			s:remove(key)
		end
		for _, e in ipairs(SpireShop.catalog) do
			SpireShop.owned(player):remove(e.id)
		end
		local inbox = player:getStoreInbox()
		for _, item in ipairs(inbox and inbox:getItems(true) or {}) do
			if SpireShop.isShopItem(item) then
				item:remove()
			end
		end
		SpireShop.ENABLED = true
		kv.scoped("spirebound-season"):set("number", 1)
		out("sh1reset", player, { coins = SpireShop.coinsOf(player), season = SpireSeason.current(), on = 1 })
	elseif cmd == "coins" then
		SpireShop.setCoins(player, tonumber(args[1]) or 0)
		out("sh1coins", player, { coins = SpireShop.coinsOf(player) })
	elseif cmd == "guild" then
		local name = "Shop Test Guild " .. acc
		db.query("DELETE FROM `guild_membership` WHERE `player_id` = " .. player:getGuid())
		db.query("DELETE FROM `guilds` WHERE `name` = " .. db.escapeString(name))
		db.query("INSERT INTO `guilds` (`name`, `ownerid`, `creationdata`) VALUES (" .. db.escapeString(name) .. ", "
			.. player:getGuid() .. ", " .. os.time() .. ")")
		local q = db.storeQuery("SELECT `id` FROM `guilds` WHERE `name` = " .. db.escapeString(name))
		local gid = q and Result.getNumber(q, "id")
		if q then
			Result.free(q)
		end
		local r = gid and db.storeQuery("SELECT `id` FROM `guild_ranks` WHERE `guild_id` = " .. gid .. " AND `level` = 3")
		local rank = r and Result.getNumber(r, "id")
		if r then
			Result.free(r)
		end
		if gid and rank then
			db.query("INSERT INTO `guild_membership` (`player_id`, `guild_id`, `rank_id`) VALUES (" .. player:getGuid() .. ", "
				.. gid .. ", " .. rank .. ")")
		end
		out("sh1guild", player, { guild = gid or 0, rank = rank or 0 })
	elseif cmd == "pack" then -- the token to the top of the backpack (container index 0), as dragging it there does
		local bp = player:getSlotItem(CONST_SLOT_BACKPACK)
		if not bp then
			player:addItemEx(Game.createItem(2854, 1), false, CONST_SLOT_BACKPACK, FLAG_NOLIMIT)
			bp = player:getSlotItem(CONST_SLOT_BACKPACK)
		end
		local item = heldOf(player, args[1])[1]
		local moved = item and item:moveTo(bp) or false
		local top = Container(bp:getUniqueId()):getItem(0)
		out("sh1pack", player, { moved = moved and 1 or 0, bp = bp:getId(), top = top and top:getId() or 0,
			token = top and top:getCustomAttribute("sb_token") or 0 })
	elseif cmd == "offer" then
		local old = player:getSlotItem(CONST_SLOT_HEAD)
		if old then
			old:remove()
		end
		local helm = Game.createItem(3355, 1)
		player:addItemEx(helm, false, CONST_SLOT_HEAD, FLAG_NOLIMIT)
		out("sh1offer", player, { head = player:getSlotItem(CONST_SLOT_HEAD) and 1 or 0 })
	elseif cmd == "meet" then
		local other = Player(rest)
		if other then
			local p = other:getPosition()
			for _, d in ipairs({ { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 } }) do
				local q = Position(p.x + d[1], p.y + d[2], p.z)
				local t = Tile(q)
				if t and t:isWalkable(false, true, false, false, false) and not t:getTopCreature() then
					player:teleportTo(q, true)
					break
				end
			end
		end
		local q = player:getPosition()
		out("sh1meet", player, { found = other and 1 or 0, dist = other and q:getDistance(other:getPosition()) or -1 })
	elseif cmd == "hall" then
		local h = House(30)
		for _, other in ipairs(Game.getHouses()) do
			if other:getOwnerGuid() == player:getGuid() and not SpireShop.SHOP_HOUSES[other:getName()] then
				other:setHouseOwner(0)
			end
		end
		h:setHouseOwner(player:getGuid())
		kv.scoped("spirebound-fortune"):set("license_" .. h:getId(), player:getGuid())
		local p = freeIn(h)
		if p then
			player:teleportTo(p, true)
		end
		local t = Tile(player:getPosition())
		out("sh1hall", player, { owner = h:getOwnerGuid() == player:getGuid() and 1 or 0,
			inside = (t and t:getHouse() and t:getHouse():getId() == 30) and 1 or 0 })
	elseif cmd == "age" then
		local list = heldOf(player, args[1])
		local item = list[#list]
		local rec, no = SpireShop.tokenOf(item)
		if rec then
			rec.boughtAt = os.time() - (tonumber(args[2]) or 0) * 3600
			SpireShop.setTokenRecord(no, rec)
		end
		out("sh1age", player, { token = no or 0, hours = args[2] })
	elseif cmd == "token" then
		local list = heldOf(player, args[1])
		local rec, no = SpireShop.tokenOf(list[1])
		out("sh1token", player, { entry = args[1], held = #list, state = rec and rec.state or "none", no = no or 0,
			holder = rec and (rec.holder == acc and "me" or tostring(rec.holder)) or "none", gift = rec and rec.gift and 1 or 0 })
	elseif cmd == "state" then
		local owned, credits = 0, 0
		for _, e in ipairs(SpireShop.catalog) do
			if SpireShop.owned(player):get(e.id) then
				owned = owned + 1
			end
		end
		for _, n in pairs(SpireShop.credits(acc)) do
			credits = credits + n
		end
		local guildBanner = 0
		local g = player:getGuild()
		if g then
			guildBanner = tonumber(kv.scoped("spirebound-guild-shop"):scoped(tostring(g:getId())):get("guild_banner")) or 0
		end
		local respec = player:getItemCount(SpireShop.RESPEC_ITEM)
		out("sh1state", player, { coins = SpireShop.coinsOf(player), owned = owned, credits = credits,
			tokens = #SpireShop.heldTokens(player), pieces = pieces(player), season = SpireSeason.current(),
			banner = guildBanner, respec = respec })
	elseif cmd == "owns" then
		out("sh1owns", player, { entry = args[1], owns = SpireShop.owned(player):get(args[1]) and 1 or 0 })
	elseif cmd == "seasonnext" then
		kv.scoped("spirebound-season"):set("number", SpireSeason.current() + 1)
		out("sh1season", player, { season = SpireSeason.current() })
	end
	return true
end
sh:separator(" ")
sh:groupType("normal")
sh:register()
