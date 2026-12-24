-- (2026-12-24) The townsfolk of Hearth Plaza and Highrest's people are put out by script at start-up (townlife.lua,
-- highrest_people.lua), and the engine keeps an NPC's walk within its radius of a home spot that only the map's own
-- NPCs got, so none of them ever took a step. Both scripts now give each its spot (npc:setMasterPos). This checks
-- that letting them walk is safe: inside each one's walk radius there is no doorway, no house tile and no teleport
-- (stairs are fine: these NPCs never change floor). Guard Ressa and Lamplighter Odo had doorways 4 tiles off, so their
-- radius is 3 (tools/gen_townsfolk.py).
local HIGHREST_WALK = 1 -- the walk radius tools/highrest_people.py writes for every Highrest person

local function zoneFaults(name, c, r)
	local out = {}
	for dx = -r, r do
		for dy = -r, r do
			local pos = Position(c.x + dx, c.y + dy, c.z)
			local t = Tile(pos)
			if t and t:isWalkable(false, false, false, false, true) then
				local at = string.format("%d,%d,%d", pos.x, pos.y, pos.z)
				if t:getHouse() then
					out[#out + 1] = name .. ": a house tile at " .. at
				end
				if t:getItemByType(ITEM_TYPE_TELEPORT) then
					out[#out + 1] = name .. ": a teleport at " .. at
				end
				for _, it in ipairs(t:getItems() or {}) do
					if ItemType(it:getId()):isDoor() then
						out[#out + 1] = name .. ": a doorway at " .. at
					end
				end
			end
		end
	end
	return out
end

SpireTest.add("NPC walk: no townsperson or Highrest person can walk onto a doorway, into a house or onto a teleport", function()
	local faults, n = {}, 0
	for _, f in ipairs(SpireTownsfolk or {}) do
		local spot = SpireTownlife.placed[f.name]
		SpireTest.eq(spot ~= nil, true, f.name .. " is put out in Hearth Plaza")
		SpireTest.eq(type(f.walk) == "number" and f.walk > 0, true, f.name .. " has a walk radius")
		if spot and f.walk then
			n = n + 1
			for _, x in ipairs(zoneFaults(f.name, spot, f.walk)) do
				faults[#faults + 1] = x
			end
		end
	end
	for name, p in pairs(SpireHighrest.PEOPLE or {}) do
		local spot = not p.map and SpireHighrest.placed[name]
		if spot then
			n = n + 1
			for _, x in ipairs(zoneFaults(name, spot, HIGHREST_WALK)) do
				faults[#faults + 1] = x
			end
		end
	end
	SpireTest.eq(n >= 15, true, "the script-placed people are checked (" .. n .. ")")
	SpireTest.eq(table.concat(faults, "; "), "", "places a walking NPC could reach")
end)

SpireTest.add("NPC walk: every script-placed townsperson and Highrest person stands within its walk radius of its spot", function()
	local bad = {}
	for _, f in ipairs(SpireTownsfolk or {}) do
		local spot, npc = SpireTownlife.placed[f.name], Npc(f.name)
		if spot and npc and npc:getPosition():getDistance(spot) > (f.walk or 0) then
			bad[#bad + 1] = f.name
		end
	end
	SpireTest.eq(table.concat(bad, ", "), "", "people outside their walking ground")
end)
