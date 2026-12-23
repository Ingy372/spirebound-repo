-- HL10 (design 7): one of your own mounts, standing in a stall of Highrest's stable while you are inside it
-- (scripts/spirebound/mounts.lua M.stalls). It never moves, cannot be attacked or attack; its look and name are the
-- mount's (placeholder looks until the mounts' art).
local mType = Game.createMonsterType("Stabled Beast")
local monster = {}

monster.description = "a stabled beast"
monster.experience = 0
monster.outfit = {
	lookType = 2359, lookHead = 0, lookBody = 0, lookLegs = 0, lookFeet = 0, lookAddons = 0, lookMount = 0,
}

monster.health = 500
monster.maxHealth = 500
monster.race = "blood"
monster.corpse = 0
monster.speed = 0
monster.manaCost = 0

monster.changeTarget = { interval = 4000, chance = 0 }
monster.strategiesTarget = { nearest = 100 }

monster.flags = {
	summonable = false, attackable = false, hostile = false, convinceable = false, pushable = false,
	rewardBoss = false, illusionable = false, canPushItems = false, canPushCreatures = false,
	staticAttackChance = 90, targetDistance = 1, runHealth = 0, healthHidden = true, isBlockable = false,
	canWalkOnEnergy = false, canWalkOnFire = false, canWalkOnPoison = false,
}

monster.light = { level = 0, color = 0 }
monster.voices = { interval = 12000, chance = 10, { text = "*munches hay*", yell = false } }
monster.events = {}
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
