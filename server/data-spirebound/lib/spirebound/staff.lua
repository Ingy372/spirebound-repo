-- House staff from the Spire Shop (roadmap SH3; catalogue design section 3.6). Company and comfort only: the bank, the
-- private depot and the supplies seller stay features of Spire Manor (and the dearest gold mansion's banker). No staff
-- member banks, stores, buys loot or sells supplies: that would shorten every hunt's round trip, and that is power.
-- tests/test_staff.lua fails the build if one could, and tools/loadtest.py review --only SH3 asks each of them for a
-- bank, a depot and a trade on a real character.
-- One of each per house. Bought with !shop buy (a credit on the account), placed with !staff place <kind> inside a house
-- the character owns (scripts/spirebound/house_staff.lua). The NPCs are npc/house_cook.lua, house_doorkeeper.lua,
-- house_bard.lua and house_gardener.lua; all four answer through SpireStaff.talk below.
SpireStaff = {
	STORE = "spirebound-staff", -- global kv: house id -> { [kind] = { x, y, z, account, guid, outfit, livery } }
	BOOK = "spirebound-guestbook", -- global kv: house id -> { { name, at }, ... } newest last
	BOOK_SIZE = 50,
	GREET_GAP = 600, -- seconds before the Doorkeeper greets (and writes down) the same visitor again
	KINDS = {
		cook = { npc = "Hired Cook", credit = "staff_cook", outfit = "staff_outfit_cook",
			look = { lookType = 128, lookHead = 0, lookBody = 0, lookLegs = 0, lookFeet = 114 },
			alt = { lookType = 136, lookHead = 0, lookBody = 0, lookLegs = 0, lookFeet = 114 } },
		doorkeeper = { npc = "Hired Doorkeeper", credit = "staff_doorkeeper", outfit = "staff_outfit_doorkeeper",
			look = { lookType = 128, lookHead = 114, lookBody = 94, lookLegs = 94, lookFeet = 114 },
			alt = { lookType = 136, lookHead = 114, lookBody = 94, lookLegs = 94, lookFeet = 114 } },
		bard = { npc = "Hired Bard", credit = "staff_bard", outfit = "staff_outfit_bard",
			look = { lookType = 128, lookHead = 78, lookBody = 86, lookLegs = 87, lookFeet = 95 },
			alt = { lookType = 136, lookHead = 78, lookBody = 86, lookLegs = 87, lookFeet = 95 } },
		gardener = { npc = "Hired Gardener", credit = "staff_gardener", outfit = "staff_outfit_gardener",
			look = { lookType = 128, lookHead = 58, lookBody = 82, lookLegs = 59, lookFeet = 76 },
			alt = { lookType = 136, lookHead = 58, lookBody = 82, lookLegs = 59, lookFeet = 76 } },
	},
	LIVERY = "staff_livery",
	-- What a guest might ask any staff member for, and is refused (the words of the bank, the depot and every trade)
	REFUSE_WORDS = { "trade", "offer", "buy", "sell", "deposit", "withdraw", "balance", "transfer", "bank", "depot",
		"stash", "store", "storage", "loot", "supplies", "potion", "mail", "parcel" },
	REFUSAL = "I keep house, nothing more: no money, no storage, no trading. The bank, the depot and the shops are in town.",
	-- The Bard's tunes (placeholder lines; the real music is the client's, SH4)
	TUNES = {
		{ name = "The Long Stair", line = "plays The Long Stair, slow and steady as a climb." },
		{ name = "Hearthgate Reel", line = "strikes up the Hearthgate Reel; feet start tapping." },
		{ name = "Lantern Row", line = "plays Lantern Row, soft as a street at dusk." },
		{ name = "The Fallen Bastion", line = "plays The Fallen Bastion, a march for the brave." },
		{ name = "Highland Air", line = "plays a high, thin Highland Air." },
	},
	-- The Gardener: flower beds (Tibia's roses as placeholders) take the colour the owner picks
	FLOWERS = { white = 3656, red = 3658, blue = 3659, yellow = 3660 },
}
SpireStaff.refused = {} -- character name -> refusals since the start (read by the tests)
SpireStaff.FLOWER_IDS = {}
for _, id in pairs(SpireStaff.FLOWERS) do
	SpireStaff.FLOWER_IDS[id] = true
end
SpireStaff.BY_NPC = {}
for kind, k in pairs(SpireStaff.KINDS) do
	SpireStaff.BY_NPC[k.npc] = kind
end

-- Pure: does this message ask for a bank, a depot, storage or a trade?
function SpireStaff.asksForPower(msg)
	local m = " " .. tostring(msg or ""):lower() .. " "
	for _, w in ipairs(SpireStaff.REFUSE_WORDS) do
		if m:find("%A" .. w) then
			return true
		end
	end
	return false
end

-- Pure: the guest book with a visitor added (newest last, at most BOOK_SIZE); returns the book and whether it changed
function SpireStaff.signBook(book, name, now)
	book = book or {}
	for i = #book, 1, -1 do
		if book[i].name == name and now - book[i].at < SpireStaff.GREET_GAP then
			return book, false
		end
	end
	table.insert(book, { name = name, at = now })
	while #book > SpireStaff.BOOK_SIZE do
		table.remove(book, 1)
	end
	return book, true
end

-- Pure: the guest book as the owner reads it
function SpireStaff.bookText(book)
	local lines = { "The guest book" }
	if not book or #book == 0 then
		table.insert(lines, "(No one has visited yet.)")
	end
	for i = #(book or {}), 1, -1 do
		table.insert(lines, os.date("!%Y-%m-%d %H:%M", book[i].at) .. "  " .. book[i].name)
	end
	return table.concat(lines, "\n")
end

-- Pure: which tune a message asks for (a number, or a name), or nil
function SpireStaff.tuneFor(msg)
	local n = tonumber(tostring(msg or ""):match("(%d+)"))
	if n and SpireStaff.TUNES[n] then
		return n
	end
	local m = tostring(msg or ""):lower()
	for i, t in ipairs(SpireStaff.TUNES) do
		if m:find(t.name:lower(), 1, true) then
			return i
		end
	end
	return nil
end

function SpireStaff.record(houseId)
	return kv.scoped(SpireStaff.STORE):get(tostring(houseId)) or {}
end

function SpireStaff.setRecord(houseId, rec)
	kv.scoped(SpireStaff.STORE):set(tostring(houseId), rec)
end

function SpireStaff.book(houseId)
	return kv.scoped(SpireStaff.BOOK):get(tostring(houseId)) or {}
end

-- The house an NPC stands in, and its staff record
function SpireStaff.houseOf(npc)
	local t = Tile(npc:getPosition())
	return t and t:getHouse()
end

-- Is this character the owner of house h (its gold-house owner, or its paid house's account)?
function SpireStaff.isOwner(player, h)
	if not h then
		return false
	end
	if h:getOwnerGuid() == player:getGuid() then
		return true
	end
	local rec = SpirePaid and SpirePaid.record(h:getName())
	return rec ~= nil and rec.account == player:getAccountId()
end

-- What a staff member says to a message. kind = cook|doorkeeper|bard|gardener. Returns the text (or nil: say nothing).
function SpireStaff.talk(kind, npc, player, msg)
	local h = SpireStaff.houseOf(npc)
	if SpireStaff.asksForPower(msg) then
		SpireStaff.refused[player:getName()] = (SpireStaff.refused[player:getName()] or 0) + 1
		logger.info("[Spirebound] staff: {} refused {} ({}): {}", kind, player:getName(), h and h:getId() or 0, msg)
		return SpireStaff.REFUSAL
	end
	local m = tostring(msg or ""):lower()
	if kind == "cook" then
		local d
		for _, dish in pairs(SpireCooking.byId) do
			if m:find(dish.name:lower(), 1, true) then
				d = dish
			end
		end
		if not d then
			return "Name a dish from your Cookbook and I'll cook it from your ingredients, the same as you would at the fire."
		end
		if not SpireCooking.knows(player, d.id) then
			return "That dish isn't in your Cookbook yet. Find the recipe first."
		end
		-- the same dish, at the same cost, as the player cooking at this kitchen's fire (DESIGN 3.6)
		local ok, said = SpireCooking.cook(player, d)
		logger.info("[Spirebound] staff: the cook made {} for {} ({})", d.id, player:getName(), ok and "ok" or "no")
		return said
	elseif kind == "doorkeeper" then
		if m:find("book") then
			if SpireStaff.isOwner(player, h) then
				player:showTextDialog(2821, SpireStaff.bookText(SpireStaff.book(h:getId())))
				return "Here is the guest book."
			end
			return "The guest book is for the owner's eyes."
		end
		return "Welcome. Every visitor is written in the {book}; the owner may read it."
	elseif kind == "bard" then
		local n = SpireStaff.tuneFor(m)
		if not n then
			local names = {}
			for i, t in ipairs(SpireStaff.TUNES) do
				table.insert(names, i .. ". " .. t.name)
			end
			return "Ask for a tune by name or number: " .. table.concat(names, ", ") .. "."
		end
		npc:say(SpireStaff.TUNES[n].line, TALKTYPE_MONSTER_SAY)
		npc:getPosition():sendMagicEffect(CONST_ME_SOUND_GREEN)
		logger.info("[Spirebound] staff: the bard played tune {} for {}", n, player:getName())
		return nil
	elseif kind == "gardener" then
		local colour = m:match("(%a+)%s*$")
		if not SpireStaff.FLOWERS[colour or ""] then
			return "Which colour should the beds flower in this season: white, red, blue or yellow?"
		end
		if not SpireStaff.isOwner(player, h) then
			return "Only the owner picks the garden's colours."
		end
		local n = SpireStaff.paintGarden(h, colour)
		local rec = SpireStaff.record(h:getId())
		if rec.gardener then
			rec.gardener.colour = colour
			SpireStaff.setRecord(h:getId(), rec)
		end
		logger.info("[Spirebound] staff: the gardener turned {} beds {} in house {}", n, colour, h:getId())
		return string.format("The beds will flower %s. (%d bed%s changed.)", colour, n, n == 1 and "" or "s")
	end
end

-- Every flower bed in house h takes the colour; returns how many changed
function SpireStaff.paintGarden(h, colour)
	local to, n = SpireStaff.FLOWERS[colour], 0
	for _, t in ipairs(SpireServices.houseTiles(h)) do
		for _, it in ipairs(t:getItems() or {}) do
			if SpireStaff.FLOWER_IDS[it:getId()] and it:getId() ~= to then
				it:transform(to)
				n = n + 1
			end
		end
	end
	return n
end

-- A visitor steps into the Doorkeeper's house: greeted by name and written in the guest book (not the owner)
function SpireStaff.visitor(npc, creature)
	local player = creature and creature:isPlayer() and creature
	local h = player and SpireStaff.houseOf(npc)
	local t = player and Tile(player:getPosition())
	if not h or not t or not t:getHouse() or t:getHouse():getId() ~= h:getId() or SpireStaff.isOwner(player, h) then
		return
	end
	local book, changed = SpireStaff.signBook(SpireStaff.book(h:getId()), player:getName(), os.time())
	if changed then
		kv.scoped(SpireStaff.BOOK):set(tostring(h:getId()), book)
		npc:say("Welcome, " .. player:getName() .. ".", TALKTYPE_MONSTER_SAY)
		logger.info("[Spirebound] staff: the doorkeeper of house {} greeted {}", h:getId(), player:getName())
	end
end

-- The NPC type of one kind of staff (called by npc/house_<kind>.lua). Its talk goes only through SpireStaff.talk; the
-- focus module is added WITHOUT its trade keyword, and the type has no shop.
function SpireStaff.registerNpc(kind, npcName, description, greet)
	local k = SpireStaff.KINDS[kind]
	local npcType = Game.createNpcType(npcName)
	local npcConfig = { name = npcName, description = description, health = 100, maxHealth = 100, walkInterval = 0,
		walkRadius = 0, outfit = k.look, flags = { floorchange = false } }
	local keywordHandler = KeywordHandler:new()
	local npcHandler = NpcHandler:new(keywordHandler)
	npcType.onThink = function(npc, interval) npcHandler:onThink(npc, interval) end
	npcType.onAppear = function(npc, creature)
		npcHandler:onAppear(npc, creature)
		if kind == "doorkeeper" then
			SpireStaff.visitor(npc, creature)
		end
	end
	npcType.onDisappear = function(npc, creature) npcHandler:onDisappear(npc, creature) end
	npcType.onMove = function(npc, creature, from, to)
		npcHandler:onMove(npc, creature, from, to)
		if kind == "doorkeeper" then
			SpireStaff.visitor(npc, creature)
		end
	end
	npcType.onSay = function(npc, creature, type, message) npcHandler:onSay(npc, creature, type, message) end
	npcType.onCloseChannel = function(npc, player) npcHandler:onCloseChannel(npc, player) end
	npcHandler:setCallback(CALLBACK_MESSAGE_DEFAULT, function(npc, player, type, msg)
		if not npcHandler:checkInteraction(npc, player) then
			return false
		end
		local said = SpireStaff.talk(kind, npc, player, msg)
		if said then
			npcHandler:say(said, npc, player)
		end
		return true
	end)
	npcHandler:setMessage(MESSAGE_GREET, greet)
	npcHandler:setMessage(MESSAGE_FAREWELL, "Good day, |PLAYERNAME|.")
	npcHandler:addModule(FocusModule:new(), npcName, true, true, false)
	npcType:register(npcConfig)
	return npcType
end
