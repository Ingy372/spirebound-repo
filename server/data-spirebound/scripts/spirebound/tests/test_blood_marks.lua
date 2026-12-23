-- FB9: Blood Marks on Contested ground (scripts/spirebound/blood_marks.lua)
local B = SpireBloodMarks

local function f(guid, level, extra)
	local t = { guid = guid, level = level, guild = 0, party = 0, ip = 100 + guid }
	for k, v in pairs(extra or {}) do t[k] = v end
	return t
end

SpireTest.add("blood marks: a kill on Contested or Deadzone ground earns a mark, anywhere else none", function()
	local now = 100000
	SpireTest.eq((B.earns(f(1, 50), f(2, 45), "contested", now, nil, {})), true, "Contested")
	SpireTest.eq((B.earns(f(1, 50), f(2, 45), "deadzone", now, nil, {})), true, "Deadzone keeps Contested rules")
	SpireTest.eq((B.earns(f(1, 50), f(2, 45), "open", now, nil, {})), false, "Open ground")
	SpireTest.eq((B.earns(f(1, 50), f(2, 45), "guarded", now, nil, {})), false, "Guarded ground")
end)

SpireTest.add("blood marks: friends cannot farm marks off each other", function()
	local now = 100000
	SpireTest.eq((B.earns(f(1, 50, { guild = 7 }), f(2, 45, { guild = 7 }), "contested", now, nil, {})), false, "guildmates")
	SpireTest.eq((B.earns(f(1, 50, { party = 9 }), f(2, 45, { party = 9 }), "contested", now, nil, {})), false, "party members")
	SpireTest.eq((B.earns(f(1, 50), f(2, 45), "contested", now, nil, { [1] = true })), false, "partied together today")
	SpireTest.eq((B.earns(f(1, 50, { ip = 5 }), f(2, 45, { ip = 5 }), "contested", now, nil, {})), false, "the same connection")
	SpireTest.eq((B.earns(f(1, 80), f(2, 49), "contested", now, nil, {})), false, "more than 30 levels below")
	SpireTest.eq((B.earns(f(1, 80), f(2, 50), "contested", now, nil, {})), true, "30 levels below is still fair")
	SpireTest.eq((B.earns(f(1, 50), f(2, 45), "contested", now, now - 600, {})), false, "the same victim within 30 minutes")
	SpireTest.eq((B.earns(f(1, 50), f(2, 45), "contested", now, now - 1801, {})), true, "after 30 minutes again")
	local ok, why = B.earns(f(1, 50, { guild = 7 }), f(2, 45, { guild = 7 }), "contested", now, nil, {})
	SpireTest.eq(ok == false and why, "a guildmate", "and the fighter is told why")
end)

SpireTest.add("blood marks: Cass's wares are found by their word, and Contested kills paint no skull", function()
	SpireTest.eq(B.ware("buy health").item, 236, "strong health potions")
	SpireTest.eq(B.ware("mana").item, 237, "strong mana potions")
	SpireTest.eq(B.ware("Blooded").title, "Blooded", "a title")
	SpireTest.eq(B.ware("a sword"), nil, "nothing else")
	SpireTest.eq(SpirePvP.unjustWeight(50, 45, "contested", false), 0, "no unjust kill on Contested ground")
	SpireTest.eq(B.wareList():find("{blooded}: the title Blooded for 5", 1, true) ~= nil, true, "the list names the price")
end)

SpireTest.add("blood marks: the victim drops more, but never what is bound to them", function()
	local b = Game.createItem(2853, 1, WorldPoints.temple_hearthgate)
	local plain = Game.createItem(2920, 1)
	b:addItemEx(plain)
	local named = Game.createItem(2920, 1)
	named:setAttribute(ITEM_ATTRIBUTE_NAME, "keepsake torch")
	b:addItemEx(named)
	SpireTest.eq(B.bound(plain), false, "a plain torch may fall")
	SpireTest.eq(B.bound(named), true, "a named keepsake stays")
	local gear = SpireGear.make(b, "f1_ranger_bow")
	SpireTest.eq(B.bound(gear), true, "Spirebound gear stays")
	b:remove()
end)
