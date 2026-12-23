-- HL10: Floor 2's mounts (lib/spirebound/mounts.lua, scripts/spirebound/mounts.lua; numbers from tools/gen_mounts.py).
-- Real characters play the rules and The First Saddle in tools/loadtest.py review --only HL10.
local M, D = SpireMounts, SpireMountData

SpireTest.add("mounts: one speed for every mount, about ten levels' worth", function()
	SpireTest.eq(D.SPEED, 10, "riding adds 10 speed (a level is 1 speed in this engine)")
	SpireTest.eq(#D.MOUNTS, 7, "seven mounts: the Fell Pony in three coats and four more")
	for _, m in ipairs(D.MOUNTS) do
		SpireTest.eq(m.speed == nil, true, m.name .. " has no speed of its own")
		SpireTest.eq(type(m.hint) == "string" and #m.hint > 20, true, m.name .. " has a hint on Wyn's board")
	end
	SpireTest.eq(M.bonusFor(0), 10, "no meal: the mount's 10")
	SpireTest.eq(M.bonusFor(4), 6, "a small Trail meal: the larger counts, never both")
	SpireTest.eq(M.bonusFor(22), 0, "a big Trail meal beats the mount: nothing added")
end)

SpireTest.add("mounts: never in a fight, never underground, under a roof or in a boss hall", function()
	SpireTest.eq(M.mayMount(nil, 50000), true, "never fought: may ride")
	SpireTest.eq(M.mayMount(45000, 50000), false, "5 s after a blow: not yet")
	SpireTest.eq(M.lockLeft(45000, 50000), 5, "5 seconds left")
	SpireTest.eq(M.mayMount(40000, 50000), true, "10 s after a blow: on again")
	SpireTest.eq(M.placeReason(7, false, "open"), nil, "open land")
	SpireTest.eq(M.placeReason(7, false, "town"), nil, "town streets")
	SpireTest.eq(M.placeReason(8, false, nil) ~= nil, true, "underground")
	SpireTest.eq(M.placeReason(7, true, "town") ~= nil, true, "indoors (a roof over you)")
	SpireTest.eq(M.placeReason(4, false, "bossroom") ~= nil, true, "a boss hall")
	SpireTest.eq(M.zoneTier(Position(1230, 1025, 4)), "bossroom", "the Axe-Lord's hall is a boss hall")
	SpireTest.eq(M.placeReasonAt(Position(1230, 1025, 4)) ~= nil, true, "so nobody rides in it")
end)

SpireTest.add("mounts: three calm offerings always work, rushing bolts the herd, nothing is left to luck", function()
	local calm = { riding = false, lockLeft = 0, hostileNear = false, dist = 1, bolting = false }
	SpireTest.eq(M.offerResult({ offers = 0 }, calm, 1000), "ok", "the first")
	SpireTest.eq(M.offerResult({ offers = 1, last = 1000 }, calm, 1000 + D.OFFER_RUSH - 1), "rush", "too soon: the herd bolts")
	SpireTest.eq(M.offerResult({ offers = 1, last = 1000 }, calm, 1000 + D.OFFER_GAP), "ok", "a minute later: the second")
	SpireTest.eq(M.offerResult({ offers = 2, last = 1000 }, calm, 1000 + D.OFFER_GAP), "done", "the third: gentled")
	local function with(k, v)
		local c = {}
		for kk, vv in pairs(calm) do
			c[kk] = vv
		end
		c[k] = v
		return c
	end
	SpireTest.eq(M.offerResult({ offers = 0 }, with("riding", true), 1000), "riding", "not from the saddle")
	SpireTest.eq(M.offerResult({ offers = 0 }, with("dist", 5), 1000), "far", "standing by it")
	SpireTest.eq(M.offerResult({ offers = 0 }, with("lockLeft", 3), 1000), "fight", "not straight after a fight")
	SpireTest.eq(M.offerResult({ offers = 0 }, with("hostileNear", true), 1000), "prowler", "no monster near")
	SpireTest.eq(M.offerResult({ offers = 0 }, with("bolting", true), 1000), "bolting", "not while it runs")
	SpireTest.eq(D.OFFERINGS, 3, "three offerings")
	for t = 0, 3 do
		SpireTest.eq(M.weekHerd(t * M.WEEK + 100) == t % 3 + 1, true, "week " .. t .. ": herd " .. (t % 3 + 1))
	end
end)

SpireTest.add("mounts: the Crowned Calf's roll, shared by the party, with a limit on bad luck", function()
	SpireTest.eq(M.calfWinner({ a = 0 }, 0.99), nil, "a missed roll: no calf")
	SpireTest.eq(M.calfWinner({ a = 0 }, D.CALF_CHANCE / 2), "a", "a lucky roll: the calf")
	SpireTest.eq(M.calfWinner({ a = D.CALF_PITY - 1 }, 0.99), "a", "at the limit: the calf whatever the roll")
	SpireTest.eq(M.calfWinner({ a = 2, b = 7, c = 0 }, 0.0), "b", "the party's calf goes to the longest wait")
	SpireTest.eq(M.calfWinner({}, 0.0), nil, "nobody without one: nobody rolls")
end)

SpireTest.add("mounts: the Fell Pony herds and Wyn's three coats", function()
	for herd = 1, 3 do
		local m = M.ponyOfHerd(herd)
		SpireTest.eq(m ~= nil and m.how == "saddle", true, "coat " .. herd .. " comes from The First Saddle")
		SpireTest.eq(M.herdOfName(m.name), herd, m.name .. " is herd " .. herd)
		SpireTest.eq(MonsterType(m.name) ~= nil, true, m.name .. " grazes on the Downs (a monster file)")
		SpireTest.eq(SpireHerds.KINDS[m.name] ~= nil, true, m.name .. " bolts with its herd")
	end
	SpireTest.eq(MonsterType(M.LED_NAME) ~= nil, true, "the haltered pony exists")
	SpireTest.eq(M.herdOfName("Highland Roe"), nil, "a roe is no pony")
end)

SpireTest.add("mounts: the stable keepers' words as the tower stands", function()
	local said
	local h = { say = function(self, t) said = t end }
	local store = {}
	local fake = {
		getId = function() return 999001 end, getAccountId = function() return 999001 end,
		kv = function() return { scoped = function() return { get = function(_, k) return store[k] end,
			set = function(_, k, v) store[k] = v end, remove = function(_, k) store[k] = nil end } end } end,
		addItem = function() end, getItemCount = function() return 0 end,
	}
	M.testOpen = false
	SpireTest.eq(M.wynTalk(nil, h, fake, "stable"), true, "Wyn answers about the stable while it is shut")
	SpireTest.eq(said == M.TEXT.wynShut, true, "shut")
	SpireTest.eq(M.odellLine("stable"), nil, "Odell keeps his waiting lines")
	M.testOpen = true
	M.wynTalk(nil, h, fake, "stable")
	SpireTest.eq(said == M.TEXT.wynOpen, true, "open once Floor 2 is")
	M.wynTalk(nil, h, fake, "first saddle")
	if not M.meadowPos(1, 1) then
		SpireTest.eq(said == M.TEXT.noMeadows, true, "no meadows on this map yet: Wyn does not start a quest nobody can finish")
		WorldPoints.f2_pony_1_1 = Position(2100, 1100, 7) -- (for the rest of this test only)
		M.wynTalk(nil, h, fake, "first saddle")
		WorldPoints.f2_pony_1_1 = nil
	end
	SpireTest.eq(said == M.TEXT.offer, true, "Wyn offers The First Saddle")
	M.wynTalk(nil, h, fake, "yes")
	SpireTest.eq((store.state or {}).stage, "halter", "taken: off to the ropemaker")
	SpireTest.eq(M.odellLine("stable") == M.TEXT.odellOpen, true, "Odell talks about the open stable")
	SpireTest.eq(M.odellLine("mounts") == M.TEXT.odellMounts, true, "and points new players up the tower")
	SpireTest.eq(M.mayBuy(fake, D.OAT_CAKE), false, "no oat cake before riding out")
	store.state = { stage = "done" }
	SpireTest.eq(M.mayBuy(fake, D.OAT_CAKE), true, "oat cake for riders")
	M.testOpen = nil
	M.offered[999001] = nil
	M.gentling[999001] = nil
end)

-- NR15 (2026-12-21): the engine describes a player's summon with hidden health as "hidden" but still adds its master's
-- id; the client reads four bytes too few and drops the rest of that packet (the halter line went with it). The led
-- pony shows its health. A real client hearing the line: tools/loadtest.py review --only NR15.
SpireTest.add("mounts: the led pony never hides its health (the halter line reaches the client)", function()
	local mt = MonsterType(M.LED_NAME)
	SpireTest.eq(mt ~= nil, true, "the led pony's monster type exists")
	SpireTest.eq(mt and mt:isHealthHidden(), false, "its health shows, so the client can read its description")
end)

-- NR15 (2026-12-21): grazing ponies make way (scripts/spirebound/floor2_herds.lua). Real characters boxed in by a herd:
-- tools/loadtest.py review --only NR15.
SpireTest.add("mounts: herd ponies step aside for people, but stay close to whoever is gentling them", function()
	local H = SpireHerds
	local all = function() return true end
	local dirs = H.giveWay({ x = 10, y = 10 }, { x = 10, y = 11 }, all)
	SpireTest.eq(dirs[1], DIRECTION_NORTH, "a pony just north of you steps straight north first")
	for _, d in ipairs(dirs) do
		SpireTest.eq(d ~= DIRECTION_SOUTH and d ~= DIRECTION_EAST and d ~= DIRECTION_WEST, true, "never a step that stays next to you")
	end
	SpireTest.eq(#H.giveWay({ x = 10, y = 10 }, { x = 10, y = 11 }, function() return false end), 0, "nowhere free: it stays")
	SpireTest.eq(H.shouldGiveWay(1, { stage = "lead", herd = 1 }, 5), true, "leading a pony home: every herd makes way")
	SpireTest.eq(H.shouldGiveWay(1, nil, 5), true, "a passer-by: the herd makes way")
	SpireTest.eq(H.shouldGiveWay(1, { stage = "herd", herd = 1 }, 5), false, "gentling this herd with room: it stays close")
	SpireTest.eq(H.shouldGiveWay(2, { stage = "herd", herd = 1 }, 5), true, "another herd makes way")
	SpireTest.eq(H.shouldGiveWay(1, { stage = "herd", herd = 1 }, 2), true, "gentling but hemmed in: it makes way")
end)

-- HL15: the other three beasts (tools/review_hl15.py plays them on real characters)
SpireTest.add("mounts: the yearling, the steer and the hart are gentled calmly, one offering at a time", function()
	local y, s, h = D.WILD.grazer_yearling, D.WILD.hornwater_steer, D.WILD.chime_hart
	SpireTest.eq(y.item, D.SALT, "the yearling wants salt")
	SpireTest.eq(s.item, D.REED, "the steer wants reed")
	SpireTest.eq(h.item, D.SALT, "the hart wants salt")
	local calm = { riding = false, dist = 1, lockLeft = 0, hostileNear = false }
	SpireTest.eq(M.gentleResult(y, {}, calm, 1000), "ok", "a first offering, calmly")
	SpireTest.eq(M.gentleResult(y, { offers = 1, last = 990 }, calm, 1000), "rush", "ten seconds later: too soon")
	SpireTest.eq(M.gentleResult(y, { offers = 1, last = 900 }, calm, 1000), "ok", "a while later: taken")
	SpireTest.eq(M.gentleResult(y, { offers = y.offers - 1, last = 900 }, calm, 1000), "done", "the last offering gentles it")
	SpireTest.eq(M.gentleResult(h, { offers = h.offers - 1, last = 900 }, calm, 1000), "done", "the hart needs fewer")
	SpireTest.eq(M.gentleResult(y, {}, { riding = false, dist = 1, lockLeft = 0, hostileNear = true }, 1000), "prowler",
		"a grown grazer near you: it won't come")
	SpireTest.eq(M.gentleResult(y, {}, { riding = false, dist = 1, lockLeft = 4, hostileNear = false }, 1000), "fight",
		"straight after a fight: not yet")
	SpireTest.eq(M.gentleResult(y, {}, { riding = true, dist = 1, lockLeft = 0, hostileNear = false }, 1000), "riding", "not from the saddle")
	SpireTest.eq(M.gentleResult(y, {}, { riding = false, dist = 5, lockLeft = 0, hostileNear = false }, 1000), "far", "held out from too far")
	SpireTest.eq(M.mayGather(nil, 1000, nil, "salt"), "ok", "never gathered: ok")
	SpireTest.eq(M.mayGather(995, 1000, nil, "salt"), "wait", "just gathered: wait")
	local day = math.floor(100000 / 86400)
	SpireTest.eq(M.mayGather(1, 100000, { day = day, reed = D.GATHER_DAY.reed }, "reed"), "day", "the day's reed is cut")
	SpireTest.eq(M.mayGather(1, 100000, { day = day - 1, reed = D.GATHER_DAY.reed }, "reed"), "ok", "a new day")
	SpireTest.eq(M.wildKeyOf("Chime Hart"), "chime_hart", "the beasts are known by name")
end)

SpireTest.add("mounts: the wild herds wear their mount's look, and so do the haltered and stabled stand-ins (FB3)", function()
	local herds = 0
	for _, m in ipairs(D.MOUNTS) do
		if m.herd then
			herds = herds + 1
			local mt = MonsterType(m.name)
			SpireTest.eq(mt ~= nil, true, m.name .. ": the wild herd's monster exists")
			if mt then
				SpireTest.eq(mt:outfit().lookType, m.look, m.name .. ": the herd wears the mount's look")
			end
		end
	end
	SpireTest.eq(herds, 3, "three herds, one per coat")
	local dun = D.MOUNTS[1]
	SpireTest.eq(dun.look, 2359, "the Dun Fell Pony mount wears our approved look")
	for _, name in ipairs({ "Haltered Fell Pony", "Stabled Beast" }) do
		local mt = MonsterType(name)
		SpireTest.eq(mt ~= nil and mt:outfit().lookType, dun.look, name .. " starts in the Dun's look (its coat is set when it appears)")
	end
end)
