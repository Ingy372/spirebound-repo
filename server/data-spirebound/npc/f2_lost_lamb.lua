-- The Lost Lamb (HL6, Floor 2's secret "Lost Lamb"): it bleats in the shepherds' fold on the eastern Downs. It walks
-- by itself (scripts/spirebound/floor2_secrets.lua moves it); it has nothing to say. GM note: never name it or its
-- fold where players read.
local npcName = "Lost Lamb"
local npcType = Game.createNpcType(npcName)
local npcConfig = {}
npcConfig.name = npcName
npcConfig.description = "a lost lamb, thin and bleating"
npcConfig.health = 100
npcConfig.maxHealth = npcConfig.health
npcConfig.walkInterval = 0
npcConfig.walkRadius = 0
npcConfig.outfit = { lookType = 14 }
npcConfig.flags = { floorchange = false }

local keywordHandler = KeywordHandler:new()
local npcHandler = NpcHandler:new(keywordHandler)
npcType.onThink = function(npc, interval) npcHandler:onThink(npc, interval) end
npcType.onAppear = function(npc, creature) npcHandler:onAppear(npc, creature) end
npcType.onDisappear = function(npc, creature) npcHandler:onDisappear(npc, creature) end
npcType.onMove = function(npc, creature, from, to) npcHandler:onMove(npc, creature, from, to) end
npcType.onSay = function(npc, creature, type, message) npcHandler:onSay(npc, creature, type, message) end
npcType.onCloseChannel = function(npc, player) npcHandler:onCloseChannel(npc, player) end

npcHandler:setMessage(MESSAGE_GREET, "Baaa?")
npcHandler:setMessage(MESSAGE_FAREWELL, "Baaa...")
npcHandler:setMessage(MESSAGE_WALKAWAY, "Baaa...")
npcHandler:addModule(FocusModule:new(), npcConfig.name, true, true, true)
npcType:register(npcConfig)
