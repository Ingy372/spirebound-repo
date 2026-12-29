-- Doorwarden Elka: the room between the Proving and Hearthgate (Jay, 2026-12-28: "players should be teleported a few
-- seconds after killing bramblejaw into a lone room with the npc. they will give congrats, offer the quest, ask if the
-- player has any last questions"). She speaks first when a climber arrives (scripts/spirebound/tour.lua).
local npcName = "Doorwarden Elka"
local npcType = Game.createNpcType(npcName)
local npcConfig = {}
npcConfig.name = npcName
npcConfig.description = "the keeper of the door to Hearthgate"
npcConfig.health = 100
npcConfig.maxHealth = npcConfig.health
npcConfig.walkInterval = 0
npcConfig.walkRadius = 0
npcConfig.outfit = { lookType = 136, lookHead = 58, lookBody = 87, lookLegs = 94, lookFeet = 115, lookAddons = 0 } -- (a townswoman until she has a look of her own: ART_REQUESTS.md)
npcConfig.flags = { floorchange = false }

local keywordHandler = KeywordHandler:new()
local npcHandler = NpcHandler:new(keywordHandler)
npcType.onThink = function(npc, interval) npcHandler:onThink(npc, interval) end
npcType.onAppear = function(npc, creature) npcHandler:onAppear(npc, creature) end
npcType.onDisappear = function(npc, creature) npcHandler:onDisappear(npc, creature) end
npcType.onMove = function(npc, creature, from, to) npcHandler:onMove(npc, creature, from, to) end
npcType.onSay = function(npc, creature, type, message) npcHandler:onSay(npc, creature, type, message) end
npcType.onCloseChannel = function(npc, player) npcHandler:onCloseChannel(npc, player) end

-- Her lines have their Portuguese and Spanish in tools/i18n_tour.py.
local SAY = {
	WON = "You beat Bramblejaw, |PLAYERNAME|! I heard the squeal from here. I'm Elka, and I keep the door between this cellar and Hearthgate. Before you go up, take my {tour} of the town: everyone worth knowing, and a first hunt at the end. Or ask me {questions}.",
	SKIPPED = "Hello, |PLAYERNAME|. I'm Elka, and I keep the door between this cellar and Hearthgate. Before you go up, take my {tour} of the town: everyone worth knowing, and a first hunt at the end. Or ask me {questions}.",
	OFFER = "Ten people in Hearthgate, a short word with each. The last is Taskmaster Rhen, who gives you your first hunt and tells you the way. Reward: 200 gold, 300 experience. Say {yes} or {no}.",
	YES = "Good choice. The list is in your quest log and they're all marked on your map. Any last {questions}? If not, walk into the blue portal, or say {ready}.",
	NO = "As you like. If you change your mind, say tour to any shopkeeper on the west avenue. Any last {questions}? If not, walk into the blue portal, or say {ready}.",
	HAVE = "You have the tour already: the list is in your quest log. Any last {questions}? If not, walk into the blue portal, or say {ready}.",
	QUESTIONS = "Ask away: how to make {money}, what comes {after} the tour, where to {hunt}, how to get better {gear}, your {spells}, what happens if you {die}, whether other {players} can attack you, finding a {party}, or how to get {help} later.",
	READY = "Up you go, then. Good climbing!",
}
-- the last questions: the words that ask one, and the answer
local FAQ = {
	{ { "money", "gold", "rich", "sell" }, "Kill, loot, sell. Trader Osric buys what monsters drop, Taskmaster Rhen pays for tasks, and the first three you hand in each day pay the most. Quests pay well too. Keep what you can't use for the market in the depot: other players may want it." },
	{ { "after", "next", "then what", "first quest" }, "Finish your rats, hand the task in to Rhen and take another. Then ask Archivist Maren about the First Climb, the story of this floor. In the end you gather a party, beat this floor's guardian, and climb to the next. Your Journal, the J key, always shows your next step." },
	{ { "hunt", "level", "experience", "where" }, "Type !hunt at any time: it names the best grounds for your level and how to walk there. Start with the Ratwarren, then Toad Pond east of town. If a place hurts too much, leave. It will still be there next level." },
	{ { "gear", "weapon", "armor", "armour", "upgrade" }, "Wear what drops if it's better than yours, and look in at Hesta and Garrick. Captain Dorrow gives you a free barracks weapon once you've grown a little. After that Hearth Shards make it stronger: type !upgrade to see what you need next." },
	{ { "spell", "spells", "magic" }, "Nobody sells spells here: you learn each one the moment you reach its level. Type !spells for your whole list, and drag the ones you like onto the action bar. Spells get stronger the more you cast them." },
	{ { "die", "death", "dying", "dead" }, "You wake up beside the Hearthstone. On a Normal climb your first levels are forgiven: you lose nothing. Later you lose some experience and may drop items, so type !bless before a hard hunt. Hardcore costs more, and in the Death Game death is final." },
	{ { "player", "players", "pvp", "safe" }, "Not in town, and not in the training grounds around it. Further out, stronger climbers can fight each other, and there is a price on those who hunt the weak. Type !pvp to see the rules that hold for you." },
	{ { "party", "group", "friend", "friends" }, "The best grounds and every big boss need a group. Type !lfg to look for one, or right-click someone and invite them. Kills made together near each other count for everyone's tasks and quests." },
	{ { "help", "lost", "command", "commands" }, "Three things to remember: the J key opens your Journal, !hunt tells you where to go, and !guide is a letter with your first steps. And most people in town answer if you say hi." },
}

local offered = {}
SpireCleanup.add(function(pid) offered[pid] = nil end)

local function creatureSayCallback(npc, player, type, msg)
	if not npcHandler:checkInteraction(npc, player) then
		return false
	end
	local pid, lower = player:getId(), msg:lower()
	local state = SpireTownTour.state(player)
	if offered[pid] and MsgContains(lower, "yes") then
		offered[pid] = nil
		if state < 1 then
			SpireTownTour.start(player)
		end
		npcHandler:say(SAY.YES, npc, player)
		return true
	end
	if offered[pid] and lower == "no" then
		offered[pid] = nil
		npcHandler:say(SAY.NO, npc, player)
		return true
	end
	if MsgContains(lower, "ready") or MsgContains(lower, "leave") or MsgContains(lower, "hearthgate") then
		npcHandler:say(SAY.READY, npc, player)
		addEvent(function()
			local p = Player(pid)
			if p and SpireTownTour.inRoom(p:getPosition()) then
				SpireTownTour.leave(p)
			end
		end, 2000)
		return true
	end
	if MsgContains(lower, "question") or MsgContains(lower, "questions") then
		npcHandler:say(SAY.QUESTIONS, npc, player)
		return true
	end
	for _, row in ipairs(FAQ) do
		for _, word in ipairs(row[1]) do
			if MsgContains(lower, word) then
				npcHandler:say(row[2], npc, player)
				return true
			end
		end
	end
	if MsgContains(lower, "tour") or MsgContains(lower, "quest") or MsgContains(lower, "yes") then
		if state >= 1 then
			npcHandler:say(SAY.HAVE, npc, player)
		else
			offered[pid] = true
			npcHandler:say(SAY.OFFER, npc, player)
		end
		return true
	end
	npcHandler:say(SAY.QUESTIONS, npc, player)
	return true
end

npcHandler:setMessage(MESSAGE_GREET, SAY.SKIPPED)
npcHandler:setMessage(MESSAGE_FAREWELL, "Good climbing.")
npcHandler:setCallback(CALLBACK_GREET, function(npc, player)
	npcHandler:setMessage(MESSAGE_GREET, SpireProving.done(player) and SAY.WON or SAY.SKIPPED)
	return true
end)
npcHandler:setCallback(CALLBACK_MESSAGE_DEFAULT, creatureSayCallback)
npcHandler:addModule(FocusModule:new(), npcConfig.name, true, true, true)
npcType:register(npcConfig)

SpireTownTour.elka = npcHandler -- so she can speak first (scripts/spirebound/tour.lua)
