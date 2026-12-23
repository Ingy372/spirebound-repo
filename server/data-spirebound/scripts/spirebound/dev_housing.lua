-- Real-character checks for the housing ladder (roadmap HB2-HB8), run by `python3 tools/loadtest.py review --only HS` on
-- a test copy. Like dev_step0.lua: only when the server was started with SPIRE_LOADTEST=1, and only for the
-- loadbotN@localhost test accounts. Each command sets up or reads one thing; the actions themselves (!shop buy,
-- !portal set, stepping on a pad, !manor recall, !summon, !tour, !house refund, !buyhouse) come from the bot's own
-- game packets. Results are "[LOADTEST] rv hs..." lines that tools/loadtest.py reads.
--   /hs reset | resetall          free the paid house this account holds (resetall: every paid house), clear its
--                                 refund/deed, coins 0, bank 0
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
--   /hs opentwo <s> | sealall     HL11: Floor 2 opened <s> seconds ago (sale broadcasts unsaid) / every floor sealed again
--   /hs sale                      HL11: Floor 2's sale broadcasts sent so far, and whether its paid houses are on sale
--   /hs quiet                     HB10: this account quiet for 61 days, then the daily sweep (its house, the deed)
--   /hs garden <hid> | ripen <hid> | gardenclear <hid>   HB6b: the planters and what was picked / ripe now / emptied
--   /hs caught <fish id> | fishday <hid>   a fish kind in this character's log / the pond's fish netted yesterday
--   /hs reachedset <n> | otherhigh <hid>   the highest floor reached / a gold house whose portal 1 points at Highrest
--   /hs goto <npc> | count <id> | hand <id> | keeper <hid> | nearfix <hid> <i> | look x y z id | save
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
	-- the tile just inside the door: step from the door spot through the doorway
	for _, d in ipairs({ { 0, 1 }, { 0, -1 }, { 1, 0 }, { -1, 0 } }) do
		local door = Tile(Position(exit.x + d[1], exit.y + d[2], exit.z))
		local inner = Tile(Position(exit.x + 2 * d[1], exit.y + 2 * d[2], exit.z))
		if door and door:getHouse() and door:getHouse():getId() == h:getId() and inner and inner:getHouse()
			and inner:getHouse():getId() == h:getId() and not inner:getTopCreature() then
			return inner:getPosition()
		end
	end
	local best = nil
	for _, t in ipairs(SpireServices.houseTiles(h)) do -- (House:getTiles gives only the door tile on this map)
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
	if cmd == "reset" or cmd == "resetall" then -- resetall: also every paid house (only the first case of a run says it)
		local held = SpirePaid.held(acc)
		if held then
			SpirePaid.release(held.house, "test reset")
		end
		-- resetall: free every paid house a test account (or an earlier run) left owned
		for _, e in ipairs(cmd == "resetall" and SpireShop.catalog or {}) do
			local h = e.kind == "house" and SpirePaid.findHouse(e.house)
			if h and (SpirePaid.record(e.house) or h:getOwnerGuid() ~= 0) then
				SpirePaid.release(e.house, "test reset")
			end
		end
		if cmd == "resetall" then -- the manor's guest houses back to kept, no tenants
			for n, hid in ipairs(SpireGuest.HOUSES) do
				kv.scoped(SpireGuest.STORE):remove(tostring(n))
				local gh = House(hid)
				if gh then
					gh:setAccessList(GUEST_LIST, "")
					gh:setHouseOwner(0)
				end
			end
		end
		local a = SpirePaid.accountKv(acc)
		a:remove("refundSeason")
		a:remove("deed")
		a:remove("house")
		a:remove("movedFor") -- HL11: this season's free move to a newly opened floor
		SpireShop.setCoins(player, 0)
		player:setBankBalance(0)
		player:kv():scoped("spirebound-bosslock"):remove("1")
		out("hsreset", player, { ok = 1 })
	elseif cmd == "coins" then
		SpireShop.setCoins(player, tonumber(args[1]) or 0)
		out("hscoins", player, { coins = SpireShop.coinsOf(player) })
	elseif cmd == "gold" then
		player:removeMoney(player:getMoney()) -- fees come from the backpack first: keep it all in the bank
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
	elseif cmd == "facegold" then -- CR5 crowd: the n-th Floor 1 gold house (by id, wrapping round), freed, its door faced
		local list = {}
		local guest = {}
		for _, gid in ipairs(SpireGuest and SpireGuest.HOUSES or {}) do
			guest[gid] = true
		end
		for _, h in ipairs(Game.getHouses()) do
			if not SpireShop.SHOP_HOUSES[h:getName()] and not guest[h:getId()] and Floors.at(h:getExitPosition()) == 1 then
				table.insert(list, h)
			end
		end
		table.sort(list, function(a, b) return a:getId() < b:getId() end)
		local h = list[((tonumber(args[1]) or 1) - 1) % #list + 1]
		if args[2] == "free" then
			h:setHouseOwner(0)
		end
		local e = h:getExitPosition()
		player:teleportTo(e, true)
		for _, d in ipairs({ DIRECTION_NORTH, DIRECTION_EAST, DIRECTION_SOUTH, DIRECTION_WEST }) do
			local q = Position(e.x, e.y, e.z)
			q:getNextPosition(d)
			local t = Tile(q)
			if t and t:getHouse() and t:getHouse():getId() == h:getId() then
				player:setDirection(d)
			end
		end
		out("hsfacegold", player, { hid = h:getId(), count = #list, bank = player:getBankBalance() })
	elseif cmd == "goldowner" then -- CR5 crowd: who owns that house now, and this character's bank
		local h = house(args[1])
		out("hsgoldowner", player, { hid = h:getId(), mine = h:getOwnerGuid() == player:getGuid() and 1 or 0, owner = h:getOwnerGuid(),
			bank = player:getBankBalance(), price = h.getPrice and h:getPrice() or 0 })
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
		local op = 0
		for _, n in pairs(rec.opening or {}) do
			op = math.max(op, n)
		end
		out("hsportal", player, { tier = tier, set = set, free = free, paid = paid, bank = player:getBankBalance(), t1x = t1.x or 0, t1y = t1.y or 0,
			count = SpirePortals.count(tier, SpirePortals.floorAt(h:getExitPosition())), opening = op })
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
		-- (the engine refuses names with digits on its lists, so this case's character is called "Housing Guest")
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
		for _, t in ipairs(SpireServices.houseTiles(h)) do -- (House:getTiles gives only the door tile on this map)
			if t:getItemById(ROPE) then
				n = n + 1
			end
		end
		out("hstile", player, { ropes = n })
	elseif cmd == "why" then -- diagnosis: what the recall / a tour / an invite says
		local h = args[2] and house(args[2])
		local ok, msg
		if args[1] == "recall" then
			ok, msg = SpireManor.recall(player)
			msg = (msg or "") .. " gate=" .. tostring(SpireManor.nearGate(player:getPosition())) .. " fight=" .. tostring(SpirePortals.inFight(player))
				.. " owner=" .. tostring(SpirePaid.isOwner(player, SpireManor.house()))
		elseif args[1] == "invite" then
			ok = h:isInvited(player)
			msg = "guests=" .. (h:getAccessList(GUEST_LIST) or "")
		end
		out("hswhy", player, { ok = ok and 1 or 0, msg = (msg or ""):gsub("%s", "_") })
	elseif cmd == "peace" then -- the bots log in among the rats: let the fight condition run out
		player:removeCondition(CONDITION_INFIGHT, CONDITIONID_DEFAULT)
		out("hspeace", player, { fight = SpirePortals.inFight(player) and 1 or 0 })
	elseif cmd == "exp" then -- diagnosis: does an unowned house honour "*" or a guest list with a stand-in owner?
		local h = house(args[1])
		h:setAccessList(GUEST_LIST, "*")
		local star = h:isInvited(player)
		h:setAccessList(GUEST_LIST, player:getName())
		local named = h:isInvited(player)
		local q = db.storeQuery("SELECT `id` FROM `players` WHERE `name` = 'Climber'")
		local guid = q and Result.getNumber(q, "id") or 0
		if q then Result.free(q) end
		h:setHouseOwner(guid)
		h:setAccessList(GUEST_LIST, player:getName())
		local owned = h:isInvited(player)
		h:setHouseOwner(0)
		h:setAccessList(GUEST_LIST, "")
		out("hsexp", player, { star = star and 1 or 0, named = named and 1 or 0, owned = owned and 1 or 0 })
	elseif cmd == "sign" then -- HB8: does the sign at this point name this character?
		local pt = WorldPoints[args[1]]
		local text = ""
		for _, it in ipairs(Tile(pt) and Tile(pt):getItems() or {}) do
			text = text .. (it:getAttribute(ITEM_ATTRIBUTE_TEXT) or "")
		end
		out("hssign", player, { named = text:find(player:getName(), 1, true) and 1 or 0, len = #text })
	elseif cmd == "fixtures" then -- HB6: mannequins saved, the Open House length, the dummy on the map
		local h = house(args[1])
		local mq = player:kv():scoped("spirebound-mannequins")
		local rec = kv.scoped("spirebound-openhouse"):get(tostring(h:getId())) or {}
		local dummy, mailbox, e = 0, 0, h:getExitPosition() -- the estate's exercise dummy, a locked fixture within its walls
		for dx = -9, 9 do
			for dy = -9, 9 do
				local tt = Tile(Position(e.x + dx, e.y + dy, e.z))
				local it = tt and tt:getItemById(28559)
				if it and it:getActionId() == SpireManor.FIXTURE_AID then
					dummy = 1
				end
				if tt and tt:getItemById(3501) and tt:getHouse() and tt:getHouse():getId() == h:getId() then
					mailbox = 1
				end
			end
		end
		out("hsfixtures", player, { mq3 = mq:get("3") and 1 or 0, mq4 = mq:get("4") and 1 or 0, open = (rec.closesAt or 0) - (rec.opened or 0), dummy = dummy,
			mailbox = mailbox, stands = SpireHouseTier.of(h).stands, shown = #SpireHouseTier.onStands({ "1", "2", "3", "4", "5", "6", "7", "8" }, SpireHouseTier.of(h).stands) })
	elseif cmd == "garden" then -- HB6b (Q186): the planters of house <hid>, what this character carries, the pond's fish day
		local h = house(args[1])
		local owner = kv.scoped("player"):scoped(tostring(h:getOwnerGuid()))
		local g = owner:scoped("spirebound-garden")
		local f = { beds = SpireGarden.planters(SpirePortals.tierOf(h:getId())), bank = player:getBankBalance(),
			fishday = owner:scoped("spirebound-pond"):get("fishDay") or -1, today = SpireGarden.dayNumber() }
		local ripe, growing = 0, 0
		for i = 1, f.beds do
			local st = SpireGarden.state(g:get(tostring(i)), os.time())
			if st == "ripe" then ripe = ripe + 1 elseif st == "growing" then growing = growing + 1 end
		end
		f.ripe, f.growing = ripe, growing
		for _, c in ipairs(SpireGarden.CROPS) do
			f[c.key] = player:getItemCount(c.item)
		end
		for _, fish in ipairs(SpireGarden.POND_FISH) do
			f[fish.id] = player:getItemCount(fish.item)
		end
		out("hsgarden", player, f)
	elseif cmd == "ripen" then -- every planter of house <hid> planted 21 hours ago
		local g = kv.scoped("player"):scoped(tostring(house(args[1]):getOwnerGuid())):scoped("spirebound-garden")
		for i = 1, SpireGarden.planters(SpirePortals.tierOf(tonumber(args[1]))) do
			local bed = g:get(tostring(i))
			if bed then
				bed.at = os.time() - 21 * 3600
				g:set(tostring(i), bed)
			end
		end
		out("hsripen", player, { ok = 1 })
	elseif cmd == "gardenclear" then -- house <hid>'s planters emptied, its pond's fish day and stock forgotten
		local owner = kv.scoped("player"):scoped(tostring(house(args[1]):getOwnerGuid()))
		for i = 1, 4 do
			owner:scoped("spirebound-garden"):remove(tostring(i))
		end
		owner:scoped("spirebound-pond"):remove("fishDay")
		owner:scoped("spirebound-pond"):remove("fish")
		for _, c in ipairs(SpireGarden.CROPS) do
			player:removeItem(c.item, player:getItemCount(c.item))
		end
		for _, fish in ipairs(SpireGarden.POND_FISH) do
			player:removeItem(fish.item, player:getItemCount(fish.item))
		end
		out("hsgardenclear", player, { ok = 1 })
	elseif cmd == "caught" then -- this character's fishing log: one <fish id> caught (for !pond stock)
		local log = SpireFishing.log(player)
		log:set(args[1], { count = 1, best = 1 })
		out("hscaught", player, { fish = args[1] })
	elseif cmd == "fishday" then -- house <hid>'s pond netted yesterday (the morning server save has passed)
		kv.scoped("player"):scoped(tostring(house(args[1]):getOwnerGuid())):scoped("spirebound-pond"):set("fishDay", SpireGarden.dayNumber() - 1)
		out("hsfishday", player, { ok = 1 })
	elseif cmd == "sigil" then
		local s = player:kv():scoped("spirebound-sigils")
		s:set(rest, (s:get(rest) or 0) + 1)
		player:kv():scoped("spirebound-bosslock"):remove("1")
		out("hssigil", player, { n = s:get(rest) })
	elseif cmd == "goto" then -- stand beside an NPC (by name)
		local npc = Npc(rest)
		if npc then
			local q = npc:getPosition()
			player:teleportTo(Position(q.x, q.y + 1, q.z), true)
			player:setDirection(DIRECTION_NORTH) -- facing the NPC, so it answers "hi" and not a neighbour (NF1's rule)
		end
		out("hsgoto", player, { found = npc and 1 or 0 })
	elseif cmd == "count" then -- how many of an item the character carries
		out("hscount", player, { id = tonumber(args[1]), n = player:getItemCount(tonumber(args[1])) })
	elseif cmd == "hand" then -- an item in the left hand (to throw it with a real move packet)
		-- (the weapon hand: a Vanguard's shield hand refuses a second weapon, HB17)
		for _, slot in ipairs({ CONST_SLOT_LEFT, CONST_SLOT_RIGHT }) do
			local old = player:getSlotItem(slot)
			if old then
				old:remove()
			end
		end
		local it = Game.createItem(tonumber(args[1]), 1)
		local rv = it and player:addItemEx(it, false, CONST_SLOT_LEFT, FLAG_NOLIMIT)
		out("hshand", player, { ok = rv == RETURNVALUE_NOERROR and 1 or 0, rv = tostring(rv), slot = tostring(CONST_SLOT_LEFT), made = it and 1 or 0 })
	elseif cmd == "keeper" then -- gold house <hid> belongs to Climber (a character the test never deletes); this one is its guest
		local h = house(args[1])
		local q = db.storeQuery("SELECT `id` FROM `players` WHERE `name` = 'Climber'")
		local guid = q and Result.getNumber(q, "id") or 0
		if q then
			Result.free(q)
		end
		h:setHouseOwner(guid)
		h:setAccessList(GUEST_LIST, player:getName())
		db.query("UPDATE `players` SET `balance` = 1000000 WHERE `id` = " .. guid) -- the owner can pay the rent
		out("hskeeper", player, { owner = guid, invited = h:isInvited(player) and 1 or 0 })
	elseif cmd == "nearfix" then -- stand next to fixture tile <i> (0-based) of house <hid>
		local info = SpirePortals.info(tonumber(args[1]))
		local f = (info.fixtures or {})[(tonumber(args[2]) or 0) + 1]
		local done = 0
		for _, d in ipairs({ { 0, 1 }, { 1, 0 }, { -1, 0 }, { 0, -1 }, { 1, 1 }, { -1, 1 }, { 1, -1 }, { -1, -1 } }) do
			local q = Position(f[1] + d[1], f[2] + d[2], f[3])
			local tt = Tile(q)
			if done == 0 and tt and tt:isWalkable() and not tt:getTopCreature() then
				player:teleportTo(q, true)
				done = 1
			end
		end
		out("hsnearfix", player, { ok = done, fx = f[1], fy = f[2] })
	elseif cmd == "look" then -- how many of an item lie on a tile: /hs look x y z id
		local tt = Tile(Position(tonumber(args[1]), tonumber(args[2]), tonumber(args[3])))
		local n = 0
		for _, it in ipairs(tt and tt:getItems() or {}) do
			if it:getId() == tonumber(args[4]) then
				n = n + it:getCount()
			end
		end
		out("hslook", player, { n = n, x = tonumber(args[1]), y = tonumber(args[2]) })
	elseif cmd == "bag" then -- gold coins in the backpack (NPC shops take what is carried)
		if not player:getSlotItem(CONST_SLOT_BACKPACK) then
			local bp = Game.createItem(2854, 1)
			player:addItemEx(bp, false, CONST_SLOT_BACKPACK, FLAG_NOLIMIT)
		end
		player:addMoney(tonumber(args[1]) or 0)
		out("hsbag", player, { bag = player:getMoney() })
	elseif cmd == "npcbuy" then -- buy through the NPC's own sale (the shop's money and weight checks): /hs npcbuy <id> <npc name>
		local npc = Npc(table.concat(args, " ", 2))
		local before = player:getItemCount(tonumber(args[1]))
		if npc then
			npc:sellItem(player, tonumber(args[1]), 1, 0, 0, false, false)
		end
		out("hsnpcbuy", player, { id = tonumber(args[1]), got = player:getItemCount(tonumber(args[1])) - before, bag = player:getMoney() })
	elseif cmd == "spawn" then -- an item on a tile: /hs spawn x y z id (what is already lying there stays)
		local it = Game.createItem(tonumber(args[4]), 1, Position(tonumber(args[1]), tonumber(args[2]), tonumber(args[3])))
		local tt = Tile(Position(tonumber(args[1]), tonumber(args[2]), tonumber(args[3])))
		out("hsspawn", player, { ok = it and 1 or 0, stack = it and tt and tt:getThingIndex(it) or -1 })
	elseif cmd == "state" then -- money, capacity, the hand, position
		local left = player:getSlotItem(CONST_SLOT_RIGHT)
		local p = player:getPosition()
		out("hsstate", player, { bag = player:getMoney(), bank = player:getBankBalance(), cap = player:getFreeCapacity(),
			hand = left and left:getId() or 0, x = p.x, y = p.y, z = p.z })
	elseif cmd == "save" then
		SpireSave.now("housing test")
		out("hssave", player, { fixtures = SpireFixtureItems.save() })
	elseif cmd == "buywhy" then -- diagnosis: what !buyhouse sees from here
		local pos = player:getPosition()
		pos:getNextPosition(player:getDirection())
		local t = Tile(pos)
		local h = t and t:getHouse()
		out("hsbuywhy", player, { facing = h and h:getId() or 0, dir = player:getDirection(), premium = player:isPremium() and 1 or 0,
			level = player:getLevel(), need = configManager.getNumber(configKeys.HOUSE_BUY_LEVEL),
			atEntry = h and (player:getPosition() == h:getExitPosition()) and 1 or 0, items = h and h:hasItemOnTile() and 1 or 0,
			price = h and SpireHouses.housePrice(h) or 0, bank = player:getBankBalance() })
	elseif cmd == "freehouse" then -- a gold house for sale again (an earlier run's character may still own it)
		local h = house(args[1])
		h:setHouseOwner(0)
		out("hsfreehouse", player, { owner = h:getOwnerGuid() })
	elseif cmd == "opentwo" then -- HL11/HB9: Floor 2 opened <seconds> ago on this test copy (its sale broadcasts unsaid)
		if not Floors.get(1).bossDeadAt then
			Floors.recordClear(1, { "Loadbot" }, nil, 0)
		end
		local rec = Floors.get(2)
		rec.openedAt = os.time() - (tonumber(args[1]) or 0)
		kv.scoped("spirebound-floors"):set("floor-2", rec)
		kv.scoped(SpirePaid.SALE_STORE):remove("floor-2")
		kv.scoped("spirebound-headstart"):remove("3") -- the boot test's boss kill leaves Highrest's head-start hour running
		out("hsf2open", player, { open = Floors.isOpen(2) and 1 or 0, openedAt = rec.openedAt,
			saleIn = SpirePaid.saleOpensAt(2, rec.openedAt) - os.time() })
	elseif cmd == "sealall" then -- undo opentwo (the test database is shared by every case)
		for n = 1, 10 do
			Floors.reset(n)
		end
		kv.scoped(SpirePaid.SALE_STORE):remove("floor-2")
		player:kv():scoped("spirebound-house"):remove("reached")
		out("hsf2close", player, { open = Floors.isOpen(2) and 1 or 0 })
	elseif cmd == "sale" then -- the stored state of Floor 2's two sale broadcasts (the minute event sends them)
		local r = kv.scoped(SpirePaid.SALE_STORE):get("floor-2") or {}
		local onSale = SpirePaid.onSale(2, Floors.isOpen(2) and Floors.get(2).openedAt or nil, os.time())
		out("hssale", player, { announced = r.announced and 1 or 0, opened = r.opened and 1 or 0, onsale = onSale and 1 or 0 })
	elseif cmd == "quiet" then -- HB10: this account quiet for 61 days, then the daily sweep
		local held = SpirePaid.held(acc)
		local old = os.time() - 61 * 86400
		db.query("UPDATE `players` SET `lastlogin` = " .. old .. " WHERE `account_id` = " .. acc)
		SpirePaid.accountKv(acc):set("lastSeen", old)
		if held then
			local rec = SpirePaid.record(held.house)
			rec.boughtAt = old
			SpirePaid.registry():set(held.house, rec)
		end
		local freed = SpirePaid.sweepQuiet(os.time())
		SpirePaid.accountKv(acc):set("lastSeen", os.time())
		out("hsquiet", player, { freed = #freed, deed = SpirePaid.accountKv(acc):get("deed") or "none", held = SpirePaid.held(acc) and 1 or 0 })
	elseif cmd == "reachedset" then -- the highest floor this character has stood on
		player:kv():scoped("spirebound-house"):set("reached", tonumber(args[1]) or 1)
		out("hsreached", player, { reached = player:kv():scoped("spirebound-house"):get("reached") })
	elseif cmd == "otherhigh" then -- gold house <hid> belongs to Climber, its portal 1 set at Highrest's temple; this character its first guest
		local h = house(args[1])
		local q = db.storeQuery("SELECT `id` FROM `players` WHERE `name` = 'Climber'")
		local guid = q and Result.getNumber(q, "id") or 0
		if q then
			Result.free(q)
		end
		h:setHouseOwner(guid)
		local rec = SpirePortals.normalise(nil, SpireSeason.current(), "g" .. guid)
		local tp = WorldPoints.f2_temple
		rec.t["1"] = { x = tp.x, y = tp.y + 2, z = tp.z }
		SpirePortals.save(h, rec)
		h:setAccessList(GUEST_LIST, player:getName())
		out("hsotherf2", player, { owner = guid, tier = SpirePortals.tierOf(h:getId()) })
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
