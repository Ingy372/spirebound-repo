-- Cooking, a levelled skill with fight boosts (roadmap QA1; design docs/superpowers/specs/2026-11-27-cooking-skill-design.md;
-- Jay, Q111: "cooking should have fighting boosts behind it ... if it is possible to add it as a skill that can be
-- leveled i think i would prefer it"; Q102: cooks must never have their food stolen). Data: depth_data.lua
-- (tools/gen_depth.py). The game side (the window, the station, eating, the meal clock) is scripts/spirebound/cooking.lua.
--   * Cooking 0-100, saved on the character (kv "spirebound-cooking": xp, book).
--   * Stations are fires (camp fires, the Hearth, ovens, fireplaces). Using one opens the cooking window; the
--     ingredients go from the backpack to the dish in the backpack, never onto the ground.
--   * Recipes are found by trying ingredients together, then kept in the Cookbook.
--   * One meal at a time: a family's boost for 30 minutes of play, gone on death. Fine and Masterwork dishes from cooks
--     20 and 40 levels above the dish's tier give +25% and +50%. Feasts feed the cook's party only.
SpireCooking = SpireCooking or {}
local C = SpireDepthData.cooking
SpireCooking.C = C

SpireCooking.byId, SpireCooking.byItem, SpireCooking.byRecipe = {}, {}, {}
SpireCooking.FIRE = {}
for _, d in ipairs(C.dishes) do
	SpireCooking.byId[d.id] = d
	SpireCooking.byItem[d.item] = d
end
for _, id in ipairs(C.fires) do
	SpireCooking.FIRE[id] = true
end

-- Pure: the key of a set of ingredient ids (order does not matter, repeats count once)
function SpireCooking.recipeKey(ids)
	local seen, list = {}, {}
	for _, i in ipairs(ids) do
		i = SpireFishing and SpireFishing.plain and SpireFishing.plain(i) or i -- PL6: a Hearth Minnow is a fish to a recipe
		if not seen[i] then
			seen[i] = true
			table.insert(list, i)
		end
	end
	table.sort(list)
	return table.concat(list, "+")
end
for _, d in ipairs(C.dishes) do
	SpireCooking.byRecipe[SpireCooking.recipeKey(d.recipe)] = d
end

function SpireCooking.isIngredient(itemId)
	return C.ingredients[SpireFishing and SpireFishing.plain(itemId) or itemId] ~= nil -- PL6: our own fish cook as the Tibia fish they were
end

function SpireCooking.isDish(itemId)
	return SpireCooking.byItem[itemId] ~= nil
end

-- ---------------------------------------------------------------- the skill (pure)
-- Pure: experience from level L to L+1
function SpireCooking.xpForNext(level)
	return C.xpBase + C.xpPer * level
end

-- Pure: the Cooking level for this much experience, and the experience into that level
function SpireCooking.levelOf(xp)
	local lvl, left = 0, xp or 0
	while lvl < C.max and left >= SpireCooking.xpForNext(lvl) do
		left = left - SpireCooking.xpForNext(lvl)
		lvl = lvl + 1
	end
	return lvl, left
end

-- Pure: chance a dish burns for a cook of this level (nil if the cook can't make it yet)
function SpireCooking.burnChance(cookLevel, dishLevel)
	if cookLevel < dishLevel then
		return nil
	end
	return math.max(0, C.burnAt * (1 - (cookLevel - dishLevel) / C.burnClear))
end

-- Pure: experience a dish gives (none once the cook is OUTGROWN levels above it)
function SpireCooking.xpFor(cookLevel, d)
	if cookLevel - d.level >= C.outgrown then
		return 0
	end
	return C.dishXp[d.tier]
end

-- Pure: the dish's quality for a cook of this level: name or nil, and the effect multiplier
function SpireCooking.quality(cookLevel, d)
	local above = cookLevel - C.tierLevel[d.tier]
	for _, q in ipairs(C.quality) do -- (largest first)
		if above >= q.above then
			return q.name, q.mult
		end
	end
	return nil, 1
end

-- Pure: a meal's effect (a percentage, or speed points for Trail) for a dish and its quality multiplier
function SpireCooking.effect(d, mult)
	return C.families[d.family].per[d.tier] * (mult or 1)
end

-- Pure: titles earned at this Cooking level and number of Floor 1 dishes found
function SpireCooking.titlesFor(level, found, total)
	local out = {}
	for _, t in ipairs(C.titles) do
		if (t[1] and level >= t[1]) or (not t[1] and found >= total) then
			table.insert(out, t[2])
		end
	end
	return out
end

-- ---------------------------------------------------------------- the character
local function store(player)
	return player:kv():scoped("spirebound-cooking")
end

function SpireCooking.xp(player)
	return tonumber(store(player):get("xp")) or 0
end

function SpireCooking.level(player)
	return (SpireCooking.levelOf(SpireCooking.xp(player)))
end

-- the Cookbook (kv "spirebound-cookbook", one key per dish found; kept from the first cooking so old finds stay)
local function book(player)
	return player:kv():scoped("spirebound-cookbook")
end

function SpireCooking.knows(player, id)
	return book(player):get(id) ~= nil
end

function SpireCooking.count(player)
	local n = 0
	for _, d in ipairs(C.dishes) do
		if SpireCooking.knows(player, d.id) then
			n = n + 1
		end
	end
	return n
end

local function giveTitles(player)
	local titles = player:kv():scoped("spirebound-titles")
	for _, t in ipairs(SpireCooking.titlesFor(SpireCooking.level(player), SpireCooking.count(player), #C.dishes)) do
		if not titles:get(t) then
			titles:set(t, os.time())
			player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "You earned the title " .. t .. ".")
		end
	end
end

function SpireCooking.learn(player, d)
	if SpireCooking.knows(player, d.id) then
		return false
	end
	book(player):set(d.id, os.time())
	if SpireDiscoveries and SpireDiscoveries.mark then
		SpireDiscoveries.mark(player, "cookbook", d.id)
	end
	giveTitles(player)
	return true
end

function SpireCooking.addXp(player, n)
	if n <= 0 then
		return
	end
	local before = SpireCooking.level(player)
	store(player):set("xp", SpireCooking.xp(player) + n)
	local after = SpireCooking.level(player)
	if after > before then
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format("You advanced to Cooking %d.", after))
		player:getPosition():sendMagicEffect(CONST_ME_MAGIC_GREEN)
		giveTitles(player)
	end
end

-- ---------------------------------------------------------------- stations
function SpireCooking.isFireId(id)
	return SpireCooking.FIRE[id] == true
end

-- the station on this tile, or nil
function SpireCooking.fireAt(pos)
	local tile = Tile(pos)
	if not tile then
		return nil
	end
	for _, it in ipairs(tile:getItems() or {}) do
		if SpireCooking.isFireId(it:getId()) then
			return pos
		end
	end
	local g = tile:getGround()
	if g and SpireCooking.isFireId(g:getId()) then
		return pos
	end
	return nil
end

function SpireCooking.fireNear(pos, reach)
	reach = reach or C.reach
	for dx = -reach, reach do
		for dy = -reach, reach do
			local p = Position(pos.x + dx, pos.y + dy, pos.z)
			if SpireCooking.fireAt(p) then
				return p
			end
		end
	end
	return nil
end

-- ---------------------------------------------------------------- cooking a dish
local function hasAll(player, recipe)
	for _, i in ipairs(recipe) do
		if SpireFishing.count(player, i) < 1 then
			return false, i
		end
	end
	return true
end

-- Pure-ish: what the window says about a dish for this player: "cook", "missing", "level", "unknown"
function SpireCooking.status(player, d)
	if not SpireCooking.knows(player, d.id) then
		return "unknown"
	end
	if SpireCooking.level(player) < d.level then
		return "level"
	end
	if not hasAll(player, d.recipe) then
		return "missing"
	end
	return "cook"
end

-- Make one dish: the ingredients leave the backpack, the dish (or nothing, if it burns) arrives in it.
-- roll = a number in [0, 1) for the burn (tests pass their own). Returns ok, message.
function SpireCooking.cook(player, d, roll)
	if not SpireCooking.fireNear(player:getPosition()) then
		return false, "Stand at a cooking station: a camp fire, the Hearth, an oven or a fireplace."
	end
	local lvl = SpireCooking.level(player)
	local burn = SpireCooking.burnChance(lvl, d.level)
	if not burn then
		return false, string.format("%s needs Cooking %d. You are Cooking %d.", d.name, d.level, lvl)
	end
	local ok, missing = hasAll(player, d.recipe)
	if not ok then
		return false, string.format("%s needs %s.", d.name, C.ingredients[missing].name)
	end
	for _, i in ipairs(d.recipe) do
		SpireFishing.take(player, i)
	end
	local xp = SpireCooking.xpFor(lvl, d)
	if (roll or math.random()) < burn then
		SpireCooking.addXp(player, math.floor(xp * C.burnXp + 0.5))
		player:getPosition():sendMagicEffect(CONST_ME_POFF)
		return true, string.format("The %s burns! The ingredients are lost.", d.name), "burnt"
	end
	local qname, mult = SpireCooking.quality(lvl, d)
	-- the same cook's dish of the same quality joins the stack already in the backpack (the engine would not stack
	-- items that carry their own name and attributes)
	local q100, stack = math.floor(mult * 100 + 0.5), nil
	if ItemType(d.item):isStackable() then
		local function walk(container)
			for i = 0, container:getSize() - 1 do
				local it = container:getItem(i)
				if it and not stack then
					if it:getId() == d.item and it:getCount() < 100 and tonumber(it:getCustomAttribute("sb_dish_q")) == q100
						and it:getCustomAttribute("sb_cook") == player:getName() and not it:getCustomAttribute("feast_owner") then
						stack = it
					elseif it:isContainer() then
						walk(it)
					end
				end
			end
		end
		local bp = player:getSlotItem(CONST_SLOT_BACKPACK)
		if bp and bp:isContainer() then
			walk(bp)
		end
	end
	local item = not stack and Game.createItem(d.item, 1)
	if stack then
		stack:transform(d.item, stack:getCount() + 1)
	elseif item then
		item:setCustomAttribute("sb_dish_q", math.floor(mult * 100 + 0.5))
		item:setCustomAttribute("sb_cook", player:getName())
		local name = qname and (d.name .. ", " .. qname) or d.name
		item:setAttribute(ITEM_ATTRIBUTE_NAME, name)
		item:setAttribute(ITEM_ATTRIBUTE_DESCRIPTION, string.format("%s meal: %s for %d minutes of play. Cooked by %s.",
			C.families[d.family].name, SpireCooking.effectText(d, mult), C.mealMinutes, player:getName()))
		if player:addItemEx(item, false, INDEX_WHEREEVER, FLAG_NOLIMIT) ~= RETURNVALUE_NOERROR then
			local inbox = player:getStoreInbox()
			if not inbox or inbox:addItemEx(item, INDEX_WHEREEVER, FLAG_NOLIMIT) ~= RETURNVALUE_NOERROR then
				item:remove()
			else
				player:sendTextMessage(MESSAGE_STATUS, "Your backpack is full: the dish went to your Store Inbox.")
				if SpireGive and SpireGive.inboxNote then SpireGive.inboxNote(player) end
			end
		end
	end
	SpireCooking.addXp(player, xp)
	player:getPosition():sendMagicEffect(CONST_ME_HITBYFIRE)
	return true, string.format("You cook %s%s.%s", d.name, qname and (", " .. qname) or "", xp > 0 and "" or " (You have outgrown this dish: no experience.)"), "cooked"
end

-- Try a combination of ingredients. If they make a dish, it goes in the Cookbook (and is cooked if you can).
-- Returns ok, message.
function SpireCooking.try(player, ids, roll)
	local d = SpireCooking.byRecipe[SpireCooking.recipeKey(ids)]
	if not d then
		return false, "Nothing comes of that combination. Nothing was used up."
	end
	local new = SpireCooking.learn(player, d)
	if SpireCooking.level(player) < d.level then
		return true, string.format("%s! You have found a recipe for %s, but it needs Cooking %d. It is in your Cookbook.", new and "A discovery" or "You know this", d.name, d.level)
	end
	local ok, msg = SpireCooking.cook(player, d, roll)
	return ok, (new and ("A discovery: " .. d.name .. " goes in your Cookbook. ") or "") .. msg
end

-- ---------------------------------------------------------------- meals
function SpireCooking.effectText(d, mult)
	local v = SpireCooking.effect(d, mult)
	if d.family == "trail" then
		return string.format("+%d speed", math.floor(v + 0.5))
	end
	return string.format("%s%% %s", (v % 1 == 0) and tostring(math.floor(v)) or string.format("%.1f", v), C.families[d.family].text)
end

local function meal(player)
	return store(player):get("meal")
end
SpireCooking.active = SpireCooking.active or {} -- player id -> meal record (online characters with a meal)

-- The meal now (or nil): { id, family, value, left (seconds of play) }
function SpireCooking.current(player)
	return SpireCooking.active[player:getId()] or meal(player)
end

-- Pure-ish: the meal family's value for this player, or 0 (e.g. SpireCooking.boost(p, "spiced") = 3.5 for +3.5%)
function SpireCooking.boost(player, family)
	local m = SpireCooking.active[player:getId()]
	if m and m.family == family then
		return m.value
	end
	return 0
end

local WARD = { [COMBAT_FIREDAMAGE] = "ward_fire", [COMBAT_ICEDAMAGE] = "ward_ice", [COMBAT_EARTHDAMAGE] = "ward_earth", [COMBAT_ENERGYDAMAGE] = "ward_energy" }

-- The share (0..1) a meal takes off a hit of this damage type: Ironskin off every hit, a Warding meal off its element
function SpireCooking.takenShare(player, combatType)
	local m = SpireCooking.active[player:getId()]
	if not m then
		return 0
	end
	if m.family == "ironskin" or m.family == WARD[combatType] then
		return m.value / 100
	end
	return 0
end

local COND_SUBID = 4612
local function applyConditions(player, m)
	player:removeCondition(CONDITION_ATTRIBUTES, CONDITIONID_DEFAULT, COND_SUBID)
	player:removeCondition(CONDITION_HASTE, CONDITIONID_DEFAULT, COND_SUBID)
	if not m then
		return
	end
	if m.family == "hearty" then -- (Keen works through SpireProgress.onDealt's critical hits)
		local c = Condition(CONDITION_ATTRIBUTES)
		c:setParameter(CONDITION_PARAM_SUBID, COND_SUBID)
		c:setParameter(CONDITION_PARAM_TICKS, -1)
		c:setParameter(CONDITION_PARAM_STAT_MAXHITPOINTSPERCENT, 100 + math.floor(m.value + 0.5))
		player:addCondition(c)
	elseif m.family == "trail" then
		local c = Condition(CONDITION_HASTE)
		c:setParameter(CONDITION_PARAM_SUBID, COND_SUBID)
		c:setParameter(CONDITION_PARAM_TICKS, -1)
		c:setParameter(CONDITION_PARAM_SPEED, math.floor(m.value + 0.5))
		player:addCondition(c)
	end
end

function SpireCooking.stop(player, silent)
	SpireCooking.active[player:getId()] = nil
	store(player):remove("meal")
	applyConditions(player, nil)
	if not silent then
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "You are no longer well fed.")
	end
end

-- Eat a dish (d) of quality mult. feast = from a feast (lasts longer). Replaces any meal before it.
function SpireCooking.eat(player, d, mult, feast)
	local minutes = feast and C.feastMealMinutes or C.mealMinutes
	local m = { id = d.id, family = d.family, value = SpireCooking.effect(d, mult), left = minutes * 60, mana = (C.families[d.family].mana or {})[d.tier] }
	SpireCooking.active[player:getId()] = m
	store(player):set("meal", m)
	applyConditions(player, m)
	player:feed((d.food or 10) * 12)
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format("Well fed: %s for %d minutes of play.", SpireCooking.effectText(d, mult), minutes))
	player:getPosition():sendMagicEffect(CONST_ME_MAGIC_GREEN)
	return m
end

-- At login: the meal comes back with the time it had left
function SpireCooking.restore(player)
	local m = meal(player)
	if m and (m.left or 0) > 0 then
		SpireCooking.active[player:getId()] = m
		applyConditions(player, m)
	end
end

-- Every few seconds while online: the clock runs, Broth's mana arrives
function SpireCooking.tick(player)
	local m = SpireCooking.active[player:getId()]
	if not m then
		return
	end
	m.left = (m.left or 0) - C.tick
	if m.left <= 0 then
		SpireCooking.stop(player)
		return
	end
	if m.mana and m.mana > 0 then
		player:addMana(m.mana)
	end
	store(player):set("meal", m)
end

-- ---------------------------------------------------------------- feasts
-- A dish of two or more ingredients from the backpack set out at the station by the cook: four servings, ten minutes,
-- only the cook's party can eat from it and nobody can pick it up (scripts/spirebound/cooking.lua guards the moves).
function SpireCooking.setFeast(player, dishItem)
	local d = SpireCooking.byItem[dishItem:getId()]
	if not d or #d.recipe < 2 then
		return false, "Only a dish of two or more ingredients makes a feast."
	end
	local station = SpireCooking.fireNear(player:getPosition())
	if not station then
		return false, "Set a feast out at a cooking station."
	end
	local mult = (tonumber(dishItem:getCustomAttribute("sb_dish_q")) or 100) / 100
	local spot = player:getPosition()
	dishItem:remove(1)
	local feast = Game.createItem(d.item, 1, spot)
	if not feast then
		return false, "There is no room for a feast here."
	end
	feast:setCustomAttribute("feast_owner", player:getGuid())
	feast:setCustomAttribute("feast_left", C.feastServings)
	feast:setCustomAttribute("sb_dish_q", math.floor(mult * 100 + 0.5))
	feast:setAttribute(ITEM_ATTRIBUTE_DESCRIPTION, string.format("A feast set out by %s for their party: %d servings.", player:getName(), C.feastServings))
	spot:sendMagicEffect(CONST_ME_GIFT_WRAPS)
	local guid, itemId = player:getGuid(), d.item
	addEvent(function()
		local t = Tile(spot)
		for _, it in ipairs(t and t:getItems() or {}) do
			if it:getId() == itemId and it:getCustomAttribute("feast_owner") == guid then
				it:remove()
				spot:sendMagicEffect(CONST_ME_POFF)
				return
			end
		end
	end, C.feastMinutes * 60 * 1000)
	return true, string.format("You set the %s out as a feast: you and your party can each eat from it (%d servings) for %d minutes, and it lasts %d minutes of play.",
		d.name, C.feastServings, C.feastMinutes, C.feastMealMinutes)
end

-- Pure-ish: may this player eat from (or touch) a feast set by `ownerGuid`?
function SpireCooking.mayEatFeast(player, ownerGuid)
	if player:getGuid() == ownerGuid then
		return true
	end
	local party = player:getParty()
	if not party then
		return false
	end
	local members = party:getMembers() or {}
	table.insert(members, party:getLeader())
	for _, m in ipairs(members) do
		if m and m:getGuid() == ownerGuid then
			return true
		end
	end
	return false
end

function SpireCooking.eatFeast(player, item)
	local owner = item:getCustomAttribute("feast_owner")
	local d = SpireCooking.byItem[item:getId()]
	if not owner or not d then
		return false
	end
	if not SpireCooking.mayEatFeast(player, owner) then
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "This feast was set out for another party.")
		return true
	end
	local fedKey = "feast_fed_" .. player:getGuid()
	if item:getCustomAttribute(fedKey) then
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "You have already had your share of this feast.")
		return true
	end
	SpireCooking.eat(player, d, (tonumber(item:getCustomAttribute("sb_dish_q")) or 100) / 100, true)
	item:setCustomAttribute(fedKey, 1)
	local left = (item:getCustomAttribute("feast_left") or 1) - 1
	if left <= 0 then
		item:getPosition():sendMagicEffect(CONST_ME_POFF)
		item:remove()
	else
		item:setCustomAttribute("feast_left", left)
		item:setAttribute(ITEM_ATTRIBUTE_DESCRIPTION, string.format("A feast by the fire: %d servings left.", left))
	end
	return true
end

-- ---------------------------------------------------------------- using items (from the foods override)
-- A dish from the backpack is eaten; a feast on the ground is shared; an ingredient used on a station opens the
-- cooking window with its dishes first. Returns true when cooking handled this use.
function SpireCooking.onUse(player, item, fromPosition, target, toPosition)
	if SpireCooking.isIngredient(item:getId()) and target and target.isItem and target:isItem() and SpireCooking.isFireId(target:getId()) then
		if SpireCooking.openWindow then
			SpireCooking.openWindow(player, item:getId())
		end
		return true
	end
	local d = SpireCooking.byItem[item:getId()]
	if not d then
		return false
	end
	if item:getCustomAttribute("feast_owner") then
		return SpireCooking.eatFeast(player, item)
	end
	SpireCooking.eat(player, d, (tonumber(item:getCustomAttribute("sb_dish_q")) or 100) / 100, false)
	item:remove(1)
	return true
end

-- ---------------------------------------------------------------- the Journal's Cooking tab
function SpireCooking.journalLines(player)
	local lvl, into = SpireCooking.levelOf(SpireCooking.xp(player))
	local lines = {}
	if lvl >= C.max then
		table.insert(lines, string.format("Cooking %d (the highest).", lvl))
	else
		table.insert(lines, string.format("Cooking %d: %d of %d experience to Cooking %d.", lvl, into, SpireCooking.xpForNext(lvl), lvl + 1))
	end
	local m = SpireCooking.current(player)
	local cur = m and SpireCooking.byId[m.id]
	table.insert(lines, cur and string.format("Well fed: %s (%s), %s of play left.", cur.name, C.families[cur.family].name, SpireWords.count(math.ceil((m.left or 0) / 60), "minute", "minutes"))
		or "Not well fed. Eat a cooked dish for its boost (30 minutes of play, ends on death).")
	table.insert(lines, string.format("Cookbook: %d of %d Floor 1 dishes. Use any camp fire, the Hearth or an oven to cook.", SpireCooking.count(player), #C.dishes))
	for _, d in ipairs(C.dishes) do
		if SpireCooking.knows(player, d.id) then
			table.insert(lines, string.format("  %s (Cooking %d): %s meal, %s.", d.name, d.level, C.families[d.family].name, SpireCooking.effectText(d, 1)))
		else
			table.insert(lines, string.format("  ??? (Cooking %d)", d.level))
		end
	end
	return lines
end
