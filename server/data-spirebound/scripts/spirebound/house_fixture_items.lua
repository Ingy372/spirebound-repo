-- Owners' own things on a paid house's fixed furniture (housing design 10: "their owners can still add their own things
-- on top"). The fixed furniture (tables, chests, the dummy...) stands on tiles taken out of the house, because the engine
-- throws movable furniture off house tiles; but the engine only saves house tiles, so anything a player puts on that
-- furniture would vanish at a restart. This script saves those tiles' extra items (HouseInfo[...].fixtures, written by
-- tools/mapgen.py) every few minutes and at shutdown, and puts them back at start-up. Containers stay on the floor (a
-- bag's contents can't be kept this way: the move is refused with a message). Cleared when the house changes hands and by
-- the season wipe (season_wipe.sql: spirebound-fixtureitems).

SpireFixtureItems = { STORE = "spirebound-fixtureitems" }

local function store()
	return kv.scoped(SpireFixtureItems.STORE)
end

local function isFixtureTile(pos)
	for hid, info in pairs(HouseInfo or {}) do
		for _, p in ipairs(info.fixtures or {}) do
			if p[1] == pos.x and p[2] == pos.y and p[3] == pos.z then
				return hid
			end
		end
	end
	return nil
end
SpireFixtureItems.isFixtureTile = isFixtureTile

-- What the map itself puts on each fixture tile (furniture, rugs, candles...), counted at start-up before anything is
-- put back: only what lies there beyond that belongs to the owner.
SpireFixtureItems.base = {}

local function key(p)
	return p.x .. ":" .. p.y .. ":" .. p.z
end

local function snapshot()
	for _, info in pairs(HouseInfo or {}) do
		for _, p in ipairs(info.fixtures or {}) do
			local t = Tile(Position(p[1], p[2], p[3]))
			local counts = {}
			for _, it in ipairs(t and t:getItems() or {}) do
				counts[it:getId()] = (counts[it:getId()] or 0) + 1
			end
			SpireFixtureItems.base[p[1] .. ":" .. p[2] .. ":" .. p[3]] = counts
		end
	end
end

-- the items on a fixture tile that the map did not put there
local function extras(tile)
	local out, seen = {}, {}
	local base = SpireFixtureItems.base[key(tile:getPosition())] or {}
	for _, it in ipairs(tile:getItems() or {}) do
		local id = it:getId()
		seen[id] = (seen[id] or 0) + 1
		if seen[id] > (base[id] or 0) and not it:isContainer() then
			table.insert(out, it)
		end
	end
	return out
end

-- An item's own marks and words, kept with it (exploit review CR8: a Spire Shop item came back without its shop mark
-- after a restart and could then be sold). The marks are every one our scripts write; the words are its own name,
-- description and the like.
SpireFixtureItems.MARKS = { "sb_shop", "sb_token", "sb_keepsake", "sb_reward", "sb_gear", "sb_tier", "sb_fam", "sb_awake",
	"sb_bond", "sb_quality", "sb_ascended", "sb_ascended_by", "sb_rested", "sb_reissued", "sb_secret", "sb_dish_q", "sb_cook",
	"sb_record", "sb_hr_record", "sb_entry", "sb_chest", "spire_ff_owner", "spire_ff_floor", "spire_lb_owner", "spire_lb_floor",
	"unWrapId" }
SpireFixtureItems.ATTRS = { ITEM_ATTRIBUTE_NAME, ITEM_ATTRIBUTE_DESCRIPTION, ITEM_ATTRIBUTE_ARTICLE, ITEM_ATTRIBUTE_PLURALNAME,
	ITEM_ATTRIBUTE_ACTIONID, ITEM_ATTRIBUTE_TEXT, ITEM_ATTRIBUTE_TIER }

function SpireFixtureItems.marksOf(it)
	local m, a = {}, {}
	for _, key in ipairs(SpireFixtureItems.MARKS) do
		local v = it:getCustomAttribute(key)
		if v ~= nil then table.insert(m, { k = key, v = v }) end
	end
	for _, key in ipairs(SpireFixtureItems.ATTRS) do
		if it:hasAttribute(key) then table.insert(a, { k = key, v = it:getAttribute(key) }) end
	end
	return m, a
end

function SpireFixtureItems.putMarks(it, m, a)
	for _, e in ipairs(a or {}) do it:setAttribute(e.k, e.v) end
	for _, e in ipairs(m or {}) do it:setCustomAttribute(e.k, e.v) end
end

function SpireFixtureItems.save()
	if not next(SpireFixtureItems.base) then
		return 0 -- not started yet: never save the map's own furniture as an owner's
	end
	local n = 0
	for hid, info in pairs(HouseInfo or {}) do
		if info.fixtures then
			local rec = {}
			for i, p in ipairs(info.fixtures) do
				local t = Tile(Position(p[1], p[2], p[3]))
				for _, it in ipairs(t and extras(t) or {}) do
					local m, a = SpireFixtureItems.marksOf(it)
					table.insert(rec, { i = i, id = it:getId(), n = it:getCount(), m = #m > 0 and m or nil, a = #a > 0 and a or nil })
					n = n + 1
				end
			end
			if #rec > 0 then
				store():set(tostring(hid), rec)
			else
				store():remove(tostring(hid))
			end
		end
	end
	return n
end

function SpireFixtureItems.restore()
	local n = 0
	for hid, info in pairs(HouseInfo or {}) do
		local rec = info.fixtures and store():get(tostring(hid))
		for _, e in ipairs(rec or {}) do
			local p = info.fixtures[e.i]
			local it = p and Game.createItem(e.id, math.max(1, e.n or 1), Position(p[1], p[2], p[3]))
			if it then
				SpireFixtureItems.putMarks(it, e.m, e.a)
				n = n + 1
			end
		end
	end
	if n > 0 then
		logger.info("[Spirebound] put back {} item(s) owners had left on their fixed furniture", n)
	end
	return n
end

-- a house changing hands starts with bare furniture
function SpireFixtureItems.clear(hid)
	local info = (HouseInfo or {})[hid]
	store():remove(tostring(hid))
	for _, p in ipairs(info and info.fixtures or {}) do
		local t = Tile(Position(p[1], p[2], p[3]))
		for _, it in ipairs(t and extras(t) or {}) do
			it:remove()
		end
	end
end

local startup = GlobalEvent("SpireFixtureItemsStartup")
function startup.onStartup()
	snapshot()
	SpireFixtureItems.restore()
	return true
end
startup:register()

local tick = GlobalEvent("SpireFixtureItemsSave")
function tick.onThink(interval)
	SpireFixtureItems.save()
	return true
end
tick:interval(3 * 60 * 1000)
tick:register()

local shutdown = GlobalEvent("SpireFixtureItemsShutdown")
function shutdown.onShutdown()
	SpireFixtureItems.save()
	return true
end
shutdown:register()

local bags = EventCallback("SpireFixtureItemsNoBags")
function bags.playerOnMoveItem(player, item, count, fromPosition, toPosition, fromCylinder, toCylinder)
	if toPosition and toPosition.x ~= CONTAINER_POSITION and item:isContainer() and isFixtureTile(toPosition) then
		player:sendCancelMessage("Put bags and boxes on the floor: the furniture keeps loose things only.")
		return false
	end
	return true
end
bags:register()
