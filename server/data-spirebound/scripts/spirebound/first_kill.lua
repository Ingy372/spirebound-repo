-- A floor boss's FIRST kill (DESIGN.md 3.2, roadmap FB8): on top of the floor title and "Last Blow (Floor N)",
--   * (the boss glow on credited fighters' weapons was built and taken out again: Jay saw it and said no, Q169, roadmap
--     FB20;) in its place every credited fighter gets a First Fall Trophy of that boss (Jay, Q191: "yes"; design
--     docs/superpowers/specs/2026-12-23-first-fall-trophy-design.md): sent to the store inbox, engraved with the boss,
--     the date and the names, bound to its owner, and it can stand in a house its owner may use;
--   * the climber who struck the last blow gets a Last Blow Shard (Floor N): bound to them (it cannot be traded, dropped
--     or handed over, and only its owner can use it), and an upgrade material only: at the Weaponsmith it stands in for
--     all the shards of one tier-up of that floor's gear (the gold is still paid). No stats, no weapon.
-- Offline climbers get theirs at their next login. (Claude's call, Jay can veto: QUESTIONS.md.)

SpireFirstKill = SpireFirstKill or {}
local F = SpireFirstKill

F.SHARD = 16123              -- the Last Blow Shard (named in data/item_renames_firstkill.json; its own icon is an art request)
F.A_OWNER, F.A_FLOOR = "spire_lb_owner", "spire_lb_floor"
local PENDING_KV = "spirebound-lastblow-pending"

-- Pure: the text a shard carries
function F.shardText(floor, owner)
	return string.format("Struck the last blow on the Floor %d boss's first fall. Bound to %s. At the Weaponsmith it takes the place of all the shards one tier-up of Floor %d gear needs (the gold is still paid).", floor, owner, floor)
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

-- The First Fall Trophy (Q191). A Tibia trophy look until our own icon is drawn (ART_REQUESTS.md); each one carries its
-- own name and engraving, so a plain "golden trophy of excellence" (unused in our game) is never bound.
F.TROPHY = 9212 -- Floor 1's (kept for older callers)
-- each floor's trophy has its own item and picture (agreed with the item sessions, 2026-12-23): Floor 1 the Axe-Lord's
-- axe on stone steps, Floor 2 the Crowned Aurochs' horns and crown; 9214 is free for Floor 3
F.TROPHIES = { [1] = 9212, [2] = 9213 }
function F.trophyItem(floor)
	return F.TROPHIES[tonumber(floor) or 0] or F.TROPHY
end
F.T_OWNER, F.T_FLOOR = "spire_ff_owner", "spire_ff_floor"
F.BOSS = { [1] = "the Axe-Lord of the Stair", [2] = "the Crowned Aurochs" }
F.NAMES_SHOWN = 8            -- names written out on the engraving; the rest are "and N others"
local TROPHY_PENDING = "spirebound-firstfall-pending"
local TROPHY_GIVEN = "spirebound-firstfall-given"

-- Pure: the trophy's name and its engraving
function F.trophyName(floor)
	return string.format("First Fall Trophy (Floor %d)", floor)
end

function F.trophyText(floor, credit, owner, when)
	local boss = F.BOSS[floor] or string.format("the Floor %d boss", floor)
	local names, n = {}, #(credit or {})
	for i = 1, math.min(n, F.NAMES_SHOWN) do
		names[i] = credit[i]
	end
	local who
	if n > F.NAMES_SHOWN then
		who = table.concat(names, ", ") .. string.format(" and %d other%s", n - F.NAMES_SHOWN, n - F.NAMES_SHOWN == 1 and "" or "s")
	elseif n > 1 then
		who = table.concat(names, ", ", 1, n - 1) .. " and " .. names[n]
	else
		who = names[1] or owner
	end
	return string.format("%s%s, felled at its first fall on %s by %s. This one is %s's.", boss:sub(1, 1):upper(), boss:sub(2),
		os.date("%d %b %Y", when or os.time()), who, owner)
end

function F.isTrophy(item)
	if not (item and item:isItem()) or item:getCustomAttribute(F.T_FLOOR) == nil then
		return false
	end
	for _, id in pairs(F.TROPHIES) do
		if item:getId() == id then return true end
	end
	return item:getId() == F.TROPHY
end

-- Pure: may a trophy owned by ownerGuid go to dest? dest.kind: "player" (into that player's things: guid), "container"
-- (a depot, inbox or a container standing somewhere), "house" (a house tile: mayUse = the mover owns it or is invited),
-- "ground" (anywhere else)
function F.trophyMayGo(ownerGuid, dest)
	if dest.kind == "player" then
		return dest.guid == ownerGuid
	elseif dest.kind == "container" then
		return true
	elseif dest.kind == "house" then
		return dest.mayUse == true
	end
	return false
end

local function mayUseHouse(house, player)
	if not house then return false end
	if house:getOwnerGuid() == player:getGuid() then return true end
	return house.isInvited and house:isInvited(player) or false
end

-- where a move would put it, as F.trophyMayGo reads it
local function destOf(toPosition, toCylinder, player)
	if toPosition.x == CONTAINER_POSITION then
		local top = toCylinder and toCylinder.getTopParent and toCylinder:getTopParent()
		if top and top.isPlayer and top:isPlayer() then
			return { kind = "player", guid = top:getGuid() }
		end
		return { kind = "container" }
	end
	local tile = Tile(toPosition)
	local house = tile and tile:getHouse()
	if house then
		return { kind = "house", mayUse = mayUseHouse(house, player) }
	end
	return { kind = "ground" }
end

-- The trophy itself, made for its owner: into the store inbox (where the Chronicle Cup goes), else the backpack
function F.makeTrophy(player, floor, credit, when)
	local inbox = player.getStoreInbox and player:getStoreInbox()
	local item = (inbox and inbox:addItem(F.trophyItem(floor), 1)) or player:addItem(F.trophyItem(floor), 1)
	if not item then
		return nil
	end
	item:setAttribute(ITEM_ATTRIBUTE_NAME, F.trophyName(floor))
	if ITEM_ATTRIBUTE_ARTICLE then item:setAttribute(ITEM_ATTRIBUTE_ARTICLE, "a") end
	item:setAttribute(ITEM_ATTRIBUTE_DESCRIPTION, F.trophyText(floor, credit, player:getName(), when))
	item:setCustomAttribute(F.T_OWNER, player:getGuid())
	item:setCustomAttribute(F.T_FLOOR, floor)
	kv.scoped(TROPHY_GIVEN):set(player:getName() .. ":" .. floor, when or os.time())
	return item
end

-- how many First Fall Trophies this climber holds in its store inbox, bags and depot inbox (tests and the review case)
function F.countTrophies(player)
	local n = 0
	local function scan(c)
		for _, it in ipairs(c and c:getItems(true) or {}) do
			if F.isTrophy(it) then n = n + 1 end
		end
	end
	scan(player.getStoreInbox and player:getStoreInbox())
	scan(player:getInbox())
	scan(player:getSlotItem(CONST_SLOT_BACKPACK))
	return n
end

function F.trophyGiven(name, floor)
	return kv.scoped(TROPHY_GIVEN):get(name .. ":" .. floor) ~= nil
end

function F.trophyPending(name, floor)
	return kv.scoped(TROPHY_PENDING):get(name .. ":" .. floor) ~= nil
end

-- One per character and floor: now if online, else at the next login
function F.giveTrophy(name, floor, credit, when)
	if F.trophyGiven(name, floor) then
		return "had"
	end
	local p = Player(name)
	if p and F.makeTrophy(p, floor, credit, when) then
		p:sendTextMessage(MESSAGE_EVENT_ADVANCE, "A trophy of " .. (F.BOSS[floor] or ("the Floor " .. floor .. " boss")) .. " waits in your store inbox for your house: you were there at its first fall.")
		return "given"
	end
	kv.scoped(TROPHY_PENDING):set(name .. ":" .. floor, when or os.time())
	return "pending"
end

-- First falls from before the trophy existed (Floors 1 and 2 may already have fallen): queue one for every credited
-- name that has none. Once per boot; the given flag stops a second copy.
function F.backfillTrophies()
	local queued = 0
	for floor = 1, 10 do
		local rec = Floors and Floors.get and Floors.get(floor)
		if rec and rec.bossDeadAt and type(rec.credit) == "table" then
			for _, name in ipairs(rec.credit) do
				if not F.trophyGiven(name, floor) and not F.trophyPending(name, floor) then
					kv.scoped(TROPHY_PENDING):set(name .. ":" .. floor, rec.bossDeadAt)
					queued = queued + 1
				end
			end
		end
	end
	return queued
end

local startup = GlobalEvent("SpireFirstFallBackfill")
function startup.onStartup()
	local n = F.backfillTrophies()
	if n > 0 then
		logger.info("[Spirebound] First Fall Trophies queued for {} climbers of earlier first falls", n)
	end
	return true
end
startup:register()

-- called by the floor bosses' first kill (bosses_floor1.lua, bosses_floor2.lua), after the floor is recorded
function F.grant(floor, credit, lastHit)
	F.trace = { floor = floor, credit = credit or {}, shard = nil }
	if lastHit then
		local p = Player(lastHit)
		if p and F.makeShard(p, floor) then
			p:sendTextMessage(MESSAGE_EVENT_ADVANCE, "You struck the last blow: a Last Blow Shard (Floor " .. floor .. ") is in your backpack. It is bound to you.")
		else
			kv.scoped(PENDING_KV):set(lastHit .. ":shard", floor)
		end
		F.trace.shard = lastHit
	end
	F.trace.trophies = {}
	local when = os.time()
	for _, name in ipairs(credit or {}) do
		F.trace.trophies[name] = F.giveTrophy(name, floor, credit, when)
	end
	logger.info("[Spirebound] first kill rewards, Floor {}: credited {}; Last Blow Shard to {}", floor, table.concat(credit or {}, ", "), tostring(lastHit))
end

-- Login: a Last Blow Shard earned while away
local login = CreatureEvent("SpireFirstKillLogin")
function login.onLogin(player)
	local name = player:getName()
	local shard = tonumber(kv.scoped(PENDING_KV):get(name .. ":shard"))
	if shard and F.makeShard(player, shard) then
		kv.scoped(PENDING_KV):remove(name .. ":shard")
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "While you were away: your Last Blow Shard (Floor " .. shard .. ") is in your backpack. It is bound to you.")
	end
	for floor = 1, 10 do
		local when = tonumber(kv.scoped(TROPHY_PENDING):get(name .. ":" .. floor))
		if when then
			local rec = Floors and Floors.get and Floors.get(floor)
			if F.trophyGiven(name, floor) then
				kv.scoped(TROPHY_PENDING):remove(name .. ":" .. floor)
			elseif F.makeTrophy(player, floor, rec and rec.credit or { name }, when) then
				kv.scoped(TROPHY_PENDING):remove(name .. ":" .. floor)
				player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "While you were away: a trophy of " .. (F.BOSS[floor] or ("the Floor " .. floor .. " boss")) .. " waits in your store inbox for your house. You were there at its first fall.")
			end
		end
	end
	player:registerEvent("SpireFirstFallText")
	if os.getenv("SPIRE_LOADTEST") == "1" then -- the test copies say what happened at each login (tools/ai4_review.py FK)
		logger.info("[LOADTEST] rv fklogin {} shards={} trophies={}", name, F.countShards(player, 1) + F.countShards(player, 2), F.countTrophies(player))
	end
	return true
end
login:register()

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
	local trophies = F.isTrophy(item) and { item } or {}
	if item and item:isContainer() then
		for _, it in ipairs(item:getItems(true)) do
			if F.isTrophy(it) then table.insert(trophies, it) end
		end
	end
	if #trophies > 0 then
		local dest = destOf(toPosition, toCylinder, player)
		for _, t in ipairs(trophies) do
			if not F.trophyMayGo(tonumber(t:getCustomAttribute(F.T_OWNER)), dest) then
				player:sendCancelMessage("The trophy is bound to its owner. It can stand only in a house they may use, or stay in their own things.")
				return false
			end
		end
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
	local holds = F.isTrophy(item)
	if not holds and item and item:isContainer() then
		for _, it in ipairs(item:getItems(true)) do
			if F.isTrophy(it) then holds = true break end
		end
	end
	if holds then
		player:sendCancelMessage("The trophy is bound to you. It cannot be traded.")
		return false
	end
	return true
end
trade:register()

-- The Tibia trophy it borrows can be written on: its engraving stays as it was made
local textEdit = CreatureEvent("SpireFirstFallText")
function textEdit.onTextEdit(player, item, text, windowTextId)
	if F.isTrophy(item) then
		player:sendCancelMessage("The engraving cannot be changed.")
		return false
	end
	return true
end
textEdit:register()
