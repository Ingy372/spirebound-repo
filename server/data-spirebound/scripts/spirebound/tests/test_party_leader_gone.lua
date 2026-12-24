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
