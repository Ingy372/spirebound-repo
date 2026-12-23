-- Old copies (scripts/spirebound/old_copies.lua): a keepsake held on the item it used to borrow moves to its own item,
-- keeps its name and its mark, and nothing ordinary is touched. Real items in a real bag, swept as a login sweeps.
local function made(id, name, key, value)
	local it = Game.createItem(id, 1)
	if name then
		it:setAttribute(ITEM_ATTRIBUTE_NAME, name)
	end
	if key then
		it:setCustomAttribute(key, value)
	end
	return it
end

SpireTest.add("old copies: keepsakes on their old items move to their own, ordinary things stay", function()
	local bag = Game.createItem(2854, 1)
	local inner = Game.createItem(2854, 1)
	local seal, signet
	for _, k in ipairs(SpireKeepsakes.LIST) do
		if k.id == "sluice_keepers_seal" then
			seal = k
		end
	end
	signet = SpireRewardData.items["vanes_signet"]
	SpireTest.eq(seal ~= nil and seal.item ~= 3039 and signet.item ~= 3039 and seal.item ~= signet.item, true,
		"the seal and the signet each have an item of their own, not the red gem")
	local oldSeal = made(3039, seal.name, "sb_keepsake", seal.id)
	local oldSignet = made(3039, signet.name, "sb_reward", "vanes_signet")
	local oldPendant = made(3039, "Brother Tam's pendant")
	local oldWreath = made(3605, "Agna's wheat wreath")
	local gem = Game.createItem(3039, 1)
	local wheat = Game.createItem(3605, 1)
	local newSeal = made(seal.item, seal.name, "sb_keepsake", seal.id)
	local pelt = SpireRewardData.items["gate_hound_pelt"]
	local kit = made(SpireOldCopies.KIT, pelt.name, "sb_reward", "gate_hound_pelt")
	kit:setCustomAttribute("unWrapId", 24427)
	-- red gems stack, and the bag would merge two of them into one pile: each old red-gem copy gets a bag of its own
	local second, third = Game.createItem(2854, 1), Game.createItem(2854, 1)
	for _, it in ipairs({ oldSeal, wheat, newSeal, kit }) do
		bag:addItemEx(it)
	end
	inner:addItemEx(oldPendant)
	inner:addItemEx(oldWreath)
	second:addItemEx(oldSignet)
	third:addItemEx(gem)
	bag:addItemEx(inner)
	bag:addItemEx(second)
	bag:addItemEx(third)
	SpireTest.eq(SpireOldCopies.sweep(bag), 5, "five old copies found: seal, signet, pendant, wreath and the wrapped pelt")
	local count = {}
	local function tally(c)
		for i = 0, c:getSize() - 1 do
			local it = c:getItem(i)
			local key = it:getId() .. (it:hasAttribute(ITEM_ATTRIBUTE_NAME) and (":" .. it:getName()) or "")
			count[key] = (count[key] or 0) + 1
			if it:getId() == signet.item then
				SpireTest.eq(it:getCustomAttribute("sb_reward"), "vanes_signet", "the signet in an inner bag keeps its mark")
			end
			if it:getId() == seal.item then
				SpireTest.eq(it:getCustomAttribute("sb_keepsake"), seal.id, "the seal keeps its mark")
			end
			if it:getId() == SpireOldCopies.KIT then
				SpireTest.eq(it:getCustomAttribute("unWrapId"), pelt.item, "the wrapped pelt unwraps into today's carpet")
			end
			if it:isContainer() then
				tally(it)
			end
		end
	end
	tally(bag)
	local seen = {}
	for k, v in pairs(count) do
		table.insert(seen, k .. " x" .. v)
	end
	table.sort(seen)
	seen = table.concat(seen, "; ")
	SpireTest.eq(count[seal.item .. ":" .. seal.name], 2, "both seals are on the seal's own item, named")
	SpireTest.eq(count[signet.item .. ":" .. signet.name], 1, "the signet is on its own item, named (in the bags: " .. seen .. ")")
	SpireTest.eq(count[SpireFirstClimb.ITEMS.pendant .. ":Brother Tam's pendant"], 1, "the pendant in the inner bag moved")
	SpireTest.eq(count[SpireFirstClimb.ITEMS.wreath .. ":Agna's wheat wreath"], 1, "the wreath in the inner bag moved")
	SpireTest.eq(count["3039"], 1, "an ordinary red gem is still a red gem")
	SpireTest.eq(count["3605"], 1, "an ordinary bunch of wheat is still wheat")
	SpireTest.eq(SpireOldCopies.sweep(bag), 0, "a second sweep changes nothing")
	bag:remove()
end)
