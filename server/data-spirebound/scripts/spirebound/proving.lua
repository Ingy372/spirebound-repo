-- The Proving (roadmap G2; Jay, 2026-11-24: "continue the tutorial after picking a class", "a small one person boss
-- fight. you decide how should all go"). The Registrar sends every new character to a hall under the Arrival Yard
-- (maps/layout_floor1.py, z 9). There: try the new spells on a few rats, then walk into the pink portal and face
-- Bramblejaw alone in one of three closed pits. Nobody can die here: at the last point of health the Warden pulls you
-- out to try again (this matters for Death Game characters). Winning sends you to Hearthgate with a small reward.

SpireProving = SpireProving or {
	PITS = 3,
	TIME_LIMIT = 300, -- seconds in a pit before the Warden calls it off
	STOMP_EVERY = 7, -- seconds between Bramblejaw's stomps
	STOMP_WARN_MS = 2500, -- the bosses' own danger mark (red fangs) first, then the hit: every later boss warns the
	-- same way, so the first boss teaches the sign (the lead, 2026-12-23; gentle: 2.5 s, not the 2 s of later bosses)
	STOMP_MIN = 10, STOMP_MAX = 18,
	REWARD_GOLD = 150,
	AFTER_WIN = 6, -- seconds with the body before the way on (Jay, 2026-12-28: "a few seconds after killing bramblejaw")
	pits = {}, -- i -> { pid, boss, t, stomp }
}

local function point(name)
	local p = WorldPoints[name]
	return p and Position(p.x, p.y, p.z)
end

local function scope(player)
	return player:kv():scoped("spirebound-proving")
end

-- Party playtest 2026-11-26 (hand-off P2-11): the Proving is underground and new characters carry no light, so half
-- the screen was solid black. The Warden's lantern light lasts long enough for the hall and the pit.
SpireProving.LIGHT_SECONDS = 20 * 60
-- The arrival in Hearthgate (first-hour play, 2026-12-23: the whole hunting advice, nine lines, was drawn over the
-- middle of the screen and hid the character): a short line in the middle, the advice in the Server Log and the
-- status bar, and the torch, which the kit gives unlit and nothing explained while the land outside town is dark at
-- night (a torch is lit by using it: Canary's data/scripts/actions/items/decay_to.lua).
function SpireProving.welcome(player)
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Welcome to Hearthgate. Where to hunt is in your Server Log; say !hunt to hear it again.")
	player:sendTextMessage(MESSAGE_STATUS, SpireHunt.adviceFor(player))
	player:sendTextMessage(MESSAGE_STATUS, "Nights are dark outside town: use your torch to light it.")
end

function SpireProving.light(player)
	local c = Condition(CONDITION_LIGHT)
	c:setParameter(CONDITION_PARAM_LIGHT_LEVEL, 8)
	c:setParameter(CONDITION_PARAM_LIGHT_COLOR, 215)
	c:setTicks(SpireProving.LIGHT_SECONDS * 1000)
	player:addCondition(c)
end

function SpireProving.done(player)
	return scope(player):get("done") == true
end

-- Pure: the first free pit, or nil
function SpireProving.freePit(pits, n)
	for i = 1, n do
		if not pits[i] then
			return i
		end
	end
	return nil
end

-- Pure: is pos inside the box nw..se (same floor)?
function SpireProving.inBox(pos, nw, se)
	return nw ~= nil and se ~= nil and pos.z == nw.z and pos.x >= nw.x and pos.x <= se.x and pos.y >= nw.y and pos.y <= se.y
end

function SpireProving.pitAt(pos)
	for i = 1, SpireProving.PITS do
		if SpireProving.inBox(pos, WorldPoints["proving_pit_" .. i .. "_nw"], WorldPoints["proving_pit_" .. i .. "_se"]) then
			return i
		end
	end
	return nil
end

local function pitOf(field, id)
	for i, pit in pairs(SpireProving.pits) do
		if pit[field] == id then
			return i, pit
		end
	end
	return nil
end

-- Empty pit i: remove the boss, send its climber (if still inside) to `sendTo`.
function SpireProving.close(i, sendTo)
	local pit = SpireProving.pits[i]
	if not pit then
		return
	end
	SpireProving.pits[i] = nil
	local boss = Creature(pit.boss)
	if boss then
		boss:remove()
	end
	local p = Player(pit.pid)
	if p then
		p:unregisterEvent("SpireProvingGuard")
		if sendTo and SpireProving.pitAt(p:getPosition()) == i then
			p:teleportTo(sendTo)
			sendTo:sendMagicEffect(CONST_ME_TELEPORT)
		end
	end
end

function SpireProving.enter(player)
	if SpireProving.done(player) then
		local temple = player:getTown() and player:getTown():getTemplePosition()
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "You have already passed the Proving. On to Hearthgate.")
		if temple then
			player:teleportTo(temple)
			temple:sendMagicEffect(CONST_ME_TELEPORT)
		end
		return true
	end
	if pitOf("pid", player:getId()) then
		return true
	end
	SpireProving.light(player)
	local i = SpireProving.freePit(SpireProving.pits, SpireProving.PITS)
	if not i then
		player:sendCancelMessage("All three pits are in use. Wait a moment and walk into the portal again.")
		return false
	end
	local boss = Game.createMonster("Bramblejaw", point("proving_pit_" .. i .. "_boss"), false, true)
	if not boss then
		player:sendCancelMessage("The pit is not ready. Try again in a moment.")
		return false
	end
	SpireProving.pits[i] = { pid = player:getId(), boss = boss:getId(), t = os.time(), stomp = os.time() + 3 }
	player:registerEvent("SpireProvingGuard")
	player:addHealth(player:getMaxHealth())
	player:addMana(player:getMaxMana())
	local to = point("proving_pit_" .. i .. "_player")
	player:teleportTo(to)
	to:sendMagicEffect(CONST_ME_TELEPORT)
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Bramblejaw! Click it to target it, then use your attack spell (on your action bar, or say its words). "
		.. "When red fangs close in on the ground around it, step away. Heal yourself when your health drops below half.")
	return true
end

-- The pink portal in the hall: the way into the fight
local stone = MoveEvent()
function stone.onStepIn(creature, item, position, fromPosition)
	local player = creature:getPlayer()
	if not player then
		return true
	end
	if not SpireProving.enter(player) then
		player:teleportTo(fromPosition, true)
	end
	return true
end
if WorldPoints.proving_entry then
	stone:position(WorldPoints.proving_entry)
end
stone:type("stepin")
stone:register()

-- The skip in the north-east corner (Grok session 2: a tester took it for the fight stone). The first step only
-- warns; a second step within 30 seconds goes to Hearthgate.
SpireProving.SKIP_CONFIRM = 30
local skipWarned = {} -- player id -> os.time() of the warning
local skip = MoveEvent()
function skip.onStepIn(creature, item, position, fromPosition)
	local player = creature:getPlayer()
	if not player then
		return true
	end
	local pid = player:getId()
	local since = systemTime() - (skipWarned[pid] or 0) -- milliseconds
	if not SpireProving.done(player) and since < 2500 then -- still walking on from the warning: not a real second step
		player:teleportTo(fromPosition, true)
		return true
	end
	if not SpireProving.done(player) and since > SpireProving.SKIP_CONFIRM * 1000 then
		skipWarned[pid] = systemTime()
		player:teleportTo(fromPosition, true)
		position:sendMagicEffect(CONST_ME_TELEPORT)
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "This blue portal skips Bramblejaw and goes straight to Hearthgate. "
			.. "The fight is the big pink portal, 4 steps south. Walk into this one again to leave anyway.")
		return true
	end
	skipWarned[pid] = nil
	if not SpireProving.done(player) and SpireTownTour.arrive(player) then -- by way of Doorwarden Elka, as those who fight
		return true
	end
	local temple = player:getTown() and player:getTown():getTemplePosition() or point("temple_hearthgate")
	player:teleportTo(temple)
	temple:sendMagicEffect(CONST_ME_TELEPORT)
	SpireProving.welcome(player)
	return true
end
if WorldPoints.proving_skip then
	skip:position(WorldPoints.proving_skip)
end
skip:type("stepin")
skip:register()

-- Bramblejaw's stomp: the danger mark on the tiles around it (SpireBoss.telegraph, as every boss), then a hit on anyone
-- still standing there
local think = CreatureEvent("SpireProvingThink")
function think.onThink(creature, interval)
	local i, pit = pitOf("boss", creature:getId())
	if not pit or os.time() < pit.stomp then
		return true
	end
	pit.stomp = os.time() + SpireProving.STOMP_EVERY
	SpireProving.stompNow(creature, pit)
	return true
end
think:register()

-- One stomp now (the think event's timing calls it; the in-game test too)
function SpireProving.stompNow(creature, pit)
	pit = pit or select(2, pitOf("boss", creature:getId())) or {}
	local c = creature:getPosition()
	local tiles = {}
	for dx = -1, 1 do
		for dy = -1, 1 do
			table.insert(tiles, Position(c.x + dx, c.y + dy, c.z))
		end
	end
	creature:say("Bramblejaw rears up! Step back!", TALKTYPE_MONSTER_SAY)
	-- say what to do in the Server Log too (Grok session 3: "rears up" alone didn't tell anyone where to go)
	local climber = pit.pid and Player(pit.pid)
	if climber then
		climber:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Bramblejaw is about to stomp: step two tiles away from it, off the red fangs, then come back and hit it.")
	end
	SpireBoss.telegraph(creature:getId(), { danger = tiles, ms = SpireProving.STOMP_WARN_MS, min = -SpireProving.STOMP_MIN,
		max = -SpireProving.STOMP_MAX, pause = true, effect = CONST_ME_GROUNDSHAKER })
end

-- Winning
local death = CreatureEvent("SpireProvingDeath")
function death.onDeath(creature, corpse, killer, mostDamageKiller, lastHitUnjustified, mostDamageUnjustified)
	local i, pit = pitOf("boss", creature:getId())
	if not pit then
		return true
	end
	pit.boss = nil
	local player = Player(pit.pid)
	if player then
		scope(player):set("done", true)
		player:addItem(3031, SpireProving.REWARD_GOLD)
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format("You passed the Proving! %d gold is in your backpack. "
			.. "Open Bramblejaw's body to take what it carried: in a few seconds you are taken on to Doorwarden Elka.", SpireProving.REWARD_GOLD))
	end
	local pid = pit.pid
	addEvent(function()
		local pi = pitOf("pid", pid)
		local p = Player(pid)
		local temple = p and p:getTown() and p:getTown():getTemplePosition()
		if pi then
			SpireProving.close(pi, temple)
		end
		if p and pi and SpireTownTour.arrive(p) then -- the room with Doorwarden Elka, then Hearthgate (scripts/spirebound/tour.lua)
			return
		end
		if p then
			SpireProving.welcome(p)
		end
	end, SpireProving.AFTER_WIN * 1000)
	return true
end
death:register()

-- Nobody dies in the Proving: at the last point of health the Warden pulls you out
local guard = CreatureEvent("SpireProvingGuard")
function guard.onHealthChange(creature, attacker, primaryDamage, primaryType, secondaryDamage, secondaryType, origin)
	local player = creature:getPlayer()
	if not player or primaryType == COMBAT_HEALING then
		return primaryDamage, primaryType, secondaryDamage, secondaryType
	end
	local i = pitOf("pid", player:getId())
	if not i or SpireProving.pitAt(player:getPosition()) ~= i then
		return primaryDamage, primaryType, secondaryDamage, secondaryType
	end
	if primaryDamage + secondaryDamage >= player:getHealth() then
		primaryDamage, secondaryDamage = math.max(0, player:getHealth() - 1), 0
		local pid = player:getId()
		addEvent(function()
			local p = Player(pid)
			local pi = pitOf("pid", pid)
			if pi then
				SpireProving.close(pi, point("proving_arrival"))
			end
			if p then
				p:addHealth(p:getMaxHealth())
				p:addMana(p:getMaxMana())
				p:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Warden Ketta pulls you out just in time. Heal sooner (your heal spell is on the action bar), "
					.. "step off the red fangs, and walk into the big pink portal to try again.")
			end
		end, 0)
	end
	return primaryDamage, primaryType, secondaryDamage, secondaryType
end
guard:register()

-- (The two ways out of the hall are real portals that always stand there, on the map: Jay, 2026-12-28, "it shouldnt be
-- so hard to see and defiantly not totally disappear". They were only sparkles this tick flashed every 2 seconds.)
-- Every 2 seconds: pits whose climber left, logged out or ran out of time are emptied
local tick = GlobalEvent("SpireProvingTick")
function tick.onThink(interval)
	local now = os.time()
	for i, pit in pairs(SpireProving.pits) do
		local p = Player(pit.pid)
		if pit.trial then -- a Path Trial uses this pit (scripts/spirebound/calling.lua runs it)
		elseif not p or SpireProving.pitAt(p:getPosition()) ~= i then
			if pit.boss or not p then
				SpireProving.close(i)
			end
		elseif now - pit.t > SpireProving.TIME_LIMIT then
			SpireProving.close(i, point("proving_arrival"))
			p:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Time is up. Rest a moment and walk into the big pink portal to try again.")
		end
	end
	return true
end
tick:interval(2000)
tick:register()

-- Logged out inside a pit: start the next session back in the hall
local login = CreatureEvent("SpireProvingLogin")
function login.onLogin(player)
	if SpireProving.pitAt(player:getPosition()) and not pitOf("pid", player:getId()) then
		local to = point("proving_arrival")
		if SpireProving.done(player) then -- (a Path Trial's pit: back to town, not the Proving's hall)
			to = player:getTown() and player:getTown():getTemplePosition() or to
		end
		if to then
			player:teleportTo(to)
		end
	end
	local hall = point("proving_arrival")
	if hall and not SpireProving.done(player) and player:getPosition().z == hall.z and player:getPosition():getDistance(hall) <= 40 then
		SpireProving.light(player) -- back in the dark hall after a logout
	end
	return true
end
login:register()
