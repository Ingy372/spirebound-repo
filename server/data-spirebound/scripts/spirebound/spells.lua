-- Builds every row of SpireSpells.list (lib/spirebound/spells.lua) into a Canary spell.
-- Spells need no learning: they work as soon as the character reaches the level (Jay, 2026-11-08).

local VOC_NAMES = {
	[1] = { "arcanist;true", "high arcanist;true" },
	[2] = { "mystic;true", "elder mystic;true" },
	[3] = { "ranger;true", "far warden;true" },
	[4] = { "vanguard;true", "blade warden;true" },
}

local AREAS, DIRECTIONAL, ON_TARGET = SpireSpells.AREAS, SpireSpells.DIRECTIONAL, SpireSpells.ON_TARGET

-- the value a row's numbers grow with
local function stat(row, player)
	if row.scale == "distance" then
		return player:getEffectiveSkillLevel(SKILL_DISTANCE)
	elseif row.scale == "melee" then
		return math.max(player:getEffectiveSkillLevel(SKILL_SWORD), player:getEffectiveSkillLevel(SKILL_AXE), player:getEffectiveSkillLevel(SKILL_CLUB))
	elseif row.scale == "level" then
		return player:getLevel()
	end
	return player:getMagicLevel()
end

local function formula(row, player)
	local mn, mx = SpireSpells.range(row, player:getLevel(), stat(row, player))
	if row.ranks == true then -- SP2: a signature spell is 5% and 10% stronger at rank 2 and 3
		local k = SpireRanks.strength(row, SpireRanks.casts(player, row))
		mn, mx = math.floor(mn * k + 0.5), math.floor(mx * k + 0.5)
	end
	return mn, mx
end

-- The look of a spell for this caster: by rank for a signature spell, by level for the rest
local function looks(row, player)
	return SpireSpells.visuals(row, player:getLevel(), row.ranks == true and SpireRanks.of(player, row) or 1)
end

local function fx(pos, effect)
	if effect and effect ~= 0 then
		SpireSpells.holdMark(pos) -- a "CRIT!" mark waiting for this tile follows the picture, so the client keeps both
		pos:sendMagicEffect(effect)
	end
end

-- A spell's second look (a rank look, a second hit look) follows its first by a moment: sent in the same instant
-- on the same tile, the client often shows only the first (filmed 2026-12-23: Heavy Strike's rank 3 blade never
-- appeared under the steel arc, and did 200 ms later). By position, so a target that died still shows it.
SpireSpells.SECOND_LOOK_MS = 180
local function fxAfter(pos, effect, ms)
	if effect and effect ~= 0 then
		addEvent(function(x, y, z, e)
			Position(x, y, z):sendMagicEffect(e)
		end, ms or SpireSpells.SECOND_LOOK_MS, pos.x, pos.y, pos.z, effect)
	end
end

-- SP3: a spell's further looks (row.show), each once per cast: on the caster's tile or the struck one, or on a shape of
-- tiles round it; tiles = { { dx, dy } } names the tiles themselves and shows there whatever the ground is (the
-- crown of a tall look, on the tile above)
local function showMore(row, origin, centre)
	for _, s in ipairs(row.show or {}) do
		local at = s.at == "caster" and origin or centre
		for _, t in ipairs(s.tiles or {}) do
			local pos = Position(at.x + t[1], at.y + t[2], at.z)
			if (s.ms or 0) > 0 then
				fxAfter(pos, s.fx, s.ms)
			else
				fx(pos, s.fx)
			end
		end
		for _, t in ipairs(s.tiles and {} or s.area and SpireSpells.areaOffsets(s.area, 0) or { { dx = 0, dy = 0 } }) do
			local pos = Position(at.x + t.dx, at.y + t.dy, at.z)
			local tile = Tile(pos)
			if tile and tile:getGround() and not tile:hasProperty(CONST_PROP_BLOCKPROJECTILE) then
				if (s.ms or 0) > 0 then
					fxAfter(pos, s.fx, s.ms)
				else
					fx(pos, s.fx)
				end
			end
		end
	end
end

local function shootFx(from, to, anim)
	if anim and from ~= to then
		from:sendDistanceEffect(to, anim)
	end
end

local function partyAround(player, radius)
	local out = { player }
	local party = player:getParty()
	if party and radius > 0 then
		local members = party:getMembers()
		table.insert(members, party:getLeader())
		out = {}
		for _, m in ipairs(members) do
			if m:getPosition():getDistance(player:getPosition()) <= radius and m:getPosition().z == player:getPosition().z then
				table.insert(out, m)
			end
		end
	end
	return out
end

-- The ally a targeted support spell lands on: nobody named = yourself; a name = that player, who must be within 7
-- tiles, on your floor and in sight (otherwise the spell is refused with a message and costs nothing).
-- Names with a space go in quotes, as in Tibia: mend other "Some Name".
local function allyTarget(player, var)
	local c = Creature(var:getNumber())
	if c and c:isPlayer() then
		return c
	end
	local name = var:getString()
	if not name or name == "" then
		return player
	end
	local t = Player(name)
	local a = player:getPosition()
	if not t or t:getPosition().z ~= a.z or a:getDistance(t:getPosition()) > 7 or not a:isSightClear(t:getPosition()) then
		player:sendCancelMessage(name .. " is not close enough to reach.")
		return nil
	end
	return t
end
SpireSpells.allyTarget = allyTarget

local BAD_CONDITIONS = { CONDITION_POISON, CONDITION_FIRE, CONDITION_ENERGY, CONDITION_BLEEDING, CONDITION_PARALYZE, CONDITION_DROWN, CONDITION_FREEZING, CONDITION_DAZZLED, CONDITION_CURSED }

local function stepToward(from, to)
	local dx = to.x == from.x and 0 or (to.x > from.x and 1 or -1)
	local dy = to.y == from.y and 0 or (to.y > from.y and 1 or -1)
	return dx, dy
end

local function walkable(pos)
	local t = Tile(pos)
	return t and t:getGround() and not t:hasFlag(TILESTATE_BLOCKSOLID) and not t:getTopCreature() and not t:hasFlag(TILESTATE_FLOORCHANGE)
end

-- Each kind returns true if the spell happened. Visuals: row.cast on the caster (sent before the kind runs),
-- row.shoot as a projectile to the target, row.effect on whoever/wherever the spell lands.
local KINDS = {}
SpireSpells.KINDS = KINDS -- tests drive kinds directly

-- ST1 buff tables (stance, dodge, might, mark jumps)
SpireBuffs.riposte = SpireBuffs.riposte or {}
SpireBuffs.dodge = SpireBuffs.dodge or {}
SpireBuffs.might = SpireBuffs.might or {}
SpireBuffs.markJump = SpireBuffs.markJump or {}

-- An estimate of one melee hit with the weapon in hand (Riposte Guard strikes back with a share of it)
function SpireSpells.weaponHit(player)
	local w = player:getSlotItem(CONST_SLOT_LEFT)
	local atk = w and (w:getAttribute(ITEM_ATTRIBUTE_ATTACK) or 0) or 0
	if w and atk <= 0 then
		atk = ItemType(w:getId()):getAttack()
	end
	local skill = math.max(player:getEffectiveSkillLevel(SKILL_SWORD), player:getEffectiveSkillLevel(SKILL_AXE), player:getEffectiveSkillLevel(SKILL_CLUB))
	return math.floor(0.085 * math.max(atk, 7) * skill + player:getLevel() / 5)
end

KINDS.light = function(row, player)
	local c = Condition(CONDITION_LIGHT)
	c:setParameter(CONDITION_PARAM_LIGHT_LEVEL, row.lightLevel)
	c:setParameter(CONDITION_PARAM_LIGHT_COLOR, 215)
	c:setTicks(row.duration * 1000)
	player:addCondition(c)
	fx(player:getPosition(), row.effect)
	return true
end

KINDS.find_person = function(row, player, var)
	local target = Player(var:getString())
	if not target then
		player:sendCancelMessage('Say: wayfinder name (in quotes if it has a space: wayfinder "Some Name"). That player is not online.')
		return false
	end
	local a, b = player:getPosition(), target:getPosition()
	local dist = math.max(math.abs(a.x - b.x), math.abs(a.y - b.y))
	local dir = ""
	if b.y < a.y - 2 then dir = dir .. "north" elseif b.y > a.y + 2 then dir = dir .. "south" end
	if b.x < a.x - 2 then dir = dir .. "west" elseif b.x > a.x + 2 then dir = dir .. "east" end
	local level = b.z < a.z and " above you" or (b.z > a.z and " below you" or "")
	local how = dist < 5 and "standing next to you" or (dist < 100 and "to the " .. dir or "far to the " .. dir)
	player:sendTextMessage(MESSAGE_INFO_DESCR, target:getName() .. " is " .. how .. level .. ".")
	fx(player:getPosition(), row.effect)
	return true
end

KINDS.heal_self = function(row, player)
	local mn, mx = formula(row, player)
	player:addHealth(math.random(mn, mx))
	fx(player:getPosition(), row.effect)
	return true
end

KINDS.heal_target = function(row, player, var)
	local target = allyTarget(player, var)
	if not target then
		return false
	end
	local mn, mx = formula(row, player)
	shootFx(player:getPosition(), target:getPosition(), row.shoot)
	local before = target:getHealth()
	target:addHealth(math.random(mn, mx))
	fx(target:getPosition(), row.effect)
	fxAfter(target:getPosition(), looks(row, player).impact2) -- a signature heal's rank look, on the healed character
	if row.ranks == true then -- SP2: counts toward its rank only for health a monster took (yours or a party member's)
		SpireSpells.healDone(player, row, target, target:getHealth() - before)
	end
	return true
end

-- ST1: Dawnmender's party buffs are stronger (SpireStyle.buffFactor); every party-buff kind scales through this
local function buffed(player, value)
	return math.floor(value * SpireStyle.buffFactor(SpireStyle.get(player)) + 0.5)
end
SpireSpells.buffed = buffed

KINDS.heal_party = function(row, player)
	local mn, mx = formula(row, player)
	if SpireFxNext.ON and row.ring then -- Springtide: the water ring rises round the caster as the party is healed
		fx(player:getPosition(), row.ring)
	end
	for _, m in ipairs(partyAround(player, row.radius)) do
		m:addHealth(math.random(mn, mx))
		if row.ward then
			SpireBuffs.addReduction(m:getId(), buffed(player, row.ward.pct), row.ward.duration)
		end
		if row.might then -- ST1 Second Dawn: everyone near you hits harder for a while
			SpireBuffs.might[m:getId()] = { untilTime = os.time() + row.might.duration, pct = buffed(player, row.might.pct) }
		end
		if row.purify then
			for _, c in ipairs(BAD_CONDITIONS) do
				m:removeCondition(c)
			end
		end
		fx(m:getPosition(), row.effect)
	end
	return true
end

KINDS.hot_target = function(row, player, var)
	local target = allyTarget(player, var)
	if not target then
		return false
	end
	local c = Condition(CONDITION_REGENERATION)
	c:setParameter(CONDITION_PARAM_SUBID, 77)
	c:setParameter(CONDITION_PARAM_HEALTHGAIN, math.floor(player:getLevel() / 5 + player:getMagicLevel() * 1.2 + 10))
	c:setParameter(CONDITION_PARAM_HEALTHTICKS, 1000)
	c:setTicks(row.duration * 1000)
	target:addCondition(c)
	shootFx(player:getPosition(), target:getPosition(), row.shoot)
	fx(target:getPosition(), row.effect)
	return true
end

KINDS.mana_party = function(row, player)
	local gain = buffed(player, math.floor(player:getLevel() / 4 + player:getMagicLevel() * 0.8 + 10))
	for _, m in ipairs(partyAround(player, row.radius)) do
		local c = Condition(CONDITION_REGENERATION)
		c:setParameter(CONDITION_PARAM_SUBID, 79)
		c:setParameter(CONDITION_PARAM_MANAGAIN, gain)
		c:setParameter(CONDITION_PARAM_MANATICKS, 2000)
		c:setTicks(row.duration * 1000)
		m:addCondition(c)
		fx(m:getPosition(), row.effect)
	end
	return true
end

KINDS.cleanse = function(row, player)
	for _, c in ipairs(BAD_CONDITIONS) do
		player:removeCondition(c)
	end
	fx(player:getPosition(), row.effect)
	return true
end

KINDS.purify = function(row, player)
	for _, m in ipairs(partyAround(player, row.radius)) do
		for _, c in ipairs(BAD_CONDITIONS) do
			m:removeCondition(c)
		end
		fx(m:getPosition(), row.effect)
	end
	return true
end

KINDS.levitate = function(row, player, var)
	local param = var:getString():lower()
	local from = player:getPosition()
	if param ~= "up" and param ~= "down" then
		player:sendCancelMessage("Say: skystep up, or skystep down.")
		return false
	end
	local to = Position(from)
	to:getNextPosition(player:getDirection())
	local dz = param == "up" and -1 or 1
	local tile = Tile(Position(to.x, to.y, to.z + dz))
	-- You can only climb through a gap: going up, nothing may be above your head; going down, the tile in front of
	-- you must have no floor. Without this, Skystep passed through solid floors and ceilings.
	local gapPos = param == "up" and Position(from.x, from.y, from.z - 1) or Position(to.x, to.y, to.z)
	local gapTile = Tile(gapPos)
	local gapFree = SpireSpells.levitateGapFree(gapTile ~= nil and gapTile:getGround() ~= nil)
	local destZone = SpirePvP and SpirePvP.zoneAt(Position(to.x, to.y, to.z + dz)) or "open"
	if gapFree and destZone ~= "bossroom" and tile and tile:getGround() and not tile:hasFlag(bit.bor(TILESTATE_IMMOVABLEBLOCKSOLID, TILESTATE_FLOORCHANGE)) then
		if player:move(tile, bit.bor(FLAG_IGNOREBLOCKITEM, FLAG_IGNOREBLOCKCREATURE)) == RETURNVALUE_NOERROR then
			fx(player:getPosition(), row.effect)
			return true
		end
	end
	player:sendCancelMessage(RETURNVALUE_NOTPOSSIBLE)
	return false
end

KINDS.food = function(row, player)
	local foods = { 3582, 3577, 3600, 3725, 3606 }
	player:addItem(foods[math.random(#foods)], 1)
	fx(player:getPosition(), row.effect)
	return true
end

-- Haste also breaks slows and roots (as in Tibia): the everyday counter to a Mystic's roots (DESIGN 6.7)
KINDS.haste = function(row, player)
	player:removeCondition(CONDITION_PARALYZE)
	local c = Condition(CONDITION_HASTE)
	c:setParameter(CONDITION_PARAM_TICKS, row.duration * 1000)
	SpireSpells.setSpeed(c, row.speed)
	player:addCondition(c)
	fx(player:getPosition(), row.effect)
	return true
end

-- Tailwind: haste for the whole party nearby, which also frees them from slows and roots
KINDS.party_haste = function(row, player)
	for _, m in ipairs(partyAround(player, row.radius)) do
		m:removeCondition(CONDITION_PARALYZE)
		local c = Condition(CONDITION_HASTE)
		c:setParameter(CONDITION_PARAM_TICKS, row.duration * 1000)
		SpireSpells.setSpeed(c, row.speed)
		m:addCondition(c)
		fx(m:getPosition(), row.effect)
		if row.dodge then -- ST1 Wayfarer's Stride: a few seconds of dodging for everyone it touches
			SpireBuffs.dodge[m:getId()] = { untilTime = os.time() + row.dodge.duration, pct = row.dodge.pct }
		end
	end
	return true
end

-- The Vanguard's challenge (Jay, 2026-12-22: "the challenge spell would probably be the much better option", for the tank
-- to hold a boss). A challenged monster turns on the caster, walks to the caster, and for SpireSpells.TAUNT_HOLD seconds does not
-- choose another target by itself (the engine's challenge, as Tibia's own). Played 2026-12-22: the old setTarget turned
-- only the monster's target, not whom it walks to, so a melee monster stood beside the other player hitting nobody, and a
-- boss went back to the nearest player at its next target change. Only wild monsters: never a player, a companion or any
-- other summon. Returns true when the monster turned.
SpireSpells.TAUNT_HOLD = 6
SpireSpells.challenged = SpireSpells.challenged or {} -- monster id -> { caster = creature id, untilTime = os.time() }
SpireSpells.holdPutBack = SpireSpells.holdPutBack or 0 -- (tests) how often the hold had to turn a monster back
function SpireSpells.challenge(m, caster, seconds)
	if not (m and caster and m ~= caster and m:isMonster() and not m:getMaster()) then
		return false
	end
	local secs = seconds or SpireSpells.TAUNT_HOLD
	local ms = math.floor(secs * 1000)
	m:addTarget(caster, true)
	doChallengeCreature(caster, m, ms) -- the engine's own challenge: it stops the monster's own target changes
	if m:getTarget() ~= caster then
		m:selectTarget(caster)
	end
	if m:getTarget() ~= caster then
		return false
	end
	SpireSpells.challenged[m:getId()] = { caster = caster:getId(), untilTime = os.time() + secs }
	return true
end

-- Played 2026-12-22: a boss's own scripts and the engine could still turn it away within half a second (the Axe-Lord
-- went back to the nearest player). Five times a second, a challenged monster that looks elsewhere is turned back to the
-- caster until the hold ends. The hold ends early when the caster dies, leaves, goes out of sight or into a safe zone.
local holdTick = GlobalEvent("SpireTauntHold")
local function holdStep(mid, h, now)
	local m, c = Monster(mid), Creature(h.caster)
	local keep = m and c and now < h.untilTime and c:getHealth() > 0
	if keep then
		local mp, cp = m:getPosition(), c:getPosition()
		local tile = Tile(cp)
		keep = mp.z == cp.z and math.max(math.abs(mp.x - cp.x), math.abs(mp.y - cp.y)) <= 8
			and not (tile and tile:hasFlag(TILESTATE_PROTECTIONZONE))
	end
	if not keep then
		SpireSpells.challenged[mid] = nil
	elseif m:getTarget() ~= c then
		m:addTarget(c, true)
		m:selectTarget(c)
		SpireSpells.holdPutBack = SpireSpells.holdPutBack + 1
	end
end
function holdTick.onThink(interval)
	local now = os.time()
	for mid, h in pairs(SpireSpells.challenged) do
		local ok, err = pcall(holdStep, mid, h, now)
		if not ok then
			SpireSpells.challenged[mid] = nil
			logger.error("[SpireTauntHold] {}", tostring(err))
		end
	end
	return true
end
holdTick:interval(200)
holdTick:register()

-- The look is Tibia's own for its challenge spell (Jay, 2026-12-23: "keep exeta res ... and the effects with it.
-- tibia players know it"): the red shimmer on every tile the cry reaches, whether or not a monster stands there.
-- Pure: how far a challenge reaches. Bounty Warden Cass's quest (FB22, lib/spirebound/quests.lua) widens the Vanguard's
-- own Challenge from the 3x3 to the 7x7; nothing else about the spell changes.
function SpireSpells.challengeReach(row, upgraded)
	return upgraded and math.max(row.radius, SpireQuests.CHALLENGE_REACH) or row.radius
end

KINDS.taunt = function(row, player)
	local centre = player:getPosition()
	local radius = SpireSpells.challengeReach(row, SpireQuests and SpireQuests.hasChallengeReach and SpireQuests.hasChallengeReach(player))
	for _, c in ipairs(SpireSpells.around(centre, radius)) do
		SpireSpells.challenge(c, player, row.hold)
	end
	for dx = -radius, radius do
		for dy = -radius, radius do
			local pos = Position(centre.x + dx, centre.y + dy, centre.z)
			local tile = Tile(pos)
			if tile and tile:getGround() and not tile:hasProperty(CONST_PROP_BLOCKPROJECTILE) and centre:isSightClear(pos) then
				fx(pos, row.effect)
			end
		end
	end
	return true
end

KINDS.dash = function(row, player)
	local target = player:getTarget()
	if not target then
		player:sendCancelMessage("You need a target to charge.")
		return false
	end
	if player:getPosition():getDistance(target:getPosition()) <= 1 then
		player:sendCancelMessage("You are already next to your target.")
		return false
	end
	local pos = player:getPosition()
	for _ = 1, row.tiles do
		local dx, dy = stepToward(pos, target:getPosition())
		local nxt = Position(pos.x + dx, pos.y + dy, pos.z)
		if (dx == 0 and dy == 0) or not walkable(nxt) then
			break
		end
		pos = nxt
	end
	if pos == player:getPosition() then
		player:sendCancelMessage(RETURNVALUE_NOTPOSSIBLE)
		return false
	end
	player:teleportTo(pos, true)
	fx(pos, row.effect)
	return true
end

KINDS.leap_away = function(row, player)
	local target = player:getTarget()
	local pos = player:getPosition()
	local dx, dy
	if target then
		dx, dy = stepToward(target:getPosition(), pos)
	else
		local d = player:getDirection()
		dx = d == DIRECTION_EAST and -1 or (d == DIRECTION_WEST and 1 or 0)
		dy = d == DIRECTION_SOUTH and -1 or (d == DIRECTION_NORTH and 1 or 0)
	end
	if dx == 0 and dy == 0 then
		dy = 1
	end
	local dest = pos
	for _ = 1, row.tiles do
		local nxt = Position(dest.x + dx, dest.y + dy, dest.z)
		if not walkable(nxt) then
			break
		end
		dest = nxt
	end
	if dest == pos then
		player:sendCancelMessage(RETURNVALUE_NOTPOSSIBLE)
		return false
	end
	if row.shoves then -- a look for each way the player can go, shown on the tile they leave (Hawk's Retreat's wing-beat)
		local look = row.shoves[(dy + 1) * 3 + dx + 2]
		fx(pos, look)
		local step, nth = Position(pos.x + dx, pos.y + dy, pos.z), 1
		while step ~= dest and nth < row.tiles do -- and again on each tile passed, a moment later: the wing-beat follows them
			fxAfter(step, look, nth * 90)
			step, nth = Position(step.x + dx, step.y + dy, step.z), nth + 1
		end
	end
	player:teleportTo(dest, true)
	fx(dest, row.effect)
	return true
end

KINDS.blink = function(row, player)
	local pos = player:getPosition()
	local dest = pos
	for _ = 1, row.tiles do
		local nxt = Position(dest)
		nxt:getNextPosition(player:getDirection())
		if not walkable(nxt) then
			break
		end
		dest = nxt
	end
	if dest == pos then
		player:sendCancelMessage(RETURNVALUE_NOTPOSSIBLE)
		return false
	end
	player:teleportTo(dest, true)
	fx(dest, row.effect)
	return true
end

KINDS.dr_self = function(row, player)
	SpireBuffs.addReduction(player:getId(), row.pct, row.duration)
	fx(player:getPosition(), row.effect)
	if row.taunt then -- ST1b Iron Bastion: nobody can push you while it lasts (scripts/spirebound/progression.lua)
		SpireBuffs.unpushable[player:getId()] = os.time() + row.duration
	end
	if row.taunt then -- ST1 Iron Bastion: every monster close by turns on you
		for _, c in ipairs(SpireSpells.around(player:getPosition(), row.taunt)) do
			if SpireSpells.challenge(c, player, row.duration) then
				fx(c:getPosition(), CONST_ME_ANGRY_NOTES or CONST_ME_MAGIC_RED)
			end
		end
	end
	return true
end

-- ST1 Riposte Guard (Bladeward): a stance; melee hits taken strike back (the damage event below)
KINDS.riposte = function(row, player)
	SpireBuffs.riposte[player:getId()] = { untilTime = os.time() + row.duration, pct = row.pct }
	fx(player:getPosition(), row.effect)
	return true
end

-- ST1 Hunter's Snare (Snareweaver): traps on the ring around you; the first monster to step on one is held
KINDS.snare_ring = function(row, player)
	local centre, pid = player:getPosition(), player:getId()
	local traps = {}
	for _, t in ipairs(SpireSpells.areaOffsets("ring" .. (row.radius or 2), 0)) do
		local pos = Position(centre.x + t.dx, centre.y + t.dy, centre.z)
		if walkable(pos) then
			traps[#traps + 1] = { pos = pos, live = true }
			fx(pos, row.effect)
		end
	end
	for tick = 1, row.duration * 2 do
		SpireSpells.later(tick * 500, pid, function(caster)
			for _, tr in ipairs(traps) do
				if tr.live then
					local tile = Tile(tr.pos)
					for _, c in ipairs(tile and tile:getCreatures() or {}) do
						if tr.live and SpireSpells.affects(c, caster) then
							tr.live = false
							SpireSpells.pin(c, row.hold, 0.9, caster)
							fx(tr.pos, CONST_ME_ROOTS)
						end
					end
					if tr.live and tick % 4 == 0 then
						fx(tr.pos, CONST_ME_GROUNDSHAKER)
					end
				end
			end
		end)
	end
	return true
end

KINDS.dr_target = function(row, player, var)
	local target = allyTarget(player, var)
	if not target then
		return false
	end
	SpireBuffs.addReduction(target:getId(), buffed(player, row.pct), row.duration)
	shootFx(player:getPosition(), target:getPosition(), row.shoot)
	fx(target:getPosition(), row.effect)
	return true
end

KINDS.dr_party = function(row, player)
	for _, m in ipairs(partyAround(player, row.radius)) do
		SpireBuffs.addReduction(m:getId(), buffed(player, row.pct), row.duration)
		fx(m:getPosition(), row.effect)
	end
	return true
end

KINDS.dr_adjacent = function(row, player)
	for _, m in ipairs(partyAround(player, 1)) do
		if m ~= player then
			SpireBuffs.addReduction(m:getId(), row.pct, row.duration)
			fx(m:getPosition(), row.effect)
		end
	end
	SpireBuffs.addReduction(player:getId(), math.floor(row.pct / 2), row.duration)
	return true
end

KINDS.undying = function(row, player)
	SpireBuffs.undying[player:getId()] = os.time() + row.duration
	fx(player:getPosition(), row.effect)
	return true
end

KINDS.party_buff = function(row, player)
	local amount = buffed(player, row.amount)
	for _, m in ipairs(partyAround(player, row.radius or 5)) do
		local c = Condition(CONDITION_ATTRIBUTES)
		c:setParameter(CONDITION_PARAM_SUBID, 88)
		c:setParameter(CONDITION_PARAM_TICKS, row.duration * 1000)
		if row.buff == "melee" then
			c:setParameter(CONDITION_PARAM_SKILL_MELEEPERCENT, 100 + amount)
		elseif row.buff == "distance" then
			c:setParameter(CONDITION_PARAM_SKILL_DISTANCEPERCENT, 100 + amount)
		elseif row.buff == "crit" then
			c:setParameter(CONDITION_PARAM_SKILL_CRITICAL_HIT_CHANCE, amount * 100)
		elseif row.buff == "magic" then
			c:setParameter(CONDITION_PARAM_STAT_MAGICPOINTSPERCENT, 100 + amount)
		end
		c:setParameter(CONDITION_PARAM_BUFF_SPELL, true)
		m:addCondition(c)
		fx(m:getPosition(), row.effect)
	end
	return true
end

KINDS.slow_area = function(row, player)
	local pos = player:getPosition()
	for _, c in ipairs(SpireSpells.around(pos, row.radius)) do
		if SpireSpells.affects(c, player) and SpireSpells.pin(c, row.duration, 0.45, player) then
			fx(c:getPosition(), row.effect)
		end
	end
	return true
end

KINDS.root = function(row, player)
	local target = player:getTarget()
	if not target then
		player:sendCancelMessage("You need a target.")
		return false
	end
	SpireSpells.pin(target, row.duration, 0.9, player)
	shootFx(player:getPosition(), target:getPosition(), row.shoot)
	fx(target:getPosition(), row.effect)
	return true
end

KINDS.reveal = function(row, player)
	local pos = player:getPosition()
	for _, c in ipairs(SpireSpells.around(pos, row.radius)) do
		if c:isMonster() and c:getCondition(CONDITION_INVISIBLE) then
			c:removeCondition(CONDITION_INVISIBLE)
			fx(c:getPosition(), row.effect)
		end
	end
	return true
end

KINDS.mark = function(row, player)
	local target = player:getTarget()
	if not target or not target:isMonster() then
		player:sendCancelMessage("You need a monster as your target.")
		return false
	end
	SpireBuffs.addMark(target:getId(), row.pct, row.duration)
	shootFx(player:getPosition(), target:getPosition(), row.shoot)
	fx(target:getPosition(), row.effect)
	return true
end

KINDS.invisible = function(row, player)
	local c = Condition(CONDITION_INVISIBLE)
	c:setParameter(CONDITION_PARAM_TICKS, row.duration * 1000)
	player:addCondition(c)
	fx(player:getPosition(), row.effect)
	return true
end

KINDS.manashield = function(row, player)
	local c = Condition(CONDITION_MANASHIELD)
	c:setParameter(CONDITION_PARAM_TICKS, row.duration * 1000)
	player:addCondition(c)
	fx(player:getPosition(), row.effect)
	return true
end

KINDS.heal_last_stand = function(row, player)
	local mn, mx = formula(row, player)
	local missing = 1 - player:getHealth() / player:getMaxHealth()
	player:addHealth(math.floor(math.random(mn, mx) * (1 + missing * 2)))
	fx(player:getPosition(), row.effect)
	return true
end

KINDS.heal_zone = function(row, player)
	local center = player:getPosition()
	local pid = player:getId()
	for tick = 0, row.duration - 1 do
		addEvent(function()
			local caster = Player(pid)
			if not caster then
				return
			end
			local mn, mx = formula(row, caster)
			for _, c in ipairs(SpireSpells.around(center, row.radius, nil, true)) do
				local party = caster:getParty()
				if c == caster or (party and c:getParty() == party) then
					c:addHealth(math.random(mn, mx))
					fx(c:getPosition(), CONST_ME_MAGIC_GREEN)
				end
			end
			-- the mark shows the whole healing ground (the lead, 2026-12-23), not only its centre
			for dx = -row.radius, row.radius do
				for dy = -row.radius, row.radius do
					local pos = Position(center.x + dx, center.y + dy, center.z)
					local tile = Tile(pos)
					if tile and tile:getGround() and not tile:hasProperty(CONST_PROP_BLOCKPROJECTILE) and center:isSightClear(pos) then
						fx(pos, row.effect)
					end
				end
			end
		end, tick * 1000)
	end
	return true
end

KINDS.break_free = function(row, player)
	player:removeCondition(CONDITION_PARALYZE)
	player:removeCondition(CONDITION_ROOTED)
	fx(player:getPosition(), row.effect)
	return true
end

KINDS.decoy = function(row, player)
	local m = Game.createMonster(row.monster, player:getPosition(), true, false)
	if not m then
		player:sendCancelMessage(RETURNVALUE_NOTENOUGHROOM)
		return false
	end
	local pos = m:getPosition()
	for _, c in ipairs(SpireSpells.around(pos, 4)) do
		if c:isMonster() and c ~= m and not c:getMaster() then
			c:setTarget(m)
		end
	end
	fx(pos, row.effect)
	local mid = m:getId()
	addEvent(function()
		local d = Creature(mid)
		if d then
			d:getPosition():sendMagicEffect(CONST_ME_POFF)
			d:remove()
		end
	end, row.duration * 1000)
	return true
end

-- Conjuring turns one blank rune (sold by the Runewright) into runes, as ECONOMY.md assumes
KINDS.conjure = function(row, player)
	if not player:removeItem(SpireSpells.BLANK_RUNE, 1) then
		player:sendCancelMessage("You need a blank rune. The Runewright sells them.")
		return false
	end
	player:addItem(row.item, row.count)
	fx(player:getPosition(), row.effect)
	return true
end

KINDS.summon = function(row, player)
	if #player:getSummons() >= 1 then
		player:sendCancelMessage("You already have a companion.")
		return false
	end
	local m = Game.createMonster(row.monster, player:getPosition(), true, false)
	if not m then
		player:sendCancelMessage(RETURNVALUE_NOTENOUGHROOM)
		return false
	end
	m:setMaster(player)
	fx(m:getPosition(), row.effect)
	return true
end

-- ---------------------------------------------------------------------------------------------------------------
-- Attacks. Every hit goes through a Combat object, so damage follows the normal PvP and armour rules. The numbers
-- of the hit being dealt right now sit in `cast` (set just before the Combat runs), which lets one spell deal
-- several different hits: stages of an area, chain jumps with falloff, execute bonuses.
local cast = { mn = 0, mx = 0 }

local function makeCombat(row, tag)
	local combat = Combat()
	combat:setParameter(COMBAT_PARAM_TYPE, row.element)
	if row.element == COMBAT_PHYSICALDAMAGE then
		combat:setParameter(COMBAT_PARAM_BLOCKARMOR, true)
	end
	local fname = "SpireSpellFormula_" .. tag
	_G[fname] = function()
		return -cast.mn, -cast.mx
	end
	combat:setCallback(CALLBACK_PARAM_LEVELMAGICVALUE, fname)
	return combat
end

-- A spell of several elements (row.elements, SP3) carries one Combat for each.
local function makeCombats(row, tag)
	if not row.elements then
		return makeCombat(row, tag)
	end
	local list = {}
	for k, element in ipairs(row.elements) do
		list[k] = makeCombat({ element = element }, tag .. "e" .. k)
	end
	return list
end

-- Deal mn..mx to the variant. In several elements: an equal share in each, together the whole. Only the first may set
-- off or leave an elemental clash mark: the later ones would clash with it and add damage nobody asked for.
local function strike(player, row, combat, variant, mn, mx)
	if not row.elements then
		cast.mn, cast.mx = mn, mx
		combat:execute(player, variant)
		return
	end
	for k, one in ipairs(combat) do
		cast.mn, cast.mx = SpireSpells.share(mn, k, #combat), SpireSpells.share(mx, k, #combat)
		SpireSpells.quietClash = k > 1
		one:execute(player, variant)
	end
	SpireSpells.quietClash = false
end

-- Bosses cannot be dragged or thrown around (the monster generator marks them as "pushes creatures")
local function movable(c)
	return c and c:isMonster() and not c:getType():canPushCreatures()
end
SpireSpells.movable = movable

-- a wild monster (not somebody's companion)
local function wild(c)
	return c:isMonster() and not c:getMaster()
end

-- Who a slow, pull or zone may affect: wild monsters, and other players only during a Wild PvP arena event
function SpireSpells.affects(c, caster)
	return wild(c) or (c:isPlayer() and c ~= caster and SpireSpells.wildAt(c:getPosition()))
end

-- May this spell move this creature? Monsters (not bosses) always; players only by the Vanguard's spells or in
-- Wild PvP. Damaging spells only get here after the hit landed, so the PvP rules already allowed the attack.
local function canMove(c, row, caster)
	if c:isMonster() then
		return movable(c)
	end
	return c:isPlayer() and c ~= caster and (row.pvpMove == true or SpireSpells.wildAt(c:getPosition()))
end

-- Slide a creature up to `tiles` steps in a direction; stops at walls and other creatures. Returns steps moved.
local function shove(c, dx, dy, tiles, allowed)
	if allowed == nil then
		allowed = movable(c)
	end
	if not allowed or (dx == 0 and dy == 0) then
		return 0
	end
	local pos, moved = c:getPosition(), 0
	for _ = 1, tiles do
		local nxt = Position(pos.x + dx, pos.y + dy, pos.z)
		if not walkable(nxt) then
			break
		end
		pos, moved = nxt, moved + 1
	end
	if moved > 0 then
		c:teleportTo(pos, true)
	end
	return moved
end
SpireSpells.shove = shove

-- move a creature onto a free tile next to the caster (Iron Reach)
local function pullNextTo(player, target)
	local ppos, tpos = player:getPosition(), target:getPosition()
	if ppos:getDistance(tpos) <= 1 then
		return true
	end
	local dx, dy = stepToward(ppos, tpos)
	local spots = { { dx, dy }, { dx, 0 }, { 0, dy }, { dx, -dy }, { -dx, dy }, { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 }, { 1, 1 }, { -1, -1 }, { 1, -1 }, { -1, 1 } }
	for _, sp in ipairs(spots) do
		local pos = Position(ppos.x + sp[1], ppos.y + sp[2], ppos.z)
		if (sp[1] ~= 0 or sp[2] ~= 0) and walkable(pos) then
			target:teleportTo(pos, true)
			fx(pos, CONST_ME_GROUNDSHAKER)
			return true
		end
	end
	return false
end

SpireBuffs.monsterHolds = SpireBuffs.monsterHolds or {}
local function pin(c, seconds, strength, caster)
	-- players: half as long, then a few seconds when they can't be held again (DESIGN 6.7); full in Wild PvP
	local now = os.time()
	if c:isMonster() then -- ST1: the caster's control bonus, then the monster's resistance (style spec 8.3, 9.3)
		local owner = caster and SpireProgress and SpireProgress.owner(caster)
		if owner then
			seconds = seconds * SpireStyle.ccFactor(SpireStyle.get(owner))
		end
		if next(SpireBuffs.monsterHolds) ~= nil and math.random(200) == 1 then -- now and then, forget long-gone monsters
			for id in pairs(SpireBuffs.monsterHolds) do
				if not Creature(id) then
					SpireBuffs.monsterHolds[id] = nil
				end
			end
		end
		local rec = SpireBuffs.monsterHolds[c:getId()] or {}
		SpireBuffs.monsterHolds[c:getId()] = rec
		local share = SpireSpells.monsterHold(rec, now, c:getMaxHealth() >= SpireSpells.HARD_HEALTH)
		if share <= 0 then
			fx(c:getPosition(), CONST_ME_BLOCKHIT)
			return false
		end
		seconds = math.max(1, math.floor(seconds * share + 0.5))
	end
	local secs, heldUntil = SpireSpells.holdSeconds(c:isPlayer(), seconds, SpireBuffs.held[c:getId()], now, SpireSpells.wildAt(c:getPosition()))
	if secs <= 0 then
		return false
	end
	if heldUntil then
		SpireBuffs.held[c:getId()] = heldUntil
	end
	local cond = Condition(CONDITION_PARALYZE)
	cond:setParameter(CONDITION_PARAM_TICKS, secs * 1000)
	SpireSpells.setSpeed(cond, -strength)
	c:addCondition(cond)
	return true
end
SpireSpells.pin = pin

-- Bleeding / burning after the hit (Rending Blow, Searing Brand): each tick is a share of the spell's average hit
local function applyDot(row, player, target)
	if not row.dot or not target or target:getHealth() <= 0 then
		return
	end
	local mn, mx = formula(row, player)
	local per = math.max(1, math.floor((mn + mx) / 2 * row.dot.pct))
	if target:isPlayer() then -- the engine halves every hit between players (as Tibia does); ticks too
		per = math.max(1, math.floor(per / 2))
	end
	local cond = Condition(row.dot.type)
	cond:setParameter(CONDITION_PARAM_DELAYED, true)
	cond:setParameter(CONDITION_PARAM_OWNER, player:getId())
	cond:addDamage(row.dot.ticks, row.dot.interval, -per)
	target:addCondition(cond)
end

-- What a hit does besides damage. target may be nil (it died); from = where the blow came from (for knock-back).
local function riders(player, row, target, dealt, from)
	if row.leech and dealt > 0 then
		player:addHealth(math.floor(dealt * row.leech))
		fx(player:getPosition(), CONST_ME_MAGIC_RED)
	end
	if not target or target:getHealth() <= 0 then
		return
	end
	applyDot(row, player, target)
	if row.vuln and target:isMonster() then
		SpireBuffs.addMark(target:getId(), row.vuln.pct, row.vuln.duration)
		if row.vuln.jumps then -- ST1 Spellbreaker: when the marked monster dies, the mark moves on (scripts below)
			SpireBuffs.markJump[target:getId()] = { pct = row.vuln.pct, duration = row.vuln.duration, owner = player:getId() }
		end
		if row.vuln.spread then -- and a weaker mark on a couple of monsters nearby (Hex Spread, folded in)
			local n = 0
			for _, c in ipairs(SpireSpells.around(target:getPosition(), row.vuln.spread.range)) do
				if n < row.vuln.spread.count and c ~= target and wild(c) and c:getHealth() > 0 then
					SpireBuffs.addMark(c:getId(), row.vuln.spread.pct, row.vuln.duration)
					fx(c:getPosition(), CONST_ME_MAGIC_RED)
					n = n + 1
				end
			end
		end
	end
	if row.drainMana and target:isPlayer() and dealt > 0 then -- Sundering Bolt drains a player's mana (PvP only: monsters have none)
		target:addMana(-math.floor(dealt * row.drainMana))
	end
	if row.healAlly and dealt > 0 then -- Verdant Lash: a share of the damage heals the most hurt party member near you
		local best, worst = nil, 2
		for _, m in ipairs(partyAround(player, 7)) do
			local share = m:getHealth() / math.max(1, m:getMaxHealth())
			if share < worst then
				best, worst = m, share
			end
		end
		if best then
			best:addHealth(math.floor(dealt * row.healAlly))
			fx(best:getPosition(), CONST_ME_MAGIC_GREEN)
		end
	end
	if row.push and from then
		local dx, dy = stepToward(from, target:getPosition())
		shove(target, dx, dy, row.push, canMove(target, row, player))
	end
	if row.pull and canMove(target, row, player) then
		pullNextTo(player, target)
		if target:isMonster() then
			target:setTarget(player)
		end
	end
	if row.root and pin(target, row.root, 0.9, player) then
		fx(target:getPosition(), CONST_ME_ROOTS)
	end
	if row.slow and SpireSpells.affects(target, player) then
		if type(row.slow) == "table" then -- SP2 Hobble: its own length and strength
			pin(target, row.slow.seconds, row.slow.strength, player)
		else
			pin(target, 2, 0.3, player)
		end
	end
end

-- One hit on one creature. Returns the damage dealt.
-- May this caster's spell hurt that creature? Players go through the same PvP rules as any attack (newbie and
-- new-climber protection, level range, town, arena, siege); the refusal message is sent to the caster.
local function mayHurt(player, c)
	if not c:isPlayer() or c == player or not SpirePvP or not SpirePvP.attackResult then
		return true
	end
	return SpirePvP.attackResult(player, c) == RETURNVALUE_NOERROR
end
SpireSpells.mayHurt = mayHurt

local function hitCreature(player, row, combat, target, mult, vis, from)
	if SpireSpells.aggressive(row) and not mayHurt(player, target) then
		return 0
	end
	local tid, tpos = target:getId(), target:getPosition()
	local before = target:getHealth()
	local mn, mx = formula(row, player)
	SpireClash.burst[tid] = nil
	strike(player, row, combat, Variant(tid), math.floor(mn * mult), math.floor(mx * mult))
	fx(tpos, vis.effect)
	-- a hit that set off an elemental clash shows the clash burst and no second hit look (Jay, 2026-12-23, on Volt
	-- Strike landing on a burning monster: "the blue throws it off and makes it hard to tell whats happening")
	if SpireClash.burst[tid] then
		SpireClash.burst[tid] = nil
	else
		fxAfter(tpos, vis.impact2, vis.rankDelay or row.rankDelay) -- Frost Strike's waits for the stock ice block (about 0.9 s) to clear
	end
	local after = Creature(tid)
	local dealt = before - (after and after:getHealth() or 0)
	if dealt > 0 then
		riders(player, row, after, dealt, from or player:getPosition())
	end
	return dealt
end

-- One hit on everything standing on a tile (walls and tiles out of sight are skipped). Returns the damage dealt.
local function hitTile(player, row, combat, pos, mult, vis, from)
	local tile = Tile(pos)
	if not tile or not tile:getGround() or tile:hasProperty(CONST_PROP_BLOCKPROJECTILE) or not from:isSightClear(pos) then
		return 0
	end
	local seen, blocked = {}, false
	for _, c in ipairs(tile:getCreatures() or {}) do
		if c ~= player then
			if SpireSpells.aggressive(row) and not mayHurt(player, c) then
				blocked = true -- a protected player stands here: hit the others one by one below
			else
				table.insert(seen, { id = c:getId(), hp = c:getHealth() })
			end
		end
	end
	if row.element == COMBAT_FIREDAMAGE then
		SpireSpells.burnVines(pos) -- fire burns the Mystic's vine walls (DESIGN 6.7)
	end
	local mn, mx = formula(row, player)
	mn, mx = math.floor(mn * mult), math.floor(mx * mult)
	if blocked then
		for _, s in ipairs(seen) do
			strike(player, row, combat, Variant(s.id), mn, mx)
		end
	else
		strike(player, row, combat, Variant(pos), mn, mx)
	end
	fx(pos, vis.effect)
	local total = 0
	for _, s in ipairs(seen) do
		local c = Creature(s.id)
		local dealt = s.hp - (c and c:getHealth() or 0)
		if dealt > 0 then
			total = total + dealt
			riders(player, row, c, dealt, from)
		end
	end
	return total
end

-- run fn now (no wait) or later; the caster is looked up again when it runs, because they may have left
local function later(ms, pid, fn)
	if ms <= 0 then
		fn(Player(pid))
		return
	end
	addEvent(function()
		local caster = Player(pid)
		if caster then
			fn(caster)
		end
	end, ms)
end
SpireSpells.later = later

-- Area attacks play out in stages (SpireSpells.stages): rings outward, rows away from you, a spiral, or a rain.
local function castArea(player, row, combat, var)
	local origin = player:getPosition()
	local centre, dir, from = origin, 0, origin
	if ON_TARGET[row.area] then
		local target = Creature(var:getNumber()) or player:getTarget()
		if not target then
			return false
		end
		centre, from = target:getPosition(), target:getPosition()
	elseif DIRECTIONAL[row.area] then
		dir = player:getDirection()
	end
	local vis = looks(row, player)
	local stages, step = SpireSpells.stages(row, dir, math.random)
	local delay = row.delay or 0
	showMore(row, origin, centre)
	local lead = delay > 0 and math.min(row.lead or 0, delay) or 0
	-- the look of one tile: its own element's in a spell of several; nothing at the hit when it started before it
	local function tileVis(t)
		if not row.effects and lead == 0 then
			return vis
		end
		return setmetatable({ effect = lead == 0 and SpireSpells.tileLook(row.effects, t.dx, t.dy) or 0 }, { __index = vis })
	end
	if row.skyshot then -- the shot goes up and comes down later
		shootFx(origin, Position(origin.x - 2, origin.y - 6, origin.z), row.skyshot)
	elseif delay == 0 then
		shootFx(origin, centre, vis.shoot)
	end
	if row.lance and SpireFxNext.ON and DIRECTIONAL[row.area] then -- the long arrow flies the length of the line
		local far, reach = origin, 0
		for _, stage in ipairs(stages) do
			for _, t in ipairs(stage) do
				local pos = Position(centre.x + t.dx, centre.y + t.dy, centre.z)
				local tile = Tile(pos)
				local d = math.max(math.abs(t.dx), math.abs(t.dy))
				if d > reach and tile and tile:getGround() and not tile:hasProperty(CONST_PROP_BLOCKPROJECTILE) and origin:isSightClear(pos) then
					far, reach = pos, d
				end
			end
		end
		shootFx(origin, far, row.lance)
	end
	if row.warn or row.warns then -- warnAt: the mark starts this late, so that it ends as the hit lands
		later(row.warnAt or 0, player:getId(), function()
			for _, stage in ipairs(stages) do
				for _, t in ipairs(stage) do
					local pos = Position(centre.x + t.dx, centre.y + t.dy, centre.z)
					if Tile(pos) and from:isSightClear(pos) then
						fx(pos, row.warns and SpireSpells.tileLook(row.warns, t.dx, t.dy) or row.warn)
					end
				end
			end
		end)
	end
	local pid = player:getId()
	if row.poisonGround then -- ST1 Worldvine Grasp: the thorns stay in the ground and poison anything inside
		local mn, mx = formula(row, player)
		local per = math.max(1, math.floor((mn + mx) / 2 * row.poisonGround.share))
		local tiles = {}
		for _, stage in ipairs(stages) do
			for _, t in ipairs(stage) do
				tiles[#tiles + 1] = Position(centre.x + t.dx, centre.y + t.dy, centre.z)
			end
		end
		for tick = 1, row.poisonGround.duration do
			later(delay + #stages * step + tick * 1000, pid, function(caster)
				for _, pos in ipairs(tiles) do
					local tile = Tile(pos)
					if tile then
						fx(pos, CONST_ME_SMALLPLANTS)
						for _, c in ipairs(tile:getCreatures() or {}) do
							if c ~= caster and SpireSpells.affects(c, caster) and mayHurt(caster, c) then
								doTargetCombatHealth(caster, c, COMBAT_EARTHDAMAGE, -per, -per, CONST_ME_NONE, ORIGIN_SPELL)
							end
						end
					end
				end
			end)
		end
	end
	if row.hexMark then -- ST1b Hex Spread (Spellbreaker): a weaker mark on the monsters the area caught, nearest first
		later(delay + #stages * step + 50, pid, function(caster)
			local caught = {}
			for _, stage in ipairs(stages) do
				for _, t in ipairs(stage) do
					local tile = Tile(Position(centre.x + t.dx, centre.y + t.dy, centre.z))
					for _, c in ipairs(tile and tile:getCreatures() or {}) do
						if wild(c) and c:getHealth() > 0 then
							caught[#caught + 1] = { c = c, d = math.abs(t.dx) + math.abs(t.dy) }
						end
					end
				end
			end
			table.sort(caught, function(a, b) return a.d < b.d end)
			for k = 1, math.min(row.hexMark.count, #caught) do
				local c = caught[k].c
				local m = SpireBuffs.mark[c:getId()]
				if not (m and m.untilTime >= os.time() and m.pct > row.hexMark.pct) then -- never weaken a Sundering Bolt mark
					SpireBuffs.addMark(c:getId(), row.hexMark.pct, row.hexMark.duration)
				end
				fx(c:getPosition(), CONST_ME_MAGIC_RED)
			end
		end)
	end
	-- a signature area spell's rank look (rank 2 and up): once on the caster's tile, or on every tile it strikes
	if vis.impact2 and row.rankAt == "caster" then
		later(delay, pid, function()
			fxAfter(origin, vis.impact2)
		end)
	end
	for i, stage in ipairs(stages) do
		if lead > 0 then
			later(delay + (i - 1) * step - lead, pid, function()
				for _, t in ipairs(stage) do
					local pos = Position(centre.x + t.dx, centre.y + t.dy, centre.z)
					local tile = Tile(pos)
					if tile and tile:getGround() and not tile:hasProperty(CONST_PROP_BLOCKPROJECTILE) and from:isSightClear(pos) then
						fx(pos, row.effects and SpireSpells.tileLook(row.effects, t.dx, t.dy) or vis.effect)
					end
				end
			end)
		end
		later(delay + (i - 1) * step, pid, function(caster)
			for _, t in ipairs(stage) do
				local pos = Position(centre.x + t.dx, centre.y + t.dy, centre.z)
				if delay > 0 and row.shoot then -- delayed strikes fall from the sky
					shootFx(Position(pos.x - 3, pos.y - 5, pos.z), pos, row.shoot)
				end
				SpireSpells.areaNow = true -- ST1: area spells count as "area" for the style passives (Cinderheart, Deadeye)
				hitTile(caster, row, combat, pos, 1, tileVis(t), from)
				SpireSpells.areaNow = false
				if vis.impact2 and row.rankAt == "tiles" then
					local tile = Tile(pos)
					if tile and tile:getGround() and not tile:hasProperty(CONST_PROP_BLOCKPROJECTILE) and from:isSightClear(pos) then
						fxAfter(pos, vis.impact2, row.rankDelay) -- the waves' own looks run long: their rank look waits for them
					end
				end
			end
		end)
	end
	return true
end

-- the nearest wild monster to `pos` within `range` that is not in `done`
local function nextInChain(pos, range, done)
	local best, bestDist
	for _, c in ipairs(SpireSpells.around(pos, range)) do
		if wild(c) and not done[c:getId()] and c:getHealth() > 0 and pos:isSightClear(c:getPosition()) then
			local d = pos:getDistance(c:getPosition())
			if not best or d < bestDist then
				best, bestDist = c, d
			end
		end
	end
	return best
end

local function dashNextTo(player, target, tiles)
	local pos = player:getPosition()
	for _ = 1, tiles do
		local dx, dy = stepToward(pos, target:getPosition())
		local nxt = Position(pos.x + dx, pos.y + dy, pos.z)
		if (dx == 0 and dy == 0) or not walkable(nxt) then
			break
		end
		pos = nxt
	end
	if pos ~= player:getPosition() then
		fx(player:getPosition(), CONST_ME_BLOODYSTEPS)
		player:teleportTo(pos, true)
	end
end

local FORK_VIS = { effect = 0 } -- the fork's picture is already on the tile

-- Single-target attacks: one hit, several hits in a row, a chain, with optional leap, execute and opener bonuses.
local function castTarget(player, row, combat, var)
	local target = Creature(var:getNumber()) or player:getTarget()
	if not target then
		return false
	end
	local vis = looks(row, player)
	if row.dashTo then
		dashNextTo(player, target, row.range or 4)
	end
	local bonus = SpireSpells.pvpBonus(SpireSpells.riderBonus(row, target:getHealth() / math.max(1, target:getMaxHealth())), target:isPlayer())
	local mult = 1 + bonus
	local pid, tid = player:getId(), target:getId()
	SpireSpells.LAST[pid] = { words = row.words, mult = mult, finale = false, extra = row.extraMana or 0 } -- read by the real-cast tests (/rv spstate)
	shootFx(player:getPosition(), target:getPosition(), vis.shoot)
	if bonus > 0 then
		SpireSpells.critMark(target:getPosition())
	end
	if SpireFxNext.ON and row.execute and row.execute.effect and target:getHealth() / math.max(1, target:getMaxHealth()) <= row.execute.below then
		fx(target:getPosition(), row.execute.effect) -- the finishing cut (Hew): its own red look on a monster nearly down
	end
	if row.ringFx then
		for _, t in ipairs(SpireSpells.areaOffsets("ring1", 0)) do
			fx(Position(target:getPosition().x + t.dx, target:getPosition().y + t.dy, target:getPosition().z), row.ringFx)
		end
	end
	local lastPos = target:getPosition()
	showMore(row, player:getPosition(), lastPos)
	if row.charge then -- ST1 Heart of Cinders: a warning sigil, then the hit lands
		fx(target:getPosition(), row.warn or CONST_ME_FIREAREA)
		later(row.charge, pid, function(caster)
			local t = Creature(tid)
			if t and t:getHealth() > 0 and t:getPosition().z == caster:getPosition().z and caster:getPosition():getDistance(t:getPosition()) <= (row.range or 7) + 2 then
				shootFx(caster:getPosition(), t:getPosition(), vis.shoot)
				hitCreature(caster, row, combat, t, mult, vis)
			end
		end)
		return true
	end
	if row.fork then -- Forked Arc: the dart flies, lands, and lightning forks out of it over the tiles around
		later(SpireSpells.flightTime(player:getPosition(), lastPos), pid, function(caster)
			local t = Creature(tid)
			local at = lastPos
			if t and t:getHealth() > 0 and t:getPosition().z == lastPos.z and t:getPosition():getDistance(lastPos) <= 1 then
				at = t:getPosition()
				hitCreature(caster, row, combat, t, mult, vis)
			end
			for i, d in ipairs(SpireSpells.FORK_TILES) do
				local pos = Position(at.x + d[1], at.y + d[2], at.z)
				local tile = Tile(pos)
				if tile and tile:getGround() and not tile:hasProperty(CONST_PROP_BLOCKPROJECTILE) and at:isSightClear(pos) then
					fx(pos, row.fork.looks and row.fork.looks[i] or vis.effect)
					for _, c in ipairs(tile:getCreatures() or {}) do
						if wild(c) and c:getId() ~= tid and c:getHealth() > 0 then
							hitCreature(caster, row, combat, c, mult * row.fork.share, FORK_VIS)
						end
					end
				end
			end
		end)
		return true
	end
	hitCreature(player, row, combat, target, mult, vis)
	local visNext = row.hitOnce and setmetatable({ effect = 0 }, { __index = vis }) or vis
	for h = 2, row.hits or 1 do
		local last = row.finale and h == row.hits -- SP2 Comet, Spike: the last hit is the heavy one
		later((h - 1) * (row.hitGap or 150), pid, function(caster)
			local t = Creature(tid)
			if t and t:getHealth() > 0 and t:getPosition().z == caster:getPosition().z and caster:getPosition():getDistance(t:getPosition()) <= 8 then
				if last then
					if SpireSpells.LAST[pid] then
						SpireSpells.LAST[pid].finale = true
					end
					shootFx(caster:getPosition(), t:getPosition(), row.finale.shoot or vis.shoot)
					hitCreature(caster, row, combat, t, mult * row.finale.mult, { effect = row.finale.effect or vis.effect, impact2 = vis.impact2 })
				else
					shootFx(caster:getPosition(), t:getPosition(), vis.shoot)
					hitCreature(caster, row, combat, t, mult, visNext)
				end
			end
		end)
	end
	if row.chain then
		local done = { [tid] = true }
		local function jump(n, m)
			later(140, pid, function(caster)
				local nxt = nextInChain(lastPos, row.chain.range, done)
				if not nxt then
					return
				end
				done[nxt:getId()] = true
				shootFx(lastPos, nxt:getPosition(), vis.shoot)
				lastPos = nxt:getPosition()
				hitCreature(caster, row, combat, nxt, m, vis)
				if n < row.chain.jumps then
					jump(n + 1, m * row.chain.falloff)
				end
			end)
		end
		jump(1, mult * row.chain.falloff)
	end
	return true
end

-- Zones: tiles that keep hurting (and/or slowing) for a few seconds. One tick a second, the first at once.
local function runZone(player, row, combat, tiles)
	local vis = looks(row, player)
	local pid = player:getId()
	-- a hand-drawn ground (a loop of one second) is shown once a second by the damage tick, never between ticks
	-- (row.ground: one loop on every tile; row.grounds: a list, each tile's loop chosen once by its place on the map)
	local ground = false
	local visAt = {}
	local bare = player:getPosition()
	for i, pos in ipairs(tiles) do
		local loop = SpireSpells.groundLook(row, pos, SpireFxNext.ON)
		visAt[i] = loop and setmetatable({ effect = loop }, { __index = vis }) or vis
		ground = ground or loop ~= nil
		if row.bareCentre and pos == bare then -- no picture on the tile the caster stands on (Caltrops: none under the Ranger)
			visAt[i] = setmetatable({ effect = 0 }, { __index = vis })
		end
	end
	for tick = 0, row.duration - 1 do
		later(tick * 1000, pid, function(caster)
			for i, pos in ipairs(tiles) do
				if combat then
					hitTile(caster, row, combat, pos, 1, visAt[i], pos)
				else
					fx(pos, visAt[i].effect)
				end
				if row.slowZone then
					local tile = Tile(pos)
					for _, c in ipairs(tile and tile:getCreatures() or {}) do
						if SpireSpells.affects(c, caster) then
							pin(c, 2, 0.5, caster)
						end
					end
				end
			end
		end)
		-- the picture is refreshed between damage ticks too, so burning or thorny ground never blinks out
		if not ground then
			later(tick * 1000 + 500, pid, function()
				for _, pos in ipairs(tiles) do
					fx(pos, vis.effect)
				end
			end)
		end
	end
end

local zoneCombat = {} -- row -> Combat, filled in the registration loop

KINDS.zone = function(row, player, var)
	local centre = player:getPosition()
	if row.at == "target" then
		local target = Creature(var:getNumber()) or player:getTarget()
		if not target then
			player:sendCancelMessage("You need a target.")
			return false
		end
		centre = target:getPosition()
		shootFx(player:getPosition(), centre, row.shoot)
	end
	local tiles = {}
	for _, t in ipairs(SpireSpells.areaOffsets(row.area, 0)) do
		local pos = Position(centre.x + t.dx, centre.y + t.dy, centre.z)
		local tile = Tile(pos)
		if tile and tile:getGround() and not tile:hasProperty(CONST_PROP_BLOCKPROJECTILE) and centre:isSightClear(pos) then
			table.insert(tiles, pos)
		end
	end
	runZone(player, row, zoneCombat[row], tiles)
	return true
end

-- Firewake: dash forward and leave the tiles behind you burning
KINDS.trail_dash = function(row, player)
	local pos = player:getPosition()
	local dest, trail = pos, { pos }
	for _ = 1, row.tiles do
		local nxt = Position(dest)
		nxt:getNextPosition(player:getDirection())
		if not walkable(nxt) then
			break
		end
		dest = nxt
		table.insert(trail, dest)
	end
	if dest == pos then
		player:sendCancelMessage(RETURNVALUE_NOTPOSSIBLE)
		return false
	end
	table.remove(trail) -- not the tile you land on
	player:teleportTo(dest, true)
	fx(dest, row.cast)
	runZone(player, row, zoneCombat[row], trail)
	return true
end

-- Iron Reach: drag a monster to your side (bosses are too heavy) and make it yours to fight
KINDS.pull_target = function(row, player, var)
	local target = Creature(var:getNumber()) or player:getTarget()
	if not target or not target:isMonster() then
		player:sendCancelMessage("You need a monster as your target.")
		return false
	end
	if not movable(target) then
		player:sendCancelMessage("It is too heavy to drag.")
		return false
	end
	shootFx(player:getPosition(), target:getPosition(), row.shoot)
	if pullNextTo(player, target) then
		target:setTarget(player)
		return true
	end
	player:sendCancelMessage(RETURNVALUE_NOTENOUGHROOM)
	return false
end

-- Vinewall (Mystic): a row of vines across your path, 2 tiles ahead; lasts 20 s; fire burns it, Breach Arrow breaks it
KINDS.vine_wall = function(row, player)
	local here = player:getPosition()
	local made = 0
	for _, t in ipairs(SpireSpells.wallTiles(here.x, here.y, player:getDirection(), row.width, row.ahead)) do
		local pos = Position(t.x, t.y, here.z)
		local tile = Tile(pos)
		if tile and walkable(pos) and not tile:hasFlag(TILESTATE_PROTECTIONZONE) and here:isSightClear(pos) then
			local it = Game.createItem(ITEM_WILDGROWTH, 1, pos)
			if it then
				it:setAttribute(ITEM_ATTRIBUTE_DESCRIPTION, "Grown by " .. player:getName() .. ".")
				it:decay()
				fx(pos, row.effect)
				made = made + 1
			end
		end
	end
	if made == 0 then
		player:sendCancelMessage("There is no room for vines there.")
		return false
	end
	return true
end

-- Breach Arrow (Ranger): breaks the first vine wall or barrier straight ahead, up to 6 tiles
KINDS.breach = function(row, player)
	local here = player:getPosition()
	local hit = SpireSpells.breakFirstWall(here, player:getDirection(), row.tiles)
	if not hit then
		player:sendCancelMessage("There is no wall ahead to break.")
		return false
	end
	shootFx(here, hit, row.shoot)
	fx(hit, row.effect)
	fx(hit, CONST_ME_BLOCKHIT)
	return true
end

-- Gravity Well: everything near the target is dragged toward it and slowed, ready for an area spell
KINDS.gravity = function(row, player, var)
	local target = Creature(var:getNumber()) or player:getTarget()
	if not target then
		player:sendCancelMessage("You need a target.")
		return false
	end
	local centre = target:getPosition()
	shootFx(player:getPosition(), centre, row.shoot)
	fx(centre, row.effect)
	local r = row.radius
	local list = SpireSpells.around(centre, r)
	-- nearest first, so the ones in front make room for the ones behind
	table.sort(list, function(a, b)
		return centre:getDistance(a:getPosition()) < centre:getDistance(b:getPosition())
	end)
	for _, c in ipairs(list) do
		if SpireSpells.affects(c, player) and centre:isSightClear(c:getPosition()) then
			for _ = 1, row.tiles do
				local dx, dy = stepToward(c:getPosition(), centre)
				if shove(c, dx, dy, 1, c:isPlayer() or movable(c)) == 0 then
					break
				end
			end
			pin(c, row.duration, 0.5, player)
			fx(c:getPosition(), CONST_ME_PURPLEENERGY)
		end
	end
	return true
end

-- Standard of Defiance: a banner that stands where it is planted. While it stands, the planter and their party
-- take less damage for as long as they are within its radius (and lose that on stepping out). It calls no monster:
-- that is Rally Cry's work alone (Jay, 2026-12-23: "it should not be a combined effect ... i would save the war
-- banner for a different thing entirely, like the buff").
KINDS.banner = function(row, player)
	local pos, pid = player:getPosition(), player:getId()
	local r = row.radius
	local now = os.time()
	for i = #SpireBuffs.banners, 1, -1 do -- fallen banners are cleared away here
		if SpireBuffs.banners[i].untilTime <= now then
			table.remove(SpireBuffs.banners, i)
		end
	end
	table.insert(SpireBuffs.banners, { owner = pid, x = pos.x, y = pos.y, z = pos.z, radius = r, pct = buffed(player, row.pct or 0), untilTime = now + row.duration })
	for _, m in ipairs(partyAround(player, r)) do
		fx(m:getPosition(), CONST_ME_BLOCKHIT)
	end
	-- the banner is planted in its first second, waves once a second after that (a closed one-second wave) and is torn
	-- away when the last second is over; until the new looks are on, the wave alone plays every second as before
	local plant = SpireFxNext.ON and row.plant or row.effect
	if SpireFxNext.ON and row.fall then
		later(row.duration * 1000, pid, function()
			fx(pos, row.fall)
		end)
	end
	for t = 0, row.duration - 1 do
		later(t * 1000, pid, function()
			fx(pos, t == 0 and plant or row.effect)
		end)
	end
	return true
end

-- Counterguard: part of every blow a monster lands on you is thrown back at it
KINDS.reflect = function(row, player)
	SpireBuffs.reflect[player:getId()] = { pct = row.pct, untilTime = os.time() + row.duration }
	fx(player:getPosition(), row.effect)
	return true
end

-- Lifeseed: the next blow that would kill this player leaves them alive, and the seed heals them
KINDS.seed = function(row, player, var)
	local target = allyTarget(player, var)
	if not target then
		return false
	end
	SpireBuffs.seed[target:getId()] = { pct = row.pct, untilTime = os.time() + row.duration }
	shootFx(player:getPosition(), target:getPosition(), row.shoot)
	fx(target:getPosition(), row.effect)
	return true
end

-- Linked Mend: the heal jumps on to the most wounded party members nearby
KINDS.heal_chain = function(row, player, var)
	local first = allyTarget(player, var)
	if not first then
		return false
	end
	local mn, mx = formula(row, player)
	local pid = player:getId()
	local done = { [first:getId()] = true }
	shootFx(player:getPosition(), first:getPosition(), row.shoot)
	first:addHealth(math.random(mn, mx))
	fx(first:getPosition(), row.effect)
	local lastPos = first:getPosition()
	local function jump(n, mult)
		later(160, pid, function(caster)
			local best, bestShare
			for _, m in ipairs(partyAround(caster, 30)) do
				local share = m:getHealth() / math.max(1, m:getMaxHealth())
				if not done[m:getId()] and share < 1 and m:getPosition().z == lastPos.z and m:getPosition():getDistance(lastPos) <= row.range and (not best or share < bestShare) then
					best, bestShare = m, share
				end
			end
			if not best then
				return
			end
			done[best:getId()] = true
			shootFx(lastPos, best:getPosition(), row.shoot)
			lastPos = best:getPosition()
			best:addHealth(math.floor(math.random(mn, mx) * mult))
			fx(lastPos, row.effect)
			if n < row.jumps then
				jump(n + 1, mult * row.falloff)
			end
		end)
	end
	jump(1, row.falloff)
	return true
end

-- Bloomburst: heal an ally; the bloom bursts and hurts the monsters next to them
KINDS.heal_burst = function(row, player, var)
	local target = allyTarget(player, var)
	if not target then
		return false
	end
	local mn, mx = formula(row, player)
	local centre = target:getPosition()
	shootFx(player:getPosition(), centre, row.shoot)
	target:addHealth(math.random(mn, mx))
	fx(centre, row.effect)
	-- burstEffects: a few looks shared out over the ring so neighbours differ; burstDelay: the look starts now and the
	-- hit (unchanged) lands that many ms later, on the moment the look bursts
	local ring = {}
	for _, t in ipairs(SpireSpells.areaOffsets("ring1", 0)) do
		local look = row.burstEffects and SpireSpells.tileLook(row.burstEffects, t.dx, t.dy) or row.burstEffect
		table.insert(ring, { pos = Position(centre.x + t.dx, centre.y + t.dy, centre.z), look = look })
	end
	if not row.burstDelay then
		for _, r in ipairs(ring) do
			hitTile(player, row, zoneCombat[row], r.pos, row.burst, { effect = r.look }, centre)
		end
		return true
	end
	for _, r in ipairs(ring) do
		local tile = Tile(r.pos)
		if tile and tile:getGround() and not tile:hasProperty(CONST_PROP_BLOCKPROJECTILE) and centre:isSightClear(r.pos) then
			fx(r.pos, r.look)
		end
	end
	addEvent(function(id)
		local caster = Player(id)
		if caster then
			for _, r in ipairs(ring) do
				hitTile(caster, row, zoneCombat[row], r.pos, row.burst, { effect = 0 }, centre)
			end
		end
	end, row.burstDelay, player:getId())
	return true
end

-- Forms: for a short time the caster is something more. An aura plays every second, and the form pulses:
-- it strikes nearby monsters, heals the party, or calls monsters onto the caster.
local function formPulse(caster, row)
	local p = row.pulse
	local pos = caster:getPosition()
	local r = p.radius
	if p.kind == "taunt" then
		for _, c in ipairs(SpireSpells.around(pos, r)) do
			if SpireSpells.challenge(c, caster) then
				fx(c:getPosition(), p.effect)
			end
		end
	elseif p.kind == "heal" then
		local mn, mx = formula(p, caster)
		for _, m in ipairs(partyAround(caster, r)) do
			m:addHealth(math.random(mn, mx))
			fx(m:getPosition(), p.effect)
		end
	elseif p.kind == "strike" then
		local pool = {}
		for _, c in ipairs(SpireSpells.around(pos, r)) do
			if wild(c) and c:getHealth() > 0 and pos:isSightClear(c:getPosition()) then
				table.insert(pool, c)
			end
		end
		for _ = 1, math.min(p.count, #pool) do
			local c = table.remove(pool, math.random(#pool))
			shootFx(pos, c:getPosition(), p.shoot)
			hitCreature(caster, p, zoneCombat[row], c, 1, p)
		end
	end
end

KINDS.form = function(row, player)
	local pid = player:getId()
	if row.dr then
		SpireBuffs.addReduction(pid, row.dr, row.duration)
	end
	if row.buff then
		local c = Condition(CONDITION_ATTRIBUTES)
		c:setParameter(CONDITION_PARAM_SUBID, 89)
		c:setParameter(CONDITION_PARAM_TICKS, row.duration * 1000)
		if row.buff == "melee" then
			c:setParameter(CONDITION_PARAM_SKILL_MELEEPERCENT, 100 + row.amount)
		elseif row.buff == "distance" then
			c:setParameter(CONDITION_PARAM_SKILL_DISTANCEPERCENT, 100 + row.amount)
		elseif row.buff == "magic" then
			c:setParameter(CONDITION_PARAM_STAT_MAGICPOINTSPERCENT, 100 + row.amount)
		end
		c:setParameter(CONDITION_PARAM_BUFF_SPELL, true)
		player:addCondition(c)
	end
	if row.speed then
		local c = Condition(CONDITION_HASTE)
		c:setParameter(CONDITION_PARAM_TICKS, row.duration * 1000)
		SpireSpells.setSpeed(c, row.speed)
		player:addCondition(c)
	end
	local every = row.pulse and row.pulse.every or 1
	for t = 0, row.duration - 1 do
		later(t * 1000, pid, function(caster)
			fx(caster:getPosition(), row.aura)
			if row.pulse and t % every == 0 then
				formPulse(caster, row)
			end
		end)
	end
	return true
end

-- Spell tests (autopilot spell routes after "/pilot trace on", dev account only): log what each cast really did
-- 2.5 s later (after staged and delayed parts have landed), then refill the caster for the next spell.
SpireSpells.TRACE = {}
SpireSpells.LAST = {} -- playerId -> what their last single-target cast did (tests only)
local function traceCast(row, player, var, cast)
	local pid = player:getId()
	local before, others = {}, {}
	for _, c in ipairs(SpireSpells.around(player:getPosition(), 9, 7)) do
		if c:isMonster() then
			before[c:getId()] = { hp = c:getHealth(), pos = c:getPosition() }
		elseif c:isPlayer() and c:getId() ~= pid then
			others[c:getId()] = { name = c:getName(), hp = c:getHealth(), pos = c:getPosition(), held = c:getCondition(CONDITION_PARALYZE) ~= nil }
		end
	end
	local hp0, pos0 = player:getHealth(), player:getPosition()
	local heldBefore = player:getCondition(CONDITION_PARALYZE) ~= nil
	local ok = cast(player, var)
	local early = {}
	addEvent(function() -- 0.4 s later: who is held or has moved (holds on players last about a second)
		for id, o in pairs(others) do
			local c = Creature(id)
			if c then
				early[id] = { held = c:getCondition(CONDITION_PARALYZE) ~= nil, moved = c:getPosition():getDistance(o.pos) }
			end
		end
		local p = Player(pid)
		if p and heldBefore then
			early.self = p:getCondition(CONDITION_PARALYZE) == nil and " (this freed you from a hold)" or " (you are still held)"
		end
	end, 400)
	addEvent(function()
		local p = Player(pid)
		if not p then
			return
		end
		local hit, dmg, moved, died = 0, 0, 0, 0
		for id, b in pairs(before) do
			local c = Creature(id)
			if not c then
				died = died + 1
			else
				if c:getHealth() < b.hp then
					hit, dmg = hit + 1, dmg + b.hp - c:getHealth()
				end
				if c:getPosition() ~= b.pos then
					moved = moved + 1
				end
			end
		end
		local stepped = p:getPosition() ~= pos0 and (" moved you " .. pos0:getDistance(p:getPosition()) .. " tiles") or ""
		local pv = {}
		for id, o in pairs(others) do
			local c = Creature(id)
			local e = early[id] or {}
			if not c then
				table.insert(pv, o.name .. " DIED")
			else
				local lost = o.hp - c:getHealth()
				local bits = {}
				if lost ~= 0 then table.insert(bits, "lost " .. lost) end
				if e.held and not o.held then table.insert(bits, "HELD") end
				if (e.moved or 0) > 0 then table.insert(bits, "MOVED " .. e.moved) end
				if #bits > 0 then table.insert(pv, o.name .. " " .. table.concat(bits, ", ")) end
			end
		end
		local expect = ""
		if row.kind == "attack_target" and #pv > 0 then
			local mn, mx = formula(row, p)
			expect = string.format(" [a full hit is %d-%d, a player should take about half]", mn, mx)
		end
		logger.info(string.format("[SPELLTRACE] %s | %s | %s: hit %d monsters for %d, %d gone, %d moved, your health %+d%s%s%s%s",
			p:getName(), row.name, ok and "CAST" or "REFUSED", hit, dmg, died, moved, p:getHealth() - hp0, stepped, early.self or "",
			#pv > 0 and (" | PLAYERS: " .. table.concat(pv, "; ")) or "", expect))
		p:addHealth(p:getMaxHealth())
		p:addMana(p:getMaxMana())
	end, 2500)
	return ok
end

local VOC_ALL = { "arcanist;true", "high arcanist;true", "mystic;true", "elder mystic;true", "ranger;true", "far warden;true", "vanguard;true", "blade warden;true" }

local NEEDS_TARGET = { attack_target = true, root = true, mark = true, pull_target = true, gravity = true }
local ALLY_PARAM = { heal_target = true, hot_target = true, dr_target = true, seed = true, heal_chain = true, heal_burst = true }

for i, row0 in ipairs(SpireSpells.list) do
	if not row0.retired then -- SP2: a folded spell keeps its place in the list (ids) but is no spell any more
	local row = row0
	local spell = Spell("instant")
	local isAttack = row.kind == "attack_target" or row.kind == "attack_area"
	local combat = isAttack and makeCombats(row, i) or nil
	if not isAttack and row.element then -- zones, trails and blooms deal their damage through a Combat too
		zoneCombat[row] = makeCombat(row, i)
	end
	if row.pulse and row.pulse.element then
		row.pulse.scale = row.scale
		zoneCombat[row] = makeCombat(row.pulse, i .. "p")
	elseif row.pulse then
		row.pulse.scale = row.scale
	end
	local function cast(player, var)
		local need = SpireSpells.levelFor(row0, player:getVocation():getBaseId())
		if player:getLevel() < need then -- shared spells: each vocation has its own level
			player:sendCancelMessage(string.format("You learn %s at level %d.", row0.name, need))
			return false
		end
		if row0.untilLevel and player:getLevel() >= row0.untilLevel and not SpireSpells.TRACE[player:getId()] then
			player:sendCancelMessage(string.format("%s has become %s. Say \"%s\".", row0.name, row0.becomes, row0.becomes:lower()))
			return false
		end
		local row = SpireSpells.effective(row0, player:getLevel()) -- SP2: with what the spell has learned by this level
		if row.lostArt and not SpireSpells.TRACE[player:getId()] and not SpireSpells.knowsLostArt(row, function(f) return SpireQuests.floorStoryDone(player, f) end) then
			player:sendCancelMessage(row.name .. " is a Lost Art. Finish every story quest on Floor " .. row.lostArt .. " to learn it.")
			return false
		end
		if row.path and not SpireSpells.TRACE[player:getId()] and SpireStyle.get(player).path ~= row.path then
			player:sendCancelMessage(row.name .. " belongs to the " .. SpireStyle.name(player:getVocation():getBaseId(), row.path) .. " path. Say !style.")
			return false
		end
		if row.final and not SpireSpells.TRACE[player:getId()] and SpireStyle.get(player).final ~= row.final then
			player:sendCancelMessage(row.name .. " belongs to the " .. SpireStyle.name(player:getVocation():getBaseId(), row.final) .. " style. Say !style.")
			return false
		end
		if row.style and not SpireSpells.TRACE[player:getId()] and not SpireStyle.hasAbility(player, row.style) then
			player:sendCancelMessage(row.name .. " is a style ability: it comes when " .. (row.style == 3 and "your final style's" or row.style == 2 and "your path's" or "your") .. " Mastery reaches 10. Say !style.")
			return false
		end
		local vis = looks(row, player)
		if row.kind == "attack_area" then
			fx(player:getPosition(), vis.cast)
			return castArea(player, row, combat, var)
		elseif row.kind == "attack_target" then
			fx(player:getPosition(), vis.cast)
			return castTarget(player, row, combat, var)
		end
		if row.kind ~= "trail_dash" then
			fx(player:getPosition(), vis.cast)
		end
		showMore(row, player:getPosition(), player:getPosition())
		return KINDS[row.kind](row, player, var)
	end
	function spell.onCastSpell(creature, var)
		local player = creature:getPlayer()
		if not player then
			return false
		end
		if not SpireSpells.TRACE[player:getId()] then
			if row0.ranks then -- SP2: a spell that grows by being cast: counted when it does its job (the damage event below)
				SpireSpells.rankedCast(player, row0)
			end
			local ok = cast(player, var)
			if not ok and row0.ranks then
				SpireSpells.rankedFailed(player, row0)
			end
			local back = ok and isAttack and SpireFold and SpireFold.manaBack(row.mana, player:getVocation():getBaseId()) or 0
			back = back - (ok and SpireSpells.effective(row, player:getLevel()).extraMana or 0) -- SP2: an upgraded spell costs more
			if back ~= 0 then -- SK1: a moment later, after the engine has taken the spell's mana
				addEvent(function(pid)
					local p = Player(pid)
					if p then
						p:addMana(back)
					end
				end, 50, player:getId())
			end
			return ok
		end
		return traceCast(row, player, var, cast)
	end
	local group = SpireSpells.group(row)
	spell:name(row.name)
	spell:words(row.words)
	spell:id(300 + i) -- Spirebound spell ids start at 301
	spell:group(group)
	spell:cooldown(row.cd * 1000)
	spell:groupCooldown(SpireSpells.GROUP_COOLDOWN[group])
	spell:level(SpireSpells.minLevel(row))
	spell:mana(row.mana)
	spell:needLearn(false)
	spell:isPremium(false)
	spell:isAggressive(SpireSpells.aggressive(row))
	if NEEDS_TARGET[row.kind] or ON_TARGET[row.area] or row.at == "target" then
		spell:needTarget(true)
		spell:range(row.range or (row.kind == "attack_target" and 5 or 7))
		SpireSpells.needTargetHint(row.words) -- G4: say so when nothing is targeted
	elseif ALLY_PARAM[row.kind] then
		-- the name is optional (no name = yourself), so it is a plain parameter: the engine's "player name" parameter
		-- refuses the spell when no name is given
		spell:hasParams(true)
	elseif row.kind == "find_person" or row.kind == "levitate" then
		spell:hasParams(true)
	elseif DIRECTIONAL[row.area] then
		spell:needDirection(true)
	end
	spell:blockWalls(true)
	if row.voc == "all" then
		spell:vocation(unpack(VOC_ALL))
	else
		local names = {}
		for _, v in ipairs(row.voc) do
			for _, n in ipairs(VOC_NAMES[v]) do
				table.insert(names, n)
			end
		end
		spell:vocation(unpack(names))
	end
	spell:register()
	end
end

-- Everything that changes damage as it lands: Elemental Clash, damage reduction, marks, Counterguard, Lifeseed and
-- Undying Oath (applies to every player and monster that registers the event)
local CLASH_ELEMENT = {
	[COMBAT_FIREDAMAGE] = "fire", [COMBAT_ENERGYDAMAGE] = "energy", [COMBAT_ICEDAMAGE] = "ice",
	[COMBAT_EARTHDAMAGE] = "earth", [COMBAT_HOLYDAMAGE] = "holy", [COMBAT_PHYSICALDAMAGE] = "physical",
}

-- Leave a creature on 1 health if this damage would kill it. Returns the new primary and secondary damage and
-- whether anything was held back. Damage can arrive as negative numbers here: work on sizes and keep the sign.
local function holdAtOne(creature, primaryDamage, secondaryDamage)
	local sign = (primaryDamage < 0 or secondaryDamage < 0) and -1 or 1
	local p, s = math.abs(primaryDamage), math.abs(secondaryDamage)
	local allowed = SpireBuffs.undyingClamp(creature:getHealth(), p + s)
	if allowed < p + s then
		s = math.min(s, allowed)
		return sign * (allowed - s), sign * s, true
	end
	return primaryDamage, secondaryDamage, false
end

-- SP2 ranks (the exploit review, 2026-12-22): what a cast must do to count. In the hook below "the foe" is the
-- monster hit, or the monster hitting; "the other" is the player on the other end.
SpireSpells.pending = {} -- playerId -> { row, k, untilTime (seconds), counted }: the signature attack just cast
SpireSpells.wardArmed = {} -- playerId -> true: the shield was cast and has not yet counted
SpireSpells.owed = {} -- playerId -> health real monsters took that no counted heal has given back

local function inPz(creature)
	local tile = Tile(creature:getPosition())
	return tile ~= nil and tile:hasFlag(TILESTATE_PROTECTIONZONE)
end

local function realFoe(foe, other)
	if not foe:isMonster() then
		return false
	end
	local mt = foe:getType()
	return SpireRanks.realFoe({ monster = true, summon = foe:getMaster() ~= nil, experience = mt and mt:experience() or 0,
		pz = inPz(foe) or (other ~= nil and inPz(other)) })
end

function SpireSpells.rankedCast(player, row)
	local pid = player:getId()
	if row.ranks == "ward" then
		SpireSpells.wardArmed[pid] = true
	elseif row.kind == "attack_target" or row.kind == "attack_area" then
		SpireSpells.pending[pid] = { row = row, k = SpireRanks.strength(row, SpireRanks.casts(player, row)), untilTime = os.time() + 1, counted = false }
	end
end

function SpireSpells.rankedFailed(player, row)
	local p = SpireSpells.pending[player:getId()]
	if p and p.row == row and not p.counted then
		SpireSpells.pending[player:getId()] = nil
	end
end

-- A ranked heal that landed: it counts for health a real monster took from the caster or a party member
function SpireSpells.healDone(player, row, target, healed)
	local tid = target:getId()
	-- the debt is never more than the health that was missing before this heal (regeneration pays it off)
	SpireSpells.owed[tid] = SpireRanks.owedNow(SpireSpells.owed[tid], target:getMaxHealth() - target:getHealth() + healed)
	local credit = SpireRanks.healCredit(healed, SpireSpells.owed[tid])
	if credit <= 0 then
		return
	end
	SpireSpells.owed[tid] = SpireSpells.owed[tid] - credit
	local party = player:getParty()
	local mine = target == player or (party ~= nil and target:isPlayer() and target:getPlayer():getParty() == party)
	if mine and not inPz(player) and not inPz(target) then
		SpireSpells.countCast(player, row)
	end
end

local buffs = CreatureEvent("SpireBuffDamage")
function buffs.onHealthChange(creature, attacker, primaryDamage, primaryType, secondaryDamage, secondaryType, origin)
	if primaryType == COMBAT_HEALING then
		return primaryDamage, primaryType, secondaryDamage, secondaryType
	end
	if SpireStrikes and attacker and attacker ~= creature and attacker:isPlayer() and (primaryDamage ~= 0 or secondaryDamage ~= 0) then
		SpireStrikes.landed(attacker:getPlayer(), creature, origin) -- PL19: the class weapon's own look on the struck tile
	end
	local now = os.time()
	local cid = creature:getId()
	-- SP2 ranks: a signature spell's cast counts when it hurts a real monster; its rank gives nothing against players
	local ranked = attacker and attacker ~= creature and attacker:isPlayer() and SpireSpells.pending[attacker:getId()]
	if ranked and ranked.untilTime >= now and (primaryDamage ~= 0 or secondaryDamage ~= 0) then
		if creature:isPlayer() then
			local before = math.abs(primaryDamage) + math.abs(secondaryDamage)
			if ranked.k > 1 then
				primaryDamage = primaryDamage < 0 and math.ceil(primaryDamage / ranked.k) or math.floor(primaryDamage / ranked.k)
				secondaryDamage = secondaryDamage < 0 and math.ceil(secondaryDamage / ranked.k) or math.floor(secondaryDamage / ranked.k)
			end
			local seen = SpireSpells.LAST[attacker:getId()] -- read by the real-cast tests (/rv sppvp)
			if seen then
				seen.pvp = (seen.pvp and seen.pvp .. "," or "") .. string.format("%d:%d>%d", origin or -1, before, math.abs(primaryDamage) + math.abs(secondaryDamage))
				seen.pvpK = ranked.k
			end
		elseif not ranked.counted and realFoe(creature, attacker) then
			ranked.counted = true
			SpireSpells.countCast(attacker:getPlayer(), ranked.row)
		end
	end
	-- Elemental Clash: spells (and weapon arts) from players on monsters
	if origin == ORIGIN_SPELL and not SpireSpells.quietClash and attacker and attacker:isPlayer() and creature:isMonster() then
		local st = SpireClash.state[cid]
		local bonus, newMark, name = SpireClash.resolve(st and st.untilTime >= now and st.el or nil, CLASH_ELEMENT[primaryType])
		if bonus > 0 then
			primaryDamage = math.floor(primaryDamage * (1 + bonus / 100))
			creature:getPosition():sendMagicEffect(SpireFx.CLASH)
			SpireClash.burst[cid] = true -- read by the hit that caused it
			creature:say(name .. "!", TALKTYPE_MONSTER_SAY)
		end
		if newMark == false then
			SpireClash.state[cid] = nil
		elseif newMark then
			SpireClash.state[cid] = { el = newMark, untilTime = now + SpireClash.SECONDS }
		end
	end
	-- ST1: Wayfarer's Stride dodge, Riposte Guard, Second Dawn's might
	local dg = SpireBuffs.dodge[cid]
	if dg and dg.untilTime >= now and attacker and attacker:isMonster() and primaryDamage < 0 and math.random(100) <= dg.pct then
		creature:getPosition():sendMagicEffect(CONST_ME_BLOCKHIT)
		return 0, primaryType, 0, secondaryType
	end
	local rp2 = SpireBuffs.riposte[cid]
	if rp2 and rp2.untilTime >= now and attacker and attacker:isMonster() and origin == ORIGIN_MELEE and creature:isPlayer() then
		local back = SpireSpells.weaponHit(creature) * rp2.pct / 100
		if back >= 1 then
			addEvent(function(pid, aid, dmg)
				local p, a = Player(pid), Creature(aid)
				if p and a then
					doTargetCombatHealth(p, a, COMBAT_PHYSICALDAMAGE, -dmg, -dmg, CONST_ME_BLOCKHIT, ORIGIN_NONE)
				end
			end, 50, cid, attacker:getId(), math.floor(back))
		end
	end
	-- QA1: a Spiced meal adds to weapon hits, a Broth meal to spells (players and monsters alike: meals work in PvP too)
	local eater = attacker and attacker:isPlayer() and creature ~= attacker and primaryDamage < 0 and SpireCooking and attacker:getPlayer()
	if eater then
		local pct = SpireCooking.boost(eater, origin == ORIGIN_SPELL and "broth" or "spiced")
		if pct > 0 then
			primaryDamage = math.floor(primaryDamage * (1 + pct / 100))
		end
	end
	local mt = attacker and SpireBuffs.might[attacker:getId()]
	if mt and mt.untilTime >= now and primaryDamage < 0 and creature ~= attacker then
		primaryDamage = math.floor(primaryDamage * (1 + mt.pct / 100))
	end
	local r = SpireBuffs.reduce[cid]
	local m = SpireBuffs.mark[cid]
	local rp = (r and r.untilTime >= now) and r.pct or 0
	if #SpireBuffs.banners > 0 and creature:isPlayer() and primaryDamage < 0 then -- a banner of your own side, while you stand by it
		local p, party = creature:getPosition(), creature:getPlayer():getParty()
		local bp = SpireBuffs.bannerPct(SpireBuffs.banners, p.x, p.y, p.z, now, function(b)
			if b.owner == cid then
				return true
			end
			local owner = party and Player(b.owner)
			return owner ~= nil and owner:getParty() == party
		end)
		rp = math.max(rp, bp)
	end
	local mp = (m and m.untilTime >= now and attacker and attacker:isPlayer()) and m.pct or 0
	if rp > 0 or mp > 0 then
		primaryDamage = SpireBuffs.apply(primaryDamage, rp, mp)
		secondaryDamage = SpireBuffs.apply(secondaryDamage, rp, mp)
	end
	-- SP2: a ranked mana shield pays less mana for each point of damage it takes, and warns when mana runs low (Jay,
	-- Q155: the shield "is really the core mechanic of what they use to fight"). This event runs before the engine
	-- takes the hit out of the mana, so the hit is made smaller here by what the shield saves.
	local warded = creature:isPlayer() and attacker and attacker ~= creature and creature:getCondition(CONDITION_MANASHIELD) and creature:getPlayer()
	if warded and warded:getMana() > 0 and (primaryDamage ~= 0 or secondaryDamage ~= 0) then
		local sign = (primaryDamage < 0 or secondaryDamage < 0) and -1 or 1
		local size, mana = math.abs(primaryDamage) + math.abs(secondaryDamage), warded:getMana()
		local row = SpireRanks.wardRow(warded:getVocation():getBaseId())
		local paid, rest = SpireRanks.wardSplit(size, mana, SpireRanks.against(row and SpireRanks.of(warded, row) or 1, attacker:isPlayer()))
		-- a cast of the shield counts toward its rank when the shield first takes a real monster's hit
		if row and paid > 0 and SpireSpells.wardArmed[cid] and realFoe(attacker, creature) then
			SpireSpells.wardArmed[cid] = nil
			SpireSpells.countCast(warded, row)
		end
		if paid + rest < size then
			local sec = math.min(math.abs(secondaryDamage), paid + rest)
			primaryDamage, secondaryDamage = sign * (paid + rest - sec), sign * sec
		end
		if SpireRanks.wardWarns(mana, mana - paid, warded:getMaxMana(), SpireSpells.wardWarned[cid], now) then
			SpireSpells.wardWarned[cid] = now
			fx(creature:getPosition(), CONST_ME_POFF)
			fx(creature:getPosition(), CONST_ME_STUN)
			warded:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Your mana shield is failing: a quarter of your mana is left.")
		end
	end
	-- SP2 ranks: health a real monster takes from a player (what its mana shield does not pay for) is what a ranked
	-- heal may count for
	if creature:isPlayer() and attacker and attacker:isMonster() and realFoe(attacker, creature) then
		local size = math.abs(primaryDamage) + math.abs(secondaryDamage)
		if creature:getCondition(CONDITION_MANASHIELD) then
			size = math.max(0, size - creature:getPlayer():getMana())
		end
		if size > 0 then
			SpireSpells.owed[cid] = math.min(creature:getMaxHealth(), (SpireSpells.owed[cid] or 0) + size)
		end
	elseif creature:isPlayer() and SpireSpells.owed[cid] then
		-- a wound from anything else: first forget whatever part of the debt has already grown back, so this wound
		-- is never healed for a count in its place
		SpireSpells.owed[cid] = SpireRanks.owedNow(SpireSpells.owed[cid], creature:getMaxHealth() - creature:getHealth())
	end
	if SpirePerks and SpirePerks.onDealt and creature:isMonster() then -- floor perks (R12)
		primaryDamage = SpirePerks.onDealt(attacker, creature, primaryDamage)
	end
	if SpireProgress and creature:isMonster() then -- weapon power, style and trophies (gear progression)
		primaryDamage = SpireProgress.onDealt(attacker, creature, primaryDamage, origin)
	end
	if SpireGear and SpireGear.onDealtPerk and creature:isMonster() then -- rare-drop weapon perks (review B4-2)
		primaryDamage = SpireGear.onDealtPerk(attacker, creature, primaryDamage)
	end
	-- Counterguard: a share of a monster's physical blow goes back to it (a moment later, never inside this event)
	local rf = SpireBuffs.reflect[cid]
	if rf and rf.untilTime >= now and attacker and attacker:isMonster() and primaryType == COMBAT_PHYSICALDAMAGE then
		local back = math.floor(math.abs(primaryDamage) * rf.pct / 100)
		if back > 0 then
			addEvent(function(pid, aid, dmg)
				local p, a = Player(pid), Creature(aid)
				if p and a then
					doTargetCombatHealth(p, a, COMBAT_PHYSICALDAMAGE, -dmg, -dmg, CONST_ME_BLOCKHIT, ORIGIN_NONE)
				end
			end, 50, cid, attacker:getId(), back)
		end
	end
	local held
	local seed = SpireBuffs.seed[cid]
	local byPlayer = attacker and (attacker:isPlayer() or (attacker:getMaster() and attacker:getMaster():isPlayer()))
	if seed and seed.untilTime >= now and not byPlayer then -- Lifeseed saves from monsters only (DESIGN 6.7)
		primaryDamage, secondaryDamage, held = holdAtOne(creature, primaryDamage, secondaryDamage)
		if held then
			SpireBuffs.seed[cid] = nil
			creature:getPosition():sendMagicEffect(SpireFx.LEAF_WARD)
			addEvent(function(id, pct)
				local c = Creature(id)
				if c then
					c:addHealth(math.floor(c:getMaxHealth() * pct / 100))
					c:getPosition():sendMagicEffect(SpireFx.BLOOM)
				end
			end, 50, cid, seed.pct)
		end
	end
	local u = SpireBuffs.undying[cid]
	if u and u >= now then
		primaryDamage, secondaryDamage, held = holdAtOne(creature, primaryDamage, secondaryDamage)
		if held then
			creature:getPosition():sendMagicEffect(SpireFx.OATH_HALO)
		end
	end
	return primaryDamage, primaryType, secondaryDamage, secondaryType
end
buffs:register()

-- SP2: count a cast of a ranked spell; say so when it reaches a new rank
function SpireSpells.countCast(player, row, n)
	local store = player:kv():scoped(SpireRanks.KV)
	local before = store:get(row.words) or 0
	local after = before + (n or 1)
	store:set(row.words, after)
	local rank = SpireRanks.rank(row, after)
	if rank > SpireRanks.rank(row, before) then
		local what = row.ranks == "ward" and string.format("each point of damage it takes now costs %s mana", tostring(SpireRanks.WARD_COST[rank]))
			or string.format("it is %d%% stronger", math.floor(SpireRanks.BONUS[rank] * 100 + 0.5))
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format("%s has reached rank %d: %s.", row.name, rank, what))
		fx(player:getPosition(), CONST_ME_OPENING_MAGIC_BOOK)
		fx(player:getPosition(), row.effect)
		SpireRanks.send(player)
	end
	return rank
end

SpireSpells.wardWarned = {} -- playerId -> time of the shield's last warning

-- SP2, the unlock moment: the spell's own effect plays on the character; a big moment gets one more beat (its
-- grandest look, and the effect on the squares around). The client puts the spell on the action bar.
function SpireSpells.unlockMoment(player, row, big)
	local pos = player:getPosition()
	local vis = SpireSpells.visuals(row, player:getLevel(), big and 3 or 1)
	fx(pos, vis.cast)
	fx(pos, vis.effect)
	if big then
		fxAfter(pos, vis.impact2)
		for dx = -1, 1 do
			for dy = -1, 1 do
				if dx ~= 0 or dy ~= 0 then
					fx(Position(pos.x + dx, pos.y + dy, pos.z), vis.effect)
				end
			end
		end
	end
end

-- "You learned" message on level up; buff event on login
local advance = CreatureEvent("SpireSpellUnlock")
function advance.onAdvance(player, skill, oldLevel, newLevel)
	if skill ~= SKILL_LEVEL then
		return true
	end
	local base = player:getVocation():getBaseId()
	local learned = false
	-- The lines are sent a moment later, the big moment's last: the game's own "You advanced from Level ..." comes
	-- right after this event and took their place in the middle of the screen (seen in a client, 2026-12-22)
	local lines, bigLines = {}, {}
	for level = oldLevel + 1, newLevel do
		for _, row in ipairs(SpireSpells.unlockedAt(level, base)) do
			table.insert(row.big and bigLines or lines, string.format("New spell: %s. Say \"%s\" to cast it.", row.name, row.words))
			SpireSpells.unlockMoment(player, row, row.big)
			SpireClient.send(player, { t = "newspell", name = row.name, words = row.words })
			learned = true
		end
		for _, g in ipairs(SpireSpells.gainsAt(level, base)) do -- SP2: a spell you have learns something
			table.insert(g.gain.big and bigLines or lines, string.format("%s has learned %s: %s.", g.row.name, g.gain.name, g.gain.text))
			local after = SpireSpells.effective(g.row, level)
			SpireSpells.unlockMoment(player, after.finale and { effect = after.finale.effect or after.effect, cast = after.cast } or after, g.gain.big)
			learned = true
		end
		for _, row in ipairs(SpireSpells.list) do
			if row.untilLevel == level and row.becomes and SpireSpells.allowed(row, base) then
				table.insert(lines, string.format("%s has become %s.", row.name, row.becomes))
				SpireClient.send(player, { t = "newspell", name = row.becomes, words = row.becomes:lower(), replaces = row.words })
			end
		end
	end
	if learned then
		fx(player:getPosition(), CONST_ME_OPENING_MAGIC_BOOK)
		local nextLevel, names = SpireSpells.nextUnlock(newLevel, base)
		if nextLevel then
			table.insert(lines, 1, string.format("Next spell at level %d: %s.", nextLevel, table.concat(names, ", ")))
		end
	end
	for _, l in ipairs(bigLines) do
		table.insert(lines, l)
	end
	if #lines > 0 then
		addEvent(function(pid, list)
			local p = Player(pid)
			for _, l in ipairs(p and list or {}) do
				p:sendTextMessage(MESSAGE_EVENT_ADVANCE, l)
			end
		end, 400, player:getId(), lines)
	end
	SpireRanks.send(player) -- the spell list's locked "next" entry moves on
	return true
end
advance:register()

-- The client's spell list asks for the ranks and the next unlock when it opens
local ranksOpcode = CreatureEvent("SpireSpellRanksOpcode")
function ranksOpcode.onExtendedOpcode(player, op, buffer)
	if op == SpireClient.OPCODE and buffer:find('"t"%s*:%s*"spellranks"') then
		SpireRanks.send(player)
	end
	return true
end
ranksOpcode:register()

local login = CreatureEvent("SpireSpellLogin")
function login.onLogin(player)
	player:registerEvent("SpireSpellUnlock")
	player:registerEvent("SpireSpellRanksOpcode")
	player:registerEvent("SpireBuffDamage")
	return true
end
login:register()

-- Forget timed buffs when a creature leaves the game
SpireCleanup.add(function(cid)
	SpireBuffs.reduce[cid], SpireBuffs.mark[cid], SpireBuffs.undying[cid] = nil, nil, nil
	SpireBuffs.reflect[cid], SpireBuffs.seed[cid], SpireClash.state[cid] = nil, nil, nil
	SpireBuffs.held[cid] = nil
	SpireSpells.LAST[cid] = nil
	SpireSpells.pending[cid], SpireSpells.wardArmed[cid], SpireSpells.owed[cid] = nil, nil, nil
	SpireSpells.wardWarned[cid] = nil
end)

-- ST1 Spellbreaker: when a monster marked by Sundering Bolt dies, the mark jumps to the nearest monster (style spec 7.5)
SpireKills.on("SpireMarkJump", function(player, target)
	local j = target and SpireBuffs.markJump[target:getId()]
	if not j then
		return true
	end
	SpireBuffs.markJump[target:getId()] = nil
	local pos, best, bestDist = target:getPosition(), nil, nil
	for _, c in ipairs(SpireSpells.around(pos, 5)) do
		if c ~= target and c:isMonster() and not c:getMaster() and c:getHealth() > 0 then
			local d = pos:getDistance(c:getPosition())
			if not best or d < bestDist then
				best, bestDist = c, d
			end
		end
	end
	if best then
		SpireBuffs.addMark(best:getId(), j.pct, j.duration)
		SpireBuffs.markJump[best:getId()] = j
		pos:sendDistanceEffect(best:getPosition(), CONST_ANI_ENERGY)
		best:getPosition():sendMagicEffect(CONST_ME_MAGIC_RED)
	end
	return true
end)
