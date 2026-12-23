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
--   /sh1 hall              own gold house 30, stand inside it, its Fortune Hall licensed (and the hall switched on)
--   /sh1 age <id> <hours>  the newest held token of that item bought <hours> earlier
--   /sh1 token <id>        how many tokens of that item this character carries, and the first one's state
--   /sh1 state             coins, looks owned, credits, tokens and house pieces carried, the season
--   /sh1 owns <id>         does the account own that look (opened)?
--   /sh1 seasonnext        the season number +1 (as /season end does)
-- SH3 (services and house staff):
--   /sh1 look              sex, outfit and face; /sh1 extras: extra slots and chests (and chests in the depot)
--   /sh1 movepair <file>   own a free gold house with an equal free one beside it (a rope inside); the talk packet
--                          "!service move <the other>" into the file (the client sends it)
--   /sh1 house <hid>       owner and ropes inside; /sh1 inside: stand in your gold house
--   /sh1 staff             staff records and NPCs in your house, the Bard's outfit, the livery
--   /sh1 kitchen <file>    a fire and two white flower beds in your house, a dish learnt and its ingredients; the
--                          NPC-channel talk naming the dish into the file
--   /sh1 dish | flowers | bank | gold <n> | refusals | book | guildname | temple | invite <name>
-- SH6: /sh1 memorial | retire | banner | purchase <coins>
-- SH2: /sh1 win <file> <json> | worn | townedge <file>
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


local function talkHex(text, channel)
	local body = string.char(0x96, channel or 1, #text % 256, math.floor(#text / 256)) .. text
	return (body:gsub(".", function(c) return string.format("%02x", c:byte()) end))
end

local function writeFile(file, text)
	local f = io.open(file, "w")
	if f then
		f:write(text)
		f:close()
	end
end

local function myGoldHouse(player)
	for _, h in ipairs(Game.getHouses()) do
		if h:getOwnerGuid() == player:getGuid() and not SpireShop.SHOP_HOUSES[h:getName()] then
			return h
		end
	end
end

local function freeTilesOf(h, n)
	local out, exit = {}, h:getExitPosition()
	for _, t in ipairs(SpireServices.houseTiles(h)) do
		local its = t:getItems()
		if t:getGround() and (not its or #its == 0) and not t:getTopCreature() then
			table.insert(out, t:getPosition())
		end
	end
	table.sort(out, function(a, b) return a:getDistance(exit) < b:getDistance(exit) end)
	return out
end

local function countIn(h, id)
	local n = 0
	for _, t in ipairs(h and SpireServices.houseTiles(h) or {}) do
		for _, it in ipairs(t:getItems() or {}) do
			if it:getId() == id then
				n = n + 1
			end
		end
	end
	return n
end

local RENAMED = "Odessa Thorne" -- the name the SH3 test's character takes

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
		-- tokens earlier test runs left sealed on this account would come back at a season change: closed here
		local ts = kv.scoped(SpireShop.TOKEN_STORE)
		for no = 1, tonumber(ts:get("next")) or 0 do
			local rec = ts:get("t" .. no)
			if rec and rec.state == "sealed" and rec.holder == acc then
				rec.state = "returned"
				ts:set("t" .. no, rec)
			end
		end
		kv.scoped("spirebound-season"):set("number", 1)
		-- SH3: services and staff of earlier runs
		s:remove("used")
		db.query("DELETE FROM `players` WHERE `name` = " .. db.escapeString(RENAMED) .. " AND `id` <> " .. player:getGuid())
		db.query("DELETE FROM `spirebound_name_holds` WHERE `account_id` = " .. acc)
		db.query("DELETE FROM `spirebound_account_extras` WHERE `account_id` = " .. acc)
		for _, h in ipairs(Game.getHouses()) do
			if h:getOwnerGuid() == player:getGuid() and not SpireShop.SHOP_HOUSES[h:getName()] then
				SpireStaff.despawnHouse(h:getId())
				SpireStaff.setRecord(h:getId(), {})
				h:setHouseOwner(0)
			end
		end
		SpireStaff.refused[player:getName()] = 0
		player:kv():scoped(SpireShop.TRYON.STORE):remove("outfit_gilded_duelist")
		player:kv():scoped(SpireShop.TRYON.STORE):remove("mount_emberstag")
		-- SH6
		kv.scoped("spirebound-memorial"):remove(player:getName())
		kv.scoped(SpireMemorials.STORE):remove(player:getName())
		s:remove("lifetime")
		s:remove("months")
		SpireSeason.accountKv(acc):set("titles", {})
		player:kv():scoped("spirebound-titles"):remove("Patron")
		player:kv():scoped("spirebound-titles"):remove("Supporter")
		out("sh1reset", player, { coins = SpireShop.coinsOf(player), season = SpireSeason.current(), on = 1 })
	elseif cmd == "coins" then
		SpireShop.setCoins(player, tonumber(args[1]) or 0)
		out("sh1coins", player, { coins = SpireShop.coinsOf(player) })
	elseif cmd == "guild" then
		local name = "Shop Test Guild " .. acc
		db.query("DELETE FROM `guild_membership` WHERE `player_id` = " .. player:getGuid())
		db.query("DELETE FROM `guilds` WHERE `name` = " .. db.escapeString(name) .. " OR `ownerid` = " .. player:getGuid())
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
			-- the nearest free tile, inside the same house when the other stands in one
			local p = other:getPosition()
			local ot = Tile(p)
			local oh = ot and ot:getHouse()
			local best
			for r = 1, 8 do
				for dx = -r, r do
					for dy = -r, r do
						local q = Position(p.x + dx, p.y + dy, p.z)
						local t = Tile(q)
						if not best and math.max(math.abs(dx), math.abs(dy)) == r and t and t:isWalkable(false, true, false, false, false)
							and not t:getTopCreature() and (not oh or (t:getHouse() and t:getHouse():getId() == oh:getId())) then
							best = q
						end
					end
				end
			end
			if best then
				player:teleportTo(best, true)
			end
		end
		local q = player:getPosition()
		out("sh1meet", player, { found = other and 1 or 0, dist = other and q:getDistance(other:getPosition()) or -1 })
	elseif cmd == "hall" then
		local h = House(30)
		SpireHouses.FORTUNE_HALL_ENABLED = true -- test servers only (closed in Season 1, FB7): its own refusals are tried here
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
	elseif cmd == "look" then
		local o = player:getOutfit()
		out("sh1look", player, { sex = player:getSex(), look = o.lookType,
			face = player:kv():scoped("spirebound-class-outfit"):get("face") or 0 })
	elseif cmd == "extras" then
		local x = SpireServices.extras(acc)
		local depot, n = SpireServices.depotOf(player), 0
		for _, it in ipairs(depot and depot:getItems(true) or {}) do
			if it:getCustomAttribute("sb_chest") then
				n = n + 1
			end
		end
		out("sh1extras", player, { slots = x.slots, chests = x.chests, indepot = n, limit = SpireServices.characterLimit(x.slots) })
	elseif cmd == "movepair" then
		local a, b
		for _, h in ipairs(Game.getHouses()) do
			if not a and h:getOwnerGuid() == 0 and SpirePortals.tierOf(h:getId()) == "house" and not SpireShop.SHOP_HOUSES[h:getName()]
				and SpireHouses.floorOfTown(h:getTown():getId()) == 1 and #freeTilesOf(h) >= 15 then
				for _, g in ipairs(Game.getHouses()) do
					if not b and g:getId() ~= h:getId() and g:getOwnerGuid() == 0 and #freeTilesOf(g) >= 15 and SpireServices.moveCheck({
						fromTier = "house", toTier = SpirePortals.tierOf(g:getId()), fromFloor = 1,
						toFloor = SpireHouses.floorOfTown(g:getTown():getId()), fromPrice = SpireHouses.housePrice(h),
						toPrice = SpireHouses.housePrice(g), toOwned = SpirePaid.record(g:getName()) ~= nil,
						toPaid = SpireShop.SHOP_HOUSES[g:getName()] ~= nil }) then
						a, b = h, g
					end
				end
			end
		end
		if a then
			kv.scoped("spiretest-sh3"):set("pair_" .. acc, { a:getId(), b:getId() })
			a:setHouseOwner(player:getGuid())
			local spot = freeTilesOf(a)[1]
			Tile(spot):addItemEx(Game.createItem(3003, 1))
			writeFile(args[1], talkHex("!service move " .. b:getName()))
		end
		out("sh1movepair", player, { a = a and a:getId() or 0, b = b and b:getId() or 0 })
	elseif cmd == "house" then
		local pair = kv.scoped("spiretest-sh3"):get("pair_" .. acc) or {}
		local hid = args[1] == "a" and pair[1] or args[1] == "b" and pair[2] or tonumber(args[1]) or 0
		local h = House(hid)
		out("sh1house", player, { id = hid, mine = h and h:getOwnerGuid() == player:getGuid() and 1 or 0,
			owner = h and h:getOwnerGuid() ~= 0 and 1 or 0, ropes = countIn(h, 3003) })
	elseif cmd == "inside" then -- the most open spot of your gold house (room around you for four staff and a stove)
		local h = myGoldHouse(player)
		local free, spot, best = {}, nil, -1
		for _, q in ipairs(h and freeTilesOf(h) or {}) do
			free[q.x .. ":" .. q.y .. ":" .. q.z] = true
		end
		for _, q in ipairs(h and freeTilesOf(h) or {}) do
			local n = 0
			for dx = -2, 2 do
				for dy = -2, 2 do
					if free[(q.x + dx) .. ":" .. (q.y + dy) .. ":" .. q.z] then
						n = n + 1
					end
				end
			end
			if n > best then
				spot, best = q, n
			end
		end
		if spot then
			player:teleportTo(spot, true)
		end
		local t = Tile(player:getPosition())
		out("sh1inside", player, { house = t and t:getHouse() and t:getHouse():getId() or 0 })
	elseif cmd == "staff" then
		local h = myGoldHouse(player)
		local recs = h and SpireStaff.record(h:getId()) or {}
		local n, live = 0, 0
		for kind in pairs(recs) do
			n = n + 1
			if SpireStaff.npcOf(h:getId(), kind) then
				live = live + 1
			end
		end
		local bard = h and SpireStaff.npcOf(h:getId(), "bard")
		out("sh1staff", player, { records = n, live = live, bardoutfit = recs.bard and recs.bard.outfit and 1 or 0,
			livery = recs.cook and recs.cook.livery and 1 or 0, bardlook = bard and bard:getOutfit().lookType or 0,
			credits = SpireShop.credits(acc).staff_cook or 0 })
	elseif cmd == "kitchen" then
		local h = myGoldHouse(player)
		local p = player:getPosition()
		local fire
		for _, d in ipairs({ { -1, -1 }, { 1, -1 }, { -1, 1 }, { 1, 1 }, { 0, -1 }, { -1, 0 }, { 1, 0 }, { 0, 1 } }) do
			local q = Position(p.x + d[1], p.y + d[2], p.z)
			local t = Tile(q)
			if not fire and t and t:getHouse() and not t:getTopCreature() and #(t:getItems() or {}) == 0 then
				t:addItemEx(Game.createItem(SpireCooking.C.fires[1], 1))
				fire = q
			end
		end
		local beds = 0
		for _, q in ipairs(h and freeTilesOf(h) or {}) do
			if beds < 2 and q:getDistance(p) > 2 then
				Tile(q):addItemEx(Game.createItem(SpireStaff.FLOWERS.white, 1))
				beds = beds + 1
			end
		end
		local dish
		for _, d in ipairs(SpireCooking.C.dishes) do
			if (not dish or d.level < dish.level) then
				dish = d
			end
		end
		SpireCooking.learn(player, dish)
		for _, i in ipairs(dish.recipe) do
			player:addItem(i, 1)
		end
		writeFile(args[1], talkHex(dish.name, 12))
		local held = 0
		for _, i in ipairs(dish.recipe) do
			held = held + player:getItemCount(i)
		end
		out("sh1kitchen", player, { fire = fire and 1 or 0, beds = beds, dish = dish.id, have = player:getItemCount(dish.item),
			ingredients = held })
	elseif cmd == "dish" then
		local dish
		for _, d in ipairs(SpireCooking.C.dishes) do
			if (not dish or d.level < dish.level) then
				dish = d
			end
		end
		local held = 0
		for _, i in ipairs(dish.recipe) do
			held = held + player:getItemCount(i)
		end
		out("sh1dish", player, { have = player:getItemCount(dish.item), ingredients = held, recipe = #dish.recipe })
	elseif cmd == "flowers" then
		local h = myGoldHouse(player)
		out("sh1flowers", player, { white = countIn(h, SpireStaff.FLOWERS.white), red = countIn(h, SpireStaff.FLOWERS.red) })
	elseif cmd == "gold" then
		player:removeMoney(player:getMoney())
		player:setBankBalance(tonumber(args[1]) or 0)
		out("sh1gold", player, { bank = player:getBankBalance() })
	elseif cmd == "bank" then
		out("sh1bank", player, { bank = player:getBankBalance(), money = player:getMoney() })
	elseif cmd == "refusals" then
		out("sh1refusals", player, { n = SpireStaff.refused[player:getName()] or 0 })
	elseif cmd == "book" then
		local h = Tile(player:getPosition()) and Tile(player:getPosition()):getHouse()
		local names = {}
		for _, e in ipairs(h and SpireStaff.book(h:getId()) or {}) do
			table.insert(names, e.name)
		end
		out("sh1book", player, { n = #names, names = #names > 0 and table.concat(names, ",") or "none" })
	elseif cmd == "guildname" then
		local g = player:getGuild()
		local q = g and db.storeQuery("SELECT `name` FROM `guilds` WHERE `id` = " .. g:getId())
		local name = q and Result.getString(q, "name") or "none"
		if q then
			Result.free(q)
		end
		out("sh1guildname", player, { name = name })
	elseif cmd == "temple" then -- out of the hunting ground the test character starts on, so it can log out
		player:teleportTo(player:getTown():getTemplePosition(), true)
		player:removeCondition(CONDITION_INFIGHT)
		out("sh1temple", player, { pz = Tile(player:getPosition()):hasFlag(TILESTATE_PROTECTIONZONE) and 1 or 0 })
	elseif cmd == "faceto" then -- turn toward a staff member of the house you stand in (only the NPC you face answers hi)
		local here = Tile(player:getPosition())
		local h = here and here:getHouse()
		local npc = h and SpireStaff.npcOf(h:getId(), args[1])
		if npc then
			local q = npc:getPosition()
			local p = player:getPosition()
			if math.abs(q.x - p.x) + math.abs(q.y - p.y) ~= 1 then -- step to a free tile straight beside it
				for _, d in ipairs({ { 0, 1 }, { 0, -1 }, { 1, 0 }, { -1, 0 } }) do
					local s = Position(q.x + d[1], q.y + d[2], q.z)
					local st = Tile(s)
					if math.abs(q.x - p.x) + math.abs(q.y - p.y) ~= 1 and st and st:isWalkable(false, true, false, false, false)
						and not st:getTopCreature() then
						player:teleportTo(s, true)
						p = player:getPosition()
					end
				end
			end
			local dx, dy = q.x - p.x, q.y - p.y
			local dir = math.abs(dx) >= math.abs(dy) and (dx > 0 and DIRECTION_EAST or DIRECTION_WEST)
				or (dy > 0 and DIRECTION_SOUTH or DIRECTION_NORTH)
			player:setDirection(dir)
		end
		out("sh1faceto", player, { kind = args[1], found = npc and 1 or 0, dist = npc and player:getPosition():getDistance(npc:getPosition()) or -1 })
	elseif cmd == "invite" then -- put a character on your gold house's guest list (as the house guest list spell does)
		local h = myGoldHouse(player)
		if h then
			h:setAccessList(GUEST_LIST, rest)
		end
		out("sh1invite", player, { house = h and h:getId() or 0 })
	elseif cmd == "memorial" then -- SH6: this character's line on the Memorial (fallen with /sh1 retire)
		local lines = SpireBoards.memorialLines(SpireBoards.memorial())
		local mine = "none"
		for _, l in ipairs(lines) do
			if l:find(player:getName(), 1, true) then
				mine = l
			end
		end
		out("sh1memorial", player, { stone = mine:find("black marble", 1, true) and 1 or 0, epitaph = mine:find("Climbed higher", 1, true) and 1 or 0,
			candles = mine:find("candles", 1, true) and 1 or 0, statue = mine:find("statue", 1, true) and 1 or 0,
			credits = SpireShop.credits(acc).memorial_epitaph or 0 })
	elseif cmd == "retire" then -- write this character on the Memorial as a fallen Death Game climber
		kv.scoped("spirebound-memorial"):set(player:getName(), { level = player:getLevel(), vocation = player:getVocation():getName(),
			cause = "a test", time = os.time() })
		out("sh1retire", player, { ok = 1 })
	elseif cmd == "banner" then
		local g = player:getGuild()
		local b = g and SpireBanners.store(g:getId()):get("banner")
		out("sh1banner", player, { emblem = b and b.emblem or "none", field = b and b.field or "none",
			packs = g and SpireBanners.store(g:getId()):get("packs") or 0 })
	elseif cmd == "purchase" then -- a coin pack bought (what the payment system will call: SpireShop.creditPurchase)
		local given, lifetime, loyal = SpireShop.creditPurchase(acc, tonumber(args[1]) or 0)
		local titles = SpireSeason.accountKv(acc):get("titles") or {}
		out("sh1purchase", player, { given = #given, lifetime = lifetime, loyal = loyal or "none",
			patron = titles.Patron and 1 or 0, mine = player:kv():scoped("spirebound-titles"):get("Patron") and 1 or 0,
			mantle = SpireShop.owned(player):get("supporter_mantle") and 1 or 0 })
	elseif cmd == "win" then -- SH2: the extended-opcode packet a client's shop window sends, into a file (the client sends it)
		local file, json = rest:match("^(%S+)%s+(.+)$")
		local body = string.char(0x32, 210, #json % 256, math.floor(#json / 256)) .. json
		writeFile(file, (body:gsub(".", function(c) return string.format("%02x", c:byte()) end)))
		out("sh1win", player, { bytes = #body })
	elseif cmd == "worn" then -- SH2: what the character looks like now, and whether a try-on is running
		local o = player:getOutfit()
		local rec = SpireShopWindow.tryingOn(player)
		out("sh1worn", player, { look = o.lookType, mount = o.lookMount or 0, trying = rec and rec.id or "none",
			cond = player:getCondition(CONDITION_OUTFIT, CONDITIONID_COMBAT, SpireShop.TRYON.SUBID) and 1 or 0,
			zone = SpirePvP.zoneAt(player:getPosition()), speed = player:getSpeed(), coins = SpireShop.coinsOf(player),
			tokens = #SpireShop.heldTokens(player) })
	elseif cmd == "townedge" then -- SH2: stand in town one step from its edge; the step out into the file
		local p = player:getPosition()
		local best, dirl
		for r = 1, 60 do
			for dx = -r, r do
				for dy = -r, r do
					if not best and math.max(math.abs(dx), math.abs(dy)) == r then
						local q = Position(p.x + dx, p.y + dy, p.z)
						local tq = Tile(q)
						if tq and SpirePvP.zoneAt(q) == "town" and tq:isWalkable(false, true, false, false, false) and not tq:getTopCreature() then
							for _, d in ipairs({ { 0, -1, "n" }, { 1, 0, "e" }, { 0, 1, "s" }, { -1, 0, "w" } }) do
								local o2 = Position(q.x + d[1], q.y + d[2], q.z)
								local to = Tile(o2)
								if not best and SpirePvP.zoneAt(o2) ~= "town" and to and to:isWalkable(false, true, false, false, false)
									and not to:getTopCreature() and not to:getHouse() then
									best, dirl = q, d[3]
								end
							end
						end
					end
				end
			end
		end
		if best then
			player:teleportTo(best, true)
			writeFile(args[1], dirl .. dirl)
		end
		out("sh1townedge", player, { found = best and 1 or 0, dir = dirl or "none", zone = SpirePvP.zoneAt(player:getPosition()) })
	elseif cmd == "seasonnext" then
		kv.scoped("spirebound-season"):set("number", SpireSeason.current() + 1)
		out("sh1season", player, { season = SpireSeason.current() })
	end
	return true
end
sh:separator(" ")
sh:groupType("normal")
sh:register()
