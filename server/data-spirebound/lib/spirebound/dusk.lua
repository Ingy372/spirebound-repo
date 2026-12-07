-- Floor 1's last levels (design: docs/superpowers/specs/2026-12-07-floor1-last-levels-design.md). Claude's call, Jay
-- can veto. Loaded from the end of quests.lua, so the last story's three quests are in the list before the client's
-- quest catalog is built.
--   Dusk writs: Quartermaster Reyne sells a level-30 player a 45-minute writ that turns one ground into its evening
--   version for them and their party (packs of Dusk-touched monsters with one new trick per ground, a Dusk elite after
--   30 Dusk kills, Dusk Marks with a weekly track and two lifetime titles).
--   "After the Last Page": three quests for levels 31, 33 and 35 (kind = "errand").
-- Numbers: tools/gen_dusk.py (SpireDuskData, lib/spirebound/dusk_data.lua). The game side: scripts/spirebound/dusk.lua.
dofile(DATA_DIRECTORY .. "/lib/spirebound/dusk_data.lua")

SpireDusk = SpireDusk or {}
local D = SpireDuskData
local K = SpireDusk

K.KV = "spirebound-dusk"
K.active = K.active or {}   -- owner guid -> { ground, untilTime, kills, owner, name, spawned = { [cid] = true }, elite, eliteOut }
K.tag = K.tag or {}         -- monster id -> { owner = guid, ground, elite = bool }

-- ---------------------------------------------------------------- pure
function K.ground(gid)
	return D.grounds[gid]
end

-- Pure: a ground id from what a player said ("wolf copse", "the bandit road", "quarry")
function K.matchGround(text)
	local want = (text or ""):lower():gsub("^the ", ""):gsub("[^%a]", "")
	if #want < 4 then
		return nil
	end
	for _, gid in ipairs(D.order) do
		local t = D.grounds[gid].title:lower():gsub("^the ", ""):gsub("[^%a]", "")
		if t == want or t:find(want, 1, true) then
			return gid
		end
	end
end

-- Pure: may this player buy a writ now? level, lastTime (or nil), active (bool), now
function K.canBuy(level, lastTime, active, now)
	if level < D.minLevel then
		return false, string.format("Dusk writs are for climbers of level %d or more. The wilds at dusk would eat you.", D.minLevel)
	end
	if active then
		return false, "You already hold a writ. Finish it first."
	end
	if lastTime and now - lastTime < D.cooldown then
		local h = math.ceil((D.cooldown - (now - lastTime)) / 3600)
		return false, string.format("One writ a day, climber. Come back in about %d hour%s.", h, h == 1 and "" or "s")
	end
	return true
end

-- Pure: the week's key (weeks start on Monday)
function K.weekKey(now)
	return os.date("%Y-%W", now or os.time())
end

-- Pure: which weekly steps a count of Marks has reached that were not paid yet. paid = number of steps paid
function K.weekSteps(marks, paid)
	local out = {}
	for i, s in ipairs(D.week) do
		if i > (paid or 0) and marks >= s.marks then
			table.insert(out, i)
		end
	end
	return out
end

-- Pure: the lifetime title for a total of Marks (or nil)
function K.markTitle(total)
	local t = nil
	for _, row in ipairs(D.markTitles) do
		if total >= row[1] then
			t = row[2]
		end
	end
	return t
end

-- Pure: the extra experience a Dusk kill gives each of n sharers (base experience x the stage; a party shares it and
-- gets a fifth more, like hunting together should)
function K.bonusShare(bonusXp, stage, n)
	n = math.max(1, n or 1)
	local total = bonusXp * (stage or 1)
	if n > 1 then
		total = total * 1.2
	end
	return math.floor(total / n)
end

-- Pure: how many more Dusk monsters may come out for a writ (alive now; the ground's cap; pack size)
function K.packRoom(alive, g)
	return math.max(0, math.min(g.pack, g.alive - alive))
end

-- Pure: is a spot past the gate's quiet band? gate = {x, y} or nil
function K.pastGate(pos, gate)
	if not gate then
		return true
	end
	return math.max(math.abs(pos.x - gate.x), math.abs(pos.y - gate.y)) >= D.gateQuiet
end

-- ---------------------------------------------------------------- per character
local function store(player)
	return player:kv():scoped(K.KV)
end
K.store = store

function K.marks(player)
	local s = store(player)
	local wk = K.weekKey()
	local week = s:get("week") == wk and (s:get("weekMarks") or 0) or 0
	return s:get("marks") or 0, week
end

-- One Dusk Mark: the weekly track and the lifetime titles. Returns the lines said to the player.
function K.addMark(player)
	local s = store(player)
	local wk = K.weekKey()
	if s:get("week") ~= wk then
		s:set("week", wk)
		s:set("weekMarks", 0)
		s:set("weekPaid", 0)
	end
	local total = (s:get("marks") or 0) + 1
	local week = (s:get("weekMarks") or 0) + 1
	s:set("marks", total)
	s:set("weekMarks", week)
	local lines = { string.format("Dusk Mark earned: %d this week, %d in all.", week, total) }
	for _, i in ipairs(K.weekSteps(week, s:get("weekPaid") or 0)) do
		local step = D.week[i]
		if step.points > 0 then
			local ts = SpireTasks.scope(player)
			ts:set("points", (ts:get("points") or 0) + step.points)
		end
		for _, it in ipairs(step.items) do
			SpireGive.reward(player, it[1], it[2])
		end
		s:set("weekPaid", i)
		table.insert(lines, string.format("The week's Dusk track, %d Marks: %s.", step.marks, step.text))
	end
	local title = K.markTitle(total)
	if title and not player:kv():scoped("spirebound-titles"):get(title) then
		player:kv():scoped("spirebound-titles"):set(title, os.time())
		table.insert(lines, "New title: " .. title .. ".")
	end
	if SpireChronicle then
		SpireChronicle.add(player, "dusk", 1)
	end
	for _, l in ipairs(lines) do
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, l)
	end
	return lines
end

-- The writ a player hunts under: their own, or one held by someone in their party. Returns the writ or nil.
function K.writFor(player)
	local own = K.active[player:getGuid()]
	if own and own.untilTime > os.time() then
		return own
	end
	local party = player.getParty and player:getParty()
	if not party then
		return nil
	end
	local members = party:getMembers()
	table.insert(members, party:getLeader())
	for _, m in ipairs(members) do
		local w = K.active[m:getGuid()]
		if w and w.untilTime > os.time() then
			return w
		end
	end
end

-- Pure: the status line of a writ
function K.statusLine(w, now)
	local g = D.grounds[w.ground]
	local left = math.max(0, math.ceil((w.untilTime - now) / 60))
	local elite = w.eliteDead and (g.elite .. " has fallen") or (w.eliteOut and (g.elite .. " is out") or
		string.format("%d of %d Dusk kills before %s comes out", math.min(w.kills or 0, D.eliteAfter), D.eliteAfter, g.elite))
	return string.format("Dusk writ: %s, %d minute%s left; %s.", g.title, left, left == 1 and "" or "s", elite)
end

-- ---------------------------------------------------------------- "After the Last Page" (levels 31, 33, 35)
local E = D.errands
local GIVER = "Archivist Maren"
K.ERRANDS = {
	{ id = "e1_shadow", n = 1, title = "The Long Shadow", requires = "fc8",
		offer = "Brother Tam left the archive one more note. The First Climb did not rest before the stair: they hunted the wilds at dusk, when everything out there is meaner, to harden themselves. If you mean to follow them, do the same. Quartermaster Reyne at the Stair Camp sells Dusk writs. Take one, and see the wilds the way they did. Will you?",
		steps = {
			{ kind = "writ", text = "Buy a Dusk writ from Quartermaster Reyne at the Stair Camp in Hearthgate (say 'dusk') and choose a ground. Each has its own Dusk elite: The Undermother, Duskfang, Old Siltjaw, Gloamthorn, The Dimming Prism, Lanternless Kett, The Grey Foreman or Vigil-Captain Ossery." },
			{ kind = "mark", text = "Finish a Dusk writ: in the ground you chose, defeat Dusk-touched monsters until its Dusk elite comes out, and bring it down." },
		},
		thanks = "So that is what they faced every evening. Tam's note ends with a name: Linnet Marsh, their scout. She wrote something in Wolf Copse that the archive never understood. Come back at level 33." },
	{ id = "e2_linnet", n = 2, title = "Linnet's Warning", requires = "e1_shadow",
		offer = "Linnet Marsh, the First Climb's scout, left route notes in Wolf Copse. One line has always bothered me: \"the stair is watched from above as well as below.\" Read her notes again with Dusk eyes, see who else hunts the wilds at dusk, and tell Captain Dorrow: the watch should know. Will you?",
		steps = {
			{ kind = "read", record = "margin", text = "Read Linnet Marsh's route notes again, in the heart of Wolf Copse (west of Hearthgate, across the river)." },
			{ kind = "grounds", count = 2, text = "Defeat Dusk-touched monsters in two different grounds under a Dusk writ: %d of 2." },
			{ kind = "talk", npc = "Captain Dorrow", word = "dusk", text = "Tell Captain Dorrow at Hearthgate's north gate what hunts the wilds at dusk (say 'dusk')." },
		},
		thanks = "Dorrow sent word already: he is doubling the dusk watch. And Linnet was right, the stair is watched from above. The First Climb's garrison never stopped. Come back at level 35, for the last of it." },
	{ id = "e3_watch", n = 3, title = "The Last Watch", requires = "e2_linnet", reportTo = "Quartermaster Reyne",
		offer = "The garrison of the First Climb still keeps a dusk watch: a foreman in the Old Quarry and a vigil-captain in the Fallen Bastion, who only show themselves when the light goes. Relieve them of their watch, both of them, then report to Quartermaster Reyne at the Stair Camp: the last stop before the Axe-Lord's stair. Will you?",
		steps = {
			{ kind = "elites", names = { "The Grey Foreman", "Vigil-Captain Ossery" }, count = 2,
				text = "Defeat the Grey Foreman (the Old Quarry at Dusk) and Vigil-Captain Ossery (the Fallen Bastion at Dusk): %d of 2." },
			{ kind = "report", text = "Report to Quartermaster Reyne at the Stair Camp in Hearthgate (say 'report')." },
		},
		thanks = "Both of them? Then the old watch is relieved, and the stair is ours to keep. Maren sent this for you, and the camp gives the title: Last of the Watch. Whatever waits above, you'll meet it rested." },
}

for _, e in ipairs(K.ERRANDS) do
	local nums = E[e.id]
	local reward = { exp = nums.exp, gold = nums.gold, title = nums.title }
	local q = {
		id = e.id, floor = 1, side = true, kind = "errand", giver = GIVER, minLevel = nums.level, requires = e.requires,
		name = string.format("After the Last Page (%d of 3): %s", e.n, e.title),
		storage = 51340 + e.n, killStorage = 51350 + e.n, count = #e.steps, reward = reward,
		offer = e.offer, steps = e.steps, thanks = e.thanks, reportTo = e.reportTo, flawless = nums.flawless,
		report = e.reportTo and "Report to Quartermaster Reyne at the Stair Camp in Hearthgate and say 'report'."
			or "Return to Archivist Maren at the Monument in Hearthgate's plaza and say 'report'.",
	}
	q.step = e.steps[1].text
	table.insert(SpireQuests.list, q)
end

function K.errand(id)
	for _, q in ipairs(SpireQuests.list) do
		if q.id == id and q.kind == "errand" then
			return q
		end
	end
end

-- progress value = step * 100 + the step's own counter (like The First Climb)
function K.encode(step, sub)
	return step * 100 + (sub or 0)
end

function K.decode(v)
	v = math.max(0, v or 0)
	return math.floor(v / 100), v % 100
end

-- Pure: the quest-log line of an errand at a progress value (state 1)
function K.stepLine(q, value)
	local step, sub = K.decode(value)
	local s = q.steps[math.min(step + 1, #q.steps)]
	if s.count then
		return string.format(s.text, math.min(sub, s.count), s.count)
	end
	return s.text
end

function K.errandProgress(player, q)
	return math.max(0, player:getStorageValue(q.killStorage))
end

-- Move an errand on when the player does what its current step asks. kind = the step kind done; arg = what (a ground,
-- an elite's name, a record id, an NPC's name). Returns true if it moved.
function K.errandEvent(player, kind, arg)
	local moved = false
	for _, q in ipairs(SpireQuests.list) do
		if q.kind == "errand" and SpireQuests.state(player, q) == 1 then
			local step, sub = K.decode(K.errandProgress(player, q))
			local s = q.steps[step + 1]
			if s and s.kind == kind then
				local advance = false
				if kind == "grounds" or kind == "elites" then
					local key = q.id .. "_seen"
					local seen = store(player):get(key) or {}
					if (kind == "grounds" or table.contains(s.names, arg)) and not seen[arg] then
						seen[arg] = true
						store(player):set(key, seen)
						sub = sub + 1
						player:setStorageValue(q.killStorage, K.encode(step, sub))
						player:sendTextMessage(MESSAGE_EVENT_ADVANCE, q.name .. ": " .. K.stepLine(q, K.encode(step, sub)))
						moved = true
					end
					advance = sub >= s.count
				elseif kind == "read" then
					advance = arg == s.record
				elseif kind == "talk" then
					advance = arg == s.npc
				else
					advance = true
				end
				if advance then
					step = step + 1
					if step >= #q.steps or q.steps[step + 1].kind == "report" then
						player:setStorageValue(q.killStorage, K.encode(step, 0))
						player:setStorageValue(q.storage, 2)
						player:sendTextMessage(MESSAGE_EVENT_ADVANCE, q.name .. ": done! " .. q.report)
					else
						player:setStorageValue(q.killStorage, K.encode(step, 0))
						SpireQuests.refreshTracker(player, q)
						player:sendTextMessage(MESSAGE_EVENT_ADVANCE, q.name .. ": " .. K.stepLine(q, K.encode(step, 0)))
					end
					moved = true
				end
			end
		end
	end
	return moved
end

-- Errand talk said to any quest giver (Dorrow's "dusk", Reyne's "report"). True if handled.
function K.errandTalk(npc, npcHandler, player, msg, name)
	local lower = msg:lower()
	if MsgContains(lower, "dusk") then
		for _, q in ipairs(SpireQuests.list) do
			if q.kind == "errand" and SpireQuests.state(player, q) == 1 then
				local step = K.decode(K.errandProgress(player, q))
				local s = q.steps[step + 1]
				if s and s.kind == "talk" and s.npc == name then
					npcHandler:say("Dusk-touched beasts, and a garrison that still keeps watch? I'll double the dusk watch on the walls tonight. Tell the archivist she was right to send you.", npc, player)
					K.errandEvent(player, "talk", name)
					return true
				end
			end
		end
	end
	if MsgContains(lower, "report") then
		for _, q in ipairs(SpireQuests.list) do
			if q.kind == "errand" and q.reportTo == name and SpireQuests.state(player, q) == 2 then
				K.payErrand(player, q)
				npcHandler:say(q.thanks, npc, player)
				return true
			end
		end
	end
	return false
end

-- Pay an errand reported to someone other than its giver (the generic quest talk pays the others)
function K.payErrand(player, q)
	player:setStorageValue(q.storage, 3)
	if SpireChronicle then
		SpireChronicle.add(player, "quest", 1)
		SpireChronicle.reach(player, "errand", K.errandsDone(player))
	end
	local r = q.reward
	if r.gold then SpireQuests.payGold(player, r.gold) end
	if r.exp then player:addExperience(r.exp, true) end
	if r.title then player:kv():scoped("spirebound-titles"):set(r.title, os.time()) end
	if q.flawless then SpireGive.reward(player, D.flawless, q.flawless) end
end

function K.errandsDone(player)
	local n = 0
	for _, q in ipairs(SpireQuests.list) do
		if q.kind == "errand" and SpireQuests.state(player, q) == 3 then
			n = n + 1
		end
	end
	return n
end
