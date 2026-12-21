-- Floor 1's evening loop (design: docs/superpowers/specs/2026-12-07-floor1-last-levels-design.md section 6; Claude's
-- call, Jay can veto): the Floor 1 bestiary page, the trophy shelf, and the Journal's "Tonight" page, the one page for
-- every daily and weekly reward (roadmap N5, Q58: the login streak is now a Season Path goal, the lucky climber and
-- the Tower Quiz are weekend extras). Numbers: tools/gen_dusk.py (SpireDuskData).
local D = SpireDuskData

-- ---------------------------------------------------------------- the Floor 1 bestiary
SpireBestiary = SpireBestiary or {}
local B = SpireBestiary
B.KV = "spirebound-bestiary"

B.byName = {}
for _, e in ipairs(D.bestiary) do
	B.byName[e.name] = e
end

-- Pure: how many thirds of the page are complete (0-3)
function B.thirds(done, total)
	if total <= 0 then
		return 0
	end
	return math.floor(done * 3 / total + 1e-9)
end

-- Pure: entries complete, from counts { [name] = kills }
function B.done(counts)
	local n = 0
	for _, e in ipairs(D.bestiary) do
		if (counts[e.name] or 0) >= e.need then
			n = n + 1
		end
	end
	return n
end

-- Pure: the page as lines
function B.lines(counts)
	local done, total = B.done(counts), #D.bestiary
	local out = { string.format("Floor 1 bestiary: %d of %d entries complete. At each third of the page: a keepsake to keep.", done, total) }
	local labels = { small = "small game", camp = "", elite = "elite", roamer = "rare roamer", dusk = "Dusk elite", boss = "boss" }
	for _, e in ipairs(D.bestiary) do
		local n = counts[e.name] or 0
		if n <= 0 then
			table.insert(out, "[ ] ???")
		else
			local tag = labels[e.kind] ~= "" and (" (" .. labels[e.kind] .. ")") or ""
			table.insert(out, string.format("[%s] %s%s: %d/%d", n >= e.need and "x" or " ", e.name, tag, math.min(n, e.need), e.need))
		end
	end
	for _, r in ipairs(D.bestiaryRewards) do
		local what = r.title and ("the title \"" .. r.title .. "\"") or ("the aura \"" .. r.auraName .. "\" (!aura)")
		table.insert(out, string.format("%s %d of 3 thirds: %s", B.thirds(done, total) >= r.third and "[x]" or "[ ]", r.third, what))
	end
	return out
end

local function store(player)
	return player:kv():scoped(B.KV)
end

function B.counts(player)
	return store(player):get("counts") or {}
end

-- One kill for the page. Returns true if an entry just completed.
function B.count(player, name)
	local e = B.byName[name]
	if not e then
		return false
	end
	local counts = B.counts(player)
	local before = counts[name] or 0
	if before >= e.need then
		return false -- complete: nothing to write
	end
	counts[name] = before + 1
	store(player):set("counts", counts)
	if counts[name] < e.need then
		return false
	end
	local done, total = B.done(counts), #D.bestiary
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format("Bestiary: the %s entry is complete (%d of %d).", name, done, total))
	if SpireChronicle then
		SpireChronicle.reach(player, "bestiary", done)
	end
	B.reward(player, done, total)
	return true
end

-- Pay every third reached and not paid yet
function B.reward(player, done, total)
	local paid = store(player):get("paid") or 0
	local reached = B.thirds(done, total)
	for third = paid + 1, reached do
		for _, r in ipairs(D.bestiaryRewards) do
			if r.third == third then
				if r.title then
					player:kv():scoped("spirebound-titles"):set(r.title, os.time())
					player:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format("Bestiary, %d of 3: you earned the title \"%s\".", third, r.title))
				elseif r.aura and SpireAuras and SpireAuras.give then
					SpireAuras.give(player, r.aura)
					player:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format("Bestiary, %d of 3: you earned the aura \"%s\" (say !aura).", third, r.auraName))
				end
			end
		end
		store(player):set("paid", third)
	end
end

SpireKills.on("SpireBestiaryKill", function(player, target)
	if not target or not target:isMonster() or target:getMaster() or not B.byName[target:getName()] then
		return
	end
	for _, m in ipairs(SpireProgress.killCredit("bestiary", player, target)) do
		B.count(m, target:getName())
	end
end)

-- ---------------------------------------------------------------- the trophy shelf (what a Floor 1 character can hold)
SpireShelf = SpireShelf or {}
function SpireShelf.rows(player)
	local trophies = SpireTrophies and SpireTrophies.have(player) or {}
	local nt = 0
	for _ in pairs(trophies) do nt = nt + 1 end
	local nk = 0
	for _, r in ipairs(SpireRoamers.list()) do
		if SpireRoamers.hasKeepsake(player, r.id) then nk = nk + 1 end
	end
	local digs = SpireTreasure and SpireTreasure.keepsakes and SpireTreasure.keepsakes(player) or {}
	local nd = 0
	for _ in pairs(digs) do nd = nd + 1 end
	local dTotal = SpireAdventureData and #SpireAdventureData.treasureKeepsakes or 0
	return {
		{ text = "Hidden beasts' trophies", have = nt, total = #(SpireTrophies and SpireTrophies.LIST or {}) },
		{ text = "Rare roamers' keepsakes", have = nk, total = #SpireRoamers.list() },
		{ text = "Treasure-dig keepsakes", have = nd, total = dTotal },
	}
end

-- Pure: is the shelf full? rows from SpireShelf.rows
function SpireShelf.full(rows)
	for _, r in ipairs(rows) do
		if r.have < r.total then
			return false
		end
	end
	return #rows > 0
end

function SpireShelf.check(player)
	local rows = SpireShelf.rows(player)
	if SpireShelf.full(rows) and not player:kv():scoped("spirebound-titles"):get(D.shelfTitle) then
		player:kv():scoped("spirebound-titles"):set(D.shelfTitle, os.time())
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Every Floor 1 trophy and keepsake on your shelf: you earned the title \"" .. D.shelfTitle .. "\".")
	end
	return rows
end

-- ---------------------------------------------------------------- Tonight: one page of what this evening offers
SpireTonight = SpireTonight or {}

local function chestsReady(player, now)
	local store = player:kv():scoped("spirebound-chests")
	local ready, names = 0, {}
	for name in pairs(WorldPoints) do
		if name:sub(1, 6) == "chest_" then
			local gid = name:sub(7)
			local g = SpireRoamers.ground(gid)
			if g and (g.lo or 1) <= player:getLevel() then
				local what = SpireChests.claim(store:get(gid) or {}, now)
				if what then
					ready = ready + 1
					table.insert(names, g.title)
				end
			end
		end
	end
	table.sort(names)
	return ready, names
end

-- N5: the daily reward streak, as the Season Path's "Come back today" goal shows it. accountId may be nil (tests).
function SpireTonight.streakLine(accountId, today)
	if not accountId then
		return "Daily reward: log in each day; day 7 pays 1,000 gold and five health potions."
	end
	local k = kv.scoped("account"):scoped(tostring(accountId)):scoped("spirebound-daily")
	local last, streak = k:get("daily_last"), k:get("daily_streak") or 0
	if last == today then
		return string.format("Daily reward: collected today (day %d of 7). Tomorrow pays day %d.", streak, streak % 7 + 1)
	end
	local nextDay = SpireDaily.next(last, streak, today) or 1
	return string.format("Daily reward: day %d of 7 waits for your next login.", nextDay)
end

-- N5: the reward loops that run all season, as sections { head, lines }
function SpireTonight.rewardSections(player, now)
	local out = {}
	if SpirePath and SpirePath.lines then
		local st = SpirePath.state(player)
		local tier = SpirePath.tierFor(st.points)
		local acc = type(player.getAccountId) == "function" and player:getAccountId() or nil
		local lines = { string.format("%d points, tier %d of %d (!path for the rewards).", st.points or 0, tier, #SpirePath.REWARDS),
			SpireTonight.streakLine(acc, math.floor(now / 86400)) }
		for _, l in ipairs(SpirePath.lines(st, now)) do
			table.insert(lines, l)
		end
		table.insert(out, { head = "Season Path", lines = lines })
	end
	if SpireBeacons and SpireBeacons.statusLine and Floors then
		local n = Floors.at(player:getPosition())
		if not n or n < 1 then
			n = 1
		end
		table.insert(out, { head = "Floor Beacon", lines = { SpireBeacons.statusLine(n, SpireBeacons.get(n), now) } })
	end
	if SpireChronicle and type(player.getAccountId) == "function" then
		local rec = SpireChronicle.get(player:getAccountId())
		local ch = rec and SpireChronicle.CHAPTERS[rec.chapter or 1]
		local lines = {}
		if ch then
			table.insert(lines, string.format("Chapter %d of %d: %s.", rec.chapter or 1, #SpireChronicle.CHAPTERS, ch.name))
			for _, g in ipairs(ch.goals) do
				local have = math.min((rec.counts or {})[g.track] or 0, g.need)
				table.insert(lines, string.format("[%s] %s (%d/%d)", have >= g.need and "x" or " ", g.text, have, g.need))
			end
		else
			table.insert(lines, "This season's Chronicle is finished. Your name is on the Monument.")
		end
		table.insert(out, { head = "Spire Chronicle", lines = lines })
	end
	return out
end

-- The page's lines. Every section says what is open now; a level-30 player always has at least three.
function SpireTonight.lines(player)
	local now = os.time()
	local out, open = {}, 0
	local function section(head, lines, isOpen)
		table.insert(out, head)
		for _, l in ipairs(lines) do
			table.insert(out, "  " .. l)
		end
		if isOpen then
			open = open + 1
		end
	end
	-- Dusk writ (level 30+)
	if SpireDusk then
		local w = SpireDusk.writFor(player)
		local total, week = SpireDusk.marks(player)
		if w then
			section("Dusk writ", { SpireDusk.statusLine(w, now), string.format("Dusk Marks this week: %d (3 and 6 pay out).", week) }, true)
		elseif player:getLevel() >= D.minLevel then
			local ok, why = SpireDusk.canBuy(player:getLevel(), SpireDusk.store(player):get("last"), false, now)
			section("Dusk writ", { ok and "Ready: Quartermaster Reyne at the Stair Camp sells one (say 'dusk')." or why,
				string.format("Dusk Marks this week: %d, in all: %d.", week, total) }, ok)
		end
	end
	-- hunting task
	local ts = SpireTasks.scope(player)
	local t = SpireTasks.get(ts:get("active"))
	if t then
		local n = math.min(ts:get("kills") or 0, t.count)
		section("Hunting task", { string.format("%s: %d of %d%s.", t.monster, n, t.count, n >= t.count and ", report to Taskmaster Rhen" or "") }, true)
	else
		local openTasks = 0
		for _, row in ipairs(SpireTasks.forFloor(1)) do
			local last = ts:get("done_" .. row.id)
			if (not last or now - last >= SpireTasks.COOLDOWN) and (not row.minLevel or player:getLevel() >= row.minLevel) then
				openTasks = openTasks + 1
			end
		end
		section("Hunting task", { string.format("No task running. Taskmaster Rhen has %d open for you.", openTasks) }, openTasks > 0)
	end
	-- ground chests
	local ready, names = chestsReady(player, now)
	section("Ground chests", { ready > 0 and string.format("%d ready to open: %s.", ready, table.concat(names, ", ")) or "All opened; they fill again every 20 hours." }, ready > 0)
	-- the last story
	local okCtx, ctx = pcall(SpireQuests.context, player)
	if SpireDusk and okCtx then
		for _, q in ipairs(SpireQuests.list) do
			if q.kind == "errand" then
				local st = SpireQuests.state(player, q)
				if st == 1 or st == 2 then
					section("Story", { q.name .. ": " .. SpireQuests.logText(q, st, SpireQuests.progress(player, q)) }, true)
					break
				elseif SpireQuests.available(q, st, SpireQuests.doneIds(player), ctx) then
					section("Story", { q.name .. ": Archivist Maren has it for you." }, true)
					break
				end
			end
		end
	end
	-- what is out in the world right now
	local world = {}
	local cur = SpireRoamers.current
	if cur and Creature(cur.cid) then
		table.insert(world, string.format("%s is out in %s.", cur.roamer.name, SpireRoamers.groundTitle(cur.ground)))
	end
	local ev = SpireEvents.active
	if ev and ev.untilTime and ev.untilTime > now then
		table.insert(world, string.format("%s on Floor %d for %d more minutes.", ev.kind.name, ev.floor or 1, math.ceil((ev.untilTime - now) / 60)))
	end
	local wk = SpireEvents.currentWeekend and SpireEvents.currentWeekend()
	if wk then
		table.insert(world, "Weekend bonus: " .. (wk.name or tostring(wk)) .. ".")
	end
	if SpireBoost and SpireBoost.today then
		table.insert(world, string.format("Boosted creature today: %s (half again the experience, an extra loot roll).", SpireBoost.today()))
	end
	if SpireDaily and SpireDaily.extrasToday then -- N5: the two small extras are weekend-only now
		table.insert(world, SpireDaily.extrasToday() and "Weekend extras today: a lucky climber gets gold every hour, and the Tower Quiz asks every few hours (say !answer)."
			or "On weekends: a lucky climber gets gold every hour, and the Tower Quiz asks every few hours.")
	end
	table.insert(world, "Ground timers: the Bandit Road's wanted poster and the Smugglers' stash about hourly, the Reedmarsh tide every 30 minutes, the Shard Fields' chimes every few minutes.")
	section("Out in the world", world, #world > 1)
	-- N5: every daily and weekly reward on this one page: the Season Path (with the daily reward that was the login
	-- streak), the Floor Beacon and the Spire Chronicle
	for _, l in ipairs(SpireTonight.rewardSections(player, now)) do
		section(l.head, l.lines, false)
	end
	-- the collections
	local counts = B.counts(player)
	local shelf = SpireShelf.rows(player)
	local shelfLine = {}
	for _, r in ipairs(shelf) do
		table.insert(shelfLine, string.format("%s %d/%d", r.text, r.have, r.total))
	end
	section("Collections", { string.format("Bestiary: %d of %d entries (Journal, Bestiary tab).", B.done(counts), #D.bestiary),
		"Trophy shelf: " .. table.concat(shelfLine, ", ") .. "." }, false)
	table.insert(out, 1, string.format("Tonight: %d thing%s open for you right now.", open, open == 1 and "" or "s"))
	return out, open
end

-- ---------------------------------------------------------------- the Journal's two new tabs (journal.lua is untouched)
local baseBuild = SpireJournal.build
if not SpireJournal.eveningWrapped then
	SpireJournal.eveningWrapped = true
	function SpireJournal.build(player, tab)
		if (tab ~= "tonight" and tab ~= "bestiary") then
			return baseBuild(player, tab)
		end
		if type(player.getGuid) ~= "function" then
			return nil
		end
		local title, lines
		if tab == "tonight" then
			title, lines = "Tonight", (SpireTonight.lines(player))
		else
			title, lines = "Floor 1 bestiary", B.lines(B.counts(player))
		end
		title = SpireI18n.t(player, title)
		for i, l in ipairs(lines) do
			lines[i] = SpireI18n.t(player, l)
		end
		while #lines > SpireJournal.MAX_LINES do
			table.remove(lines)
		end
		return { t = "journal", tab = tab, title = title, lines = lines }
	end
end

-- ---------------------------------------------------------------- login: the Chronicle's Floor 1 counts catch up
local login = CreatureEvent("SpireEveningLogin")
function login.onLogin(player)
	if SpireChronicle then
		SpireChronicle.reach(player, "bestiary", B.done(B.counts(player)))
		if SpireFirstClimb and SpireFirstClimb.isHeir then
			SpireChronicle.reach(player, "heir", SpireFirstClimb.isHeir(player) and 1 or 0)
		end
		if SpireDusk then
			SpireChronicle.reach(player, "errand", SpireDusk.errandsDone(player))
			SpireChronicle.reach(player, "dusk", (SpireDusk.marks(player)))
		end
	end
	SpireShelf.check(player)
	return true
end
login:register()

-- ---------------------------------------------------------------- !bestiary
local cmd = TalkAction("!bestiary")
function cmd.onSay(player, words, param)
	local counts = B.counts(player)
	local done, total = B.done(counts), #D.bestiary
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format("Floor 1 bestiary: %d of %d entries complete (%d of 3 thirds). The whole page: Journal (J), Bestiary tab.", done, total, B.thirds(done, total)))
	return false
end
cmd:separator(" ")
cmd:groupType("normal")
cmd:register()
