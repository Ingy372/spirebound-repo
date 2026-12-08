-- Paid houses: Spire Manor and the estates (DESIGN.md 7.3; spec section 4). Bought in the Spire Shop, owned by the
-- ACCOUNT (shared by its characters), kept across the season reset. The game side is scripts/spirebound/paid_houses.lua.
-- The registry lives in kv "spirebound-paid" (house name -> record), which the season wipe never touches.
--   record = { account, price (coins this purchase cost), grade, boughtAt, season, refundable (true until refunded) }
-- The account side: kv account.<id>.spirebound-paidhouse = { house, refundSeason, deed (a grade or nil) }

SpirePaid = {
	STORE = "spirebound-paid",
	REFUND_SECONDS = 72 * 3600, -- 72 hours to hand a paid house back for all its coins
	QUIET_SECONDS = 60 * 86400, -- no login on the account for 60 days: the house goes back on sale, the account keeps a deed
	PLAQUE_POINT = "estates_plaque", -- the Manor Lane plaque that lists the estates' owners
	-- HB9 (DESIGN.md 7.3): each new floor's manor and estates go on sale 24 hours after the floor opens, at an announced
	-- hour, fixed price, first come. Floor 1's are on sale from launch.
	SALE_DELAY = 24 * 3600,
	SALE_STORE = "spirebound-paid-sale", -- floor -> { announced = true, opened = true } (the two broadcasts, once each)
	TOWNS = { [1] = "Hearthgate", [2] = "Highrest" },
}

-- grade order, for "trade up only to something dearer" and deeds
SpirePaid.GRADES = { estate_garden = 1, estate_town = 2, estate_grand = 3, manor = 4 }

function SpirePaid.registry()
	return kv.scoped(SpirePaid.STORE)
end

function SpirePaid.accountKv(accountId)
	return kv.scoped("account"):scoped(tostring(accountId)):scoped("spirebound-paidhouse")
end

function SpirePaid.record(houseName)
	return SpirePaid.registry():get(houseName)
end

-- Pure: when do floor n's paid houses go on sale? openedAt = when the floor opened (Floors.get(n).openedAt), nil
-- while it is closed. Returns the time (0 = always), or nil while the floor is closed.
function SpirePaid.saleOpensAt(floor, openedAt)
	if (floor or 1) <= 1 then
		return 0
	end
	if not openedAt then
		return nil
	end
	return openedAt + SpirePaid.SALE_DELAY
end

-- Pure: are floor n's paid houses on sale at `now`? Returns ok, why (why: the reason a player is told).
function SpirePaid.onSale(floor, openedAt, now)
	local at = SpirePaid.saleOpensAt(floor, openedAt)
	if not at then
		return false, "That house stands on a floor the tower has not opened yet."
	end
	if now < at then
		local left = at - now
		return false, string.format("That house goes on sale %s (in %d hours %d minutes): 24 hours after its floor opened.",
			os.date("!%Y-%m-%d %H:%M UTC", at), math.floor(left / 3600), math.floor(left % 3600 / 60))
	end
	return true
end

-- Pure: the broadcasts for floor n's sale. rec = the stored { announced, opened }. Returns the text to send now (or
-- nil) and the record to store.
function SpirePaid.saleNews(floor, openedAt, now, rec)
	rec = rec or {}
	local at = SpirePaid.saleOpensAt(floor, openedAt)
	if not at or at == 0 then
		return nil, rec
	end
	local town = SpirePaid.TOWNS[floor] or ("Floor " .. floor .. "'s town")
	if now >= at and not rec.opened then
		rec.opened, rec.announced = true, true
		return string.format("The manor and the estates of %s are on sale now in the Spire Shop (!shop): fixed price, first come. Say !tour at a door to look inside.", town), rec
	end
	if now < at and not rec.announced then
		rec.announced = true
		return string.format("The manor and the estates of %s go on sale in the Spire Shop at %s, 24 hours from the opening of Floor %d. Fixed price, first come; !tour shows them meanwhile.",
			town, os.date("!%Y-%m-%d %H:%M UTC", at), floor), rec
	end
	return nil, rec
end

-- Pure: may this account take this house from the shop? a = {
--   taken = the house already has an owner (the engine's or the registry's),
--   price = this house's coin price, grade = its grade,
--   held = { house, price, grade, floor } the account's current paid house or nil,
--   floor = the floor this house stands on, moveFree = the account has not used this opening's free move (HB9),
--   deed = a grade the account holds a deed for, or nil,
--   coins = the account's Spire Coins }
-- Returns ok, why, cost (coins to take), how = "new" | "tradeup" | "deed" | "move"
function SpirePaid.buyCheck(a)
	if a.taken then
		return false, "That house already has an owner."
	end
	if a.held and a.moveFree and (a.price or 0) == (a.held.price or 0) and (a.floor or 1) > (a.held.floor or 1) then
		return true, nil, 0, "move" -- HB9: the same-price estate on a newly opened floor, free once per opening
	end
	if a.held then
		if (a.price or 0) <= (a.held.price or 0) then
			return false, "Your account already owns " .. a.held.house .. ". You can only trade up to a dearer house (you pay the difference)."
		end
		local cost = a.price - a.held.price
		if (a.coins or 0) < cost then
			return false, string.format("Trading up costs the difference: %d %s. You have %d.", cost, SpireShop.CURRENCY, a.coins or 0)
		end
		return true, nil, cost, "tradeup"
	end
	if a.deed and a.deed == a.grade then
		return true, nil, 0, "deed"
	end
	if (a.coins or 0) < (a.price or 0) then
		return false, string.format("You need %d %s; you have %d.", a.price or 0, SpireShop.CURRENCY, a.coins or 0)
	end
	return true, nil, a.price, "new"
end

-- Pure: may this record be handed back for a refund now? refundSeason = the season the account last used its refund in
function SpirePaid.refundCheck(rec, now, refundSeason, season)
	if not rec then
		return false, "Your account owns no paid house."
	end
	if refundSeason == season then
		return false, "Your account has already used its refund this season."
	end
	if not rec.refundable or (rec.price or 0) <= 0 then
		return false, "This house was not bought with coins this season, so there is nothing to refund."
	end
	if now - (rec.boughtAt or 0) > SpirePaid.REFUND_SECONDS then
		return false, "A paid house can only be handed back within 72 hours of buying it."
	end
	return true
end

-- Pure: has the account been quiet long enough to lose its house? lastLogin = newest login of any of its characters
function SpirePaid.quiet(lastLogin, now)
	return (now - (lastLogin or 0)) >= SpirePaid.QUIET_SECONDS
end

-- Pure: should the season-reset hand-back give this account its house again? (the engine owner is 0 after a wipe)
function SpirePaid.needsRestore(rec, accountId, engineOwnerGuid)
	return rec ~= nil and rec.account == accountId and (engineOwnerGuid or 0) == 0
end

-- Pure: the plaque text from { {house, owner}, ... } (owner nil = for sale); town = the plaque's town
function SpirePaid.plaqueText(rows, town)
	local out = { "The Estates of " .. (town or "Hearthgate") }
	for _, r in ipairs(rows) do
		table.insert(out, string.format("%s: %s", r.house, r.owner or "for sale (say !tour at its door)"))
	end
	return table.concat(out, "\n")
end
