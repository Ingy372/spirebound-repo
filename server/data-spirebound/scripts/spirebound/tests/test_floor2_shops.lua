-- FB5: Floor 2's shops (tools/highrest_people.py shops; DESIGN 3.3). Each Highrest NPC file holds the stock the decision
-- names, and nobody without a shop keeps the buy and sell handlers. (The trade windows themselves are played by
-- tools/ai4_review.py --only SHOP2: a real character buys from Iwan, Tavish and Gethin.)
local function npcText(file)
	local f = io.open(DATA_DIRECTORY .. "/npc/" .. file .. ".lua", "r") or io.open("data-spirebound/npc/" .. file .. ".lua", "r")
	assert(f, file .. ".lua not found")
	local t = f:read("*a")
	f:close()
	return t
end

local function sells(text, name)
	return text:find('itemName = "' .. name .. '"', 1, true) ~= nil
end

SpireTest.add("floor 2 shops: Iwan, Tavish and Gethin stock what a Floor 2 hunter had to fetch from Hearthgate", function()
	local iwan, tavish, gethin = npcText("highrest_ropemaker"), npcText("highrest_quartermaster"), npcText("highrest_merchant")
	SpireTest.eq(sells(iwan, "rope") and sells(iwan, "shovel"), true, "Ropemaker Iwan: rope and shovel")
	SpireTest.eq(sells(tavish, "quiver") and sells(tavish, "poison arrow"), true, "Quartermaster Tavish: quiver and poison arrows")
	SpireTest.eq(sells(gethin, "parcel") and sells(gethin, "label") and sells(gethin, "letter"), true, "Trader Gethin: parcel, label, letter")
	SpireTest.eq(sells(tavish, "great health potion"), false, "still no great potions below level 80")
	SpireTest.eq(NpcType("Ropemaker Iwan") ~= nil and NpcType("Quartermaster Tavish") ~= nil and NpcType("Trader Gethin") ~= nil, true, "all three loaded")
end)

SpireTest.add("floor 2 shops: Wyn sells oat cake only, and Petrin and Cadoc have no empty trade", function()
	local wyn = npcText("highrest_stablehand")
	SpireTest.eq(sells(wyn, "oat cake"), true, "Stablehand Wyn: oat cake for riders")
	SpireTest.eq(select(2, wyn:gsub("itemName =", "")), 1, "and nothing else (halters are Iwan's work, in talk)")
	for _, f in ipairs({ "highrest_woolfactor", "highrest_herdsman" }) do
		local t = npcText(f)
		SpireTest.eq(t:find("npcConfig.shop", 1, true) == nil and t:find("onBuyItem", 1, true) == nil and t:find("onSellItem", 1, true) == nil,
			true, f .. ": no shop list and no buy or sell handler")
	end
end)
