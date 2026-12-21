-- HL10 (The First Saddle): the gentled Fell Pony you lead home on its halter. It follows its gentler as a summon,
-- cannot be attacked or attack, and stops dead when a monster comes near it (lib/spirebound/mounts.lua M.leadBeat).
-- Its look and name are set to the herd's coat when it is haltered (placeholder look until the Fell Pony art).
-- Its health bar shows (NR15, 2026-12-21): the engine describes a player's summon with hidden health to the client as
-- "hidden" but still adds its master's id, the client reads four bytes too few, and everything else in that packet is
-- lost, the halter line among them. Never hide the health of anything that becomes a player's summon.
local mType = Game.createMonsterType("Haltered Fell Pony")
local monster = {}

monster.description = "a haltered fell pony"
monster.experience = 0
monster.outfit = {
	lookType = 421, lookHead = 0, lookBody = 0, lookLegs = 0, lookFeet = 0, lookAddons = 0, lookMount = 0,
}

monster.health = 500
monster.maxHealth = 500
monster.race = "blood"
monster.corpse = 0
monster.speed = 220
monster.manaCost = 0

monster.changeTarget = { interval = 4000, chance = 0 }
monster.strategiesTarget = { nearest = 100 }

monster.flags = {
	summonable = false, attackable = false, hostile = false, convinceable = false, pushable = false,
	rewardBoss = false, illusionable = false, canPushItems = false, canPushCreatures = false,
	staticAttackChance = 90, targetDistance = 1, runHealth = 0, healthHidden = false, isBlockable = false,
	canWalkOnEnergy = false, canWalkOnFire = false, canWalkOnPoison = false,
}

monster.light = { level = 0, color = 0 }
monster.voices = { interval = 9000, chance = 15, { text = "Hrrrmph.", yell = false }, { text = "*snorts*", yell = false } }
monster.events = { "SpireLedPonyGone" }
monster.loot = {}
monster.attacks = {}
monster.defenses = { defense = 10, armor = 10 }
monster.elements = {}
monster.immunities = {
	{ type = "paralyze", condition = true },
	{ type = "outfit", condition = true },
	{ type = "invisible", condition = true },
	{ type = "bleed", condition = true },
}

mType:register(monster)
