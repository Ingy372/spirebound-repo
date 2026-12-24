-- KL1 (2026-12-24, found in the Bullrun Canyon hunts): when a party's leader dies and does not come back, the engine keeps
-- the party without any leader (party:getLeader() is nil). Every task and quest kill of the others then failed with an
-- error and counted for nobody. Real characters: tools/loadtest.py review --only "KL1 died".
local P = SpireProgress

local function stand(id, level, at)
	local s = { id = id, level = level, at = at, msgs = {} }
	function s:getId() return self.id end
	function s:getLevel() return self.level end
	function s:getPosition() return self.at end
	function s:getParty() return self.party end
	function s:sendTextMessage(_, text) table.insert(self.msgs, text) end
	return s
end

SpireTest.add("party kills KL1: with the leader gone, both members left are credited for a task and a quest kill", function()
	local here = Position(1000, 1000, 7)
	local killer, mate, low = stand(920101, 40, here), stand(920102, 42, here), stand(920103, 20, here)
	local party = { getLeader = function() return nil end, getMembers = function() return { killer, mate, low } end }
	killer.party, mate.party, low.party = party, party, party
	local ids = { 920101, 920102, 920103 }
	for _, id in ipairs(ids) do
		P.activeAt[id] = os.time()
	end
	local ok, err = pcall(function()
		for n, key in ipairs({ "task", "quest" }) do
			local dead = { getId = function() return 990000 + n end, getPosition = function() return here end }
			local got = {}
			for _, m in ipairs(P.killCredit(key, killer, dead)) do
				got[m:getId()] = true
			end
			SpireTest.eq(got[920101], true, key .. ": the killer counts")
			SpireTest.eq(got[920102], true, key .. ": the other member counts")
			SpireTest.eq(got[920103], nil, key .. ": the two-thirds rule still holds (level 20 beside a 42)")
		end
	end)
	for _, id in ipairs(ids) do
		P.activeAt[id] = nil
	end
	if not ok then
		error(err, 0)
	end
end)

-- A party that behaves like the engine's (grouping/party.cpp): leaving hands the lead to the first member, a party of one
-- ends; `dead` members are not in the game.
local function engineParty(people)
	local party = { shared = true, members = {}, leader = people[1] }
	function party:getLeader() return self.leader end
	function party:getMembers()
		local out = {}
		for i, m in ipairs(self.members) do out[i] = m end
		return out
	end
	function party:isSharedExperienceActive() return self.shared end
	function party:setSharedExperience(on) self.shared = on end
	function party:disband()
		if self.leader then self.leader.party = nil end
		for _, m in ipairs(self.members) do m.party = nil end
		self.leader, self.members, self.ended = nil, {}, true
	end
	function party:drop(p)
		for i, m in ipairs(self.members) do
			if m == p then table.remove(self.members, i) return true end
		end
	end
	function party:setLeader(p)
		if not self.leader or not self:drop(p) then return false end
		table.insert(self.members, 1, self.leader)
		self.leader = p
		return true
	end
	function party:removeMember(p)
		if not self.leader then return false end
		if self.leader == p and #self.members > 1 then self:setLeader(self.members[1]) end
		self:drop(p)
		p.party = nil
		if self.leader == p or #self.members == 0 then self:disband() end
		return true
	end
	function party:addInvite() return true end
	function party:addMember(p) table.insert(self.members, p) p.party = self return true end
	for i, p in ipairs(people) do
		p.party = party
		if i > 1 then table.insert(party.members, p) end
	end
	return party
end

local function person(id, name)
	local p = stand(id, 30, Position(1000, 1000, 7))
	p.ip, p.name = 1, name
	function p:getGuid() return self.id end
	function p:getName() return self.name end
	function p:getIp() return self.ip end
	return p
end

SpireTest.add("party lead KL1: a leader who is dead and gone hands the lead to the longest-standing member in the game", function()
	local L = SpirePartyLead
	local a, b, c, d = person(920201, "Lead Test Ana"), person(920202, "Lead Test Bo"), person(920203, "Lead Test Cy"), person(920204, "Lead Test Di")
	local out = {} -- who is not in the game
	local realOnline, realNew = L.online, SpireCompany.newParty
	local all = { [a.id] = a, [b.id] = b, [c.id] = c, [d.id] = d }
	L.online = function(id) return not out[id] and all[id] or nil end
	SpireCompany.newParty = function(leader) return engineParty({ leader }) end
	local ok, err = pcall(function()
		local now = 1000000
		-- in the game, with or without a client: nothing changes
		local party = engineParty({ a, b, c })
		a.ip = 0
		SpireTest.eq(L.tidy(party, now), nil, "a leader still standing there without a client keeps the lead")
		SpireTest.eq(party.leader, a, "still Ana")
		-- dead, client closed: at once
		out[a.id] = true
		SpireTest.eq(L.tidy(party, now), b, "Bo, who joined first, leads")
		SpireTest.eq(party.leader == b and #party.members == 1 and party.members[1] == c, true, "Bo leads, Cy follows, Ana is out")
		SpireTest.eq(a.party, nil, "Ana is in no party")
		-- on the death screen: two minutes
		out, a.ip = {}, 1
		party = engineParty({ a, b, c })
		out[a.id] = true
		SpireTest.eq(L.tidy(party, now), nil, "just died, on the death screen: waits")
		SpireTest.eq(L.tidy(party, now + 119), nil, "still waits at 119 s")
		out[a.id] = nil
		SpireTest.eq(L.tidy(party, now + 130), nil, "came back: keeps the lead")
		out[a.id] = true
		SpireTest.eq(L.tidy(party, now + 200), nil, "a second death starts the two minutes again")
		SpireTest.eq(L.tidy(party, now + 320), b, "after two minutes Bo leads")
		-- logged in again: a new character to the engine, in no party
		out = {}
		party = engineParty({ a, b, c })
		local again = person(a.id, a.name)
		all[a.id] = again
		SpireTest.eq(L.tidy(party, now), b, "the old leader logged in anew: Bo leads")
		all[a.id] = a
		-- the first to join is on the death screen too: the next one in the game leads, nobody else is dropped
		party = engineParty({ a, b, c, d })
		out = { [a.id] = true, [b.id] = true }
		a.ip = 0
		SpireTest.eq(L.tidy(party, now), c, "Cy leads while Bo is on the death screen")
		SpireTest.eq(party.leader == c and #party.members == 2 and b.party == party, true, "Bo keeps the place in the party")
		L.since = {}
		-- a member (not the leader) dead and gone keeps shared experience off: out
		out, a.ip = {}, 1
		party = engineParty({ a, b, c })
		out[b.id], b.ip = true, 0
		SpireTest.eq(L.tidy(party, now), nil, "the leader stays")
		SpireTest.eq(party.leader == a and #party.members == 1 and party.members[1] == c, true, "Bo is out, Cy stays")
		-- the leader already out of memory: the party starts again in the same order
		out, b.ip = {}, 1
		party = engineParty({ a, b, c, d })
		party.leader = nil
		SpireTest.eq(L.tidy(party, now), b, "Bo leads the new party")
		SpireTest.eq(party.ended == true and b.party ~= party and b.party.leader == b, true, "a new party, led by Bo")
		SpireTest.eq(#b.party.members == 2 and c.party == b.party and d.party == b.party, true, "with Cy and Di")
		SpireTest.eq(b.party.shared, true, "shared experience as before")
		-- two people, the leader gone: the one left is simply in no party
		party = engineParty({ a, b })
		party.leader = nil
		SpireTest.eq(L.tidy(party, now), nil, "nobody to lead")
		SpireTest.eq(b.party, nil, "Bo is free to join another")
		-- nobody in the game
		party = engineParty({ a, b })
		out = { [a.id] = true, [b.id] = true }
		a.ip = 0
		SpireTest.eq(L.tidy(party, now), nil, "an empty party is left alone")
	end)
	L.online, SpireCompany.newParty, L.since = realOnline, realNew, {}
	if not ok then
		error(err, 0)
	end
end)
