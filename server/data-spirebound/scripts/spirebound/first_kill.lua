-- A floor boss's FIRST kill (DESIGN.md 3.2, roadmap FB8): on top of the floor title and "Last Blow (Floor N)",
--   * every credited fighter earns the boss glow: a gold shimmer on whatever weapon they hold, for good (the client
--     draws it with the "Spirebound Glow" item shader, client/modules/game_spirebound_glow); it follows the weapon in
--     hand, and leaves a weapon put down;
--   * the climber who struck the last blow gets a Last Blow Shard (Floor N): bound to them (it cannot be traded, dropped
--     or handed over, and only its owner can use it), and an upgrade material only: at the Weaponsmith it stands in for
--     all the shards of one tier-up of that floor's gear (the gold is still paid). No stats, no weapon.
-- Offline climbers get theirs at their next login. (Claude's call, Jay can veto: QUESTIONS.md.)

SpireFirstKill = SpireFirstKill or {}
local F = SpireFirstKill

F.GLOW = "Spirebound Glow"   -- the client's item shader of that name
F.SHARD = 16123              -- the Last Blow Shard (named in data/item_renames_firstkill.json; its own icon is an art request)
F.A_OWNER, F.A_FLOOR = "spire_lb_owner", "spire_lb_floor"
local GLOW_KV, PENDING_KV = "spirebound-bossglow", "spirebound-lastblow-pending"

-- Pure: is an item of this weapon type one that glows? (a weapon, not a shield, ammunition or an empty hand)
function F.glows(weaponType)
	return weaponType ~= nil and weaponType ~= WEAPON_NONE and weaponType ~= WEAPON_SHIELD and weaponType ~= WEAPON_AMMO
end

-- Pure: the text a shard carries
function F.shardText(floor, owner)
	return string.format("Struck the last blow on the Floor %d boss's first fall. Bound to %s. At the Weaponsmith it takes the place of all the shards one tier-up of Floor %d gear needs (the gold is still paid).", floor, owner, floor)
end

function F.hasGlow(player)
	return (tonumber(player:kv():scoped(GLOW_KV):get("floor")) or 0) > 0
end

local function isHand(pos)
	return pos and pos.x == CONTAINER_POSITION and (pos.y == CONST_SLOT_LEFT or pos.y == CONST_SLOT_RIGHT)
end

local function itemGlows(item)
	return item and item:isItem() and F.glows(ItemType(item:getId()):getWeaponType())
end

-- Light the weapon(s) in hand if this climber has the glow. Returns how many glow.
function F.applyGlow(player)
	if not F.hasGlow(player) then
		return 0
	end
	local n = 0
	for _, slot in ipairs({ CONST_SLOT_LEFT, CONST_SLOT_RIGHT }) do
		local item = player:getSlotItem(slot)
		if itemGlows(item) then
			if item:getShader() ~= F.GLOW then
				item:setShader(F.GLOW)
			end
			n = n + 1
		end
	end
	return n
end

-- The shard itself, made for its owner
function F.makeShard(player, floor)
	local item = player:addItem(F.SHARD, 1)
	if not item then
		return nil
	end
	item:setCustomAttribute(F.A_OWNER, player:getGuid())
	item:setCustomAttribute(F.A_FLOOR, floor)
	item:setAttribute(ITEM_ATTRIBUTE_DESCRIPTION, F.shardText(floor, player:getName()))
	return item
end

function F.isShard(item)
	return item and item:isItem() and item:getId() == F.SHARD and item:getCustomAttribute(F.A_FLOOR) ~= nil
end

-- the shards this climber owns for this floor, wherever they are on them (inventory and its bags)
local function ownShards(player, floor)
	local found = {}
	local function scan(container)
		for i = 0, container:getSize() - 1 do
			local it = container:getItem(i)
			if it then
				if F.isShard(it) and tonumber(it:getCustomAttribute(F.A_OWNER)) == player:getGuid()
					and tonumber(it:getCustomAttribute(F.A_FLOOR)) == floor then
					table.insert(found, it)
				end
				if it:isContainer() then scan(it) end
			end
		end
	end
	for slot = CONST_SLOT_FIRST, CONST_SLOT_LAST do
		local it = player:getSlotItem(slot)
		if it then
			if F.isShard(it) and tonumber(it:getCustomAttribute(F.A_OWNER)) == player:getGuid()
				and tonumber(it:getCustomAttribute(F.A_FLOOR)) == floor then
				table.insert(found, it)
			end
			if it:isContainer() then scan(it) end
		end
	end
	return found
end

function F.countShards(player, floor)
	return #ownShards(player, floor)
end

function F.useShard(player, floor)
	local s = ownShards(player, floor)[1]
	return s ~= nil and s:remove(1)
end

local function giveGlow(player, floor)
	local s = player:kv():scoped(GLOW_KV)
	s:set("floor", math.max(tonumber(s:get("floor")) or 0, floor))
	local lit = F.applyGlow(player)
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "The boss glow is yours: your weapon shines gold for having fought at the Floor " .. floor .. " boss's first fall. It follows whatever weapon you hold.")
	return lit
end

-- called by the floor bosses' first kill (bosses_floor1.lua, bosses_floor2.lua), after the floor is recorded
function F.grant(floor, credit, lastHit)
	F.trace = { floor = floor, glow = {}, shard = nil }
	for _, name in ipairs(credit or {}) do
		local p = Player(name)
		if p then
			giveGlow(p, floor)
		else
			kv.scoped(PENDING_KV):set(name .. ":glow", floor)
		end
		table.insert(F.trace.glow, name)
	end
	if lastHit then
		local p = Player(lastHit)
		if p and F.makeShard(p, floor) then
			p:sendTextMessage(MESSAGE_EVENT_ADVANCE, "You struck the last blow: a Last Blow Shard (Floor " .. floor .. ") is in your backpack. It is bound to you.")
		else
			kv.scoped(PENDING_KV):set(lastHit .. ":shard", floor)
		end
		F.trace.shard = lastHit
	end
	logger.info("[Spirebound] first kill rewards, Floor {}: glow to {}; Last Blow Shard to {}", floor, table.concat(credit or {}, ", "), tostring(lastHit))
end

-- Login: what was earned while away, and the glow back on the weapon in hand
local login = CreatureEvent("SpireFirstKillLogin")
function login.onLogin(player)
	local name = player:getName()
	local glow = tonumber(kv.scoped(PENDING_KV):get(name .. ":glow"))
	if glow then
		kv.scoped(PENDING_KV):remove(name .. ":glow")
		giveGlow(player, glow)
	end
	local shard = tonumber(kv.scoped(PENDING_KV):get(name .. ":shard"))
	if shard and F.makeShard(player, shard) then
		kv.scoped(PENDING_KV):remove(name .. ":shard")
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "While you were away: your Last Blow Shard (Floor " .. shard .. ") is in your backpack. It is bound to you.")
	end
	local lit = F.applyGlow(player)
	if os.getenv("SPIRE_LOADTEST") == "1" then -- the test copies say what happened at each login (tools/ai4_review.py FK)
		logger.info("[LOADTEST] rv fklogin {} glow={} lit={}", name, F.hasGlow(player) and 1 or 0, lit)
	end
	return true
end
login:register()

-- The glow follows the weapon in hand: on when one is taken up, off when it is put down
local moved = EventCallback("SpireFirstKillGlowMoved")
function moved.playerOnItemMoved(player, item, count, fromPosition, toPosition, fromCylinder, toCylinder)
	if isHand(fromPosition) and not isHand(toPosition) and item:getShader() == F.GLOW then
		item:setShader("")
	end
	if isHand(toPosition) then
		F.applyGlow(player)
	end
end
moved:register()

-- Bound: a Last Blow Shard stays with its owner (no ground, no other player's things, no trade)
local function holdsShard(item)
	if F.isShard(item) then
		return true
	end
	if item and item:isContainer() then
		for _, it in ipairs(item:getItems(true)) do
			if F.isShard(it) then return true end
		end
	end
	return false
end

-- Pure-ish: may this move happen? (only into the mover's own inventory, bags and depot)
function F.moveAllowed(toPosition, toCylinder, player)
	if toPosition.x ~= CONTAINER_POSITION then
		return false
	end
	local top = toCylinder and toCylinder.getTopParent and toCylinder:getTopParent()
	if top and top.isPlayer and top:isPlayer() and top:getId() ~= player:getId() then
		return false
	end
	return true
end

local move = EventCallback("SpireFirstKillBound")
function move.playerOnMoveItem(player, item, count, fromPosition, toPosition, fromCylinder, toCylinder)
	if holdsShard(item) and not F.moveAllowed(toPosition, toCylinder, player) then
		player:sendCancelMessage("The Last Blow Shard is bound to you. It cannot leave your keeping.")
		return false
	end
	return true
end
move:register()

local trade = EventCallback("SpireFirstKillTrade")
function trade.playerOnTradeRequest(player, target, item)
	if holdsShard(item) then
		player:sendCancelMessage("The Last Blow Shard is bound to you. It cannot be traded.")
		return false
	end
	return true
end
trade:register()
