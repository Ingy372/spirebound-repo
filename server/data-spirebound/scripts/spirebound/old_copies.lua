-- Old copies (FB6, 2026-12-23). When our own item icons went into the game, twelve of our things moved to a spare item
-- of their own (the red gem that used to be Brother Tam's pendant stayed a red gem for everyone else). A keepsake a
-- character already held kept the old item, and so Tibia's picture. This moves each one to the item its table names
-- today, once, wherever it is: on the character, in a bag, the depot, the inboxes, or lying in a house.
-- It reads the tables, not a list of old numbers, so a later move is picked up the same way. It never touches an
-- ordinary item: only things carrying our own mark (sb_keepsake, sb_reward) or one of the three names below.
SpireOldCopies = SpireOldCopies or {}
local O = SpireOldCopies
O.VERSION = 1
O.KIT = 23398 -- the engine's one decoration kit: a wrapped house piece remembers what it unwraps into

-- things that carry no mark of ours, known by the name the game gave them: name -> the item they should be
function O.named()
	local out = {}
	if SpireFirstClimb and SpireFirstClimb.ITEMS then
		out["Brother Tam's pendant"] = SpireFirstClimb.ITEMS.pendant
		out["Agna's wheat wreath"] = SpireFirstClimb.ITEMS.wreath
	end
	local d = SpireRewardData and SpireRewardData.items
	if d and d.gate_hound_pelt then
		out[d.gate_hound_pelt.name] = d.gate_hound_pelt.item -- the pelt laid in a house (unwrapping may drop the mark)
	end
	return out
end

-- Pure: the item this thing should be today, or nil when it is not one of ours
function O.want(keepsakeId, rewardId, hasOwnName, name)
	if keepsakeId and SpireKeepsakes then
		for _, k in ipairs(SpireKeepsakes.LIST) do
			if k.id == keepsakeId then
				return k.item
			end
		end
	end
	local d = SpireRewardData and SpireRewardData.items
	if rewardId and d and d[rewardId] then
		return d[rewardId].item
	end
	if hasOwnName then
		return O.named()[name]
	end
	return nil
end

-- One item: moved to today's item if it is an old copy. Returns true when it changed.
function O.fix(item)
	local want = O.want(item:getCustomAttribute("sb_keepsake"), item:getCustomAttribute("sb_reward"),
		item:hasAttribute(ITEM_ATTRIBUTE_NAME), item:getName())
	if not want then
		return false
	end
	if item:getId() == O.KIT then
		if item:getCustomAttribute("unWrapId") == want then
			return false
		end
		item:setCustomAttribute("unWrapId", want)
		return true
	end
	if item:getId() == want then
		return false
	end
	local t = ItemType(want)
	if not t or t:getId() == 0 then
		return false
	end
	-- the engine does not always carry a thing's own name and marks over to the new item (seen in a bag inside a bag),
	-- so they are read first and written back
	local keep = {
		name = item:hasAttribute(ITEM_ATTRIBUTE_NAME) and item:getName() or nil,
		text = item:hasAttribute(ITEM_ATTRIBUTE_DESCRIPTION) and item:getAttribute(ITEM_ATTRIBUTE_DESCRIPTION) or nil,
		aid = item:getActionId(),
		keepsake = item:getCustomAttribute("sb_keepsake"),
		reward = item:getCustomAttribute("sb_reward"),
	}
	item:transform(want)
	if keep.name and not item:hasAttribute(ITEM_ATTRIBUTE_NAME) then
		item:setAttribute(ITEM_ATTRIBUTE_NAME, keep.name)
	end
	if keep.text and not item:hasAttribute(ITEM_ATTRIBUTE_DESCRIPTION) then
		item:setAttribute(ITEM_ATTRIBUTE_DESCRIPTION, keep.text)
	end
	if keep.aid and keep.aid > 0 and item:getActionId() ~= keep.aid then
		item:setActionId(keep.aid)
	end
	if keep.keepsake and not item:getCustomAttribute("sb_keepsake") then
		item:setCustomAttribute("sb_keepsake", keep.keepsake)
	end
	if keep.reward and not item:getCustomAttribute("sb_reward") then
		item:setCustomAttribute("sb_reward", keep.reward)
	end
	return true
end

-- Everything in a container, bags inside bags included. Returns how many changed.
function O.sweep(container)
	local n = 0
	if not container or not container.getSize then
		return n
	end
	for i = container:getSize() - 1, 0, -1 do
		local it = container:getItem(i)
		if it then
			if it:isContainer() then
				n = n + O.sweep(it)
			end
			if O.fix(it) then
				n = n + 1
			end
		end
	end
	return n
end

function O.player(player)
	local n = 0
	for slot = CONST_SLOT_FIRST or 1, CONST_SLOT_LAST or 11 do
		local it = player:getSlotItem(slot)
		if it then
			if it:isContainer() then
				n = n + O.sweep(it)
			end
			if O.fix(it) then
				n = n + 1
			end
		end
	end
	for _, get in ipairs({ "getInbox", "getStoreInbox" }) do
		local ok, box = pcall(function()
			return player[get] and player[get](player)
		end)
		if ok and box then
			n = n + O.sweep(box)
		end
	end
	for depot = 0, 20 do
		local ok, chest = pcall(function()
			return player:getDepotChest(depot, false)
		end)
		if ok and chest then
			n = n + O.sweep(chest)
		end
	end
	return n
end

function O.houses()
	local n = 0
	for _, h in ipairs(Game.getHouses()) do
		for _, tile in ipairs(h:getTiles() or {}) do
			for _, it in ipairs(tile:getItems() or {}) do
				if it:isContainer() then
					n = n + O.sweep(it)
				end
				if O.fix(it) then
					n = n + 1
				end
			end
		end
	end
	return n
end

local login = CreatureEvent("SpireOldCopiesLogin")
function login.onLogin(player)
	local store = player:kv():scoped("spirebound-old-copies")
	if (store:get("done") or 0) < O.VERSION then
		local ok, n = pcall(O.player, player)
		if ok then
			store:set("done", O.VERSION)
			if n > 0 then
				logger.info("[old copies] {}: {} keepsake(s) moved to their own item", player:getName(), n)
			end
		else
			logger.warn("[old copies] {}: {}", player:getName(), tostring(n))
		end
	end
	return true
end
login:register()

local startup = GlobalEvent("SpireOldCopiesStartup")
function startup.onStartup()
	local ok, n = pcall(O.houses)
	if ok and n > 0 then
		logger.info("[old copies] {} keepsake(s) lying in houses moved to their own item", n)
	elseif not ok then
		logger.warn("[old copies] houses: {}", tostring(n))
	end
	return true
end
startup:register()
