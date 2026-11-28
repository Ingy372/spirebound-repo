-- Spirebound override of Canary's !buyhouse: adds the head-start rule. (server/core-overrides)
local buyHouse = TalkAction("!buyhouse")

function buyHouse.onSay(player, words, param)
	local housePrice = configManager.getNumber(configKeys.HOUSE_PRICE_PER_SQM)
	if housePrice == -1 then
		return true
	end

	if not player:isPremium() then
		player:sendCancelMessage("You need a premium account.")
		return true
	end

	local houseBuyLevel = configManager.getNumber(configKeys.HOUSE_BUY_LEVEL)
	if player:getLevel() < houseBuyLevel then
		player:sendCancelMessage("You need to be level " .. houseBuyLevel .. " to buy a house.")
		return true
	end

	local position = player:getPosition()
	position:getNextPosition(player:getDirection())

	local tile = Tile(position)
	local house = tile and tile:getHouse()
	local playerPos = player:getPosition()
	local houseEntry = house and house:getExitPosition()

	if not house or playerPos ~= houseEntry then
		player:sendCancelMessage("You have to be looking at the door of the house you would like to buy.")
		return true
	end

	if house:getOwnerGuid() > 0 then
		player:sendCancelMessage("This house already has an owner.")
		return true
	end

	-- Spirebound: some houses come only from the shop (Spire Manor)
	if SpireShop and SpireShop.SHOP_HOUSES[house:getName()] then
		player:sendCancelMessage(house:getName() .. " can't be bought with gold. Its deed is sold in the Spire Shop (!shop).")
		return true
	end

	-- one gold house per character; the account's paid house (estate or manor) does not count (DESIGN.md 7.3)
	for _, h in ipairs(Game.getHouses()) do
		if h:getOwnerGuid() == player:getGuid() and not SpireShop.SHOP_HOUSES[h:getName()] then
			player:sendCancelMessage("You already own " .. h:getName() .. ": a character can own one gold house.")
			return true
		end
	end

	if house:hasItemOnTile() then
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "You cannot buy this house, as there are items inside it. Please, contact an administrator.")
		return true
	end

	-- Spirebound head start (DESIGN.md 7.4): first clearers get the new district for an hour
	local townId = house:getTown():getId()
	local okHs, whyHs = SpireHouses.headStartAllows(SpireHouses.headStartRecord(townId), player:getName(), os.time())
	if not okHs then
		player:sendCancelMessage(whyHs)
		return true
	end

	local price = SpireHouses.housePrice(house) -- R10c: dearer on higher floors; gold mansions from the housing ladder
	if not player:removeMoneyBank(price) then
		player:sendCancelMessage("You do not have enough money.")
		return true
	end
	metrics.addCounter("balance_decrease", price, {
		player = player:getName(),
		context = "house_purchase",
	})

	house:setHouseOwner(player:getGuid())
	SpireHouses.noteHeadStartSale(townId)
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "You have successfully bought this house, be sure to have the money for the rent in the bank.")
	local houseSpells = { "House Door List", "House Guest List", "House Kick", "House Subowner List" }
	local learnedSpells = {}

	for i = 1, #houseSpells do
		local spellName = houseSpells[i]
		if not player:hasLearnedSpell(spellName) then
			player:learnSpell(spellName)
			table.insert(learnedSpells, spellName)
		end
	end
	return true
end

if not configManager.getBoolean(configKeys.CYCLOPEDIA_HOUSE_AUCTION) then
	buyHouse:separator(" ")
	buyHouse:groupType("normal")
	buyHouse:register()
end
