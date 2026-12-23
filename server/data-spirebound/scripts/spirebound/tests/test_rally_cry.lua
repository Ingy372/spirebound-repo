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

SpireTest.add("Rally Cry: every taunt goes through the challenge (Rally Cry, Iron Bastion, the forms' pulse, the banner, the shieldbearer)", function()
	local f = io.open("data-spirebound/scripts/spirebound/spells.lua", "r") or io.open("data/scripts/spirebound/spells.lua", "r")
	local src = f and f:read("*a") or ""
	if f then f:close() end
	SpireTest.eq(src ~= "", true, "spells.lua is read")
	do
		local _, n = src:gsub("SpireSpells%.challenge%(c, ", "")
		SpireTest.eq(n, 4, "the four taunts in spells.lua call the challenge")
		SpireTest.eq(src:find("c:setTarget%(player%)%s+fx%(c:getPosition%(%), row%.effect%)") == nil, true, "no bare setTarget taunt is left")
	end
end)
