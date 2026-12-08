-- Real-character checks for Floor 2's secrets (roadmap HL6; tools/loadtest.py review --only HL6). Like dev_review.lua:
-- only when the server was started with SPIRE_LOADTEST=1 (tools/loadtest.py does that on its own test copy; the live
-- server never sets it), and only for the loadbotN@localhost test accounts. The commands only set the scene and write
-- what the test client should do next into a file (where to walk, what to use); the client does the real thing (walks,
-- uses, buys) and the find goes through the game's own path. Each logs a "[LOADTEST] rv ..." line the tool reads.
--   /hl6 prep <n> <file>     Floor 2 open; forget secret f2s<n> for this character; a shovel or a rope in the backpack
--                            and a torch in the backpack where the secret needs them; stand a few steps from its place
--   /hl6 walk <point> <file> write the steps (n/e/s/w) from here to beside that f2_ point (onto it with "on:")
--   /hl6 use <point> <file>  write "x y z clientid stackpos" of the secret's thing at that f2_ point
--   /hl6 open x <file>       write the backpack's use line (the client opens it as container 0)
--   /hl6 usewith <point> <file>  write the backpack's shovel or rope used on that f2_ point
--   /hl6 reset x             close the floors again (run last)
--   /hl6 found <n>           log whether this character has found f2s<n>, its position, health and nearby monsters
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

local F = SpireFloor2Secrets

local function P(name)
	local p = WorldPoints["f2_" .. name]
	return p and Position(p.x, p.y, p.z) or nil
end

local function write(file, text)
	local f = io.open(file, "w")
	if f then
		f:write(text)
		f:close()
	end
end

-- the steps from `from` to `to` (or to a tile beside it): breadth-first over walkable tiles, any zone
local LETTER = { [1] = { [0] = "e" }, [-1] = { [0] = "w" }, [0] = { [1] = "s", [-1] = "n" } }
local function steps(from, to, onto)
	local function key(x, y) return x * 4096 + y end
	local prev, queue, head = { [key(from.x, from.y)] = false }, { { from.x, from.y } }, 1
	local goal
	while head <= #queue do
		local x, y = queue[head][1], queue[head][2]
		head = head + 1
		local d = math.max(math.abs(x - to.x), math.abs(y - to.y))
		if (onto and d == 0) or (not onto and d == 1) then
			goal = { x, y }
			break
		end
		for _, dd in ipairs({ { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 } }) do
			local nx, ny = x + dd[1], y + dd[2]
			if math.abs(nx - from.x) <= 40 and math.abs(ny - from.y) <= 40 and prev[key(nx, ny)] == nil then
				local t = Tile(Position(nx, ny, from.z))
				local isGoal = onto and nx == to.x and ny == to.y
				if t and (isGoal or t:isWalkable(false, true, true, false, false)) then
					prev[key(nx, ny)] = key(x, y)
					table.insert(queue, { nx, ny })
				end
			end
		end
	end
	if not goal then
		return nil
	end
	local out, k = {}, key(goal[1], goal[2])
	while prev[k] do
		local px = prev[k]
		local dx, dy = math.floor(k / 4096) - math.floor(px / 4096), (k % 4096) - (px % 4096)
		table.insert(out, 1, LETTER[dx][dy])
		k = px
	end
	return table.concat(out)
end

-- where each secret's test starts: a few steps from its place, on its level
local START = {
	[1] = { "secret_1", 0, 3 }, [2] = { "nest_foot", 0, 3 }, [3] = { "secret_3", 0, -7 }, [4] = { "lamb_home", 0, 0 },
	[5] = { "lip_root", 2, 0 }, [6] = { "secret_6", 0, 2 }, [7] = { "bull_outside", -3, 0 }, [8] = { "pedlar", 0, 2 },
	[9] = { "blaze_1", 2, 2 }, [10] = { "grotto_stair", 0, -1 }, [11] = { "secret_11", 0, 3 }, [12] = { "secret_12", -4, 0 },
}

local function free(pos)
	local t = Tile(pos)
	if t and t:isWalkable(false, true, false, false, false) then
		return pos
	end
	for r = 1, 3 do
		for dx = -r, r do
			for dy = -r, r do
				local q = Position(pos.x + dx, pos.y + dy, pos.z)
				local tq = Tile(q)
				if tq and tq:isWalkable(false, true, false, false, false) then
					return q
				end
			end
		end
	end
	return pos
end

local function useLine(pos, aid)
	local t = Tile(pos)
	if not t then
		return ""
	end
	local things = t:getItems() or {}
	table.insert(things, t:getGround())
	for _, it in ipairs(things) do
		if it and (not aid or it:getActionId() == aid) then
			return string.format("%d %d %d %d %d", pos.x, pos.y, pos.z, it:getId(), t:getThingIndex(it))
		end
	end
	return ""
end

local AIDS = { kneel = "stone", secret_6 = "chime", secret_7 = "mouth", blaze = "fir", secret_10 = "pictures",
	secret_11 = "heap", secret_12 = "plank", nest_rope = "nestrope" }

local hl6 = TalkAction("/hl6")
function hl6.onSay(player, words, param)
	if not isBot(player) then
		return false
	end
	local cmd, a, b = param:match("^%s*(%a+)%s+(%S+)%s*(%S*)")
	if cmd == "prep" then
		local n = tonumber(a)
		if not Floors.get(1).bossDeadAt then
			Floors.recordClear(1, { "Loadbot" }, nil, 0) -- Floor 2 open on this test copy (floorsreset undoes it)
		end
		SpireSecrets.forget(player, "f2s" .. n)
		F.kneeling[player:getId()], F.strikes[player:getId()] = nil, nil
		local tool = (n == 1 and 3457) or (n == 2 and 3003) or nil
		if tool then
			player:addItem(tool, 1) -- into the backpack (the test client opens it and uses the tool from there)
		end
		if n == 10 then
			player:addItem(2920, 1)
		elseif n == 8 then
			player:addMoney(100)
		elseif n == 4 then
			F.placeLamb()
		end
		player:addHealth(player:getMaxHealth())
		local s = START[n]
		local base = P(s[1])
		player:teleportTo(free(Position(base.x + s[2], base.y + s[3], base.z)), true)
		local p = player:getPosition()
		logger.info("[LOADTEST] rv hlsixprep {} secret={} found={} x={} y={} z={}", player:getName(), n,
			SpireSecrets.hasFound(player, "f2s" .. n) and 1 or 0, p.x, p.y, p.z)
	elseif cmd == "walk" or cmd == "onto" then
		local to = P(a)
		local path = to and steps(player:getPosition(), to, cmd == "onto") or nil
		write(b, path or "")
		logger.info("[LOADTEST] rv hlsixwalk {} to={} steps={}", player:getName(), a, path and #path or -1)
	elseif cmd == "use" then
		local key = a:match("^(%a+)") == "kneel" and "kneel" or a:match("^(blaze)") or a
		write(b, useLine(P(a), F.AID[AIDS[key] or ""]))
	elseif cmd == "open" then -- open the backpack (as a right click on it does): it becomes container 0
		local bp = player:getSlotItem(CONST_SLOT_BACKPACK)
		write(b, bp and string.format("65535 %d 0 %d 0", CONST_SLOT_BACKPACK, bp:getId()) or "")
	elseif cmd == "usewith" then -- the shovel or rope in the open backpack, used on that point
		local to, bp = P(a), player:getSlotItem(CONST_SLOT_BACKPACK)
		local line = ""
		for i = 0, (bp and bp:getSize() or 0) - 1 do
			local it = bp:getItem(i)
			if to and it and (it:getId() == 3457 or it:getId() == 3003) then
				line = string.format("65535 %d %d %d %d %d %d %d", 0x40, i, it:getId(), i, to.x, to.y, to.z)
				break
			end
		end
		write(b, line)
	elseif cmd == "reset" then -- close the floors again (the test database is shared by every check on this copy)
		for n = 1, 10 do
			Floors.reset(n)
		end
		logger.info("[LOADTEST] rv hlsixreset {} floortwo={}", player:getName(), Floors.isOpen(2) and 1 or 0)
	elseif cmd == "found" then
		local n = tonumber(a)
		local p = player:getPosition()
		local mons = 0
		for _, c in ipairs(Game.getSpectators(p, false, false, 7, 7, 5, 5)) do
			if c:isMonster() then
				mons = mons + 1
			end
		end
		logger.info("[LOADTEST] rv hlsixfound {} secret={} found={} x={} y={} z={} hp={} maxhp={} monsters={} gold={}", player:getName(), n,
			SpireSecrets.hasFound(player, "f2s" .. n) and 1 or 0, p.x, p.y, p.z, player:getHealth(), player:getMaxHealth(), mons,
			player:getMoney() + player:getBankBalance())
	end
	return true
end
hl6:separator(" ")
hl6:groupType("normal")
hl6:register()
