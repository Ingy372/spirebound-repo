-- Cooking in the game (roadmap QA1). Rules: lib/spirebound/cooking.lua. Eating goes through the foods override
-- (server/core-overrides/scripts/actions/items/foods.lua). Cooking is the window a cooking station opens:
-- ingredients go from the backpack to the dish in the backpack, never onto the ground (Jay, Q102: no stolen food).
local C = SpireCooking.C
SpireCooking.WINDOW, SpireCooking.TRY, SpireCooking.FEAST = 7501, 7502, 7503
local MAX_TRY = 3

local state = {} -- player id -> { list = {dish,...}, picked = {ids}, offer = {ids}, feasts = {items} }
SpireCleanup.add(function(pid) state[pid] = nil end)

local function st(player)
	local s = state[player:getId()]
	if not s then
		s = { picked = {} }
		state[player:getId()] = s
	end
	return s
end

local function burnText(player, d)
	local b = SpireCooking.burnChance(SpireCooking.level(player), d.level)
	if not b or b <= 0 then
		return ""
	end
	return string.format(", %d%% burn", math.floor(b * 100 + 0.5))
end

-- the line for one dish in the window
local function dishLine(player, d)
	local s = SpireCooking.status(player, d)
	if s == "unknown" then
		return string.format("??? (Cooking %d)", d.level)
	end
	local qname, mult = SpireCooking.quality(SpireCooking.level(player), d)
	local what = SpireCooking.effectText(d, mult)
	if s == "level" then
		return string.format("%s: needs Cooking %d", d.name, d.level)
	elseif s == "missing" then
		return string.format("%s: %s (missing ingredients)", d.name, what)
	end
	return string.format("%s: %s%s%s, ready", d.name, what, qname and (", " .. qname) or "", burnText(player, d))
end

local function header(player)
	local lvl, into = SpireCooking.levelOf(SpireCooking.xp(player))
	local lines = {}
	if lvl >= C.max then
		table.insert(lines, string.format("Cooking %d (the highest).", lvl))
	else
		table.insert(lines, string.format("Cooking %d (%d of %d experience to Cooking %d).", lvl, into, SpireCooking.xpForNext(lvl), lvl + 1))
	end
	local m = SpireCooking.current(player)
	local d = m and SpireCooking.byId[m.id]
	if d then
		table.insert(lines, string.format("Well fed: %s, %s of play left.", d.name, SpireWords.count(math.ceil((m.left or 0) / 60), "minute", "minutes")))
	end
	table.insert(lines, string.format("Cookbook: %d of %d Floor 1 dishes found.", SpireCooking.count(player), #C.dishes))
	if not SpireCooking.fireNear(player:getPosition()) then
		table.insert(lines, "Stand at a cooking station (a camp fire, the Hearth, an oven or a fireplace) to cook.")
	end
	return table.concat(lines, "\n")
end

-- The main window: every Floor 1 dish (unknown ones as ???), Cook / Try new / Feast / Close
function SpireCooking.openWindow(player, withIngredient)
	local s = st(player)
	if withIngredient then
		s.picked = { withIngredient }
		return SpireCooking.openTry(player)
	end
	s.list = {}
	local w = ModalWindow(SpireCooking.WINDOW, "Cooking", header(player) .. "\n\nPick a dish and press Cook, or try new ingredients together to find a recipe.")
	local ready, rest = {}, {}
	for _, d in ipairs(C.dishes) do
		table.insert(SpireCooking.status(player, d) == "cook" and ready or rest, d)
	end
	for _, group in ipairs({ ready, rest }) do
		for _, d in ipairs(group) do
			table.insert(s.list, d)
			w:addChoice(#s.list, dishLine(player, d))
		end
	end
	w:addButton(1, "Cook")
	w:addButton(2, "Try new")
	w:addButton(3, "Feast")
	w:addButton(4, "Close")
	w:setDefaultEnterButton(1)
	w:setDefaultEscapeButton(4)
	w:sendToPlayer(player)
	player:registerEvent("SpireCookingWindow")
	return true
end

-- the ingredients in this player's backpack (distinct ids, in a fixed order)
local function ingredientsHeld(player)
	local out = {}
	for id, ing in pairs(C.ingredients) do
		if SpireFishing.count(player, id) > 0 then
			table.insert(out, id)
		end
	end
	table.sort(out, function(a, b) return C.ingredients[a].name < C.ingredients[b].name end)
	return out
end

local function pickedText(s)
	if #s.picked == 0 then
		return "nothing yet"
	end
	local names = {}
	for _, id in ipairs(s.picked) do
		table.insert(names, C.ingredients[id] and C.ingredients[id].name or tostring(id))
	end
	return table.concat(names, " + ")
end

-- The "try a new combination" window: add up to three ingredients from the backpack, then Cook these
function SpireCooking.openTry(player)
	local s = st(player)
	s.offer = ingredientsHeld(player)
	local w = ModalWindow(SpireCooking.TRY, "Try a new combination",
		string.format("Together: %s.\n\nAdd one to three ingredients from your backpack, then press Cook these. If they make a dish it goes in your Cookbook for good; if not, nothing is used up.", pickedText(s)))
	for i, id in ipairs(s.offer) do
		w:addChoice(i, string.format("%s (%d)", C.ingredients[id].name, SpireFishing.count(player, id)))
	end
	w:addButton(1, "Add")
	w:addButton(2, "Cook these")
	w:addButton(3, "Clear")
	w:addButton(4, "Back")
	w:setDefaultEnterButton(1)
	w:setDefaultEscapeButton(4)
	w:sendToPlayer(player)
	player:registerEvent("SpireCookingWindow")
	return true
end

-- The feast window: the combined dishes in the backpack
function SpireCooking.openFeast(player)
	local s = st(player)
	s.feasts = {}
	for _, d in ipairs(C.dishes) do
		if #d.recipe >= 2 and player:getItemCount(d.item) > 0 then
			table.insert(s.feasts, d)
		end
	end
	if #s.feasts == 0 then
		player:sendTextMessage(MESSAGE_STATUS, "A feast needs a dish of two or more ingredients in your backpack.")
		return SpireCooking.openWindow(player)
	end
	local w = ModalWindow(SpireCooking.FEAST, "Set out a feast",
		string.format("A feast feeds you and your party: %d servings for %d minutes, and each meal from it lasts %d minutes of play. Nobody outside your party can eat it or pick it up.",
			C.feastServings, C.feastMinutes, C.feastMealMinutes))
	for i, d in ipairs(s.feasts) do
		w:addChoice(i, d.name)
	end
	w:addButton(1, "Set out")
	w:addButton(2, "Back")
	w:setDefaultEnterButton(1)
	w:setDefaultEscapeButton(2)
	w:sendToPlayer(player)
	player:registerEvent("SpireCookingWindow")
	return true
end

-- a dish in the backpack (not a feast), best quality first
local function dishItem(player, itemId)
	local best
	local function walk(container)
		for i = 0, container:getSize() - 1 do
			local it = container:getItem(i)
			if it then
				if it:getId() == itemId and not it:getCustomAttribute("feast_owner") then
					if not best or (tonumber(it:getCustomAttribute("sb_dish_q")) or 100) > (tonumber(best:getCustomAttribute("sb_dish_q")) or 100) then
						best = it
					end
				end
				if it:isContainer() then
					walk(it)
				end
			end
		end
	end
	local bp = player:getSlotItem(CONST_SLOT_BACKPACK)
	if bp and bp:isContainer() then
		walk(bp)
	end
	return best
end

local function say(player, ok, msg)
	player:sendTextMessage(ok and MESSAGE_EVENT_ADVANCE or MESSAGE_STATUS, msg)
end

local window = CreatureEvent("SpireCookingWindow")
function window.onModalWindow(player, windowId, buttonId, choiceId)
	if windowId ~= SpireCooking.WINDOW and windowId ~= SpireCooking.TRY and windowId ~= SpireCooking.FEAST then
		return true
	end
	local s = st(player)
	if windowId == SpireCooking.WINDOW then
		if buttonId == 1 then
			local d = s.list and s.list[choiceId]
			if not d then
				return true
			end
			if not SpireCooking.knows(player, d.id) then
				say(player, false, "You have not found this recipe yet. Try ingredients together to find it.")
			else
				say(player, SpireCooking.cook(player, d))
			end
			SpireCooking.openWindow(player)
		elseif buttonId == 2 then
			s.picked = {}
			SpireCooking.openTry(player)
		elseif buttonId == 3 then
			SpireCooking.openFeast(player)
		end
	elseif windowId == SpireCooking.TRY then
		if buttonId == 1 then
			local id = s.offer and s.offer[choiceId]
			if id and #s.picked < MAX_TRY then
				local have = false
				for _, p in ipairs(s.picked) do
					have = have or p == id
				end
				if not have then
					table.insert(s.picked, id)
				end
			elseif #s.picked >= MAX_TRY then
				say(player, false, "Three ingredients at most.")
			end
			SpireCooking.openTry(player)
		elseif buttonId == 2 then
			if #s.picked == 0 then
				say(player, false, "Add an ingredient first.")
				return SpireCooking.openTry(player)
			end
			say(player, SpireCooking.try(player, s.picked))
			s.picked = {}
			SpireCooking.openWindow(player)
		elseif buttonId == 3 then
			s.picked = {}
			SpireCooking.openTry(player)
		else
			SpireCooking.openWindow(player)
		end
	elseif windowId == SpireCooking.FEAST then
		if buttonId == 1 then
			local d = s.feasts and s.feasts[choiceId]
			local it = d and dishItem(player, d.item)
			if it then
				say(player, SpireCooking.setFeast(player, it))
			end
		else
			SpireCooking.openWindow(player)
		end
	end
	return true
end
window:register()

-- using a station opens the window (from the next tile at most)
local station = Action()
function station.onUse(player, item, fromPosition, target, toPosition, isHotkey)
	local pos = item:getPosition()
	if pos.x ~= CONTAINER_POSITION and player:getPosition():getDistance(pos) > C.reach then
		player:sendCancelMessage("Step up to the fire to cook.")
		return true
	end
	if SpireTour and SpireTour.active(player) then -- HB7: nothing in a toured house can be used
		player:sendCancelMessage("You are on a tour: look, but don't touch.")
		return true
	end
	SpireCooking.openWindow(player)
	return true
end
for _, id in ipairs(C.fires) do
	station:id(id)
end
station:register()

-- ingredients are never put down on a fire (that was the old way, and food on the ground can be taken: Q102);
-- feasts never move at all
local move = EventCallback("SpireCookingMove")
function move.playerOnMoveItem(player, item, count, fromPosition, toPosition, fromCylinder, toCylinder)
	if item:getCustomAttribute("feast_owner") then
		player:sendCancelMessage("A feast stays by the fire until it is eaten.")
		return false
	end
	if toPosition and toPosition.x ~= CONTAINER_POSITION and SpireCooking.isIngredient(item:getId())
		and SpireCooking.fireAt(Position(toPosition.x, toPosition.y, toPosition.z)) then
		player:sendCancelMessage("Use the fire to open the cooking window: your food stays in your backpack.")
		if player:getPosition():getDistance(toPosition) <= C.reach then
			SpireCooking.openWindow(player, item:getId())
		end
		return false
	end
	return true
end
move:register()

-- the meal clock: a tick for everyone who is well fed
local tick = GlobalEvent("SpireCookingTick")
function tick.onThink(interval)
	for pid in pairs(SpireCooking.active) do
		local p = Player(pid)
		if p then
			SpireCooking.tick(p)
		else
			SpireCooking.active[pid] = nil
		end
	end
	return true
end
tick:interval(C.tick * 1000)
tick:register()

local login = CreatureEvent("SpireCookingLogin")
function login.onLogin(player)
	SpireCooking.restore(player)
	player:registerEvent("SpireCookingWindow")
	player:registerEvent("SpireCookingDeath")
	return true
end
login:register()

-- a meal ends with death (design 4)
local death = CreatureEvent("SpireCookingDeath")
function death.onDeath(creature)
	local p = creature:getPlayer()
	if p and SpireCooking.current(p) then
		SpireCooking.stop(p, true)
	end
	return true
end
death:register()

local logout = CreatureEvent("SpireCookingLogout")
function logout.onLogout(player)
	SpireCooking.active[player:getId()] = nil -- (the stored meal keeps its time left for the next login)
	return true
end
logout:register()

-- !cooking: the skill, the meal and the window, anywhere (cooking itself needs a station)
local talk = TalkAction("!cooking")
function talk.onSay(player, words, param)
	SpireCooking.openWindow(player)
	return true
end
talk:groupType("normal")
talk:register()

-- the Cookbook rows on the Discoveries page
local startup = GlobalEvent("SpireCookingStartup")
function startup.onStartup()
	if SpireDiscoveries and SpireDiscoveries.register then
		for _, d in ipairs(C.dishes) do
			SpireDiscoveries.register("cookbook", d.id, d.name, 1)
		end
	end
	return true
end
startup:register()
