-- The Herd Road, in the game (roadmap HL5; the chapters and their words: lib/spirebound/highrest.lua).
-- Story objects put down at start-up beside named points (as the First Climb's are), the records you keep, chapter
-- steps said to townsfolk, kills, the two Floor 2 bosses, chapter 4's bell, and the Discoveries and look lines.

local HR = SpireHighrest
local FC = SpireFirstClimb
-- Whole one-tile things only: 1785 and 1787 are quarters of two-by-two rocks, and a script gets no help from the map tools,
-- so the cairn and the hearthstone stood with a side cut off (the client walk, 2026-12-23).
local BOARD, STONES, OBELISK, BIG_STONE, POOL_STONE = 2597, 593, 2199, 1772, 593
local AID = { board = 48401, hearth = 48402, pool = 48404, marker = 48405, oathstone = 48406,
	pack = 48407, record = 48450, coil = 48451, bell = 48452 }
HR.AID = AID

local function kv(player)
	return player:kv():scoped("spirebound-hr")
end

local function state(player, q)
	return SpireQuests.state(player, q)
end

local function step(player, q)
	return math.max(0, player:getStorageValue(q.killStorage))
end

-- the chapter and step a character is on, if it is this kind of step (and, for objects, this object)
local function onStep(player, id, n)
	local q = HR.get(id)
	return q and state(player, q) == 1 and step(player, q) == n
end

local function running(player)
	local q, st = HR.current(function(x) return state(player, x) end)
	if q and st == 1 then
		local n = step(player, q)
		return q, n, q.steps[n + 1]
	end
end

-- ---------------------------------------------------------------- progress (read by the quest log)
function HR.progress(player, q)
	local s = step(player, q)
	return FC.encode(s, kv(player):get(q.id .. "_n") or 0)
end

function HR.advance(player, id, from)
	local q = HR.get(id)
	if not q or state(player, q) ~= 1 or step(player, q) ~= from then
		return false
	end
	local n = from + 1
	kv(player):set(id .. "_n", 0)
	if n >= #q.steps then
		player:setStorageValue(q.storage, 2)
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, q.name .. ": done! " .. q.report)
	else
		player:setStorageValue(q.killStorage, n)
		SpireQuests.refreshTracker(player, q)
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, q.name .. ": " .. HR.stepLine(q, FC.encode(n, 0)))
	end
	player:getPosition():sendMagicEffect(CONST_ME_MAGIC_BLUE)
	return true
end

-- ---------------------------------------------------------------- records and items
local function giveItem(player, item)
	if player:addItemEx(item, false, INDEX_WHEREEVER, FLAG_NOLIMIT) == RETURNVALUE_NOERROR then
		return true
	end
	local inbox = player.getStoreInbox and player:getStoreInbox()
	if inbox and inbox:addItemEx(item, INDEX_WHEREEVER, FLAG_NOLIMIT) == RETURNVALUE_NOERROR then
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Your backpack is full: it went to your store inbox.")
		return true
	end
	item:remove()
	return false
end

-- read (once per character it counts on the Discoveries page, under Records, with the First Climb's)
function HR.readRecord(player, id)
	local r = HR.record(id)
	if not r then
		return false
	end
	player:showTextDialog(r.item, r.text)
	local fck = player:kv():scoped("spirebound-fc")
	if not fck:get("read_" .. id) then
		fck:set("read_" .. id, os.time())
		if SpireDiscoveries and SpireDiscoveries.mark then
			pcall(SpireDiscoveries.mark, player, "record", id)
		end
		local n = 0
		for _, x in ipairs(HR.RECORDS) do
			if fck:get("read_" .. x.id) then
				n = n + 1
			end
		end
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format("Record read: %s (%d of %d Highland records; see the Discoveries page).", r.name, n, #HR.RECORDS))
	end
	return true
end

function HR.giveRecord(player, id)
	local r = HR.record(id)
	if not r then
		return false
	end
	if not kv(player):get("has_" .. id) then
		local item = Game.createItem(r.item, 1)
		if item then
			item:setAttribute(ITEM_ATTRIBUTE_NAME, r.name)
			item:setAttribute(ITEM_ATTRIBUTE_DESCRIPTION, "A record of the First Climb, from the Highlands. Use it to read it.")
			item:setActionId(AID.record)
			item:setCustomAttribute("sb_hr_record", id)
			if giveItem(player, item) then
				kv(player):set("has_" .. id, os.time())
			end
		end
	end
	HR.readRecord(player, id)
	return true
end

function HR.giveStoryItem(player, key)
	local d = HR.ITEMS[key]
	local item = d and Game.createItem(d.id, 1)
	if not item then
		return false
	end
	item:setAttribute(ITEM_ATTRIBUTE_NAME, d.name)
	item:setAttribute(ITEM_ATTRIBUTE_DESCRIPTION, d.desc)
	item:setActionId(AID[key])
	return giveItem(player, item)
end

-- the story's own item (its action id), not any rope or cow bell the character happens to carry
local function storyItem(player, key)
	local d = HR.ITEMS[key]
	local it = d and player:getItemById(d.id, true)
	return it and it:getActionId() == AID[key] and it or nil
end

-- ---------------------------------------------------------------- the quests' hooks (lib/spirebound/quests.lua)
function HR.onStart(player, q)
	kv(player):set(q.id .. "_n", 0)
end

function HR.onReport(player, q)
	if q.id == "hr4" then
		local pick = kv(player):get("hr4_choice") or "rest"
		local c = HR.CHOICES[pick]
		player:kv():scoped("spirebound-titles"):set(c.title, os.time())
		if SpireKeepsakes and SpireKeepsakes.give then
			SpireKeepsakes.give(player, c.keepsake)
		end
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "New title: " .. c.title .. ".")
		return c.thanks
	elseif q.id == "hr8" then
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "New title: " .. HR.TITLE .. ". Elder Odila grants your Floor 2 perk: say 'perk' to her.")
		pcall(Game.broadcastMessage, player:getName() .. " followed the First Climb to the end of the Highlands: Walker of the Herd Road.", MESSAGE_STATUS)
	end
end

-- chapter 4: "report" to the Elder with the bell in your bag chooses the Moot (the report is then paid as usual)
function HR.onReportTalk(player)
	local bell = onStep(player, "hr4", 1) and storyItem(player, "bell")
	if bell then
		bell:remove(1)
		kv(player):set("hr4_choice", "moot")
		HR.advance(player, "hr4", 1)
		return true
	end
	return false
end

-- a step said to a townsperson: 'climb' to Morwen (chapter 1) or Iwan (chapter 3)
function HR.stepTalk(npc, handler, player, lower, name)
	if not (MsgContains(lower, "climb") or MsgContains(lower, "first climb")) then
		return false
	end
	local q, n, s = running(player)
	if not s or s.kind ~= "talk" or s.npc ~= name then
		return false
	end
	handler:say(s.say, npc, player)
	if s.give then
		HR.giveStoryItem(player, s.give)
	end
	HR.advance(player, q.id, n)
	return true
end

-- ---------------------------------------------------------------- kills: chapter 4's bulls, 5's pages, 6's wyrmlings
local spawned = {} -- monster id -> owner guid
function HR.onKill(member, target)
	local q, n, s = running(member)
	if not s then
		return
	end
	local tid = target:getId()
	if s.kind == "spawned" then
		if spawned[tid] and spawned[tid] == member:getGuid() then
			spawned[tid] = nil
			local c = (kv(member):get(q.id .. "_n") or 0) + 1
			kv(member):set(q.id .. "_n", c)
			if c >= s.count then
				HR.advance(member, q.id, n)
			else
				SpireQuests.refreshTracker(member, q)
				member:sendTextMessage(MESSAGE_STATUS, string.format("%s: %d of %d.", q.name, c, s.count))
			end
		end
		return
	end
	if s.kind ~= "kill" or target:getName() ~= s.target then
		return
	end
	local c = (kv(member):get(q.id .. "_n") or 0) + 1
	kv(member):set(q.id .. "_n", c)
	if s.drops and s.drops[c] then
		HR.giveRecord(member, s.drops[c])
	end
	if c >= s.count then
		if s.item then
			HR.giveStoryItem(member, s.item)
			member:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Tangled in its horns: " .. HR.ITEMS[s.item].name .. ".")
		end
		HR.advance(member, q.id, n)
	else
		SpireQuests.refreshTracker(member, q)
		member:sendTextMessage(MESSAGE_STATUS, string.format("%s: %d of %d.", q.name, c, s.count))
	end
end

-- the Horn Brute and the Crowned Aurochs: every credited fighter on that chapter gets its record, first kill or not
function HR.onBossKill(bossName, credit)
	for _, name in ipairs(credit or {}) do
		local p = Player(name)
		local q, n, s
		if p then
			q, n, s = running(p) -- (not "p and running(p)": that keeps only the first of the three answers)
		end
		if s and s.kind == "boss" and s.boss == bossName then
			HR.giveRecord(p, s.record)
			HR.advance(p, q.id, n)
		end
	end
end

-- ---------------------------------------------------------------- the look line, keepsakes and the Discoveries rows
SpireFinds = SpireFinds or {}
SpireFinds.LOOK_EXTRAS = SpireFinds.LOOK_EXTRAS or {}
table.insert(SpireFinds.LOOK_EXTRAS, function(target)
	local pick = target:kv():scoped("spirebound-hr"):get("hr4_choice")
	local q = HR.get("hr4")
	if pick and q and state(target, q) == 3 and HR.CHOICES[pick] then
		return "The Stampede Year: " .. HR.CHOICES[pick].look .. "."
	end
end)

if SpireKeepsakes and SpireKeepsakes.add then
	SpireKeepsakes.add({ id = "hr_bell_rest", name = "Fallen's Rest Flower", item = 2984,
		text = "A flower from the Fallen's Rest in Highrest, where the First Climb's bell hangs over nine nameless climbers." })
	SpireKeepsakes.add({ id = "hr_bell_moot", name = "Token of the Moot", item = 2989,
		text = "A wooden tally stick from Highrest's Moot House, notched once: for the bell that hangs over its table." })
end

if SpireDiscoveries and SpireDiscoveries.register then
	local present = false
	for _, c in ipairs(SpireDiscoveries.ORDER or {}) do
		present = present or c == "record"
	end
	if SpireDiscoveries.ORDER and not present then
		table.insert(SpireDiscoveries.ORDER, "record")
	end
	SpireDiscoveries.LABEL = SpireDiscoveries.LABEL or {}
	SpireDiscoveries.LABEL.record = "Records"
	SpireDiscoveries.sources = SpireDiscoveries.sources or {}
	SpireDiscoveries.sources.record = SpireDiscoveries.sources.record or function(player, id)
		return player:kv():scoped("spirebound-fc"):get("read_" .. id)
	end
	for _, r in ipairs(HR.RECORDS) do
		SpireDiscoveries.register("record", r.id, (r.name:gsub("^%l", string.upper)), 2)
	end
end

-- ---------------------------------------------------------------- objects in the world
HR.placed = HR.placed or {}

local function open(pos, inTown)
	local t = Tile(pos)
	if not t or not t:getGround() or t:getTopCreature() then
		return false
	end
	if not inTown and t:hasFlag(TILESTATE_PROTECTIONZONE) then
		return false
	end
	return t:isWalkable(false, false, false, false, true) and #(t:getItems() or {}) == 0
end

-- the nearest roomy spot (SpireQuestObjects.findSpot: nothing round it), or failing that the nearest open tile that
-- keeps at least five open neighbours (indoors, where no 3x3 is free). away(pos) = true rules a tile out.
local function spotNear(centre, r, inTown, indoor, away)
	local s = not indoor and not away and SpireQuestObjects.findSpot(centre, r, 1, inTown)
	if s then
		return s
	end
	for d = 1, r do
		for dx = -d, d do
			for dy = -d, d do
				if math.max(math.abs(dx), math.abs(dy)) == d then
					local p = Position(centre.x + dx, centre.y + dy, centre.z)
					if open(p, inTown) and not (away and away(p)) then
						local free = 0
						for ax = -1, 1 do
							for ay = -1, 1 do
								if (ax ~= 0 or ay ~= 0) and open(Position(p.x + ax, p.y + ay, p.z), true) then
									free = free + 1
								end
							end
						end
						if free >= 5 then
							return p
						end
					end
				end
			end
		end
	end
end
HR.spotNear = spotNear

local function put(id, pos, aid, name, desc)
	local item = Game.createItem(id, 1, pos)
	if item then
		item:setActionId(aid)
		if name then
			item:setAttribute(ITEM_ATTRIBUTE_NAME, name)
		end
		item:setAttribute(ITEM_ATTRIBUTE_DESCRIPTION, desc)
	end
	return item
end

-- where each object goes: a named point, or a place in town (maps/highrest_plan.py's numbers, from the town's corner)
HR.OBJECTS = {
	board = { at = { 2114, 1229, 7 }, r = 3, inTown = true, item = BOARD, name = "climbers' board",
		desc = "The climbers' board: who went up, who came down. Use it to read the oldest line." },
	hearth = { point = "f2_waystation", r = 4, item = STONES, name = "cold hearth",
		desc = "The waystation's cold hearth: a ring of blackened stones, long out. Use it to search it." },
	pool = { point = "f2_waterfall_pool", r = 8, item = POOL_STONE, name = "climbers' cairn",
		desc = "Flat stones by the waterfall pool, piled into a cairn by someone long ago. Something is wedged underneath." },
	marker = { at = { 2146, 1275, 7 }, r = 4, inTown = true, item = OBELISK, name = "Fallen's Rest marker",
		desc = "The marker of the Fallen's Rest: nine stones, no names. A hook on top has waited a long time for something to hang." },
	oathstone = { point = "f2_herders_camp", r = 8, item = BIG_STONE, name = "herders' hearthstone",
		desc = "The herders' hearthstone, black with a hundred years of fires, its face cut with letters. Use it to read it." },
	pack = { point = "f2_scorched_hollow", r = 16, item = STONES, name = "burnt pack",
		desc = "Scorched stones heaped over the remains of an old climbers' pack. Use it to search it." },
}

-- the riddle rule (DESIGN 8.1): no story object within 9 tiles of one of Floor 2's secrets
HR.SECRET_GAP = 9
function HR.nearSecret(pos)
	for i = 1, 12 do
		local s = WorldPoints["f2_secret_" .. i]
		if s and s.z == pos.z and math.max(math.abs(s.x - pos.x), math.abs(s.y - pos.y)) < HR.SECRET_GAP then
			return true
		end
	end
	return false
end

function HR.place()
	local placed = {}
	for key, o in pairs(HR.OBJECTS) do
		local c = o.point and WorldPoints[o.point] or (o.at and Position(o.at[1], o.at[2], o.at[3]))
		local s = c and spotNear(c, o.r, o.inTown, false, HR.nearSecret)
		if s then
			put(o.item, s, AID[key], o.name, o.desc)
			placed[key] = s
		else
			logger.warn("[herd road] no room for the {}", key)
		end
	end
	HR.placed = placed
	for k, pos in pairs(placed) do -- (the test tools read these from the server log)
		logger.info("[herd road] {} at {}, {}, {}", k, pos.x, pos.y, pos.z)
	end
end

local startup = GlobalEvent("SpireHerdRoadStartup")
function startup.onStartup()
	if WorldPoints.f2_temple then
		HR.place()
	end
	return true
end
startup:register()

-- ---------------------------------------------------------------- using the objects
local function released(pos, owner, name, n)
	for i = 1, n do
		local m = Game.createMonster(name, Position(pos.x + (i - 2), pos.y + 1, pos.z), true, true)
		if m then
			spawned[m:getId()] = owner:getGuid()
		end
	end
	pos:sendMagicEffect(CONST_ME_FIREAREA)
end

local function alive(owner)
	for mid, g in pairs(spawned) do
		if not Monster(mid) then
			spawned[mid] = nil
		elseif g == owner then
			return true
		end
	end
	return false
end

local objects = Action()
function objects.onUse(player, item, fromPosition, target, toPosition)
	local key
	for k, aid in pairs(AID) do
		if aid == item:getActionId() then
			key = k
		end
	end
	local q, n, s = running(player)
	local mine = s and s.kind == "use" and s.object == key
	if mine then
		if s.record then
			HR.giveRecord(player, s.record)
		end
		if s.spawn then
			player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Something stirs in the ashes!")
			released(item:getPosition(), player, s.spawn[1], s.spawn[2])
		end
		HR.advance(player, q.id, n)
		return true
	end
	if s and s.kind == "choice" and key == "marker" then -- chapter 4: the bell hung over the Fallen's Rest
		local bell = storyItem(player, "bell")
		if not bell then
			player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "The hook on the marker waits for the First Climb's bell. You don't have it with you.")
			return true
		end
		bell:remove(1)
		kv(player):set("hr4_choice", "rest")
		item:getPosition():sendMagicEffect(CONST_ME_SOUND_YELLOW)
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "You hang the bell on the marker. The wind off the mesas finds it at once.")
		HR.advance(player, q.id, n)
		return true
	end
	if s and s.kind == "spawned" and key == "pack" then
		if alive(player:getGuid()) then
			player:sendTextMessage(MESSAGE_STATUS, "Deal with the wyrmlings first.")
		else -- they got away (or you did): the rest come out again
			local prev = q.steps[n]
			released(item:getPosition(), player, prev.spawn[1], s.count - (kv(player):get(q.id .. "_n") or 0))
		end
		return true
	end
	if key == "board" then
		HR.readRecord(player, "hr_board") -- anyone can read the board
		return true
	end
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, HR.OBJECTS[key] and HR.OBJECTS[key].desc or "Nothing happens.")
	return true
end
for _, k in ipairs({ "board", "hearth", "pool", "marker", "oathstone", "pack" }) do
	objects:aid(AID[k])
end
objects:register()

-- the coil on the cairn (chapter 3), the bell on the marker (chapter 4)
local carried = Action()
function carried.onUse(player, item, fromPosition, target, toPosition)
	local key = item:getActionId() == AID.coil and "coil" or "bell"
	local want = key == "coil" and AID.pool or AID.marker
	if not target or not target.getActionId or target:getActionId() ~= want then
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, HR.ITEMS[key].desc)
		return true
	end
	local q, n, s = running(player)
	if key == "coil" and s and s.kind == "usewith" and s.item == "coil" then
		item:remove(1)
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "You lay Sallow's coil on his cairn. Under the bottom stone, something has waited for it: a tin, and a scrap of oilcloth.")
		for _, r in ipairs(s.records or { s.record }) do
			HR.giveRecord(player, r)
		end
		HR.advance(player, q.id, n)
		return true
	end
	if key == "bell" and s and s.kind == "choice" then
		item:remove(1)
		kv(player):set("hr4_choice", "rest")
		target:getPosition():sendMagicEffect(CONST_ME_SOUND_YELLOW)
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "You hang the bell on the marker. The wind off the mesas finds it at once.")
		HR.advance(player, q.id, n)
		return true
	end
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Not now.")
	return true
end
carried:aid(AID.coil)
carried:aid(AID.bell)
carried:register()

local record = Action()
function record.onUse(player, item)
	local id = item:getCustomAttribute("sb_hr_record")
	if id and HR.readRecord(player, id) then
		return true
	end
	return false
end
record:aid(AID.record)
record:register()
