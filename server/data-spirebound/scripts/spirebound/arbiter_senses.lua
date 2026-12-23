-- The Arbiter's ledger, more senses (roadmap AI2d3, 2026-12-22, after AI2d2): ground chests opened per ground, rent
-- labelled in gold out (houses, inn rooms, a hand-over's week of rent), a daily count of owned and empty houses per
-- tier and hamlet, spell unlocks and rank-ups per spell, companions hired (counted by companions.lua itself) and riddles
-- bought from Vesper. Every one is heard from the system's own functions, wrapped at startup: those files are untouched.
-- Read by tools/arbiter/arbiter.py --report. Played check: tools/arbiter/arbiter_play.py moresenses.

local A = SpireArbiter

local function now()
	return os.time()
end

A.TABLES9 = {
	[[CREATE TABLE IF NOT EXISTS `arbiter_houses` (`day` INT NOT NULL, `floor` TINYINT NOT NULL, `tier` VARCHAR(24) NOT NULL,
		`place` VARCHAR(48) NOT NULL, `owned` INT NOT NULL DEFAULT 0, `empty` INT NOT NULL DEFAULT 0,
		PRIMARY KEY (`day`, `floor`, `tier`, `place`)) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4]],
}

-- Pure: the hamlet (or street) a house belongs to, from its name: "Watchside 12" -> "Watchside"
function A.placeOfHouse(name)
	local s = tostring(name or ""):gsub("%s*,.*$", ""):gsub("%s+[%d]+[a-z]?$", "")
	return s ~= "" and s or "?"
end

-- Pure: rent's label by the house's tier
function A.rentLabel(tier)
	return tier == "room" and "rent: inn rooms" or "rent: houses"
end

-- Today's houses, owned and empty, per floor, tier and hamlet (written over today's rows)
function A.snapshotHouses(t)
	local rows = {}
	for _, h in ipairs(Game.getHouses()) do
		local tier = SpirePortals and SpirePortals.tierOf(h:getId()) or "house"
		local floor = SpirePortals and SpirePortals.floorAt(h:getExitPosition()) or 1
		local key = floor .. "|" .. tier .. "|" .. A.placeOfHouse(h:getName())
		local r = rows[key] or { floor = floor, tier = tier, place = A.placeOfHouse(h:getName()), owned = 0, empty = 0 }
		rows[key] = r
		if h:getOwnerGuid() > 0 then
			r.owned = r.owned + 1
		else
			r.empty = r.empty + 1
		end
	end
	local d, n = A.day(t), 0
	-- today's count is written whole: rows grouped another way earlier today (a floor read differently before a fix,
	-- 2026-12-23) must not stay beside the new ones and count those houses twice
	db.query("DELETE FROM `arbiter_houses` WHERE `day` = " .. d)
	for _, r in pairs(rows) do
		db.query(string.format("REPLACE INTO `arbiter_houses` (`day`, `floor`, `tier`, `place`, `owned`, `empty`) VALUES (%d, %d, %s, %s, %d, %d)",
			d, r.floor, db.escapeString(r.tier), db.escapeString(r.place:sub(1, 48)), r.owned, r.empty))
		n = n + 1
	end
	return n
end

-- run fn with a label for the gold it takes through Player.removeMoneyBank (the ledger's "services" otherwise)
local function labelled(tbl, name, label)
	local orig = tbl and tbl[name]
	if type(orig) ~= "function" then
		return
	end
	tbl[name] = function(...)
		local before = A.moneyLabel
		A.moneyLabel = type(label) == "function" and label(...) or label
		local r = { pcall(orig, ...) }
		A.moneyLabel = before
		if not r[1] then
			error(r[2], 0)
		end
		return (table.unpack or unpack)(r, 2)
	end
end

local function listen()
	-- ground chests: the claim says which kind (first or the daily refill); the gold that follows says where
	A.listen(SpireChests, "claim", function(kind)
		A.chestKind, A.chestAt = kind, now()
	end)
	A.listen(SpireGive, "gold", function(_, player)
		if A.chestKind and A.chestAt == now() and type(player) == "userdata" then -- the chest's gold, in the same moment
			A.noteContent(now(), "chest_opened", (A.groundAt(player:getPosition()) or "?") .. (A.chestKind == "first" and " (first)" or ""))
		end
		A.chestKind = nil
	end)
	-- rent: the weekly rent is taken in SpireHouseRent.tick, one house at a time (each asked its rent just before)
	if House and type(House.getRent) == "function" and not A.rentWrapped then
		A.rentWrapped = true
		local getRent = House.getRent
		House.getRent = function(self)
			A.rentHouse = self
			return getRent(self)
		end
	end
	local step = SpireHouseRent and SpireHouseRent.step
	if step then
		SpireHouseRent.step = function(...)
			local rec, what, take = step(...)
			if what == "paid" and (take or 0) > 0 then
				local h = A.rentHouse
				local tier = h and SpirePortals.tierOf(h:getId()) or "house"
				pcall(A.noteMoney, now(), "out", A.rentLabel(tier), take)
			end
			return rec, what, take
		end
	end
	-- a house or inn room handed over in a trade: its new owner pays a week's rent (Player.removeMoneyBank)
	labelled(SpireHouseRent, "onAccept", "rent: hand-overs")
	-- companions: the hire's gold (companions.lua counts the hire in the ledger itself)
	labelled(SpireCompanions, "hire", "companions")
	-- spells: an unlock (the moment a new spell is learned) and a rank-up (casts in real fights)
	A.listen(SpireSpells, "unlockMoment", function(_, player, row)
		if type(row) == "table" and row.name then
			A.noteContent(now(), "spell_unlocked", row.name)
		end
	end)
	local count = SpireSpells and SpireSpells.countCast
	if count then
		SpireSpells.countCast = function(player, row, n)
			local before = SpireRanks.of(player, row)
			local rank = count(player, row, n)
			if type(rank) == "number" and rank > before then
				pcall(A.noteContent, now(), "spell_rank", string.format("%s rank %d", row.name, rank))
			end
			return rank
		end
	end
	-- riddles bought from Vesper (the gold is noted by broker.lua; the floor only: a secret's name stays out of the ledger)
	A.listen(SpireBroker, "buy", function(ok, player)
		if ok and type(player) == "userdata" then
			A.noteContent(now(), "riddle_bought", "floor " .. tostring(SpireBroker.floorOf(player)))
		end
	end)
end

-- the daily house count rides on the ledger's 5-minute flush
local flush = A.flush
function A.flush(t)
	flush(t)
	local ok, err = pcall(A.snapshotHouses, math.min(t, now()))
	if not ok then
		logger.error("[Spirebound] Arbiter house count failed: {}", tostring(err))
	end
end

local startup = GlobalEvent("SpireArbiterSensesStartup")
function startup.onStartup()
	for _, sql in ipairs(A.TABLES9) do
		db.query((sql:gsub("%s+", " ")))
	end
	listen()
	return true
end
startup:register()
