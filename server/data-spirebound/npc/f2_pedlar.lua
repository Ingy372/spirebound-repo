-- Pedlar Ysolde (HL6, Floor 2's secret "Barn Pedlar"): she pays no rent and keeps her pitch behind the Highrest barn,
-- out of sight of the path. Placed at start-up by scripts/spirebound/floor2_secrets.lua; the first thing a player buys
-- from her records the secret (SpireFloor2Secrets.sold). GM note: never name her or her pitch where players read.
local npcName = "Pedlar Ysolde"
local npcType = Game.createNpcType(npcName)
local npcConfig = {}
npcConfig.name = npcName
npcConfig.description = "a pedlar with a pack as big as she is"
npcConfig.health = 100
npcConfig.maxHealth = npcConfig.health
npcConfig.walkInterval = 0
npcConfig.walkRadius = 0
npcConfig.outfit = { lookType = 136, lookHead = 78, lookBody = 58, lookLegs = 76, lookFeet = 115, lookAddons = 1 }
npcConfig.flags = { floorchange = false }
npcConfig.shop = {
	{ itemName = "torch", clientId = 2920, buy = 2 },
	{ itemName = "rope", clientId = 3003, buy = 50, sell = 15 },
	{ itemName = "shovel", clientId = 3457, buy = 50, sell = 8 },
	{ itemName = "ham", clientId = 3582, buy = 8 },
}

local keywordHandler = KeywordHandler:new()
local npcHandler = NpcHandler:new(keywordHandler)
npcType.onThink = function(npc, interval) npcHandler:onThink(npc, interval) end
npcType.onAppear = function(npc, creature) npcHandler:onAppear(npc, creature) end
npcType.onDisappear = function(npc, creature) npcHandler:onDisappear(npc, creature) end
npcType.onMove = function(npc, creature, from, to) npcHandler:onMove(npc, creature, from, to) end
npcType.onSay = function(npc, creature, type, message) npcHandler:onSay(npc, creature, type, message) end
npcType.onCloseChannel = function(npc, player) npcHandler:onCloseChannel(npc, player) end
npcType.onBuyItem = function(npc, player, itemId, subType, amount, ignore, inBackpacks, totalCost)
	local it = ItemType(itemId)
	if it and it:getWeight(amount) > player:getFreeCapacity() then
		player:sendCancelMessage("You can't carry that much. Make room or lighten your load first.")
		return
	end
	npc:sellItem(player, itemId, amount, subType, 0, false, inBackpacks)
	if SpireFloor2Secrets and SpireFloor2Secrets.sold then
		SpireFloor2Secrets.sold(player)
	end
end
npcType.onSellItem = function(npc, player, itemId, subtype, amount, ignore, name, totalCost)
	player:sendTextMessage(MESSAGE_TRADE, string.format("Sold %ix %s for %i gold.", amount, name, totalCost))
end
npcType.onCheckItem = function(npc, player, clientId, subType) end

keywordHandler:addKeyword({ "job" }, StdModule.say, { npcHandler = npcHandler, text = "Pedlar. I go where the coin is and leave before the rent is. Want a {trade}?" })
keywordHandler:addKeyword({ "rent" }, StdModule.say, { npcHandler = npcHandler, text = "Rent is for people with roofs. I have a barn wall and the sky." })
keywordHandler:addKeyword({ "barn" }, StdModule.say, { npcHandler = npcHandler, text = "The beasts don't mind me and the herders don't look round the back. Suits us all." })

npcHandler:setMessage(MESSAGE_GREET, "Well now. Nobody comes round the back of the barn unless they're looking. Want to {trade}?")
npcHandler:setMessage(MESSAGE_FAREWELL, "Off you go. You never saw me.")
npcHandler:setMessage(MESSAGE_WALKAWAY, "Mind the cliffs.")
npcHandler:setMessage(MESSAGE_SENDTRADE, "Torches, rope, a spade, a bite to eat. All a climber needs.")
npcHandler:addModule(FocusModule:new(), npcConfig.name, true, true, true)
npcType:register(npcConfig)
