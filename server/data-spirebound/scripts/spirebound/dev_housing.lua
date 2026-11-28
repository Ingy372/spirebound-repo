-- Real-character checks for the housing ladder (roadmap HB2-HB8), run by `python3 tools/loadtest.py review --only HS` on
-- a test copy. Like dev_step0.lua: only when the server was started with SPIRE_LOADTEST=1, and only for the
-- loadbotN@localhost test accounts. Each command sets up or reads one thing; the actions themselves (!shop buy,
-- !portal set, stepping on a pad, !manor recall, !summon, !tour, !house refund, !buyhouse) come from the bot's own
-- game packets. Results are "[LOADTEST] rv hs..." lines that tools/loadtest.py reads.
--   /hs reset                     free every paid house this account holds, clear its refund/deed, coins 0, bank 0
--   /hs coins <n> | gold <n>      Spire Coins on the account / gold in the bank
--   /hs shop on|off               switch the Spire Shop on for the test (it is off until launch)
--   /hs owngold <hid>             own gold house <hid> (portals unset)
--   /hs jump x y z | jumppt <point> [dx dy]
--   /hs inside <hid>              stand inside house <hid> (its tour spot or first free tile)
--   /hs nextto <hid> <n>          stand just north of portal pad n of house <hid> (walking south steps on it)
--   /hs door <hid>                stand at the house's door (outside)
--   /hs facedoor <hid>            stand at the door and face the house (for !buyhouse)
--   /hs portal <hid>              log the house's portal record and the bank
--   /hs where                     position, house, touring
--   /hs house <hid>               owner, registry, coins, bank of house <hid>
--   /hs other <hid>               house <hid> belongs to another character (Climber), portal 1 set at the temple,
--                                 this character the third name on its guest list
--   /hs guestrank <hid> <n>       move this character to place n on house <hid>'s guest list
--   /hs tourend                   end this character's tour time now
--   /hs lock clear|show           the per-character boss lock (Floor 1)
--   /hs drop <hid>                a rope on a free tile of house <hid> (a non-shop item), saved
--   /hs tile <hid>                is that rope still there?
--   /hs seasonnext                the season number +1 (as /season end does)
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

local ROPE = 3003

local function house(hid)
	return House(tonumber(hid))
end

local function freeTile(h)
	local info = SpirePortals.info(h:getId())
	if info.tour then
		local t = Tile(Position(info.tour[1], info.tour[2], info.tour[3]))
		if t and t:isWalkable(false, false, false, false, true) and not t:getTopCreature() then
			return t:getPosition()
		end
	end
	local exit = h:getExitPosition()
	local best = nil
	for _, t in ipairs(h:getTiles() or {}) do
		local p = t:getPosition()
		if p.z == exit.z and t:isWalkable(false, false, false, false, true) and #t:getItems() == 0 then
			if not best or p:getDistance(exit) < best:getDistance(exit) then
				best = p
			end
		end
	end
	return best
end

local hs = TalkAction("/hs")
function hs.onSay(player, words, param)
	if not isBot(player) then
		return false
	end
	local cmd, rest = param:match("^%s*(%a+)%s*(.*)$")
	local args = {}
	for a in (rest or ""):gmatch("%S+") do
		table.insert(args, a)
	end
	local acc = player:getAccountId()
	if cmd == "reset" then
		local held = SpirePaid.held(acc)
		if held then
			SpirePaid.release(held.house, "test reset")
		end
		for _, e in ipairs(SpireShop.catalog) do
			local rec = e.kind == "house" and SpirePaid.record(e.house)
			if rec and rec.account == acc then
				SpirePaid.release(e.house, "test reset")
			end
		end
		local a = SpirePaid.accountKv(acc)
		a:remove("refundSeason")
		a:remove("deed")
		a:remove("house")
		SpireShop.setCoins(player, 0)
		player:setBankBalance(0)
		player:kv():scoped("spirebound-bosslock"):remove("1")
		out("hsreset", player, { ok = 1 })
	elseif cmd == "coins" then
		SpireShop.setCoins(player, tonumber(args[1]) or 0)
		out("hscoins", player, { coins = SpireShop.coinsOf(player) })
	elseif cmd == "gold" then
		player:setBankBalance(tonumber(args[1]) or 0)
		out("hsgold", player, { bank = player:getBankBalance() })
	elseif cmd == "shop" then
		SpireShop.ENABLED = args[1] == "on"
		out("hsshop", player, { on = SpireShop.ENABLED and 1 or 0 })
	elseif cmd == "owngold" then
		local h = house(args[1])
		for _, other in ipairs(Game.getHouses()) do
			if other:getOwnerGuid() == player:getGuid() and not SpireShop.SHOP_HOUSES[other:getName()] then
				other:setHouseOwner(0)
			end
		end
		h:setHouseOwner(player:getGuid())
		kv.scoped(SpirePortals.STORE):remove(tostring(h:getId()))
		out("hsowngold", player, { owner = h:getOwnerGuid() == player:getGuid() and 1 or 0, tier = SpirePortals.tierOf(h:getId()) })
	elseif cmd == "jump" then
		player:teleportTo(Position(tonumber(args[1]), tonumber(args[2]), tonumber(args[3])), true)
		local p = player:getPosition()
		out("hsjump", player, { x = p.x, y = p.y, z = p.z })
	elseif cmd == "jumppt" then
		local pt = WorldPoints[args[1]]
		player:teleportTo(Position(pt.x + (tonumber(args[2]) or 0), pt.y + (tonumber(args[3]) or 0), pt.z), true)
		local p = player:getPosition()
		out("hsjump", player, { x = p.x, y = p.y, z = p.z })
	elseif cmd == "inside" then
		local p = freeTile(house(args[1]))
		player:teleportTo(p, true)
		out("hsinside", player, { x = p.x, y = p.y, z = p.z })
	elseif cmd == "nextto" then
		local h = house(args[1])
		local pad = (SpirePortals.info(h:getId()).portals or {})[tonumber(args[2])]
		local p = Position(pad[1], pad[2] - 1, pad[3])
		player:teleportTo(p, true)
		player:setDirection(DIRECTION_SOUTH)
		local q = player:getPosition()
		out("hsnextto", player, { x = q.x, y = q.y, z = q.z, px = pad[1], py = pad[2] })
	elseif cmd == "door" or cmd == "facedoor" then
		local e = house(args[1]):getExitPosition()
		player:teleportTo(e, true)
		if cmd == "facedoor" then
			for _, d in ipairs({ DIRECTION_NORTH, DIRECTION_EAST, DIRECTION_SOUTH, DIRECTION_WEST }) do
				local q = Position(e.x, e.y, e.z)
				q:getNextPosition(d)
				local t = Tile(q)
				if t and t:getHouse() and t:getHouse():getId() == tonumber(args[1]) then
					player:setDirection(d)
				end
			end
		end
		out("hsdoor", player, { x = e.x, y = e.y, z = e.z })
	elseif cmd == "portal" then
		local h = house(args[1])
		local rec, tier = SpirePortals.load(h)
		local set, free, paid = 0, 0, 0
		for _, _t in pairs(rec.t) do
			set = set + 1
		end
		for _, n in pairs(rec.free) do
			free = free + n
		end
		for _, n in pairs(rec.paid) do
			paid = paid + n
		end
		local t1 = rec.t["1"] or {}
		out("hsportal", player, { tier = tier, set = set, free = free, paid = paid, bank = player:getBankBalance(), t1x = t1.x or 0, t1y = t1.y or 0,
			count = SpirePortals.count(tier, 1) })
	elseif cmd == "where" then
		local p = player:getPosition()
		local t = Tile(p)
		local h = t and t:getHouse()
		out("hswhere", player, { x = p.x, y = p.y, z = p.z, house = h and h:getId() or 0, touring = SpireTour.active(player) and 1 or 0 })
	elseif cmd == "house" then
		local h = house(args[1])
		local rec = SpirePaid.record(h:getName())
		out("hshouse", player, { owner = h:getOwnerGuid() == player:getGuid() and 1 or (h:getOwnerGuid() == 0 and 0 or 2),
			mine = rec and rec.account == acc and 1 or 0, coins = SpireShop.coinsOf(player), bank = player:getBankBalance(),
			refundable = rec and rec.refundable and 1 or 0, season = SpireSeason.current() })
	elseif cmd == "other" then
		local h = house(args[1])
		local q = db.storeQuery("SELECT `id` FROM `players` WHERE `name` = 'Climber'")
		local guid = q and Result.getNumber(q, "id") or 0
		if q then
			Result.free(q)
		end
		h:setHouseOwner(guid)
		local rec = SpirePortals.normalise(nil, SpireSeason.current(), "g" .. guid)
		local tp = WorldPoints.temple_hearthgate
		rec.t["1"] = { x = tp.x, y = tp.y, z = tp.z }
		SpirePortals.save(h, rec)
		h:setAccessList(GUEST_LIST, "Somebody One\nSomebody Two\n" .. player:getName())
		out("hsother", player, { owner = guid, tier = SpirePortals.tierOf(h:getId()) })
	elseif cmd == "guestrank" then
		local h = house(args[1])
		local n = tonumber(args[2]) or 1
		local names = { "Somebody One", "Somebody Two" }
		table.insert(names, n, player:getName())
		h:setAccessList(GUEST_LIST, table.concat(names, "\n"))
		out("hsguestrank", player, { rank = n })
	elseif cmd == "tourend" then
		local v = SpireTour.visitors[player:getId()]
		if v then
			v.untilTime = os.time()
		end
		out("hstourend", player, { touring = v and 1 or 0 })
	elseif cmd == "lock" then
		local lock = player:kv():scoped("spirebound-bosslock")
		if args[1] == "clear" then
			lock:remove("1")
		end
		out("hslock", player, { locked = lock:get("1") and 1 or 0 })
	elseif cmd == "drop" then
		local p = freeTile(house(args[1]))
		local it = Game.createItem(ROPE, 1, p)
		SpireSave.now("housing test")
		out("hsdrop", player, { x = p.x, y = p.y, z = p.z, ok = it and 1 or 0 })
		player:kv():scoped("spirebound-test"):set("ropeAt", { x = p.x, y = p.y, z = p.z })
	elseif cmd == "tile" then
		local h = house(args[1])
		local n = 0
		for _, t in ipairs(h:getTiles() or {}) do
			if t:getItemById(ROPE) then
				n = n + 1
			end
		end
		out("hstile", player, { ropes = n })
	elseif cmd == "seasonnext" then
		local s = kv.scoped("spirebound-season")
		s:set("number", SpireSeason.current() + 1)
		out("hsseason", player, { season = SpireSeason.current() })
	end
	return true
end
hs:separator(" ")
hs:groupType("normal")
hs:register()
