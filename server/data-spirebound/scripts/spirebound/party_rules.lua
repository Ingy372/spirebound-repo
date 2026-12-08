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
