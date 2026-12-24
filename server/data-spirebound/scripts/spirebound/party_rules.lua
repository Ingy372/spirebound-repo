-- Party size cap (DESIGN.md 7.1, 9.4): up to 8 members including the leader, so a large-group ground fits in one party.
SPIRE_PARTY_MAX = 8

-- Members now (the leader and those who joined; the joiner is not one yet when this runs), counted from the member
-- list itself. Floor 2 third walk (2026-12-08): on the live server every join after the first was refused as "full" in
-- a party of two; Canary's getMemberCount reads the same list, so a refusal logs both counts to show what it saw.
function SpirePartyCount(party)
	local members = party:getMembers() or {}
	return #members + (party:getLeader() and 1 or 0)
end

local join = EventCallback("SpirePartyCap")
function join.partyOnJoin(party, player)
	local n = SpirePartyCount(party)
	if n + 1 > SPIRE_PARTY_MAX then
		logger.info("[party] {} refused: {} in the party (getMemberCount {})", player:getName(), n, tostring(party:getMemberCount()))
		player:sendCancelMessage("That party is full (" .. SPIRE_PARTY_MAX .. " players).")
		return false
	end
	return true
end
join:register()

-- KL1 (2026-12-24, found in the Bullrun Canyon hunts): on a logout the engine hands a party's lead to the member who
-- joined first. A character who DIES and does not come back (client closed on the death screen, or gone before the death)
-- never logs out for the engine: they stay in the party, lead it, and keep everyone's shared experience off; some minutes
-- later the leader is forgotten altogether and nobody can even leave. This looks every few seconds and lets such a
-- character leave the party the way a logout does. Someone still sitting on the death screen gets two minutes first.
SpirePartyLead = {
	EVERY = 10, -- seconds between looks
	DEATH_SCREEN = 120, -- seconds a dead character may take to press Ok before the party goes on without them
	since = {}, -- player guid -> os.time() they were first seen dead with the client still open
}
local PL = SpirePartyLead

-- The character in the game with this id, or nil (tests replace it)
function PL.online(id)
	return Player(id)
end

-- Has this party member dropped out for good? (A player who logs in again is a new character to the engine, in no party.)
function PL.gone(member, party, now)
	local guid = member:getGuid()
	local here = PL.online(member:getId())
	if here and here:getParty() == party then
		PL.since[guid] = nil
		return false
	end
	if here or member:getIp() == 0 then
		PL.since[guid] = nil
		return true
	end
	PL.since[guid] = PL.since[guid] or now
	if now - PL.since[guid] < PL.DEATH_SCREEN then
		return false
	end
	PL.since[guid] = nil
	return true
end

-- The leader is out of the engine's memory: no member can leave, join or share. Start the party again, same order.
function PL.rebuild(party, members)
	local shared = party:isSharedExperienceActive()
	party:disband()
	if #members < 2 then
		return nil
	end
	local new = SpireCompany.newParty(members[1])
	if not new then
		return nil
	end
	for i = 2, #members do
		new:addInvite(members[i])
		new:addMember(members[i])
	end
	new:setSharedExperience(shared)
	return members[1]
end

-- Put one party right. Returns the new leader when the lead changed hands.
function PL.tidy(party, now)
	local leader = party:getLeader()
	local lost = leader ~= nil and PL.gone(leader, party, now)
	local here, away = {}, {}
	for _, m in ipairs(party:getMembers() or {}) do -- in the order they joined
		if PL.gone(m, party, now) then
			table.insert(away, m)
		elseif PL.online(m:getId()) then
			table.insert(here, m)
		end
	end
	if not leader then
		local heir = PL.rebuild(party, here)
		logger.info("[party] a party without a leader: {}", heir and heir:getName() .. " leads it now" or "ended, one player left")
		return heir
	end
	if lost and #here == 0 then
		return nil -- nobody in the game to lead it
	end
	for _, m in ipairs(away) do
		party:removeMember(m)
	end
	if not lost then
		return nil
	end
	local first = party:getMembers()[1]
	if first and first:getId() ~= here[1]:getId() then -- the first to join is on the death screen: the next one leads
		SpireMentor.on[leader:getGuid()] = nil -- (the mode ends with its leader, as on a logout)
		party:setLeader(here[1])
	end
	party:removeMember(leader) -- the engine's own way: hands on the lead, tells everyone, shares again
	logger.info("[party] {} is dead and gone, {} leads the party", leader:getName(), here[1]:getName())
	return here[1]
end

function PL.look(players, now)
	local seen = {}
	for _, p in ipairs(players) do
		local party = p:getParty()
		if party and not seen[p:getId()] then
			for _, m in ipairs(party:getMembers() or {}) do
				seen[m:getId()] = true
			end
			PL.tidy(party, now)
		end
	end
end

local look = GlobalEvent("SpirePartyLead")
function look.onThink()
	PL.look(Game.getPlayers(), os.time())
	return true
end
look:interval(PL.EVERY * 1000)
look:register()
