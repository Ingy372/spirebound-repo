-- Real-character checks for the boss mechanics of the Gate Hound, the Horn Brute, the Crowned Aurochs, the Sluice Warden
-- and the Drain Matron (boss
-- mechanics, 2026-12-23; tools/ai4_review.py --only BOSSMECH). Only when the server was started with SPIRE_LOADTEST=1
-- (the test copies), and only for the loadbotN@localhost test accounts. The boss, the circles and the hit are the real
-- fight's own code; the Axe-Lord's own scenes are in dev_axe.lua.
--   /bossm <hound|brute|aurochs|warden|matron> boss  the boss at its spawn, full health, held where it stands for the
--                                               scene (the Underkeep's two also stop their own mechanics for 40 s)
--   /bossm <boss> stand <near|ring2|far|side>      this character 1 tile east of it, 2 east, 4 east, or 4 east and 2
--                                               south (out of a lane drawn to 4 east); healed
--   /bossm <boss> fire <kind>                      hound: howl, lunge (at this character), scorch; brute: rushin;
--                                               aurochs: shadow; warden: undertow; matron: silt (pools
--                                               under the players near her)
--   /bossm <boss> read <kind>                      whether the last landing of that mechanic hit this character
--   /bossm <boss> leave                            to the temple, and the boss walks again
if os.getenv("SPIRE_LOADTEST") ~= "1" then
	return
end

local BOSS = { hound = "Gate Hound", brute = "Horn Brute", aurochs = "Crowned Aurochs", warden = "Sluice Warden",
	matron = "Drain Matron" }

-- the Underkeep bosses' own spots (as dev_underkeep.lua)
local function ukSpot(name)
	if name == "Sluice Warden" then
		local p = WorldPoints.uk1_miniboss
		return p and Position(p.x, p.y, p.z)
	end
	local e = WorldPoints.uk_wing2_entry
	return e and Position(e.x - 3 + 52, e.y - 3 + 32, e.z)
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

local function findBoss(name)
	local def = SpireBoss.defs[name]
	local at = def and WorldPoints[def.spawnPoint] or ukSpot(name)
	if not at then
		return nil
	end
	for _, c in ipairs(Game.getSpectators(Position(at.x, at.y, at.z), false, false, 14, 14, 14, 14)) do
		if c:isMonster() and c:getName() == name then
			return c
		end
	end
	if not def then
		return Game.createMonster(name, Position(at.x, at.y, at.z), true, true)
	end
	return SpireBoss.spawn(name)
end

local held = {}
local last = {} -- "boss:kind" -> { hit = names, at = time }

local cmd = TalkAction("/bossm")
function cmd.onSay(player, words, param)
	if not isBot(player) then
		return true
	end
	local which, c, a = param:match("^(%S+)%s*(%S*)%s*(%S*)")
	local name = BOSS[which or ""]
	local m = name and findBoss(name)
	if not m then
		out("bm", player, { error = "noboss", which = which })
		return false
	end
	local id, q = m:getId(), m:getPosition()
	local uk = which == "warden" or which == "matron"
	local st = SpireBoss.fights[id]
	if not st and not uk then
		st = SpireBoss.newState()
		SpireBoss.fights[id] = st
	end
	if c == "boss" then
		m:addHealth(m:getMaxHealth() - m:getHealth())
		if not held[id] and m:getSpeed() > 0 then
			held[id] = m:getSpeed()
			m:changeSpeed(-m:getSpeed())
		end
		if uk then
			SpireUkBoss.state[id] = SpireUkBoss.state[id] or {}
			SpireUkBoss.state[id].quietUntil = os.time() + 40
		end
		out("bmboss", player, { boss = which, hp = m:getHealth() })
	elseif c == "stand" then
		local dx = a == "near" and 1 or (a == "ring2" and 2 or 4)
		local dy = a == "side" and 2 or 0
		player:teleportTo(Position(q.x + dx, q.y + dy, q.z), true)
		player:addHealth(player:getMaxHealth())
		local p = player:getPosition()
		out("bmstand", player, { boss = which, at = a, dist = math.max(math.abs(p.x - q.x), math.abs(p.y - q.y)) })
	elseif c == "fire" then
		local key = which .. ":" .. a
		local function done(hit) last[key] = { hit = hit or {}, at = os.time() } end
		if which == "hound" then
			SpireBoss.houndFire(m, a, player)
			local tr = SpireBoss.houndTrace
			local before = tr[a] and tr[a].at
			addEvent(function()
				if tr[a] and tr[a].at ~= before then done(tr[a].hit) end
			end, 3600)
		elseif which == "brute" and a == "rushin" then
			st.flags.lastRushIn = nil
			SpireF2Bosses.bruteRushIn(m, st, os.time())
			addEvent(function() done(st.flags.lastRushIn) end, 3600)
		elseif uk then
			local U = SpireUkBoss
			local was = U.trace[a]
			if a == "undertow" then U.undertow(m) elseif a == "silt" then U.siltBloom(m) end
			addEvent(function()
				if U.trace[a] and U.trace[a] ~= was then done(U.trace[a].hit) end
			end, 3600)
		elseif which == "aurochs" and a == "shadow" then
			st.flags.lastShadow = nil
			SpireF2Bosses.crownShadow(m, st, os.time())
			addEvent(function() done(st.flags.lastShadow) end, 3600)
		end
		out("bmfire", player, { boss = which, kind = a })
	elseif c == "read" then
		local tr = last[which .. ":" .. a]
		local me = 0
		for _, n in ipairs(tr and tr.hit or {}) do
			if n == player:getName() then me = 1 end
		end
		out("bmread", player, { boss = which, kind = a, me = me, age = tr and (os.time() - tr.at) or 999,
			hit = tr and (#tr.hit > 0 and table.concat(tr.hit, ",") or "nobody") or "-" })
	elseif c == "leave" then
		local t = WorldPoints.temple_hearthgate
		if t then player:teleportTo(Position(t.x, t.y, t.z), true) end
		player:addHealth(player:getMaxHealth())
		if held[id] then
			m:changeSpeed(held[id])
			held[id] = nil
		end
		out("bmleave", player, {})
	end
	return false
end
cmd:separator(" ")
cmd:groupType("normal")
cmd:register()
