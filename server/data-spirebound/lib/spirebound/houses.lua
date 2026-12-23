-- Houses that do things (DESIGN.md 7.3 - 7.5). Roadmap phase 3.
SpireHouses = {
	-- The Fortune Hall's ONE switch (roadmap FB7). Off for Season 1: Jay, 2026-12-08, took Q56's recommendation (no
	-- gambling with gold until a professional has been asked). Off: !fortune and !dice refuse, !house and !manor do not
	-- offer the license, the wiki leaves it out. The rooms and the code stay, and a license already held is kept.
	-- tools/beta_check.py fails while it is true.
	FORTUNE_HALL_ENABLED = false,
	HEAD_START = 60 * 60, -- credited first-clear players get one hour to buy in the new floor's town
	DICE_MAX_BET = 1000000,
	DICE_CUT = 0.05, -- the hall keeps 5%, destroyed (gold sink)
	OPEN_HOUSE_TIME = 2 * 3600, -- an ordinary house (each tier's own: lib/spirebound/house_tiers.lua)
	floorTown = { [2] = 3 }, -- floor -> town id whose district opens with it
}

-- Head start ------------------------------------------------------------
local function hs()
	return kv.scoped("spirebound-headstart")
end

function SpireHouses.startHeadStart(townId, creditNames, districtSize, now)
	hs():set(tostring(townId), { untilTime = now + SpireHouses.HEAD_START, credited = creditNames, cap = math.ceil(districtSize / 2), sold = 0 })
end

-- Pure: may `name` buy now? rec = head start record or nil
function SpireHouses.headStartAllows(rec, name, now)
	if not rec or now >= rec.untilTime then
		return true
	end
	if rec.sold >= rec.cap then
		return false, "The head-start houses are all taken. The district opens to everyone within the hour."
	end
	for _, n in ipairs(rec.credited or {}) do
		if n == name then
			return true
		end
	end
	return false, "This district is reserved for the floor's first clearers for one hour."
end

function SpireHouses.headStartRecord(townId)
	return hs():get(tostring(townId))
end

function SpireHouses.noteHeadStartSale(townId)
	local rec = hs():get(tostring(townId))
	if rec and os.time() < rec.untilTime then
		rec.sold = rec.sold + 1
		hs():set(tostring(townId), rec)
	end
end

-- House portals: lib/spirebound/house_portals.lua (one system for every tier, 2026-11-28)

-- Summoning Circle: every summon shares the per-character boss lock of the private hall (DESIGN.md 7.5)
function SpireHouses.circleLockCheck(lockedAt, now)
	if lockedAt and now - lockedAt < SpireBoss.LOCKOUT then
		local h = math.ceil((SpireBoss.LOCKOUT - (now - lockedAt)) / 3600)
		return false, "You fought this floor's boss privately less than 20 hours ago (" .. h .. " h left). A house never gives more kills than the open world."
	end
	return true
end

-- Fortune Hall license: 8 hours of the floor's income (house_ladder.lua); free in Spire Manor
function SpireHouses.licenseCost(house)
	if SpireHouseTier.of(house).freeLicense then
		return 0
	end
	local floor = SpirePortals.floorAt(house:getExitPosition())
	return SpireLadder.LICENSE[floor] or SpireLadder.LICENSE[1]
end

-- Open House (R16): the owner's real guest list is kept and put back, even across a restart; once a day per house
SpireHouses.OPEN_HOUSE_COOLDOWN = 24 * 3600

-- Pure: may this house open again? lastOpened = time it last opened (or nil)
function SpireHouses.openHouseAllowed(lastOpened, now)
	if lastOpened and now - lastOpened < SpireHouses.OPEN_HOUSE_COOLDOWN then
		return false, math.ceil((SpireHouses.OPEN_HOUSE_COOLDOWN - (now - lastOpened)) / 3600)
	end
	return true
end

-- Pure: is a spot inside a labyrinth? labs = list of positions of labyrinth points
SpireHouses.LABYRINTH_RADIUS = 30
function SpireHouses.inLabyrinth(pos, labs)
	for _, p in ipairs(labs) do
		if p.z == pos.z and math.max(math.abs(p.x - pos.x), math.abs(p.y - pos.y)) <= SpireHouses.LABYRINTH_RADIUS then
			return true
		end
	end
	return false
end

-- Fortune Hall dice ------------------------------------------------------
-- Roadmap R10: both sides put the bet in the pot; the winner takes the pot less 5%, and the 5% is destroyed
-- (before, the host simply paid less when losing, so the cut stayed with the host). Each hall may take at most
-- HALL_HOURLY gold of bets an hour, so a host can't run an unlimited gold-laundering table.
SpireHouses.HALL_HOURLY = 500000

-- Pure: who gets what. Returns player change, host change, gold destroyed.
function SpireHouses.settleDice(bet, playerWins)
	local pot = bet * 2
	local cut = math.floor(pot * SpireHouses.DICE_CUT)
	if playerWins then
		return pot - cut - bet, -bet, cut
	end
	return -bet, pot - cut - bet, cut
end

-- Pure: may this hall take another bet of `amount`? taken = { {time, amount}, ... } in the last hour
function SpireHouses.hallHasRoom(taken, amount, now)
	local sum = 0
	for _, t in ipairs(taken or {}) do
		if now - t[1] < 3600 then
			sum = sum + t[2]
		end
	end
	return sum + amount <= SpireHouses.HALL_HOURLY, SpireHouses.HALL_HOURLY - sum
end

-- Pure: payout to a winning bettor and the destroyed cut
function SpireHouses.dicePayout(bet)
	local gross = bet * 2
	local cut = math.floor(gross * SpireHouses.DICE_CUT)
	return gross - cut, cut
end

-- Pure: high = 4-6, low = 1-3
function SpireHouses.diceWins(call, roll)
	if call == "high" then
		return roll >= 4
	end
	return roll <= 3
end

-- Relist announcements (roadmap 3.1b) ------------------------------------
-- Pure: which houses were owned in `before` (id -> true) but are free in `now` (id -> true if owned)?
function SpireHouses.freedHouses(before, now)
	local freed = {}
	for id, _ in pairs(before or {}) do
		if not now[id] then
			table.insert(freed, id)
		end
	end
	table.sort(freed)
	return freed
end

-- Pure: the announcement text for freed houses (names = list of "House (Town)"), nil if none
function SpireHouses.relistText(names)
	if #names == 0 then
		return nil
	end
	if #names <= 3 then
		return "Back on the market: " .. table.concat(names, ", ") .. ". Say !buyhouse at the door."
	end
	return string.format("%d houses are back on the market, including %s. Say !buyhouse at the door.", #names, table.concat({ names[1], names[2], names[3] }, ", "))
end

-- Construction kits and house fixtures (roadmap 3.5) ---------------------
-- Our own kit: the exercise dummy (Canary's house dummy). Furniture kits use the stock construction_kits action.
SpireHouses.KITS = { [23398] = 28559 }
-- Furniture kits the stock action builds (used to check Season Path rewards and the Housewright's shop)
SpireHouses.FURNITURE_KITS = {}
for id = 2775, 2812 do
	SpireHouses.FURNITURE_KITS[id] = true
end
SpireHouses.MANNEQUIN_SLOTS = 3
SpireHouses.POND_BAIT_BASE = 5

-- Pure: may a kit be built here? onFloor = not in a container; houseAccess = owner/subowner of the house on that tile
function SpireHouses.canBuild(kitId, onFloor, isHouseTile, houseAccess)
	if not SpireHouses.KITS[kitId] then
		return false, "This is not a construction kit."
	end
	if not onFloor then
		return false, "Put the kit on the floor of your house first."
	end
	if not isHouseTile then
		return false, "You can only build this inside a house."
	end
	if not houseAccess then
		return false, "Only the owner or a subowner can build here."
	end
	return true
end

-- Pure: trophy hall lines from { [boss] = { first = time, kills = n } }
function SpireHouses.trophyLines(trophies)
	local list = {}
	for boss, t in pairs(trophies or {}) do
		table.insert(list, { boss = boss, first = t.first or 0, kills = t.kills or 1 })
	end
	table.sort(list, function(a, b) return a.first < b.first end)
	local out = {}
	for i, t in ipairs(list) do
		out[i] = string.format("%s - first beaten %s, %d time%s", t.boss, os.date("%Y-%m-%d", t.first), t.kills, t.kills == 1 and "" or "s")
	end
	return out
end

-- Pure: daily bait from the pond: 5 worms + 1 per fish kind stocked (max 20). lastDay = day number last collected
function SpireHouses.pondBait(kinds, lastDay, today)
	if lastDay == today then
		return 0
	end
	return math.min(20, SpireHouses.POND_BAIT_BASE + (kinds or 0))
end

-- R10c: houses cost more on higher floors (prices per tile: lib/spirebound/house_prices.lua, from tools/balance.py)
function SpireHouses.floorOfTown(townId)
	for floor, town in pairs(SpireHouses.floorTown or {}) do
		if town == townId then
			return floor
		end
	end
	return 1
end

-- Pure: the price of a house whose engine price is `enginePrice` (the engine charges 1,000 gold a tile)
function SpireHouses.priceFor(enginePrice, floor)
	local per = (SpireHouses.PRICE_PER_TILE or {})[floor] or 1000
	return math.floor(enginePrice / 1000 * per + 0.5)
end

-- The gold price of a house: gold mansions from the housing ladder (house_ladder.lua), every other gold house by its
-- tiles (Floor 1: 1,000 a tile). DESIGN.md 7.3.
SpireHouses.ROOM_WEEKS = 4 -- Jay, 2026-12-23, Q189 (B): an inn room costs four weeks' rent to take, not its tiles

function SpireHouses.housePrice(house)
	local floor = SpireHouses.floorOfTown(house:getTown():getId())
	local tier = SpirePortals.tierOf(house:getId())
	if tier == "room" then
		return SpireHouses.ROOM_WEEKS * house:getRent()
	end
	local grade = (SpireLadder.GRADES[floor] or SpireLadder.GRADES[1])[tier]
	if (tier == "mansion" or tier == "grand_mansion") and grade then
		return grade.buy
	end
	return SpireHouses.priceFor(house:getPrice(), floor)
end
