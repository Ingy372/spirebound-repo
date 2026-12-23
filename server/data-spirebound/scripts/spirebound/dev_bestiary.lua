-- FB2 (roadmap, 2026-12-22): every Floor 1 and 2 monster no other test touched, fought by a real character on a test
-- copy, run by `python3 tools/fb2_review.py`. Only when the server was started with SPIRE_LOADTEST=1, and only for the
-- loadbotN@localhost test accounts. The fight is the bot's own attack packets and spells; these commands set up and read.
--   /fb2 go                   an open field with nothing in it (monsters within 9 tiles are removed)
--   /fb2 foe <monster> <hp>   a real monster 2 tiles away, its health cut to <hp> (its experience and loot are its own);
--                             its id goes to the spar file; the experience is counted from here
--   /fb2 heal                 full health and mana, from a pool of 30,000 (the test is the monster's death, not the
--                             character's)
--   /fb2 read                 is the foe dead yet; if it is, what it dropped (left in its corpse, or moved into the
--                             backpack by the engine's autoloot), against its loot table
--   /fb2 finish               a foe still alive dies to the character's own hit (the engine's real kill path), noted
--   /fb2 xp                   experience gained since the foe, the character's level and stamina
--   /fb2 adopt                the addon hunt's target that the hunt itself brought out (the Page-Thief) becomes the foe
--   /fb2 dusk ...             the Dusk elites through their writ (below)
if os.getenv("SPIRE_LOADTEST") ~= "1" then
	return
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

local function sparfile(player)
	return "spar_" .. player:getName():gsub("%W", "_") .. ".txt"
end

local function free(pos)
	for r = 0, 4 do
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

-- the open field: the grass west of the Smugglers' Cellar camp that /ai4 go open uses, emptied first
local FIELD = Position(1345, 1222, 7)

local function clearAround(pos)
	for _, cr in ipairs(Game.getSpectators(pos, false, false, 9, 9, 9, 9) or {}) do
		if cr:isMonster() and not cr:getMaster() then
			cr:remove()
		end
	end
end

-- Pure: every item id a monster type can drop (its loot rows and the rows inside its bags)
local function lootIds(rows, into)
	into = into or {}
	for _, l in ipairs(rows or {}) do
		into[l.itemId] = true
		if l.childLoot then
			lootIds(l.childLoot, into)
		end
	end
	return into
end

-- The drops our own scripts add on top of a monster's table (scripts/spirebound/gear.lua): Hearth Shards on the monsters
-- listed for them, and the gear ladder's, rare and quality weapons. Allowed, and named apart as extras.
local function extra(name, id)
	local shards = SpireGearData and SpireGearData.shardMonsters and SpireGearData.shardMonsters[name]
	if shards then
		for grade in pairs(shards) do
			if SpireGearData.tokens[1][grade] == id then
				return "shard"
			end
		end
	end
	if SpireGear and SpireGear.byItem and SpireGear.byItem[id] then
		return "gear"
	end
end

local STURDY = 30000

local crafting = {} -- by player id and recipe: what the bot carried before the crafter
local taskBefore = {} -- by player id: the hand-in test's numbers before the last kill
local fights = {} -- by player id: { id, name, xp, bag, dead, items, outside, finished }

-- what the character carries, item id -> count (the engine's autoloot moves a kill's drop from the corpse into it)
local function carried(player)
	local n, bag = {}, player:getSlotItem(CONST_SLOT_BACKPACK)
	if bag and bag:isContainer() then
		for _, it in ipairs(Container(bag.uid):getItems(true) or {}) do
			n[it:getId()] = (n[it:getId()] or 0) + it:getCount()
		end
	end
	return n
end

local function readCorpse(pid, pos, corpseId)
	local f = fights[pid]
	local tile = f and Tile(pos)
	if not tile then
		return
	end
	local items, outside = {}, {}
	local allowed = lootIds(MonsterType(f.name):getLoot())
	for _, it in ipairs(tile:getItems() or {}) do
		if it:getId() == corpseId and it:isContainer() then
			for _, inner in ipairs(Container(it.uid):getItems(true) or {}) do
				local id = inner:getId()
				table.insert(items, id .. "x" .. inner:getCount())
				if not allowed[id] and not inner:isContainer() then
					table.insert(extra(f.name, id) and f.extras or outside, id)
				end
			end
			it:remove()
		end
	end
	-- and what arrived in the backpack since the foe came out (autoloot)
	local player = Player(pid)
	if player then
		for id, count in pairs(carried(player)) do
			local more = count - (f.bag[id] or 0)
			if more > 0 then
				table.insert(items, id .. "x" .. more)
				if not allowed[id] and not ItemType(id):isContainer() then
					table.insert(extra(f.name, id) and f.extras or outside, id)
				end
			end
		end
	end
	f.items, f.outside, f.read = items, outside, true
end

local death = CreatureEvent("SpireFb2Death")
function death.onDeath(creature, corpse, killer, mostDamageKiller)
	for pid, f in pairs(fights) do
		if f.id == creature:getId() then
			f.dead = true
			f.killer = killer and killer:getName() or "none"
			local pos, cid = creature:getPosition(), corpse and corpse:getId() or MonsterType(f.name):corpseId()
			addEvent(readCorpse, 300, pid, Position(pos.x, pos.y, pos.z), cid) -- the loot goes in as the corpse falls
		end
	end
	return true
end
death:register()

-- The Dusk elites met through their real event: the writ is bought from Quartermaster Reyne in her own words, its
-- packs come from the writ's own spawner and the elite comes out when the writ's own kill count reaches its mark.
-- The one shortcut: the count starts at one short of the mark (29 of 30), so the character's single Dusk kill brings
-- the elite out; the other 29 kills are the same kill (test_dusk.lua counts them).
--   /fb2 dusk reyne           stand beside Quartermaster Reyne with gold in the bank for the writ
--   /fb2 dusk ground          go into the writ's ground, the count one short, a pack out (its first to the spar file)
--   /fb2 dusk target          the writ's elite if it is out, else the nearest of its pack, to the spar file
--   /fb2 dusk finish          an elite still alive dies to the character's own hit (noted)
--   /fb2 dusk read            the writ's ground, count, elite out and dead, and the character's Dusk Marks
local function spar(player, id)
	local f = io.open(sparfile(player), "w")
	if f then
		f:write(tostring(id or 0))
		f:close()
	end
end

local function writTarget(player, w)
	local best, bd, elite
	local p = player:getPosition()
	for cid in pairs(w and w.spawned or {}) do
		local m = Monster(cid)
		local tag = SpireDusk.tag[cid]
		if m and tag then
			local q = m:getPosition()
			local d = math.max(math.abs(q.x - p.x), math.abs(q.y - p.y)) - (tag.elite and 100 or 0)
			if not bd or d < bd then
				best, bd, elite = m, d, tag.elite
			end
		end
	end
	return best, elite
end

local finishedElite = {}

local function duskCmd(player, rest)
	local K, D = SpireDusk, SpireDuskData
	local w = K.active[player:getGuid()]
	if rest == "reyne" then
		local home = SpireNpcPick.homes()["Quartermaster Reyne"]
		if home then
			player:teleportTo(free(Position(home.x, home.y + 1, home.z)))
			player:setDirection(DIRECTION_NORTH)
		end
		player:setBankBalance(D.fee + 1000)
		out("fb2reyne", player, { found = home and 1 or 0, bank = player:getBankBalance() })
	elseif rest == "ground" then
		local made = 0
		if w then
			-- one of the ground's own monster spots past its gate, with room around it for the writ's packs (the middle
			-- of Burrow Hills had none: no pack ever came)
			for _, s in ipairs(SpireRoamers.spots(w.ground)) do
				local at = Position(s.x, s.y, s.z)
				if K.freeSpot(w.ground, at, D.spawnNear) then
					clearAround(at)
					player:teleportTo(free(at))
					break
				end
			end
			w.kills = D.eliteAfter - 1
			made = K.spawnPack(w, player)
			for cid in pairs(w.spawned) do -- the pack only has to die once, to the character: cut, as /fb2 foe cuts
				local m = Monster(cid)
				if m and not (K.tag[cid] or {}).elite then
					m:setMaxHealth(math.min(m:getMaxHealth(), 300))
					m:addHealth(m:getMaxHealth() - m:getHealth())
				end
			end
			local m = writTarget(player, w)
			spar(player, m and m:getId())
		end
		out("fb2duskground", player, { writ = w and 1 or 0, ground = w and w.ground or "-", kills = w and w.kills or -1, made = made })
	elseif rest == "target" then
		local m, elite = writTarget(player, w)
		spar(player, m and m:getId())
		out("fb2dusktarget", player, { id = m and m:getId() or 0, elite = elite and 1 or 0, name = m and m:getName() or "-" })
	elseif rest == "finish" then
		local m, elite = writTarget(player, w)
		if m and elite then
			finishedElite[player:getId()] = true
			doTargetCombatHealth(player, m, COMBAT_PHYSICALDAMAGE, -m:getMaxHealth() * 3, -m:getMaxHealth() * 3, CONST_ME_NONE)
		end
		out("fb2duskfinish", player, { needed = (m and elite) and 1 or 0 })
	elseif rest == "read" then
		local total = K.marks(player)
		out("fb2duskread", player, { writ = w and 1 or 0, ground = w and w.ground or "-", kills = w and w.kills or -1,
			eliteOut = w and w.eliteOut and 1 or 0, eliteDead = w and w.eliteDead and 1 or 0, marks = total,
			finished = finishedElite[player:getId()] and 1 or 0, health = player:getHealth() })
	end
end

local cmd = TalkAction("/fb2")
function cmd.onSay(player, words, param)
	if not isBot(player) then
		return false
	end
	local c, rest = param:match("^%s*(%a+)%s*(.*)$")
	local pid = player:getId()
	if c == "go" then
		clearAround(FIELD)
		player:teleportTo(free(FIELD))
		out("fb2go", player, { x = player:getPosition().x, y = player:getPosition().y })
	elseif c == "foe" then
		local name, hp = rest:match("^(.-)%s+(%d+)$")
		name = name or rest
		clearAround(player:getPosition())
		local p = player:getPosition()
		local m = Game.createMonster(name, free(Position(p.x + 2, p.y, p.z)), true, true)
		if m then
			hp = math.min(tonumber(hp) or m:getMaxHealth(), m:getMaxHealth())
			m:setMaxHealth(hp)
			m:addHealth(hp - m:getHealth())
			m:registerEvent("SpireFb2Death")
			local f = io.open(sparfile(player), "w")
			if f then
				f:write(tostring(m:getId()))
				f:close()
			end
		end
		local mt = MonsterType(name)
		fights[pid] = { id = m and m:getId() or 0, name = name, xp = player:getExperience(), bag = carried(player), items = {},
			outside = {}, extras = {} }
		out("fb2foe", player, { made = m and 1 or 0, hp = m and m:getMaxHealth() or 0, raw = mt and mt:experience() or -1,
			rows = mt and #mt:getLoot() or -1, name = name })
	elseif c == "heal" then
		-- a deep health pool: the test is the monster's death, and the labyrinth's keepers kill a lone climber in two
		-- blows (a bot's login ends at its death); experience goes by level, not health
		if player:getMaxHealth() < STURDY then
			player:setMaxHealth(STURDY)
		end
		player:addHealth(player:getMaxHealth())
		player:addMana(player:getMaxMana())
	elseif c == "finish" then
		local f = fights[pid]
		local m = f and not f.dead and Monster(f.id)
		if m then
			f.finished = true
			doTargetCombatHealth(player, m, COMBAT_PHYSICALDAMAGE, -m:getMaxHealth() * 3, -m:getMaxHealth() * 3, CONST_ME_NONE)
		end
		out("fb2finish", player, { needed = m and 1 or 0 })
	elseif c == "read" then
		local f = fights[pid] or {}
		out("fb2read", player, { dead = f.dead and 1 or 0, read = f.read and 1 or 0, killer = f.killer or "-",
			items = #(f.items or {}) > 0 and table.concat(f.items, ",") or "-",
			outside = #(f.outside or {}) > 0 and table.concat(f.outside, ",") or "-", finished = f.finished and 1 or 0,
			extras = #(f.extras or {}) > 0 and table.concat(f.extras, ",") or "-",
			health = player:getHealth() })
	elseif c == "dusk" then
		duskCmd(player, rest)
	elseif c == "adopt" then -- the addon hunt's own target (the Page-Thief), as the event brought it out, becomes the foe
		local id = SpireAddonHunts.out[player:getGuid()]
		local m = id and Monster(id)
		if m then
			m:registerEvent("SpireFb2Death")
			fights[pid] = { id = m:getId(), name = m:getName(), xp = player:getExperience(), bag = carried(player), items = {},
				outside = {}, extras = {} }
			local f = io.open(sparfile(player), "w")
			if f then
				f:write(tostring(m:getId()))
				f:close()
			end
		end
		out("fb2adopt", player, { out = m and 1 or 0, name = m and m:getName() or "-", hunt = SpireAddonHunts.count(player, { id = "o_arc2" }) })
	elseif c == "quest" then -- the Arcanist's two addon quests: where each stands (0 not taken, 1 taken, 2 done)
		local st = {}
		for _, q in ipairs(SpireQuests.list) do
			if q.id == "o_arc1" or q.id == "o_arc2" then
				st[q.id] = SpireQuests.state(player, q)
			end
		end
		out("fb2quest", player, { arc1 = st.o_arc1 or -1, arc2 = st.o_arc2 or -1, hunt = SpireAddonHunts.count(player, { id = "o_arc2" }) })
	elseif c == "rhen" then -- stand beside Taskmaster Rhen (the hand-in test: Jay, 2026-12-23, tasks pay experience)
		local rp = SpireNpcPick.homes()["Taskmaster Rhen"] or Npc("Taskmaster Rhen"):getPosition()
		player:teleportTo(free(Position(rp.x, rp.y + 1, rp.z)))
		player:setDirection(DIRECTION_NORTH)
		out("fb2rhen", player, { x = player:getPosition().x, y = player:getPosition().y })
	elseif c == "task" then -- the task taken from Rhen; "task short" sets its count one kill short, "task paid" reads the hand-in
		local s = SpireTasks.scope(player)
		local tk = SpireTasks.get(s:get("active") or "")
		if rest == "short" and tk then
			s:set("kills", tk.count - 1)
			taskBefore = taskBefore or {}
			taskBefore[pid] = { id = tk.id, xp = player:getExperience(), money = player:getMoney() + player:getBankBalance(),
				points = s:get("points") or 0, want = SpireTasks.experience(tk, player:getLevel(), nil, player), gold = tk.gold, level = player:getLevel(),
				nth = SpireTasks.handedToday(player) + 1, share = math.floor(SpireTasks.share(SpireTasks.handedToday(player) + 1) * 100 + 0.5) }
		end
		if rest == "reset" then -- the 10:00 server save has passed: the day's count belongs to yesterday
			s:set("daily_day", SpireTasks.dayNumber() - 1)
			out("fb2taskreset", player, { today = SpireTasks.handedToday(player), left = SpireTasks.dailyInfo(player).left })
			return true
		end
		if rest == "mark" and taskBefore[pid] then -- just before the report: the kill's own experience is not the task's
			local b = taskBefore[pid]
			b.xp, b.money, b.points = player:getExperience(), player:getMoney() + player:getBankBalance(), s:get("points") or 0
		end
		local b = (taskBefore or {})[pid] or {}
		out("fb2task", player, { active = tk and tk.id or "-", kills = s:get("kills") or 0, count = tk and tk.count or 0,
			task = b.id or "-", gainedxp = b.xp and (player:getExperience() - b.xp) or -1, wantxp = b.want or -1,
			gainedgold = b.money and (player:getMoney() + player:getBankBalance() - b.money) or -1, gold = b.gold or -1,
			points = (s:get("points") or 0) - (b.points or 0), level = b.level or player:getLevel(),
			nth = b.nth or -1, share = b.share or -1, today = SpireTasks.handedToday(player), left = SpireTasks.dailyInfo(player).left })
	elseif c == "highrest" then -- Floor 2 open on this test copy (else the floor guard sends a bot in Highrest back)
		if not Floors.isOpen(2) then Floors.recordClear(1, { player:getName() }, player:getName(), 0) end
		out("fb2highrest", player, { open = Floors.isOpen(2) and 1 or 0 })
	elseif c == "craft" then -- J5c: "craft give <recipe>" hands over its materials and fee; "craft read <recipe>" what it made
		local how, who, rname = rest:match("^(%a+)%s+(%S+)%s+(.+)$") -- "craft give Alchemist_Ivo strong health potions"
		who = (who or ""):gsub("_", " ")
		local r
		for _, x in ipairs(SpireCraft.recipes) do
			if x.name == rname and x.npc == who then r = x end
		end
		if r then
			crafting[pid] = crafting[pid] or {}
			local b = crafting[pid][rname]
			if how == "load" then -- weigh the bag down until this recipe's goods no longer fit (plate armours, kept on the bot)
				local w = ItemType(r.item):getWeight(r.count)
				local n = 0
				while player:getFreeCapacity() >= w and n < 200 do
					if not player:addItem(3357, 1, false) then break end
					n = n + 1
				end
				out("fb2craftload", player, { added = n, cap = math.floor(player:getFreeCapacity() / 100), need = math.floor(w / 100) })
				return true
			end
			if how == "done" then -- give back what this recipe made, so the next one has room
				local made = player:getItemCount(r.item) - ((crafting[pid] or {})[rname] or { item = 0 }).item
				if made > 0 then player:removeItem(r.item, made) end
				out("fb2craftdone", player, { removed = made })
				return true
			end
			if how == "give" or not b then -- "read" first, with nothing handed over, sets the empty-bag baseline
				if how == "give" then
					for _, need in ipairs(r.needs) do player:addItem(need[1], need[2]) end
					player:setBankBalance(player:getBankBalance() + r.gold)
					local w = ItemType(r.item):getWeight(r.count) -- room for the goods (the full-bag case tests the refusal)
					if not r.addon and player:getFreeCapacity() < w + 1000 then
						player:setCapacity(player:getCapacity() + w + 1000 - player:getFreeCapacity())
					end
				end
				b = { item = player:getItemCount(r.item), money = player:getMoney() + player:getBankBalance(),
					addon = r.addon and ((player:hasOutfit(r.item, r.addon) or player:hasOutfit(r.female or r.item, r.addon)) and 1 or 0) or -1 }
				for i, need in ipairs(r.needs) do b["need" .. i] = player:getItemCount(need[1]) end
				crafting[pid][rname] = b
			end
			local left, taken = 0, 0
			for i, need in ipairs(r.needs) do
				left = left + player:getItemCount(need[1])
				taken = taken + (b["need" .. i] - player:getItemCount(need[1]))
			end
			out("fb2craft", player, { recipe = rname:gsub(" ", "_"), how = how, npc = r.npc:gsub(" ", "_"),
				made = player:getItemCount(r.item) - b.item, want = r.addon and 0 or r.count,
				taken = taken, needed = (function() local n = 0 for _, x in ipairs(r.needs) do n = n + x[2] end return n end)(),
				paid = b.money - (player:getMoney() + player:getBankBalance()), fee = r.gold,
				addon = r.addon and ((player:hasOutfit(r.item, r.addon) or player:hasOutfit(r.female or r.item, r.addon)) and 1 or 0) or -1,
				floor = (Tile(player:getPosition()) and Tile(player:getPosition()):getItemCountById(r.item)) or 0,
				cap = math.floor(player:getFreeCapacity() / 100), slots = player:getSlotItem(CONST_SLOT_BACKPACK) and player:getSlotItem(CONST_SLOT_BACKPACK):getEmptySlots(false) or -1 })
		else
			out("fb2craft", player, { recipe = (rname or "-"):gsub(" ", "_"), how = how or "-", npc = "NONE" })
		end
	elseif c == "xp" then
		local f = fights[pid] or {}
		out("fb2xp", player, { gained = player:getExperience() - (f.xp or player:getExperience()), level = player:getLevel(),
			stamina = player:getStamina() })
	end
	return true
end
cmd:separator(" ")
cmd:groupType("normal")
cmd:register()
