-- Mentor mode (DESIGN.md 6.5 and 7.1, roadmap FB10): shared experience needs the highest level to be no more than 1.5x
-- the lowest (the engine's own rule, Tibia's 2/3). With Mentor mode, which only the party leader can switch on
-- (!mentor on), a high-level player can still bring newer players along:
--   * a mentor is any member above 1.5x the party's lowest level;
--   * a mentor earns no experience at all while it is on, so it cannot be used to power-level oneself;
--   * half of what a mentor would have earned from a kill goes to the newer members within 30 tiles on the same floor,
--     split evenly (never to a character on the mentor's own account);
--   * a party with no mentor shares as before, and the mode ends when the leader leaves or the party breaks up.
-- All numbers are Claude's call (Q172).

SpireMentor = {
	RANGE = 30, -- tiles, as shared experience
	PASS_ON = 0.5, -- the share of a mentor's experience passed on to the newer players
	RATIO = 1.5, -- the shared-experience level rule
	on = {}, -- leader guid -> true
	trace = {}, -- the last few hand-outs, for the test copies
}
local M = SpireMentor

-- Pure: is a member of this level a mentor in a party whose lowest level is `lowest`?
function M.isMentor(level, lowest)
	return level > lowest * M.RATIO
end

-- Pure: each newer member's share of a mentor's experience
function M.share(exp, mentees)
	if mentees <= 0 then
		return 0
	end
	return math.floor(exp * M.PASS_ON / mentees)
end

local function members(party)
	local list = {}
	local leader = party:getLeader()
	if leader then
		table.insert(list, leader)
	end
	for _, p in ipairs(party:getMembers() or {}) do
		table.insert(list, p)
	end
	return list
end

function M.active(party)
	local leader = party and party:getLeader()
	return leader ~= nil and M.on[leader:getGuid()] == true
end

local function lowestOf(list)
	local lowest = math.huge
	for _, p in ipairs(list) do
		lowest = math.min(lowest, p:getLevel())
	end
	return lowest
end

-- The experience hook (lib/spirebound/hooks.lua): a mentor's experience is kept from them and half of it handed on
SpireHooks.xp("mentor", function(player, target, exp, rawExp)
	local party = player:getParty()
	if exp <= 0 or not party or not M.active(party) or (target and target:isPlayer()) then
		return exp
	end
	local list = members(party)
	local lowest = lowestOf(list)
	if not M.isMentor(player:getLevel(), lowest) then
		return exp
	end
	local here = player:getPosition()
	local near = {}
	for _, p in ipairs(list) do
		local q = p:getPosition()
		if p ~= player and not M.isMentor(p:getLevel(), lowest) and p:getAccountId() ~= player:getAccountId()
			and q.z == here.z and math.max(math.abs(q.x - here.x), math.abs(q.y - here.y)) <= M.RANGE then
			table.insert(near, p)
		end
	end
	local each = M.share(exp, #near)
	for _, p in ipairs(near) do
		if each > 0 then
			p:addExperience(each, true)
		end
	end
	table.insert(M.trace, 1, { mentor = player:getName(), kept = exp, each = each, to = #near })
	M.trace[6] = nil
	return 0
end)

local function tell(party, text)
	for _, p in ipairs(members(party)) do
		p:sendTextMessage(MESSAGE_EVENT_ADVANCE, text)
	end
end

local cmd = TalkAction("!mentor")
function cmd.onSay(player, words, param)
	local party = player:getParty()
	local want = (param or ""):lower():match("^%s*(%a*)")
	if not party then
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Mentor mode is for parties: form one first, then its leader can say !mentor on.")
		return true
	end
	local leader = party:getLeader()
	if want == "on" or want == "off" then
		if leader ~= player then
			player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Only the party leader can switch Mentor mode.")
			return true
		end
		M.on[player:getGuid()] = (want == "on") or nil
		if want == "on" then
			tell(party, "Mentor mode is on. Anyone above 1.5 times the lowest level in the party earns no experience; half of what they would have earned goes to the newer players within 30 tiles.")
		else
			tell(party, "Mentor mode is off. Experience is shared as usual.")
		end
		logger.info("[Spirebound] Mentor mode {} for {}'s party", want, player:getName())
		return true
	end
	if M.active(party) then
		local list = members(party)
		local lowest = lowestOf(list)
		local names = {}
		for _, p in ipairs(list) do
			if M.isMentor(p:getLevel(), lowest) then
				table.insert(names, p:getName())
			end
		end
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format("Mentor mode is on. Mentors (no experience for them): %s.",
			#names > 0 and table.concat(names, ", ") or "nobody"))
	else
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Mentor mode is off. The party leader can say !mentor on.")
	end
	return true
end
cmd:separator(" ")
cmd:groupType("normal")
cmd:register()

-- the mode belongs to the leader: it ends when they leave the party or the party breaks up
local leave = EventCallback("SpireMentorLeave")
function leave.partyOnLeave(party, player)
	if party:getLeader() == player then
		M.on[player:getGuid()] = nil
	end
	return true
end
leave:register()

local disband = EventCallback("SpireMentorDisband")
function disband.partyOnDisband(party)
	local leader = party:getLeader()
	if leader then
		M.on[leader:getGuid()] = nil
	end
	return true
end
disband:register()
