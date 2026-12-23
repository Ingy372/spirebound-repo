-- House commands (DESIGN.md 7.5). Plain chat commands so they work in any client:
--   !buyhouse                      (face a free house's doorway)        -- core override with the head-start rule
--   (house portals: scripts/spirebound/house_portals.lua)
--   !summon <boss name>            Summoning Circle: gold mansions and estates spend a Boss Sigil; Spire Manor needs none
--   !dice <amount> <high|low>      bet against the owner of a licensed Fortune Hall you're standing in
--   !fortune license               buy a Fortune Hall license for your house
--   (!dice and !fortune refuse while SpireHouses.FORTUNE_HALL_ENABLED is false: lib/spirebound/houses.lua, FB7)
--   !openhouse                     open your house to everyone (2, 4 or 6 hours by tier, DESIGN.md 7.6)

local function inOwnHouse(player)
	local tile = Tile(player:getPosition())
	local house = tile and tile:getHouse()
	if house and SpirePaid.isOwner(player, house) then
		return house
	end
	return nil
end

-- !summon ----------------------------------------------------------------
local summon = TalkAction("!summon")
function summon.onSay(player, words, param)
	local house = inOwnHouse(player)
	if not house then
		player:sendCancelMessage("The Summoning Circle only works inside your own house.")
		return false
	end
	local tierDef = SpireHouseTier.of(house)
	if not tierDef.circle then
		player:sendCancelMessage("Only gold mansions, estates and Spire Manor have a Summoning Circle.")
		return false
	end
	local name = param:gsub("^%s+", ""):gsub("%s+$", "")
	local def = nil
	for bossName, d in pairs(SpireBoss.defs) do
		if bossName:lower() == name:lower() then
			def, name = d, bossName
		end
	end
	if not def then
		player:sendCancelMessage("Say !summon followed by the name of a boss you hold a sigil for.")
		return false
	end
	local sigils = player:kv():scoped("spirebound-sigils")
	local have = sigils:get(name) or 0
	local own = tierDef.circle == "own" -- Spire Manor: its own boss room, no sigil
	if not own and have <= 0 then
		player:sendCancelMessage("You have no " .. name .. " sigil. Sigils come from defeating bosses.")
		return false
	end
	-- exploit review 2026-12-23: Spire Manor's circle needs no sigil, but only a boss its owner has beaten (a trophy),
	-- never one from a floor nobody has reached
	if own and not player:kv():scoped("spirebound-trophies"):get(name) then
		player:sendCancelMessage("The manor's circle can only call a boss you have beaten.")
		return false
	end
	-- the fairness rule: every summon shares the per-character boss lock (the private hall's 20 hours), so a house never
	-- gives more kills than a diligent free player
	local lock = player:kv():scoped("spirebound-bosslock")
	local floorKey = tostring(def.floor or 1)
	local ok, why = SpireHouses.circleLockCheck(lock:get(floorKey), os.time())
	if not ok then
		player:sendCancelMessage(why)
		return false
	end
	-- R16: a fight can't happen inside a safe house, so the circle opens onto a small private arena
	local spot = own and SpireManor.point(house, "manor_boss_room") or WorldPoints.summon_circle
	local entry = own and SpireManor.point(house, "manor_boss_entry") or WorldPoints.summon_circle_entry
	if not spot or not entry then
		player:sendCancelMessage("The Summoning Circle is not ready.")
		return false
	end
	local busyKey = own and ("manor" .. house:getId()) or "circle"
	SpireHouses.circleBusy = SpireHouses.circleBusy or {}
	if type(SpireHouses.circleBusy) ~= "table" then
		SpireHouses.circleBusy = {}
	end
	if SpireHouses.circleBusy[busyKey] and Creature(SpireHouses.circleBusy[busyKey]) then
		player:sendCancelMessage("A summoned boss is still in the arena. Try again soon.")
		return false
	end
	local m = Game.createMonster(name, spot, true, true)
	if not m then
		player:sendCancelMessage("The circle arena is blocked. Try again soon.")
		return false
	end
	-- a private copy: no first-clear credit, no world events and no respawn (bosses_floor1.lua's death handler reads this
	-- mark; exploit review 2026-12-23: unmarked, it counted as a world kill, could open a floor and left a second boss
	-- at the public spawn), normal loot
	SpireHouses.summoned = SpireHouses.summoned or {}
	SpireHouses.summoned[m:getId()] = { by = player:getName(), at = os.time() }
	if not own then
		sigils:set(name, have - 1)
	end
	lock:set(floorKey, os.time())
	SpireHouses.circleBusy[busyKey] = m:getId()
	player:teleportTo(entry)
	player:getPosition():sendMagicEffect(CONST_ME_TELEPORT)
	m:say("You summoned me? Foolish.", TALKTYPE_MONSTER_YELL)
	logger.info("[Spirebound] {} summoned {} in house {}", player:getName(), name, house:getName())
	return false
end
summon:separator(" ")
summon:groupType("normal")
summon:register()

-- !fortune license / !dice ------------------------------------------------
-- FB7: both refuse first of all while the hall is closed, before any gold, license or bet is looked at. They are plain
-- functions so the in-game tests (tests/test_fortune_hall.lua) call exactly what the commands run.
local function hallClosed(player)
	if SpireHouses.FORTUNE_HALL_ENABLED then
		return false
	end
	player:sendCancelMessage("The Fortune Hall is closed this season.")
	return true
end

function SpireHouses.sayFortune(player)
	if hallClosed(player) then
		return false
	end
	local house = inOwnHouse(player)
	if not house then
		player:sendCancelMessage("Stand in your own house to buy a Fortune Hall license.")
		return false
	end
	local key = "license_" .. house:getId()
	local hk = kv.scoped("spirebound-fortune")
	if hk:get(key) == player:getGuid() then
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Your house is already a Fortune Hall.")
		return false
	end
	-- Spire Manor comes with its license (DESIGN.md 7.6); everywhere else it costs 8 hours of the floor's income
	local cost = SpireHouses.licenseCost(house)
	if cost > 0 and not player:removeMoneyBank(cost) then
		player:sendCancelMessage("A Fortune Hall license costs " .. cost .. " gold here.")
		return false
	end
	hk:set(key, player:getGuid())
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Your house is now a Fortune Hall. Players inside can bet with !dice <amount> high|low. Gold only; the hall keeps 5%.")
	return false
end

local fortune = TalkAction("!fortune")
function fortune.onSay(player, words, param)
	return SpireHouses.sayFortune(player)
end
fortune:separator(" ")
fortune:groupType("normal")
fortune:register()

function SpireHouses.sayDice(player, param)
	if hallClosed(player) then
		return false
	end
	local tile = Tile(player:getPosition())
	local house = tile and tile:getHouse()
	local ownerGuid = house and kv.scoped("spirebound-fortune"):get("license_" .. house:getId())
	if not house or not ownerGuid or ownerGuid ~= house:getOwnerGuid() then
		player:sendCancelMessage("You need to be inside a licensed Fortune Hall.")
		return false
	end
	-- DESIGN.md 11 (Q15): shop items, sealed Spire tokens included, can never be bet. Bets are gold from the bank;
	-- offering an item ("!dice <item> high") is refused, and a shop item by name.
	local stake = param:lower():match("^%s*(%a[%a%s']-)%s+%a+%s*$")
	if stake and not param:match("%d") then
		local offered
		for _, it in ipairs(SpireShop.heldTokens(player)) do
			if it:getName():lower():find(stake, 1, true) then
				offered = it
				break
			end
		end
		if not offered then
			for slot = CONST_SLOT_FIRST, CONST_SLOT_AMMO do
				local it = player:getSlotItem(slot)
				if it and it:getName():lower():find(stake, 1, true) then
					offered = it
					break
				end
			end
		end
		if offered and SpireShop.isShopItem(offered) then
			logger.info("[Spirebound] dice: the Fortune Hall refused {}'s shop item ({})", player:getName(), offered:getName())
			player:sendCancelMessage("The Fortune Hall never takes Spire Shop items, sealed tokens included. Bets are gold only.")
		else
			player:sendCancelMessage("The Fortune Hall takes gold only: say !dice <amount> high or low.")
		end
		return false
	end
	local amount, call = param:lower():match("(%d+)%s+(%a+)")
	amount = tonumber(amount)
	if not amount or (call ~= "high" and call ~= "low") then
		player:sendCancelMessage("Say: !dice <amount> high   (4-6 wins)   or   !dice <amount> low   (1-3 wins)")
		return false
	end
	if amount < 100 or amount > SpireHouses.DICE_MAX_BET then
		player:sendCancelMessage("Bets are 100 to " .. SpireHouses.DICE_MAX_BET .. " gold.")
		return false
	end
	local host = Player(ownerGuid)
	if not host then
		player:sendCancelMessage("The hall's owner must be online to cover bets.")
		return false
	end
	if host == player then
		player:sendCancelMessage("You can't bet against yourself.")
		return false
	end
	if host:getBankBalance() < amount then
		player:sendCancelMessage("The house can't cover that bet right now.")
		return false
	end
	if player:getBankBalance() < amount then
		player:sendCancelMessage("You don't have that much gold in the bank. (Bets are gold only.)")
		return false
	end
	local hk = kv.scoped("spirebound-fortune")
	local taken = hk:get("taken_" .. house:getId()) or {}
	local now = os.time()
	local room, left = SpireHouses.hallHasRoom(taken, amount, now)
	if not room then
		player:sendCancelMessage("This hall has taken all the bets it may this hour (" .. math.max(0, left) .. " gold left).")
		return false
	end
	local kept = {}
	for _, t in ipairs(taken) do
		if now - t[1] < 3600 then
			table.insert(kept, t)
		end
	end
	table.insert(kept, { now, amount })
	hk:set("taken_" .. house:getId(), kept)
	local roll = math.random(6)
	player:getPosition():sendMagicEffect(CONST_ME_CRAPS)
	local wins = SpireHouses.diceWins(call, roll)
	local dp, dh, burned = SpireHouses.settleDice(amount, wins)
	player:setBankBalance(player:getBankBalance() + dp)
	host:setBankBalance(host:getBankBalance() + dh)
	if wins then
		player:say(string.format("rolled a %d and wins %d gold!", roll, dp + amount), TALKTYPE_MONSTER_SAY)
	else
		player:say(string.format("rolled a %d and loses %d gold.", roll, amount), TALKTYPE_MONSTER_SAY)
	end
	logger.info("[Spirebound] dice: {} gold destroyed by the hall's cut", burned)
	logger.info("[Spirebound] dice: {} bet {} {} in {}'s hall, roll {}", player:getName(), amount, call, host:getName(), roll)
	return false
end

local dice = TalkAction("!dice")
function dice.onSay(player, words, param)
	return SpireHouses.sayDice(player, param)
end
dice:separator(" ")
dice:groupType("normal")
dice:register()

-- !openhouse --------------------------------------------------------------
local openhouse = TalkAction("!openhouse")
function openhouse.onSay(player, words, param)
	local house = inOwnHouse(player)
	if not house then
		player:sendCancelMessage("Stand in your own house.")
		return false
	end
	if SpireHouseTier.of(house).room then
		player:sendCancelMessage("An inn room cannot be opened to the public. Rent a house for that.")
		return false
	end
	local store = kv.scoped("spirebound-openhouse")
	local key = tostring(house:getId())
	local rec = store:get(key) or {}
	local tier = SpirePortals.tierOf(house:getId()) -- DESIGN.md 7.6: 2 hours a day, estates 4, the manor 6 twice a day
	local ok, hours = SpireHouseTier.openAllowed(tier, rec.opened, os.time())
	local openFor = SpireHouseTier.get(tier).open * 3600
	if not ok then
		player:sendCancelMessage("Your house was open recently. You can open it again in " .. SpireWords.count(hours, "hour", "hours") .. ".")
		return false
	end
	if not rec.closesAt or rec.closesAt < os.time() then
		rec.guests = house:getAccessList(GUEST_LIST) or "" -- keep the owner's real guest list
	end
	rec.opened, rec.closesAt = os.time(), os.time() + openFor
	store:set(key, rec)
	house:setAccessList(GUEST_LIST, "*")
	Game.broadcastMessage(string.format("%s's house \"%s\" is open to visitors for the next %d hours!", player:getName(), house:getName(), openFor / 3600), MESSAGE_EVENT_ADVANCE)
	return false
end
openhouse:groupType("normal")
openhouse:register()

-- CR5 exploit review: an open house puts everyone on its guest list ("*"), and the engine lets any guest pick up the
-- house's things. So while a house is open, only its owner (and the owner's account) and its sub-owners may move
-- anything into, out of or inside it; visitors look, but don't touch.
function SpireHouses.isOpenNow(house, now)
	local rec = house and kv.scoped("spirebound-openhouse"):get(tostring(house:getId()))
	return type(rec) == "table" and (rec.closesAt or 0) > (now or os.time())
end

-- Pure: is this name on a house access list (one name per line; "#" lines are notes)?
function SpireHouses.listHas(list, name)
	name = (name or ""):lower()
	for line in ((list or "") .. "\n"):gmatch("([^\n]*)\n") do
		local n = line:gsub("^%s+", ""):gsub("%s+$", ""):lower()
		if n ~= "" and n:sub(1, 1) ~= "#" and n == name then
			return true
		end
	end
	return false
end

-- Pure: the refusal for a move in an open house, or nil. a = { open, owner, subowner }
function SpireHouses.openHouseRefusal(a)
	if a.open and not a.owner and not a.subowner then
		return "This house is open to look around. Only its owner can move things here."
	end
	return nil
end

-- the house a container or tile belongs to (a container on a house floor counts; one a player carries does not)
local function houseOfCylinder(cyl)
	local c, steps = cyl, 0
	while c and c.isItem and c:isItem() and steps < 50 do
		c, steps = c:getParent(), steps + 1
	end
	if c and c.getGround and c.getHouse then
		return c:getHouse()
	end
	return nil
end

function SpireHouses.openHouseMoveCheck(player, fromCylinder, toCylinder, now)
	for i = 1, 2 do -- (not ipairs: a missing first cylinder must not skip the second)
		local house = houseOfCylinder(i == 1 and fromCylinder or toCylinder)
		if house and SpireHouses.isOpenNow(house, now) then
			local why = SpireHouses.openHouseRefusal({ open = true, owner = SpirePaid.isOwner(player, house),
				subowner = SpireHouses.listHas(house:getAccessList(SUBOWNER_LIST), player:getName()) })
			if why then
				return why
			end
		end
	end
	return nil
end

local openHands = EventCallback("SpireOpenHouseHands")
function openHands.playerOnMoveItem(player, item, count, fromPosition, toPosition, fromCylinder, toCylinder)
	local why = SpireHouses.openHouseMoveCheck(player, fromCylinder, toCylinder)
	if why then
		player:sendCancelMessage(why)
		return false
	end
	return true
end
openHands:register()

-- every minute (and right after a restart) open houses whose time is up get their own guest list back
function SpireHouses.closeOpenHouses(now)
	local store = kv.scoped("spirebound-openhouse")
	local closed = 0
	for _, house in ipairs(Game.getHouses()) do
		local key = tostring(house:getId())
		local rec = store:get(key)
		if type(rec) == "table" and rec.closesAt and rec.closesAt <= now and rec.guests ~= nil then
			house:setAccessList(GUEST_LIST, rec.guests)
			rec.guests = nil
			store:set(key, rec)
			closed = closed + 1
		end
	end
	return closed
end
local closer = GlobalEvent("SpireOpenHouseClose")
function closer.onThink(interval)
	SpireHouses.closeOpenHouses(os.time())
	return true
end
closer:interval(60000)
closer:register()

-- Boss sigils: every credited player of a boss kill earns one (bosses_floor1.lua calls this)
function SpireHouses.awardSigil(name, bossName)
	local p = Player(name)
	if p then
		local s = p:kv():scoped("spirebound-sigils")
		s:set(bossName, (s:get(bossName) or 0) + 1)
		local tr = p:kv():scoped("spirebound-trophies")
		local t = tr:get(bossName) or { first = os.time(), kills = 0 }
		t.kills = t.kills + 1
		tr:set(bossName, t)
		p:sendTextMessage(MESSAGE_EVENT_ADVANCE, "You earned a Boss Sigil: " .. bossName .. ". Use it in a house Summoning Circle (!summon).")
	end
end

-- Relist announcements: every 5 minutes (and right after start-up, when unpaid rent is collected), houses
-- that lost their owner since the last look are announced as back on the market.
local relist = GlobalEvent("SpireHouseRelist")
function relist.onThink(interval)
	local store = kv.scoped("spirebound-houselist")
	local before = store:get("owned")
	local now, names = {}, {}
	for _, house in ipairs(Game.getHouses()) do
		if house:getOwnerGuid() > 0 then
			now[tostring(house:getId())] = true
		end
	end
	if before then
		for _, id in ipairs(SpireHouses.freedHouses(before, now)) do
			local house = House(tonumber(id))
			if house and house:getOwnerGuid() == 0 then
				local town = house:getTown()
				table.insert(names, string.format("%s (%s)", house:getName(), town and town:getName() or "?"))
			end
		end
		local text = SpireHouses.relistText(names)
		if text then
			Game.broadcastMessage(text, MESSAGE_EVENT_ADVANCE)
			logger.info("[Spirebound] houses relisted: {}", #names)
		end
	end
	store:set("owned", now)
	return true
end
relist:interval(5 * 60 * 1000)
relist:register()
