-- Spirebound override of Canary's !sellhouse (server/core-overrides): paid houses (estates and Spire Manor) can never be
-- handed to another player, which would be real-money trading (DESIGN.md 7.3). Gold houses trade as in Tibia.
local sellHouse = TalkAction("!sellhouse")

function sellHouse.onSay(player, words, param)
	local tradePartner = Player(param)
	if not tradePartner or tradePartner == player then
		player:sendCancelMessage("Trade player not found.")
		return true
	end

	local house = player:getTile():getHouse()
	if not house then
		player:sendCancelMessage("You must stand in your house to initiate the trade.")
		return true
	end

	if SpireShop and SpireShop.SHOP_HOUSES[house:getName()] then
		player:sendCancelMessage(house:getName() .. " can't be sold or given to another player. You can trade up in the Spire Shop or hand it back (!house).")
		return true
	end

	-- exploit review 2026-12-23: Spire Manor's guest houses go with the manor (scripts/spirebound/guest_houses.lua puts a
	-- kept one back at the next restart, and a tenant only rents one): never sold for gold
	for _, id in ipairs(SpireGuest and SpireGuest.HOUSES or {}) do
		if house:getId() == id then
			player:sendCancelMessage(house:getName() .. " belongs to Spire Manor and can't be sold or given away.")
			return true
		end
	end

	local returnValue = house:startTrade(player, tradePartner)
	if returnValue ~= RETURNVALUE_NOERROR then
		player:sendCancelMessage(returnValue)
	end
	return true
end

if not configManager.getBoolean(configKeys.CYCLOPEDIA_HOUSE_AUCTION) then
	sellHouse:separator(" ")
	sellHouse:groupType("normal")
	sellHouse:register()
end
