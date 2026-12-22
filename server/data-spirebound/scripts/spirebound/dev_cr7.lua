-- Real-character checks for the CR7 exploit review (docs/reviews/exploit-review-2026-12-22.md; tools/cr7_review.py on
-- its own test copy). Like dev_chests.lua: only when the server was started with SPIRE_LOADTEST=1 (the live server never
-- sets it), and only for the loadbotN@localhost test accounts. Results are "[LOADTEST] rv cr7..." lines.
--   /cr7 open <dx>        stand on a quiet open tile outside town (no protection zone, no monster within 8 steps), dx
--                         steps east of the first one found, so two characters stand side by side
--   /cr7 casts <words>    log the cast count of a ranked spell, and where the character stands (protection zone or not,
--                         monsters within 8 steps), its health and mana
--   /cr7 mana             full mana
--   /cr7 temple           stand in Hearthgate's temple (a protection zone)
--   /cr7 bless            log which of the blessings 1 to 8 the character has, and its difficulty
--   /cr7 buybless         as if the priest's five (2 to 6) were bought: added, not marked free
--   /cr7 levelup          real experience up to the next level (the level-up events run)
--   /cr7 rentset <hid> <n> | renttick | rentshow <hid>   the rent keeper (house_rent.lua): a house two days overdue
--                         with n warnings / one pass over every house now / a house's owner and rent record
--   /cr7 houses <file>    every house: its door, the tile outside it, whether !buyhouse would sell it, floor tiles
--                         inside that can't be reached from the door, monster spawns within 3 steps; problems to <file>
--   /cr7 ropefile <file> | carry <itemid> | bank   (BT1, tools/beta_check.py) a rope beside a house guest and the move
--                         packet that takes it / what the character carries and where it stands / bank and gold carried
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

local function monstersNear(pos, r)
	local n = 0
	for _, c in ipairs(Game.getSpectators(pos, false, false, r, r, r, r)) do
		if c:isMonster() then
			n = n + 1
		end
	end
	return n
end

local function quiet(pos)
	local t = Tile(pos)
	return t and t:isWalkable(false, true, false, false, false) and not t:hasFlag(TILESTATE_PROTECTIONZONE) and not t:getHouse()
		and #(t:getCreatures() or {}) == 0
end

local spot -- the first quiet tile found (kept, so a second character finds the same one)
local function findSpot()
	if spot then
		return spot
	end
	local c = WorldPoints.temple_hearthgate
	for r = 8, 60 do
		for dx = -r, r do
			for _, dy in ipairs({ -r, r }) do
				local p = Position(c.x + dx, c.y + dy, c.z)
				local e1 = Position(p.x + 1, p.y, p.z)
				if quiet(p) and quiet(e1) and monstersNear(p, 8) == 0 then
					spot = p
					return spot
				end
			end
		end
	end
end

local cmd = TalkAction("/cr7")
function cmd.onSay(player, words, param)
	if not isBot(player) then
		return false
	end
	local what, rest = param:match("^%s*(%a+)%s*(.-)%s*$")
	local name = player:getName()
	if what == "open" then
		local s = findSpot()
		if s then
			player:teleportTo(Position(s.x + (tonumber(rest) or 0), s.y, s.z), true)
		end
		local p = player:getPosition()
		logger.info("[LOADTEST] rv cr7open {} x={} y={} z={} found={}", name, p.x, p.y, p.z, s and 1 or 0)
	elseif what == "temple" then
		local c = WorldPoints.temple_hearthgate
		player:teleportTo(Position(c.x, c.y, c.z), true)
		local t = Tile(player:getPosition())
		logger.info("[LOADTEST] rv cr7temple {} pz={}", name, t and t:hasFlag(TILESTATE_PROTECTIONZONE) and 1 or 0)
	elseif what == "casts" then
		local row
		for _, r in ipairs(SpireSpells.list) do
			if r.words == rest then
				row = r
			end
		end
		local p = player:getPosition()
		local t = Tile(p)
		logger.info("[LOADTEST] rv cr7casts {} spell={} casts={} rank={} pz={} near={} hp={} mana={}", name, (rest:gsub(" ", "_")),
			row and SpireRanks.casts(player, row) or -1, row and SpireRanks.of(player, row) or 0,
			t and t:hasFlag(TILESTATE_PROTECTIONZONE) and 1 or 0, monstersNear(p, 8), player:getHealth(), player:getMana())
	elseif what == "levelup" then -- real experience, so the level-up events run as in a hunt
		local need = (function(l) return math.floor((50 * l * l * l - 150 * l * l + 400 * l) / 3) end)(player:getLevel()) -- the engine's need for level+1 (Player::getExpForLevel)
		player:addExperience(math.max(1, need - player:getExperience()), false)
		logger.info("[LOADTEST] rv cr7level {} level={}", name, player:getLevel())
	elseif what == "houses" then -- every house: door, outside tile, can it be bought, unreachable tiles, spawns next to it
		local spawns = {}
		for _, path in ipairs({ "data-spirebound/world/spirebound-monster.xml", "data/world/spirebound-monster.xml" }) do
			local f = io.open(path, "r")
			if f then
				local cx, cy, cz
				for line in f:lines() do
					local a, b, c = line:match('centerx="(%d+)" centery="(%d+)" centerz="(%d+)"')
					if a then
						cx, cy, cz = tonumber(a), tonumber(b), tonumber(c)
					end
					local nm, x, y = line:match('<monster name="([^"]+)" x="(%-?%d+)" y="(%-?%d+)"')
					if nm and cx then
						spawns[#spawns + 1] = { x = cx + tonumber(x), y = cy + tonumber(y), z = cz, name = nm }
					end
				end
				f:close()
				break
			end
		end
		local out = io.open(rest ~= "" and rest or "cr7_houses.txt", "w")
		local total, bad = 0, 0
		for _, h in ipairs(Game.getHouses()) do
			total = total + 1
			local problems = {}
			local tiles = h:getTiles() or {}
			local mine = {}
			for _, t in ipairs(tiles) do
				local p = t:getPosition()
				mine[p.x .. ":" .. p.y .. ":" .. p.z] = t
			end
			local exit = h:getExitPosition()
			local et = Tile(exit)
			if not et or not et:isWalkable(false, true, false, false, false) then
				problems[#problems + 1] = "the tile outside the door can't be stood on"
			elseif et:getHouse() then
				problems[#problems + 1] = "the tile outside the door belongs to house " .. et:getHouse():getId()
			end
			local doors = {} -- the map's door list (HouseDoors, tools/mapgen.py): the engine's own list is empty here
			for _, d in ipairs(HouseDoors or {}) do
				if mine[d[1] .. ":" .. d[2] .. ":" .. d[3]] then
					doors[#doors + 1] = Position(d[1], d[2], d[3])
				end
			end
			if #doors == 0 then
				problems[#problems + 1] = "no door"
			end
			if h:getOwnerGuid() == 0 and h:hasItemOnTile() then
				problems[#problems + 1] = "!buyhouse refuses it (a pick-up-able or wrappable item inside)"
			end
			-- walkable house tiles that can't be reached from the door (per floor; stairs count as a way in)
			local seen, queue = {}, {}
			for _, p in ipairs(doors) do
				queue[#queue + 1] = p
			end
			for _, t in ipairs(tiles) do
				if t:hasFlag(TILESTATE_FLOORCHANGE) then
					queue[#queue + 1] = t:getPosition()
				end
			end
			for k = 1, 8 do -- house tiles beside the door's outside tile
				local d = ({ { 0, 1 }, { 1, 0 }, { 0, -1 }, { -1, 0 }, { 1, 1 }, { -1, 1 }, { 1, -1 }, { -1, -1 } })[k]
				local key = (exit.x + d[1]) .. ":" .. (exit.y + d[2]) .. ":" .. exit.z
				if mine[key] then
					queue[#queue + 1] = mine[key]:getPosition()
				end
			end
			local qi = 1
			while queue[qi] do
				local p = queue[qi]
				qi = qi + 1
				local key = p.x .. ":" .. p.y .. ":" .. p.z
				if not seen[key] then
					seen[key] = true
					for _, d in ipairs({ { 0, 1 }, { 1, 0 }, { 0, -1 }, { -1, 0 }, { 1, 1 }, { -1, 1 }, { 1, -1 }, { -1, -1 } }) do
						local k2 = (p.x + d[1]) .. ":" .. (p.y + d[2]) .. ":" .. p.z
						local t2 = mine[k2]
						if t2 and not seen[k2] and t2:isWalkable(false, true, false, false, false) then
							queue[#queue + 1] = t2:getPosition()
						end
					end
				end
			end
			local cut = 0
			for key, t in pairs(mine) do
				if not seen[key] and t:isWalkable(false, true, false, false, false) then
					cut = cut + 1
				end
			end
			if cut > 0 then
				problems[#problems + 1] = cut .. " floor tile(s) inside can't be reached from the door"
			end
			local near
			for _, s in ipairs(spawns) do
				for _, t in ipairs(tiles) do
					local p = t:getPosition()
					if p.z == s.z and math.abs(p.x - s.x) <= 3 and math.abs(p.y - s.y) <= 3 then
						near = s
						break
					end
				end
				if near then
					break
				end
			end
			if near then
				problems[#problems + 1] = string.format("a %s spawns within 3 steps (%d, %d, %d)", near.name, near.x, near.y, near.z)
			end
			if #problems > 0 then
				bad = bad + 1
				if out then
					out:write(string.format("%d\t%s\t%s\n", h:getId(), h:getName(), table.concat(problems, "; ")))
				end
			end
		end
		if out then
			out:close()
		end
		logger.info("[LOADTEST] rv cr7houses {} houses={} withproblems={} spawnsread={}", name, total, bad, #spawns)
	elseif what == "rentset" then -- "<hid> <warnings>": the house's rent two days overdue with this many warnings
		local hid, w = rest:match("^(%d+)%s+(%d+)$")
		local h = House(tonumber(hid))
		if h and SpireHouseRent and SpireHouseRent.STORE then
			local now = os.time()
			kv.scoped(SpireHouseRent.STORE):set(hid, { owner = h:getOwnerGuid(), paidUntil = now - 2 * 86400, warnings = tonumber(w), lastWarn = now - 2 * 86400 })
		end
		logger.info("[LOADTEST] rv cr7rentset {} house={} keeper={}", name, hid or 0, SpireHouseRent and SpireHouseRent.STORE and 1 or 0)
	elseif what == "rentdue" then -- "<hid> <days>": the house's week ends in this many days, nobody told yet
		local hid, d = rest:match("^(%d+)%s+([%d.]+)$")
		local h = hid and House(tonumber(hid))
		if h and SpireHouseRent and SpireHouseRent.STORE then
			kv.scoped(SpireHouseRent.STORE):set(hid, { owner = h:getOwnerGuid(), paidUntil = os.time() + math.floor(tonumber(d) * 86400), warnings = 0 })
		end
		logger.info("[LOADTEST] rv cr7rentdue {} house={} ok={}", name, hid or 0, h and 1 or 0)
	elseif what == "renttick" then
		local d = SpireHouseRent and SpireHouseRent.tick and SpireHouseRent.tick(os.time()) or { paid = -1, warned = -1, lost = -1 }
		logger.info("[LOADTEST] rv cr7renttick {} paid={} warned={} lost={}", name, d.paid, d.warned, d.lost)
	elseif what == "rentshow" then -- "<hid>": the house's owner and rent record
		local h = House(tonumber(rest))
		local rec = h and SpireHouseRent and SpireHouseRent.STORE and kv.scoped(SpireHouseRent.STORE):get(rest) or nil
		local owner = h and h:getOwnerGuid() or 0
		local oname = "nobody"
		if owner > 0 then
			local q = db.storeQuery("SELECT `name`, `balance` FROM `players` WHERE `id` = " .. owner)
			oname = q and Result.getString(q, "name"):gsub(" ", "_") or "?"
			if q then
				Result.free(q)
			end
		end
		logger.info("[LOADTEST] rv cr7rentshow {} house={} owner={} mine={} noticed={} myhouse={} warnings={} daysleft={} bank={}", name, rest, oname,
			owner == player:getGuid() and 1 or 0, rec and rec.noticed and 1 or 0, player:getHouse() and player:getHouse():getId() or 0,
			rec and rec.warnings or -1,
			rec and string.format("%.1f", (rec.paidUntil - os.time()) / 86400) or "none", player:getBankBalance())
	elseif what == "beside" then -- "<name>": stand on a free tile next to that player (same house, if they stand in one)
		local other = Player(rest)
		local moved = 0
		if other then
			local o = other:getPosition()
			local oh = Tile(o) and Tile(o):getHouse()
			for _, d in ipairs({ { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 }, { 1, 1 }, { -1, -1 }, { 1, -1 }, { -1, 1 } }) do
				local q = Position(o.x + d[1], o.y + d[2], o.z)
				local t = Tile(q)
				if moved == 0 and t and t:isWalkable(false, true, false, false, false) and #(t:getCreatures() or {}) == 0 and (not oh or t:getHouse() == oh) then
					player:teleportTo(q, true)
					moved = player:getPosition() == q and 1 or 0
				end
			end
		end
		local p = player:getPosition()
		logger.info("[LOADTEST] rv cr7beside {} moved={} x={} y={} other={} asked={}", name, moved, p.x, p.y,
			other and other:getName():gsub(" ", "_") or "none", (rest:gsub(" ", "_")))
	elseif what == "guest" then -- "<hid> <name>": that player on the house's guest list (so they may step inside)
		local hid, who = rest:match("^(%d+)%s+(.+)$")
		local h = hid and House(tonumber(hid))
		if h then
			h:setAccessList(GUEST_LIST, who)
		end
		logger.info("[LOADTEST] rv cr7guest {} house={} ok={}", name, hid or 0, h and 1 or 0)
	elseif what == "selltry" then -- "!sellhouse <name>" as the command does it, with the engine's answer logged
		local partner = Player(rest)
		local t = Tile(player:getPosition())
		local h = t and t:getHouse()
		local rv = (partner and h) and h:startTrade(player, partner) or -1
		local names = {}
		for _, k in ipairs({ "RETURNVALUE_NOERROR", "RETURNVALUE_TRADEPLAYERFARAWAY", "RETURNVALUE_YOUDONTOWNTHISHOUSE", "RETURNVALUE_TRADEPLAYERALREADYOWNSAHOUSE",
			"RETURNVALUE_TRADEPLAYERHIGHESTBIDDER", "RETURNVALUE_YOUCANNOTTRADETHISHOUSE" }) do
			if _G[k] == rv then
				names[#names + 1] = k
			end
		end
		logger.info("[LOADTEST] rv cr7selltry {} partner={} house={} answer={} means={}", name, partner and 1 or 0, h and h:getId() or 0, tostring(rv),
			#names > 0 and table.concat(names, ",") or "?")
	elseif what == "mana" then
		player:addMana(player:getMaxMana())
	elseif what == "holdbless" then -- "2,4,6": exactly these of the priest's five held
		for b = 2, 6 do
			player:removeBlessing(b, 1)
		end
		for b in rest:gmatch("%d+") do
			player:addBlessing(tonumber(b), 1)
		end
		logger.info("[LOADTEST] rv cr7holdbless {} one={} bank={}", name, Blessings.getBlessingCost(player:getLevel(), false), player:getBankBalance())
	elseif what == "ropefile" then -- "<file>" (BT1): a rope on a free tile beside the character, in the house it stands in,
		-- and the move packet that drags it into the character's backpack written into the file (the bot sends it as is)
		local o = player:getPosition()
		local oh = Tile(o) and Tile(o):getHouse()
		if not player:getSlotItem(CONST_SLOT_BACKPACK) then
			player:addItemEx(Game.createItem(2854, 1), false, CONST_SLOT_BACKPACK, FLAG_NOLIMIT)
		end
		local at, stack
		for _, d in ipairs({ { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 }, { 1, 1 }, { -1, -1 }, { 1, -1 }, { -1, 1 } }) do
			local q = Position(o.x + d[1], o.y + d[2], o.z)
			local t = Tile(q)
			if not at and oh and t and t:getHouse() == oh and t:isWalkable(false, true, false, false, false) and #(t:getCreatures() or {}) == 0 then
				local it = Game.createItem(3003, 1, q)
				if it then
					at, stack = q, Tile(q):getThingIndex(it)
				end
			end
		end
		if at then
			local function u16(v) return string.format("%02x%02x", v % 256, math.floor(v / 256)) end
			local hex = "78" .. u16(at.x) .. u16(at.y) .. string.format("%02x", at.z) .. u16(3003) .. string.format("%02x", stack)
				.. u16(65535) .. u16(CONST_SLOT_BACKPACK) .. "00" .. "01"
			local f = io.open(rest, "w")
			if f then
				f:write(hex)
				f:close()
			end
		end
		logger.info("[LOADTEST] rv cr7rope {} house={} x={} y={} z={} stack={} carried={}", name, oh and oh:getId() or 0,
			at and at.x or 0, at and at.y or 0, at and at.z or 0, stack or -1, player:getItemCount(3003))
	elseif what == "carry" then -- "<itemid>": how many the character carries, and which house it stands in
		local t = Tile(player:getPosition())
		local h = t and t:getHouse()
		logger.info("[LOADTEST] rv cr7carry {} id={} n={} house={}", name, tonumber(rest) or 0, player:getItemCount(tonumber(rest) or 0), h and h:getId() or 0)
	elseif what == "bank" then -- the bank balance and the gold carried
		logger.info("[LOADTEST] rv cr7bank {} bank={} money={}", name, player:getBankBalance(), player:getMoney())
	elseif what == "buybless" then
		for b = 2, 6 do
			if not player:hasBlessing(b) then
				player:addBlessing(b, 1)
			end
		end
	elseif what == "bless" then
		local held = {}
		for b = 1, 8 do
			if player:hasBlessing(b) then
				held[#held + 1] = tostring(b)
			end
		end
		logger.info("[LOADTEST] rv cr7bless {} held={} mode={} level={}", name, #held > 0 and table.concat(held, ",") or "none",
			Difficulty.get(player), player:getLevel())
	end
	return false
end
cmd:separator(" ")
cmd:groupType("normal")
cmd:register()
