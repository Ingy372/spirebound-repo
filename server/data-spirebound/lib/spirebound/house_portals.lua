-- House portals: one system for every house tier (DESIGN.md 7.5; docs/superpowers/specs/2026-11-28-housing-design.md 2).
-- Jay, 2026-11-28: "all house can get a single teleport ... estates get 2-4 portals, and the manors get 6-9 portals."
-- "gold houses get no free relocations. they have to use pay from the start. in the beginning make it a small fee and by
-- change 3-4 it should really start to hurt the pocket. they do get a free relocation upon a new floor opening."
-- The rules here are pure (in-game tests call them); the game side is scripts/spirebound/house_portals.lua.
-- Each house's tier and portal pads come from the map (HouseInfo in world_points.lua, written by tools/mapgen.py).

SpirePortals = {
	STORE = "spirebound-portals", -- house id -> record (kept across seasons for paid houses; counters carry a season stamp)
	-- Floor 1 manor 6, +1 every third floor, 9 on Floor 10 (spec 2)
	MANOR_PORTALS = { 6, 6, 7, 7, 7, 8, 8, 8, 9, 9 },
	COUNT = { room = 1, house = 1, guest_house = 1, mansion = 1, grand_mansion = 1, estate_garden = 2, estate_town = 3, estate_grand = 4 },
	FREE_MOVES = { room = 0, house = 0, guest_house = 0, mansion = 0, grand_mansion = 0, estate_garden = 2, estate_town = 2, estate_grand = 2, manor = 2 },
	GUESTS = { room = 1, house = 2, guest_house = 2, mansion = 4, grand_mansion = 4, estate_garden = 4, estate_town = 4, estate_grand = 4, manor = 10 },
	PAID = { estate_garden = true, estate_town = true, estate_grand = true, manor = true },
	BOSS_DOOR_DISTANCE = 20,
	PAD_ITEM = 1949, -- the blue "magic forcefield" (Jay: the pink one means a boss teleport); maps/estates.py
	PAD_AID = 59910, -- its action id (scripts/spirebound/house_portals.lua steps you through)
	RECALL_SECONDS = 3, -- the manor's recall from a hunting-ground gate: stand still this long, out of a fight
	GATE_RADIUS = 4, -- how close to a ground's gate the recall works
}

-- Which floor a position is on: the floors' own areas (Floors.at), as every other check reads them. (Exploit review
-- 2026-12-23: "x / 1000" read Floor 3 as 2 and Floor 5 as 3 once the floors above 2 sat at x 2400 and up, so a
-- portal there had no level gate and paid a lower floor's fee.)
function SpirePortals.floorAt(pos)
	local f = Floors and Floors.at and Floors.at(pos) or 0
	if f > 0 then
		return f
	end
	return math.max(1, math.floor(pos.x / 1000))
end

function SpirePortals.info(houseId)
	return (HouseInfo or {})[houseId] or {}
end

-- "house" | "mansion" | "grand_mansion" | "estate_garden" | "estate_town" | "estate_grand" | "manor"
function SpirePortals.tierOf(houseId)
	return SpirePortals.info(houseId).tier or "house"
end

function SpirePortals.isPaid(tier)
	return SpirePortals.PAID[tier] == true
end

function SpirePortals.count(tier, floor)
	if tier == "manor" then
		return SpirePortals.MANOR_PORTALS[floor or 1] or 6
	end
	return SpirePortals.COUNT[tier] or 1
end

function SpirePortals.freeMoves(tier)
	return SpirePortals.FREE_MOVES[tier] or 0
end

function SpirePortals.guestLimit(tier)
	return SpirePortals.GUESTS[tier] or 2
end

-- A fresh record, or the old one with its counters reset when the season changed (targets stay: a paid house keeps
-- its portals across a season). ownerKey = "a<account>" for a paid house, "g<guid>" for a gold one: a new owner always
-- starts with unset portals.
function SpirePortals.normalise(rec, season, ownerKey)
	if not rec or rec.ownerKey ~= ownerKey then
		rec = { ownerKey = ownerKey }
	end
	rec.t = rec.t or {}
	if rec.season ~= season then
		rec.season, rec.free, rec.paid = season, {}, {}
	end
	rec.free, rec.paid, rec.opening = rec.free or {}, rec.paid or {}, rec.opening or {}
	return rec
end

-- Pure: what pointing portal i somewhere new costs. latestOpening = the number of the newest floor the tower has
-- opened (1 at launch: no bonus yet). Returns cost (gold), kind = "first" | "free" | "opening" | "paid".
function SpirePortals.moveCost(rec, i, tier, floor, latestOpening)
	local k = tostring(i)
	if not rec.t[k] then
		return 0, "first"
	end
	if (rec.free[k] or 0) < SpirePortals.freeMoves(tier) then
		return 0, "free"
	end
	if (latestOpening or 1) > 1 and (rec.opening[k] or 1) < latestOpening then
		return 0, "opening"
	end
	local fees = (SpireLadder and SpireLadder.FEES[floor or 1]) or SpireLadder.FEES[1]
	local n = (rec.paid[k] or 0) + 1
	return fees[math.min(n, #fees)], "paid"
end

-- Pure: count the move once it has happened (only after the gold was taken)
function SpirePortals.noteMove(rec, i, kind, pos, latestOpening)
	local k = tostring(i)
	if kind == "free" then
		rec.free[k] = (rec.free[k] or 0) + 1
	elseif kind == "opening" then
		rec.opening[k] = latestOpening
	elseif kind == "paid" then
		rec.paid[k] = (rec.paid[k] or 0) + 1
	elseif kind == "first" then
		rec.opening[k] = latestOpening -- a portal set after an opening has nothing to catch up on
	end
	rec.t[k] = { x = pos.x, y = pos.y, z = pos.z }
end

-- Pure: may a portal point here? a = { zone, nearBoss, secret, house, labyrinth, tutorial, partyCave, inFight }
function SpirePortals.targetAllowed(a)
	if a.inFight then
		return false, "You can't set a portal in a fight."
	end
	if a.zone == "bossroom" or a.zone == "deadzone" or a.zone == "contested" or a.zone == "arena" or a.zone == "siege" then
		return false, "A portal can't reach boss rooms, arenas, Contested ground or Deadzones."
	end
	if a.tutorial then
		return false, "A portal can't reach the Arrival Yard."
	end
	if a.partyCave then
		return false, "A portal can't reach into a party cave."
	end
	if a.labyrinth then
		return false, "A portal can't reach into a labyrinth."
	end
	if a.nearBoss then
		return false, "Too close to a floor boss: a portal must stay " .. SpirePortals.BOSS_DOOR_DISTANCE .. " tiles from its door."
	end
	if a.secret then
		return false, "Secrets can't be portal targets."
	end
	if a.house then
		return false, "Choose a spot outside of houses."
	end
	return true
end

-- Pure: may this player step through? a = { isOwner, guestRank (1.. or nil), limit, inFight, reached (floor reached),
-- targetFloor, levelOk (has the level for the hunting ground the target is in), touring }
function SpirePortals.mayUse(a)
	if a.touring then
		return false, "Visitors on a tour can't use the portals."
	end
	if a.inFight then
		return false, "You can't use a portal right after a fight."
	end
	-- Jay, 2026-12-23, Q192 (d): the floor and the level hold for everyone, the owner's account too (a paid house counts
	-- every character of its account as an owner, so a level 1 alt stepped onto a high ground)
	if a.isOwner then
		if (a.reached or 1) < (a.targetFloor or 1) then
			return false, "This portal leads to a floor you haven't reached yet."
		end
		if a.levelOk == false then
			return false, "This portal leads to a hunting ground above your level."
		end
		return true
	end
	if not a.guestRank or a.guestRank < 1 then -- (no place on the list yet)
		return false, "Only the owner and invited guests may use this portal."
	end
	if a.guestRank > a.limit then
		return false, "This house's portals take the first " .. (a.limit == 1 and "guest" or a.limit .. " guests") .. " on its guest list; you are number " .. a.guestRank .. "."
	end
	if (a.reached or 1) < (a.targetFloor or 1) then
		return false, "This portal leads to a floor you haven't reached yet."
	end
	if a.levelOk == false then
		return false, "This portal leads to a hunting ground above your level."
	end
	return true
end

-- Pure: a guest's place among a house's portal guests. lists = { subowners text, guests text }, skip = names that count
-- as the owner (the owner's account). Open House's "*" never counts. Returns rank or nil.
function SpirePortals.guestRank(name, lists, skip)
	local seen, n = {}, 0
	for _, text in ipairs(lists) do
		for line in (text or ""):gmatch("[^\n]+") do
			local who = line:gsub("^%s+", ""):gsub("%s+$", "")
			local low = who:lower()
			if who ~= "" and who ~= "*" and not who:find("^#") and not seen[low] and not (skip or {})[low] then
				seen[low] = true
				n = n + 1
				if low == name:lower() then
					return n
				end
			end
		end
	end
	return nil
end

-- Pure: the manor's recall from a hunting-ground gate. a = { isOwner, nearGate, inFight, moved }
function SpirePortals.recallCheck(a)
	if not a.isOwner then
		return false, "Only Spire Manor's owner can be recalled home."
	end
	if not a.nearGate then
		return false, "The recall works at a hunting ground's gate."
	end
	if a.inFight then
		return false, "You can't be recalled in a fight."
	end
	if a.moved then
		return false, "You moved: the recall needs " .. SpirePortals.RECALL_SECONDS .. " seconds standing still."
	end
	return true
end

-- One line per portal for !portal: "1: Burrow Hills gate (1240, 1199, 7) - next move free"
function SpirePortals.lines(rec, tier, floor, latestOpening)
	local out = {}
	for i = 1, SpirePortals.count(tier, floor) do
		local t = rec.t[tostring(i)]
		local cost, kind = SpirePortals.moveCost(rec, i, tier, floor, latestOpening)
		local next = kind == "first" and "setting it is free" or (cost == 0 and "next move free" or ("next move " .. cost .. " gold"))
		table.insert(out, string.format("Portal %d: %s - %s", i, t and string.format("(%d, %d, %d)", t.x, t.y, t.z) or "not set", next))
	end
	return out
end
