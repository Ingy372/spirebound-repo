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
