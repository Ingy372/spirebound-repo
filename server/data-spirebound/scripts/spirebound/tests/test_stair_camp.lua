-- FU3: the Stair Camp from empty to full and paid out on opening day, through Quartermaster Reyne's talk, with the
-- daily and account caps, an over-contribution, scouting from walked labyrinth sectors, the milestones, the benefits
-- and the titles (lib/spirebound/stair_camp.lua).
local C, D = SpireCamp, SpireCampData

local function standIn(name, account, level)
	local items, kvs, msgs = {}, {}, {}
	local p = { items = items, msgs = msgs }
	local function scoped(scope)
		kvs[scope] = kvs[scope] or {}
		local s = kvs[scope]
		return { get = function(_, k) return s[k] end, set = function(_, k, v) s[k] = v end, remove = function(_, k) s[k] = nil end }
	end
	function p:getId() return 980000 + account end
	function p:getName() return name end
	function p:getLevel() return level or 20 end
	function p:getAccountId() return account end
	function p:kv() return { scoped = function(_, scope) return scoped(scope) end } end
	function p:getItemCount(id) return items[id] or 0 end
	function p:removeItem(id, n)
		if (items[id] or 0) < n then return false end
		items[id] = items[id] - n
		return true
	end
	function p:addItem(id, n) items[id] = (items[id] or 0) + (n or 1) return true end
	function p:sendTextMessage(_, text) table.insert(msgs, text) end
	local st = {}
	function p:getStorageValue(k) return st[k] or -1 end
	function p:setStorageValue(k, v) st[k] = v end
	return p
end

local function talker()
	local h = {}
	function h:say(text) self.said = text end
	return h
end

local HAM, ROUGH, FLAWLESS, HP, MP = 3582, 16124, 16120, 266, 268
local ACC0 = 970000 + math.random(1000, 8999) * 10 -- accounts no real player has, fresh each test boot

-- FT1 (2026-12-21): the account cap is kept in the database per account and day (C.KV_ACC, "<account>|<day>"), and
-- the test copies on Jay's PC keep their database from one boot to the next. A boot whose random accounts met an
-- earlier boot's on the same day found the account already full, and Reyne took no ham ("expected 40, got 100").
-- So the test clears its accounts' days before it starts and again when it ends.
local function clearAccounts(now)
	local store = kv.scoped(C.KV_ACC)
	for acc = ACC0, ACC0 + 99 do
		for day = 0, 3 do
			store:remove(tostring(acc) .. "|" .. C.day(now + day * 86400))
		end
	end
end

SpireTest.add("FU3 Stair Camp: empty to full through the quartermaster, caps hold, opening day pays out", function()
	local now = os.time()
	local names = {}
	local function who(name, acc, lvl)
		table.insert(names, name)
		return standIn(name, acc, lvl)
	end
	local beaconsBefore = SpireBeacons.get(1)
	C.reset()
	C.testRec = {} -- the Axe-Lord stands
	-- what an earlier boot of the same day leaves behind: this account already full for today
	kv.scoped(C.KV_ACC):set(tostring(ACC0 + 1) .. "|" .. C.day(now), D.accountCap)
	clearAccounts(now)
	local h = talker()
	local ok, err = pcall(function()
		-- a character's cap: 60 ham is 120 points, the rest stays in the bag
		local a = who("Camp Test Alda", ACC0 + 1)
		a:addItem(HAM, 100)
		C.talk(nil, h, a, "I have supplies", now)
		SpireTest.eq(a:getItemCount(HAM), 40, "60 ham taken for 120 points")
		SpireTest.eq(C.state().total, D.dailyCap, "the bar moved by the daily cap")
		C.talk(nil, h, a, "more supplies", now)
		SpireTest.eq(h.said, C.SAY.cap, "over the cap: refused")
		SpireTest.eq(a:getItemCount(HAM), 40, "an over-contribution takes nothing")
		-- the account's cap: a second character on the same account only has 60 points of room
		local b = who("Camp Test Brin", ACC0 + 1)
		b:addItem(FLAWLESS, 3)
		b:addItem(ROUGH, 10)
		C.talk(nil, h, b, "shards for the forge", now)
		SpireTest.eq(b:getItemCount(FLAWLESS), 2, "one flawless shard (40) fits the account's room")
		SpireTest.eq(b:getItemCount(ROUGH), 6, "and four rough shards (20)")
		SpireTest.eq(C.room(b, now), 0, "the account is full for today")
		C.talk(nil, h, b, "shards", now)
		SpireTest.eq(h.said, C.SAY.cap, "the account cap refuses more")
		-- too low a level
		local c = who("Camp Test Cub", ACC0 + 2, 5)
		c:addItem(HAM, 10)
		C.talk(nil, h, c, "supplies", now)
		SpireTest.eq(h.said, C.SAY.level, "level 5 is turned away")
		SpireTest.eq(c:getItemCount(HAM), 10, "and keeps its ham")
		-- scouting: sectors really walked, reported once
		local d = who("Camp Test Dara", ACC0 + 3)
		local box = C.labBox()
		SpireTest.eq(box ~= nil, true, "the labyrinth's box is known")
		SpireTest.eq(C.sectorOf(WorldPoints.lab1_up, box) ~= nil and C.sectorOf(WorldPoints.lab2_down, box) ~= nil, true, "the labyrinth's teleports lie inside it")
		SpireTest.eq(C.sectorOf(WorldPoints.temple_hearthgate, box), nil, "the temple is not in the labyrinth")
		local walked = 0
		for z = 5, 7 do
			for i = 0, 1 do
				if C.noteStep(d, Position(box.x + 2 + i * 20, box.y + 2, z), now) then walked = walked + 1 end
			end
		end
		SpireTest.eq(walked, 6, "six sectors walked on three levels")
		SpireTest.eq(C.noteStep(d, Position(box.x + 3, box.y + 3, 7), now), nil, "the same sector twice counts once")
		C.talk(nil, h, d, "scouting report", now)
		SpireTest.eq(C.state().contributors["Camp Test Dara"], 6 * D.sectorPoints, "a report pays three points a sector")
		C.talk(nil, h, d, "report", now)
		SpireTest.eq(h.said, C.SAY.noreport, "the same sectors cannot be reported twice")
		-- one climber over four days: the cap resets each day, and the total earns the top keepsake
		local e = who("Camp Test Enno", ACC0 + 4)
		for day = 0, 3 do
			e:addItem(FLAWLESS, 3)
			C.talk(nil, h, e, "shards", now + day * 86400)
		end
		SpireTest.eq(C.state().contributors["Camp Test Enno"], 4 * D.dailyCap, "120 points on each of four days")
		-- the rest of the server fills the bar; the milestones are reached on the way
		local n = 0
		while C.state().total < C.target() and n < 40 do
			n = n + 1
			local f = who("Camp Test Filler " .. n, ACC0 + 10 + n)
			f:addItem(HP, 30)
			f:addItem(MP, 30)
			C.talk(nil, h, f, "supplies", now)
		end
		local s = C.state()
		SpireTest.eq(s.total >= C.target(), true, "the bar is full (" .. s.total .. " of " .. C.target() .. ")")
		for _, m in ipairs(D.milestones) do
			SpireTest.eq(s.reached[m.key] ~= nil, true, "milestone " .. m.name .. " reached")
		end
		C.talk(nil, h, a, "how is the camp?", now)
		SpireTest.eq(h.said:find("Stair Camp [", 1, true) ~= nil, true, "the quartermaster shows the bar")
		SpireTest.eq(C.benefitActive("charted", now), false, "nothing switches on before opening day")
		-- opening day: the Axe-Lord falls
		C.testRec = { fieldBossDeadAt = now - 10, bossDeadAt = now }
		SpireTest.eq(C.isOpen(), false, "the camp closes with the Axe-Lord's first kill")
		local on, titles = C.openingDay(now)
		SpireTest.eq(#on, 3, "all three benefits switch on")
		SpireTest.eq(C.openingDay(now), nil, "it pays out once")
		SpireTest.eq(C.xpFactor(1, now + 3600), D.chartedXp, "Charted: more experience on Floor 1")
		SpireTest.eq(C.xpFactor(2, now + 3600), 1, "only on Floor 1")
		SpireTest.eq(C.xpFactor(1, now + 49 * 3600), 1, "for 48 hours")
		SpireTest.eq(SpireBeacons.litCount(SpireBeacons.get(1), now + 60) >= D.forgedBowls, true, "Forged: two Beacon bowls burn")
		C.talk(nil, h, c, "ration", now + 60)
		SpireTest.eq(h.said, C.SAY.level, "no ration under level 8")
		C.talk(nil, h, d, "ration please", now + 60)
		SpireTest.eq(h.said, C.SAY.ration, "Stocked: a ration")
		SpireTest.eq(d:getItemCount(HP) == 10 and d:getItemCount(MP) == 10, true, "ten health and ten mana potions")
		C.talk(nil, h, d, "ration", now + 60)
		SpireTest.eq(h.said, C.SAY.rationTaken, "one ration each")
		C.talk(nil, h, a, "supplies", now + 86400)
		SpireTest.eq(h.said, C.SAY.closed, "no more hand-ins once it has paid out")
		local pend = kv.scoped("spirebound-boss-pending")
		local function got(name)
			local l = pend:get(name)
			return type(l) == "table" and l[#l] or nil
		end
		SpireTest.eq(got("Camp Test Enno"), "Stair Camp Mainstay", "480 points: Mainstay")
		SpireTest.eq(got("Camp Test Alda"), "Stair Camp Hand", "120 points: Hand")
		SpireTest.eq(got("Camp Test Cub"), nil, "nothing given, no title")
		SpireTest.eq(titles >= 3, true, "titles paid to the contributors")
		-- the Journal shows the camp
		local _, lines = SpireJournal.quests(standIn("Camp Test Reader", ACC0 + 99))
		local shown = false
		for _, l in ipairs(lines) do
			if l:find("Stair Camp", 1, true) then shown = true end
		end
		SpireTest.eq(shown, true, "the Journal's quests tab shows the Stair Camp")
	end)
	-- clean up the test's traces in the test database
	for _, name in ipairs(names) do
		kv.scoped("spirebound-boss-pending"):remove(name)
	end
	SpireBeacons.put(1, beaconsBefore)
	C.reset()
	C.testRec = nil
	clearAccounts(now)
	if not ok then
		error(err, 0)
	end
	SpireTest.eq(kv.scoped(C.KV_ACC):get(tostring(ACC0 + 1) .. "|" .. C.day(now)), nil, "no account points left for the next boot")
end)

SpireTest.add("FU3 Stair Camp: a floor cleared before anyone helped pays out silently", function()
	C.reset()
	C.testRec = { bossDeadAt = os.time() }
	local on = C.openingDay()
	SpireTest.eq(#on, 0, "no benefits without contributions")
	SpireTest.eq(C.state().paidAt ~= nil, true, "but it is marked paid")
	C.reset()
	C.testRec = nil
end)
