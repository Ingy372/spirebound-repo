-- Spirebound override of Canary's !leavehouse (server/core-overrides): a paid house (estate or Spire Manor) is handed
-- back at once, for no coins (DESIGN.md 7.3: refunds go through !house refund); any character of the owning account may.
local leaveHouse = TalkAction("!leavehouse")

function leaveHouse.onSay(player, words, param)
	local playerPosition = player:getPosition()
	local playerTile = Tile(playerPosition)
	local house = playerTile and playerTile:getHouse()
	if not house then
		player:sendCancelMessage("You are not inside a house.")
		playerPosition:sendMagicEffect(CONST_ME_POFF)
		return true
	end

	if SpireShop and SpireShop.SHOP_HOUSES[house:getName()] then
		if not SpirePaid.isOwner(player, house) then
			player:sendCancelMessage("You are not the owner of this house.")
			return true
		end
		SpirePaid.release(house:getName(), "left by " .. player:getName())
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "You handed " .. house:getName() .. " back. It is on sale again. (Within 72 hours of buying, !house refund returns its coins instead.)")
		return true
	end

	if house:getOwnerGuid() ~= player:getGuid() then
		player:sendCancelMessage("You are not the owner of this house.")
		playerPosition:sendMagicEffect(CONST_ME_POFF)
		return true
	end

	if house:hasNewOwnership() then
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "You cannot leave this house. Ownership is already scheduled to be transferred upon the next server restart.")
		playerPosition:sendMagicEffect(CONST_ME_POFF)
		return true
	end

	-- Move hireling back to lamp
	local tiles = house:getTiles()
	if tiles then
		for i, tile in pairs(tiles) do
			if tile then
				local position = Position(tile:getPosition())
				local hireling = getHirelingByPosition(position)
				if hireling then
					hireling:returnToLamp(player:getGuid())
				end
			end
		end
	end

	-- CR5 O3 case 6 (2026-12-21): Canary only marked the house for a new owner at the next restart, and after that
	-- restart everything inside was still lying in it, for the next buyer. The house is handed back at once instead, as
	-- a paid house is: the engine moves what is inside to the leaver's depot (inbox) as it changes the owner.
	house:setHouseOwner(0)
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "You have left your house. What was inside is waiting in your depot's inbox.")
	playerPosition:sendMagicEffect(CONST_ME_POFF)
	return true
end

if not configManager.getBoolean(configKeys.CYCLOPEDIA_HOUSE_AUCTION) then
	leaveHouse:separator(" ")
	leaveHouse:groupType("normal")
	leaveHouse:register()
end
