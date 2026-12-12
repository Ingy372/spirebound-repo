-- Guide Pell: the Arrival Yard guide. Explains the basics in plain words and answers where to hunt.
local npcName = "Guide Pell"
local npcType = Game.createNpcType(npcName)
local npcConfig = {}
npcConfig.name = npcName
npcConfig.description = "the guide of the Arrival Yard"
npcConfig.health = 100
npcConfig.maxHealth = npcConfig.health
npcConfig.walkInterval = 0
npcConfig.walkRadius = 0
npcConfig.outfit = { lookType = 2017, lookHead = 0, lookBody = 0, lookLegs = 0, lookFeet = 0, lookAddons = 0 }
npcConfig.flags = { floorchange = false }

local keywordHandler = KeywordHandler:new()
local npcHandler = NpcHandler:new(keywordHandler)
npcType.onThink = function(npc, interval) npcHandler:onThink(npc, interval) end
npcType.onAppear = function(npc, creature) npcHandler:onAppear(npc, creature) end
npcType.onDisappear = function(npc, creature) npcHandler:onDisappear(npc, creature) end
npcType.onMove = function(npc, creature, from, to) npcHandler:onMove(npc, creature, from, to) end
npcType.onSay = function(npc, creature, type, message) npcHandler:onSay(npc, creature, type, message) end
npcType.onCloseChannel = function(npc, player) npcHandler:onCloseChannel(npc, player) end

local ANSWERS = {
	-- FD1: the premise every new player meets in the Arrival Yard (lib/spirebound/first_climb.lua)
	{ { "wish", "summit", "spire", "tower", "why", "story" }, SpireFirstClimb.PREMISE .. " Archivist Maren, at the Monument in Hearthgate, tells the story of the first company that tried: the {first climb}." },
	{ { "fight", "fighting", "attack", "combat" }, "To attack, click the monster's name in the Battle List (Ctrl+B opens it), or right-click the monster and choose Attack. When it falls, right-click the body to loot. Your health is the red bar: when it runs low, drink a health potion or step back into the safe square here. Use the practice club in your hand until the Registrar gives you real gear." },
	{ { "skill", "skills", "sword", "bar" }, "Your weapon strikes on its own once you attack. Your spells sit on the action bar at the bottom of the screen, once the Registrar gives you a path: click one or press its key. Press J at any time to open the Journal: secrets, fishing, quests, tasks and the list of climbers." },
	{ { "spell", "spells", "magic" }, "Spells are learned on their own when you reach their level: no teacher, no cost. Your first attack spell comes the moment you choose your path, a healing spell at level #first_heal#. Say !spells to read your list." },
	{ { "gold", "money", "coin", "shop", "sell" }, "Monsters drop coins and gear. Sell gear to the merchants, keep coins safe with Banker Tolliver, buy potions from Alchemist Ivo and arrows from Fletcher Tamsin. Anything you want to sell to other climbers goes on the market in any depot." },
	{ { "quest", "quests", "mission" }, "Townsfolk ask for help: Captain Dorrow at Hearthgate's north gate, Hunter Brannoch in the Hunters' Hall, Vesper just south of the temple, Fisher Corwin on the river bank north-west of town and Miller Agna at the mill in Millcross. Say 'quest' to them and 'report' when you finish. A '!' on your minimap marks anyone with work for you, and the Journal (J) says how to find them." },
	{ { "death", "die", "dying" }, "On Normal, a death costs you nothing below level #free_death#. From level #free_death# it costs experience and can cost items, unless you wear the blessings Priest Odran sells. Hardcore costs more. In Death Game, a death at the hands of a monster ends the character for good. Choose carefully." },
	{ { "registrar", "mode", "normal", "hardcore", "path", "vocation" }, "Registrar Maelis waits at the end of the path. She will ask your path (Vanguard, Ranger, Arcanist or Mystic) and how hard you will live (Normal, Hardcore or Death Game). Then you are sent to Hearthgate." },
	{ { "house", "houses", "home" }, "Houses are for sale in Hearthgate, Millcross and beside the river. You need level #house#. Housewright Orla in Hearthgate sells furniture." },
	{ { "cook", "cooking", "food", "meal" }, "Don't just eat the meat you loot: cook it. Any fire will do, the Hearth in Hearthgate, a camp fire, an oven. Try ingredients together; a good meal makes you hit harder for half an hour. Innkeeper Roan knows more. Say !cooking." },
	{ { "season", "rewards", "reward" }, "Everything you do this season moves you along the Season Path: hunts, catches, tasks. Its rewards are free. Say !path to see them." },
	{ { "treasure", "map", "dig" }, "Monsters sometimes carry tattered treasure maps. Use one to read its clue, use it again inside the right ground to hear how close you are, then dig with a shovel from Merchant Wenna." },
	{ { "familiarity", "weapon" }, "The weapon Captain Dorrow gives you at level #weapon# learns your hand: every kill adds familiarity, up to 10. Say !upgrade to see how it's coming along." },
	{ { "title", "titles", "aura", "auras" }, "Titles and auras are earned, never bought: quests, bosses, rare catches. Say !title to wear a title above your name, !aura to light an aura." },
	{ { "arbiter", "ledger", "petition", "bug" }, "The Arbiter watches over the tower. Once it opens a page on you, !ledger shows what it has written. Found something broken, or a wish it should hear? Say !petition and one sentence." },
	{ { "walk", "move" }, "Click the ground to walk, or use the arrow keys. Hold Ctrl and click to look at things." },
}

local function creatureSayCallback(npc, player, type, msg)
	if not npcHandler:checkInteraction(npc, player) then
		return false
	end
	if SpireHunt and MsgContains(msg, "hunt") then
		npcHandler:say(SpireHunt.advice(player:getLevel()), npc, player)
		return true
	end
	if MsgContains(msg, "heal") or MsgContains(msg, "hurt") then
		if player:getLevel() < 10 then  -- newcomers can be patched up before they reach the temple (2026-11-12 playthrough)
			player:addHealth(player:getMaxHealth() - player:getHealth())
			player:getPosition():sendMagicEffect(CONST_ME_MAGIC_BLUE)
			npcHandler:say(SpireFacts.fill("There, good as new. Priest Odran in Hearthgate heals climbers for free until level #priest_heal#."), npc, player)
		else
			npcHandler:say("You have outgrown my bandages. Priest Odran in the Hearthgate temple can help you.", npc, player)
		end
		return true
	end
	if SpireQuests.talk(npc, npcHandler, player, msg, npcName) then
		return true
	end
	for _, row in ipairs(ANSWERS) do
		for _, word in ipairs(row[1]) do
			if MsgContains(msg, word) then
				npcHandler:say(SpireFacts.fill(row[2]), npc, player)
				return true
			end
		end
	end
	npcHandler:say("Ask me about the {wish}, {fighting}, {skills}, {spells}, {gold}, {quests}, {death}, {cooking}, the {season} rewards, {treasure} maps, {titles}, the {arbiter}, {registrar}, {house} or where to {hunt}.", npc, player)
	return true
end

local GREET = "Welcome, climber. I am Guide Pell. At the top of the Spire waits the Summit Wish, one wish for whoever reaches it, and you came to win it, like everyone here. Ask me about the {wish}. Walk the stone path east and each stop teaches one thing; click a gate to open it. Take on my {quest} to learn to fight, ask me to {heal} you, or ask about {skills}, {spells}, {gold}, {death} or where to {hunt}."
-- C3 (Claude's playtest 2026-11-25): back with First Blood done, "hi" got the plain greeting and nothing said "report"
local GREET_READY = "Back already, climber? Three rats down: say {report} and the reward is yours."
npcHandler:setMessage(MESSAGE_GREET, GREET)
npcHandler:setCallback(CALLBACK_GREET, function(npc, player)
	local q = SpireQuests.get("t1_1")
	npcHandler:setMessage(MESSAGE_GREET, (q and SpireQuests.state(player, q) == 2) and GREET_READY or GREET)
	return true
end)
npcHandler:setMessage(MESSAGE_FAREWELL, "Good luck, climber.")
npcHandler:setCallback(CALLBACK_MESSAGE_DEFAULT, creatureSayCallback)
npcHandler:addModule(FocusModule:new(), npcConfig.name, true, true, true)
npcType:register(npcConfig)
