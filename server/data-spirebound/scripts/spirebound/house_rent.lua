-- CR7 (2026-12-22): a gold house (or inn room) that changes hands through the trade window costs its new owner one week
-- of rent. The engine (Canary 3.6.1, House::setOwner) starts every new owner on a fresh paid week and clears the rent
-- warnings, so two characters could hand a room or house back and forth once a week and never pay rent; a house whose
-- rent was overdue could also be saved from eviction by handing it to a second character. The new owner pays for the
-- week the engine gives them, so a hand-over always costs what owning does. Bought with !buyhouse the first week stays
-- covered by the price, as before.
SpireHouseRent = SpireHouseRent or {}
SpireHouseRent.CHECK_MS = 400 -- after the trade, check the house really changed hands; give the rent back if not

-- Pure: the house name in a house transfer document's description, or nil
function SpireHouseRent.nameIn(description)
	return description and description:match("house transfer document for '(.+)'%.") or nil
end

local function findHouse(name)
	for _, h in ipairs(Game.getHouses()) do
		if h:getName() == name then
			return h
		end
	end
end

-- The house a traded item hands over, or nil
function SpireHouseRent.houseOf(item)
	if not item then
		return nil
	end
	local ok, desc = pcall(function() return item:getAttribute(ITEM_ATTRIBUTE_DESCRIPTION) end)
	local name = ok and type(desc) == "string" and SpireHouseRent.nameIn(desc)
	return name and findHouse(name) or nil
end

-- A trade is about to go through: if it hands over a house, its new owner pays a week's rent now (refused when they
-- can't). Returns false to stop the trade.
function SpireHouseRent.onAccept(player, target, item, targetItem)
	for _, side in ipairs({ { house = SpireHouseRent.houseOf(item), to = target, from = player }, { house = SpireHouseRent.houseOf(targetItem), to = player, from = target } }) do
		local house, buyer = side.house, side.to
		if house then
			local rent = house:getRent()
			if rent > 0 then
				if not buyer:removeMoneyBank(rent) then
					local why = string.format("%s comes with its rent: the new owner pays a week's rent (%d gold) when it changes hands, and %s does not have it.", house:getName(), rent, buyer:getName())
					buyer:sendCancelMessage(why)
					side.from:sendCancelMessage(why)
					return false
				end
				buyer:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format("A week's rent for %s (%d gold) was paid as it changed hands.", house:getName(), rent))
				logger.info("[Spirebound] house rent: {} paid {} gold taking {} from {}", buyer:getName(), rent, house:getName(), side.from:getName())
				local bid, guid, hid = buyer:getId(), buyer:getGuid(), house:getId()
				addEvent(function()
					local h = House(hid)
					if h and h:getOwnerGuid() ~= guid and not h:hasNewOwnership() then -- the trade failed after all
						local p = Player(bid)
						if p then
							p:setBankBalance(p:getBankBalance() + rent)
							p:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format("The trade did not go through: the %d gold rent for %s is back in your bank.", rent, h:getName()))
						end
					end
				end, SpireHouseRent.CHECK_MS)
			end
		end
	end
	return true
end

local accept = EventCallback("SpireHouseTradeRent")
function accept.playerOnTradeAccept(player, target, item, targetItem)
	return SpireHouseRent.onAccept(player, target, item, targetItem)
end
accept:register()

-- The weekly rent itself (DESIGN.md 7.3: "weekly rent"). Canary 3.6.1 saves each house's paid-until time and rent
-- warnings but never reads them back (IOMapSerialize::loadHouseInfo selects neither, and House::setOwner then starts a
-- fresh paid week): every restart gave every house another free week and wiped its warnings, so with the server
-- restarted more often than weekly no rent was ever charged (seen on the CR7 test copy: a room six warnings behind came
-- back from a restart with no warnings and seven days paid). The rent is kept here instead, in the KV store, the way
-- Tibia keeps it: a week at a time from the bank, and when the bank can't pay, a warning a day for seven days, then the
-- house is lost and what was inside goes to the owner's depot (the engine does that part). A new owner's first week is
-- covered (by the price, or by the rent paid at a hand-over). Houses with no rent (the paid estates and Spire Manor, the
-- manor's guest houses) are never touched.
SpireHouseRent.STORE = "spirebound-rent"
SpireHouseRent.WEEK = 7 * 24 * 3600
SpireHouseRent.DAY = 24 * 3600
SpireHouseRent.WARNINGS = 7 -- warnings before the house is lost (Tibia's seven days)
SpireHouseRent.TICK_MS = 3600 * 1000
SpireHouseRent.NOTICE = 3 * 24 * 3600 -- the owner is told this long before the week's rent is due
SpireHouseRent.WHERE = "Rent is taken from your bank account: put gold in it with any banker."

-- Pure: one rent check of one house. rec = the stored record or nil; owner = the owner's guid; bank = the owner's bank.
-- Returns the new record, what happened ("new", "none", "paid", "warn", "lost") and the gold to take.
function SpireHouseRent.step(rec, owner, now, rent, bank)
	if not rec or rec.owner ~= owner then
		return { owner = owner, paidUntil = now + SpireHouseRent.WEEK, warnings = 0 }, "new", 0
	end
	if rent <= 0 or now < rec.paidUntil then
		return rec, "none", 0
	end
	if bank >= rent then
		-- Jay, 2026-12-23, Q192 (e): the week runs from the day it was due, so rent paid late buys no extra days
		-- (later than the warnings allow only when the server was off that long: then the week starts now, never
		-- several weeks charged back to back; inside the warnings the week owed is the one charged)
		local due = rec.paidUntil or now
		local longest = ((SpireHouseRent.WARNINGS or 7) + 2) * SpireHouseRent.DAY
		local untilT = now - due > longest and now + SpireHouseRent.WEEK or due + SpireHouseRent.WEEK
		return { owner = owner, paidUntil = math.max(untilT, now + 1), warnings = 0 }, "paid", rent
	end
	if rec.lastWarn and now - rec.lastWarn < SpireHouseRent.DAY then
		return rec, "none", 0
	end
	if (rec.warnings or 0) >= SpireHouseRent.WARNINGS then
		return nil, "lost", 0
	end
	return { owner = owner, paidUntil = rec.paidUntil, warnings = (rec.warnings or 0) + 1, lastWarn = now }, "warn", 0
end

local function tell(guid, text)
	local p = Player(guid)
	if p then
		p:sendTextMessage(MESSAGE_EVENT_ADVANCE, text)
	else -- told at the next login
		local s = kv.scoped(SpireHouseRent.STORE):scoped("told")
		local list = s:get(tostring(guid)) or {}
		list[#list + 1] = text
		s:set(tostring(guid), list)
	end
end

local function bankOf(guid)
	local p = Player(guid)
	if p then
		return p:getBankBalance(), p
	end
	local q = db.storeQuery("SELECT `balance` FROM `players` WHERE `id` = " .. guid)
	local b = q and Result.getNumber(q, "balance") or 0
	if q then
		Result.free(q)
	end
	return b, nil
end

-- Pure: whether to tell the owner the rent is coming (once a week, in the last NOTICE seconds before it is due).
function SpireHouseRent.noticeDue(rec, now)
	return rec ~= nil and rec.paidUntil > now and rec.paidUntil - now <= SpireHouseRent.NOTICE and rec.noticed ~= rec.paidUntil
end

-- Tells an online owner the rent is coming, once a week; marks rec (the caller saves it). True when told.
function SpireHouseRent.notice(player, h, rec, now)
	if not SpireHouseRent.noticeDue(rec, now) then
		return false
	end
	rec.noticed = rec.paidUntil
	local days = math.max(1, math.floor((rec.paidUntil - now) / SpireHouseRent.DAY + 0.5))
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format("The week's rent for %s (%d gold) is due in about %d day%s. %s",
		h:getName(), h:getRent(), days, days == 1 and "" or "s", SpireHouseRent.WHERE))
	return true
end

-- One pass over every house. Returns { paid = n, warned = n, lost = n }.
function SpireHouseRent.tick(now)
	now = now or os.time()
	local store = kv.scoped(SpireHouseRent.STORE)
	local done = { paid = 0, warned = 0, lost = 0 }
	for _, h in ipairs(Game.getHouses()) do
		local key, owner, rent = tostring(h:getId()), h:getOwnerGuid(), h:getRent()
		if owner == 0 or rent <= 0 then
			if store:get(key) then
				store:remove(key)
			end
		else
			local bank, online = bankOf(owner)
			local rec, what, take = SpireHouseRent.step(store:get(key), owner, now, rent, bank)
			if what == "paid" then
				if online then
					online:setBankBalance(online:getBankBalance() - take)
				else
					db.query("UPDATE `players` SET `balance` = `balance` - " .. take .. " WHERE `id` = " .. owner .. " AND `balance` >= " .. take)
				end
				done.paid = done.paid + 1
				tell(owner, string.format("The week's rent for %s (%d gold) was paid from your bank account. The next is due in 7 days.", h:getName(), take))
			elseif what == "warn" then
				done.warned = done.warned + 1
				tell(owner, string.format("The rent for %s (%d gold) is due and your bank account can't pay it: warning %d of %d. Rent is taken from your bank account: put the gold in it with any banker, or the house is lost and what is inside goes to your depot.",
					h:getName(), rent, rec.warnings, SpireHouseRent.WARNINGS))
			elseif what == "lost" then
				done.lost = done.lost + 1
				logger.info("[Spirebound] house rent: {} lost (owner {}), the rent unpaid after {} warnings", h:getName(), owner, SpireHouseRent.WARNINGS)
				h:setHouseOwner(0) -- the engine sends what was inside to the owner's depot
				tell(owner, string.format("You lost %s: its rent went unpaid for a week after the last warning. What was inside is in your depot.", h:getName()))
			end
			if rec and online and what ~= "lost" then
				SpireHouseRent.notice(online, h, rec, now)
			end
			if rec then
				store:set(key, rec)
			else
				store:remove(key)
			end
		end
	end
	return done
end

local rentTick = GlobalEvent("SpireHouseRentTick")
function rentTick.onThink(interval)
	SpireHouseRent.tick(os.time())
	return true
end
rentTick:interval(SpireHouseRent.TICK_MS)
rentTick:register()

local rentStart = GlobalEvent("SpireHouseRentStart")
function rentStart.onStartup()
	addEvent(function()
		local d = SpireHouseRent.tick(os.time())
		logger.info("[Spirebound] house rent at start-up: {} paid, {} warned, {} lost", d.paid, d.warned, d.lost)
	end, 30 * 1000)
	return true
end
rentStart:register()

local rentLogin = CreatureEvent("SpireHouseRentLogin")
function rentLogin.onLogin(player)
	local h = player:getHouse()
	if h and h:getRent() > 0 then -- the coming rent, a few days ahead (after the other login lines)
		local pid, hid = player:getId(), h:getId()
		addEvent(function()
			local p, house = Player(pid), House(hid)
			local store = kv.scoped(SpireHouseRent.STORE)
			local rec = house and store:get(tostring(hid))
			if p and rec and rec.owner == p:getGuid() and SpireHouseRent.notice(p, house, rec, os.time()) then
				store:set(tostring(hid), rec)
			end
		end, 4000)
	end
	local s = kv.scoped(SpireHouseRent.STORE):scoped("told")
	local list = s:get(tostring(player:getGuid()))
	if list then
		s:remove(tostring(player:getGuid()))
		local pid = player:getId()
		addEvent(function()
			local p = Player(pid)
			for _, text in ipairs(p and list or {}) do
				p:sendTextMessage(MESSAGE_EVENT_ADVANCE, text)
			end
		end, 2000)
	end
	return true
end
rentLogin:register()
