-- Real-character checks for the ground chests (Jay's playtest 2026-12-21: the Sunken Grotto's chest said "Sorry, not
-- possible"; tools/loadtest.py review --only CH1). Like dev_hl6.lua: only when the server was started with
-- SPIRE_LOADTEST=1 (tools/loadtest.py does that on its own test copy; the live server never sets it), and only for the
-- loadbotN@localhost test accounts. The commands set the scene and write what the test client does next into a file; the
-- client uses the chest with the game's own use packet, as a right click does.
--   /ch go <ground> <file>      Floor 2 open if needed; forget this character's and account's record of that chest;
--                               stand next to it; write "x y z clientid stackpos" of the chest into <file>
--   /ch raw <ground> <file>     write the use packet with container slot 1, as OTClient sends it for a container item
--   /ch state <ground> <file>   log what the character holds of that chest (first reward, last fill), and how many
--                               packets the client noted in <file> (loadbot "listen")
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

local function write(file, text)
	local f = io.open(file, "w")
	if f then
		f:write(text)
		f:close()
	end
end

local function lines(file)
	local n = 0
	local f = file and file ~= "" and io.open(file, "r")
	if f then
		for _ in f:lines() do
			n = n + 1
		end
		f:close()
	end
	return n
end

local ch = TalkAction("/ch")
function ch.onSay(player, words, param)
	if not isBot(player) then
		return false
	end
	local cmd, gid, file, keep = param:match("^%s*(%a+)%s+(%S+)%s*(%S*)%s*(%S*)")
	local wp = WorldPoints["chest_" .. (gid or "")]
	if cmd == "go" and wp then
		if gid:sub(1, 3) == "f2_" and not Floors.get(1).bossDeadAt then
			Floors.recordClear(1, { "Loadbot" }, nil, 0) -- Floor 2 open on this test copy
		end
		-- a chest opens only at its ground's levels (exploit review 2026-12-22): a test character below them is raised to the
		-- ground's lowest level first, unless "keep" is given (the check that a low character is refused)
		for _, g in ipairs(SpireWilds.grounds) do
			if g.id == gid and keep ~= "keep" and player:getLevel() < g.lo then
				local function need(l) return math.floor((50 * l * l * l - 150 * l * l + 400 * l) / 3) end
				player:addExperience(need(g.lo) - player:getExperience(), false)
			end
		end
		player:kv():scoped("spirebound-chests"):remove(gid)
		kv.scoped("account"):scoped(tostring(player:getAccountId())):scoped("spirebound-chests-first"):remove(gid)
		local pos = Position(wp.x, wp.y, wp.z)
		local stand
		for _, d in ipairs({ { 0, 1 }, { 1, 0 }, { -1, 0 }, { 0, -1 }, { 1, 1 }, { -1, 1 }, { 1, -1 }, { -1, -1 } }) do
			local q = Position(pos.x + d[1], pos.y + d[2], pos.z)
			local t = Tile(q)
			if t and t:isWalkable(false, true, false, false, false) then
				stand = q
				break
			end
		end
		local t = Tile(pos)
		local chest = t and t:getItemById(SpireChests.ITEM)
		if stand then
			player:teleportTo(stand, true)
		end
		write(file, chest and string.format("%d %d %d %d %d", pos.x, pos.y, pos.z, chest:getId(), t:getThingIndex(chest)) or "")
		logger.info("[LOADTEST] rv chgo {} ground={} chest={} aid={} stack={} stand={} level={}", player:getName(), gid,
			chest and 1 or 0, chest and chest:getActionId() or 0, chest and t:getThingIndex(chest) or -1, stand and 1 or 0, player:getLevel())
	elseif cmd == "raw" and wp then -- the same use, as OTClient sends it for a container item: with a container slot (1)
		local t = Tile(Position(wp.x, wp.y, wp.z))
		local chest = t and t:getItemById(SpireChests.ITEM)
		local function le(n, bytes)
			local out = ""
			for _ = 1, bytes do
				out = out .. string.format("%02x", n % 256)
				n = math.floor(n / 256)
			end
			return out
		end
		write(file, chest and ("82" .. le(wp.x, 2) .. le(wp.y, 2) .. le(wp.z, 1) .. le(chest:getId(), 2) .. le(t:getThingIndex(chest), 1) .. le(1, 1)) or "")
	elseif cmd == "state" and wp then
		local rec = player:kv():scoped("spirebound-chests"):get(gid) or {}
		logger.info("[LOADTEST] rv chstate {} ground={} first={} last={} heard={}", player:getName(), gid,
			rec.first and 1 or 0, rec.last and 1 or 0, lines(file))
	else
		logger.info("[LOADTEST] rv chbad {} param={}", player:getName(), param)
	end
	return false
end
ch:separator(" ")
ch:groupType("normal")
ch:register()
