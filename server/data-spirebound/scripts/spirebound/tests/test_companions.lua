-- AI4 hireable companions (docs/superpowers/specs/2026-12-21-hireable-companions-design.md; Q163, Q164): the rules the
-- game checks, on the real map and the real monster and spell tables. The played checks (hiring through the Company
-- Board's windows, fighting, the experience share, the places, the cavebot, the hour, a player hitting a companion,
-- a solo character in a party cave) run with real characters in tools/ai4_review.py.
local SC, D = SpireCompanions, SpireCompanionData

local function fake(name, opts)
	opts = opts or {}
	local t = {}
	function t:isMonster() return not opts.player end
	function t:getMaster() return opts.master end
	function t:getName() return name end
	function t:getId() return opts.id or 1 end
	return t
end

SpireTest.add("AI4: three companion kinds, each a summon-only creature", function()
	for _, role in ipairs(D.ORDER) do
		local r = D.roles[role]
		local mt = MonsterType(r.name)
		SpireTest.eq(mt ~= nil, true, r.name .. " exists")
		SpireTest.eq(mt and mt:experience() or -1, 0, r.name .. " gives no experience")
	end
	SpireTest.eq(D.MAX_PER_PARTY, 2, "two at most")
	SpireTest.eq(D.HOUR, 3600, "for an hour")
end)

SpireTest.add("AI4: about 60% of a player, about 10% of an hour's income (Jay, Q163)", function()
	SpireTest.eq(D.STRENGTH, 0.6, "60%")
	local s25 = SC.stats(25, "striker")
	SpireTest.eq(s25.hp < 0.65 * (150 + 15 * 24), true, "a level 25 striker's health under 65% of a Vanguard's: " .. s25.hp)
	SpireTest.eq(SC.price(25) > 0 and SC.price(25) < 2000, true, "a level 25 hour's price: " .. SC.price(25))
	SpireTest.eq(SC.price(60) >= SC.price(25), true, "higher floors cost more")
end)

SpireTest.add("AI4: each companion takes a lost share of the experience", function()
	SpireTest.eq(SC.expFactor(1, 0), 1, "alone: all of it")
	SpireTest.eq(math.abs(SC.expFactor(1, 2) - 1 / 3) < 1e-9, true, "alone with two: a third")
	SpireTest.eq(SC.expFactor(2, 1), 2 / 3, "two players and one companion: two thirds each")
	SpireTest.eq(SpireHooks.xpFns.companions ~= nil, true, "the share is taken in the engine's experience hook")
end)

SpireTest.add("AI4: who may hire (level, party size, two per party, two per account, the price)", function()
	local base = { level = 25, real = 1, inParty = 0, onAccount = 0, money = 99999 }
	local function try(over)
		local i = {}
		for k, v in pairs(base) do i[k] = v end
		for k, v in pairs(over or {}) do i[k] = v end
		return SC.mayHire(i)
	end
	SpireTest.eq((try()), true, "a solo climber may hire")
	SpireTest.eq((try({ real = 2, inParty = 1 })), true, "a pair with one may hire a second")
	SpireTest.eq((try({ real = 3 })), false, "a party of three real players may not")
	SpireTest.eq((try({ inParty = 2 })), false, "a party already with two may not")
	SpireTest.eq((try({ onAccount = 2 })), false, "an account whose characters hold two may not")
	SpireTest.eq((try({ money = 1 })), false, "without the gold, no")
	SpireTest.eq((try({ level = D.MIN_LEVEL - 1 })), false, "below level " .. D.MIN_LEVEL .. ", no")
end)

SpireTest.add("AI4: where companions wait (town, boss rooms, the Oathroom, PvP places) on the real map", function()
	SpireTest.eq(SC.placeReason(WorldPoints.temple_hearthgate, true), "town", "the temple: town")
	local b = WorldPoints.boss_room_floor1_nw
	SpireTest.eq(SC.placeReason(Position(b.x + 3, b.y + 3, b.z), false), "boss", "the Axe-Lord's room")
	SpireTest.eq(SC.placeReason(WorldPoints.oath_arrival, false), "oathroom", "the Oathroom")
	SpireTest.eq(SC.placeReason(Position(1050, 1050, 7), false), "pvp", "a contested zone")
	SpireTest.eq(SC.placeReason(Position(1353, 1207, 8), false), nil, "the Smugglers' Cellar (a party cave): yes")
	SpireTest.eq(SC.placeReason(Position(2020, 1189, 11), false), "boss", "Floor 2's underground boss room, under its wide open zone")
end)

SpireTest.add("AI4: never a boss, a hidden beast, a summon or a player", function()
	SpireTest.eq(SC.mayFight(fake("Bristle Boar")), true, "an ordinary monster")
	SpireTest.eq(SC.mayFight(fake("Gate Hound")), false, "the Gate Hound")
	SpireTest.eq(SC.mayFight(fake("Axe-Lord of the Stair")), false, "the Axe-Lord")
	SpireTest.eq(SC.mayFight(fake("Hollowfang")), SpireTrophies.byBoss("Hollowfang") == nil, "a hidden beast")
	SpireTest.eq(SC.mayFight(fake("Meadow Wolf", { master = fake("x") })), false, "a summon")
	SpireTest.eq(SC.mayFight(fake("Somebody", { player = true })), false, "a player")
	SpireTest.eq(SC.mayFight(nil), false, "nothing")
	-- Jay (Q164, 2026-12-22): "keep companions barred from all bosses"
	for _, n in ipairs({ "The Oathkeeper", "Goldback Toad", "The Paymaster", "Ironpurse", "Glasswing", "Bramblejaw" }) do
		SpireTest.eq(SC.mayFight(fake(n)), false, n .. " is barred")
	end
	SpireTest.eq(type(SC.bossNear), "function", "companions step away while a barred monster is near")
end)

SpireTest.add("AI4: the mender's heal and the shieldbearer's taunt are read from the spell table", function()
	local heal = SC.spell(D.roles.mender.heal)
	local taunt = SC.spell(D.roles.shieldbearer.taunt)
	SpireTest.eq(heal ~= nil and heal.kind == "heal_target", true, "Mend Other is a heal on another")
	SpireTest.eq(taunt ~= nil and taunt.kind == "taunt", true, "Challenge is a taunt")
	local a = SC.healAmount(30, heal)
	local ml = math.floor(30 * D.MAGIC_PER_LEVEL)
	local full = (30 / 5 + ml * heal.min + heal.base + 30 / 5 + ml * heal.max + heal.base * 2) / 2
	SpireTest.eq(a, math.max(1, math.floor(0.6 * full)), "60% of the spell's own formula: " .. a)
end)

SpireTest.add("AI4: the Company Board offers the hire, and !dismiss is a command", function()
	SpireTest.eq(type(SC.openWindow), "function", "the hire window")
	SpireTest.eq(type(SC.hire), "function", "the hire")
	SpireTest.eq(type(SC.dismissAll), "function", "dismiss")
end)

SpireTest.add("AI6: a fallen companion comes back after 2 minutes; three falls in ten minutes mean 5", function()
	local h, t = {}, 100000
	SpireTest.eq(SC.fallWait(h, t), 120, "the first fall: 2 minutes")
	SpireTest.eq(SC.fallWait(h, t + 200), 120, "the second: 2 minutes")
	SpireTest.eq(SC.fallWait(h, t + 400), 300, "the third within ten minutes: 5")
	SpireTest.eq(SC.fallWait(h, t + 2000), 120, "long after: 2 again")
	SpireTest.eq(D.roles.mender.selfHeal ~= nil and SC.spell(D.roles.mender.selfHeal).kind == "heal_self", true, "the mender's own heal is a heal_self row")
	SpireTest.eq(SC.LEASH >= 2, true, "a striker lets a distant target go after a few beats")
end)
