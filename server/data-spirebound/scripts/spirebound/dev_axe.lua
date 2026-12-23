-- Real-character checks for the Axe-Lord's four (boss mechanics, 2026-12-23; tools/ai4_review.py --only AXE). Only when
-- the server was started with SPIRE_LOADTEST=1 (the test copies), and only for the loadbotN@localhost test accounts.
-- The boss, the warning circles, the hit and its damage are the real fight's own code (SpireBoss.axeFire, telegraph).
--   /axe boss                     the Axe-Lord at his spawn, full health, held where he stands for the scene
--   /axe stand <near|far|stripe0|stripe1>   this character one tile east of him, five tiles east, or on a tile the Stair
--                                 Cut's first wave hits (stripe0) or its safe stripe (stripe1), healed
--   /axe fire <cleave|closer|whirl|cut>     the mechanic now (the cleave on this character)
--   /axe read [kind]              who the last landing of each mechanic hit, and whether this character was among them
--   /axe leave                    to the temple, and the boss walks again
if os.getenv("SPIRE_LOADTEST") ~= "1" then
	return
end

local NAME = "Axe-Lord of the Stair"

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

local function findBoss()
	local at = WorldPoints[SpireBoss.defs[NAME].spawnPoint]
	for _, c in ipairs(Game.getSpectators(Position(at.x, at.y, at.z), false, false, 12, 12, 12, 12)) do
		if c:isMonster() and c:getName() == NAME then
			return c
		end
	end
	return SpireBoss.spawn(NAME)
end

local function open(p)
	local t = Tile(p)
	return t and t:getGround() and not t:getTopCreature() and t:isWalkable(false, false, false, false, true)
end

local held = {} -- boss id -> speed taken away for the scene

local cmd = TalkAction("/axe")
function cmd.onSay(player, words, param)
	if not isBot(player) then
		return true
	end
	local c, a = param:match("^(%S*)%s*(%S*)")
	local m = findBoss()
	if not m then
		out("axe", player, { error = "noboss" })
		return false
	end
	local q = m:getPosition()
	if c == "boss" then
		m:addHealth(m:getMaxHealth() - m:getHealth())
		if not held[m:getId()] and m:getSpeed() > 0 then
			held[m:getId()] = m:getSpeed()
			m:changeSpeed(-m:getSpeed())
		end
		out("axeboss", player, { hp = m:getHealth(), x = q.x, y = q.y })
	elseif c == "stand" then
		local to
		if a == "near" then
			to = Position(q.x + 1, q.y, q.z)
			if not open(to) then to = Position(q.x, q.y + 1, q.z) end
		elseif a == "far" then
			to = Position(q.x + 5, q.y, q.z)
		else
			local want = a == "stripe1" and 1 or 0
			for r = 4, 7 do
				for dy = -2, 2 do
					local p = Position(q.x + r, q.y + dy, q.z)
					if not to and open(p) and SpireBoss.cutStripe(p.x, p.y, 0) == want then to = p end
				end
			end
		end
		if to then player:teleportTo(to, true) end
		player:addHealth(player:getMaxHealth())
		local p = player:getPosition()
		out("axestand", player, { at = a, dist = math.max(math.abs(p.x - q.x), math.abs(p.y - q.y)),
			stripe = SpireBoss.cutStripe(p.x, p.y, 0) })
	elseif c == "fire" then
		SpireBoss.axeFire(m, a, player)
		out("axefire", player, { kind = a })
	elseif c == "read" then
		local mine = 0
		local function list(kind)
			local tr = SpireBoss.axeTrace[kind]
			if not tr then return "-" end
			for _, n in ipairs(tr.hit or {}) do
				if n == player:getName() then mine = mine + (kind == a and 1 or 0) end
			end
			return #tr.hit > 0 and table.concat(tr.hit, ",") or "nobody"
		end
		local f = { cleave = list("cleave"), closer = list("closer"), whirl = list("whirl"), cut = list("cut") }
		local tr = SpireBoss.axeTrace[a]
		f.me, f.kind, f.health, f.max = mine, a, player:getHealth(), player:getMaxHealth()
		f.age = tr and (os.time() - tr.at) or 999 -- seconds since that mechanic last landed
		out("axeread", player, f)
	elseif c == "leave" then
		local t = WorldPoints.temple_hearthgate
		if t then player:teleportTo(Position(t.x, t.y, t.z), true) end
		player:addHealth(player:getMaxHealth())
		if held[m:getId()] then
			m:changeSpeed(held[m:getId()])
			held[m:getId()] = nil
		end
		out("axeleave", player, {})
	end
	return false
end
cmd:separator(" ")
cmd:groupType("normal")
cmd:register()
