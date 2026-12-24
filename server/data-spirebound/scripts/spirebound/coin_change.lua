-- Looted gold changes itself up (Jay, 2026-12-24: "approve floor1-money-options-2026-12-24"; the page's option 2): a
-- full stack of 100 gold coins in a player's bags becomes 1 platinum coin, and 100 platinum 1 crystal, so a bag full
-- of 100-coin gold stacks never leaves a body's gold behind. The night run of 24 December lost about 72% of the
-- Vanguard's coins that way ("The container assigned to category Gold is full", 691 times).
-- When: as a kill's loot drops into its owner's corpse (before the engine's own auto-loot takes it, so the room is
-- there), again a moment after (the coins just looted), and every 10 s for gold picked up any other way.
-- Right-clicking a stack still changes it by hand (core-overrides change_gold.lua).

SpireCoins = SpireCoins or {}
SpireCoins.AUTO_UP = { [ITEM_GOLD_COIN] = ITEM_PLATINUM_COIN, [ITEM_PLATINUM_COIN] = ITEM_CRYSTAL_COIN }
SpireCoins.SWEEP_MS = 10000
SpireCoins.FIRST_LINE = "Every 100 gold coins you carry turn into 1 platinum coin by themselves (and 100 platinum into 1 crystal coin), so your bag never fills with gold."
SpireCoins.testDrop = SpireCoins.testDrop or {} -- the real-character check: gold a test kill's corpse is sure to hold

-- Changes every full stack in this container and the bags inside it; returns how many coins of the next kind were made
local function changeIn(container, depth)
	local made, full, bags = 0, {}, {}
	for i = 0, container:getSize() - 1 do
		local it = container:getItem(i)
		if it then
			if SpireCoins.AUTO_UP[it:getId()] and it:getCount() >= 100 then
				table.insert(full, it)
			elseif it:isContainer() and depth < 8 then
				table.insert(bags, it)
			end
		end
	end
	for _, it in ipairs(full) do
		local id, up = it:getId(), SpireCoins.AUTO_UP[it:getId()]
		local n = math.floor(it:getCount() / 100)
		it:remove(n * 100)
		if container:addItem(up, n, INDEX_WHEREEVER, FLAG_NOLIMIT) then
			made = made + n
		else
			container:addItem(id, n * 100, INDEX_WHEREEVER, FLAG_NOLIMIT) -- no room even for the smaller coin: put it back
		end
	end
	for _, bag in ipairs(bags) do
		made = made + changeIn(bag, depth + 1)
	end
	return made
end

-- Every full stack the player carries; the platinum just made may itself reach 100, so it runs until nothing changes.
function SpireCoins.autoChange(player)
	local bp = player:getSlotItem(CONST_SLOT_BACKPACK)
	if not bp or not bp:isContainer() then
		return 0
	end
	local total = 0
	for _ = 1, 3 do
		local made = changeIn(bp, 0)
		total = total + made
		if made == 0 then
			break
		end
	end
	if total > 0 and player:kv():get("coin-autochange-told") ~= 1 then
		player:kv():set("coin-autochange-told", 1)
		player:sendTextMessage(MESSAGE_STATUS, SpireCoins.FIRST_LINE)
	end
	return total
end

local loot = EventCallback("SpireCoinsLoot")
function loot.monsterPostDropLoot(monster, corpse)
	local player = corpse and Player(corpse:getCorpseOwner())
	if not player then
		return
	end
	local extra = SpireCoins.testDrop[player:getId()]
	if extra and corpse:isContainer() then
		SpireCoins.testDrop[player:getId()] = nil
		corpse:addItem(ITEM_GOLD_COIN, extra)
	end
	SpireCoins.autoChange(player)
	local pid = player:getId()
	for _, ms in ipairs({ 300, 1500 }) do
		addEvent(function()
			local p = Player(pid)
			if p then
				SpireCoins.autoChange(p)
			end
		end, ms)
	end
end
loot:register()

local sweep = GlobalEvent("SpireCoinsSweep")
function sweep.onThink(interval)
	for _, p in ipairs(Game.getPlayers()) do
		if p:getItemCount(ITEM_GOLD_COIN) >= 100 or p:getItemCount(ITEM_PLATINUM_COIN) >= 100 then
			SpireCoins.autoChange(p)
		end
	end
	return true
end
sweep:interval(SpireCoins.SWEEP_MS)
sweep:register()
