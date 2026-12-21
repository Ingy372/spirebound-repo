-- Floor 1's evening loop (scripts/spirebound/evening.lua): the bestiary page, the trophy shelf, the Tonight page,
-- the Chronicle's Floor 1 chapters and the Floor 1 Cartographer title.
local B = SpireBestiary
local D = SpireDuskData

local function fakePlayer(tag, level, pos)
	local store = { scoped = function(_, name) return kv.scoped("spiretest-evening-" .. tag .. "-" .. name) end }
	local storage = {}
	local p = { msgs = {} }
	function p:getGuid() return 970900 end
	function p:getId() return 970900 end
	function p:getName() return "Evening Tester" end
	function p:getLevel() return level or 33 end
	function p:getParty() return nil end
	function p:getPosition() return pos or WorldPoints.temple_hearthgate end
	function p:kv() return store end
	function p:sendTextMessage(_, m) table.insert(self.msgs, m) end
	function p:getStorageValue(k) return storage[k] or -1 end
	function p:setStorageValue(k, v) storage[k] = v end
	return p
end

local function wipe(p)
	for _, name in ipairs({ B.KV, "spirebound-titles", "spirebound-auras", "spirebound-tasks", "spirebound-chests", SpireDusk.KV }) do
		local s = p:kv():scoped(name)
		for _, key in ipairs({ "counts", "paid", "Field Naturalist", "Floor 1 Bestiarist", "hunters_tally", "active", "kills",
			"last", "writ", "marks", "week", "weekMarks", "weekPaid" }) do
			s:remove(key)
		end
	end
end

SpireTest.add("evening: the bestiary page lists only open-world Floor 1 monsters, each a real monster", function()
	SpireTest.eq(#D.bestiary >= 40, true, "a full page (" .. #D.bestiary .. " entries)")
	for _, e in ipairs(D.bestiary) do
		SpireTest.eq(MonsterType(e.name) ~= nil, true, e.name .. " is a monster")
	end
	for _, hidden in ipairs({ "Old Tusk", "Hollowfang", "Briar Mother", "Drowned Warden", "Vault Rat", "The Underkeeper", "Sluice Warden" }) do
		SpireTest.eq(B.byName[hidden], nil, hidden .. " is a secret: not on the page")
	end
	SpireTest.eq(B.thirds(0, 45), 0, "none")
	SpireTest.eq(B.thirds(15, 45), 1, "a third")
	SpireTest.eq(B.thirds(29, 45), 1, "not yet two")
	SpireTest.eq(B.thirds(30, 45), 2, "two thirds")
	SpireTest.eq(B.thirds(45, 45), 3, "the whole page")
end)

SpireTest.add("evening: kills fill the bestiary through the kill counter, a third pays its keepsake", function()
	local p = fakePlayer("bestiary")
	wipe(p)
	local m = Game.createMonster("Meadow Wolf", WorldPoints.gate_wolf_copse, true, false)
	SpireTest.eq(m ~= nil, true, "a real wolf")
	SpireKills.handlers["SpireBestiaryKill"](p, m)
	SpireTest.eq(B.counts(p)["Meadow Wolf"], 1, "one wolf on the page")
	m:remove()
	SpireTest.eq(B.lines(B.counts(p))[1]:find("0 of", 1, true) ~= nil, true, "no entry complete yet")
	-- fill a third of the page
	local counts = {}
	local third = math.ceil(#D.bestiary / 3)
	for i = 1, third - 1 do
		counts[D.bestiary[i].name] = D.bestiary[i].need
	end
	local last = D.bestiary[third]
	counts[last.name] = last.need - 1
	p:kv():scoped(B.KV):set("counts", counts)
	SpireTest.eq(B.count(p, last.name), true, "the entry completes")
	SpireTest.eq(p:kv():scoped("spirebound-titles"):get("Field Naturalist") ~= nil, true, "a third: the title")
	SpireTest.eq(p:kv():scoped(B.KV):get("paid"), 1, "paid once")
	SpireTest.eq(B.count(p, last.name), false, "a complete entry stops counting")
	local lines = B.lines(B.counts(p))
	SpireTest.eq(lines[#lines - 2]:find("[x]", 1, true) ~= nil, true, "the page shows the first third done")
	wipe(p)
end)

SpireTest.add("evening: Tonight shows at least three things open for a level-33 player", function()
	local p = fakePlayer("tonight", 33)
	wipe(p)
	local lines, open = SpireTonight.lines(p)
	SpireTest.eq(open >= 3, true, "open: " .. tostring(open))
	local text = table.concat(lines, "\n")
	for _, head in ipairs({ "Dusk writ", "Hunting task", "Ground chests", "Out in the world", "Collections" }) do
		SpireTest.eq(text:find(head, 1, true) ~= nil, true, "the page has " .. head)
	end
	SpireTest.eq(text:find("Quartermaster Reyne", 1, true) ~= nil, true, "it says where the writ is sold")
	-- N5: every daily and weekly reward is on this one page
	for _, head in ipairs({ "Season Path", "Daily reward:", "Come back today", "this week", "Floor Beacon", "Floor 1 Beacon" }) do
		SpireTest.eq(text:find(head, 1, true) ~= nil, true, "the page has " .. head)
	end
	SpireTest.eq(text:find("lucky climber", 1, true) ~= nil and text:find("Tower Quiz", 1, true) ~= nil, true, "it says when the weekend extras run")
	local low = fakePlayer("tonight-low", 12)
	local lowText = table.concat((SpireTonight.lines(low)), "\n")
	SpireTest.eq(lowText:find("Dusk writ", 1, true), nil, "no Dusk section below level 30")
	wipe(p)
end)

SpireTest.add("evening: the Journal answers the Tonight and Bestiary tabs (and every old tab still)", function()
	local p = fakePlayer("journal", 33)
	p.getGuid = function() return 970901 end
	local saved = SpireI18n.t
	SpireI18n.t = function(_, s) return s end
	local ok, err = pcall(function()
		local r = SpireJournal.build(p, "tonight")
		SpireTest.eq(r and r.tab, "tonight", "the Tonight tab")
		SpireTest.eq(r.lines[1]:find("Tonight", 1, true) ~= nil, true, "its first line")
		local b = SpireJournal.build(p, "bestiary")
		SpireTest.eq(b and b.title, "Floor 1 bestiary", "the Bestiary tab")
		SpireTest.eq(SpireJournal.build(p, "howto").tab, "howto", "an old tab still answers")
	end)
	SpireI18n.t = saved
	if not ok then error(err) end
end)

SpireTest.add("N5: Tonight shows the Spire Chronicle and the daily reward of the account", function()
	local p = fakePlayer("tonight-acc", 33)
	p.getAccountId = function() return 970977 end
	local k = kv.scoped("account"):scoped("970977"):scoped("spirebound-daily")
	local today = math.floor(os.time() / 86400)
	k:set("daily_last", today)
	k:set("daily_streak", 3)
	local text = table.concat((SpireTonight.lines(p)), "\n")
	SpireTest.eq(text:find("Spire Chronicle", 1, true) ~= nil, true, "a Chronicle section")
	SpireTest.eq(text:find("Chapter 1 of", 1, true) ~= nil, true, "the chapter it is on")
	SpireTest.eq(text:find("collected today (day 3 of 7)", 1, true) ~= nil, true, "today's daily reward is shown as collected")
	k:set("daily_last", today - 1)
	SpireTest.eq(SpireTonight.streakLine(970977, today):find("day 4 of 7 waits", 1, true) ~= nil, true, "tomorrow's day waits for the login")
	k:remove("daily_last")
	k:remove("daily_streak")
end)

SpireTest.add("evening: the trophy shelf counts what a Floor 1 character can hold", function()
	local rows = { { have = 4, total = 4 }, { have = 4, total = 4 }, { have = 6, total = 6 } }
	SpireTest.eq(SpireShelf.full(rows), true, "everything: full")
	rows[2].have = 3
	SpireTest.eq(SpireShelf.full(rows), false, "one keepsake short")
	local p = fakePlayer("shelf")
	local live = SpireShelf.rows(p)
	SpireTest.eq(#live, 3, "three rows")
	SpireTest.eq(live[2].total, 4, "four roamer keepsakes")
end)

SpireTest.add("evening: the Chronicle's Floor 1 chapters and the Floor 1 Cartographer", function()
	local C = SpireChronicle
	SpireTest.eq(#C.CHAPTERS, 7, "seven chapters")
	SpireTest.eq(C.CHAPTERS[3].name, "Hearthgate's Own", "chapter 3 is Floor 1's")
	SpireTest.eq(C.CHAPTERS[4].name, "Dusk on the Wilds", "chapter 4 too")
	SpireTest.eq(C.CHAPTERS[5].name, "Through the Pass", "then the old chapter 3")
	for i = 3, 4 do
		for _, g in ipairs(C.CHAPTERS[i].goals) do
			SpireTest.eq(g.need <= 35 or g.track ~= "level", true, "chapter " .. i .. " is reachable on Floor 1: " .. g.text)
			SpireTest.eq(g.track ~= "floor" and g.track ~= "floorboss" and g.track ~= "underkeep", true, "no Floor 2 or secret goal: " .. g.text)
		end
	end
	local p = fakePlayer("carto")
	local found = {}
	local saved = SpireSecrets.hasFound
	SpireSecrets.hasFound = function(_, id) return found[id] == true end
	local ok, err = pcall(function()
		for _, s in ipairs(SpireSecrets.list) do
			if s.floor == 1 then found[s.id] = true end
		end
		SpireTest.eq(SpireSecrets.floorTitle(p, 1), "Cartographer of Floor 1", "every Floor 1 secret: the title")
		local first
		for _, s in ipairs(SpireSecrets.list) do
			if s.floor == 1 then first = s.id break end
		end
		found[first] = nil
		SpireTest.eq(SpireSecrets.floorTitle(p, 1), nil, "one short: no title")
	end)
	SpireSecrets.hasFound = saved
	if not ok then error(err) end
end)
