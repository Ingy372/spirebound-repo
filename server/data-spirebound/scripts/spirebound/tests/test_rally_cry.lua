-- Challenge (exeta res), the Vanguard's challenge (Jay, 2026-12-22: "the challenge spell would probably be the much better
-- option"; 2026-12-24: "it should be a totally different spell. let rally cry be a buff and either exeta res ...").
-- Rule checks; the real casts with two players beside each Floor 1 and 2 boss are tools/ai4_review.py --only TAUNT.
local function row(name)
	for _, r in ipairs(SpireSpells.list) do
		if r.name == name then
			return r
		end
	end
end

SpireTest.add("Challenge: Tibia's own numbers, and the hold outlasts the cooldown", function()
	local r = row("Challenge")
	SpireTest.eq(r ~= nil and r.kind, "taunt", "Challenge is a taunt")
	SpireTest.eq(r.words, "exeta res", "its words are Tibia's (Jay's decision)")
	SpireTest.eq(SpireSpells.levelFor(r, 4), 20, "level 20, as Tibia's")
	SpireTest.eq(r.mana, 30, "30 mana")
	SpireTest.eq(r.cd, 2, "every 2 s")
	SpireTest.eq(r.radius, 1, "the 3x3 around the caster")
	local rc = row("Rally Cry")
	SpireTest.eq(rc.kind, "party_haste", "Rally Cry is a party buff and challenges nothing")
	SpireTest.eq(SpireSpells.levelFor(rc, 4), 15, "Rally Cry is still learned at 15")
	local n = 0
	for _, s in ipairs(SpireSpells.list) do
		if s.kind == "taunt" then n = n + 1 end
	end
	SpireTest.eq(n, 1, "Challenge is the only taunt in the spell list")
	SpireTest.eq(r.hold, SpireSpells.TAUNT_HOLD, "its hold is the challenge's hold")
	SpireTest.eq(r.hold >= r.cd + 2, true, "hold " .. tostring(r.hold) .. " s against a cooldown of " .. tostring(r.cd) .. " s")
end)

SpireTest.add("Challenge: only wild monsters are challenged, never a summon, a companion or a player", function()
	SpireTest.eq(SpireSpells.challenge(nil, nil), false, "nothing to challenge")
	local spot = WorldPoints.camp_wolf_copse
	local a = Game.createMonster("Bristle Boar", Position(spot.x, spot.y, spot.z), true, true)
	local b = Game.createMonster("Bristle Boar", Position(spot.x + 2, spot.y, spot.z), true, true)
	SpireTest.eq(a ~= nil and b ~= nil, true, "two boars for the check")
	if a and b then
		b:setMaster(a)
		SpireTest.eq(SpireSpells.challenge(b, a), false, "a summon is never challenged")
		SpireTest.eq(SpireSpells.challenge(a, a), false, "a monster is never made to challenge itself")
	end
	if a then
		local seen = false
		for _, c in ipairs(SpireSpells.around(a:getPosition(), 3)) do
			seen = seen or c == a
		end
		SpireTest.eq(seen, true, "a monster that has just appeared is found by the tile scan")
	end
	if b then b:remove() end
	if a then a:remove() end
end)

SpireTest.add("Challenge: every taunt goes through the challenge (Challenge, Iron Bastion, the forms' pulse, the shieldbearer)", function()
	local f = io.open("data-spirebound/scripts/spirebound/spells.lua", "r") or io.open("data/scripts/spirebound/spells.lua", "r")
	local src = f and f:read("*a") or ""
	if f then f:close() end
	SpireTest.eq(src ~= "", true, "spells.lua is read")
	do
		local _, n = src:gsub("SpireSpells%.challenge%(c, ", "")
		SpireTest.eq(n, 3, "the three taunts in spells.lua call the challenge")
		-- Jay, 2026-12-23: "it should not be a combined effect": the banner is a buff and calls no monster
		local a = src:find("KINDS%.banner = function")
		local b = a and src:find("\nend\r?\n", a) -- the file may have either kind of line ending
		SpireTest.eq(a ~= nil and b ~= nil and src:sub(a, b):find("challenge") == nil, true, "the banner challenges nothing")
		local rc = row("Challenge")
		SpireTest.eq(rc.effect, CONST_ME_MAGIC_RED, "Challenge shows Tibia's own challenge look")
		SpireTest.eq(rc.cast, nil, "and no other look on the caster")
		SpireTest.eq(src:find("c:setTarget%(player%)%s+fx%(c:getPosition%(%), row%.effect%)") == nil, true, "no bare setTarget taunt is left")
	end
end)

-- 2026-12-23: the engine's "who is near" list missed just-made monsters and named some outside the radius, so every
-- spell, heal and aura reads the tiles through SpireSpells.around (docs/reviews/spell-targets-2026-12-23.md)
SpireTest.add("Spell targets: spells, the Pathfinder aura and companions find creatures by reading the tiles", function()
	for _, path in ipairs({ "scripts/spirebound/spells.lua", "scripts/spirebound/progression.lua", "scripts/spirebound/companions.lua" }) do
		local f = io.open("data-spirebound/" .. path, "r") or io.open("data/" .. path, "r")
		local src = f and f:read("*a") or ""
		if f then f:close() end
		SpireTest.eq(src ~= "", true, path .. " is read")
		SpireTest.eq(src:find("Game%.getSpectators") == nil, true, path .. " has no getSpectators lookup left")
	end
	local p = Position(100, 100, 7)
	SpireTest.eq(type(SpireSpells.around(p, 2, 1, true)), "table", "the finder takes a width, a height and players-only")
end)
