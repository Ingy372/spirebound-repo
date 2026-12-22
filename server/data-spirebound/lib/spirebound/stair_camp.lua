-- The Stair Camp (roadmap FU3; docs/superpowers/specs/2026-12-07-teasers-and-countdown-design.md section 3).
-- From the season's start until the Axe-Lord's first kill ("opening day"), every Floor 1 player can add to one
-- server-wide bar: supplies and shards handed to Quartermaster Reyne, and scouting reports of labyrinth sectors really
-- walked. Three milestones each ready a small benefit for everyone that switches on at opening day for 48 hours, and
-- keepsake titles are paid by contribution. Daily caps per character and per account; nothing can be bought.
-- Numbers: tools/gen_teasers.py (SpireCampData in lib/spirebound/teasers_data.lua).
SpireCamp = SpireCamp or {}
local C = SpireCamp
local D = SpireCampData

C.KV = "spirebound-stair-camp"        -- global: the camp's state
C.KV_ACC = "spirebound-stair-camp-acc" -- global: account points per day ("<account>|<day>")
C.KV_P = "spirebound-camp"            -- player: today's points, walked and reported sectors, ration
C.testRec = nil                       -- tests only: stands in for Floor 1's record

local function gstore()
	return kv.scoped(C.KV)
end

function C.day(now)
	return os.date("%Y-%m-%d", now or os.time())
end

function C.state()
	local s = gstore():get("state")
	if type(s) ~= "table" then
		s = { total = 0, reached = {}, contributors = {} }
	end
	s.reached = s.reached or {}
	s.contributors = s.contributors or {}
	return s
end

function C.save(s)
	gstore():set("state", s)
end

function C.reset()
	gstore():remove("state")
end

function C.target(s)
	-- BT3: while the friends' beta is on the bar is smaller (Q141); a GM-set target (/camp target) still wins
	return (s or C.state()).target or (SpireBeta and SpireBeta.on() and SpireBeta.CAMP_TARGET) or D.target
end

-- milestone thresholds scale with a GM-set target (/camp target N)
function C.milestoneAt(i, target)
	return math.floor(target * i / #D.milestones)
end

function C.floorRec()
	return C.testRec or (Floors and Floors.get(1)) or {}
end

-- open from the season's start until the Axe-Lord's first kill
function C.isOpen()
	return C.floorRec().bossDeadAt == nil
end

-- ---------------------------------------------------------------- caps
local function pstore(player)
	return player:kv():scoped(C.KV_P)
end

local function today(player, now)
	local t = pstore(player):get("today")
	if type(t) ~= "table" or t.day ~= C.day(now) then
		t = { day = C.day(now), points = 0, walked = {}, reported = {} }
	end
	t.walked = t.walked or {}
	t.reported = t.reported or {}
	return t
end

local function accKey(player, now)
	return tostring(player:getAccountId()) .. "|" .. C.day(now)
end

-- points this character may still add today (also limited by the account's cap)
function C.room(player, now)
	local mine = today(player, now).points
	local acc = kv.scoped(C.KV_ACC):get(accKey(player, now)) or 0
	return math.max(0, math.min(D.dailyCap - mine, D.accountCap - acc))
end

-- ---------------------------------------------------------------- the Arbiter's voice
C.VOICE = {
	stocked = "The Arbiter speaks: the Stair Camp's stores are full. When the Axe-Lord falls, every climber eats from them. You prepare well. It will not be enough.",
	charted = "The Arbiter speaks: the labyrinth has been walked and written down, sector by sector. I watched every step. On the day the stair opens, Floor 1 will teach you faster.",
	forged = "The Arbiter speaks: the camp forge burns. Two of Hearthgate's fires will light for the day the Axe-Lord falls. Now come and take my stair, if you can.",
	opening = "The Arbiter speaks: the Axe-Lord is beaten, and the Stair Camp's work pays out. %s",
}

function C.announce(text)
	Game.broadcastMessage(text, MESSAGE_EVENT_ADVANCE)
	if SpireArbiter and SpireArbiter.noteContent then
		SpireArbiter.noteContent(os.time(), "stair_camp", text:sub(1, 64))
	end
end

-- ---------------------------------------------------------------- adding points
-- Adds up to `points` for this character. Returns the points accepted (0 = refused) and why.
function C.add(player, points, kind, now)
	now = now or os.time()
	if not C.isOpen() then
		return 0, "closed"
	end
	if player:getLevel() < D.minLevel then
		return 0, "level"
	end
	local room = C.room(player, now)
	local n = math.min(points, room)
	if n <= 0 then
		return 0, "cap"
	end
	local t = today(player, now)
	t.points = t.points + n
	pstore(player):set("today", t)
	local ak = accKey(player, now)
	kv.scoped(C.KV_ACC):set(ak, (kv.scoped(C.KV_ACC):get(ak) or 0) + n)
	local s = C.state()
	local before = s.total
	s.total = s.total + n
	local name = player:getName()
	s.contributors[name] = (s.contributors[name] or 0) + n
	local target = C.target(s)
	local newly = {}
	for i, m in ipairs(D.milestones) do
		local at = C.milestoneAt(i, target)
		if before < at and s.total >= at and not s.reached[m.key] then
			s.reached[m.key] = now
			table.insert(newly, m.key)
		end
	end
	C.save(s)
	for _, key in ipairs(newly) do
		C.announce(C.VOICE[key])
	end
	return n, kind
end

-- Hand in one kind of item: as many as fit today's room. Refused (nothing taken) when not even one fits.
-- Returns points added and the number of items taken, or 0 and why.
function C.handIn(player, itemId, now)
	local row = D.points[itemId]
	if not row then
		return 0, "unwanted"
	end
	if not C.isOpen() then
		return 0, "closed"
	end
	if player:getLevel() < D.minLevel then
		return 0, "level"
	end
	local have = player:getItemCount(itemId)
	if have < 1 then
		return 0, "none"
	end
	local fit = math.floor(C.room(player, now) / row.points)
	local n = math.min(have, fit)
	if n < 1 then
		return 0, "cap"
	end
	if not player:removeItem(itemId, n) then
		return 0, "none"
	end
	local added = C.add(player, n * row.points, row.kind, now)
	return added, n
end

-- ---------------------------------------------------------------- scouting
-- The Floor 1 labyrinth: 43 x 31 tiles on z 7, 6 and 5, its west edge 22 tiles west of the Pass gate
-- (maps/layout_floor1.py: lx = px - 10, gate at px + 12; the exit teleport lab1_up sits 28 tiles below its north edge).
function C.labBox()
	local g, up = WorldPoints and WorldPoints.gate_pass_1, WorldPoints and WorldPoints.lab1_up
	if not g or not up then
		return nil
	end
	return { x = g.x - 22, y = up.y - 28, w = 43, h = 31, zs = { [7] = 1, [6] = 2, [5] = 3 } }
end

-- Pure: the sector a position is in ("<level>-<col>-<row>"), or nil outside the labyrinth
function C.sectorOf(pos, box)
	box = box or C.labBox()
	if not box or not box.zs[pos.z] then
		return nil
	end
	local dx, dy = pos.x - box.x, pos.y - box.y
	if dx < 0 or dy < 0 or dx >= box.w or dy >= box.h then
		return nil
	end
	local col = math.floor(dx * D.sectorsX / box.w) + 1
	local row = math.floor(dy * D.sectorsY / box.h) + 1
	return string.format("%d-%d-%d", box.zs[pos.z], col, row)
end

-- A step seen by the camp's scan: notes a sector walked today. Returns the sector when it is new today.
function C.noteStep(player, pos, now)
	local sector = C.sectorOf(pos)
	if not sector then
		return nil
	end
	local t = today(player, now)
	if t.walked[sector] then
		return nil
	end
	t.walked[sector] = 1
	pstore(player):set("today", t)
	return sector
end

-- The scouting report: today's walked, unreported sectors become points (as many as fit today's room)
function C.report(player, now)
	local t = today(player, now)
	local fresh = {}
	for sector in pairs(t.walked) do
		if not t.reported[sector] then
			table.insert(fresh, sector)
		end
	end
	table.sort(fresh)
	if #fresh == 0 then
		return 0, 0
	end
	if not C.isOpen() or player:getLevel() < D.minLevel then
		return 0, 0
	end
	local fit = math.min(#fresh, math.floor(C.room(player, now) / D.sectorPoints))
	if fit < 1 then
		return 0, 0, "cap"
	end
	for i = 1, fit do
		t.reported[fresh[i]] = 1
	end
	pstore(player):set("today", t)
	local added = C.add(player, fit * D.sectorPoints, "scouting", now)
	return added, fit
end

-- ---------------------------------------------------------------- opening day
function C.titleFor(points)
	for _, t in ipairs(D.titles) do
		if points >= t.at then
			return t.title
		end
	end
	return nil
end

-- Pays out once: readies the benefits of every milestone reached for 48 hours, lights the Forged bowls, grants the
-- titles (offline climbers get theirs at their next login). Returns the benefits switched on.
function C.openingDay(now)
	now = now or os.time()
	local s = C.state()
	if s.paidAt then
		return nil
	end
	s.paidAt = now
	s.benefitUntil = now + D.benefitHours * 3600
	if s.total <= 0 then -- nobody helped (or the floor was cleared before the camp existed): nothing to announce
		C.save(s)
		return {}, 0
	end
	local on = {}
	for _, m in ipairs(D.milestones) do
		if s.reached[m.key] then
			table.insert(on, m)
		end
	end
	C.save(s)
	if s.reached.forged and SpireBeacons and WorldPoints then
		local rec = SpireBeacons.get(1)
		rec.slots = rec.slots or {}
		local lit = 0
		for i = 1, 4 do
			if lit >= D.forgedBowls then
				break
			end
			if not SpireBeacons.isLit(rec, i, now) then
				rec.slots[i] = { untilTime = now + D.forgedHours * 3600, by = "the Stair Camp", guild = 0 }
				lit = lit + 1
			end
		end
		SpireBeacons.put(1, rec)
	end
	local titles = 0
	for name, points in pairs(s.contributors) do
		local title = C.titleFor(points)
		if title then
			titles = titles + 1
			if SpireBoss and SpireBoss.grantTitle then
				SpireBoss.grantTitle(name, title)
			end
		end
	end
	local parts = {}
	for _, m in ipairs(on) do
		table.insert(parts, m.name .. ": " .. m.text)
	end
	C.announce(string.format(C.VOICE.opening, #parts > 0 and (table.concat(parts, "; ") .. ", for the next 48 hours.")
		or "The camp reached no milestone. You climbed before you were ready."))
	return on, titles
end

function C.benefitActive(key, now)
	local s = C.state()
	return s.paidAt ~= nil and s.reached[key] ~= nil and (now or os.time()) < (s.benefitUntil or 0)
end

-- The Stair Ration (Stocked): once per character during the 48 hours
function C.ration(player, now)
	if not C.benefitActive("stocked", now) then
		return "none"
	end
	if player:getLevel() < D.minLevel then
		return "level"
	end
	local s = C.state()
	if pstore(player):get("ration") == s.paidAt then
		return "taken"
	end
	pstore(player):set("ration", s.paidAt)
	for _, r in ipairs(D.ration) do
		player:addItem(r[1], r[2])
	end
	return "given"
end

function C.xpFactor(floor, now)
	if floor == 1 and C.benefitActive("charted", now) then
		return D.chartedXp
	end
	return 1
end

-- ---------------------------------------------------------------- showing it
function C.bar(total, target, width)
	width = width or 20
	local filled = math.min(width, math.floor(width * total / math.max(target, 1)))
	return "[" .. string.rep("#", filled) .. string.rep("-", width - filled) .. "] " .. total .. " / " .. target
end

function C.lines(player, now)
	local s = C.state()
	local target = C.target(s)
	local lines = { "Stair Camp " .. C.bar(math.min(s.total, target), target) }
	for i, m in ipairs(D.milestones) do
		local mark = s.reached[m.key] and "reached" or (C.milestoneAt(i, target) .. " points")
		table.insert(lines, string.format("  %s (%s): %s", m.name, mark, m.text))
	end
	if s.paidAt then
		local live = (now or os.time()) < (s.benefitUntil or 0)
		table.insert(lines, live and "Opening day! The benefits above that were reached are on for everyone now." or "The camp's work was paid out on opening day.")
	elseif C.isOpen() then
		table.insert(lines, "Help Quartermaster Reyne in Hearthgate: supplies, shards, or a scouting report of the labyrinth. Pays out when the Axe-Lord falls.")
	end
	if player and type(player.kv) == "function" and type(player.getName) == "function" then
		local mine = s.contributors[player:getName()] or 0
		local title = C.titleFor(mine)
		table.insert(lines, string.format("  You: %d points (today %d of %d)%s", mine, today(player, now).points, D.dailyCap,
			title and (", keepsake " .. title) or ""))
	end
	return lines
end

-- ---------------------------------------------------------------- Quartermaster Reyne's talk (and the tests)
local function handInKind(player, kind, now)
	local ids = {}
	for id, row in pairs(D.points) do
		if row.kind == kind then
			table.insert(ids, id)
		end
	end
	table.sort(ids, function(a, b) return D.points[a].points > D.points[b].points end)
	local added, took, why = 0, {}, nil
	for _, id in ipairs(ids) do
		local pts, n = C.handIn(player, id, now)
		if pts > 0 then
			added = added + pts
			table.insert(took, n .. " " .. D.points[id].name)
		elseif n == "cap" or n == "level" or n == "closed" then
			why = why or n
		end
	end
	return added, took, why
end

C.SAY = {
	intro = "Quartermaster Reyne, Stair Camp. When the Axe-Lord falls, this camp feeds and arms everyone who climbs. Until then I take {supplies}, {shards} for the camp forge and scouting {report}s of the labyrinth. Ask about the {camp} to see how far we've come.",
	closed = "The Axe-Lord has fallen and the camp has done its work. Ask about the {camp} to see what it paid out, or for your {ration} while it lasts.",
	level = "Come back at level 8, climber. The camp needs hands that can hold a line.",
	cap = "You've done your share for today, and I mean that kindly. Come back tomorrow: the camp needs steady hands, not one long day.",
	nothing = "You've nothing I can use for that. Supplies are ham, meat and health or mana potions; the forge takes Hearth Shards.",
	noreport = "No new labyrinth sectors from you today. Walk the maze, sector by sector, then come and tell me.",
	ration = "There's your Stair Ration: ten health potions and ten mana potions, from the stores you all filled. Climb well.",
	rationTaken = "One ration each, climber. You've had yours.",
	rationNone = "No rations to hand out. They come on opening day, if the camp's stores were full.",
}

function C.talk(npc, handler, player, msg, now)
	local lower = msg:lower()
	local function say(t)
		handler:say(t, npc, player)
		return true
	end
	if lower:find("ration", 1, true) then
		local r = C.ration(player, now)
		return say(r == "given" and C.SAY.ration or (r == "taken" and C.SAY.rationTaken) or (r == "level" and C.SAY.level) or C.SAY.rationNone)
	end
	if lower:find("camp", 1, true) or lower:find("progress", 1, true) or lower:find("bar", 1, true) then
		return say(table.concat(C.lines(player, now), " | "))
	end
	local kind = (lower:find("shard", 1, true) or lower:find("forge", 1, true)) and "shards"
		or ((lower:find("suppl", 1, true) or lower:find("donate", 1, true) or lower:find("give", 1, true)) and "supplies") or nil
	local scouting = lower:find("report", 1, true) or lower:find("scout", 1, true)
	if (kind or scouting) and not C.isOpen() then
		return say(C.SAY.closed)
	end
	if (kind or scouting) and player:getLevel() < D.minLevel then
		return say(C.SAY.level)
	end
	if kind then
		local added, took, why = handInKind(player, kind, now)
		if added > 0 then
			return say(string.format("Into the stores: %s. That's %d points for the camp. %s", table.concat(took, ", "), added,
				C.bar(math.min(C.state().total, C.target()), C.target())))
		end
		return say(why == "cap" and C.SAY.cap or C.SAY.nothing)
	end
	if scouting then
		local added, n, why = C.report(player, now)
		if added > 0 then
			return say(string.format("%d sectors of the labyrinth, marked on the camp map. %d points. %s", n, added,
				C.bar(math.min(C.state().total, C.target()), C.target())))
		end
		return say(why == "cap" and C.SAY.cap or C.SAY.noreport)
	end
	return say(C.isOpen() and C.SAY.intro or C.SAY.closed)
end
