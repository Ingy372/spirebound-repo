-- The Twin Fang trial and the off-hand strike (DESIGN.md 5.6).
-- Engine limit: a character can't hold two weapons, so the Twin Fang works with one sword and an EMPTY shield hand;
-- the "second blade" is an extra off-hand strike (22% of the hit) on every melee hit. Its three own abilities are
-- shelved with the sword skills (legacy/sword_skills); the trial asks for sword kills, counted below.

local function holders()
	return kv.scoped("spirebound-twinfang"):get("holders") or {}
end

local challenger = {} -- warden creature id -> player guid

local tick = GlobalEvent("SpireTwinFangTrial")
function tick.onThink(interval)
	local tp = WorldPoints.twin_fang_trial
	if not tp then
		return true
	end
	for _, guid in pairs(challenger) do -- R21: the trial is fought alone
		for _, other in ipairs(Game.getSpectators(tp, false, true, SpireTwinFang.TRIAL_RADIUS, SpireTwinFang.TRIAL_RADIUS,
			SpireTwinFang.TRIAL_RADIUS, SpireTwinFang.TRIAL_RADIUS)) do
			if other:getGuid() ~= guid and not other:getGroup():getAccess() then
				other:teleportTo(other:getTown():getTemplePosition())
				other:sendCancelMessage("The Twin Fang trial is fought alone.")
			end
		end
	end
	local tile = Tile(tp)
	local p = tile and tile:getTopCreature()
	p = p and p:getPlayer()
	if not p or SpireTwinFang.has(p) then
		return true
	end
	for _, pid in pairs(challenger) do
		if pid == p:getGuid() then
			return true -- already fighting
		end
	end
	local ok, why = SpireTwinFang.eligible(p:getVocation():getBaseId(), p:getSkillLevel(SKILL_SWORD), SpireTwinFang.kills(p), #holders())
	if SpireCavebot.active(p) then
		ok, why = false, "The trial won't answer a cavebot."
	end
	if not ok then
		p:sendCancelMessage(why)
		p:teleportTo(Position(tp.x, tp.y + 2, tp.z))
		return true
	end
	local w = Game.createMonster("Twin Fang Warden", Position(tp.x, tp.y - 2, tp.z), true, true)
	if w then
		challenger[w:getId()] = p:getGuid()
		w:setTarget(p)
		p:sendTextMessage(MESSAGE_EVENT_ADVANCE, "The Twin Fang Warden rises. Defeat it alone to earn the second blade.")
	end
	return true
end
tick:interval(2000)
tick:register()

local death = CreatureEvent("SpireTwinFangDeath")
function death.onDeath(creature, corpse, killer, mostDamageKiller)
	local guid = challenger[creature:getId()]
	challenger[creature:getId()] = nil
	local p = guid and Player(guid)
	if not p then
		return true
	end
	local list = holders()
	if #list >= SpireTwinFang.MAX_HOLDERS then
		p:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Too late. The third Twin Fang was claimed moments ago.")
		return true
	end
	table.insert(list, p:getName())
	kv.scoped("spirebound-twinfang"):set("holders", list)
	p:kv():scoped("spirebound-twinfang"):set("holder", true)
	p:kv():scoped("spirebound-titles"):set("Twin Fang", os.time())
	Game.broadcastMessage(string.format("%s has earned the Twin Fang! (%d of %d this season)", p:getName(), #list, SpireTwinFang.MAX_HOLDERS), MESSAGE_EVENT_ADVANCE)
	if #list >= SpireTwinFang.MAX_HOLDERS then
		Game.broadcastMessage("The Twin Fang trial seals itself until next season.", MESSAGE_EVENT_ADVANCE)
	end
	return true
end
death:register()

-- The trial's count: monsters a Vanguard kills with a sword in hand (through SpireKills: the corpse's owner)
SpireKills.on("SpireTwinFangKill", function(player, target)
	if not target or not target:isMonster() then
		return
	end
	local mt = target:getType()
	if SpireTwinFang.killCounts({ vocationBase = player:getVocation():getBaseId(), sword = SpireTwinFang.blade(player) ~= nil,
		isMonster = true, isSummon = target:getMaster() ~= nil, experience = mt and mt:experience() or 0 }) then
		local kvs = player:kv():scoped("spirebound-twinfang")
		kvs:set("kills", (kvs:get("kills") or 0) + 1)
	end
end)

-- Off-hand strike: Twin Fang holders with a sword and an empty shield hand hit again (22%) on each melee hit
local offhand = CreatureEvent("SpireTwinFangOffhand")
function offhand.onHealthChange(creature, attacker, primaryDamage, primaryType, secondaryDamage, secondaryType, origin)
	local p = attacker and attacker:getPlayer()
	if p and origin == ORIGIN_MELEE and primaryDamage ~= 0 and SpireTwinFang.has(p) then -- (hits arrive negative: review B4-0)
		local left, right = p:getSlotItem(CONST_SLOT_LEFT), p:getSlotItem(CONST_SLOT_RIGHT)
		local blade = (left and left:getType():getWeaponType() == WEAPON_SWORD and left) or (right and right:getType():getWeaponType() == WEAPON_SWORD and right)
		local two = false
		if blade then
			local it = blade:getType()
			two = bit.band(it:getSlotPosition(), SLOTP_TWO_HAND) ~= 0
		end
		if SpireTwinFang.offhandAllowed({ sword = blade ~= nil and blade ~= false, twoHanded = two, freeHand = not left or not right }) then
			local dmg = math.max(1, math.floor(math.abs(primaryDamage) * SpireTwinFang.OFFHAND))
			local pid, cid = p:getId(), creature:getId()
			addEvent(function()
				local a, c = Player(pid), Creature(cid)
				if a and c then
					doTargetCombatHealth(a, c, COMBAT_PHYSICALDAMAGE, -dmg, -dmg, CONST_ME_HITAREA, ORIGIN_SPELL)
				end
			end, 250)
		end
	end
	return primaryDamage, primaryType, secondaryDamage, secondaryType
end
offhand:register()
