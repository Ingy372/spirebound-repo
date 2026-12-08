-- Real-character checks for Floor 2's herds and evening (roadmap HL12; tools/hl12_review.py). Like dev_review.lua: only
-- when the server was started with SPIRE_LOADTEST=1 (a test copy; the live server never sets it), and only for the
-- loadbotN@localhost test accounts. Each command logs a "[LOADTEST] rv h12<what> <name> ..." line the tool reads.
--   /h12 herd <file>    Floor 2 open (test copy); stand 4 tiles from the first roe herd (f2_herd_*); write the nearest roe's id into <file> (for
--                       the bot's "attackfile"); log how far each roe of the herd stands from you
--   /h12 close <file>   stand beside the nearest roe (they keep away) and write its id into <file>
--   /h12 strike         one real hit of 10 from you on the creature you are attacking (the bot's "attackfile" chose
--                       it; a roe keeps out of a sword's reach); logs whether it was a roe
--   /h12 look           log, for the roe round you: how far each stands, its speed, whether it is bolting, its health
--   /h12 dusk <file>    night falls on Floor 2 (as the clock does it); stand beside the herders' fire and write the fire
--                       ("x y z id stackpos") into <file> (for the bot's "usefile")
--   /h12 state          log the Switchback's lit lamps, the roe at the water, the fire, the hams you carry
--   /h12 dawn           day breaks (as the clock does it), then the clock is handed back to the game's own time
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

local E, H                          -- set at each command: this file loads before floor2_evening.lua and floor2_herds.lua

local function write(file, line)
	local f = file and file ~= "" and io.open(file, "w")
	if f then
		f:write(line .. "\n")
		f:close()
	end
end

local function roeRound(player, range)
	local out = {}
	for _, c in ipairs(Game.getSpectators(player:getPosition(), false, false, range, range, range, range)) do
		if c:isMonster() and c:getName() == "Highland Roe" then
			table.insert(out, c)
		end
	end
	return out
end

local function dist(a, b)
	return math.max(math.abs(a.x - b.x), math.abs(a.y - b.y))
end

local function standNear(at, r)
	for rr = r, r + 3 do
		for dx = -rr, rr do
			for dy = -rr, rr do
				if math.max(math.abs(dx), math.abs(dy)) == rr then
					local p = Position(at.x + dx, at.y + dy, at.z)
					local t = Tile(p)
					if t and t:getGround() and t:isWalkable(false, false, false, false, true) and not t:getTopCreature()
						and not t:hasFlag(TILESTATE_PROTECTIONZONE) then
						return p
					end
				end
			end
		end
	end
	return Position(at.x, at.y, at.z)
end

local h12 = TalkAction("/h12")
function h12.onSay(player, words, param)
	if not isBot(player) then
		return false
	end
	local cmd, rest = param:match("^%s*(%a+)%s*(.*)$")
	local me = player:getName()
	E, H = SpireF2Evening, SpireHerds
	if cmd == "herd" then
		if not Floors.get(1).bossDeadAt then
			Floors.recordClear(1, { "Loadbot" }, nil, 0) -- Floor 2 open on this test copy (as dev_review.lua's hlprep)
		end
		local herd
		for i = 1, 30 do
			local p = WorldPoints["f2_herd_" .. i]
			if p then
				for _, c in ipairs(Game.getSpectators(Position(p.x, p.y, p.z), false, false, 6, 6, 6, 6)) do
					if c:isMonster() and c:getName() == "Highland Roe" then
						herd = herd or p
					end
				end
			end
		end
		if not herd then
			logger.info("[LOADTEST] rv h12herd {} found=0", me)
			return true
		end
		player:teleportTo(standNear(herd, 4), true)
		local roe = roeRound(player, 9)
		table.sort(roe, function(a, b) return dist(a:getPosition(), player:getPosition()) < dist(b:getPosition(), player:getPosition()) end)
		if roe[1] then
			write(rest, tostring(roe[1]:getId()))
		end
		H12_SEEN = {}
		for _, c in ipairs(roe) do
			table.insert(H12_SEEN, c:getId())
		end
		local ds = {}
		for _, c in ipairs(roe) do
			table.insert(ds, dist(c:getPosition(), player:getPosition()))
		end
		logger.info("[LOADTEST] rv h12herd {} found={} near={} dists={}", me, #roe, ds[1] or -1, table.concat(ds, ","))
	elseif cmd == "close" then
		local roe = roeRound(player, 30)
		table.sort(roe, function(a, b) return dist(a:getPosition(), player:getPosition()) < dist(b:getPosition(), player:getPosition()) end)
		if roe[1] then
			player:teleportTo(standNear(roe[1]:getPosition(), 1), true)
			write(rest, tostring(roe[1]:getId()))
		end
		logger.info("[LOADTEST] rv h12close {} found={}", me, #roe)
	elseif cmd == "look" then
		local where = {}
		for _, id in ipairs(H12_SEEN or {}) do
			local c = Creature(id)
			table.insert(where, c and (dist(c:getPosition(), player:getPosition()) .. "@" .. c:getPosition().x .. "/" .. c:getPosition().y) or "gone")
		end
		logger.info("[LOADTEST] rv h12where {} herd={}", me, table.concat(where, ","))
		local roe = roeRound(player, 30)
		local ds, sp, bolting, hurt = {}, {}, 0, 0
		for _, c in ipairs(roe) do
			table.insert(ds, dist(c:getPosition(), player:getPosition()))
			table.insert(sp, c:getSpeed())
			if H.bolting[c:getId()] then
				bolting = bolting + 1
			end
			if c:getHealth() < c:getMaxHealth() then
				hurt = hurt + 1
			end
		end
		logger.info("[LOADTEST] rv h12look {} found={} dists={} speeds={} bolting={} hurt={}", me, #roe,
			table.concat(ds, ","), table.concat(sp, ","), bolting, hurt)
	elseif cmd == "strike" then
		local t = player:getTarget()
		local isRoe = t and t:isMonster() and t:getName() == "Highland Roe"
		if isRoe then
			doTargetCombatHealth(player, t, COMBAT_PHYSICALDAMAGE, -10, -10, CONST_ME_DRAWBLOOD)
		end
		logger.info("[LOADTEST] rv h12strike {} target={}", me, isRoe and "roe" or (t and t:getName():gsub(" ", "_") or "none"))
	elseif cmd == "dusk" then
		E.forceNight = true
		E.set(E.isNight(), false)
		local fire = E.fireItem()
		if fire then
			local at = fire:getPosition()
			player:teleportTo(standNear(at, 1), true)
			write(rest, string.format("%d %d %d %d %d", at.x, at.y, at.z, fire:getId(), Tile(at):getThingIndex(fire)))
		end
		logger.info("[LOADTEST] rv h12dusk {} night={} fire={}", me, tostring(E.night), fire and fire:getId() or 0)
	elseif cmd == "state" then
		local lit = 0
		for _, p in ipairs(E.lampPoints()) do
			if Tile(Position(p.x, p.y, p.z)):getItemById(E.LAMP_LIT) then
				lit = lit + 1
			end
		end
		local roe = 0
		for _, id in ipairs(E.roe) do
			if Monster(id) then
				roe = roe + 1
			end
		end
		local fire = E.fireItem()
		logger.info("[LOADTEST] rv h12state {} lamps={} lit={} roe={} fire={} hams={}", me, #E.lampPoints(), lit, roe,
			fire and fire:getId() or 0, player:getItemCount(E.SUPPER_ITEM))
	elseif cmd == "dawn" then
		E.forceNight = false
		E.set(E.isNight(), false)
		local fire = E.fireItem()
		logger.info("[LOADTEST] rv h12dawn {} night={} fire={} roe={}", me, tostring(E.night), fire and fire:getId() or 0, #E.roe)
		E.forceNight = nil
	end
	return true
end
h12:separator(" ")
h12:groupType("normal")
h12:register()
