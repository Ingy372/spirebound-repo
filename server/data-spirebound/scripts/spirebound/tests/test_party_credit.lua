-- QA23 (Q140): task and quest kills count for a party member only when they would share the experience (level within
-- two thirds of the party's highest, active in the last minute). Real characters: tools/loadtest.py review --only QA23.
local P = SpireProgress

local function stand(id, level)
	local s = { id = id, level = level }
	function s:getId() return self.id end
	function s:getLevel() return self.level end
	function s:getParty() return self.party end
	return s
end

SpireTest.add("party credit QA23: only members who would share the experience count a task or quest kill", function()
	local now = 1000000
	SpireTest.eq(P.wouldShare(30, 30, now - 5, now), true, "same level, active 5 s ago: counts")
	SpireTest.eq(P.wouldShare(20, 30, now - 5, now), true, "level 20 beside a 30 (two thirds): counts")
	SpireTest.eq(P.wouldShare(19, 30, now - 5, now), false, "level 19 beside a 30: does not")
	SpireTest.eq(P.wouldShare(30, 30, now - 61, now), false, "idle for over a minute: does not")
	SpireTest.eq(P.wouldShare(30, 30, nil, now), false, "never active: does not")
	local lead, mate, low, idle = stand(920001, 30), stand(920002, 30), stand(920003, 10), stand(920004, 30)
	local party = { getLeader = function() return lead end, getMembers = function() return { mate, low, idle } end }
	for _, s in ipairs({ lead, mate, low, idle }) do
		s.party = party
	end
	local saved = { P.activeAt[920001], P.activeAt[920002], P.activeAt[920003], P.activeAt[920004] }
	P.activeAt[920002], P.activeAt[920003], P.activeAt[920004] = now - 3, now - 3, now - 300
	P.activeAt[920001] = nil -- the killer counts whatever its time stamp says
	local got = {}
	for _, m in ipairs(P.fairSharers(lead, { lead, mate, low, idle }, now)) do
		got[m:getId()] = true
	end
	SpireTest.eq(got[920001] == true, true, "the killer counts")
	SpireTest.eq(got[920002] == true, true, "an active member of the same level counts")
	SpireTest.eq(got[920003] == nil, true, "an active level 10 in a level 30's party does not")
	SpireTest.eq(got[920004] == nil, true, "an idle member does not")
	P.activeAt[920001], P.activeAt[920002], P.activeAt[920003], P.activeAt[920004] = saved[1], saved[2], saved[3], saved[4]
	SpireTest.eq(P.FAIR_SHARE.task and P.FAIR_SHARE.quest, true, "the rule covers hunting tasks and kill quests")
end)
