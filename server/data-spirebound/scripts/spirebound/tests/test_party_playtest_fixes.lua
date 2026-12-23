-- Fixes from Claude's party playtest, 2026-11-26 (docs/playtests/2026-11-26-HANDOFF-floor1-fixes.md).
local HERE = WorldPoints.temple_hearthgate

-- A stand-in player for gear hand-outs: a real backpack, a real "hand" and a real stand-in Store Inbox on the ground.
-- full = the backpack refuses everything (no free slot), like a real player's would.
local function gearPlayer(full)
	local p = { bp = Game.createItem(2854, 1, HERE), hand = Game.createItem(2854, 1, HERE), inbox = Game.createItem(2854, 1, HERE), msgs = {} }
	if full then -- really full: every slot taken
		for _ = 1, p.bp:getCapacity() do
			p.bp:addItem(3264, 1)
		end
	end
	function p:isPlayer() return true end
	function p:getStoreInbox() return self.inbox end
	function p:sendTextMessage(_, m) table.insert(self.msgs, m) end
	function p:getSlotItem(slot)
		if slot == CONST_SLOT_BACKPACK then return self.bp end
		if slot == CONST_SLOT_LEFT then return self.hand:getItem(0) end
	end
	function p:addItemEx(item, drop, slot, flags)
		SpireTest.eq(drop, false, "never allowed to drop on the floor")
		if slot == CONST_SLOT_LEFT then
			return self.hand:getSize() == 0 and self.hand:addItemEx(item) or RETURNVALUE_NOTENOUGHROOM
		end
		if full then return RETURNVALUE_NOTENOUGHROOM end
		return self.bp:addItemEx(item)
	end
	function p:clear()
		self.bp:remove(); self.hand:remove(); self.inbox:remove()
	end
	return p
end

SpireTest.add("party fixes P1-1: quest gear goes in the backpack, never the floor", function()
	local p = gearPlayer(false)
	local item, where = SpireGear.make(p, "f1_vanguard_sword")
	SpireTest.eq(item ~= nil and item:getName(), "Average Hearthguard Sword", "made")
	SpireTest.eq(where, "bag", "in the backpack")
	SpireTest.eq(p.bp:getSize(), 1, "one item in the backpack")
	p:clear()
end)

SpireTest.add("party fixes P1-1: a full backpack sends quest gear to the Store Inbox, and says so", function()
	local p = gearPlayer(true)
	local item, where = SpireGear.make(p, "f1_vanguard_sword")
	SpireTest.eq(item ~= nil, true, "still made")
	SpireTest.eq(where, "inbox", "went to the Store Inbox")
	SpireTest.eq(p.inbox:getSize(), 1, "it is in the inbox")
	SpireTest.eq((p.msgs[1] or ""):find("Store Inbox", 1, true) ~= nil, true, "the player is told: " .. tostring(p.msgs[1]))
	SpireTest.eq(SpireGear.defOf(p.inbox:getItem(0)).id, "f1_vanguard_sword", "it keeps its Spirebound identity")
	p:clear()
end)

SpireTest.add("party fixes P1-5: Dorrow's weapon goes straight into the hand, the old one to the backpack", function()
	local p = gearPlayer(false)
	p.hand:addItem(3270, 1) -- the starter club
	local item, where = SpireGear.equip(p, "f1_vanguard_sword")
	SpireTest.eq(where, "hand", "equipped")
	SpireTest.eq(p:getSlotItem(CONST_SLOT_LEFT):getName(), "Average Hearthguard Sword", "the new weapon is in hand")
	SpireTest.eq(p.bp:getSize(), 1, "the old weapon moved to the backpack")
	SpireTest.eq(p.bp:getItem(0):getId(), 3270, "and it is the club")
	SpireTest.eq(SpireGear.whereLine("hand"):find("in your hand", 1, true) ~= nil, true, "Dorrow says where it went")
	p:clear()
end)

SpireTest.add("party fixes P1-5: no room for the old weapon: the new one goes to the backpack or inbox instead", function()
	local p = gearPlayer(true)
	p.hand:addItem(3270, 1)
	local item, where = SpireGear.equip(p, "f1_vanguard_sword")
	SpireTest.eq(item ~= nil, true, "still given")
	SpireTest.eq(where, "inbox", "full backpack: Store Inbox")
	SpireTest.eq(p:getSlotItem(CONST_SLOT_LEFT):getId(), 3270, "the old weapon stays in hand")
	SpireTest.eq(SpireGear.whereLine("bag"):find("drag it into your weapon hand", 1, true) ~= nil, true, "bag line explains")
	p:clear()
end)

-- A stand-in party member: storage values, a position, an id
local function member(id, dx)
	local p = { id = id, pos = Position(HERE.x + dx, HERE.y, HERE.z), st = {}, msgs = {} }
	function p:getId() return self.id end
	function p:getPosition() return self.pos end
	function p:getStorageValue(k) return self.st[k] or -1 end
	function p:setStorageValue(k, v) self.st[k] = v end
	function p:sendTextMessage(_, m) table.insert(self.msgs, m) end
	function p:getParty() return self.party end
	return p
end

SpireTest.add("party fixes P1-3: a kill counts for every party member nearby, once each", function()
	local tank, healer, far = member(910001, 0), member(910002, 3), member(910003, 60)
	local party = { getMembers = function() return { healer, far } end, getLeader = function() return tank end }
	tank.party, healer.party, far.party = party, party, party
	local target = { getId = function() return 990001 end, getPosition = function() return HERE end }
	local q = SpireQuests.get("q1_iron1")
	for _, p in ipairs({ tank, healer, far }) do
		p:setStorageValue(q.storage, 1)
		p:setStorageValue(q.killStorage, 0)
	end
	-- onKill fires for the top damage dealer and for the last hitter: each member must count once
	for _, killer in ipairs({ tank, healer }) do
		for _, m in ipairs(SpireProgress.killCredit("quest-test", killer, target)) do
			SpireQuests.countKill(m, q.target)
		end
	end
	SpireTest.eq(tank:getStorageValue(q.killStorage), 1, "the tank counts it")
	SpireTest.eq(healer:getStorageValue(q.killStorage), 1, "the healer counts it too (once)")
	SpireTest.eq(far:getStorageValue(q.killStorage), 0, "a member 60 tiles away does not")
	local solo = member(910004, 1)
	SpireTest.eq(#SpireProgress.killCredit("quest-test", solo, { getId = function() return 990002 end, getPosition = function() return HERE end }), 1, "no party: the killer alone")
end)

SpireTest.add("party fixes P1-2: no shop passes the 'ignore capacity' tick on", function()
	local p = io.popen("ls data-spirebound/npc/*.lua 2>/dev/null")
	local bad, n = {}, 0
	for path in p:lines() do
		local f = io.open(path, "r")
		local text = f and f:read("*a") or ""
		if f then f:close() end
		if text:find("sellItem", 1, true) then
			n = n + 1
			if not text:find("0, false, inBackpacks", 1, true) or text:find("0, ignore, inBackpacks", 1, true) then
				table.insert(bad, path:match("[^/]+$"))
			end
		end
	end
	p:close()
	SpireTest.eq(n >= 60, true, "found the shops (" .. n .. ")")
	SpireTest.eq(table.concat(bad, ", "), "", "shops that still pass the tick on")
end)

SpireTest.add("party fixes P2-6: inns buy meat; QA4: looted coins stay in the backpack", function()
	SpireTest.eq(configKeys.AUTOBANK ~= nil, true, "this engine knows autoBank")
	SpireTest.eq(configManager.getBoolean(configKeys.AUTOBANK), false, "looted coins stay in the backpack (Jay, Q76)")
	local f = io.open("data-spirebound/npc/hearthgate_innkeeper.lua", "r")
	local text = f:read("*a")
	f:close()
	SpireTest.eq(text:find('itemName = "meat", clientId = 3577, buy = 5, sell = 2', 1, true) ~= nil, true, "Roan buys meat")
end)

-- A stand-in player for the autoloot default: real KV storage under a test name
local function kvPlayer(tag)
	local p = { feats = {} }
	function p:kv() return { scoped = function(_, name) return kv.scoped("spiretest-" .. tag .. "-" .. name) end } end
	function p:getFeature(f) return self.feats[f] end
	function p:setFeature(f, v) self.feats[f] = v end
	return p
end

SpireTest.add("party fixes P1-4: autoloot is on for a new character, once, and !autoloot off sticks", function()
	local tag = "autoloot" .. os.time()
	local p = kvPlayer(tag)
	SpireTest.eq(SpireQuests.autolootDefault(p), true, "first login switches it on")
	SpireTest.eq(p:getFeature(Features.AutoLoot), 1, "autoloot on")
	p:setFeature(Features.AutoLoot, 0) -- the player says !autoloot off
	SpireTest.eq(SpireQuests.autolootDefault(p), false, "a later login leaves it alone")
	SpireTest.eq(p:getFeature(Features.AutoLoot), 0, "still off")
	kv.scoped("spiretest-" .. tag .. "-spirebound"):remove("autoloot-default")
end)

SpireTest.add("party fixes P2-12: !spells before a path shows each path's first spells", function()
	local text = table.concat(SpireGuide.previewLines(), "\n")
	for _, voc in ipairs({ 1, 2, 3, 4 }) do
		SpireTest.eq(text:find(Vocation(voc):getName() .. ":", 1, true) ~= nil, true, "lists " .. Vocation(voc):getName())
	end
	SpireTest.eq(select(2, text:gsub("%(level %d+%)", "")) >= 4, true, "lists spells: " .. text)
end)

-- A stand-in for the death rules: experience, blessings, level, difficulty in real KV storage under a test name
local function deathPlayer(tag, mode, level, exp)
	local p = { exp = exp, level = level, bless = {}, added = 0, removed = 0 }
	local store = function(name) return kv.scoped("spiretest-" .. tag .. "-" .. name) end
	function p:kv() return { scoped = function(_, name) return store(name) end } end
	function p:getExperience() return self.exp end
	function p:addExperience(n) self.exp = self.exp + n; self.added = self.added + n end
	function p:removeExperience(n) self.exp = self.exp - n; self.removed = self.removed + n end
	function p:getLevel() return self.level end
	function p:hasBlessing(b) return self.bless[b] == true end
	function p:addBlessing(b) self.bless[b] = true end
	function p:removeBlessing(b) self.bless[b] = nil end
	function p:sendTextMessage(_, t) self.told = t end
	store("spirebound"):set("difficulty", mode)
	return p, store
end

SpireTest.add("party fixes P1-5b: experience the engine took from a young Normal climber comes back after the respawn", function()
	local tag = "deathxp" .. os.time()
	local p, store = deathPlayer(tag, Difficulty.NORMAL, 24, 195178)
	store("spirebound"):set("deathExpTarget", 214935) -- what the loss hook wrote down before the engine took 19,757
	SpireTest.eq(SpireDifficulty.settleExperience(p), 19757, "the difference is given back")
	SpireTest.eq(p:getExperience(), 214935, "back where it was")
	SpireTest.eq(SpireDifficulty.settleExperience(p), 0, "only once")
	-- the engine honoured the return: nothing to fix
	store("spirebound"):set("deathExpTarget", 214935)
	SpireTest.eq(SpireDifficulty.settleExperience(p), 0, "already right: no change")
	-- Hardcore wants more than the engine took
	store("spirebound"):set("deathExpTarget", 200000)
	SpireTest.eq(SpireDifficulty.settleExperience(p), -14935, "the heavier Hardcore loss is taken")
	SpireTest.eq(p:getExperience(), 200000, "down to the target")
end)

SpireTest.add("party fixes P1-5c: Normal climbers below 30 get their blessings back at login; others don't", function()
	local tag = "bless" .. os.time()
	local p = deathPlayer(tag .. "n", Difficulty.NORMAL, 29, 0)
	SpireTest.eq(SpireDifficulty.youngBlessings(p), SpireDifficulty.BLESSINGS, "the first login: all given")
	for b = 2, SpireDifficulty.BLESSINGS do -- a death took all but the first (what the playtest characters had left)
		p.bless[b] = nil
	end
	SpireTest.eq(SpireDifficulty.youngBlessings(p), SpireDifficulty.BLESSINGS - 1, "the missing ones are given")
	SpireTest.eq(p:hasBlessing(5), true, "fully blessed")
	SpireTest.eq(SpireDifficulty.youngBlessings(p), 0, "nothing more next time")
	local h = deathPlayer(tag .. "h", Difficulty.HARDCORE, 29, 0)
	SpireTest.eq(SpireDifficulty.youngBlessings(h), 0, "Hardcore keeps its item risk")
	local old = deathPlayer(tag .. "o", Difficulty.NORMAL, 30, 0)
	SpireTest.eq(SpireDifficulty.youngBlessings(old), 0, "from level 30 the priest sells them (Q77)")
	-- QA3: reaching 30 takes the free blessings back, so the first death there is a standard one
	SpireTest.eq(SpireDifficulty.endFreeBlessings(p), 0, "still 29: kept")
	p.level = 30
	SpireTest.eq(SpireDifficulty.endFreeBlessings(p), SpireDifficulty.BLESSINGS, "at 30 the gifts are taken back")
	SpireTest.eq(p:hasBlessing(1), false, "no blessing left")
	SpireTest.eq(SpireDifficulty.endFreeBlessings(p), 0, "only once")
	old.bless[2] = true -- bought from the priest, never gifted
	SpireTest.eq(SpireDifficulty.endFreeBlessings(old), 0, "bought blessings are kept")
end)

SpireTest.add("party fixes: fighting with no weapon in hand is noticed", function()
	SpireTest.eq(SpireProgress.armedPure({ WEAPON_NONE, WEAPON_NONE }), false, "empty hands")
	SpireTest.eq(SpireProgress.armedPure({ WEAPON_NONE, WEAPON_SHIELD }), false, "only a shield")
	SpireTest.eq(SpireProgress.armedPure({ WEAPON_SWORD, WEAPON_SHIELD }), true, "a sword and a shield")
	SpireTest.eq(SpireProgress.armedPure({ WEAPON_WAND, WEAPON_NONE }), true, "a wand")
end)

SpireTest.add("party fixes PT4: strong potions can be drunk on Floor 1 (level 14, not Tibia's 50)", function()
	local f = io.open("data/scripts/actions/items/potions.lua", "r")
	SpireTest.eq(f ~= nil, true, "the potion script is there")
	local text = f:read("*a")
	f:close()
	SpireTest.eq(text:find("[236] = { health = { 250, 350 }", 1, true) ~= nil and text:find("level = 14, flask = 283, description = \"Only Vanguards", 1, true) ~= nil, true, "strong health from level 14")
	SpireTest.eq(text:find("[237] = { mana = { 115, 185 }, level = 14,", 1, true) ~= nil, true, "strong mana from level 14")
end)

-- First-hours playtest, 2026-12-23: the engine printed "You lost 415 experience" to a level-12 Normal climber it then said
-- was spared. The loss now goes through the engine's own Player:onLoseExperience (honoured), via SpireHooks.lose.
SpireTest.add("death loss: the engine's own onLoseExperience runs our rules (0 for a Normal climber below 30)", function()
	-- (Player:onLoseExperience itself lives in the engine's events scripts, not visible here: proved by a real death)
	SpireTest.eq(type(SpireHooks.loseFns.difficulty), "function", "the difficulty rule is hooked in")
	local tag = "loss" .. os.time()
	local p, store = deathPlayer(tag, Difficulty.NORMAL, 12, 20000)
	function p:getHealth() return 0 end
	function p:getSkull() return SKULL_NONE end
	SpireTest.eq(SpireHooks.loseExperience(p, 415), 0, "a young Normal climber loses nothing")
	SpireTest.eq(tonumber(store("spirebound"):get("youngGrace")), 415, "and is told after the respawn what was kept")
	SpireTest.eq(tonumber(store("spirebound"):get("deathExpTarget")), 20000, "the safety net agrees: nothing to fix")
	local h, hs = deathPlayer(tag .. "h", Difficulty.HARDCORE, 40, 900000)
	function h:getHealth() return 0 end
	function h:getSkull() return SKULL_NONE end
	SpireTest.eq(SpireHooks.loseExperience(h, 1000) > 1000, true, "Hardcore loses more than the engine's own amount")
	store("spirebound"):remove("youngGrace")
	store("spirebound"):remove("deathExpTarget")
	hs("spirebound"):remove("deathExpTarget")
end)
