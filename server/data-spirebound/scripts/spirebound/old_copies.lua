-- Old copies (FB6, 2026-12-23). When our own item icons went into the game, twelve of our things moved to a spare item
-- of their own (the red gem that used to be Brother Tam's pendant stayed a red gem for everyone else). A keepsake a
-- character already held kept the old item, and so Tibia's picture. This moves each one to the item its table names
-- today, once, wherever it is: on the character, in a bag, the depot, the inboxes, or lying in a house.
-- It reads the tables, not a list of old numbers, so a later move is picked up the same way. It never touches an
-- ordinary item: only things carrying our own mark (sb_keepsake, sb_reward, sb_gear, sb_secret) or one of the three
-- names below.
SpireOldCopies = SpireOldCopies or {}
local O = SpireOldCopies
O.VERSION = 7 -- 7: Floor 1's class weapons and armours and the Climber's set to items of their own (PL6); 6: the First Climb's and Highrest's papers, the Monument Rubbing and Agna's Flour Scoop to items of their own (PL6); 5: an ascended weapon to its ascended item (WA9); 4: First Fall Trophies to their floor's own item (Floor 2: 9213); 2: the four rare Floor 1 weapons and the Millrace Boots moved to spare items (gear and secret gear); 3: Floor 2's fourteen class pieces
O.KIT = 23398 -- the engine's one decoration kit: a wrapped house piece remembers what it unwraps into

O.ATTRS = { ITEM_ATTRIBUTE_NAME, ITEM_ATTRIBUTE_DESCRIPTION, ITEM_ATTRIBUTE_ARTICLE, ITEM_ATTRIBUTE_PLURALNAME, ITEM_ATTRIBUTE_ACTIONID,
	ITEM_ATTRIBUTE_ATTACK, ITEM_ATTRIBUTE_DEFENSE, ITEM_ATTRIBUTE_EXTRADEFENSE, ITEM_ATTRIBUTE_ARMOR, ITEM_ATTRIBUTE_TIER }
O.MARKS = { "sb_keepsake", "sb_reward", "sb_gear", "sb_tier", "sb_fam", "sb_awake", "sb_bond", "sb_quality", "sb_ascended",
	"sb_ascended_by", "sb_rested", "sb_reissued", "sb_secret", "spire_ff_owner", "spire_ff_floor", "sb_record", "sb_hr_record" }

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
function O.want(keepsakeId, rewardId, hasOwnName, name, gearId, secretId, ascended, recordId, hrRecordId)
	if recordId and SpireFirstClimb and SpireFirstClimb.record then -- PL6: a paper of the First Climb, on its own item
		local r = SpireFirstClimb.record(recordId)
		if r then
			return r.item
		end
	end
	if hrRecordId and SpireHighrest and SpireHighrest.record then
		local r = SpireHighrest.record(hrRecordId)
		if r then
			return r.item
		end
	end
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
	if gearId and SpireGear and SpireGear.def then
		local d = SpireGear.def(gearId)
		if d and ascended and d.ascendedItem then
			return d.ascendedItem -- WA9: an ascended weapon stands on its own item, with its own picture
		end
		if d and d.base then
			return d.base
		end
	end
	if secretId and SpireGear and SpireGear.secretDef then
		local g = SpireGear.secretDef(secretId)
		if g and g.base then
			return g.base
		end
	end
	if hasOwnName then
		return O.named()[name]
	end
	return nil
end

-- One item: moved to today's item if it is an old copy. Returns true when it changed.
function O.fix(item)
	local want = O.want(item:getCustomAttribute("sb_keepsake"), item:getCustomAttribute("sb_reward"),
		item:hasAttribute(ITEM_ATTRIBUTE_NAME), item:getName(), item:getCustomAttribute("sb_gear"), item:getCustomAttribute("sb_secret"),
		item:getCustomAttribute("sb_ascended") ~= nil, item:getCustomAttribute("sb_record"), item:getCustomAttribute("sb_hr_record"))
	local ffFloor = item:getCustomAttribute("spire_ff_floor") -- a First Fall Trophy: its floor's own item
	if ffFloor and SpireFirstKill and SpireFirstKill.trophyItem then
		want = SpireFirstKill.trophyItem(ffFloor)
	end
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
	local keep, marks = {}, {}
	for _, key in ipairs(O.ATTRS) do
		if item:hasAttribute(key) then
			keep[key] = item:getAttribute(key)
		end
	end
	for _, key in ipairs(O.MARKS) do
		marks[key] = item:getCustomAttribute(key)
	end
	item:transform(want)
	for key, v in pairs(keep) do
		if not item:hasAttribute(key) then
			item:setAttribute(key, v)
		end
	end
	for key, v in pairs(marks) do
		if v ~= nil and item:getCustomAttribute(key) == nil then
			item:setCustomAttribute(key, v)
		end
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
