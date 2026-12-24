-- Hunting task kill counting and rare-drop announcements.
-- One kill of a monster by this name counts for this player's hunting task
function SpireTasks.countKill(player, name)
	local s = SpireTasks.scope(player)
	local active = s:get("active")
	if not active then
		return true
	end
	local t = SpireTasks.get(active)
	-- exploit review 2026-12-23: where the cavebot earns nothing (the starter grounds, Floor 1 in a season's first week)
	-- its kills count for no task either, or the hand-in pays the experience the kills did not; a member following a
	-- botter (its 45% experience, cavebot.lua) counts every second kill as the botter does
	local botting = SpireCavebot.botting(player) or (SpireCavebot.followingBot and SpireCavebot.followingBot(player))
	if t and t.monster == name and botting and SpireCavebot.banReason(player) then
		return true
	end
	if t and t.monster == name and botting then
		local half = (s:get("botHalf") or 0) + 1 -- R15: while botting, only every second kill counts
		s:set("botHalf", half % 2)
		if half % 2 == 1 then
			return true
		end
	end
	if t and t.monster == name then
		local n = (s:get("kills") or 0) + 1
		s:set("kills", n)
		if n == t.count then
			SpirePath.progress(player, "task", 1)
			SpireChronicle.add(player, "task", 1)
			player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Task complete: " .. t.count .. " " .. t.monster .. "s. Report to any taskmaster (Floor 1: Taskmaster Rhen in Hearthgate's Hunters' Hall).")
		elseif n < t.count and n % 10 == 0 then
			player:sendTextMessage(MESSAGE_STATUS, string.format("Task: %d of %d %ss.", n, t.count, t.monster))
		end
	end
	return true
end

local kill = {} -- N8: counted through SpireKills (one death callback), not the deprecated onKill event
function kill.onKill(player, target)
	if not target or not target:isMonster() or target:getMaster() then
		return true
	end
	local name = target:getName()
	for _, member in ipairs(SpireProgress.killCredit("task", player, target)) do -- the whole party nearby (P1-3)
		SpireTasks.countKill(member, name)
	end
	return true
end
SpireKills.on("SpireTaskKill", kill.onKill)

-- Task window buttons (client: client/modules/game_spirebound/tasks.lua): {t="task", a="take"|"report"|"cancel"|"open", id}
-- Every button only works next to a taskmaster; the window then shows that taskmaster's floor again.
function SpireTasks.handleRequest(player, buffer)
	if not buffer:find('"t"%s*:%s*"task"') then
		return nil
	end
	local action = buffer:match('"a"%s*:%s*"(%a+)"')
	local id = buffer:match('"id"%s*:%s*"([%w_]+)"')
	local master, floor = SpireTasks.nearMaster(player)
	if not master then
		player:sendCancelMessage("Stand next to a taskmaster to use the task window.")
		SpireClient.send(player, { t = "tasksclose" })
		return false
	end
	local ok, text = true, nil
	if action == "take" then
		ok, text = SpireTasks.take(player, id)
	elseif action == "report" then
		ok, text = SpireTasks.report(player)
	elseif action == "cancel" then
		ok, text = SpireTasks.cancel(player)
	end
	if text then
		player:sendTextMessage(ok and MESSAGE_EVENT_ADVANCE or MESSAGE_FAILURE, text)
	end
	SpireTasks.open(player, floor)
	return ok
end

local opcode = CreatureEvent("SpireTaskOpcode")
function opcode.onExtendedOpcode(player, op, buffer)
	if op == SpireClient.OPCODE then
		SpireTasks.handleRequest(player, buffer)
	end
	return true
end
opcode:register()

local login = CreatureEvent("SpireTaskLogin")
function login.onLogin(player)
	player:registerEvent("SpireTaskOpcode")
	return true
end
login:register()

-- Rare drops (2% chance or less) are announced to the looter and their party
local rare = EventCallback("SpireRareDrops")
function rare.monsterPostDropLoot(monster, corpse)
	local owner = Player(corpse:getCorpseOwner())
	local mType = monster:getType()
	if not owner or not mType then
		return
	end
	local rareIds = {}
	for _, l in ipairs(mType:getLoot() or {}) do
		if l.chance and l.chance <= 2000 and l.itemId then
			rareIds[l.itemId] = true
		end
	end
	for i = 0, corpse:getSize() - 1 do
		local item = corpse:getItem(i)
		if item and rareIds[item:getId()] then
			local text = string.format("Rare drop! %s found %s on %s.", owner:getName(), item:getName(), monster:getName())
			local party = owner:getParty()
			if party then
				for _, m in ipairs(party:getMembers()) do m:sendTextMessage(MESSAGE_LOOT, text) end
				local leader = party:getLeader()
				if leader then -- KL1: a party can be left without a leader
					leader:sendTextMessage(MESSAGE_LOOT, text)
				end
			else
				owner:sendTextMessage(MESSAGE_LOOT, text)
			end
		end
	end
end
rare:register()
