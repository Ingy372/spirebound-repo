-- Server -> Spirebound client messages (extended opcode, JSON). Client side: client/modules/game_spirebound.
-- Messages: {t="floor", n, name} {t="difficulty", mode, name} {t="skills", family, list={...}} {t="cast", name, cd}
SpireClient = { OPCODE = 210, CLIENT_VERSION = 5 } -- CLIENT_VERSION: see scripts/spirebound/client_version.lua

local function encode(v)
	local t = type(v)
	if t == "table" then
		if #v > 0 or next(v) == nil then
			local parts = {}
			for _, x in ipairs(v) do
				table.insert(parts, encode(x))
			end
			return "[" .. table.concat(parts, ",") .. "]"
		end
		local parts = {}
		for k, x in pairs(v) do
			table.insert(parts, string.format("%q:%s", tostring(k), encode(x)))
		end
		table.sort(parts)
		return "{" .. table.concat(parts, ",") .. "}"
	elseif t == "string" then
		return '"' .. v:gsub('[%c"\\]', function(c)
			return string.format("\\u%04x", c:byte())
		end) .. '"'
	elseif t == "number" then
		return tostring(v)
	elseif t == "boolean" then
		return v and "true" or "false"
	end
	return "null"
end
SpireClient.encode = encode

function SpireClient.send(player, msg)
	return player:sendExtendedOpcode(SpireClient.OPCODE, encode(msg))
end

-- Which floor is a position on? (coordinate plan: maps/layout_floor1.py)
Floors.areas = {
	{ floor = 1, x1 = 1000, y1 = 1000, x2 = 1399, y2 = 1399 },
	-- MW8 (the cave walk, 2026-12-23): two Floor 1 places lie just outside that square and were labelled "floor 0":
	-- the Oathroom's hall, built in a free corner east of it on level 10 (maps/floor1_story.py tries x 1420-1560,
	-- y 1020-1180), and one row of a level-8 cave on the south edge (y 1400)
	{ floor = 1, x1 = 1400, y1 = 1000, x2 = 1599, y2 = 1199 },
	{ floor = 1, x1 = 1000, y1 = 1400, x2 = 1399, y2 = 1402 },
	-- floors 2-10 are added by lib/spirebound/floor_content.lua
}
function Floors.at(pos)
	for _, a in ipairs(Floors.areas) do
		if pos.x >= a.x1 and pos.x <= a.x2 and pos.y >= a.y1 and pos.y <= a.y2 then
			return a.floor
		end
	end
	return 0
end

-- The walled hunting ground (lib/spirebound/wilds_data.lua, every floor) a position is in, or nil
function SpireClient.groundAt(pos)
	for _, g in ipairs(SpireWilds and SpireWilds.grounds or {}) do
		local onLevel = pos.z == g.z or (g.zs ~= nil and g.zs[pos.z] == true)
		if onLevel and g.title and pos.x >= g.x1 and pos.x <= g.x2 and pos.y >= g.y1 and pos.y <= g.y2 then
			return g
		end
	end
end

-- The floor label's place name: the floor's own name, or a named place on it (C3, Claude's playtest 2026-11-25: the
-- Proving, a hall under the Registrar, was labelled "Hearthgate Plains").
function SpireClient.placeName(pos)
	if SpireTutorial and SpireTutorial.inYard(pos) then
		return "Arrival Yard"
	end
	local lo, hi = WorldPoints.proving_pit_1_nw, WorldPoints.proving_pit_3_se
	local top = WorldPoints.proving_skip
	if lo and hi and top and pos.z == lo.z and pos.x >= lo.x - 8 and pos.x <= hi.x + 8 and pos.y >= top.y - 8 and pos.y <= hi.y + 2 then
		return "The Proving"
	end
	if pos.x >= 1400 and pos.x <= 1599 and pos.y >= 1000 and pos.y <= 1199 then
		return "The Oathroom" -- the only thing built in Floor 1's eastern level-10 strip (see Floors.areas)
	end
	-- A walled hunting ground is named (first-hour play, 2026-12-23: Toad Pond and Sproutling Glade both read
	-- "Hearthgate Plains", so a new player could not tell they had arrived)
	local g = SpireClient.groundAt(pos)
	if g then
		return g.title
	end
	return Floors.names[Floors.at(pos)] or ""
end

function SpireClient.sendFloor(player)
	local pos = player:getPosition()
	local n, name = Floors.at(pos), SpireClient.placeName(pos)
	SpireClient.send(player, { t = "floor", n = n, name = name })
	return n .. "|" .. name
end

function SpireClient.sendAll(player)
	SpireClient.sendFloor(player)
	local mode = Difficulty.get(player)
	SpireClient.send(player, { t = "difficulty", mode = mode, name = Difficulty.names[mode] or "" })
	SpireTasks.sendCount(player)
end

-- Each path's first attack spell and heal (G1, Grok playtest 2026-11-24). The client puts them on action bar 1,
-- buttons 3 and 4 (where the stock client left three Tibia spell words), once per character.
SpireClient.FIRST_SPELLS = {
	[4] = { "heavy strike", "second wind" },
	[3] = { "piercing shot", "field dressing" },
	[1] = { "ember strike", "mending spark" },
	[2] = { "frost strike", "dewfall" },
}

function SpireClient.seedSpellBar(player, force)
	local base = player:getVocation():getBaseId()
	local list = SpireClient.FIRST_SPELLS[base]
	local kv = player:kv():scoped("spirebound-notices")
	if not list or (kv:get("spellbar") == true and not force) then
		return false
	end
	kv:set("spellbar", true)
	SpireClient.send(player, { t = "spellbar", list = list })
	return true
end

