-- House fixtures (DESIGN.md 7.5, roadmap 3.5):
--   !trophies           inside any house: the owner's Trophy Hall (bosses beaten, first date, kills)
--   !mannequin save|wear <number>   inside your house: store or put on an outfit (outfit, colours, addons, mount)
--   !pond               inside a house: the fish collection; !pond stock (owner) adds every fish kind you've caught
--   !pond bait          owner, once a day: worms bred by the pond
--   !pond fish          owner, once a day (Spire Manor): the best cooking fish the pond is stocked with
--   !garden             inside a house with a garden (Q186): its planters; owner: !garden plant <crop>, !garden pick
--   !warroom            inside a house owned by a guildmate: your guild's active wars
-- No workshop bench: struck (Jay, Q57 and Q185, "yes, same as last answer as well").

local function houseHere(player)
	local tile = Tile(player:getPosition())
	return tile and tile:getHouse()
end

local function ownerKv(house)
	return kv.scoped("player"):scoped(tostring(house:getOwnerGuid()))
end

local function isOwner(player, house)
	return SpirePaid.isOwner(player, house) -- a paid house: any character of the owning account
end

local trophies = TalkAction("!trophies")
function trophies.onSay(player, words, param)
	local house = houseHere(player)
	if not house or house:getOwnerGuid() == 0 then
		player:sendCancelMessage("Stand inside a house to see its Trophy Hall.")
		return false
	end
	if SpireHouseTier.of(house).room then
		player:sendCancelMessage("An inn room has no trophy stands. Rent a house for a Trophy Hall.")
		return false
	end
	-- each tier has so many trophy stands (DESIGN.md 7.6): a house 2, mansions and estates 6, the manor a whole gallery
	local lines = SpireHouseTier.onStands(SpireHouses.trophyLines(SpireHouses.trophiesOf(house:getOwnerGuid())), SpireHouseTier.of(house).stands)
	player:showTextDialog(2821, "Trophy Hall of " .. house:getName() .. "\n\n" .. (#lines > 0 and table.concat(lines, "\n") or "No bosses beaten yet."))
	return false
end
trophies:separator(" ")
trophies:groupType("normal")
trophies:register()

function SpireHouses.trophiesOf(guid)
	local store = kv.scoped("player"):scoped(tostring(guid)):scoped("spirebound-trophies")
	local out = {}
	for _, boss in ipairs(store:keys() or {}) do
		out[boss] = store:get(boss)
	end
	return out
end

local mannequin = TalkAction("!mannequin")
function mannequin.onSay(player, words, param)
	local house = houseHere(player)
	if not house or not isOwner(player, house) then
		player:sendCancelMessage("Mannequins stand in your own house.")
		return false
	end
	local action, slot = param:lower():match("(%a+)%s*(%d*)")
	slot = tonumber(slot) or 1
	local slots = SpireHouseTier.of(house).mannequins -- DESIGN.md 7.6: a house 1, mansions and estates 3, the manor 10
	if slots == 0 then
		player:sendCancelMessage("An inn room has no mannequin. Rent a house for one.")
		return false
	end
	if slot < 1 or slot > slots then
		player:sendCancelMessage(slots == 1 and "Mannequin 1." or "Mannequins 1 to " .. slots .. ".")
		return false
	end
	local store = player:kv():scoped("spirebound-mannequins")
	if action == "save" then
		local o = player:getOutfit()
		store:set(tostring(slot), { lookType = o.lookType, lookHead = o.lookHead, lookBody = o.lookBody, lookLegs = o.lookLegs,
			lookFeet = o.lookFeet, lookAddons = o.lookAddons, lookMount = o.lookMount or 0 })
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Mannequin " .. slot .. " now wears your outfit.")
	elseif action == "wear" then
		local o = store:get(tostring(slot))
		if not o then
			player:sendCancelMessage("Mannequin " .. slot .. " is bare.")
			return false
		end
		if not player:hasOutfit(o.lookType, o.lookAddons) then
			player:sendCancelMessage("You no longer have that outfit.")
			return false
		end
		player:setOutfit(o)
		player:getPosition():sendMagicEffect(CONST_ME_MAGIC_BLUE)
	else
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, SpireHouseTier.mannequinHelp(slots))
	end
	return false
end
mannequin:separator(" ")
mannequin:groupType("normal")
mannequin:register()

local pond = TalkAction("!pond")
function pond.onSay(player, words, param)
	local house = houseHere(player)
	if not house or house:getOwnerGuid() == 0 then
		player:sendCancelMessage("Stand inside a house to see its pond.")
		return false
	end
	local store = ownerKv(house):scoped("spirebound-pond")
	local stocked = store:get("fish") or {}
	local p = param:lower()
	-- (exploit review 2026-12-23: "fish" too: a pond stocked in a manor, then refunded, fed a cooking fish a day into
	-- any later house of the same owner)
	if (p == "stock" or p == "bait" or p == "fish") and not SpireHouseTier.of(house).pond then
		player:sendCancelMessage("This house has no fish pond. (Spire Manor has one on its roof garden.)")
		return false
	end
	if p == "stock" then
		if not isOwner(player, house) then
			player:sendCancelMessage("Only the owner stocks the pond.")
			return false
		end
		local log = SpireFishing.log(player)
		local added = 0
		for _, floorTable in pairs(SpireFishing.tables) do
			for _, f in ipairs(floorTable) do
				if not f.junk and not f.treasure and (log:get(f.id) or { count = 0 }).count > 0 and not stocked[f.id] then
					stocked[f.id] = f.name
					added = added + 1
				end
			end
		end
		store:set("fish", stocked)
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, added > 0 and ("You released " .. SpireWords.count(added, "new kind", "new kinds") .. " of fish into your pond.") or "Your pond already has every kind you've caught.")
	elseif p == "fish" then
		if not isOwner(player, house) then
			player:sendCancelMessage("Only the owner nets the pond's fish.")
			return false
		end
		local item = SpireGarden.pondFish(stocked)
		if not item then
			player:sendCancelMessage("Stock the pond first: '!pond stock' adds every fish kind you've caught.")
			return false
		end
		local today = SpireGarden.dayNumber()
		if store:get("fishDay") == today then
			player:sendCancelMessage("You have netted today's fish. The pond has another after the morning server save.")
			return false
		end
		if not player:addItem(item, 1) then
			player:sendCancelMessage("Make room in your backpack first.")
			return false
		end
		store:set("fishDay", today)
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "You net a fish from the pond: " .. ItemType(item):getName() .. ".")
	elseif p == "bait" then
		if not isOwner(player, house) then
			player:sendCancelMessage("Only the owner collects bait.")
			return false
		end
		local kinds = 0
		for _ in pairs(stocked) do
			kinds = kinds + 1
		end
		local today = math.floor(os.time() / 86400)
		local n = SpireHouses.pondBait(kinds, store:get("baitDay"), today)
		if n == 0 then
			player:sendCancelMessage("The pond has no more bait today.")
			return false
		end
		store:set("baitDay", today)
		player:addItem(SpireFishing.WORM, n)
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "You collect " .. SpireWords.count(n, "worm", "worms") .. " from the pond's edge.")
	else
		local names = {}
		for _, name in pairs(stocked) do
			table.insert(names, name)
		end
		table.sort(names)
		player:showTextDialog(2821, "The pond of " .. house:getName() .. "\n\n" .. (#names > 0 and table.concat(names, "\n") or "Empty. The owner can '!pond stock' every fish kind they've caught.")
			.. "\n\nOwner: '!pond bait' once a day for worms, and '!pond fish' once a day for a fish to cook.")
	end
	return false
end
pond:separator(" ")
pond:groupType("normal")
pond:register()

-- !garden (roadmap HB6b; Jay, Q186): a few planters in the better houses. A seed (15 gold) grows into one cooking
-- ingredient 20 hours later. The planters belong to the house's owner (any character of a paid house's account).
local garden = TalkAction("!garden")
function garden.onSay(player, words, param)
	local house = houseHere(player)
	if not house or house:getOwnerGuid() == 0 then
		player:sendCancelMessage("Stand inside a house to see its garden.")
		return false
	end
	local beds = SpireGarden.planters(SpirePortals.tierOf(house:getId()))
	if beds == 0 then
		player:sendCancelMessage("This house has no garden. Estates, grand gold mansions and Spire Manor have one.")
		return false
	end
	local store = ownerKv(house):scoped("spirebound-garden")
	local now = os.time()
	local action, rest = (param or ""):lower():match("^%s*(%a*)%s*(.-)%s*$")
	if action == "plant" or action == "pick" then
		if not isOwner(player, house) then
			player:sendCancelMessage("Only the owner tends the garden.")
			return false
		end
	end
	if action == "plant" then
		local crop = SpireGarden.crop(rest)
		if not crop then
			player:sendCancelMessage("Plant what? !garden plant truffle, herb, berry or honeycomb.")
			return false
		end
		local free
		for i = 1, beds do
			if SpireGarden.state(store:get(tostring(i)), now) == "empty" then
				free = i
				break
			end
		end
		if not free then
			player:sendCancelMessage("Every planter is in use. Pick what is ripe first.")
			return false
		end
		if not player:removeMoneyBank(SpireGarden.SEED_GOLD) then
			player:sendCancelMessage("A seed costs " .. SpireGarden.SEED_GOLD .. " gold.")
			return false
		end
		store:set(tostring(free), { crop = crop.key, at = now })
		player:getPosition():sendMagicEffect(CONST_ME_SMALLPLANTS)
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "You plant " .. crop.one .. " in planter " .. free .. " for " .. SpireGarden.SEED_GOLD .. " gold. It is ripe in 20 hours.")
	elseif action == "pick" then
		local got = 0
		for i = 1, beds do
			local bed = store:get(tostring(i))
			if SpireGarden.state(bed, now) == "ripe" then
				local crop = SpireGarden.crop(bed.crop)
				if not crop or not player:addItem(crop.item, 1) then
					break
				end
				store:remove(tostring(i))
				got = got + 1
			end
		end
		if got == 0 then
			player:sendCancelMessage("Nothing is ripe yet (or your backpack is full).")
			return false
		end
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "You pick " .. SpireWords.count(got, "ripe crop", "ripe crops") .. " from the garden.")
	else
		local lines = {}
		for i = 1, beds do
			local bed = store:get(tostring(i))
			local st, left = SpireGarden.state(bed, now)
			local crop = bed and SpireGarden.crop(bed.crop)
			if st == "empty" then
				table.insert(lines, "Planter " .. i .. ": empty")
			elseif st == "growing" then
				table.insert(lines, "Planter " .. i .. ": " .. (crop and crop.one or "?") .. ", ripe in " .. SpireWords.count(math.ceil(left / 3600), "hour", "hours"))
			else
				table.insert(lines, "Planter " .. i .. ": " .. (crop and crop.one or "?") .. ", ripe")
			end
		end
		player:showTextDialog(2821, "The garden of " .. house:getName() .. "\n\n" .. table.concat(lines, "\n")
			.. "\n\nOwner: '!garden plant <crop>' (truffle, herb, berry or honeycomb; a seed costs " .. SpireGarden.SEED_GOLD
			.. " gold), ripe 20 hours later; '!garden pick' takes everything ripe.")
	end
	return false
end
garden:separator(" ")
garden:groupType("normal")
garden:register()

local warroom = TalkAction("!warroom")
function warroom.onSay(player, words, param)
	local house = houseHere(player)
	local guild = player:getGuild()
	if not guild then
		player:sendCancelMessage("You are not in a guild.")
		return false
	end
	local ownerGuild = 0
	if house and house:getOwnerGuid() > 0 then
		local g = db.storeQuery("SELECT `guild_id` FROM `guild_membership` WHERE `player_id` = " .. house:getOwnerGuid())
		if g then
			ownerGuild = Result.getNumber(g, "guild_id")
			Result.free(g)
		end
	end
	if ownerGuild ~= guild:getId() then
		player:sendCancelMessage("The war board hangs in your guild's houses (a house owned by a guildmate).")
		return false
	end
	local lines = {}
	local q = db.storeQuery("SELECT `name1`, `name2`, `status`, `started`, `ended` FROM `guild_wars` WHERE (`guild1` = " .. guild:getId() .. " OR `guild2` = " .. guild:getId() .. ") AND `status` IN (0, 1) ORDER BY `started` DESC LIMIT 20")
	if q then
		repeat
			local status = Result.getNumber(q, "status") == 1 and "at war" or "declared, waiting for an answer"
			table.insert(lines, string.format("%s vs %s - %s", Result.getString(q, "name1"), Result.getString(q, "name2"), status))
		until not Result.next(q)
		Result.free(q)
	end
	player:showTextDialog(2821, "War Room of " .. guild:getName() .. "\n\n" .. (#lines > 0 and table.concat(lines, "\n") or "No wars. Guildwarden Sela in Hearthgate handles declarations."))
	return false
end
warroom:separator(" ")
warroom:groupType("normal")
warroom:register()
