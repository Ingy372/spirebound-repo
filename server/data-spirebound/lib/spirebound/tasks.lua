-- Hunting tasks (DESIGN.md 15). Roadmap 2.16. One active task at a time; each task repeats once a day.
-- Every floor has its own taskmaster with a task menu (Jay, 2026-11-13); the tasks themselves are generated
-- into tasks_floors.lua by tools/balance.py: one per monster that spawns on that floor.
SpireTasks = {
	COOLDOWN = 20 * 3600,
	NEAR = 4, -- how close to a taskmaster the menu's buttons work
	list = {}, -- filled by tasks_floors.lua
	-- the taskmaster of each floor (Floor 1: Jay's name, 2-10: Claude's call, Jay can veto)
	MASTERS = {
		[1] = "Taskmaster Rhen", [2] = "Taskmaster Doral", [3] = "Taskmaster Ilsa", [4] = "Taskmaster Varn",
		[5] = "Taskmaster Kesh", [6] = "Taskmaster Brenna", [7] = "Taskmaster Otho", [8] = "Taskmaster Sigra",
		[9] = "Taskmaster Marlo", [10] = "Taskmaster Quillan",
	},
	-- task ids from before the full menu, so a task someone already took keeps counting
	RENAMED = {
		t_wolves = "t1_meadowwolf", t_boars = "t1_bristleboar", t_bandits = "t1_roadbandit", t_shards = "t1_fieldshardling",
		t_sentinels = "t1_ruinsentinel", t_rams = "t1_stonehornram", t_toads = "t1_miretoad",
	},
}

function SpireTasks.get(id)
	id = SpireTasks.RENAMED[id] or id
	for _, t in ipairs(SpireTasks.list) do
		if t.id == id then return t end
	end
end

-- The experience a task pays on hand-in (Jay, 2026-12-23: "Yes they should pay xp as well"): t.xp is base experience
-- (tools/balance.py: TASK_XP_SHARE of its kills' base experience), times the climber's stage at hand-in, as a kill's is.
function SpireTasks.stage(level)
	if experienceStages and getRateFromTable then
		return getRateFromTable(experienceStages, level, 1)
	end
	return 1
end

-- Daily tasks (Jay, 2026-12-23, Q170: "yes, three dailies total. one at 100, two at 70"): a character's first hand-ins
-- of the day pay SpireTasks.DAILY's shares of the task's kills' base experience (killXp), every later one SHARE. The
-- day turns at the 10:00 server save (SpireBoost.dayNumber); the shares are written by tools/balance.py.
function SpireTasks.share(nth)
	local daily = SpireTasks.DAILY or {}
	return daily[nth] or SpireTasks.SHARE or 0.2
end

function SpireTasks.dayNumber(now)
	return math.floor(((now or os.time()) - 10 * 3600) / 86400)
end

-- How many tasks this character has handed in today
function SpireTasks.handedToday(player, now)
	local s = SpireTasks.scope(player)
	if s:get("daily_day") ~= SpireTasks.dayNumber(now) then return 0 end
	return s:get("daily_n") or 0
end

-- The experience the nth hand-in of the day pays for task t (nth: the next hand-in when left out)
function SpireTasks.experience(t, level, nth, player)
	nth = nth or (player and SpireTasks.handedToday(player) + 1) or (#(SpireTasks.DAILY or {}) + 1)
	local kill = t.killXp or math.floor((t.xp or 0) / (SpireTasks.SHARE or 0.2) + 0.5)
	return math.floor(kill * SpireTasks.share(nth) * SpireTasks.stage(level))
end

-- What the menu and the Journal say about today's dailies: how many are left and what the next hand-in pays
function SpireTasks.dailyInfo(player)
	local n = SpireTasks.handedToday(player)
	local total = #(SpireTasks.DAILY or {})
	return { left = math.max(0, total - n), total = total, nextShare = math.floor(SpireTasks.share(n + 1) * 100 + 0.5), done = n }
end

function SpireTasks.forFloor(n)
	local out = {}
	for _, t in ipairs(SpireTasks.list) do
		if t.floor == n then table.insert(out, t) end
	end
	return out
end

function SpireTasks.floorOfMaster(name)
	for n, m in pairs(SpireTasks.MASTERS) do
		if m == name then return n end
	end
end

-- Pure: may this task be taken now? lastDone = time it was last completed (or nil)
function SpireTasks.canTake(activeId, lastDone, now)
	if activeId then
		return false, "Finish your current task first, or cancel it."
	end
	if lastDone and now - lastDone < SpireTasks.COOLDOWN then
		return false, "You did that one recently. Come back tomorrow."
	end
	return true
end

function SpireTasks.scope(player)
	return player:kv():scoped("spirebound-tasks")
end

-- The taskmaster standing near the player (name and floor), or nil
function SpireTasks.nearMaster(player)
	local pos = player:getPosition()
	for _, c in ipairs(Game.getSpectators(pos, false, false, SpireTasks.NEAR, SpireTasks.NEAR, SpireTasks.NEAR, SpireTasks.NEAR)) do
		if c:isNpc() then
			local n = SpireTasks.floorOfMaster(c:getName())
			if n then return c:getName(), n end
		end
	end
end

-- Take a task (from a taskmaster's menu or chat). Returns ok, message.
function SpireTasks.take(player, id)
	local t = SpireTasks.get(id)
	local master, floor = SpireTasks.nearMaster(player)
	if not master then return false, "Stand next to a taskmaster to take a task." end
	if not t or t.floor ~= floor then return false, master .. " has no such task." end
	if t.minLevel and player:getLevel() < t.minLevel then -- the level-30 Dusk tasks (lib/spirebound/dusk.lua)
		return false, string.format("That one is for climbers of level %d or more.", t.minLevel)
	end
	local s = SpireTasks.scope(player)
	local ok, why = SpireTasks.canTake(s:get("active"), s:get("done_" .. t.id), os.time())
	if not ok then return false, why end
	s:set("active", t.id)
	s:set("kills", 0)
	SpireTasks.sendCount(player)
	if SpireTownTour and SpireTownTour.taskTaken then
		SpireTownTour.taskTaken(player, t) -- the town tour ends with the rats (scripts/spirebound/tour.lua)
	end
	return true, string.format("Hunt %d %ss, then come back to any taskmaster and report.", t.count, t.monster)
end

-- Pure: the line after every kill (Jay, 2026-12-28: "tasks need a counter ... after every kill. that way players know how
-- many kills are left and when they are done")
function SpireTasks.killLine(monster, n, count)
	return string.format("%s task: %d of %d, %d left.", monster, n, count, count - n)
end

-- The count that stays on the screen under the floor's name (client/modules/game_spirebound/spirebound.lua); no task: gone
function SpireTasks.sendCount(player)
	if not player.sendExtendedOpcode then -- (the in-game tests' stand-in players have no client)
		return
	end
	local s = SpireTasks.scope(player)
	local active = s:get("active")
	local t = active and SpireTasks.get(active)
	if t then
		SpireClient.send(player, { t = "taskcount", name = t.monster, n = math.min(s:get("kills") or 0, t.count), count = t.count })
	else
		SpireClient.send(player, { t = "taskcount", name = "", n = 0, count = 0 })
	end
end

-- Hand in a finished task at any taskmaster. Returns ok, message.
function SpireTasks.report(player)
	if not SpireTasks.nearMaster(player) then return false, "Report to a taskmaster." end
	local s = SpireTasks.scope(player)
	local t = SpireTasks.get(s:get("active"))
	if not t then return false, "You have no task." end
	local kills = s:get("kills") or 0
	if kills < t.count then return false, string.format("Not yet: %d of %d %ss.", kills, t.count, t.monster) end
	s:remove("active")
	s:set("kills", 0)
	SpireTasks.sendCount(player)
	s:set("done_" .. t.id, os.time())
	s:set("points", (s:get("points") or 0) + t.points)
	local bag, bank = SpireGive.gold(player, t.gold) -- the bank only if the backpack is full (tester 2026-11-26; Q76)
	local nth = SpireTasks.handedToday(player) + 1
	local xp = SpireTasks.experience(t, player:getLevel(), nth)
	s:set("daily_day", SpireTasks.dayNumber())
	s:set("daily_n", nth)
	if xp > 0 then player:addExperience(xp, true) end
	local total = #(SpireTasks.DAILY or {})
	local head = nth <= total and string.format("Good work: daily task %d of %d.", nth, total) or "Good work."
	return true, string.format("%s %d gold %s, %d experience and %d task point%s (you have %d).", head, t.gold, SpireGive.goldWhere(bag, bank), xp, t.points, t.points > 1 and "s" or "", s:get("points"))
end

function SpireTasks.cancel(player)
	local s = SpireTasks.scope(player)
	if not s:get("active") then return false, "You have no task." end
	s:remove("active")
	s:set("kills", 0)
	SpireTasks.sendCount(player)
	return true, "Task dropped."
end

-- The levels a task's monster is hunted at: the lowest and highest level of the Floor 1 hunting grounds it lives in
-- (lib/spirebound/hunting_guide.lua), or nil when the guide does not list it (other floors, caves, bosses).
function SpireTasks.levels(t)
	local lo, hi
	if t.floor ~= 1 or not SpireHunt then
		return nil
	end
	for _, c in ipairs(SpireHunt.camps) do
		for _, m in ipairs(c.monsters) do
			if m == t.monster then
				lo, hi = math.min(lo or c.lo, c.lo), math.max(hi or c.hi, c.hi)
			end
		end
	end
	return lo, hi
end

-- Pure: how a task suits a level. 0: its grounds' range includes the level. 1: later (above the level). 2: earlier
-- (below it). 3: not on the guide.
function SpireTasks.fit(lo, hi, level)
	if not lo then
		return 3
	end
	if level >= lo and level <= hi then
		return 0
	end
	return (lo > level) and 1 or 2
end

-- Pure: the menu's rows in the order a player wants them (first-hours playtest, 2026-12-23: a level-5 climber was shown
-- all 30 of Floor 1's tasks in table order, Chain Ghouls beside Field Rats): the tasks for the player's level first,
-- then the next ones up from the nearest, then the ones already outgrown, then the rest in table order.
function SpireTasks.sortForLevel(rows)
	for i, r in ipairs(rows) do
		r.order = i
	end
	table.sort(rows, function(a, b)
		if a.fit ~= b.fit then
			return a.fit < b.fit
		end
		if a.fit == 1 and a.lo ~= b.lo then
			return a.lo < b.lo
		end
		if a.fit == 2 and a.hi ~= b.hi then
			return a.hi > b.hi
		end
		return a.order < b.order
	end)
	for _, r in ipairs(rows) do
		r.order = nil
	end
	return rows
end

-- Open a taskmaster's window, and close it once the player walks away from every taskmaster (first-hours playtest,
-- 2026-12-23: the window stayed open across town). Checked every second while the window is open, for up to an hour.
SpireTasks.watching = SpireTasks.watching or {}
function SpireTasks.open(player, floor)
	SpireClient.send(player, SpireTasks.menu(player, floor))
	local pid = player:getId()
	local token = (SpireTasks.watching[pid] or 0) + 1
	SpireTasks.watching[pid] = token
	local function watch(left)
		if SpireTasks.watching[pid] ~= token then
			return -- a newer window took over
		end
		local p = Player(pid)
		if not p then
			SpireTasks.watching[pid] = nil
			return
		end
		if not SpireTasks.nearMaster(p) then
			SpireTasks.watching[pid] = nil
			SpireClient.send(p, { t = "tasksclose" })
			return
		end
		if left > 0 then
			addEvent(watch, 1000, left - 1)
		end
	end
	addEvent(watch, 1000, 3600)
end

-- The menu a taskmaster shows (sent to the client as {t="tasks", ...})
function SpireTasks.menu(player, floor)
	local s = SpireTasks.scope(player)
	local now = os.time()
	local activeTask = SpireTasks.get(s:get("active"))
	local rows = {}
	for _, t in ipairs(SpireTasks.forFloor(floor)) do
		local last = s:get("done_" .. t.id)
		local wait = last and math.max(0, SpireTasks.COOLDOWN - (now - last)) or 0
		local status = (activeTask and activeTask.id == t.id) and "active" or (wait > 0 and "wait" or "open")
		local look = { 0, 0, 0, 0, 0 } -- the monster's outfit, so the window can show it
		local mt = MonsterType(t.dusk and "Duskfang" or t.monster) -- a Dusk task shows a Dusk elite's look
		local o = mt and mt:outfit()
		if o then
			look = { o.lookType or 0, o.lookHead or 0, o.lookBody or 0, o.lookLegs or 0, o.lookFeet or 0 }
		end
		local lo, hi = SpireTasks.levels(t)
		table.insert(rows, { id = t.id, monster = t.monster, count = t.count, gold = t.gold, points = t.points, status = status, xp = SpireTasks.experience(t, player:getLevel(), nil, player),
			wait = wait, look = look, lo = lo or false, hi = hi or false, fit = SpireTasks.fit(lo, hi, player:getLevel()) })
	end
	SpireTasks.sortForLevel(rows)
	local active = nil
	if activeTask then
		active = { id = activeTask.id, monster = activeTask.monster, count = activeTask.count, kills = math.min(s:get("kills") or 0, activeTask.count), floor = activeTask.floor, gold = activeTask.gold, points = activeTask.points, xp = SpireTasks.experience(activeTask, player:getLevel(), nil, player) }
	end
	return {
		t = "tasks", master = SpireTasks.MASTERS[floor], floor = floor, points = s:get("points") or 0, daily = SpireTasks.dailyInfo(player),
		list = rows, active = active or false,
	}
end
