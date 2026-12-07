-- Floor 1 review gap 3: the Company Board (lib/spirebound/company.lua). Listing from fixed choices, the chat-like
-- cooldowns, one-click joining through the party's invite-and-join, entries ending by themselves, the Arbiter's
-- notice and its quiet time, the people who point to the board, and the engine's party functions it relies on.
local C = SpireCompany

local nextId = 950000
local online = {}

-- A party that behaves like the engine's: a leader, members (not counting the leader), invites
local function newParty(leader)
	local party = { leader = leader, members = {}, invites = {} }
	function party:getLeader() return self.leader end
	function party:getMembers() return self.members end
	function party:addInvite(p) self.invites[p:getId()] = true return true end
	function party:addMember(p)
		if not self.invites[p:getId()] then return false end
		self.invites[p:getId()] = nil
		table.insert(self.members, p)
		p.party = self
		return true
	end
	leader.party = party
	return party
end

local function standIn(name, level, voc)
	nextId = nextId + 1
	local p = { id = nextId, name = name, level = level or 26, voc = voc or 2, msgs = {} }
	function p:getId() return self.id end
	function p:getName() return self.name end
	function p:getLevel() return self.level end
	function p:getParty() return self.party end
	function p:getVocation() local v = self.voc return { getBaseId = function() return v end } end
	function p:sendTextMessage(_, text) table.insert(self.msgs, text) end
	online[p.id] = p
	return p
end

local function find(id) return online[id] end

local function npcSays()
	local h = {}
	function h:say(text) self.said = text end
	return h
end

SpireTest.add("Company Board: list from fixed choices, join in one click, entries end by themselves, the Arbiter notices", function()
	C.reset()
	local realNew = C.newParty
	C.newParty = newParty
	local ok, err = pcall(function()
		local now = 1000000
		local fern = standIn("Board Test Fern", 26, 2)
		local bo = standIn("Board Test Bo", 25, 4)
		local cy = standIn("Board Test Cy", 24, 3)
		local hound = C.content("gate_hound")
		SpireTest.eq(hound.need, SpireFacts.values().gate_party, "the Gate Hound's size comes from the climb's own rule")
		SpireTest.eq(hound.level, SpireFacts.values().gate_level, "and its level")
		-- only the fixed choices
		SpireTest.eq((C.list(fern, "dragon", 1, now)), false, "an unknown content is refused")
		SpireTest.eq((C.list(fern, "gate_hound", 99, now)), false, "a note outside the list is refused")
		SpireTest.eq((C.list(fern, "gate_hound", 2, now)), true, "Fern lists for the Gate Hound")
		SpireTest.eq(C.entries[fern:getId()].note, "need a healer", "with a note from the list")
		-- cooldown like chat's
		SpireTest.eq((C.list(fern, "axe_lord", 1, now + 3)), false, "changing again within 10 seconds is refused")
		SpireTest.eq((C.unlist(fern, now + 11)), true, "after 10 seconds she may unlist")
		SpireTest.eq((C.list(fern, "gate_hound", 2, now + 22)), true, "and list again")
		local t = now + 22
		for i = 1, 4 do
			t = t + 11
			C.list(fern, "gate_hound", 1 + (i % 2), t)
		end
		SpireTest.eq((C.list(fern, "gate_hound", 1, t + 11)), false, "the seventh change in ten minutes is refused")
		C.lastChange[fern:getId()] = nil
		-- the board shows her
		local rows = C.rows(find)
		SpireTest.eq(#rows, 1, "one company on the board")
		SpireTest.eq(C.rowText(rows[1]):find("Board Test Fern, level 26 Mystic, 1 of 8", 1, true) ~= nil, true, "the row shows name, level, path and size")
		SpireTest.eq(#C.dueNotices(now, find), 0, "one climber is not enough for the Arbiter")
		-- one click: Bo joins, through the party's invite and join
		local joined, msg = C.join(bo, fern:getId(), now + 200, find)
		SpireTest.eq(joined, true, "Bo joins Fern's company (" .. tostring(msg) .. ")")
		SpireTest.eq(fern.party ~= nil and bo.party == fern.party, true, "they share one party, Fern leading")
		SpireTest.eq(fern.party:getLeader(), fern, "Fern leads it")
		SpireTest.eq(fern.msgs[#fern.msgs]:find("Board Test Bo", 1, true) ~= nil, true, "Fern is told who joined")
		SpireTest.eq((C.join(bo, fern:getId(), now + 201, find)), false, "joins are spaced like chat")
		SpireTest.eq((C.join(bo, fern:getId(), now + 210, find)), false, "a member cannot join twice")
		SpireTest.eq((C.list(bo, "watchtower", 1, now + 220)), false, "a member cannot list someone else's company")
		-- Cy, listed alone for the Gate Hound, makes three: the Arbiter speaks
		C.list(cy, "gate_hound", 5, now + 230)
		local notes = C.dueNotices(now + 240, find)
		SpireTest.eq(#notes, 1, "three waiting for the Gate Hound: the Arbiter speaks")
		SpireTest.eq(notes[1].line, "Three stand ready for the Gate Hound; a fourth would not be turned away. (!company)", "in its own voice")
		SpireTest.eq(#C.dueNotices(now + 300, find), 0, "and keeps quiet for a while")
		SpireTest.eq(#C.dueNotices(now + 240 + C.NOTICE_GAP, find), 1, "until 15 minutes have passed")
		-- Cy joins Fern instead: Cy's own entry ends at once
		C.join(cy, fern:getId(), now + 400, find)
		SpireTest.eq(C.entries[cy:getId()], nil, "joining a company ends your own entry")
		SpireTest.eq(C.partySize(fern), 3, "Fern's company is three")
		-- full, logged out, timed out
		local lost = standIn("Board Test Dee", 30, 1)
		C.list(lost, "party_cave", 1, now + 500)
		online[lost:getId()] = nil
		local wren = standIn("Board Test Wren", 12, 3)
		C.list(wren, "hunt", 1, now + 500)
		local gone = {}
		for _, g in ipairs(C.expire(now + 600, find)) do gone[g.id] = g.reason end
		SpireTest.eq(gone[lost:getId()], "logout", "a climber who logged out leaves the board")
		SpireTest.eq(C.entries[fern:getId()] ~= nil, true, "Fern's company of 3 of 8 stays listed")
		gone = {}
		for _, g in ipairs(C.expire(now + 500 + C.ENTRY_TIME, find)) do gone[g.id] = g.reason end
		SpireTest.eq(gone[wren:getId()], "time", "after two hours an entry ends")
		local pat = standIn("Board Test Pat", 12, 4)
		local ike = standIn("Board Test Ike", 12, 1)
		C.list(pat, "party_cave", 1, now + 9000)
		for i = 1, 3 do
			C.join(standIn("Board Test Mate" .. i, 12, 2), pat:getId(), now + 9000 + i * 5, find)
		end
		SpireTest.eq(C.partySize(pat), 4, "a party cave company of four")
		gone = {}
		for _, g in ipairs(C.expire(now + 9100, find)) do gone[g.id] = g.reason end
		SpireTest.eq(gone[pat:getId()], "full", "a full company leaves the board")
		SpireTest.eq((C.join(ike, pat:getId(), now + 9200, find)), false, "and nobody joins it")
		-- the Journal and the Hearthgate notice board show who is looking
		local lines = C.lines(find)
		SpireTest.eq(lines[1]:find("Company Board:", 1, true) ~= nil, true, "the board's lines name it")
	end)
	C.newParty = realNew
	C.reset()
	if not ok then
		error(err, 0)
	end
end)

SpireTest.add("Company Board: the people point to it, and the engine's party does what joining needs", function()
	for name in pairs(C.NPC_LINES) do
		local h = npcSays()
		SpireTest.eq(C.npcTalk(nil, h, nil, "where do I find a group?", name), true, name .. " answers about a group")
		SpireTest.eq(h.said:find("!company", 1, true) ~= nil, true, name .. " names the Company Board")
		SpireTest.eq(C.npcTalk(nil, h, nil, "quest", name), false, name .. " leaves other words to the quest talk")
	end
	SpireTest.eq(C.npcTalk(nil, npcSays(), nil, "group", "Guide Pell"), false, "others are not changed")
	SpireTest.eq(Party ~= nil, true, "the engine has parties")
	for _, m in ipairs({ "addInvite", "addMember", "getMembers", "getLeader" }) do
		SpireTest.eq(Party[m] ~= nil, true, "the engine's party can " .. m)
	end
	local _, quests = SpireJournal.quests((function()
		local p = { }
		local kvs = {}
		function p:getId() return 949999 end
		function p:getLevel() return 20 end
		function p:getName() return "Board Test Reader" end
		function p:getAccountId() return 949999 end
		function p:getVocation() return { getBaseId = function() return 2 end } end
		function p:kv() return { scoped = function(_, s) kvs[s] = kvs[s] or {} local t = kvs[s] return { get = function(_, k) return t[k] end, set = function(_, k, v) t[k] = v end, remove = function(_, k) t[k] = nil end } end } end
		function p:getStorageValue() return -1 end
		return p
	end)())
	local shown = false
	for _, l in ipairs(quests) do
		if l:find("Company Board", 1, true) then shown = true end
	end
	SpireTest.eq(shown, true, "the Journal's quests tab shows the Company Board")
	SpireTest.eq(SpireNoticeText():find("Company Board", 1, true) ~= nil, true, "the Hearthgate notice board names it")
end)
