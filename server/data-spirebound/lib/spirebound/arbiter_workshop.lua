-- The Arbiter, version 2, step 6 (roadmap AI2i, takes over AI2c; design
-- docs/superpowers/specs/2026-11-29-arbiter-v2-design.md 5.7; Jay's answer Q125): the workshop, new things from parts
-- the game already has.
--   one-of-a-kind monsters: an existing monster a little above a lone hunter's level, given one or two traits from the
--     list below and a name from a pool written ahead of time (the name checker passes every one), marked (a red skull
--     and a glow), with its own loot plus one more roll and a trophy engraved with its name, the date and its killer.
--     Each name is used once, ever. It leaves after ten minutes. The Hall (website) lists every one, killed or escaped.
--     (Q125's six seasonal monsters with their own art come later, through the art pipeline: AI2i2.)
--   the Arbiter's bounties: short tasks from templates aimed at under-used grounds and the current arc; the pay comes
--     from the economy table (the hunting task's gold for that monster, at most what the balance check allows), moved
--     only by the bounty dial (-20% to +20%).
-- Pure rules first (tests: scripts/spirebound/tests/test_arbiter_workshop.lua). Numbers: Claude's call.

local A = SpireArbiter

A.WORKSHOP = {
	healthTimes = 4, -- a one-of-a-kind has four times its kind's health
	leaves = 10 * 60,
	share = 0.25, -- of the Noticed chance: rarer still
	above = { 1, 6 }, -- its kind's ground starts 1 to 6 levels above the hunter
	trophyItem = 5806, -- a silver goblet (an ordinary decoration), engraved
	bountyHours = 3, -- a bounty runs for three hours
	bountyEvery = 6 * 3600, -- one at a time, a new one at most every six hours
	bountyShare = 0.5, -- half a hunting task's count
}

-- The traits (each changes how the fight plays, never the loot table beyond the extra roll and Gilded's coins)
A.TRAITS = {
	swift = { title = "Swift", text = "moves twice as fast" },
	stoneskin = { title = "Stoneskin", text = "takes half damage" },
	venomous = { title = "Venomous", text = "its blows poison" },
	leeching = { title = "Leeching", text = "heals from the blows it lands" },
	howling = { title = "Howling", text = "calls its pack when first hurt" },
	gilded = { title = "Gilded", text = "carries far more gold" },
}
A.TRAIT_ORDER = { "swift", "stoneskin", "venomous", "leeching", "howling", "gilded" }

-- The name pool (written ahead of time; tools/check_names.py and the helper's self-test check every one). Each is used
-- once, ever: after that it is in the Hall and never comes back.
A.NAME_POOL = {
	"Grimbark the Patient", "Old Saltjaw", "Mother Ashcoat", "Hollowsong", "Rustmane", "Greywhistle", "Thistlecrown",
	"Bramblegut", "the Widow of Reeds", "Cinderpaw", "Mossmouth", "Ninefang", "the Lantern-Eater", "Quillback the Elder",
	"Duskhide", "Ironwhisker", "the Pale Glutton", "Stonegrin", "Marrowtooth", "Briarheart", "Fogtail", "the Ledger-Thief",
	"Coppercoat", "Wretchwing", "Gloamjaw", "Saltbristle", "the Hearth-Hater", "Ashenclaw", "Mirebelly", "Crookhorn",
	"Hushfoot", "Emberback", "the Last Tusk", "Woebramble", "Tallowfang", "Gravelmaw", "Nettlecloak", "the Grey Debt",
	"Splintershank", "Owlfright",
}

-- Pure: the first unused name of the pool (used = { [name] = true }), or nil when the pool is spent
function A.pickName(used, pool)
	for _, n in ipairs(pool or A.NAME_POOL) do
		if not used[n] then
			return n
		end
	end
	return nil
end

-- Pure: one or two traits from a roll (r1, r2 in [0, 1)): the first always, a second when r2 < 0.4
function A.pickTraits(r1, r2)
	local n = #A.TRAIT_ORDER
	local a = A.TRAIT_ORDER[math.floor(r1 * n) + 1]
	local out = { a }
	if r2 < 0.4 then
		local b = A.TRAIT_ORDER[(math.floor(r1 * n) + 1 + math.floor(r2 * 10)) % n + 1]
		if b ~= a then
			table.insert(out, b)
		end
	end
	return out
end

-- Pure: which ground's monster for a hunter of this level: the ground whose band starts 1-6 levels above, nearest
function A.oneOfAKindGround(level, grounds, floor)
	local best, bestD
	for _, g in ipairs(grounds) do
		if A.floorOf(g.id) == (floor or 1) and not g.guarded and g.lo >= level + A.WORKSHOP.above[1] and g.lo <= level + A.WORKSHOP.above[2] then
			local d = g.lo - level
			if not best or d < bestD then
				best, bestD = g, d
			end
		end
	end
	if not best then -- nothing starts above: the hardest ground that still suits the level
		for _, g in ipairs(grounds) do
			if A.floorOf(g.id) == (floor or 1) and not g.guarded and g.hi >= level and (not best or g.lo > best.lo) then
				best = g
			end
		end
	end
	return best
end

-- Pure: the engraving on a one-of-a-kind's trophy
function A.trophyText(name, traits, killer, t)
	local titles = {}
	for _, k in ipairs(traits or {}) do
		table.insert(titles, A.TRAITS[k] and A.TRAITS[k].title or k)
	end
	return string.format("Trophy of %s, the one-of-a-kind (%s). Slain by %s on %s. There will never be another.", name,
		table.concat(titles, ", "), killer, os.date("%d %b %Y", t))
end

-- Pure: a bounty's pay from the economy table. task = { count, gold } (the hunting task for that monster), n = kills
-- asked; the balance check allows task.gold / 0.8 for task.count kills (tasks pay 80% of it: tools/balance.py); the
-- bounty dial moves it -20% to +20%, never above what the check allows.
function A.bountyPay(task, n, dialPercent)
	local max = task.gold / 0.8 * n / task.count
	local pay = task.gold * n / task.count * (1 + (dialPercent or 0) / 100)
	return math.floor(math.min(max, math.max(0, pay)) + 0.5)
end

-- Pure: split a bounty's pay by kills (every contributor gets at least 1 gold); contributions = { [guid] = kills }
function A.bountySplit(total, contributions)
	local sum = 0
	for _, k in pairs(contributions) do
		sum = sum + k
	end
	local out = {}
	if sum == 0 then
		return out
	end
	for g, k in pairs(contributions) do
		out[g] = math.max(1, math.floor(total * k / sum))
	end
	return out
end

-- Database ------------------------------------------------------------------------------------------------------
A.TABLES7 = {
	[[CREATE TABLE IF NOT EXISTS `arbiter_hall` (`name` VARCHAR(64) NOT NULL PRIMARY KEY, `monster` VARCHAR(64) NOT NULL,
		`traits` VARCHAR(64) NOT NULL DEFAULT '', `ground` VARCHAR(32) NOT NULL DEFAULT '', `level` INT NOT NULL DEFAULT 0,
		`at` INT NOT NULL, `outcome` VARCHAR(16) NOT NULL DEFAULT 'walking', `killer` VARCHAR(64) NOT NULL DEFAULT '',
		`ended` INT NOT NULL DEFAULT 0) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4]],
	[[CREATE TABLE IF NOT EXISTS `arbiter_bounties` (`id` INT NOT NULL AUTO_INCREMENT PRIMARY KEY, `at` INT NOT NULL,
		`ground` VARCHAR(32) NOT NULL, `monster` VARCHAR(64) NOT NULL, `wanted` INT NOT NULL, `done` INT NOT NULL DEFAULT 0,
		`pay` INT NOT NULL, `until_time` INT NOT NULL, `status` VARCHAR(16) NOT NULL DEFAULT 'open', `why` VARCHAR(255) NOT NULL DEFAULT '',
		`paid_to` VARCHAR(255) NOT NULL DEFAULT '', KEY (`status`)) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4]],
}

function A.createTables7()
	for _, sql in ipairs(A.TABLES7) do
		db.query((sql:gsub("%s+", " ")))
	end
end

function A.usedNames()
	local used = {}
	local q = db.storeQuery("SELECT `name` FROM `arbiter_hall`")
	if q then
		repeat
			used[Result.getString(q, "name")] = true
		until not Result.next(q)
		Result.free(q)
	end
	return used
end
