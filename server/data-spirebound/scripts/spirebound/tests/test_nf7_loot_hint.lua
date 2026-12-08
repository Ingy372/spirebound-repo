-- NF7: a shopkeeper asked to trade by someone carrying creature loot points to Trader Osric, through the shops' own
-- talk entry (SpireGear.talk, which every generated shop calls first).
local function standIn(id, carries)
	local p = { id = id }
	function p:getId() return self.id end
	function p:getName() return "Hint Tester" end
	function p:getItemCount(item) return item == carries and 3 or 0 end
	function p:getSlotItem() return nil end
	function p:getLevel() return 5 end
	function p:getVocation() return Vocation(3) end
	function p:kv() return { scoped = function() return { get = function() end, set = function() end } end } end
	function p:sendTextMessage() end
	function p:sendCancelMessage() end
	return p
end

SpireTest.add("NF7: Merchant Wenna sends a player with rat tails to Trader Osric (once in a while)", function()
	SpireTest.eq(SpireLootHint.wrapped, true, "the shops' talk carries the hint")
	SpireTest.eq(SpireLootHint.tradeWrapped, true, "and so does every shop window the NPC library opens")
	SpireTest.eq(SpireMaterials.where[9668] ~= nil, true, "mutated rat tails are creature loot")
	local said = {}
	local handler = { say = function(_, text) table.insert(said, text) end }
	local p = standIn(0x7FFD0001, 9668)
	SpireLootHint.last[p:getId()] = nil
	pcall(SpireGear.talk, nil, handler, p, "trade", "Merchant Wenna")
	SpireTest.eq(said[1], SpireLootHint.LINE, "Wenna names Trader Osric and where he stands")
	said = {}
	pcall(SpireGear.talk, nil, handler, p, "trade", "Merchant Wenna")
	SpireTest.eq(said[1], nil, "not again straight away")
	SpireLootHint.last[p:getId()] = nil
	pcall(SpireGear.talk, nil, handler, p, "trade", "Trader Osric")
	SpireTest.eq(said[1], nil, "Osric himself just trades")
	local clean = standIn(0x7FFD0002, nil)
	pcall(SpireGear.talk, nil, handler, clean, "trade", "Quartermaster Bryn")
	SpireTest.eq(said[1], nil, "no creature loot carried: no hint")
	SpireLootHint.last[p:getId()] = nil
	-- Floor 2 (first walk, 2026-12-08): Highrest's shops name Highrest's buyer, and she just trades
	said = {}
	pcall(SpireGear.talk, nil, handler, p, "trade", "Runewright Tesk")
	SpireTest.eq(said[1], SpireLootHint.LINE2, "Runewright Tesk names Outfitter Rhosyn, not Floor 1's Osric")
	SpireLootHint.last[p:getId()] = nil
	said = {}
	pcall(SpireGear.talk, nil, handler, p, "trade", "Outfitter Rhosyn")
	SpireTest.eq(said[1], nil, "Rhosyn herself just trades")
	SpireLootHint.last[p:getId()] = nil
end)
