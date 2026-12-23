-- AI3: Vesper sells riddles (lib/spirebound/broker.lua). The price, the one-a-day limit, never a found, held, public
-- or other-floor secret, the gold leaving the bank and the riddle landing in the Journal; and what her AI talk may see.
local B = SpireBroker

local function S(id, floor, tier, hint)
	return { id = id, floor = floor, tier = tier, name = "Test " .. id, hint = hint }
end

-- A stand-in character: its own key-value store, a bank, a place on Floor 1
local function standIn(name)
	local stores = {}
	local p = { name = name, bank = 0 }
	function p:kv()
		return { scoped = function(_, scope)
			stores[scope] = stores[scope] or {}
			local t = stores[scope]
			return { get = function(_, k) return t[k] end, set = function(_, k, v) t[k] = v end, remove = function(_, k) t[k] = nil end }
		end }
	end
	function p:getName() return self.name end
	function p:getGuid() return 990001 end
	function p:getBankBalance() return self.bank end
	function p:setBankBalance(v) self.bank = v end
	function p:getPosition() return Position(1100, 1200, 7) end
	return p
end

SpireTest.add("broker AI3: half the payout, only unfound, unheld, unsold secrets of the buyer's floor", function()
	local small, large = S("t1", 1, "small", "A riddle."), S("t2", 1, "large", "Another riddle.")
	SpireTest.eq(B.price(small), SpireSecrets.payout(small) / 2, "half of what selling pays")
	SpireTest.eq(B.price(large), 3000, "a large Floor 1 secret: 6,000 sold, 3,000 bought")
	SpireTest.eq(B.price(S("t3", 2, "medium", "x")), 3500, "Floor 2 medium: 7,000 sold")
	local list = { small, large, S("t4", 2, "small", "Floor two."), S("t5", 1, "small", "Found."), S("t6", 1, "small", "Held."),
		S("t7", 1, "small", "Sold."), S("t8", 1, "small", nil) }
	local offers = B.offers(list, 1, function(id) return id == "t5" end, function(id) return id == "t6" end,
		function(id) return id == "t7" and "Bo" or nil end)
	local ids = {}
	for _, s in ipairs(offers) do table.insert(ids, s.id) end
	SpireTest.eq(table.concat(ids, ","), "t1,t2", "never found, held, sold, riddle-less or another floor's")
	SpireTest.eq(B.byName(list, "  the TEST t2 "), large, "names match loosely")
	SpireTest.eq(B.byName(list, "Wolf Copse"), nil, "no such secret")
end)

SpireTest.add("broker AI3: the sale's checks and her lines never tell that a secret exists", function()
	local s = S("t1", 1, "small", "A riddle.")
	local base = { secret = s, floor = 1, bank = 10000, boughtToday = 0 }
	local function with(over)
		local r = {}
		for k, v in pairs(base) do r[k] = v end
		for k, v in pairs(over) do r[k] = v end
		return r
	end
	SpireTest.eq(select(1, B.check(base)), true, "a sale")
	local unknown = select(2, B.check(with({ secret = false })))
	SpireTest.eq(select(2, B.check(with({ floor = 2 }))), unknown, "another floor's secret sounds like no secret at all")
	SpireTest.eq(select(2, B.check(with({ secret = S("t9", 1, "small", "") }))), unknown, "one with no riddle too")
	SpireTest.eq(select(1, B.check(with({ found = true }))), false, "found already")
	SpireTest.eq(select(1, B.check(with({ held = true }))), false, "held already")
	SpireTest.eq(select(1, B.check(with({ publicBy = "Bo" }))), false, "sold already")
	SpireTest.eq(select(2, B.check(with({ boughtToday = 1 }))), "One riddle a day, climber. Come back tomorrow.", "one a day")
	SpireTest.eq(select(1, B.check(with({ bank = 749 }))), false, "not enough in the bank")
	SpireTest.eq(select(1, B.check(with({ bank = 750 }))), true, "exactly enough")
	local line = B.offerLine({ s }, 0)
	SpireTest.eq(line, "Riddles, one a day, the gold from your bank: Test t1 (750 gold). Say {buy} and the name.", "the offer")
	SpireTest.eq(line:find("A riddle", 1, true), nil, "the offer never shows the riddle before it is bought")
	for _, l in ipairs(B.IDLE) do
		SpireTest.eq(l:find("%d") == nil and l:lower():find("north") == nil, true, "a fixed line names nothing")
	end
end)

SpireTest.add("broker AI3: the AI sees names, floors, sellers and prices, never a riddle or a place", function()
	local s = S("t1", 1, "small", "Where the grey ones run together.")
	local c = B.context({ name = "Ana|x", lang = "pt", floor = 1, found = { "Inn Smith" },
		board = { { name = "Gate Balcony", floor = 1, by = "Bo", hint = "A stair that leads nowhere." } }, offers = { s }, boughtToday = 0 })
	SpireTest.eq(c, "LANG|pt\nNAME|Ana x\nFLOOR|1\nFOUND|Inn Smith\nBOARD|Gate Balcony|1|Bo\nOFFER|Test t1|750\nBOUGHT_TODAY|0", "context")
	SpireTest.eq(c:find("grey ones", 1, true) == nil and c:find("leads nowhere", 1, true) == nil, true, "no riddle text")
	SpireTest.eq(B.context({ name = "Ana", floor = 1, reached = 2 }):find("REACHED|2", 1, true) ~= nil, true, "how far they climbed")
	SpireTest.eq(B.mayKnow(1, 1), true, "Floor 1 secrets for everyone")
	SpireTest.eq(B.mayKnow(2, 1), false, "a floor not reached stays hidden (Jay, 2026-12-23)")
	SpireTest.eq(B.mayKnow(2, 2) and B.mayKnow(1, 3) and not B.mayKnow(3, 2), true, "up to the floor reached")
	SpireTest.eq(B.aliveFrom("1000:1", 1020), true, "bridge awake")
	SpireTest.eq(B.aliveFrom("1000:0", 1001), false, "bridge says asleep (no key, the cap)")
	SpireTest.eq(B.aliveFrom("1000:1", 1031), false, "bridge silent too long")
	SpireTest.eq(B.aliveFrom(nil, 1), false, "never ran")
end)

SpireTest.add("broker AI3: buying a riddle charges the bank, fills the Journal, and counts for the day", function()
	local p = standIn("Broker Tester")
	local offers = B.offersFor(p)
	if #offers == 0 then
		error("no Floor 1 secret left to offer (all sold on this database?)")
	end
	local s = offers[1]
	local price = B.price(s)
	local keepSave = SpireSave and SpireSave.now
	if SpireSave then SpireSave.now = function() end end
	local ok, line = B.buy(p, s.name, 1800000000)
	SpireTest.eq(ok, false, "no gold in the bank")
	p.bank = price * 3
	ok, line = B.buy(p, s.name:upper(), 1800000000)
	SpireTest.eq(ok, true, line)
	SpireTest.eq(p.bank, price * 2, "the price left the bank")
	SpireTest.eq(SpireSecrets.holdsRiddle(p, s.id), true, "the riddle is held, as a bottle's is")
	SpireTest.eq(line:find(s.hint, 1, true) ~= nil, true, "she says the riddle")
	SpireTest.eq(SpireSecrets.hasFound(p, s.id), false, "buying is not finding")
	local _, rows = SpireJournal.secrets(p)
	local shown = false
	for _, r in ipairs(rows) do
		if r:find(s.hint, 1, true) then shown = true end
	end
	SpireTest.eq(shown, true, "the Journal shows the riddle")
	SpireTest.eq(#B.offersFor(p) < #offers, true, "a held riddle is not offered again")
	local second = B.offersFor(p)[1]
	if second then
		ok, line = B.buy(p, second.name, 1800000000 + 60)
		SpireTest.eq(line, "One riddle a day, climber. Come back tomorrow.", "one a day")
		SpireTest.eq(p.bank, price * 2, "nothing charged")
		p.bank = 100000
		SpireTest.eq(select(1, B.buy(p, second.name, 1800000000 + 86400)), true, "tomorrow she sells again")
	end
	if SpireSave then SpireSave.now = keepSave end
end)
