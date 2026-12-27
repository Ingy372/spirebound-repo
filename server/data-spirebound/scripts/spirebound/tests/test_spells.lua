-- Spell overhaul (docs/design/spells.md): counts, unlock curves, roles, the solo-difficulty rule, and real casts.

local function ownRows(v)
	local out = {}
	for _, row in ipairs(SpireSpells.list) do
		if row.voc ~= "all" and SpireSpells.allowed(row, v) then
			table.insert(out, row)
		end
	end
	return out
end

local function ownRowsAll() -- every row that is still a spell (SP2: folded ones keep their place in the list only)
	local out = {}
	for _, row in ipairs(SpireSpells.list) do
		if not row.retired then
			table.insert(out, row)
		end
	end
	return out
end

SpireTest.add("spells: every row registers with the engine at its level, mana and group", function()
	for _, row0 in ipairs(SpireSpells.list) do
		if row0.retired then -- SP2: folded into another spell, no spell of its own any more
			SpireTest.eq(Spell(row0.name) == nil, true, row0.name .. " is retired and not registered")
		end
	end
	for _, row in ipairs(ownRowsAll()) do
		local s = Spell(row.name)
		if not s then
			error(row.name .. " not registered")
		end
		SpireTest.eq(s:level(), SpireSpells.minLevel(row), row.name .. " engine level")
		SpireTest.eq(s:mana(), row.mana, row.name .. " mana")
		if s:needLearn() then
			error(row.name .. " still needs to be learned")
		end
	end
end)

SpireTest.add("spells: 26-34 own spells per vocation, 2 Lost Arts each, at most 40 with shared (SP2 added seven)", function()
	for v = 1, 4 do
		local own, lost, total = 0, 0, 0
		for _, row in ipairs(SpireSpells.list) do
			if SpireSpells.allowed(row, v) and not row.style then -- style abilities come from Mastery, not levels
				total = total + 1
				if row.voc ~= "all" then
					own = own + 1
				end
				if row.lostArt then
					lost = lost + 1
				end
			end
		end
		SpireTest.eq(own >= 26 and own <= 34, true, "vocation " .. v .. " has " .. own .. " own spells")
		SpireTest.eq(total <= 40, true, "vocation " .. v .. " has " .. total .. " spells in all")
		SpireTest.eq(lost, 2, "lost arts for vocation " .. v)
	end
	local voc0 = 0
	for _, row in ipairs(SpireSpells.list) do
		if SpireSpells.allowed(row, 0) then
			voc0 = voc0 + 1
		end
	end
	SpireTest.eq(voc0, 0, "no vocation yet: no spells")
end)

SpireTest.add("spells: each vocation has its own unlock curve, and every role mix", function()
	local curves = {}
	for v = 1, 4 do
		local levels = {}
		local kinds = { attack = 0, healing = 0, support = 0 }
		for _, row in ipairs(SpireSpells.list) do
			if SpireSpells.allowed(row, v) and not row.lostArt then
				table.insert(levels, SpireSpells.levelFor(row, v))
				kinds[SpireSpells.group(row)] = kinds[SpireSpells.group(row)] + 1
			end
		end
		table.sort(levels)
		curves[v] = table.concat(levels, ",")
		SpireTest.eq(kinds.attack >= 2 and kinds.healing >= 1 and kinds.support >= 6, true, "vocation " .. v .. " has attack, healing and support/utility spells")
	end
	for a = 1, 4 do
		for b = a + 1, 4 do
			SpireTest.eq(curves[a] ~= curves[b], true, "vocations " .. a .. " and " .. b .. " unlock differently")
		end
	end
	-- shared spells come at different levels per vocation
	local kindle
	for _, row in ipairs(SpireSpells.list) do
		if row.name == "Kindle" then kindle = row end
	end
	SpireTest.eq(SpireSpells.levelFor(kindle, 4) ~= SpireSpells.levelFor(kindle, 1), true, "Kindle: Vanguard and Arcanist differ")
	local names = {}
	for _, r in ipairs(SpireSpells.unlockedAt(14, 1)) do
		names[r.name] = true
	end
	SpireTest.eq(names["Hearth Ration"] and names["Quickstep"] and not names["Thorn Strike"], true, "arcanist level 14 unlocks")
	-- Jay, 2026-12-14 (Q155): both casters learn their mana shield at level 7, and it is cheap to cast
	local shield = {}
	for v = 1, 2 do
		for _, r in ipairs(SpireSpells.unlockedAt(7, v)) do
			if r.kind == "manashield" then shield[v] = r end
		end
	end
	SpireTest.eq(shield[1] and shield[1].name, "Mana Ward", "the Arcanist's mana shield at level 7")
	SpireTest.eq(shield[2] and shield[2].name, "Mist Veil", "the Mystic's mana shield at level 7")
	SpireTest.eq(shield[1].mana <= 25 and shield[2].mana <= 25, true, "the mana shields are cheap to cast")
	for _, r in ipairs(SpireSpells.unlockedAt(120, 1)) do
		if r.lostArt then error("Lost Arts must not unlock by level") end
	end
	local row = { lostArt = 5 }
	SpireTest.eq(SpireSpells.knowsLostArt(row, function() return false end), false, "not yet earned")
	SpireTest.eq(SpireSpells.knowsLostArt(row, function(f) return f == 5 end), true, "earned on floor 5")
end)

-- Area "power" = tiles hit x average multiplier / cooldown. Every Vanguard area spell must be well under half of
-- every other vocation's first area spell (Tibia's solo curve: knights hardest), and it has only two: Whirlwind and
-- the late Faultline.
local function areaPower(row)
	return SpireSpells.areaSize(row.area) * (row.min + row.max) / 2 / row.cd
end

SpireTest.add("spells: the Vanguard's area attacks are few, late and weak next to the others' first one", function()
	local vAreas = {}
	for _, row in ipairs(ownRows(4)) do
		if row.kind == "attack_area" or row.kind == "zone" or row.kind == "trail_dash" then table.insert(vAreas, row) end
	end
	table.sort(vAreas, function(a, b) return a.level < b.level end)
	-- SP2 (Jay, 2026-12-21: each class on its own clock): Crescent Cut 12, Whirlwind 18, Earthsplitter 32 and Tremor
	-- Stomp 45 join the late Faultline. Each stays weak next to the other classes' first area spell (checked below).
	local names = {}
	for _, r in ipairs(vAreas) do table.insert(names, r.name) end
	SpireTest.eq(table.concat(names, "/"), "Crescent Cut/Whirlwind/Earthsplitter/Tremor Stomp/Faultline", "the Vanguard's damaging area spells")
	for v = 1, 3 do
		local first
		for _, row in ipairs(ownRows(v)) do
			if row.kind == "attack_area" and row.min >= 0.6 and (not first or row.level < first.level) then
				first = row
			end
		end
		for _, va in ipairs(vAreas) do
			SpireTest.eq(areaPower(va) < areaPower(first) * 0.5, true, va.name .. " vs " .. first.name)
		end
		if v == 1 then -- the Arcanist's comes first of all (Cinder Burst at 6)
			SpireTest.eq(vAreas[1].level > first.level, true, "Vanguard gets its area spell later than " .. first.name)
		end
	end
end)

-- The 2026-11-16 pass: staged areas, evolving looks, riders and Elemental Clash
local function rowNamed(name)
	for _, r in ipairs(SpireSpells.list) do
		if r.name == name then return r end
	end
	error("no spell called " .. name)
end

SpireTest.add("spells: area shapes turn with the caster and play out in stages", function()
	SpireTest.eq(SpireSpells.areaSize("ring1"), 8, "ring1 tiles")
	SpireTest.eq(SpireSpells.areaSize("ring2"), 20, "ring2 tiles")
	SpireTest.eq(SpireSpells.areaSize("wave"), 7, "wave tiles")
	SpireTest.eq(SpireSpells.areaSize("target1"), 9, "target1 includes the target's own tile")
	-- a beam facing east runs along +x
	for _, t in ipairs(SpireSpells.areaOffsets("beam", 1)) do
		SpireTest.eq(t.dy == 0 and t.dx >= 1 and t.dx <= 5, true, "beam east tile " .. t.dx .. "," .. t.dy)
	end
	for _, t in ipairs(SpireSpells.areaOffsets("beam", 2)) do
		SpireTest.eq(t.dx == 0 and t.dy >= 1, true, "beam south tile")
	end
	local function fixed(n) return n end
	local stages, step = SpireSpells.stages(rowNamed("Inferno Core"), 0, fixed)
	SpireTest.eq(#stages, 2, "a 2-ring burst has two stages")
	SpireTest.eq(#stages[1] .. "+" .. #stages[2], "8+12", "inner ring first, then the outer")
	SpireTest.eq(step > 0, true, "with a pause between")
	stages = SpireSpells.stages(rowNamed("Arc Beam"), 0, fixed)
	SpireTest.eq(#stages, 5, "a beam sweeps tile by tile")
	stages = SpireSpells.stages(rowNamed("Whirlwind"), 0, fixed)
	SpireTest.eq(#stages, 8, "Whirlwind goes round one tile at a time")
	local n = 0
	for _, st in ipairs((SpireSpells.stages(rowNamed("Stormcall"), 0, fixed))) do n = n + #st end
	SpireTest.eq(n, 20, "a rain still lands on every tile once")
	for _, row in ipairs(SpireSpells.list) do
		if row.area then
			if not SpireSpells.AREAS[row.area] then error(row.name .. " uses an unknown area") end
			local total = 0
			for _, st in ipairs((SpireSpells.stages(row, 0, fixed))) do total = total + #st end
			SpireTest.eq(total, SpireSpells.areaSize(row.area), row.name .. " stages cover its area")
		end
	end
end)

SpireTest.add("spells: looks evolve with level, riders add up, the next unlock is announced", function()
	local ember, volt = rowNamed("Ember Strike"), rowNamed("Volt Strike") -- (SP2: a signature spell's look follows its rank, test_spell_ranks.lua)
	SpireTest.eq(SpireSpells.visuals(ember, 150, 1).impact2, nil, "Ember Strike is plain at rank 1, whatever the level")
	SpireTest.eq(SpireSpells.visuals(ember, 10, 2).impact2, SpireFx.EMBER_BURST, "second look at rank 2: the hand-drawn burst")
	SpireTest.eq(SpireSpells.visuals(ember, 10, 3).impact2, SpireFx.EMBER_BURST3, "at rank 3 the larger burst plays instead of it")
	SpireTest.eq(SpireSpells.SECOND_LOOK_MS >= 150 and SpireSpells.SECOND_LOOK_MS <= 250, true, "a second look follows the first by a moment, or the client drops it")
	for _, r in ipairs(SpireSpells.list) do
		if r.name == "Frost Wave" or r.name == "Fireburst Wave" then
			SpireTest.eq(r.rankDelay, 650, r.name .. ": the wave's rank look waits 650 ms for the wave's own long look (filmed 2026-12-24)")
		elseif r.name == "Frost Strike" then
			SpireTest.eq(r.rankDelay, 900, "Frost Strike: its rank look waits for the stock ice block to clear (filmed 2026-12-24)")
		elseif r.rankDelay then
			SpireTest.eq(r.rankAt, "tiles", r.name .. ": only a tile look takes its own delay")
		elseif r.name == "Ember Strike" then
			SpireTest.eq(r.rankDelay, nil, "Ember Strike has no delay of its own for every rank")
			SpireTest.eq(SpireSpells.visuals(r, 10, 1).rankDelay, nil, "rank 1 has no rank look to delay")
			SpireTest.eq(SpireSpells.visuals(r, 10, 2).rankDelay, 650, "its rank 2 burst waits 650 ms for the stock fire (filmed 2026-12-24)")
			SpireTest.eq(SpireSpells.visuals(r, 10, 3).rankDelay, 650, "and so does its rank 3 burst (at 180 ms it was dropped in one film of three)")
		end
	end
	for _, r in ipairs(SpireSpells.list) do
		if r.ranks == true and r.kind == "attack_area" and (r.name == "Whirlwind" or r.name == "Earthsplitter" or r.name == "Fireburst Wave" or r.name == "Arc Beam") then
			SpireTest.eq(r.rankAt == "caster" or r.rankAt == "tiles", true, r.name .. ": its rank look has a place to play")
		end
	end
	SpireTest.eq(SpireSpells.visuals(ember, 10, 3).effect, SpireFx.EMBER_PILLAR, "third look at rank 3")
	SpireTest.eq(#(volt.evolve or {}) > 0 and SpireSpells.visuals(volt, 10).impact2 == nil and SpireSpells.visuals(volt, 60).impact2 ~= nil, true, "Volt Strike still grows with level")
	SpireTest.eq(SpireSpells.visuals(volt, 120).impact2, nil, "at 120 the violet bolt is the whole hit: no cyan after it")
	SpireTest.eq(SpireSpells.visuals(volt, 120).effect, SpireFx.VIOLET_BOLT, "and the violet bolt is its look")
	local mercy, ambush = rowNamed("Mercy Shot"), SpireSpells.effective(rowNamed("Piercing Shot"), 18) -- SP2: Ambush folded in
	SpireTest.eq(SpireSpells.riderBonus(mercy, 0.25), 0.75, "Mercy Shot on a wounded target")
	SpireTest.eq(SpireSpells.riderBonus(mercy, 0.8), 0, "Mercy Shot on a healthy target")
	SpireTest.eq(SpireSpells.riderBonus(ambush, 1), 0.5, "Piercing Shot with Ambush on an untouched target")
	SpireTest.eq(SpireSpells.riderBonus(SpireSpells.effective(rowNamed("Piercing Shot"), 17), 1), 0, "no Ambush before level 18")
	SpireTest.eq(SpireSpells.riderBonus(ambush, 0.99), 0, "Ambush once it is hurt")
	local level, names = SpireSpells.nextUnlock(3, 1)
	SpireTest.eq(level .. ":" .. table.concat(names, ","), "4:Mending Spark", "Arcanist at 3 learns next at 4 (F1-02)")
	SpireTest.eq(SpireSpells.nextUnlock(100000, 1), nil, "nothing after the last spell")
	-- every custom effect id is unique and above the engine's own
	local seen = {}
	for name, id in pairs(SpireFx) do
		SpireTest.eq(id > 309 and not seen[id], true, "effect " .. name)
		seen[id] = true
	end
	for name, id in pairs(SpireFxNext) do -- the looks waiting for a yes: their own numbers, none of them in use yet
		if name ~= "ON" then
			SpireTest.eq(id > 309 and not seen[id], true, "waiting effect " .. name)
			seen[id] = true
		end
	end
	for name, id in pairs(SpireMissile) do
		SpireTest.eq(id > 100, true, "missile " .. name .. " is above the engine's own")
	end
	-- there is always a next spell to look forward to: no gap longer than 70 levels up to the level 300 capstone
	for v = 1, 4 do
		local levels = {}
		for _, row in ipairs(SpireSpells.list) do
			if SpireSpells.allowed(row, v) and not row.lostArt then table.insert(levels, SpireSpells.levelFor(row, v)) end
		end
		table.sort(levels)
		for i = 2, #levels do
			SpireTest.eq(levels[i] - levels[i - 1] <= 70, true, "vocation " .. v .. " gap before level " .. levels[i])
		end
		SpireTest.eq(levels[#levels], 300, "vocation " .. v .. " capstone")
	end
end)

SpireTest.add("spells: Elemental Clash rules", function()
	local bonus, mark, name = SpireClash.resolve(nil, "fire")
	SpireTest.eq(bonus .. "/" .. tostring(mark), "0/fire", "fire on a clean monster leaves a fire mark")
	bonus, mark, name = SpireClash.resolve("fire", "fire")
	SpireTest.eq(bonus .. "/" .. tostring(mark), "0/fire", "same element: no clash, mark renewed")
	bonus, mark, name = SpireClash.resolve("fire", "energy")
	SpireTest.eq(bonus .. "/" .. tostring(mark) .. "/" .. name, "25/false/Flashfire", "fire then energy clashes")
	bonus, mark, name = SpireClash.resolve("energy", "fire")
	SpireTest.eq(name, "Flashfire", "either order")
	bonus, mark, name = SpireClash.resolve("ice", "physical")
	SpireTest.eq(bonus .. "/" .. name, "25/Breaker", "a weapon blow breaks a mark")
	bonus, mark = SpireClash.resolve(nil, "physical")
	SpireTest.eq(bonus .. "/" .. tostring(mark), "0/nil", "a weapon blow leaves no mark")
	bonus, mark = SpireClash.resolve("ice", nil)
	SpireTest.eq(bonus .. "/" .. tostring(mark), "0/nil", "other damage does nothing")
	local els = { "fire", "energy", "ice", "earth", "holy" }
	for i = 1, #els do
		for j = i + 1, #els do
			local _, _, n = SpireClash.resolve(els[i], els[j])
			SpireTest.eq(n ~= nil and n ~= "Breaker", true, els[i] .. " + " .. els[j] .. " has its own name")
		end
	end
end)

SpireTest.add("spells: knock-back and Lifeseed on a real monster, bosses stay put", function()
	local spot = WorldPoints.centre_boar_meadow
	local m = Game.createMonster("Field Rat", spot, true, true)
	if not m then error("could not place a test monster") end
	local id = m:getId()
	SpireTest.eq(SpireSpells.movable(m), true, "an ordinary monster can be moved")
	local from = m:getPosition()
	local moved = 0
	for _, d in ipairs({ { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 } }) do
		moved = SpireSpells.shove(m, d[1], d[2], 2)
		if moved > 0 then break end
	end
	SpireTest.eq(moved > 0 and m:getPosition():getDistance(from) == moved, true, "the monster slid " .. moved .. " tiles")
	-- Lifeseed: a killing blow leaves it on 1 health and uses the seed up
	SpireBuffs.seed[id] = { pct = 35, untilTime = os.time() + 5 }
	doTargetCombatHealth(0, m, COMBAT_PHYSICALDAMAGE, -99999, -99999, CONST_ME_NONE, ORIGIN_SPELL)
	local alive = Creature(id)
	SpireTest.eq(alive and alive:getHealth() or "dead", 1, "the seeded creature survives on 1 health")
	SpireTest.eq(SpireBuffs.seed[id], nil, "the seed is used up")
	if alive then alive:remove() end
	local bossType = MonsterType("Axe-Lord of the Stair")
	SpireTest.eq(bossType ~= nil and bossType:canPushCreatures(), true, "bosses are marked as too heavy to drag")
end)

SpireTest.add("spells: every kind has code, targeted spells ask for a target, groups are right", function()
	for _, row in ipairs(SpireSpells.list) do
		local isAttack = row.kind == "attack_target" or row.kind == "attack_area"
		if not isAttack and not SpireSpells.KINDS[row.kind] then
			error(row.name .. " has no code for kind " .. row.kind)
		end
	end
	SpireTest.eq(SpireSpells.group(rowNamed("Emberfield")), "attack", "a burning zone is an attack")
	SpireTest.eq(SpireSpells.group(rowNamed("Caltrops")), "support", "a slowing zone is support")
	SpireTest.eq(SpireSpells.group(rowNamed("Bloomburst")), "healing", "Bloomburst is a heal first")
	SpireTest.eq(SpireSpells.aggressive(rowNamed("Iron Reach")), true, "dragging a monster is an attack on it")
	SpireTest.eq(SpireSpells.aggressive(rowNamed("Lifeseed")), false, "Lifeseed is friendly")
end)

SpireTest.add("spells: damage numbers at sample levels", function()
	local function row(name)
		for _, r in ipairs(SpireSpells.list) do
			if r.name == name then return r end
		end
	end
	-- level 30 Arcanist with magic level 20: Ember Strike 6 + 24 + 5 .. 6 + 40 + 10
	local mn, mx = SpireSpells.range(row("Ember Strike"), 30, 20)
	SpireTest.eq(mn .. "-" .. mx, "35-56", "Ember Strike at level 30, magic 20")
	-- level 40 Vanguard with sword 60: Heavy Strike 8 + 48 + 5 .. 8 + 90 + 10
	mn, mx = SpireSpells.range(row("Heavy Strike"), 40, 60)
	SpireTest.eq(mn .. "-" .. mx, "61-108", "Heavy Strike at level 40, sword 60")
	-- Second Wind grows with level: 30 * 1.0 + 20 .. 30 * 1.6 + 40
	mn, mx = SpireSpells.range(row("Second Wind"), 30, 30)
	SpireTest.eq(mn .. "-" .. mx, "50-88", "Second Wind at level 30")
end)

-- A stand-in caster with a real backpack (the test boot has no logged-in players)
local function fakeCaster(tag)
	local pos = WorldPoints.temple_hearthgate
	local bp = Game.createItem(2854, 1, pos)
	local p = { bp = bp, msgs = {} }
	function p:addItem(id, n) return bp:addItem(id, n) end
	function p:removeItem(id, n)
		for i = 0, bp:getSize() - 1 do
			local it = bp:getItem(i)
			if it and it:getId() == id then
				return it:remove(n)
			end
		end
		return false
	end
	function p:sendCancelMessage(m) table.insert(self.msgs, m) end
	function p:getPosition() return pos end
	return p
end

local function countIn(bp, id)
	local n = 0
	for i = 0, bp:getSize() - 1 do
		local it = bp:getItem(i)
		if it and it:getId() == id then n = n + it:getCount() end
	end
	return n
end

SpireTest.add("spells: conjuring uses up a blank rune (cast through the real spell code)", function()
	local fire
	for _, r in ipairs(SpireSpells.list) do
		if r.name == "Conjure Fire Rune" then fire = r end
	end
	local p = fakeCaster("conjure")
	SpireTest.eq(SpireSpells.KINDS.conjure(fire, p), false, "no blank rune: refused")
	SpireTest.eq(p.msgs[1]:find("blank rune", 1, true) ~= nil, true, "tells you why")
	p:addItem(SpireSpells.BLANK_RUNE, 1)
	SpireTest.eq(SpireSpells.KINDS.conjure(fire, p), true, "with a blank rune: works")
	SpireTest.eq(countIn(p.bp, SpireSpells.BLANK_RUNE), 0, "blank rune used up")
	SpireTest.eq(countIn(p.bp, fire.item) >= 1, true, "fire runes made")
	p.bp:remove()
	for _, r in ipairs(SpireSpells.list) do
		if r.kind == "conjure" and (r.item == 3447 or r.item == 3446 or r.item == 3277) then
			error(r.name .. " conjures ammunition")
		end
	end
end)

SpireTest.add("spells: Undying Oath and damage reduction work on a real creature", function()
	SpireTest.eq(SpireBuffs.undyingClamp(100, 250), 99, "lethal hit leaves 1")
	SpireTest.eq(SpireBuffs.undyingClamp(100, 40), 40, "small hit unchanged")
	SpireTest.eq(SpireBuffs.apply(100, 30, 0), 70, "30% reduction")
	SpireTest.eq(SpireBuffs.apply(100, 0, 10), 110, "10% mark")
	local m = Game.createMonster("Field Rat", WorldPoints.centre_boar_meadow, true, true) -- open ground, not a protection zone
	if not m then
		error("could not place a test monster")
	end
	local id = m:getId()
	local full = m:getHealth()
	doTargetCombatHealth(0, m, COMBAT_PHYSICALDAMAGE, -1, -1, CONST_ME_NONE, ORIGIN_SPELL)
	SpireTest.eq(m:getHealth(), full - 1, "a plain 1-damage hit lands")
	SpireBuffs.undying[id] = os.time() + 5
	doTargetCombatHealth(0, m, COMBAT_PHYSICALDAMAGE, -99999, -99999, CONST_ME_NONE, ORIGIN_SPELL)
	local alive = Creature(id)
	SpireTest.eq(alive and alive:getHealth() or "dead", 1, "undying creature survives a lethal hit on 1 HP")
	SpireBuffs.undying[id] = nil
	if alive then
		alive:addHealth(alive:getMaxHealth())
		SpireBuffs.addReduction(id, 50, 5)
		local before = alive:getHealth()
		doTargetCombatHealth(0, alive, COMBAT_PHYSICALDAMAGE, -10, -10, CONST_ME_NONE, ORIGIN_SPELL)
		SpireTest.eq(before - alive:getHealth(), 5, "50% reduction halves a 10 damage hit")
		SpireBuffs.reduce[id] = nil
		alive:remove()
	end
end)

-- Playtest-sized bug found by the in-client spell test (2026-11-17): ally spells were registered with the engine's
-- "player name" parameter, which refuses the spell when no name is given, so "mend other" or "field dressing" on
-- yourself never ran. The name is optional: no name = yourself.
SpireTest.add("spells: ally spells can be cast with no name (on yourself)", function()
	local ally = { heal_target = true, hot_target = true, dr_target = true, seed = true, heal_chain = true, heal_burst = true }
	local n = 0
	for _, row in ipairs(SpireSpells.list) do
		if ally[row.kind] then
			local s = Spell(row.name)
			SpireTest.eq(s:hasPlayerNameParam(), false, row.name .. " must not demand a player name")
			SpireTest.eq(s:hasParams(), true, row.name .. " still takes an optional name")
			n = n + 1
		end
	end
	SpireTest.eq(n >= 7, true, "ally spells checked: " .. n)
end)

-- Jay's playtest (2026-11-17): "the last time I tested the haste spell it actually made my character slower".
-- The engine's speed formula gives the new speed, not the change; checked here on a real monster.
SpireTest.add("spells: haste makes you faster and slows slow (they don't freeze)", function()
	SpireTest.eq(SpireSpells.speedAfter(200, 0.3), 260, "Quickstep at base speed 200")
	SpireTest.eq(SpireSpells.speedAfter(200, -0.45), 110, "a 45% slow at base speed 200")
	SpireTest.eq(SpireSpells.speedAfter(200, -0.99), 40, "never below walking speed 40")
	local m = Game.createMonster("Field Rat", WorldPoints.centre_boar_meadow, true, true)
	if not m then error("could not place a test monster") end
	local base = m:getSpeed()
	local haste = Condition(CONDITION_HASTE)
	haste:setParameter(CONDITION_PARAM_TICKS, 5000)
	m:addCondition(SpireSpells.setSpeed(haste, 0.3))
	local fast = m:getSpeed()
	m:removeCondition(CONDITION_HASTE)
	local slow = Condition(CONDITION_PARALYZE)
	slow:setParameter(CONDITION_PARAM_TICKS, 5000)
	m:addCondition(SpireSpells.setSpeed(slow, -0.45))
	local slowed = m:getSpeed()
	m:remove()
	SpireTest.eq(fast > base * 1.2, true, "haste: base " .. base .. ", hasted " .. fast)
	SpireTest.eq(slowed < base * 0.7 and slowed > base * 0.4, true, "slow: base " .. base .. ", slowed " .. slowed)
	-- and every haste spell in the table really is faster
	for _, row in ipairs(SpireSpells.list) do
		if row.speed then
			SpireTest.eq(SpireSpells.speedAfter(250, row.speed) > 250, true, row.name .. " is faster")
		end
	end
end)

-- PvP pass (DESIGN 6.7, Jay 2026-11-17: the proven Tibia core for control, plus terrain and counters)
SpireTest.add("pvp spells: players are held briefly and then immune; Wild PvP holds them fully", function()
	SpireTest.eq(SpireSpells.holdSeconds(false, 3, nil, 100, false), 3, "monsters: full time")
	local secs, untilT = SpireSpells.holdSeconds(true, 3, nil, 100, false)
	SpireTest.eq(secs .. "/" .. untilT, "1/105", "players: half (at least 1 s), then 4 s immune")
	SpireTest.eq(SpireSpells.holdSeconds(true, 3, 105, 103, false), 0, "immune players can't be held again")
	SpireTest.eq(SpireSpells.holdSeconds(true, 3, 105, 106, false), 1, "after the immunity, they can")
	SpireTest.eq(SpireSpells.holdSeconds(true, 3, 105, 103, true), 3, "Wild PvP: full time, no immunity")
	SpireTest.eq(SpireSpells.pvpBonus(0.6, true), 0.3, "finishers give half the bonus against players")
	SpireTest.eq(SpireSpells.pvpBonus(0.6, false), 0.6, "and all of it against monsters")
	SpireTest.eq(SpireArena.KINDS.wild.wild, true, "Wild PvP is an arena event")
	local wildDays = 0
	for d = 0, 6 do
		if SpireArena.kindForDay(d) == "wild" then wildDays = wildDays + 1 end
	end
	SpireTest.eq(wildDays, 1, "Wild PvP runs one day a week")
	SpireTest.eq(SpireSpells.wildAt(WorldPoints.centre_boar_meadow), false, "never in the open world")
end)

SpireTest.add("pvp spells: only the Vanguard's spells move players; Lifeseed is monster-only", function()
	local moversOfPlayers = {}
	for _, row in ipairs(SpireSpells.list) do
		if row.pvpMove then
			table.insert(moversOfPlayers, row.name)
			SpireTest.eq(row.voc ~= "all" and row.voc[1] == 4, true, row.name .. " is a Vanguard spell")
			SpireTest.eq(row.kind, "attack_target", row.name .. " must hit first (so PvP rules decide)")
		end
	end
	table.sort(moversOfPlayers)
	SpireTest.eq(table.concat(moversOfPlayers, ","), "Iron Reach,Shield Bash", "the two player-movers")
	local snare
	for _, row in ipairs(SpireSpells.list) do
		if row.name == "Pinning Shot" then snare = row end
	end
	SpireTest.eq(snare.kind .. "/" .. tostring(snare.root), "attack_target/3", "Pinning Shot roots through a real hit")
end)

SpireTest.add("pvp spells: vine walls, fire burns them, Breach Arrow breaks walls, haste cures slows", function()
	local base = WorldPoints.centre_boar_meadow
	SpireTest.eq(#SpireSpells.VINES, 2, "vine items exist")
	SpireTest.eq(#SpireSpells.BARRIERS, 2, "barrier items exist")
	local tiles = SpireSpells.wallTiles(100, 100, 0, 3, 2)
	SpireTest.eq(#tiles .. ":" .. tiles[1].x .. "," .. tiles[1].y .. ":" .. tiles[3].x .. "," .. tiles[3].y, "3:99,98:101,98", "a wall across your path, 2 ahead")
	-- find an open tile east of the meadow centre for the walls
	local spot
	for dx = 1, 6 do
		local p = Position(base.x + dx, base.y, base.z)
		local t = Tile(p)
		if t and t:getGround() and not t:hasFlag(TILESTATE_BLOCKSOLID) and not t:getTopCreature() then spot = p break end
	end
	if not spot then error("no open tile near the meadow centre") end
	local vine = Game.createItem(ITEM_WILDGROWTH, 1, spot)
	SpireTest.eq(vine ~= nil, true, "a vine wall grows")
	SpireTest.eq(SpireSpells.burnVines(spot), true, "fire burns it")
	SpireTest.eq(Tile(spot):getItemById(ITEM_WILDGROWTH), nil, "and it is gone")
	Game.createItem(ITEM_MAGICWALL, 1, spot)
	local from = Position(spot.x - 1, spot.y, spot.z)
	local hit = SpireSpells.breakFirstWall(from, DIRECTION_EAST, 6)
	SpireTest.eq(hit ~= nil and hit == spot, true, "Breach Arrow breaks the barrier straight ahead")
	SpireTest.eq(Tile(spot):getItemById(ITEM_MAGICWALL), nil, "the barrier is gone")
	-- haste breaks a slow (the counter to roots)
	local m = Game.createMonster("Field Rat", base, true, true)
	if not m then error("could not place a test monster") end
	SpireSpells.pin(m, 5, 0.9)
	SpireTest.eq(m:getCondition(CONDITION_PARALYZE) ~= nil, true, "rooted")
	local quick
	for _, row in ipairs(SpireSpells.list) do
		if row.name == "Quickstep" then quick = row end
	end
	SpireSpells.KINDS.haste(quick, m)
	SpireTest.eq(m:getCondition(CONDITION_PARALYZE), nil, "haste frees it")
	m:remove()
end)

-- FLOOR1_REVIEW.md F1-02: no class spends its first half hour with no spell
SpireTest.add("spells: every class has an attack spell at level 1 and a heal by level 4", function()
	for _, voc in ipairs({ 1, 2, 3, 4 }) do
		local attack, heal = false, false
		for _, r in ipairs(SpireSpells.unlockedAt(1, voc)) do
			if r.kind == "attack_target" then attack = true end
		end
		for level = 1, 4 do -- SP2: each class's first heal has its own level (Mystic 2, Vanguard 3, the others 4)
			for _, r in ipairs(SpireSpells.unlockedAt(level, voc)) do
				if r.kind == "heal_self" or r.kind == "heal_target" then heal = true end
			end
		end
		SpireTest.eq(attack, true, "vocation " .. voc .. ": an attack spell at level 1")
		SpireTest.eq(heal, true, "vocation " .. voc .. ": a heal by level 4")
	end
end)

-- A warning never looks like a heal (the lead, 2026-12-23): the sun is healing ground and Dawnstrider's aura only
SpireTest.add("spells: the Ranger's warnings have their own mark and the sun is never a warning", function()
	SpireTest.eq(SpireFx.BOSS_DANGER, 448, "the bosses' danger mark is named")
	SpireTest.eq(SpireFx.BOSS_SAFE, 449, "the bosses' safe mark is named")
	for _, r in ipairs(SpireSpells.list) do
		SpireTest.eq(r.warn ~= SpireFx.SUN_SIGIL, true, r.name .. " does not warn with the sun")
		if r.name == "Falling Star" or r.name == "Constellation" then
			SpireTest.eq(r.warn, SpireFx.STAR_WARNING, r.name .. " warns with the star mark")
			SpireTest.eq((r.warnAt or 0) + 720 <= r.delay, true, r.name .. ": the mark is over when the hit lands")
		end
		if r.name == "Sanctified Ground" then
			SpireTest.eq(r.effect, SpireFx.SUN_SIGIL, "Sanctified Ground is the sun")
		end
	end
end)

-- Standard of Defiance (Jay, 2026-12-23): the banner shelters its own side while they stand within its radius, and
-- only then; it stands where it was planted and falls when its time is up.
SpireTest.add("spells: Standard of Defiance shelters its party inside its radius only", function()
	local row
	for _, r in ipairs(SpireSpells.list) do
		if r.name == "Standard of Defiance" then
			row = r
		end
	end
	SpireTest.eq(row.kind, "banner", "the banner spell")
	SpireTest.eq(row.pct, 12, "12% less damage by the banner")
	SpireTest.eq(row.duration, 8, "it stands 8 seconds (unchanged)")
	SpireTest.eq(row.radius, 4, "4 tiles round it (unchanged)")
	local banners = { { owner = 1, x = 100, y = 100, z = 7, radius = 4, pct = 12, untilTime = 50 } }
	local yes, no = function() return true end, function() return false end
	SpireTest.eq(SpireBuffs.bannerPct(banners, 100, 100, 7, 10, yes), 12, "at the banner")
	SpireTest.eq(SpireBuffs.bannerPct(banners, 104, 96, 7, 10, yes), 12, "four tiles off, cornerwise: still inside")
	SpireTest.eq(SpireBuffs.bannerPct(banners, 105, 100, 7, 10, yes), 0, "five tiles off: outside, no shelter")
	SpireTest.eq(SpireBuffs.bannerPct(banners, 100, 100, 6, 10, yes), 0, "another level: no shelter")
	SpireTest.eq(SpireBuffs.bannerPct(banners, 100, 100, 7, 50, yes), 0, "the banner has fallen: no shelter")
	SpireTest.eq(SpireBuffs.bannerPct(banners, 100, 100, 7, 10, no), 0, "someone else's banner: no shelter")
	banners[2] = { owner = 2, x = 101, y = 100, z = 7, radius = 4, pct = 15, untilTime = 50 }
	SpireTest.eq(SpireBuffs.bannerPct(banners, 100, 100, 7, 10, yes), 15, "two banners: the stronger counts, they never add up")
	-- the real path: a hit on a creature is not sheltered (monsters never are), and the damage event reads the list
	local keep = SpireBuffs.banners
	SpireBuffs.banners = { { owner = 0, x = 0, y = 0, z = 0, radius = 4, pct = 12, untilTime = os.time() + 5 } }
	local m = Game.createMonster("Field Rat", WorldPoints.centre_boar_meadow, false, true)
	if m then
		local before = m:getHealth()
		doTargetCombatHealth(0, m, COMBAT_PHYSICALDAMAGE, -10, -10, CONST_ME_NONE, ORIGIN_SPELL)
		SpireTest.eq(before - m:getHealth(), 10, "a monster by a banner takes the full hit")
		m:remove()
	end
	SpireBuffs.banners = keep
end)

-- SP3 (Jay, 2026-12-25): Elemental Chaos in Worldfire's place, "fire, ice, and lighting going off in one spell"
SpireTest.add("spells: Elemental Chaos deals the old total in three equal parts and never clashes with itself", function()
	local row, id
	for i, r in ipairs(SpireSpells.list) do
		if r.name == "Elemental Chaos" then
			row, id = r, 300 + i
		end
		SpireTest.eq(r.name ~= "Worldfire", true, "Worldfire is gone")
	end
	SpireTest.eq(id, 394, "it kept Worldfire's number")
	SpireTest.eq(row.level .. "/" .. row.mana .. "/" .. row.cd .. "/" .. row.area, "300/800/45/target3", "same level, mana, cooldown and reach")
	SpireTest.eq(#row.elements .. "/" .. #row.effects .. "/" .. #row.warns, "3/3/3", "three elements, each with its look and its warning")
	for total = 995, 1005 do
		SpireTest.eq(SpireSpells.share(total, 1, 3) + SpireSpells.share(total, 2, 3) + SpireSpells.share(total, 3, 3), total, "the parts add up to " .. total)
	end
	local three = { "fire", "ice", "energy" }
	for dx = -3, 3 do
		for dy = -3, 3 do
			local here = SpireSpells.tileLook(three, dx, dy)
			SpireTest.eq(here ~= SpireSpells.tileLook(three, dx + 1, dy) and here ~= SpireSpells.tileLook(three, dx, dy + 1), true, "neighbouring tiles differ")
		end
	end
	SpireTest.eq(not SpireSpells.quietClash, true, "clashes are on again after a cast")
end)

SpireTest.add("spells: a zone's ground loops, one for every tile or a list laid so neighbours differ", function()
	local many = { grounds = { 901, 902, 903 }, ground = 900 }
	for x = 1000, 1004 do
		for y = 1000, 1004 do
			local here = SpireSpells.groundLook(many, { x = x, y = y }, true)
			SpireTest.eq(here ~= SpireSpells.groundLook(many, { x = x + 1, y = y }, true) and here ~= SpireSpells.groundLook(many, { x = x, y = y + 1 }, true), true, "neighbouring tiles wear different loops")
		end
	end
	SpireTest.eq(SpireSpells.groundLook({ ground = 900 }, { x = 1000, y = 1000 }, true), 900, "a row with only ground wears it on every tile")
	SpireTest.eq(SpireSpells.groundLook({ ground = 900 }, { x = 1003, y = 1001 }, true), 900, "a row with only ground wears it on every tile")
	SpireTest.eq(SpireSpells.groundLook({}, { x = 1000, y = 1000 }, true), nil, "a row with neither keeps its ordinary effect")
	SpireTest.eq(SpireSpells.groundLook(many, { x = 1000, y = 1000 }, false), nil, "no loop while the hand-drawn looks are switched off")
	local patch = SpireSpells.byName and SpireSpells.byName["Bramble Patch"]
	for _, r in ipairs(SpireSpells.list) do
		if r.name == "Bramble Patch" then
			patch = r
		end
	end
	SpireTest.eq(#patch.grounds, 3, "Bramble Patch has three thickets, so no tile wears its neighbour's")
end)

SpireTest.add("spells: a lightning spell never warns with fire", function()
	for _, r in ipairs(SpireSpells.list) do
		if r.element == COMBAT_ENERGYDAMAGE then
			SpireTest.eq(r.warn ~= SpireFx.EMBER_SIGIL, true, r.name .. " does not warn with embers")
		end
	end
end)

SpireTest.add("spells: a CRIT! mark follows a spell's own hit picture on its tile, so the client shows both", function()
	local a, b = Position(1001, 1001, 7), Position(1002, 1001, 7)
	SpireSpells.critPending, SpireSpells.critCount = {}, 0
	SpireTest.eq(SpireSpells.holdMark(a), false, "no mark waiting: nothing to hold")
	SpireSpells.critMark(a)
	SpireTest.eq(SpireSpells.holdMark(b), false, "the tile beside it holds nothing")
	SpireSpells.critMark(b)
	SpireTest.eq(SpireSpells.critFlush("1002:1001:7"), "sent", "a crit with no spell picture shows its mark at once")
	SpireTest.eq(SpireSpells.holdMark(a), true, "a spell picture for the marked tile holds the mark back")
	SpireTest.eq(SpireSpells.critFlush("1001:1001:7"), "later", "the held mark goes after the picture")
	SpireTest.eq(SpireSpells.holdMark(a), false, "a mark already stepping back is not held twice")
	SpireTest.eq(SpireSpells.critFlush("1001:1001:7"), "sent", "and then it is sent")
	SpireTest.eq(SpireSpells.critFlush("1001:1001:7"), "none", "once only")
	SpireTest.eq(SpireSpells.CRIT_AFTER_MS >= 400 and SpireSpells.CRIT_AFTER_MS <= 600, true, "the mark follows by about half a second")
	for i = 1, 205 do
		SpireSpells.critMark(Position(1100 + i, 1001, 7))
	end
	SpireTest.eq(SpireSpells.critCount <= 200, true, "the memory of marks stays short")
	SpireSpells.critPending, SpireSpells.critCount = {}, 0
	-- every crit mark in the game goes through the one door
	for _, f in ipairs({ "lib/spirebound/gear.lua", "lib/spirebound/progress.lua", "scripts/spirebound/spells.lua" }) do
		local h = io.open(DATA_DIRECTORY .. "/" .. f, "r") or io.open("data-spirebound/" .. f, "r")
		if h then
			local text = h:read("*a")
			h:close()
			SpireTest.eq(text:find("sendMagicEffect%(CONST_ME_CRITICAL_DAMAGE") == nil, true, f .. " sends no crit mark of its own")
		end
	end
end)
