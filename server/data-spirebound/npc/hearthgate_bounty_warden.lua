-- Bounty Warden Cass (Hearthgate): bounty board on murderers (DESIGN.md 6.4 item 5), and the Blood Mark trade for
-- kills on Contested ground (DESIGN.md 6.3, roadmap FB9, scripts/spirebound/blood_marks.lua).
local npcName = "Bounty Warden Cass"
local npcType = Game.createNpcType(npcName)
local npcConfig = {}
npcConfig.name = npcName
npcConfig.description = "the bounty warden"
npcConfig.health = 100
npcConfig.maxHealth = npcConfig.health
npcConfig.walkInterval = 0
npcConfig.walkRadius = 0
npcConfig.outfit = { lookType = 2019, lookHead = 0, lookBody = 0, lookLegs = 0, lookFeet = 0, lookAddons = 0 }
npcConfig.flags = { floorchange = false }
npcConfig.voices = { interval = 20000, chance = 30, { text = "Murderers walk among us. Their heads are worth gold." } }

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
	local lower = msg:lower()
	-- FB22: the Challenge's long reach, for a Vanguard of level 35 who has reached Floor 2. Anyone else is told nothing
	-- of it: the quest talk is only entered when one of her quests is open to this player or already taken.
	local mine = false
	local done, ctx = SpireQuests.doneIds(player), SpireQuests.context(player)
	for _, q in ipairs(SpireQuests.list) do
		if q.giver == npcName then
			local st = SpireQuests.state(player, q)
			mine = mine or st == 1 or st == 2 or SpireQuests.available(q, st, done, ctx)
		end
	end
	if mine and SpireQuests.talk(npc, npcHandler, player, msg, npcName) then
		return true
	end
	if mine and (MsgContains(lower, "reach") or MsgContains(lower, "challenge") or MsgContains(lower, "work")) then
		npcHandler:say("You hold what stands beside you. I can teach a Vanguard to hold more. Ask me for the {quest}.", npc, player)
		return true
	end
	local BM = SpireBloodMarks
	local pending = BM and BM.pending or {}
	if BM then
		BM.pending = pending
	end
	if BM and pending[player:getId()] and (MsgContains(lower, "yes") or MsgContains(lower, "no")) then
		local w = pending[player:getId()]
		pending[player:getId()] = nil
		if MsgContains(lower, "yes") then
			local _, text = BM.buy(player, w)
			npcHandler:say(text, npc, player)
		else
			npcHandler:say("As you like.", npc, player)
		end
		return true
	end
	if BM and (MsgContains(lower, "mark") or MsgContains(lower, "marks") or MsgContains(lower, "blood")) and not lower:match("^buy") then
		npcHandler:say(string.format("You carry %d Blood Marks. Earn them on Contested ground, each floor's apex hunt, where a kill paints no skull. Spend them on my {wares}.", BM.count(player)), npc, player)
		return true
	end
	if BM and (MsgContains(lower, "wares") or MsgContains(lower, "trade") or MsgContains(lower, "offer")) then
		npcHandler:say("For Blood Marks: " .. BM.wareList() .. ". Say {buy} and the ware.", npc, player)
		return true
	end
	local want = BM and lower:match("^buy%s+(.+)$")
	if want then
		local w = BM.ware(want)
		if not w then
			npcHandler:say("I don't trade that. My {wares}, then.", npc, player)
		else
			pending[player:getId()] = w
			npcHandler:say(string.format("%s for %d Blood Marks? You have %d. Say {yes}.", (w.name:gsub("^%l", string.upper)), w.cost, BM.count(player)), npc, player)
		end
		return true
	end
	if MsgContains(lower, "board") or MsgContains(lower, "list") then
		local list = SpireBounty.list()
		if #list == 0 then
			npcHandler:say("No bounties right now. The tower is quiet.", npc, player)
		else
			local lines = {}
			for i = 1, math.min(10, #list) do
				table.insert(lines, string.format("%s: %d gold", list[i].name or "?", list[i].total))
			end
			npcHandler:say("Wanted: " .. table.concat(lines, ", ") .. ".", npc, player)
		end
		return true
	end
	if lower:match("^%s*bount[yies]+%s*$") then -- the {bounty} link says the word alone (guided test, 2026-12-28)
		npcHandler:say("Say it in one line: the word bounty, the gold, then the murderer's name. Or ask for the {board}.", npc, player)
		return true
	end
	-- "bounty <amount> <name>"
	local amount, name = lower:match("^bounty%s+(%d+)%s+(.+)$")
	if amount then
		amount = tonumber(amount)
		local target = Player(name)
		if not target then
			npcHandler:say("I only post bounties on murderers who are in the tower right now.", npc, player)
		elseif not SpirePvP.isMurderer(target) then
			npcHandler:say(target:getName() .. " is no murderer. I won't post a bounty.", npc, player)
		elseif amount < SpireBounty.MIN_PLAYER_BOUNTY then
			npcHandler:say("The smallest bounty I post is " .. SpireBounty.MIN_PLAYER_BOUNTY .. " gold.", npc, player)
		elseif player:getBankBalance() < amount then
			npcHandler:say("You don't have that much in the bank.", npc, player)
		else
			player:setBankBalance(player:getBankBalance() - amount)
			local total = SpireBounty.add(target:getGuid(), target:getName(), amount, player:getName())
			npcHandler:say("Posted. " .. target:getName() .. "'s head is now worth " .. total .. " gold.", npc, player)
			Game.broadcastMessage(string.format("The bounty on %s is now %d gold.", target:getName(), total), MESSAGE_EVENT_ADVANCE)
		end
		return true
	end
	return true
end

npcHandler:setMessage(MESSAGE_GREET, "Looking for work, |PLAYERNAME|? See the {board}, or post one: say {bounty} <amount> <name>. Gold comes from your bank. Friends, guildmates and partners can't collect on each other. Blood {marks} from Contested ground buy my {wares}.")
npcHandler:setMessage(MESSAGE_FAREWELL, "Keep your blade clean.")
npcHandler:setCallback(CALLBACK_MESSAGE_DEFAULT, creatureSayCallback)
npcHandler:addModule(FocusModule:new(), npcConfig.name, true, true, true)
npcType:register(npcConfig)
