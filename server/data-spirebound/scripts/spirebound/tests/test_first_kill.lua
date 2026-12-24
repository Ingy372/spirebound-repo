-- FB8: the first-kill rewards (scripts/spirebound/first_kill.lua)
local F = SpireFirstKill

local function wallet(counts, gold, lastBlows)
	local w = { counts = counts, gold = gold, taken = {}, paid = 0, blows = lastBlows or {}, used = {} }
	function w.count(id) return w.counts[id] or 0 end
	function w.remove(id, n) w.counts[id] = (w.counts[id] or 0) - n; w.taken[id] = (w.taken[id] or 0) + n; return true end
	function w.money() return w.gold end
	function w.pay(n) w.gold = w.gold - n; w.paid = w.paid + n; return true end
	function w.lastBlow(floor) return w.blows[floor] or 0 end
	function w.useLastBlow(floor) w.blows[floor] = (w.blows[floor] or 0) - 1; w.used[floor] = (w.used[floor] or 0) + 1; return true end
	return w
end
local T1 = SpireGearData.tokens[1]

SpireTest.add("first kill: no boss glow is given any more (Jay said no once he saw it, Q169, FB20)", function()
	F.grant(9, { "Nobody Online Here" }, nil)
	SpireTest.eq(kv.scoped("spirebound-lastblow-pending"):get("Nobody Online Here:glow"), nil, "nothing waits for an absent fighter")
	SpireTest.eq(F.trace.credit[1], "Nobody Online Here", "the credit list is still kept")
	SpireTest.eq(F.applyGlow == nil and F.hasGlow == nil and F.GLOW == nil, true, "the glow's code is gone")
	local f = io.open("data-spirebound/scripts/spirebound/first_kill.lua", "r")
	local src = f and f:read("*a") or ""
	if f then f:close() end
	SpireTest.eq(src:find("setShader", 1, true), nil, "the first kill marks no item with a shader")
	F.trace = nil
	kv.scoped("spirebound-firstfall-pending"):remove("Nobody Online Here:9")
end)

SpireTest.add("first kill: the Last Blow Shard pays all the shards of one tier-up of its floor, the gold still paid", function()
	local b = Game.createItem(2853, 1, WorldPoints.temple_hearthgate)
	local item = SpireGear.make(b, "f1_ranger_bow")
	local w = wallet({}, 10000, { [1] = 1 })
	local ok, text = SpireGear.upgradeWith(item, w)
	SpireTest.eq(ok, true, "tier 0 -> 1 with no Hearth Shards, only the Last Blow Shard")
	SpireTest.eq(SpireGear.state(item).tier, 1, "now tier 1")
	SpireTest.eq(w.used[1], 1, "the shard is used up")
	SpireTest.eq(w.taken[T1.rough], nil, "no Hearth Shards taken")
	SpireTest.eq(w.paid > 0, true, "the gold is paid")
	SpireTest.eq(tostring(text):find("Last Blow Shard", 1, true) ~= nil, true, "the smith says so")
	-- with enough Hearth Shards the Hearth Shards are used and the Last Blow Shard kept
	local w2 = wallet({ [SpireGearData.tokens[1].rough] = 3 }, 10000, { [1] = 1 })
	local item2 = SpireGear.make(b, "f1_ranger_bow")
	SpireTest.eq((SpireGear.upgradeWith(item2, w2)), true, "upgraded")
	SpireTest.eq(w2.used[1], nil, "the Last Blow Shard is kept when the shards are there")
	-- a Floor 2 shard does nothing for Floor 1 gear
	local item3 = SpireGear.make(b, "f1_ranger_bow")
	SpireTest.eq((SpireGear.upgradeWith(item3, wallet({}, 10000, { [2] = 1 }))), false, "another floor's shard does not fit")
	b:remove()
end)

SpireTest.add("first kill: a Last Blow Shard can stay only in its owner's keeping", function()
	SpireTest.eq(F.moveAllowed(Position(100, 100, 7), nil, nil), false, "not onto the ground")
	SpireTest.eq(F.shardText(2, "Ana"):find("Bound to Ana", 1, true) ~= nil, true, "it names its owner")
	SpireTest.eq(F.shardText(2, "Ana"):find("Floor 2", 1, true) ~= nil, true, "and its floor")
end)

SpireTest.add("first kill: both floor bosses' first kills give the rewards", function()
	local f1 = io.open("data-spirebound/scripts/spirebound/bosses_floor1.lua", "r")
	local f2 = io.open("data-spirebound/scripts/spirebound/bosses_floor2.lua", "r")
	SpireTest.eq(f1 ~= nil and f2 ~= nil, true, "the boss scripts are there")
	local t1, t2 = f1:read("*a"), f2:read("*a")
	f1:close()
	f2:close()
	SpireTest.eq(t1:find("SpireFirstKill.grant(FLOOR, credit, lastHit)", 1, true) ~= nil, true, "the Axe-Lord")
	SpireTest.eq(t2:find("SpireFirstKill.grant(n, credit, lastHit)", 1, true) ~= nil, true, "the Crowned Aurochs")
end)

SpireTest.add("first fall trophy: every credited fighter gets one, an absent one at login, never two (Q191)", function()
	local P, G = kv.scoped("spirebound-firstfall-pending"), kv.scoped("spirebound-firstfall-given")
	F.grant(9, { "Nobody Online Here", "Nor Here Either" }, nil)
	SpireTest.eq(F.trace.trophies["Nobody Online Here"], "pending", "an absent fighter's waits for the login")
	SpireTest.eq(F.trace.trophies["Nor Here Either"], "pending", "every credited name gets one")
	SpireTest.eq(F.trophyPending("Nobody Online Here", 9), true, "it is saved")
	G:set("Nobody Online Here:9", os.time())
	SpireTest.eq(F.giveTrophy("Nobody Online Here", 9, {}, os.time()), "had", "one per character and floor")
	for _, n in ipairs({ "Nobody Online Here", "Nor Here Either" }) do
		P:remove(n .. ":9")
		G:remove(n .. ":9")
	end
	F.trace = nil
end)

SpireTest.add("first fall trophy: the engraving names the boss, the date, the fighters and its owner", function()
	local when = os.time({ year = 2026, month = 12, day = 23, hour = 12 })
	local three = F.trophyText(1, { "Ana", "Bo", "Cyr" }, "Ana", when)
	SpireTest.eq(three, "The Axe-Lord of the Stair, felled at its first fall on 23 Dec 2026 by Ana, Bo and Cyr. This one is Ana's.", "three names")
	local twelve = {}
	for i = 1, 12 do twelve[i] = "N" .. i end
	local t12 = F.trophyText(2, twelve, "N12", when)
	SpireTest.eq(t12:find("N1, N2, N3, N4, N5, N6, N7, N8 and 4 others", 1, true) ~= nil, true, "eight names, then the rest counted")
	SpireTest.eq(t12:find("The Crowned Aurochs", 1, true) == 1, true, "the Floor 2 boss")
	SpireTest.eq(t12:find("This one is N12's.", 1, true) ~= nil, true, "the owner, even past the eight")
	local nine = {}
	for i = 1, 9 do nine[i] = "M" .. i end
	SpireTest.eq(F.trophyText(1, nine, "M1", when):find("and 1 other.", 1, true) ~= nil, true, "one other, not others")
	SpireTest.eq(F.trophyName(2), "First Fall Trophy (Floor 2)", "its name")
	SpireTest.eq(F.trophyText(5, { "Ana" }, "Ana", when):find("The Floor 5 boss, felled", 1, true) == 1, true, "a later floor's boss")
end)

SpireTest.add("first fall trophy: it stays in its owner's things or stands in a house they may use", function()
	SpireTest.eq(F.trophyMayGo(7, { kind = "player", guid = 7 }), true, "its owner's bags")
	SpireTest.eq(F.trophyMayGo(7, { kind = "player", guid = 8 }), false, "not another player's")
	SpireTest.eq(F.trophyMayGo(7, { kind = "container" }), true, "a depot, an inbox, a chest")
	SpireTest.eq(F.trophyMayGo(7, { kind = "house", mayUse = true }), true, "a house the mover may use")
	SpireTest.eq(F.trophyMayGo(7, { kind = "house", mayUse = false }), false, "not a stranger's house")
	SpireTest.eq(F.trophyMayGo(7, { kind = "ground" }), false, "not the street")
	local plain = Game.createItem(F.TROPHY, 1)
	SpireTest.eq(F.isTrophy(plain), false, "the plain Tibia trophy is not bound")
	plain:setCustomAttribute(F.T_FLOOR, 1)
	SpireTest.eq(F.isTrophy(plain), true, "one made for a first fall is")
	plain:remove()
end)

SpireTest.add("first fall trophy: first falls from before it existed queue one for every credited fighter", function()
	local P, G = kv.scoped("spirebound-firstfall-pending"), kv.scoped("spirebound-firstfall-given")
	local real = Floors.get
	Floors.get = function(n)
		if n == 9 then return { bossDeadAt = 1000, credit = { "Old Clear One", "Old Clear Two" } } end
		return {}
	end
	G:set("Old Clear Two:9", 5)
	local ok, err = pcall(function()
		SpireTest.eq(F.backfillTrophies(), 1, "only the one who has none")
		SpireTest.eq(F.trophyPending("Old Clear One", 9), true, "queued for the login")
		SpireTest.eq(F.trophyPending("Old Clear Two", 9), false, "nothing for the one who has it")
		SpireTest.eq(F.backfillTrophies(), 0, "a second boot queues nothing more")
	end)
	Floors.get = real
	for _, n in ipairs({ "Old Clear One", "Old Clear Two" }) do
		P:remove(n .. ":9")
		G:remove(n .. ":9")
	end
	if not ok then error(err) end
end)

SpireTest.add("first fall trophy: each floor its own item, and a Floor 2 trophy on the old item moves to its own (old copies)", function()
	local F = SpireFirstKill
	SpireTest.eq(F.trophyItem(1), 9212, "Floor 1: the Axe-Lord's trophy")
	SpireTest.eq(F.trophyItem(2), 9213, "Floor 2: the Aurochs' trophy")
	local bag = Game.createItem(2854, 1) -- (in a bag, as a real one is: the engine moves only an item that sits somewhere)
	local old = bag:addItem(9212, 1)
	old:setCustomAttribute(F.T_FLOOR, 2)
	old:setCustomAttribute(F.T_OWNER, 12345)
	old:setAttribute(ITEM_ATTRIBUTE_NAME, F.trophyName(2))
	SpireTest.eq(F.isTrophy(old), true, "still a trophy on the old item")
	SpireTest.eq(SpireOldCopies.fix(old), true, "moved")
	old = bag:getItem(0)
	SpireTest.eq(old:getId(), 9213, "now on Floor 2's item")
	SpireTest.eq(tonumber(old:getCustomAttribute(F.T_FLOOR)), 2, "keeps its floor")
	SpireTest.eq(tonumber(old:getCustomAttribute(F.T_OWNER)), 12345, "keeps its owner")
	SpireTest.eq(old:getName(), F.trophyName(2), "keeps its name")
	SpireTest.eq(F.isTrophy(old), true, "a trophy on its new item")
	SpireTest.eq(SpireOldCopies.fix(old), false, "only once")
	bag:remove()
end)
