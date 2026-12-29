-- The town tour's game side (its rules, stops and lines: lib/spirebound/tour.lua) and the room before Hearthgate.
local T = SpireTownTour
T.CONFIRM = 30 -- seconds in which a second step into the portal goes up without the tour

local function point(name)
	local p = WorldPoints[name]
	return p and Position(p.x, p.y, p.z)
end

function T.inRoom(pos)
	return SpireProving.inBox(pos, WorldPoints.welcome_nw, WorldPoints.welcome_se)
end

-- Into the room: Elka speaks first, as soon as the client has drawn it
function T.arrive(player)
	local to = point("welcome_arrival")
	if not to then
		return false
	end
	player:teleportTo(to)
	to:sendMagicEffect(CONST_ME_TELEPORT)
	SpireProving.light(player)
	local pid = player:getId()
	addEvent(function()
		local p, npc = Player(pid), Npc(T.ELKA)
		if p and npc and T.elka and T.inRoom(p:getPosition()) and not T.elka:checkInteraction(npc, p) then
			T.elka:greet(npc, p, "hi")
		end
	end, 1200)
	return true
end

-- Up to Hearthgate
function T.leave(player)
	local temple = player:getTown() and player:getTown():getTemplePosition() or point("temple_hearthgate")
	player:teleportTo(temple)
	temple:sendMagicEffect(CONST_ME_TELEPORT)
	SpireProving.welcome(player)
	if T.state(player) == 1 then
		local pid = player:getId()
		addEvent(function()
			local p = Player(pid)
			if p and T.state(p) == 1 then
				p:sendTextMessage(MESSAGE_EVENT_ADVANCE, T.stepLine(T.mask(p)))
			end
		end, 4000)
	end
end

function T.start(player)
	local q = T.quest()
	player:setStorageValue(q.killStorage, 0)
	player:setStorageValue(q.storage, 1)
	local homes = SpireNpcPick.homes()
	for _, s in ipairs(T.STOPS) do
		local home = homes[s.name]
		if home and player.addMapMark then
			player:addMapMark(home, MAPMARK_EXCLAMATION or 2, "Tour: " .. s.name)
		end
	end
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, T.STARTED)
end

local function sayAs(handler, npc, player, text, wait)
	local nid, pid = npc:getId(), player:getId()
	addEvent(function()
		local n, p = Npc(nid), Player(pid)
		if n and p then
			handler:say(text, n, p)
		end
	end, wait)
end

-- The last step: the Field Rat task is taken, and Rhen says the way
function T.finish(player)
	local q = T.quest()
	if T.state(player) ~= 1 then
		return false
	end
	player:setStorageValue(q.storage, 3)
	SpireQuests.payGold(player, q.reward.gold)
	player:addExperience(q.reward.exp, true)
	SpireChronicle.add(player, "quest", 1)
	local gate = WorldPoints.camp_starter_west
	if gate and player.addMapMark then
		player:addMapMark(Position(gate.x, gate.y, gate.z), MAPMARK_EXCLAMATION or 2, "The Ratwarren")
	end
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, T.DONE)
	local npc = Npc(T.LAST)
	if npc and T.rhen then
		sayAs(T.rhen, npc, player, T.DIRECTIONS, 2500) -- after his own "hunt so many, then report"
	end
	return true
end

-- Everyone but Rhen seen?
function T.onlyLastLeft(mask)
	return T.nextStop(mask) == nil or T.nextStop(mask) == #T.STOPS
end

-- (lib/spirebound/tasks.lua) a task was just taken
function T.taskTaken(player, task)
	if task.id ~= T.TASK or not player.getStorageValue then -- (the second: the in-game tests' stand-in players)
		return false
	end
	if T.state(player) == 1 and T.onlyLastLeft(T.mask(player)) then
		return T.finish(player)
	end
	return false
end

-- A stop greeted the player: its line for the tour in place of its everyday greeting. Returns true when it spoke.
function T.met(handler, npc, player)
	local name = npc:getName()
	if name == T.LAST then
		T.rhen = handler
	end
	local i = T.index(name)
	if not i or T.state(player) ~= 1 then
		return false
	end
	local q, mask = T.quest(), T.mask(player)
	if name == T.LAST then
		if not T.onlyLastLeft(mask) then
			handler:say(T.NOT_YET, npc, player)
			player:sendTextMessage(MESSAGE_EVENT_ADVANCE, T.stepLine(mask))
			return true
		end
		player:setStorageValue(q.killStorage, T.see(mask, i))
		SpireQuests.refreshTracker(player, q)
		local s = SpireTasks.scope(player)
		local active = s:get("active")
		local done = s:get("done_" .. T.TASK)
		if active == T.TASK or (done and os.time() - done < SpireTasks.COOLDOWN) then
			T.finish(player) -- the rats are taken, or done, already
		else
			handler:say(active and T.BUSY or T.STOPS[i].say, npc, player)
		end
		return true
	end
	if T.seen(mask, i) then
		return false
	end
	mask = T.see(mask, i)
	player:setStorageValue(q.killStorage, mask)
	SpireQuests.refreshTracker(player, q)
	handler:say(T.STOPS[i].say, npc, player)
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, T.stepLine(mask))
	return true
end

-- Every greeting passes through the shared NPC code (as scripts/spirebound/npc_pick.lua): the stops need nothing of
-- their own. "tour" said to a stop starts it for someone who turned Elka down, or came before she stood there.
function T.install()
	if T.installed or not NpcHandler or type(NpcHandler.greet) ~= "function" then
		return T.installed == true
	end
	T.installed = true
	local greet, onSay = NpcHandler.greet, NpcHandler.onSay
	function NpcHandler:greet(npc, player, message)
		local before = self:checkInteraction(npc, player)
		local r = greet(self, npc, player, message)
		if not before and self:checkInteraction(npc, player) then
			T.met(self, npc, player)
		end
		return r
	end
	function NpcHandler:onSay(npc, player, msgtype, msg)
		if type(msg) == "string" and msg:lower() == "tour" and T.index(npc:getName()) and T.state(player) < 1
			and self:checkInteraction(npc, player) then
			T.start(player)
			T.met(self, npc, player)
			return
		end
		return onSay(self, npc, player, msgtype, msg)
	end
	return true
end

-- The blue portal up. Without the tour the first step only says so (as the Proving's own blue portal does).
local warned = {} -- player id -> systemTime() of the warning
SpireCleanup.add(function(pid) warned[pid] = nil end)
local up = MoveEvent()
function up.onStepIn(creature, item, position, fromPosition)
	local player = creature:getPlayer()
	if not player then
		return true
	end
	local pid = player:getId()
	local since = systemTime() - (warned[pid] or 0)
	if T.state(player) < 1 and since < 2500 then -- still walking on from the warning: not a real second step
		player:teleportTo(fromPosition, true)
		return true
	end
	if T.state(player) < 1 and since > T.CONFIRM * 1000 then
		warned[pid] = systemTime()
		player:teleportTo(fromPosition, true)
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "You haven't taken Elka's tour of the town. Say yes to her, or walk into the portal again to go up without it.")
		return true
	end
	warned[pid] = nil
	T.leave(player)
	return true
end
if WorldPoints.welcome_exit then
	up:position(WorldPoints.welcome_exit)
end
up:type("stepin")
up:register()

local boot = GlobalEvent("SpireTourInstall")
function boot.onStartup()
	T.install()
	return true
end
boot:register()
T.install()
