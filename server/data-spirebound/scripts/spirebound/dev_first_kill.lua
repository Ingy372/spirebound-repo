-- Real-character checks for the first-kill rewards (roadmap FB8; tools/ai4_review.py --only FK). Only when the server
-- was started with SPIRE_LOADTEST=1 (the test copies), and only for the loadbotN@localhost test accounts.
--   /fk prep <floor>              the floor is not yet cleared, and for this run a party of test characters counts
--                                 (on the real server a test party's kill never counts: Floors.onlyTesters); this
--                                 character's waiting rewards and shards from earlier runs are cleared
--   /fk boss <axe|aurochs> <file> <slot>   the floor boss at its spawn, set to 3% health, this character beside it
--                                 (slot 0-7 beside it, 8-9 four tiles off); its id into the file. The last blows, the credit, the death and the
--                                 first kill are the real fight's own code.
--   /fk safe                      after the kill: to the Hearthgate temple, healed (the boss room's others keep hitting)
--   /fk weapon                    a weapon of this character's class in hand (to check no first-kill glow lights it, FB20)
--   /fk hand <down|up> <file>     writes the packet that puts the weapon in hand down on the floor east, or takes it
--                                 back up into the hand (the test client sends it: the real move)
--   /fk look [tag]                any shader on the weapon in hand and on a weapon lying east (there should be none)
--   /fk packet <drop|trade> <file> [partner]   puts this character's Last Blow Shard in the ammo slot and writes the
--                                 packet that drops it on the floor, or offers it in trade to the partner (sent with
--                                 the test client's "rawfile")
--   /fk upgrade                   gives a Floor <n> quest weapon at tier 0 into hand and asks the Weaponsmith's upgrade
--                                 with this character's own wallet (no Hearth Shards): the Last Blow Shard pays
--   /fk read [tag]                what this character has (the tag names the moment in the log)
if os.getenv("SPIRE_LOADTEST") ~= "1" then
	return
end

local F = setmetatable({}, { __index = function(_, k) return SpireFirstKill[k] end }) -- looked up when used: the scripts load in no fixed order

-- a weapon, not a shield, ammunition or an empty hand
-- Q191: 1 when a First Fall Trophy in the store inbox names this character as its owner
local function engraved(player)
	local inbox = player.getStoreInbox and player:getStoreInbox()
	for _, it in ipairs(inbox and inbox:getItems(true) or {}) do
		if F.isTrophy(it) and (it:getAttribute(ITEM_ATTRIBUTE_DESCRIPTION) or ""):find("This one is " .. player:getName() .. "'s.", 1, true) then
			return 1
		end
	end
	return 0
end

local function isWeapon(it)
	local t = ItemType(it:getId()):getWeaponType()
	return t ~= WEAPON_NONE and t ~= WEAPON_SHIELD and t ~= WEAPON_AMMO
end

local function isBot(player)
	local q = db.storeQuery("SELECT `email` FROM `accounts` WHERE `id` = " .. player:getAccountId())
	local email = q and Result.getString(q, "email")
	if q then
		Result.free(q)
	end
	return email and email:match("^loadbot%d*@localhost$") ~= nil
end

local function out(what, player, fields)
	local parts = {}
	for k, v in pairs(fields or {}) do
		table.insert(parts, k .. "=" .. tostring(v):gsub(" ", "_"))
	end
	table.sort(parts)
	logger.info("[LOADTEST] rv {} {} {}", what, player:getName(), table.concat(parts, " "))
end

local function write(file, text)
	local f = io.open(file, "w")
	if f then
		f:write(tostring(text))
		f:close()
	end
end

-- for this run only: a party of test characters counts as a first kill
local counting = false
local realOnlyTesters = Floors.onlyTesters
Floors.onlyTesters = function(names, emailOf)
	if counting then
		return false
	end
	return realOnlyTesters(names, emailOf)
end

local BOSSES = { axe = { "Axe-Lord of the Stair", 1 }, aurochs = { "Crowned Aurochs", 2 } }
local SLOTS = { { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 }, { 1, 1 }, { -1, -1 }, { 1, -1 }, { -1, 1 }, { 0, 4 }, { 4, 0 } } -- 8, 9: a caster at range
local WEAPONS = { [4] = 3264, [3] = 3350, [1] = 3074, [2] = 3066 } -- sword, bow, wand, rod (ordinary Tibia items)

local function free(pos)
	for r = 0, 3 do
		for dx = -r, r do
			for dy = -r, r do
				local p = Position(pos.x + dx, pos.y + dy, pos.z)
				local t = Tile(p)
				if t and t:getGround() and not t:getTopCreature() and t:isWalkable(false, false, false, false, true) then
					return p
				end
			end
		end
	end
	return pos
end

local function findBoss(name)
	local def = SpireBoss.defs[name]
	local at = def and WorldPoints[def.spawnPoint]
	if not at then
		return nil
	end
	for _, c in ipairs(Game.getSpectators(Position(at.x, at.y, at.z), false, false, 12, 12, 12, 12)) do
		if c:isMonster() and c:getName() == name then
			return c, at
		end
	end
	return SpireBoss.spawn(name), at
end

local function handWeapon(player)
	for _, slot in ipairs({ CONST_SLOT_LEFT, CONST_SLOT_RIGHT }) do
		local it = player:getSlotItem(slot)
		if it and isWeapon(it) then
			return it
		end
	end
	return nil
end

local function shardsOf(player)
	local n = {}
	for floor = 1, 2 do n[floor] = F.countShards(player, floor) end
	return n
end

local cmd = TalkAction("/fk")
function cmd.onSay(player, words, param)
	if not isBot(player) then
		return false
	end
	local c, a, b, rest = param:match("^%s*(%a+)%s*(%S*)%s*(%S*)%s*(.-)%s*$")
	if c == "prep" then
		local floor = tonumber(a) or 1
		Floors.reset(floor)
		if not Floors.isOpen(floor) then -- the floor itself must be open, or the floor guard sends the fighters back
			Floors.recordClear(floor - 1, { player:getName() }, player:getName(), 0)
		end
		counting = true
		kv.scoped("spirebound-lastblow-pending"):remove(player:getName() .. ":shard")
		-- Q191: a trophy from an earlier run, and its "given" mark, go, so this run proves the gift afresh
		kv.scoped("spirebound-firstfall-given"):remove(player:getName() .. ":" .. floor)
		kv.scoped("spirebound-firstfall-pending"):remove(player:getName() .. ":" .. floor)
		for _, box in ipairs({ player.getStoreInbox and player:getStoreInbox(), player:getSlotItem(CONST_SLOT_BACKPACK) }) do
			for _, it in ipairs(box and box:getItems(true) or {}) do
				if F.isTrophy(it) then it:remove() end
			end
		end
		for f = 1, 2 do
			while F.useShard(player, f) do end
		end
		player:addHealth(player:getMaxHealth())
		out("fkprep", player, { floor = floor, open = Floors.isOpen(floor + 1) and 1 or 0 })
	elseif c == "boss" then
		local which = BOSSES[a] or BOSSES.axe
		local m, at = findBoss(which[1])
		local slot = SLOTS[(tonumber(rest) or 0) + 1] or SLOTS[1]
		if m then
			local want = math.max(1, math.floor(m:getMaxHealth() * 0.03))
			if m:getHealth() > want then
				m:addHealth(want - m:getHealth())
			end
			local q = m:getPosition()
			player:teleportTo(free(Position(q.x + slot[1], q.y + slot[2], q.z)), true)
			write(b, m:getId())
		end
		player:addHealth(player:getMaxHealth())
		out("fkboss", player, { boss = which[1], hp = m and m:getHealth() or 0, max = m and m:getMaxHealth() or 0 })
	elseif c == "safe" then -- after the kill, out of the boss room's other monsters (the temple), healed
		local t = WorldPoints.temple_hearthgate
		if t then player:teleportTo(free(Position(t.x, t.y, t.z)), true) end
		player:addHealth(player:getMaxHealth())
		out("fksafe", player, {})
	elseif c == "weapon" then
		local id = WEAPONS[player:getVocation():getBaseId()] or 3264
		if not handWeapon(player) then
			local it = Game.createItem(id, 1)
			if it then player:addItemEx(it, false, CONST_SLOT_LEFT) end
		end
		local w = handWeapon(player)
		out("fkweapon", player, { item = w and w:getId() or 0, shader = w and w:getShader() or "" })
	elseif c == "hand" then -- write the packet that puts the weapon in hand down on the floor east (a), or takes the
		-- weapon lying there back into the left hand (b): the test client sends it, so it is the real move
		local p = player:getPosition()
		local function le16(n) return string.format("%02x%02x", n % 256, math.floor(n / 256) % 256) end
		local hex = ""
		if a == "down" then
			local w = handWeapon(player)
			local slot = (w and player:getSlotItem(CONST_SLOT_LEFT) == w) and CONST_SLOT_LEFT or CONST_SLOT_RIGHT
			if w then
				hex = "78" .. le16(0xFFFF) .. le16(slot) .. "00" .. le16(w:getId()) .. "00" .. le16(p.x + 1) .. le16(p.y)
					.. string.format("%02x", p.z) .. "01"
			end
		else
			local t = Tile(Position(p.x + 1, p.y, p.z))
			local w = nil
			for _, it in ipairs(t and t:getItems() or {}) do
				if isWeapon(it) then w = it end
			end
			if w then
				hex = "78" .. le16(p.x + 1) .. le16(p.y) .. string.format("%02x", p.z) .. le16(w:getId())
					.. string.format("%02x", t:getThingIndex(w)) .. le16(0xFFFF) .. le16(CONST_SLOT_LEFT) .. "00" .. "01"
			end
		end
		write(b, hex)
		out("fkhand", player, { kind = a, ready = hex ~= "" and 1 or 0 })
	elseif c == "look" then -- any shader on the weapon in hand, and on a weapon lying on the floor east
		local p = player:getPosition()
		local t = Tile(Position(p.x + 1, p.y, p.z))
		local lying = "none"
		for _, it in ipairs(t and t:getItems() or {}) do
			if isWeapon(it) then lying = it:getShader() ~= "" and it:getShader() or "plain" end
		end
		local w = handWeapon(player)
		out("fklook", player, { tag = a ~= "" and a or "-", hand = w and (w:getShader() ~= "" and w:getShader() or "plain") or "empty",
			floor = lying })
	elseif c == "packet" then
		local s = nil
		for _, it in ipairs(player:getSlotItem(CONST_SLOT_BACKPACK) and player:getSlotItem(CONST_SLOT_BACKPACK):getItems(true) or {}) do
			if F.isShard(it) then s = it end
		end
		local ammo = player:getSlotItem(CONST_SLOT_AMMO)
		if s and not ammo then
			s:moveTo(player, CONST_SLOT_AMMO)
		end
		local p = player:getPosition()
		local function le16(n) return string.format("%02x%02x", n % 256, math.floor(n / 256) % 256) end
		local head = le16(0xFFFF) .. le16(CONST_SLOT_AMMO) .. "00" .. le16(F.SHARD) .. "00"
		local hex
		if a == "trade" then
			local mate = Player(rest ~= "" and rest or "")
			local id = mate and mate:getId() or 0
			hex = "7d" .. head .. le16(id % 65536) .. le16(math.floor(id / 65536))
		else
			hex = "78" .. head .. le16(p.x + 1) .. le16(p.y) .. string.format("%02x", p.z) .. "01"
		end
		write(b, hex)
		local inAmmo = player:getSlotItem(CONST_SLOT_AMMO)
		out("fkpacket", player, { kind = a, ready = inAmmo and F.isShard(inAmmo) and 1 or 0 })
	elseif c == "upgrade" then
		local floor = tonumber(a) or 1
		local w = handWeapon(player)
		if w then w:remove() end
		local d = SpireGear.find(player:getVocation():getBaseId(), floor, "main")
		local item = d and SpireGear.create(d.id)
		if item then
			player:addItemEx(item, false, CONST_SLOT_LEFT)
		end
		item = handWeapon(player) or item
		local before = shardsOf(player)[floor]
		local ok, text = false, "no weapon"
		if item then
			player:setBankBalance(player:getBankBalance() + 100000)
			ok, text = SpireGear.upgradeWith(item, SpireGear.playerWallet(player))
		end
		local st = item and SpireGear.state(item)
		out("fkupgrade", player, { ok = ok and 1 or 0, tier = st and st.tier or -1, before = before,
			after = shardsOf(player)[floor], text = tostring(text):sub(1, 90) })
	elseif c == "read" then
		local w = handWeapon(player)
		local n = shardsOf(player)
		local onFloor = 0
		local p = player:getPosition()
		for dx = -2, 2 do
			for dy = -2, 2 do
				local t = Tile(Position(p.x + dx, p.y + dy, p.z))
				if t and t:getItemById(F.SHARD) then onFloor = onFloor + 1 end
			end
		end
		out("fkread", player, { tag = a ~= "" and a or "-", lit = w and (w:getShader() ~= "" and 1 or 0) or -1,
			shards1 = n[1], shards2 = n[2], onfloor = onFloor, cleared = Floors.get(1).bossDeadAt and 1 or 0,
			cleared2 = Floors.get(2).bossDeadAt and 1 or 0, lasthit = F.trace and F.trace.shard or "-",
			credited = F.trace and #F.trace.credit or 0, trophies = F.countTrophies(player), engraved = engraved(player) })
	end
	return true
end
cmd:separator(" ")
cmd:groupType("normal")
cmd:register()
