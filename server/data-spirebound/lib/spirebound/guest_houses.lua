-- Spire Manor's two guest houses (housing design section 9; Jay, 2026-11-28: "spire manor should also include 2 full guest
-- houses that are located on the ground. the owner of spire manor can decide to rent them out for in game money or use
-- them as extra room and decoration"). Pure rules; the game side is scripts/spirebound/guest_houses.lua.
--   keep: the guest house is part of the manor (its owner owns it; the manor's guests may use it)
--   let:  `!manor let <1|2> <weekly gold>` lists it on the town board; a tenant says `!rent` at its door. It counts as the
--         tenant's one gold house (one portal, gold-house rules) and the tenant can't enter the manor itself.
-- Rent is capped at twice a big house's weekly rent on that floor; 15% of each payment is destroyed, the rest goes to the
-- manor owner's bank. The owner ends a let with 7 days' notice; a tenant who misses rent gets 7 days' grace. Tenancies
-- end at the season reset.

SpireGuest = {
	STORE = "spirebound-guesthouse", -- n -> { mode, rent, tenant, nextDue, graceUntil, noticeEnds, season }
	HOUSES = { 98, 29 }, -- guest house 1 and 2 (maps/hearthgate_plan.py GUEST_HOUSES)
	WEEK = 7 * 86400,
	NOTICE = 7 * 86400,
	GRACE = 7 * 86400,
	CUT = 0.15, -- destroyed from each payment (a gold sink)
	CAP_TIMES = 2, -- the rent cap: twice a big house's weekly rent on the floor
	DOOR_REACH = 3,
}

-- Pure: the most a guest house may be let for, a week, on this floor
function SpireGuest.cap(floor)
	local g = (SpireLadder.GRADES[floor or 1] or SpireLadder.GRADES[1]).big
	return SpireGuest.CAP_TIMES * g.rent
end

-- Pure: may the owner let it for this much? rec = the guest house's record
function SpireGuest.letCheck(rec, rent, floor, isOwner)
	if not isOwner then
		return false, "Only Spire Manor's owner can let its guest houses."
	end
	if rec.tenant then
		return false, "It already has a tenant. Say !manor keep <1|2> to give them 7 days' notice."
	end
	if not rent or rent < 1 then
		return false, "Say !manor let <1|2> <weekly gold>."
	end
	if rent > SpireGuest.cap(floor) then
		return false, "A guest house may be let for at most " .. SpireGuest.cap(floor) .. " gold a week (twice a big house's rent)."
	end
	return true
end

-- Pure: may this player rent it? a = { mode, tenant, hasGoldHouse, isManorAccount, bank, rent }
function SpireGuest.rentCheck(a)
	if a.mode ~= "let" then
		return false, "This guest house is not to let."
	end
	if a.tenant then
		return false, "This guest house already has a tenant."
	end
	if a.isManorAccount then
		return false, "It belongs to your account's manor already: say !manor keep to use it yourself."
	end
	if a.hasGoldHouse then
		return false, "A guest house counts as your one gold house, and you have one already."
	end
	if (a.bank or 0) < a.rent then
		return false, "The first week's rent is " .. a.rent .. " gold (bank or backpack)."
	end
	return true
end

-- Pure: how a payment splits: destroyed, to the owner
function SpireGuest.split(rent)
	local burned = math.floor(rent * SpireGuest.CUT + 0.5)
	return burned, rent - burned
end

-- Pure: what happens to a let on its weekly look. rec, now, paid (did the rent come in?) ->
-- "ok" | "due" (take the rent now) | "grace" (missed: grace runs) | "evict" | "notice_over"
function SpireGuest.tick(rec, now)
	if not rec.tenant then
		return "ok"
	end
	if rec.noticeEnds and now >= rec.noticeEnds then
		return "notice_over"
	end
	if rec.graceUntil and now >= rec.graceUntil then
		return "evict"
	end
	if rec.nextDue and now >= rec.nextDue then
		return "due"
	end
	return "ok"
end

-- Pure: a fresh record, or the old one reset for a new season (tenancies end at the season reset)
function SpireGuest.normalise(rec, season)
	if not rec or rec.season ~= season then
		return { mode = "keep", season = season }
	end
	return rec
end

-- Pure: the town board's lines for guest houses to let. lets = { { n, rent }, ... }
function SpireGuest.boardLines(lets)
	if #lets == 0 then
		return nil
	end
	local out = { "To let at Spire Manor:" }
	for _, l in ipairs(lets) do
		table.insert(out, string.format("  Manor Guest House %d: %d gold a week (say !rent at its door)", l.n, l.rent))
	end
	return out
end
