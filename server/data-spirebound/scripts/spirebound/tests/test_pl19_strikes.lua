-- PL19 (Jay approved the drawings, 2026-12-26): the Floor 1 class weapons send their own missile and hit look, special
-- ammunition keeps its own, the weapons' numbers are what they were; and the six spells approved with them wear theirs.
local M, F = SpireMissile, SpireFx

SpireTest.add("PL19: each class weapon names its missile and its hit look, base, awakened and ascended alike", function()
	local want = { -- gear id -> ammunition, missile, hit look
		f1_arcanist_wand = { nil, M.HEARTH_SPARKS, F.HEARTH_POP },
		f1_mystic_rod = { nil, M.THORN_SEED, F.SEED_BURST }, -- Jay's yes on 2026-12-27
		f1_ranger_bow = { 3447, M.WARDEN_ARROW, nil },
		f1_ranger_crossbow = { 3446, M.WARDEN_BOLT, F.BOLT_PUNCH },
		f1_ranger_spear = { nil, M.WARDEN_SPEAR, F.SPEAR_DUST },
	}
	local n = 0
	for _, w in ipairs(SpireGearData.weapons) do
		local x = want[w.id]
		if x then
			n = n + 1
			for _, id in ipairs({ w.base, w.ascendedItem }) do -- an awakened weapon stays on its base item
				SpireTest.eq(SpireStrikes.missile(id, x[1]), x[2], w.name .. " (" .. id .. "): missile")
				SpireTest.eq(SpireStrikes.hit(id, x[1]), x[3], w.name .. " (" .. id .. "): hit look")
			end
		end
	end
	SpireTest.eq(n, 5, "the wand, the rod, the bow, the crossbow and the spear")
	SpireTest.eq(SpireStrikes.WEAPONS[28716].late, true, "the rod's burst waits for its seed to land")
	SpireTest.eq(SpireSpells.flightTime(Position(100, 100, 7), Position(104, 100, 7)), 300, "four tiles take the client 0.3 s")
	SpireTest.eq(SpireStrikes.WEAPONS[27457], nil, "and so does the Climber's Wand")
end)

SpireTest.add("PL19: only plain ammunition changes, and only for the Trailwarden Bow and Crossbow", function()
	SpireTest.eq(SpireStrikes.missile(8026, 7365), nil, "an onyx arrow keeps its own missile")
	SpireTest.eq(SpireStrikes.missile(8023, 7363), nil, "a piercing bolt keeps its own missile")
	SpireTest.eq(SpireStrikes.hit(8023, 7363), nil, "and its ordinary hit")
	SpireTest.eq(SpireStrikes.missile(3350, 3447), CONST_ANI_ARROW, "a plain bow still fires the ordinary arrow")
	SpireTest.eq(SpireStrikes.missile(16164, 3447), CONST_ANI_ARROW, "so does the Climber's Bow")
	SpireTest.eq(SpireStrikes.missile(3349, 3446), CONST_ANI_BOLT, "a plain crossbow still fires the ordinary bolt")
	-- the plain arrow is one weapon for every bow: it changes look and back
	SpireTest.eq(SpireStrikes.load(3447, SpireStrikes.missile(8026, 3447)), true, "the Trailwarden Bow's shot changes it")
	SpireTest.eq(SpireStrikes.plain[3447].shoot, M.WARDEN_ARROW, "to the warden arrow")
	SpireTest.eq(SpireStrikes.load(3447, SpireStrikes.missile(8026, 3447)), false, "a second shot has nothing to change")
	SpireTest.eq(SpireStrikes.load(3447, SpireStrikes.missile(3350, 3447)), true, "a plain bow's shot changes it back")
	SpireTest.eq(SpireStrikes.plain[3447].shoot, CONST_ANI_ARROW, "to the ordinary arrow")
	SpireTest.eq(SpireStrikes.load(7365, 109), false, "special ammunition is never touched")
end)

SpireTest.add("PL19: the weapons registered again keep the engine's numbers", function()
	local f = io.open("data/items/items.xml", "r")
	SpireTest.eq(f ~= nil, true, "items.xml can be read")
	local xml = f:read("*a")
	f:close()
	local function entry(id)
		local from = xml:find('<item id="' .. id .. '"', 1, true)
		return xml:sub(from, (xml:find("</item>", from, true)))
	end
	local function value(id, key)
		return entry(id):match('key="' .. key .. '" value="([^"]*)"')
	end
	for _, id in ipairs({ 16115, 12741 }) do
		SpireTest.eq(tonumber(value(id, "mana")), SpireStrikes.WAND.mana, id .. ": mana for a shot")
		SpireTest.eq(tonumber(value(id, "fromDamage")), SpireStrikes.WAND.min, id .. ": least damage")
		SpireTest.eq(tonumber(value(id, "toDamage")), SpireStrikes.WAND.max, id .. ": most damage")
		SpireTest.eq(value(id, "wandType"), "energy", id .. ": its element")
	end
	for _, id in ipairs({ 28716, 12732 }) do
		SpireTest.eq(tonumber(value(id, "mana")), SpireStrikes.ROD.mana, id .. ": mana for a shot")
		SpireTest.eq(tonumber(value(id, "fromDamage")), SpireStrikes.ROD.min, id .. ": least damage")
		SpireTest.eq(tonumber(value(id, "toDamage")), SpireStrikes.ROD.max, id .. ": most damage")
		SpireTest.eq(value(id, "wandType"), "earth", id .. ": its element")
	end
	for _, id in ipairs({ 17110, 21158 }) do
		SpireTest.eq(value(id, "unproperly"), "true", id .. ": thrown below its level at half strength, as before")
		SpireTest.eq(value(id, "breakChance"), nil, id .. ": never breaks")
		SpireTest.eq(value(id, "action"), nil, id .. ": comes back to the hand")
	end
	for id in pairs(SpireStrikes.PLAIN) do
		SpireTest.eq(value(id, "action"), "removecount", id .. ": one is used up a shot")
		SpireTest.eq(value(id, "breakChance"), nil, id .. ": and nothing else")
		SpireTest.eq(ItemType(id):getWeaponType(), WEAPON_AMMO, id .. ": still ammunition")
	end
	-- the untouched twins the wand and the spear were copied from (tools/gen_gear.py)
	for id, twin in pairs({ [16115] = 3074, [12741] = 3074, [28716] = 3066, [12732] = 3066, [17110] = 3347, [21158] = 3347 }) do
		local a, b = ItemType(id), ItemType(twin)
		SpireTest.eq(a:getWeaponType(), b:getWeaponType(), id .. ": the same kind of weapon as " .. twin)
		SpireTest.eq(a:getShootRange(), b:getShootRange(), id .. ": the same reach")
		SpireTest.eq(a:getAttack(), b:getAttack(), id .. ": the same attack")
	end
end)

local function row(name)
	for _, r in ipairs(SpireSpells.list) do
		if r.name == name then
			return r
		end
	end
end

SpireTest.add("Spell looks approved 2026-12-26: Double Nock and Sundering Bolt", function()
	local nock, bolt = row("Double Nock"), row("Sundering Bolt")
	SpireTest.eq(nock.shoot, M.WARDEN_ARROW, "Double Nock shoots the warden arrow")
	SpireTest.eq(nock.effect, F.TWIN_THUNK, "two arrows stand in the target")
	SpireTest.eq(nock.hitOnce, true, "shown once for the pair")
	SpireTest.eq(nock.hits, 2, "still two hits")
	SpireTest.eq(bolt.cast, F.SUNDER_GATHER, "Sundering Bolt gathers on the caster")
	SpireTest.eq(bolt.shoot, M.SUNDER_BOLT, "its jagged bolt flies")
	SpireTest.eq(bolt.effect, F.SUNDER_BREAK, "and the glass breaks round the target")
	SpireTest.eq(bolt.hits, nil, "one hit, so one bolt a cast")
end)

SpireTest.add("Spell looks approved 2026-12-26: the Mystic's four", function()
	local bloom, rejuv, winter, root = row("Bloomburst"), row("Rejuvenate"), row("Winter's Breath"), row("Worldroot")
	SpireTest.eq(bloom.effect, F.GREEN_BLOOM, "Bloomburst: green flowers at the friend's feet")
	SpireTest.eq(table.concat(bloom.burstEffects, ","), table.concat({ F.RED_BURST_A, F.RED_BURST_B, F.RED_BURST_C }, ","), "red flowers round them")
	SpireTest.eq(bloom.burstDelay, 400, "the hit lands as they burst")
	SpireTest.eq(rejuv.effect, F.LEAFWINGS, "Rejuvenate: leaf-winged moths")
	SpireTest.eq(root.cast, nil, "Worldroot: nothing on the caster")
	SpireTest.eq(root.effect, F.ROOT_CLASP, "roots at the feet of each person healed")
	SpireTest.eq(winter.cast, nil, "Winter's Breath: no look of its own on the caster")
	SpireTest.eq(winter.effect, nil, "nor on each tile")
	SpireTest.eq(#winter.show, 9, "one storm in nine pieces")
	for i, s in ipairs(winter.show) do
		local r, q = math.floor((i - 1) / 3), (i - 1) % 3
		SpireTest.eq(s.fx, F["WINTER_STORM_" .. r .. q], "piece " .. i)
		SpireTest.eq(s.at .. ":" .. s.tiles[1][1] .. "," .. s.tiles[1][2], "caster:" .. (q * 2 - 2) .. "," .. (r * 2 - 2), "piece " .. i .. " stands two tiles apart from the next")
	end
end)
