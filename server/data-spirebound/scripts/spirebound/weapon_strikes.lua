-- PL19: a strike of its own for the Floor 1 class weapons (Jay approved the drawings on 2026-12-26). Looks only: damage,
-- reach, speed, mana and ammunition stay the engine's own.
--
-- What a weapon throws is fixed inside the engine when the weapon is loaded from items.xml, by a name the engine knows,
-- so our own missile numbers cannot be written there. Instead the wand, the spear, the plain arrow and the plain bolt
-- are registered again here with the same numbers and no script of their own (so the engine still works out every hit).
-- A bow or crossbow throws what is loaded: the plain arrow is one weapon for every bow, so its missile is set just
-- before each shot leaves, by the bow in the shooter's hand (the engine asks "may I hit this?" and reads the missile
-- after that). Special arrows and bolts are weapons of their own and are never touched. A shot that misses is not
-- asked about: it wears the look of the last plain shot that hit, whoever fired it.
SpireStrikes = {
	ARROW = 3447,
	BOLT = 3446,
	-- the weapon in hand (the awakened form is the same item; the second number is the ascended one) -> missile, hit
	WEAPONS = {
		[16115] = { shoot = SpireMissile.HEARTH_SPARKS, hit = SpireFx.HEARTH_POP }, -- Wand of Hearth Sparks
		[12741] = { shoot = SpireMissile.HEARTH_SPARKS, hit = SpireFx.HEARTH_POP },
		-- Reedroot Rod (Jay, 2026-12-27: "approve (tighten up with your recommendation please)"): the burst waits for the seed to land
		[28716] = { shoot = SpireMissile.THORN_SEED, hit = SpireFx.SEED_BURST, late = true, numbers = "ROD" },
		[12732] = { shoot = SpireMissile.THORN_SEED, hit = SpireFx.SEED_BURST, late = true, numbers = "ROD" },
		[17110] = { shoot = SpireMissile.WARDEN_SPEAR, hit = SpireFx.SPEAR_DUST }, -- Trailwarden Spear
		[21158] = { shoot = SpireMissile.WARDEN_SPEAR, hit = SpireFx.SPEAR_DUST },
		[8026] = { ammo = 3447, shoot = SpireMissile.WARDEN_ARROW }, -- Trailwarden Bow: the hit stays the ordinary one
		[12733] = { ammo = 3447, shoot = SpireMissile.WARDEN_ARROW },
		[8023] = { ammo = 3446, shoot = SpireMissile.WARDEN_BOLT, hit = SpireFx.BOLT_PUNCH }, -- Trailwarden Crossbow
		[16163] = { ammo = 3446, shoot = SpireMissile.WARDEN_BOLT, hit = SpireFx.BOLT_PUNCH },
	},
	-- the plain ammunition's ordinary missile, for every other bow and crossbow
	PLAIN = { [3447] = CONST_ANI_ARROW, [3446] = CONST_ANI_BOLT },
	-- the wand's own numbers, as items.xml has them (test_pl19_strikes.lua holds the two against each other)
	WAND = { mana = 1, min = 8, max = 18, element = COMBAT_ENERGYDAMAGE },
	ROD = { mana = 2, min = 8, max = 18, element = COMBAT_EARTHDAMAGE },
}
local S = SpireStrikes

-- Pure: the missile a weapon sends with this ammunition loaded (nil = the item's own, untouched)
function S.missile(weaponId, ammoId)
	local w = S.WEAPONS[weaponId]
	if w and w.ammo == ammoId then
		return w.shoot
	end
	return ammoId and S.PLAIN[ammoId] or nil
end

-- Pure: the look on the struck tile, beside the engine's own hit mark (nil = only that mark)
function S.hit(weaponId, ammoId)
	local w = S.WEAPONS[weaponId]
	return w and w.ammo == ammoId and w.hit or nil
end

-- The weapon in the player's hands: its item number and what it is
local function held(player)
	for _, slot in ipairs({ CONST_SLOT_LEFT, CONST_SLOT_RIGHT }) do
		local item = player:getSlotItem(slot)
		if item then
			local it = ItemType(item:getId())
			local wt = it:getWeaponType()
			if wt ~= WEAPON_NONE and wt ~= WEAPON_SHIELD and wt ~= WEAPON_AMMO and wt ~= WEAPON_QUIVER then
				return item:getId(), it
			end
		end
	end
	return nil
end

-- The ammunition the engine fires next: the first in the quiver of the weapon's kind that the player's level allows
local function loaded(player, launcher)
	local quiver = player:getSlotItem(CONST_SLOT_RIGHT)
	if not quiver or not quiver:isContainer() then
		return nil
	end
	for _, item in ipairs(quiver:getItems()) do
		local it = ItemType(item:getId())
		if it:getAmmoType() == launcher:getAmmoType() and player:getLevel() >= it:getRequiredLevel() then
			return item:getId()
		end
	end
	return nil
end

-- A weapon hit has landed (called by the damage event in spells.lua, origin already known): show the weapon's look
function S.landed(player, target, origin)
	if origin ~= ORIGIN_RANGED and origin ~= ORIGIN_MELEE then
		return
	end
	local id, it = held(player)
	local w = id and S.WEAPONS[id]
	if not w or not w.hit then
		return
	end
	local look = S.hit(id, w.ammo and loaded(player, it) or nil)
	if look and w.late then -- the missile is only a picture: the hit is counted the moment it leaves, so the look waits
		local pos = target:getPosition()
		addEvent(function(x, y, z, e)
			Position(x, y, z):sendMagicEffect(e)
		end, SpireSpells.flightTime(player:getPosition(), pos), pos.x, pos.y, pos.z, look)
	elseif look then
		target:getPosition():sendMagicEffect(look)
	end
end

-- The wand, the rod and the spear: one weapon each, so their missile never changes
for id, w in pairs(S.WEAPONS) do
	if not w.ammo then
		local wand = ItemType(id):getWeaponType() == WEAPON_WAND
		local weapon = Weapon(ItemType(id):getWeaponType())
		weapon:id(id)
		weapon:shootType(w.shoot)
		if wand then
			local n = S[w.numbers or "WAND"]
			weapon:element(n.element)
			weapon:mana(n.mana)
			weapon:damage(n.min, n.max)
		else
			weapon:wieldUnproperly(true)
		end
		weapon:register()
	end
end

-- The plain arrow and bolt
S.plain = {} -- ammunition -> { weapon, shoot }
for ammo, shoot in pairs(S.PLAIN) do
	local weapon = Weapon(WEAPON_AMMO)
	weapon:id(ammo)
	weapon:action("removecount")
	weapon:shootType(shoot)
	weapon:register()
	S.plain[ammo] = { weapon = weapon, shoot = shoot }
end

-- Give a plain ammunition this missile; true when it had to change
function S.load(ammo, shoot)
	local p = S.plain[ammo]
	if not p or not shoot or p.shoot == shoot then
		return false
	end
	p.weapon:shootType(shoot)
	p.weapon:register() -- the same weapon again: it reads its missile anew
	p.shoot = shoot
	return true
end

local AMMO_FOR = { [ItemType(S.ARROW):getAmmoType()] = S.ARROW, [ItemType(S.BOLT):getAmmoType()] = S.BOLT }

local aim = EventCallback("SpireStrikeAim")
function aim.creatureOnTargetCombat(creature, target)
	local player = creature and target and creature:getPlayer()
	if player and player ~= target then
		local id, it = held(player)
		if id and it:getWeaponType() == WEAPON_DISTANCE then
			local ammo = AMMO_FOR[it:getAmmoType()]
			if ammo then
				S.load(ammo, S.missile(id, ammo))
			end
		end
	end
	return RETURNVALUE_NOERROR
end
aim:register()
