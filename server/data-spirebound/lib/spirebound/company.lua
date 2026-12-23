-- The Company Board: who is looking for a group, for what (Floor 1 review gap 3; design
-- docs/superpowers/specs/2026-12-07-finding-a-group-design.md). Entries live in memory only: they end when the
-- leader logs out, joins someone else's party, unlists, fills the company, or after two hours. Joining uses the
-- game's own party (invite, then join). No rewards, Floor 1 only. The game side: scripts/spirebound/company.lua.
SpireCompany = SpireCompany or {}
local C = SpireCompany

C.ENTRY_TIME = 2 * 3600       -- an entry ends after two hours
C.LIST_GAP = 10               -- seconds between listing changes (like chat's own spam guard)
C.LIST_BURST = { n = 6, within = 600 } -- at most 6 listing changes in 10 minutes
C.JOIN_GAP = 3                -- seconds between joins
C.NOTICE_GAP = 15 * 60        -- the Arbiter speaks of one content at most every 15 minutes

local function guideLevel(id, default)
	for _, g in ipairs(SpireHunt and SpireHunt.camps or {}) do
		if g.id == id then
			return g.lo
		end
	end
	return default
end

local function questLevel(id, default)
	local q = SpireQuests and SpireQuests.get and SpireQuests.get(id)
	return q and q.minLevel or default
end

-- The group content of Floor 1: key, name, need (the fewest who can do it), max (a full company), level (where it
-- starts). Read fresh from the rules each time, so the board never states a stale number.
function C.contents()
	local v = SpireFacts and SpireFacts.values() or {}
	return {
		{ key = "gate_hound", name = "the Gate Hound", need = v.gate_party or 3, max = 8, level = v.gate_level or 24 },
		{ key = "stonehorn", name = "the Stonehorn Ram (Stair Key)", need = 4, max = 8, level = v.gate_level or 24 },
		{ key = "axe_lord", name = "the Axe-Lord of the Stair", need = v.axe_party or 4, max = 6, level = v.axe_level or 30 },
		{ key = "lost_patrol", name = "the Lost Patrol", need = 4, max = 4, level = questLevel("q1_2", 23) },
		{ key = "watchtower", name = "the Old Watchtower", need = 4, max = 8, level = guideLevel("apex_watchtower", 28) },
		{ key = "party_cave", name = "a party cave", need = 2, max = 4, level = 11 },
		{ key = "hunt", name = "hunting together", need = 2, max = 4, level = 1 },
	}
end

function C.content(key)
	for _, c in ipairs(C.contents()) do
		if c.key == key then
			return c
		end
	end
	return nil
end

-- Notes come from this list only: nothing typed, nothing to moderate
C.NOTES = {
	"any path welcome",
	"need a healer",
	"need a front line",
	"need more damage",
	"I can heal",
	"I can hold the front",
	"first time, go easy",
	"we know the fight",
}

C.PATHS = { [1] = "Arcanist", [2] = "Mystic", [3] = "Ranger", [4] = "Vanguard" }

C.entries = C.entries or {}   -- player id -> { id, name, level, path, content, note, since }
C.lastChange = C.lastChange or {} -- player id -> { times }
C.lastJoin = C.lastJoin or {}
C.lastNotice = C.lastNotice or {} -- content key -> time

-- Party helpers, replaceable in tests (the real ones use the engine's party)
function C.partyOf(player)
	return player.getParty and player:getParty() or nil
end

function C.partySize(player)
	local party = C.partyOf(player)
	if not party then
		return 1
	end
	return 1 + #(party:getMembers() or {})
end

function C.isLeader(player)
	local party = C.partyOf(player)
	return party ~= nil and party:getLeader() ~= nil and party:getLeader():getId() == player:getId()
end

-- A new party led by this player (the engine's own; tests replace it)
function C.newParty(leader)
	if Party == nil then
		return nil
	end
	return Party(leader)
end

-- The game's own invite, then the join the invite allows (as if the invitee accepted)
function C.joinParty(leader, player)
	local party = C.partyOf(leader)
	if not party then
		party = C.newParty(leader)
		if not party then
			return false
		end
	end
	party:addInvite(player)
	return party:addMember(player) ~= false
end

local function vocationOf(player)
	local ok, id = pcall(function() return player:getVocation():getBaseId() end)
	return ok and id or 0
end

-- Pure: may this player change their listing now? (times: earlier changes, newest last)
function C.mayChange(times, now)
	times = times or {}
	if #times > 0 and now - times[#times] < C.LIST_GAP then
		return false, string.format("Wait %s before changing your listing again.", SpireWords.count(C.LIST_GAP - (now - times[#times]), "second", "seconds"))
	end
	local recent = 0
	for _, t in ipairs(times) do
		if now - t < C.LIST_BURST.within then
			recent = recent + 1
		end
	end
	if recent >= C.LIST_BURST.n then
		return false, "You have changed your listing often enough for now. The board will still be here in a few minutes."
	end
	return true
end

local function noteChange(pid, now)
	local list = C.lastChange[pid] or {}
	table.insert(list, now)
	while #list > C.LIST_BURST.n do
		table.remove(list, 1)
	end
	C.lastChange[pid] = list
end

-- List a player for a content with a note (both chosen from the fixed lists). Returns ok, message.
function C.list(player, contentKey, noteIndex, now)
	now = now or os.time()
	local c = C.content(contentKey)
	local note = C.NOTES[noteIndex or 1]
	if not c or not note then
		return false, "Choose what you are looking for from the board."
	end
	local pid = player:getId()
	local ok, why = C.mayChange(C.lastChange[pid], now)
	if not ok then
		return false, why
	end
	if C.partyOf(player) and not C.isLeader(player) then
		return false, "You are already in someone's company. Only its leader can list it."
	end
	noteChange(pid, now)
	C.entries[pid] = { id = pid, name = player:getName(), level = player:getLevel(), path = C.PATHS[vocationOf(player)] or "climber",
		content = c.key, note = note, since = now }
	return true, string.format("You are on the Company Board for %s (%s). Anyone can join you from the board; your entry ends when you log out, unlist, or your company is full.", c.name, note)
end

function C.unlist(player, now)
	now = now or os.time()
	local pid = player:getId()
	if not C.entries[pid] then
		return false, "You are not on the board."
	end
	local ok, why = C.mayChange(C.lastChange[pid], now)
	if not ok then
		return false, why
	end
	noteChange(pid, now)
	C.entries[pid] = nil
	return true, "You are off the Company Board."
end

-- Ends entries whose time is up. find(id) returns the online player or nil (Player by default).
-- Returns the ids removed.
function C.expire(now, find)
	now = now or os.time()
	find = find or function(id) return Player(id) end
	local gone = {}
	for pid, e in pairs(C.entries) do
		local p = find(pid)
		local c = C.content(e.content)
		local reason
		if not p then
			reason = "logout"
		elseif now - e.since >= C.ENTRY_TIME then
			reason = "time"
		elseif C.partyOf(p) and not C.isLeader(p) then
			reason = "joined"
		elseif c and C.partySize(p) >= c.max then
			reason = "full"
		end
		if reason then
			C.entries[pid] = nil
			table.insert(gone, { id = pid, reason = reason })
		end
	end
	return gone
end

-- Join a listed company. Returns ok, message.
function C.join(player, leaderId, now, find)
	now = now or os.time()
	find = find or function(id) return Player(id) end
	local pid = player:getId()
	if C.lastJoin[pid] and now - C.lastJoin[pid] < C.JOIN_GAP then
		return false, "One moment."
	end
	C.lastJoin[pid] = now
	local e = C.entries[leaderId]
	local leader = e and find(leaderId)
	if not e or not leader then
		return false, "That company has left the board."
	end
	if leaderId == pid then
		return false, "That is your own listing."
	end
	if C.partyOf(player) then
		return false, "Leave your current party first."
	end
	-- exploit review part 2: the board lets anyone in without the leader's say, so someone removed from the company (or
	-- who left it) cannot walk straight back in from the same listing; the leader can still invite them by hand
	e.joined = e.joined or {}
	if e.joined[pid] then
		return false, "You were in this company already. Ask its leader to invite you."
	end
	local c = C.content(e.content)
	if c and C.partySize(leader) >= c.max then
		return false, "That company is full."
	end
	if not C.joinParty(leader, player) then
		return false, "The invitation did not go through. Try again in a moment."
	end
	e.joined[pid] = true
	C.entries[pid] = nil
	leader:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format("%s (level %d) joined your company from the Company Board.", player:getName(), player:getLevel()))
	return true, string.format("You joined %s's company for %s.", e.name, c and c.name or "the climb")
end

-- Board rows, oldest first: { entry, content, size }
function C.rows(find)
	find = find or function(id) return Player(id) end
	local rows = {}
	for pid, e in pairs(C.entries) do
		local p = find(pid)
		if p then
			table.insert(rows, { entry = e, content = C.content(e.content), size = C.partySize(p) })
		end
	end
	table.sort(rows, function(a, b) return a.entry.since < b.entry.since end)
	return rows
end

function C.rowText(r)
	local c = r.content or { name = "?", need = 1, max = 1 }
	return string.format("%s: %s, level %d %s, %d of %d (%s)", c.name, r.entry.name, r.entry.level, r.entry.path, r.size, c.max, r.entry.note)
end

-- Plain lines for the Journal and the notice board
function C.lines(find)
	local rows = C.rows(find)
	if #rows == 0 then
		return { "Company Board: nobody is listed right now. Say !company to list yourself; the Arbiter tells others when enough of you wait." }
	end
	local out = { string.format("Company Board: %d looking for a group. Say !company to join one.", #rows) }
	for i = 1, math.min(#rows, 5) do
		table.insert(out, "  " .. C.rowText(rows[i]))
	end
	return out
end

local WORDS = { "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight" }
local ORDINAL = { "a first", "a second", "a third", "a fourth", "a fifth", "a sixth", "a seventh", "an eighth", "a ninth" }

-- Pure: the Arbiter's line when `ready` climbers wait for content c (nil when not enough yet)
function C.noticeLine(c, ready)
	if not c or ready < c.need then
		return nil
	end
	local who = ready == 1 and "One stands" or (WORDS[ready] or ready) .. " stand"
	if ready >= c.max then
		return string.format("%s ready for %s. The company is whole. (!company)", who, c.name)
	end
	return string.format("%s ready for %s; %s would not be turned away. (!company)", who, c.name, ORDINAL[ready + 1] or "another")
end

-- How many wait for each content: each listed company counts its members, and climbers listed alone add up
function C.readyCounts(find)
	local counts = {}
	for _, r in ipairs(C.rows(find)) do
		counts[r.entry.content] = (counts[r.entry.content] or 0) + r.size
	end
	return counts
end

-- The Arbiter's notices due now: list of { content, line }; marks them said
function C.dueNotices(now, find)
	now = now or os.time()
	local out = {}
	for key, n in pairs(C.readyCounts(find)) do
		local c = C.content(key)
		local line = C.noticeLine(c, n)
		if line and (not C.lastNotice[key] or now - C.lastNotice[key] >= C.NOTICE_GAP) then
			C.lastNotice[key] = now
			table.insert(out, { content = c, line = line })
		end
	end
	return out
end

if SpireCleanup then
	SpireCleanup.add(function(pid)
		C.entries[pid] = nil
		C.lastJoin[pid] = nil
	end)
end

-- tests
function C.reset()
	C.entries, C.lastChange, C.lastJoin, C.lastNotice = {}, {}, {}, {}
end

-- The people who give group content point to the board when asked about a group or a party
C.NPC_LINES = {
	["Captain Dorrow"] = "The Lost Patrol wants four blades, not one brave fool. The Company Board lists who's looking: the notice board at the Stair Camp, or say !company. Put your name up and they'll come to you.",
	["Hunter Brannoch"] = "The Stair Key takes two fights no one wins alone: the Gate Hound and the Stonehorn Ram. Find your company on the Company Board, at the Stair Camp or with !company.",
	["Archivist Maren"] = "Captain Vane's hall is no place to walk into alone; four at the least, six is wiser. The Company Board gathers climbers: the Stair Camp's notice board, or say !company.",
	["Guildwarden Sela"] = "A guild is for keeps. For one fight, the Company Board is quicker: say !company, or use the notice board at the Stair Camp. For a guild, say !lfg and I'll show you to the leaders.",
}
C.NPC_WORDS = { "group", "party", "company", "friends", "team" }

-- Talk entry for those NPCs: true when it answered
function C.npcTalk(npc, handler, player, msg, npcName)
	local line = C.NPC_LINES[npcName]
	if not line then
		return false
	end
	local lower = msg:lower()
	for _, w in ipairs(C.NPC_WORDS) do
		if lower:find(w, 1, true) then
			handler:say(line, npc, player)
			return true
		end
	end
	return false
end
