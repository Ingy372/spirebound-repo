-- !service: use a service bought in the Spire Shop (roadmap SH3; rules in lib/spirebound/services.lua). Each use spends
-- one credit from the account (bought with !shop buy service_...).
--   !service                       what your account has
--   !service name <New Name>       this character's new name (you are logged out for a moment while it is written)
--   !service sex                   change this character's sex (its class outfit follows)
--   !service face <number>         pick again from your class's faces
--   !service slot                  one more character on your account (up to four extra)
--   !service chest                 one more storage chest in your depot (up to five extra)
--   !service guildname <Name>      your guild's new name (the guild leader uses it)
--   !service move <house name>     swap your gold house for an equal free one; your furniture is carried over
local S = SpireServices
local RENAMES = "spirebound-renames" -- global kv: player id -> the new name, until it is written

function S.ensureTables()
	db.query(S.EXTRAS_TABLE)
	db.query(S.HOLDS_TABLE)
end

function S.extras(accountId)
	local q = db.storeQuery("SELECT `char_slots`, `depot_chests` FROM `spirebound_account_extras` WHERE `account_id` = " .. accountId)
	if not q then
		return { slots = 0, chests = 0 }
	end
	local out = { slots = Result.getNumber(q, "char_slots"), chests = Result.getNumber(q, "depot_chests") }
	Result.free(q)
	return out
end

local function addExtra(accountId, column)
	db.query(string.format("INSERT INTO `spirebound_account_extras` (`account_id`, `%s`) VALUES (%d, 1) "
		.. "ON DUPLICATE KEY UPDATE `%s` = `%s` + 1", column, accountId, column, column))
end

function S.hold(name)
	local q = db.storeQuery("SELECT `account_id`, `until`, `new_name` FROM `spirebound_name_holds` WHERE `name` = " .. db.escapeString(name))
	if not q then
		return nil
	end
	local h = { account = Result.getNumber(q, "account_id"), ["until"] = Result.getNumber(q, "until"), new = Result.getString(q, "new_name") }
	Result.free(q)
	return h
end

local function nameTaken(name)
	local q = db.storeQuery("SELECT `id` FROM `players` WHERE `name` = " .. db.escapeString(name))
	if q then
		Result.free(q)
		return true
	end
	return false
end

-- Write a waiting new name once its character is offline (tries again until it is)
function S.applyRename(guid)
	local new = kv.scoped(RENAMES):get(tostring(guid))
	if not new then
		return
	end
	if Player(guid) then
		addEvent(S.applyRename, 2000, guid)
		return
	end
	db.query("UPDATE `players` SET `name` = " .. db.escapeString(new) .. " WHERE `id` = " .. guid)
	kv.scoped(RENAMES):remove(tostring(guid))
	logger.info("[Spirebound] service: character {} is now called {}", guid, new)
end

local function useName(player, new)
	new = table.concat((function() local t = {} for w in (new or ""):gmatch("%S+") do t[#t + 1] = w end return t end)(), " ")
	local ok, why = SpireNames.checkCharacter(new)
	if not ok then
		return false, why
	end
	if new:lower() == player:getName():lower() then
		return false, "That is already your name."
	end
	local acc, now = player:getAccountId(), os.time()
	local held = S.hold(new)
	if S.heldFor(held, acc, now) then
		return false, "That name was given up less than 30 days ago and is still held for its old owner."
	end
	if nameTaken(new) then
		return false, "That name is already taken."
	end
	if not SpireShop.useCredit(acc, "service_name_change") then
		return false, "Your account has no name change. Buy one with !shop buy service_name_change."
	end
	local old, guid = player:getName(), player:getGuid()
	if held then -- taking back a name this account gave up: it is no longer held
		db.query("DELETE FROM `spirebound_name_holds` WHERE `name` = " .. db.escapeString(new))
	end
	db.query(string.format("REPLACE INTO `spirebound_name_holds` (`name`, `account_id`, `player_id`, `new_name`, `until`) VALUES (%s, %d, %d, %s, %d)",
		db.escapeString(old), acc, guid, db.escapeString(new), now + S.HOLD_DAYS * 86400))
	kv.scoped(RENAMES):set(tostring(guid), new)
	SpireSave.now("name change")
	logger.info("[Spirebound] service: {} renames to {}", old, new)
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "From now on you are " .. new .. ". You will be logged out for a moment while the "
		.. "tower writes your new name; log in again as " .. new .. ". Your old name is held for your account for 30 days.")
	addEvent(function(pid)
		local p = Player(pid)
		if p then
			p:remove()
		end
		addEvent(S.applyRename, 2000, guid)
	end, 1500, player:getId())
	return true
end

-- the other sex's citizen look, for a character with no class yet
local CITIZEN = { [0] = 136, [1] = 128 }

local function useSex(player)
	if not SpireShop.useCredit(player:getAccountId(), "service_change_sex") then
		return false, "Your account has no change of sex. Buy one with !shop buy service_change_sex."
	end
	local new = player:getSex() == PLAYERSEX_FEMALE and PLAYERSEX_MALE or PLAYERSEX_FEMALE
	player:setSex(new)
	if not ClassOutfits.give(player, false) then
		local o = player:getOutfit()
		o.lookType = CITIZEN[new]
		player:setOutfit(o)
	end
	SpireSave.now("change of sex")
	logger.info("[Spirebound] service: {} is now {}", player:getName(), new == PLAYERSEX_MALE and "male" or "female")
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Done: your character is now " .. (new == PLAYERSEX_MALE and "male" or "female") .. ".")
	return true
end

-- A class's faces for a sex: the approved class look first, then any face Jay picks later (ClassOutfits.EXTRA_FACES,
-- Q139: three face choices per class, waiting for his pick)
function S.faces(sex, vocBase)
	local out = {}
	local base = ClassOutfits.LOOKS[sex] and ClassOutfits.LOOKS[sex][vocBase]
	if base then
		table.insert(out, base)
	end
	for _, look in ipairs(((ClassOutfits.EXTRA_FACES or {})[sex] or {})[vocBase] or {}) do
		table.insert(out, look)
	end
	return out
end

local function useFace(player, n)
	local voc = player:getVocation()
	local faces = voc and S.faces(player:getSex(), voc:getBaseId()) or {}
	if #faces == 0 then
		return false, "Pick your class first: faces belong to a class's outfit."
	end
	n = tonumber(n)
	if not n or not faces[n] then
		return false, string.format("Say !service face <1-%d>. Your class has %d face%s to pick from.", #faces, #faces, #faces == 1 and "" or "s")
	end
	if not SpireShop.useCredit(player:getAccountId(), "service_new_face") then
		return false, "Your account has no new face. Buy one with !shop buy service_new_face."
	end
	if not player:hasOutfit(faces[n]) then
		player:addOutfit(faces[n])
	end
	local o = player:getOutfit()
	o.lookType = faces[n]
	player:setOutfit(o)
	player:kv():scoped("spirebound-class-outfit"):set("face", n)
	SpireSave.now("new face")
	logger.info("[Spirebound] service: {} picked face {}", player:getName(), n)
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Done: face " .. n .. " of your class.")
	return true
end

local function useSlot(player)
	local acc = player:getAccountId()
	if S.extras(acc).slots >= S.MAX_SLOTS then
		return false, "Your account already has four extra character slots, the most there can be."
	end
	if not SpireShop.useCredit(acc, "service_character_slot") then
		return false, "Your account has no extra character slot. Buy one with !shop buy service_character_slot."
	end
	addExtra(acc, "char_slots")
	logger.info("[Spirebound] service: account of {} has {} extra slots", player:getName(), S.extras(acc).slots)
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format("Your account can now hold %d characters. Make one on the website.",
		S.characterLimit(S.extras(acc).slots)))
	return true
end

-- the depot chest a character's town uses
function S.depotOf(player)
	local town = player:getTown()
	return player:getDepotChest(town and town:getId() or 1, true)
end

local function useChest(player)
	local acc = player:getAccountId()
	local have = S.extras(acc).chests
	if have >= S.MAX_CHESTS then
		return false, "Your account already has five extra depot chests, the most there can be."
	end
	local depot = S.depotOf(player)
	if not depot then
		return false, "Your depot could not be opened; try again at a depot."
	end
	if not SpireShop.useCredit(acc, "service_depot_chest") then
		return false, "Your account has no extra depot chest. Buy one with !shop buy service_depot_chest."
	end
	addExtra(acc, "depot_chests")
	local chest = Game.createItem(S.CHEST_ITEM, 1)
	chest:setCustomAttribute("sb_chest", have + 1)
	depot:addItemEx(chest, INDEX_WHEREEVER, FLAG_NOLIMIT)
	logger.info("[Spirebound] service: {} got depot chest {}", player:getName(), have + 1)
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "A new storage chest stands in your depot. It stays there: storage only.")
	return true
end

-- Does this cylinder sit inside a depot (the locker, the depot chest or its boxes)?
local DEPOT = { [3497] = true, [3498] = true, [3499] = true, [3500] = true }
function S.inDepot(cyl)
	local guard = 0
	while cyl and guard < 20 do
		guard = guard + 1
		if cyl.isItem and cyl:isItem() then
			local id = cyl:getId()
			if DEPOT[id] or id == ITEM_DEPOT or id == ITEM_LOCKER then
				return true
			end
		end
		if cyl.isPlayer and cyl:isPlayer() then
			return false
		end
		if not cyl.getParent then
			return false
		end
		cyl = cyl:getParent()
	end
	return false
end

local guard = EventCallback("SpireDepotChestStays")
function guard.playerOnMoveItem(player, item, count, fromPosition, toPosition, fromCylinder, toCylinder)
	if item:getCustomAttribute("sb_chest") and not S.inDepot(toCylinder) then
		player:sendCancelMessage("A Spire depot chest is storage only: it stays in your depot.")
		return false
	end
	return true
end
guard:register()

local function useGuildName(player, new)
	local g = player:getGuild()
	if not g then
		return false, "You are not in a guild."
	end
	if player:getGuildLevel() < 3 then
		return false, "Only the guild's leader can rename it."
	end
	new = table.concat((function() local t = {} for w in (new or ""):gmatch("%S+") do t[#t + 1] = w end return t end)(), " ")
	local ok, why = SpireNames.checkGuild(new)
	if not ok then
		return false, why
	end
	local q = db.storeQuery("SELECT `id` FROM `guilds` WHERE `name` = " .. db.escapeString(new))
	if q then
		Result.free(q)
		return false, "A guild already has that name."
	end
	if not SpireShop.useCredit(player:getAccountId(), "service_guild_name") then
		return false, "Your account has no guild name change. Buy one with !shop buy service_guild_name."
	end
	db.query("UPDATE `guilds` SET `name` = " .. db.escapeString(new) .. " WHERE `id` = " .. g:getId())
	logger.info("[Spirebound] service: guild {} renamed to {} by {}", g:getId(), new, player:getName())
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Your guild is now called " .. new .. ". Everyone sees the new name once every member has logged out and in again.")
	return true
end

local function goldHouseOf(player)
	for _, h in ipairs(Game.getHouses()) do
		if h:getOwnerGuid() == player:getGuid() and not SpireShop.SHOP_HOUSES[h:getName()] then
			return h
		end
	end
end

-- The free tiles of a house, nearest its door first
local function freeTiles(h)
	local exit, out = h:getExitPosition(), {}
	for _, t in ipairs(SpireServices.houseTiles(h)) do
		local items = t:getItems()
		if t:getGround() and (not items or #items == 0) and not t:getTopCreature() and not t:hasProperty(CONST_PROP_BLOCKSOLID) then
			table.insert(out, t:getPosition())
		end
	end
	table.sort(out, function(a, b) return a:getDistance(exit) < b:getDistance(exit) end)
	return out
end

-- Move a gold house's furniture into another house: each movable thing onto a free tile there (nearest the door
-- first); what finds no tile goes to the owner's depot inbox. Returns placed, sent.
function S.carryFurniture(from, to, player)
	local spots, placed, sent = freeTiles(to), 0, 0
	local things = {}
	for _, t in ipairs(SpireServices.houseTiles(from)) do
		for _, it in ipairs(t:getItems() or {}) do
			if it:getType():isMovable() then
				table.insert(things, it)
			end
		end
	end
	for _, it in ipairs(things) do
		local spot = table.remove(spots, 1)
		if spot and it:moveTo(spot) then
			placed = placed + 1
		else
			local inbox = player:getInbox()
			if inbox and it:moveTo(inbox) then
				sent = sent + 1
			end
		end
	end
	return placed, sent
end

local function useMove(player, name)
	local from = goldHouseOf(player)
	if not from then
		return false, "You own no gold house to move from."
	end
	local to
	for _, h in ipairs(Game.getHouses()) do
		if h:getName():lower() == (name or ""):lower() then
			to = h
		end
	end
	if not to then
		return false, "There is no house called " .. tostring(name) .. "."
	end
	if to:getId() == from:getId() then
		return false, "That is your house already."
	end
	local ok, why = S.moveCheck({ fromTier = SpirePortals.tierOf(from:getId()), toTier = SpirePortals.tierOf(to:getId()),
		fromFloor = SpireHouses.floorOfTown(from:getTown():getId()), toFloor = SpireHouses.floorOfTown(to:getTown():getId()),
		fromPrice = SpireHouses.housePrice(from), toPrice = SpireHouses.housePrice(to),
		toOwned = to:getOwnerGuid() ~= 0 or SpirePaid.record(to:getName()) ~= nil, toPaid = SpireShop.SHOP_HOUSES[to:getName()] ~= nil })
	if not ok then
		return false, why
	end
	if not SpireShop.useCredit(player:getAccountId(), "service_house_move") then
		return false, "Your account has no house move. Buy one with !shop buy service_house_move."
	end
	to:setHouseOwner(player:getGuid())
	local placed, sent = S.carryFurniture(from, to, player)
	from:setHouseOwner(0)
	-- the staff come along too
	local staff = SpireStaff.record(from:getId())
	if next(staff) then
		SpireStaff.setRecord(from:getId(), {})
		SpireStaff.despawnHouse(from:getId())
		for kind in pairs(staff) do
			SpireShop.addCredit(player:getAccountId(), SpireStaff.KINDS[kind].credit)
		end
	end
	SpireSave.now("house move")
	logger.info("[Spirebound] service: {} moved from {} to {} ({} placed, {} to the inbox)", player:getName(), from:getName(), to:getName(), placed, sent)
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format("You moved to %s. %d of your things were carried in%s.%s", to:getName(), placed,
		sent > 0 and string.format("; %d more wait in your depot inbox", sent) or "",
		next(staff) and " Your staff wait for you to place them again (!staff place)." or ""))
	return true
end

local USES = {
	name = useName, sex = useSex, face = useFace, slot = useSlot, chest = useChest, guildname = useGuildName, move = useMove,
}

local cmd = TalkAction("!service")
function cmd.onSay(player, words, param)
	local verb, rest = param:match("^%s*(%a+)%s*(.-)%s*$")
	local use = verb and USES[verb:lower()]
	if not use then
		local lines = { "Your account's services (buy more in the Spire Shop):" }
		for _, e in ipairs(SpireShop.catalog) do
			if e.kind == "service" then
				table.insert(lines, string.format("%s: %d", e.name, SpireShop.credits(player:getAccountId())[e.id] or 0))
			end
		end
		table.insert(lines, "")
		table.insert(lines, "!service name <New Name> | sex | face <n> | slot | chest | guildname <Name> | move <house name>")
		player:showTextDialog(2821, table.concat(lines, "\n"))
		return false
	end
	local ok, why = use(player, rest)
	if not ok then
		logger.info("[Spirebound] service: {} was refused '{}': {}", player:getName(), verb, why)
		player:sendCancelMessage(why)
	end
	return false
end
cmd:separator(" ")
cmd:groupType("normal")
cmd:register()

-- A character whose new name is still being written waits a moment before it can log in
local login = CreatureEvent("SpireServiceLogin")
function login.onLogin(player)
	if kv.scoped(RENAMES):get(tostring(player:getGuid())) then
		S.applyRename(player:getGuid())
		return false
	end
	return true
end
login:register()

local startup = GlobalEvent("SpireServicesStartup")
function startup.onStartup()
	S.ensureTables()
	return true
end
startup:register()
S.ensureTables()
