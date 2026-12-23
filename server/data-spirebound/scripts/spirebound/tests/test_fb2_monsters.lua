-- FB2: the Floor 1 and 2 monsters no other test named. Each is fought by a real character of its level on a test copy
-- (tools/fb2_review.py: killed, its drop checked against its table, its experience against tools/balance.py), and the
-- rare and scripted ones through their real event there (the Page-Thief's addon hunt, the Dusk elites' writs). Here, at
-- every boot: each exists, comes out, and every item it can drop and its corpse are real items.

local FB2 = {
	"Meadow Hare", "Thistle Hen", "Acorn Squirrel", "Dapple Fawn", "Hedge Hexer", "Mossback Snapper", "Blackthorn",
	"The Page-Thief", "Prism Shardling", "Stairwarden", "Granite Warden", "Iron Shade", "Trap Mimic", "Keep Warden",
	"Vault Wraith", "Deep Sentinel", "Vault Warden", "The Dimming Prism", "The Undermother", "Old Siltjaw",
	"Lanternless Kett", "Gloamthorn", "Grulla Fell Pony", "Red Dun Fell Pony", "Mesa Wyrmling",
}

local function badItems(rows, out)
	for _, l in ipairs(rows or {}) do
		if not l.itemId or ItemType(l.itemId):getId() == 0 then
			table.insert(out, tostring(l.itemId))
		end
		badItems(l.childLoot, out)
	end
	return out
end

SpireTest.add("FB2: the 25 monsters no test named exist, and their drops and corpses are real items", function()
	for _, name in ipairs(FB2) do
		local mt = MonsterType(name)
		if not mt then
			error(name .. " has no monster type")
		end
		local bad = badItems(mt:getLoot(), {})
		if #bad > 0 then
			error(name .. " can drop items that do not exist: " .. table.concat(bad, ", "))
		end
		local corpse = mt:corpseId()
		if not corpse or corpse == 0 or ItemType(corpse):getId() == 0 then
			error(name .. " has no corpse")
		end
		if mt:experience() <= 0 then
			error(name .. " gives no experience")
		end
	end
end)

SpireTest.add("FB2: each of the 25 comes out on the map and can be removed again", function()
	local field = Position(1345, 1222, 7) -- the open field tools/fb2_review.py fights in
	for _, name in ipairs(FB2) do
		local m = Game.createMonster(name, field, true, true)
		if not m then
			error(name .. " does not come out")
		end
		SpireTest.eq(m:getName(), name, "the monster that came out")
		m:remove()
	end
end)
