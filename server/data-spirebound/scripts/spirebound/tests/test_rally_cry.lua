-- Rally Cry, the Vanguard's challenge (Jay, 2026-12-22: "the challenge spell would probably be the much better option").
-- Rule checks; the real casts with two players beside each Floor 1 and 2 boss are tools/ai4_review.py --only TAUNT.
local function row(name)
	for _, r in ipairs(SpireSpells.list) do
		if r.name == name then
			return r
		end
	end
end

SpireTest.add("Rally Cry: the hold outlasts the cooldown, so a Vanguard casting on cooldown keeps a monster on him", function()
	local r = row("Rally Cry")
	SpireTest.eq(r ~= nil and r.kind, "taunt", "Rally Cry is a taunt")
	SpireTest.eq(r.hold, SpireSpells.TAUNT_HOLD, "its hold is the challenge's hold")
	SpireTest.eq(r.hold >= r.cd + 2, true, "hold " .. tostring(r.hold) .. " s against a cooldown of " .. tostring(r.cd) .. " s")
end)

SpireTest.add("Rally Cry: only wild monsters are challenged, never a summon, a companion or a player", function()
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

SpireTest.add("Rally Cry: every taunt goes through the challenge (Rally Cry, Iron Bastion, the forms' pulse, the shieldbearer)", function()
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
		local rc = row("Rally Cry")
		SpireTest.eq(rc.effect, CONST_ME_MAGIC_RED, "Rally Cry shows Tibia's own challenge look")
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
