-- Shop finishers (SH4, SH5): the look that plays on a killing blow, for a player who wears one.
-- Jay, 2026-12-27: "the body is already on the ground as the animation is beginning ... could we delay the monster falling
-- over by about a half second to second to give time for the animation to hit at the right time?"
-- So the killing blow is held back: the monster stands frozen where it is (it cannot step, hit or cast), the picture
-- starts, and it dies at the moment the picture strikes. The kill, its experience and its loot are the wearer's exactly
-- as they would have been. One finisher plays at a time for each player: a monster killed meanwhile falls at once.
SpireFinisher = { held = {}, last = {} } -- held: monster id -> true while its fall is held back; last: the times of the latest one, for the tests

local EVENT = "SpireFinisherHold"
-- the longest a fall is ever held, whatever a picture asks for (Jay: "about a half second to second")
SpireFinisher.LONGEST = 1000

-- id -> { pieces = { top left, top right, bottom left, bottom right }, land = ms from the start until it strikes }
-- (a picture of 96 pixels is sent as four pieces, each on its own tile). Filled as Jay's approved finishers are installed.
SpireFinisher.LOOKS = SpireFinisher.LOOKS or {}
-- The lightning bolt (the shop's "finisher_lightning"; Jay, 2026-12-27: "approve"): it strikes two tenths of a second in
SpireFinisher.LOOKS.lightning = { pieces = { SpireFx.FIN_BOLT_A, SpireFx.FIN_BOLT_B, SpireFx.FIN_BOLT_C, SpireFx.FIN_BOLT_D }, land = 200 }
-- The falling star (Jay, 2026-12-27: "the timing is much better"; the redrawn look: "approve"): the rock lands three tenths of a second in
SpireFinisher.LOOKS.star = { pieces = { SpireFx.FIN_STAR_A, SpireFx.FIN_STAR_B, SpireFx.FIN_STAR_C, SpireFx.FIN_STAR_D }, land = 300 }
-- The scythe and the falling anvil (Jay, 2026-12-28: "approve" to both): the scythe cuts four tenths of a second in, the anvil lands three tenths in
SpireFinisher.LOOKS.scythe = { pieces = { SpireFx.FIN_SCYTHE_A, SpireFx.FIN_SCYTHE_B, SpireFx.FIN_SCYTHE_C, SpireFx.FIN_SCYTHE_D }, land = 400 }
SpireFinisher.LOOKS.anvil = { pieces = { SpireFx.FIN_ANVIL_A, SpireFx.FIN_ANVIL_B, SpireFx.FIN_ANVIL_C, SpireFx.FIN_ANVIL_D }, land = 300 }

-- Pure: how long the fall is held for a look
function SpireFinisher.holdFor(look)
	return math.max(50, math.min(SpireFinisher.LONGEST, look.land or 500))
end

local wearing = {} -- player guid -> look (or false); read once from what the player wears
local busy = {} -- player guid -> true while one of theirs is playing

function SpireFinisher.of(player)
	local guid = player:getGuid()
	if wearing[guid] == nil then
		wearing[guid] = SpireFinisher.LOOKS[player:kv():scoped("spirebound"):get("finisher") or ""] or false
	end
	return wearing[guid]
end

-- Wear a finisher (nil or an unknown name takes it off). A test look may be given straight.
function SpireFinisher.wear(player, id, look)
	player:kv():scoped("spirebound"):set("finisher", SpireFinisher.LOOKS[id or ""] and id or "")
	wearing[player:getGuid()] = look or SpireFinisher.LOOKS[id or ""] or false
	return wearing[player:getGuid()] ~= false
end

-- Asked before every hit (core-overrides/events/scripts/creature.lua): a monster a wearer strikes gets the watch
function SpireFinisher.arm(player, target)
	if SpireFinisher.of(player) and target:isMonster() and not target:getMaster() then
		target:registerEvent(EVENT)
	end
end

-- The held-back kill. A monster can be immune to one kind of damage, so the next kind is tried until it falls.
local KINDS = { COMBAT_PHYSICALDAMAGE, COMBAT_ENERGYDAMAGE, COMBAT_HOLYDAMAGE, COMBAT_FIREDAMAGE, COMBAT_EARTHDAMAGE,
	COMBAT_ICEDAMAGE, COMBAT_DEATHDAMAGE }

local function strike(mid, pid, guid)
	SpireFinisher.held[mid] = nil
	busy[guid] = nil
	if SpireFinisher.last.id == mid then
		SpireFinisher.last.struck = systemTime()
	end
	local m = Monster(mid)
	if not m then
		return
	end
	m:setMoveLocked(false)
	local killer = Player(pid)
	for _, kind in ipairs(KINDS) do
		local hp = m:getHealth()
		if hp <= 0 then
			return
		end
		SpireFinisher.striking = mid
		doTargetCombatHealth(killer or 0, m, kind, -hp * 20, -hp * 20, CONST_ME_NONE, ORIGIN_NONE)
		SpireFinisher.striking = nil
		m = Monster(mid)
		if not m then
			return
		end
	end
	m:addHealth(-m:getHealth()) -- nothing touches it: it falls all the same
end

local hold = CreatureEvent(EVENT)
function hold.onPrepareDeath(creature, killer, realDamage)
	local mid = creature:getId()
	if SpireFinisher.striking == mid then
		return true
	end
	if SpireFinisher.held[mid] then
		return false -- already falling
	end
	local player = killer and killer:getPlayer()
	local look = player and creature:isMonster() and not creature:getMaster() and SpireFinisher.of(player)
	if not look or busy[player:getGuid()] then
		return true
	end
	local guid, pid, at = player:getGuid(), player:getId(), creature:getPosition()
	SpireFinisher.held[mid], busy[guid] = true, true
	SpireFinisher.last = { id = mid, from = systemTime() }
	creature:setMoveLocked(true)
	for i, id in ipairs(look.pieces) do
		if id and id ~= 0 then
			Position(at.x + (i - 1) % 2, at.y + math.floor((i - 1) / 2), at.z):sendMagicEffect(id)
		end
	end
	addEvent(strike, SpireFinisher.holdFor(look), mid, pid, guid)
	return false
end
hold:register()

local bye = CreatureEvent("SpireFinisherLogout")
function bye.onLogout(player)
	wearing[player:getGuid()] = nil
	return true
end
bye:register()

local hi = CreatureEvent("SpireFinisherLogin")
function hi.onLogin(player)
	player:registerEvent("SpireFinisherLogout")
	return true
end
hi:register()
