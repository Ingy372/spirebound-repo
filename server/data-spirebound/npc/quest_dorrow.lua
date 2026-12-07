-- Captain Dorrow: story quest giver (lib/spirebound/quests.lua).
local npcName = "Captain Dorrow"
local npcType = Game.createNpcType(npcName)
local npcConfig = {}
npcConfig.name = npcName
npcConfig.description = "the captain of the north gate"
npcConfig.health = 100
npcConfig.maxHealth = npcConfig.health
npcConfig.walkInterval = 0
npcConfig.walkRadius = 0
local l = { 2024, 0, 0, 0, 0, 0 } -- own look (Jay approved 2026-11-26)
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
	if SpireCompany and SpireCompany.npcTalk(npc, npcHandler, player, msg, npcName) then
		return true -- the Company Board (finding a group)
	end
	SpireQuests.talk(npc, npcHandler, player, msg, npcName)
	return true
end

npcHandler:setMessage(MESSAGE_GREET, SpireFacts.fill("Halt, |PLAYERNAME|. Hearthgate's north gate. Climbers of level #weapon# can ask me for a {weapon} from the barracks. For honest work, ask about a {quest}. {Report} when it's done."))
npcHandler:setMessage(MESSAGE_FAREWELL, "Safe travels.")
npcHandler:setCallback(CALLBACK_MESSAGE_DEFAULT, creatureSayCallback)
npcHandler:addModule(FocusModule:new(), npcConfig.name, true, true, true)
npcType:register(npcConfig)
