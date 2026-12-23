-- Roadmap FB7 (Q56): the Fortune Hall is closed in Season 1 by one switch, SpireHouses.FORTUNE_HALL_ENABLED
-- (lib/spirebound/houses.lua). These call the functions behind !fortune and !dice (scripts/spirebound/houses.lua) in a
-- real house, with stand-in players. The commands typed by a real character are tried by tools/beta_check.py ("BT1
-- fortune").

local CLOSED = "The Fortune Hall is closed this season."
local HOST, GUEST = 978001, 978002

local function person(guid, pos, bank)
	local p = { bank = bank, msgs = {}, said = {} }
	function p:getGuid() return guid end
	function p:getName() return "Fortune Test " .. guid end
	function p:getPosition() return pos end
	function p:sendCancelMessage(m) table.insert(self.msgs, m) end
	function p:sendTextMessage(_, m) table.insert(self.msgs, m) end
	function p:say(m) table.insert(self.said, m) end
	function p:getBankBalance() return self.bank end
	function p:setBankBalance(v) self.bank = v end
	function p:removeMoneyBank(c)
		if self.bank < c then
			return false
		end
		self.bank = self.bank - c
		return true
	end
	return p
end

local function last(p)
	return p.msgs[#p.msgs]
end

-- Runs fn(house, pos, store, key) with the switch as given, in a house nobody owns whose license costs gold. The switch,
-- the house's hall record and the two lookups are put back even when a check fails.
local function withHall(open, fn)
	local house
	for _, h in ipairs(Game.getHouses()) do
		if h:getOwnerGuid() == 0 and not SpireShop.SHOP_HOUSES[h:getName()] and SpireHouses.licenseCost(h) > 0 and #h:getTiles() > 0 then
			house = h
			break
		end
	end
	if not house then
		error("no free house to test in")
	end
	local store = kv.scoped("spirebound-fortune")
	local license, taken = "license_" .. house:getId(), "taken_" .. house:getId()
	local oldLicense, oldTaken = store:get(license), store:get(taken)
	local wasOpen, isOwner, findPlayer = SpireHouses.FORTUNE_HALL_ENABLED, SpirePaid.isOwner, Player
	store:remove(license)
	store:remove(taken)
	SpireHouses.FORTUNE_HALL_ENABLED = open
	SpirePaid.isOwner = function(player) return player:getGuid() == HOST end
	local ok, err = pcall(fn, house, house:getTiles()[1]:getPosition(), store, license, taken)
	SpireHouses.FORTUNE_HALL_ENABLED, SpirePaid.isOwner, Player = wasOpen, isOwner, findPlayer
	if oldLicense then store:set(license, oldLicense) else store:remove(license) end
	if oldTaken then store:set(taken, oldTaken) else store:remove(taken) end
	if not ok then
		error(err, 0)
	end
end

SpireTest.add("Fortune Hall: closed for Season 1", function()
	SpireTest.eq(SpireHouses.FORTUNE_HALL_ENABLED, false, "the one switch is off")
end)

SpireTest.add("Fortune Hall closed: !fortune and !dice refuse, take no gold, and keep a license already held", function()
	withHall(false, function(house, pos, store, license, taken)
		local host, guest = person(HOST, pos, 1000000), person(GUEST, pos, 1000000)
		SpireHouses.sayFortune(host)
		SpireTest.eq(last(host), CLOSED, "!fortune license refuses")
		SpireTest.eq(host.bank, 1000000, "no gold taken for a license")
		SpireTest.eq(store:get(license), nil, "no license given")
		-- a hall licensed before (the house has no owner, so its owner's number is 0), its host online
		store:set(license, 0)
		Player = function() return host end
		for _, bet in ipairs({ "100 high", "100 low", "spire token high", "" }) do
			SpireHouses.sayDice(guest, bet)
			SpireTest.eq(last(guest), CLOSED, "!dice " .. bet .. " refuses")
		end
		SpireTest.eq(guest.bank, 1000000, "the guest's gold stays")
		SpireTest.eq(host.bank, 1000000, "the host's gold stays")
		SpireTest.eq(#guest.said, 0, "no dice rolled")
		SpireTest.eq(store:get(taken), nil, "no bet written down")
		SpireTest.eq(store:get(license), 0, "the license already held is kept")
	end)
end)

SpireTest.add("Fortune Hall open: !fortune sells the license and !dice moves the bet, as before", function()
	withHall(true, function(house, pos, store, license, taken)
		local cost = SpireHouses.licenseCost(house)
		local host, guest = person(HOST, pos, cost - 1), person(GUEST, pos, 5000)
		SpireHouses.sayDice(guest, "1000 high")
		SpireTest.eq(last(guest), "You need to be inside a licensed Fortune Hall.", "no license, no dice")
		SpireHouses.sayFortune(host)
		SpireTest.eq(last(host), "A Fortune Hall license costs " .. cost .. " gold here.", "too poor for the license")
		host.bank = cost + 5000
		SpireHouses.sayFortune(host)
		SpireTest.eq(host.bank, 5000, "the license is paid for")
		SpireTest.eq(store:get(license), HOST, "and held")
		SpireHouses.sayFortune(host)
		SpireTest.eq(last(host), "Your house is already a Fortune Hall.", "never sold twice")
		SpireTest.eq(host.bank, 5000, "nor paid twice")
		store:set(license, 0) -- the house has no owner, so its owner's number is 0
		Player = function() return host end
		SpireHouses.sayDice(guest, "1000 high")
		SpireTest.eq(#guest.said, 1, "the dice are rolled")
		SpireTest.eq(guest.bank == 5900 or guest.bank == 4000, true, "the guest wins 900 or loses 1,000")
		SpireTest.eq(guest.bank + host.bank, 9900, "and the hall's cut of 100 is destroyed")
		SpireTest.eq(#(store:get(taken) or {}), 1, "the bet counts towards the hall's hour")
	end)
end)

SpireTest.add("Fortune Hall: !house and the manor's page offer the license only while it is open", function()
	for _, open in ipairs({ false, true }) do
		withHall(open, function(house)
			for what, lines in pairs({ ["!house"] = SpireHouseTier.lines(house), ["!manor"] = SpireManor.lines() }) do
				local offered = table.concat(lines, "\n"):find("Fortune Hall", 1, true) ~= nil
				SpireTest.eq(offered, open, what .. " with the hall " .. (open and "open" or "closed"))
			end
		end)
	end
end)

SpireTest.add("Fortune Hall: the Journal's Commands tab is told to leave !dice and !fortune out while it is closed", function()
	local was = SpireHouses.FORTUNE_HALL_ENABLED
	SpireHouses.FORTUNE_HALL_ENABLED = false
	local off = SpireJournal.closedCommands()
	SpireHouses.FORTUNE_HALL_ENABLED = true
	local on = SpireJournal.closedCommands()
	SpireHouses.FORTUNE_HALL_ENABLED = was
	SpireTest.eq(table.concat(off, " "), "!dice !fortune", "closed: both are named")
	SpireTest.eq(#on, 0, "open: none is")
end)
