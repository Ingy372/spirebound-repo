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

SpireTest.add("old copies: a rare weapon and secret gear on their old items move and keep everything they had", function()
	local bag = Game.createItem(2854, 1)
	local d = SpireGear.def("f1_vanguard_drop")
	SpireTest.eq(d.base ~= 3273, true, "the Briarguard Sabre has an item of its own, not the smith's sabre")
	local now = SpireGear.create("f1_vanguard_drop", "fine")
	local old = Game.createItem(3273, 1)
	old:setCustomAttribute("sb_gear", "f1_vanguard_drop")
	SpireGear.setState(old, { tier = 3, famPoints = 40, awakened = false, quality = "fine" })
	old:setCustomAttribute("sb_bond", 4242)
	local wand = Game.createItem(3075, 1)
	wand:setCustomAttribute("sb_gear", "f1_arcanist_drop")
	SpireGear.setState(wand, { tier = 0, famPoints = 0, awakened = false, quality = "average" })
	local g = SpireGear.secretDef("millrace_boots")
	local boots = Game.createItem(3552, 1)
	boots:setCustomAttribute("sb_secret", g.id)
	boots:setAttribute(ITEM_ATTRIBUTE_NAME, g.name)
	local plain = Game.createItem(3552, 1)
	local name, text = old:getName(), old:getAttribute(ITEM_ATTRIBUTE_DESCRIPTION)
	local attack = old:hasAttribute(ITEM_ATTRIBUTE_ATTACK) and old:getAttribute(ITEM_ATTRIBUTE_ATTACK) or -1
	for _, it in ipairs({ old, wand, boots, plain, now }) do
		bag:addItemEx(it)
	end
	SpireTest.eq(SpireOldCopies.sweep(bag), 3, "three old copies: the sabre, the wand and the boots")
	local seen = {}
	for i = 0, bag:getSize() - 1 do
		local it = bag:getItem(i)
		seen[it:getId()] = (seen[it:getId()] or 0) + 1
		if it:getCustomAttribute("sb_bond") == 4242 then
			SpireTest.eq(it:getId(), d.base, "the bonded sabre is on its own item")
			SpireTest.eq(it:getName(), name, "with its name")
			SpireTest.eq(it:getAttribute(ITEM_ATTRIBUTE_DESCRIPTION), text, "its look text")
			SpireTest.eq(it:hasAttribute(ITEM_ATTRIBUTE_ATTACK) and it:getAttribute(ITEM_ATTRIBUTE_ATTACK) or -1, attack, "its attack")
			local s = SpireGear.state(it)
			SpireTest.eq(s and s.tier, 3, "its tier")
			SpireTest.eq(it:getCustomAttribute("sb_quality") ~= nil, true, "and its quality")
		end
	end
	SpireTest.eq(seen[d.base], 2, "both sabres on the sabre's own item")
	SpireTest.eq(seen[SpireGear.def("f1_arcanist_drop").base], 1, "the wand on its own item")
	SpireTest.eq(seen[g.base], 1, "the Millrace Boots on their own item")
	SpireTest.eq(seen[3552], 1, "ordinary leather boots are still leather boots")
	SpireTest.eq(seen[3273], nil, "no named sabre is left on the smith's sabre")
	bag:remove()
end)
