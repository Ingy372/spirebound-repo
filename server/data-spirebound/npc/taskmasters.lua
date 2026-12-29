-- Every floor's taskmaster (Jay, 2026-11-13): the same task menu everywhere, each with its own floor's monsters.
-- Saying hi (or "tasks") opens the task window in the client; the chat words still work as a fallback.
-- Names and the rules: lib/spirebound/tasks.lua. Map placement: maps/layout_floor1.py, maps/layout_floor.py.
local LOOKS = {
	{ lookType = 129, lookHead = 115, lookBody = 76, lookLegs = 76, lookFeet = 115, lookAddons = 2 },
	{ lookType = 134, lookHead = 78, lookBody = 58, lookLegs = 58, lookFeet = 95, lookAddons = 1 },
	{ lookType = 137, lookHead = 95, lookBody = 76, lookLegs = 114, lookFeet = 115, lookAddons = 1 },
}

-- looks of our own (PL5), by floor; the floors not listed keep LOOKS
local OWN = {
	[2] = { lookType = 2066, lookHead = 0, lookBody = 0, lookLegs = 0, lookFeet = 0, lookAddons = 0 },
	[1] = { lookType = 2034, lookHead = 0, lookBody = 0, lookLegs = 0, lookFeet = 0, lookAddons = 0 },
}

-- each taskmaster's own answer to "job" (Floor 2 first walk, 2026-12-08: Doral had none)
local JOBS = {
	[1] = "I keep the Hearth's task board: who hunts what, and who gets paid for it.",
	[2] = "I keep Highrest's task board. The herders tell me what's thinning their flocks, and I pay climbers to thin it back.",
}
local JOB_DEFAULT = "I keep this floor's task board: what needs hunting, and who gets paid for it."

local function openMenu(player, floor)
	SpireTasks.open(player, floor)
end

for floor, npcName in pairs(SpireTasks.MASTERS) do
	local npcType = Game.createNpcType(npcName)
	local npcConfig = {}
	npcConfig.name = npcName
	npcConfig.description = "the taskmaster"
	npcConfig.health = 100
	npcConfig.maxHealth = npcConfig.health
	npcConfig.walkInterval = 0
	npcConfig.walkRadius = 0
	npcConfig.outfit = OWN[floor] or LOOKS[(floor - 1) % #LOOKS + 1]
	npcConfig.flags = { floorchange = false }

	local keywordHandler = KeywordHandler:new()
	local npcHandler = NpcHandler:new(keywordHandler)
	npcType.onThink = function(npc, interval) npcHandler:onThink(npc, interval) end
	npcType.onAppear = function(npc, creature) npcHandler:onAppear(npc, creature) end
	npcType.onDisappear = function(npc, creature) npcHandler:onDisappear(npc, creature) end
	npcType.onMove = function(npc, creature, from, to) npcHandler:onMove(npc, creature, from, to) end
	npcType.onSay = function(npc, creature, type, message) npcHandler:onSay(npc, creature, type, message) end
	npcType.onCloseChannel = function(npc, player) npcHandler:onCloseChannel(npc, player) end

	local function greet(npc, player)
		openMenu(player, floor)
		return true
	end

	local function creatureSayCallback(npc, player, type, msg)
		if not npcHandler:checkInteraction(npc, player) then
			return false
		end
		local lower = msg:lower()
		if MsgContains(lower, "job") then
			npcHandler:say(JOBS[floor] or JOB_DEFAULT, npc, player)
			return true
		end
		if floor == 1 and (MsgContains(lower, "ratwarren") or MsgContains(lower, "directions")) then
			npcHandler:say(SpireTownTour.DIRECTIONS, npc, player) -- the way to the first hunt, as often as it is asked
			return true
		end
		if MsgContains(lower, "tasks") or MsgContains(lower, "list") or MsgContains(lower, "menu") then
			openMenu(player, floor)
			local names = {}
			for _, t in ipairs(SpireTasks.forFloor(floor)) do
				table.insert(names, string.format("{%s}", t.monster:lower()))
			end
			npcHandler:say("Pick one from the task window, or name it: " .. table.concat(names, ", ") .. ".", npc, player)
			return true
		end
		if MsgContains(lower, "report") then
			local _, text = SpireTasks.report(player)
			npcHandler:say(text, npc, player)
			openMenu(player, floor)
			return true
		end
		if MsgContains(lower, "shop") or MsgContains(lower, "points") then
			local pts = SpireTasks.scope(player):get("points") or 0
			npcHandler:say(string.format("Every task I pay also earns task points. You have %d. Spend them in my shop: say !taskshop and pick what you want.", pts), npc, player)
			return true
		end
		if MsgContains(lower, "cancel") then
			local _, text = SpireTasks.cancel(player)
			npcHandler:say(text, npc, player)
			openMenu(player, floor)
			return true
		end
		for _, t in ipairs(SpireTasks.forFloor(floor)) do
			if MsgContains(lower, t.monster:lower()) then
				local _, text = SpireTasks.take(player, t.id)
				npcHandler:say(text, npc, player)
				openMenu(player, floor)
				return true
			end
		end
		return true
	end

	npcHandler:setMessage(MESSAGE_GREET, "Looking for work, |PLAYERNAME|? Here are my {tasks}. {Report} when you're done, or {cancel} a task. Task points buy things in my {shop}.")
	npcHandler:setMessage(MESSAGE_FAREWELL, "Good hunting.")
	npcHandler:setCallback(CALLBACK_GREET, greet)
	npcHandler:setCallback(CALLBACK_MESSAGE_DEFAULT, creatureSayCallback)
	npcHandler:addModule(FocusModule:new(), npcConfig.name, true, true, true)
	npcType:register(npcConfig)
end
