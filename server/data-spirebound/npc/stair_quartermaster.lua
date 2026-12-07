-- Quartermaster Reyne: runs the stair camp (fu3) (roadmap FU2/FU3; docs/superpowers/specs/2026-12-07-teasers-and-countdown-design.md).
-- Talk in lib/spirebound/stair_camp.lua. Placed by the map builder once its place in Hearthgate is built (shared notes: fu2-map-request.md).
local npcName = "Quartermaster Reyne"
local npcType = Game.createNpcType(npcName)
local npcConfig = {}
npcConfig.name = npcName
npcConfig.description = "the quartermaster of the Stair Camp"
npcConfig.health = 100
npcConfig.maxHealth = npcConfig.health
npcConfig.walkInterval = 0
npcConfig.walkRadius = 0
local l = { 131, 95, 59, 76, 76, 0 } -- a Tibia outfit as a placeholder (own art wished for in ART_REQUESTS.md)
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
	if SpireDusk and (SpireDusk.writTalk(npc, npcHandler, player, msg) or SpireDusk.errandTalk(npc, npcHandler, player, msg, npcName)) then
		return true -- Dusk writs and the last story's report (lib/spirebound/dusk.lua)
	end
	return SpireCamp.talk(npc, npcHandler, player, msg)
end

npcHandler:setMessage(MESSAGE_GREET, "Stair Camp, |PLAYERNAME|. Quartermaster Reyne. Ask about the {camp}, hand in {supplies} or {shards}, bring a scouting {report}, or from level 30 buy a {dusk} writ.")
npcHandler:setMessage(MESSAGE_FAREWELL, "The stair won't take itself. Back to it.")
npcHandler:setCallback(CALLBACK_MESSAGE_DEFAULT, creatureSayCallback)
npcHandler:addModule(FocusModule:new(), npcConfig.name, true, true, true)
npcType:register(npcConfig)
