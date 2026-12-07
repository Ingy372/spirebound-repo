-- Harbour-master Corlo: waits for floor 4's boats (roadmap FU2/FU3; docs/superpowers/specs/2026-12-07-teasers-and-countdown-design.md).
-- Talk in lib/spirebound/teasers.lua. Placed by the map builder once its place in Hearthgate is built (shared notes: fu2-map-request.md).
local npcName = "Harbour-master Corlo"
local npcType = Game.createNpcType(npcName)
local npcConfig = {}
npcConfig.name = npcName
npcConfig.description = "the harbour-master of a harbour with no boats"
npcConfig.health = 100
npcConfig.maxHealth = npcConfig.health
npcConfig.walkInterval = 0
npcConfig.walkRadius = 0
local l = { 129, 86, 87, 116, 95, 0 } -- a Tibia outfit as a placeholder (own art wished for in ART_REQUESTS.md)
npcConfig.outfit = { lookType = l[1], lookHead = l[2], lookBody = l[3], lookLegs = l[4], lookFeet = l[5], lookAddons = l[6] }
npcConfig.flags = { floorchange = false }

local keywordHandler = KeywordHandler:new()
local npcHandler = NpcHandler:new(keywordHandler)
npcType.onThink = function(npc, interval) npcHandler:onThink(npc, interval) end
npcType.onAppear = function(npc, creature) npcHandler:onAppear(npc, creature) end
npcType.onDisappear = function(npc, creature) npcHandler:onDisappear(npc, creature) end
npcType.onMove = function(npc, creature, from, to) npcHandler:onMove(npc, creature, from, to) end
npcType.onSay = function(npc, creature, type, message) npcHandler:onSay(npc, creature, type, message) end
npcType.onCloseChannel = function(npc, player) npcHandler:onCloseChannel(npc, player) end

local function creatureSayCallback(npc, player, type, msg)
	if not npcHandler:checkInteraction(npc, player) then
		return false
	end
	return SpireTeasers.talk(npc, npcHandler, player, msg, npcName)
end

npcHandler:setMessage(MESSAGE_GREET, SpireTeasers.TEXT.harbour.greet)
npcHandler:setMessage(MESSAGE_FAREWELL, "Fair winds, wherever you find them.")
npcHandler:setCallback(CALLBACK_MESSAGE_DEFAULT, creatureSayCallback)
npcHandler:addModule(FocusModule:new(), npcConfig.name, true, true, true)
npcType:register(npcConfig)
