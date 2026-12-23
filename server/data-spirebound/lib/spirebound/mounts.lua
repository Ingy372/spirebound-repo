-- Floor 2's mounts (roadmap HL10; approved design docs/superpowers/specs/2026-12-07-floor2-mounts-design.md).
-- Numbers and the mount list: tools/gen_mounts.py (lib/spirebound/mounts_data.lua). Events: scripts/spirebound/mounts.lua.
--
-- Riding sits on the engine's own mounts (the outfit window's mount picker and the mount key), with our rules on top:
--   * one speed for every mount: the engine's mount speed is 0 for all of them, and this script adds SpireMountData.SPEED
--     (about ten levels' worth) once the rider has settled (two seconds), less any Trail meal speed (the larger counts);
--   * off the mount the moment you attack, cast at something or are hit, and no getting back on for ten seconds after
--     the last blow given or taken;
--   * no riding underground, under a roof (houses, shops, the Spire's labyrinth) or in a boss hall: you step off;
--     the engine itself already puts riders on foot in protection zones and back up when they step out;
--   * mounts are account-wide: one tamed on any character is in the stable for all of them.
-- The First Saddle (design 5): Stablehand Wyn's quest for the Fell Pony, played here and in the events file.
SpireMounts = SpireMounts or { riders = {}, lastBlow = {}, led = {}, ledBy = {}, spooked = {}, offered = {}, homeSaid = {}, gentling = {} }
local M = SpireMounts
local D = SpireMountData

M.KV = "spirebound-mounts"      -- global kv: "acc-<account id>" = { m<id> = time }, "paid-<account id>" = time, "calf-<account id>" = kills, "opened" = time
M.PKV = "spirebound-saddle"     -- player kv: The First Saddle's state
M.WEEK = 7 * 86400
M.HERD_WORDS = { "dun", "grulla", "red dun" }
M.MEADOW_WORDS = { "the near meadow", "the far meadow" }

-- ---------------------------------------------------------------- pure rules
function M.nowMs()
	return os.mtime and os.mtime() or os.time() * 1000
end

-- May someone whose last blow was at lastBlowMs get on now? (nil = never in a fight)
function M.mayMount(lastBlowMs, nowMs)
	return not lastBlowMs or nowMs - lastBlowMs >= D.UNMOUNT_LOCK * 1000
end

-- Seconds left before someone may get back on (0 = may)
function M.lockLeft(lastBlowMs, nowMs)
	if M.mayMount(lastBlowMs, nowMs) then
		return 0
	end
	return math.ceil((D.UNMOUNT_LOCK * 1000 - (nowMs - lastBlowMs)) / 1000)
end

-- The speed riding adds when the Trail meal already gives trailSpeed: the larger of the two counts, never both
function M.bonusFor(trailSpeed)
	return math.max(0, D.SPEED - math.max(0, trailSpeed or 0))
end

-- Why nobody may ride here (nil = riding is fine). z: level; covered: a floor or roof over the tile; tier: WorldZones tier
function M.placeReason(z, covered, tier)
	if z > 7 then
		return "You can't ride underground. You lead your mount on foot."
	end
	if tier == "bossroom" then
		return "No riding in a boss hall. You step off your mount."
	end
	if tier == "spire" then
		return "No riding inside the Spire. You lead your mount on foot."
	end
	if covered then
		return "No riding under a roof. You step off your mount."
	end
	return nil
end

-- The herd Wyn names for the week of time t (1, 2 or 3: dun, grulla, red dun)
function M.weekHerd(t)
	return math.floor((t or os.time()) / M.WEEK) % 3 + 1
end

-- What an offering does: "ok" | "done" (the third: the pony is gentled) | "rush" (the herd bolts) | a refusal key.
-- s: { offers, last (seconds) }; c: { riding, lockLeft, hostileNear, dist, bolting }
function M.offerResult(s, c, now)
	if c.riding then
		return "riding"
	end
	if c.dist > D.OFFER_REACH then
		return "far"
	end
	if c.bolting then
		return "bolting"
	end
	if c.lockLeft > 0 then
		return "fight"
	end
	if c.hostileNear then
		return "prowler"
	end
	if (s.offers or 0) > 0 and now - (s.last or 0) < D.OFFER_RUSH then
		return "rush"
	end
	if (s.offers or 0) + 1 >= D.OFFERINGS then
		return "done"
	end
	return "ok"
end

-- The Crowned Calf (design 6): one roll for the whole party per kill; whoever of the credited lacks the calf and has
-- waited longest gets it, and anyone at the bad-luck limit gets it for sure. waits: { name = kills so far }.
-- Returns the name that gets the calf, or nil.
function M.calfWinner(waits, roll)
	local best, bestWait = nil, -1
	for name, w in pairs(waits) do
		if w + 1 >= D.CALF_PITY and w > bestWait then
			best, bestWait = name, w
		end
	end
	if best then
		return best
	end
	if roll >= D.CALF_CHANCE then
		return nil
	end
	for name, w in pairs(waits) do
		if w > bestWait or (w == bestWait and best and name < best) then
			best, bestWait = name, w
		end
	end
	return best
end

function M.byId(id)
	for _, m in ipairs(D.MOUNTS) do
		if m.id == id then
			return m
		end
	end
end

function M.byKey(key)
	for _, m in ipairs(D.MOUNTS) do
		if m.key == key then
			return m
		end
	end
end

function M.ponyOfHerd(herd)
	for _, m in ipairs(D.MOUNTS) do
		if m.herd == herd then
			return m
		end
	end
end

-- herd number of a Fell Pony herd animal by its name, or nil
function M.herdOfName(name)
	for _, m in ipairs(D.MOUNTS) do
		if m.herd and m.name == name then
			return m.herd
		end
	end
end

-- ---------------------------------------------------------------- riding is open (design 7): when Floor 2 is
function M.ridingOpen()
	if M.testOpen ~= nil then
		return M.testOpen
	end
	return Floors and Floors.isOpen(2) or false
end

-- ---------------------------------------------------------------- account-wide ownership (design 4)
local function gstore()
	return kv.scoped(M.KV)
end

function M.accountMounts(accountId)
	return gstore():get("acc-" .. accountId) or {}
end

function M.accountHas(accountId, mountId)
	return M.accountMounts(accountId)["m" .. mountId] ~= nil
end

-- Give a mount to the whole account: recorded once, added to every character of it that is online now (the rest get it
-- when they log in: M.sync). Returns true if it was new to the account.
function M.grant(player, mountId)
	local acc = player:getAccountId()
	local have = M.accountMounts(acc)
	local new = have["m" .. mountId] == nil
	if new then
		have["m" .. mountId] = os.time()
		gstore():set("acc-" .. acc, have)
	end
	for _, p in ipairs(Game.getPlayers()) do
		if p:getAccountId() == acc and not p:hasMount(mountId) then
			p:addMount(mountId)
		end
	end
	if not player:hasMount(mountId) then
		player:addMount(mountId)
	end
	return new
end

-- On login: every mount the account owns, on this character too
function M.sync(player)
	local n = 0
	for key in pairs(M.accountMounts(player:getAccountId())) do
		local id = tonumber(tostring(key):sub(2))
		if id and M.byId(id) and not player:hasMount(id) then
			player:addMount(id)
			n = n + 1
		end
	end
	return n
end

-- ---------------------------------------------------------------- riding
local function trailSpeed(player)
	local m = SpireCooking and SpireCooking.active and SpireCooking.active[player:getId()]
	if m and m.family == "trail" then
		return math.floor((m.value or 0) + 0.5)
	end
	return 0
end
M.trailSpeed = trailSpeed

function M.zoneTier(pos)
	for _, r in ipairs(D.NO_RIDE or {}) do -- the Spire's labyrinths (tools/gen_mounts.py NO_RIDE)
		if pos.x >= r[1] and pos.x <= r[3] and pos.y >= r[2] and pos.y <= r[4] and pos.z >= r[5] and pos.z <= r[6] then
			return "spire"
		end
	end
	return SpirePvP.tierOf(WorldZones, pos) -- the one zone rule (lib/spirebound/pvp.lua): boss rooms, then towns, win
end

function M.covered(pos)
	if pos.z <= 0 then
		return false
	end
	local above = Tile(Position(pos.x, pos.y, pos.z - 1))
	return above ~= nil and above:getGround() ~= nil
end

function M.placeReasonAt(pos)
	return M.placeReason(pos.z, M.covered(pos), M.zoneTier(pos))
end

function M.isRiding(player)
	return player:getOutfit().lookMount ~= 0
end

-- The speed bonus once settled (also re-worked out when a Trail meal starts or ends while riding)
function M.applyBonus(player)
	local r = M.riders[player:getId()]
	if not r or not r.settled then
		return
	end
	local want = M.bonusFor(trailSpeed(player))
	if want ~= (r.bonus or 0) then
		player:changeSpeed(want - (r.bonus or 0))
		r.bonus = want
	end
end

local function clearRider(player)
	local r = M.riders[player:getId()]
	if r and (r.bonus or 0) ~= 0 then
		player:changeSpeed(-r.bonus)
	end
	M.riders[player:getId()] = nil
end
M.clearRider = clearRider

-- Put a rider on foot (reason said to them). Safe to call on someone on foot. force: also when the shown outfit has no
-- mount (a refused mount: the engine has already marked the player mounted, though nothing was shown)
function M.dismount(player, reason, force)
	local o = player:getOutfit()
	if o.lookMount ~= 0 or force then
		o.lookMount = 0
		player:setOutfit(o) -- the engine's own "not mounted" (its mount speed is 0, so nothing else to undo)
	end
	clearRider(player)
	if reason then
		player:sendTextMessage(MESSAGE_STATUS, reason)
	end
end

-- A mount attempt the engine is making (the mount key, the outfit window, stepping out of a protection zone, login).
-- Returns nil if allowed (and starts the settling), or the reason it is refused.
function M.tryMount(player, lookMount)
	local pid = player:getId()
	if M.debug then
		logger.info("[LOADTEST] rv hl10try {} look={} lock={} place={}", player:getName(), lookMount,
			M.lockLeft(M.lastBlow[pid], M.nowMs()), M.placeReasonAt(player:getPosition()) or "ok")
	end
	local now = M.nowMs()
	local left = M.lockLeft(M.lastBlow[pid], now)
	if left > 0 then
		return string.format("Your mount won't settle so soon after a fight. Wait %d more second%s.", left, left == 1 and "" or "s")
	end
	local why = M.placeReasonAt(player:getPosition())
	if why then
		return why
	end
	local stamp = now
	M.riders[pid] = { since = stamp, settled = false, bonus = 0, look = lookMount }
	addEvent(function(cid, at)
		local p = Player(cid)
		local r = M.riders[cid]
		if p and r and r.since == at and M.isRiding(p) then
			r.settled = true
			M.applyBonus(p)
		end
	end, D.SETTLE * 1000, pid, stamp)
	return nil
end

-- A blow given or taken: the rider is on foot, and the ten seconds start again
function M.blow(player)
	local pid = player:getId()
	M.lastBlow[pid] = M.nowMs()
	if M.riders[pid] or M.isRiding(player) then
		local r = M.riders[pid]
		local settling = r and not r.settled
		M.dismount(player, settling and "The blow spooks your mount before it settles. You are on foot."
			or "In a fight, you're on foot: your mount bolts out from under you.")
	end
end

-- Once a second for every rider: still allowed to ride here?
function M.checkRider(player)
	if not M.isRiding(player) then
		if M.riders[player:getId()] then
			clearRider(player)
		end
		return
	end
	local why = M.placeReasonAt(player:getPosition())
	if why then
		M.dismount(player, why)
	end
end

-- ---------------------------------------------------------------- The First Saddle (design 5)
local function pstore(player)
	return player:kv():scoped(M.PKV)
end

M.CAKE_TOPUPS = 3 -- times Wyn tops up a climber's oat cakes during The First Saddle

function M.saddle(player)
	return pstore(player):get("state") or {}
end

function M.setSaddle(player, s)
	pstore(player):set("state", s)
	M.gentling[player:getId()] = s.stage == "herd" or nil -- who is gentling a herd right now (read on every nearby blow)
end

function M.paid(accountId)
	return gstore():get("paid-" .. accountId) ~= nil
end

function M.meadowPos(herd, meadow)
	local p = WorldPoints and WorldPoints[string.format("f2_pony_%d_%d", herd, meadow)]
	return p and Position(p.x, p.y, p.z) or nil
end

function M.wynPos()
	local p = WorldPoints and WorldPoints.f2_npc_stablemaster
	return p and Position(p.x, p.y, p.z) or nil
end

-- which meadow (1 or 2) of its herd a pony standing at pos is grazing, or nil if near neither
function M.meadowOf(herd, pos)
	local best, bestD = nil, 999
	for meadow = 1, 2 do
		local q = M.meadowPos(herd, meadow)
		if q and q.z == pos.z then
			local d = math.max(math.abs(q.x - pos.x), math.abs(q.y - pos.y))
			if d < bestD then
				best, bestD = meadow, d
			end
		end
	end
	return bestD <= 16 and best or nil
end

-- Direction words from one place to another ("north-east of Highrest")
function M.direction(from, to)
	local dx, dy = to.x - from.x, to.y - from.y
	local ns = dy < -8 and "north" or (dy > 8 and "south" or "")
	local ew = dx < -8 and "west" or (dx > 8 and "east" or "")
	if ns ~= "" and ew ~= "" then
		return ns .. "-" .. ew
	end
	return ns ~= "" and ns or (ew ~= "" and ew or "close by")
end

function M.meadowWords(s)
	local q, home = M.meadowPos(s.herd or 1, s.meadow or 1), M.wynPos()
	local way = (q and home) and M.direction(home, q)
	local dir = not way and "on the Downs" or (way == "close by" and "close to Highrest" or (way .. " of Highrest"))
	return string.format("the %s Fell Ponies, grazing %s (%s, marked on your map)", M.HERD_WORDS[s.herd or 1], dir,
		M.MEADOW_WORDS[s.meadow or 1])
end

function M.markMeadow(player, s)
	local q = M.meadowPos(s.herd or 1, s.meadow or 1)
	if q and player.addMapMark then
		player:addMapMark(q, MAPMARK_FLAG or 4, string.format("%s: the %s Fell Ponies", D.QUEST, M.HERD_WORDS[s.herd or 1]))
	end
end

-- The quest log line (Journal, "Riding")
function M.journalLines(player)
	local s = M.saddle(player)
	local out = {}
	if s.stage == "halter" then
		table.insert(out, D.QUEST .. ": ask Ropemaker Iwan on the Ropewalk for a halter (a coil of rope and " .. D.HALTER_GOLD .. " gold).")
	elseif s.stage == "herd" then
		table.insert(out, string.format("%s: gentle one of %s. Offer it oat cake, standing by it, three times about a minute apart: %d of %d. No fighting near the herd, no monster near you.",
			D.QUEST, M.meadowWords(s), s.offers or 0, D.OFFERINGS))
	elseif s.stage == "lead" then
		table.insert(out, D.QUEST .. ": lead your haltered pony home to Stablehand Wyn in Highrest, by the roads. Deal with any monster that spooks it.")
	elseif s.stage == "done" then
		table.insert(out, D.QUEST .. ": completed. You are a " .. D.TITLE .. ".")
	elseif M.ridingOpen() then
		table.insert(out, D.QUEST .. ": Stablehand Wyn, in Highrest's stable yard, will teach you to gentle a Highland pony.")
	end
	for _, line in ipairs(M.wildJournalLines(player)) do -- (HL15: the other beasts, once started)
		table.insert(out, line)
	end
	local owned = 0
	for _ in pairs(M.accountMounts(player:getAccountId())) do
		owned = owned + 1
	end
	if owned > 0 then
		table.insert(out, string.format("Your stable (every character of your account): %d of %d Floor 2 mounts. Press your mount key out of doors to ride.", owned, #D.MOUNTS))
	end
	return out
end

-- Hostile monsters within r tiles of pos (on its level)
function M.hostileNear(pos, r)
	for _, c in ipairs(Game.getSpectators(pos, false, false, r, r, r, r)) do
		if c:isMonster() and not c:getMaster() and c:getType() and c:getType():isHostile() then
			return c
		end
	end
	return nil
end

-- The herd bolts on the player gentling it: its progress is kept, it settles at its other meadow
function M.bolt(player, why)
	local s = M.saddle(player)
	if s.stage ~= "herd" then
		return false
	end
	s.meadow = 3 - (s.meadow or 1)
	M.setSaddle(player, s)
	M.markMeadow(player, s)
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, (why or "The herd bolts!") .. string.format(
		" Your %d offering%s still count%s: they will settle at %s.", s.offers or 0, (s.offers or 0) == 1 and "" or "s",
		(s.offers or 0) == 1 and "s" or "", M.MEADOW_WORDS[s.meadow]))
	return true
end

-- A blow struck at pos (by or on a player): every player gentling a herd grazing near there sees it bolt
function M.noteHitAt(pos)
	for _, p in ipairs(Game.getPlayers()) do
		local s = M.gentling[p:getId()] and M.saddle(p)
		if s and s.stage == "herd" then
			local q = M.meadowPos(s.herd, s.meadow)
			if q and q.z == pos.z and math.max(math.abs(q.x - pos.x), math.abs(q.y - pos.y)) <= D.NEAR_HIT + 4 then
				M.bolt(p, "A blow struck close by: the ponies bolt!")
			end
		end
	end
end

-- A Fell Pony of `herd` was hurt (floor2_herds.lua's bolt): the players gentling that herd near there lose it for now
function M.onPonyBolt(herd, pos)
	for _, p in ipairs(Game.getPlayers()) do
		local s = M.gentling[p:getId()] and M.saddle(p)
		if s and s.stage == "herd" and s.herd == herd and M.meadowOf(herd, pos) == s.meadow then
			M.bolt(p, "One of the ponies is hurt, and the whole herd bolts!")
		end
	end
end

local REFUSE = {
	riding = "Get off your mount first: you'd frighten it.",
	far = "Get closer and hold the oat cake out, right by it.",
	bolting = "The ponies are running. Let them settle.",
	fight = "The pony is still wide-eyed from the fighting. Wait for things to quieten.",
	prowler = "Something is prowling close by: the pony won't come near you. Deal with it, then try again.",
}

-- An oat cake offered to a creature. Returns a word for the tests: what happened.
function M.offer(player, item, target)
	local r = M.offerInner(player, item, target)
	if M.debug then
		logger.info("[LOADTEST] rv hl10offer {} result={}", player:getName(), r)
	end
	return r
end

function M.offerInner(player, item, target)
	local herd = target and target:isMonster() and M.herdOfName(target:getName())
	if not herd then
		return "nothing"
	end
	local s = M.saddle(player)
	if s.stage ~= "herd" then
		player:sendTextMessage(MESSAGE_STATUS, s.stage == "done" and "The pony nibbles the cake and wanders back to its herd. Yours is in the stable."
			or "The pony sniffs the cake and shies away. Stablehand Wyn in Highrest can teach you how to gentle one.")
		return "noquest"
	end
	if player:getItemCount(D.HALTER) < 1 then
		player:sendTextMessage(MESSAGE_STATUS, "You have no halter to put on it. Ropemaker Iwan lays them.")
		return "nohalter"
	end
	if herd ~= s.herd then
		player:sendTextMessage(MESSAGE_STATUS, string.format("These aren't the ponies Wyn named this week: look for %s.", M.meadowWords(s)))
		return "wrongherd"
	end
	local tpos = target:getPosition()
	if M.meadowOf(herd, tpos) ~= s.meadow then
		player:sendTextMessage(MESSAGE_STATUS, string.format("These ponies are still skittish since they bolted. They will settle at %s.", M.MEADOW_WORDS[s.meadow or 1]))
		return "wrongmeadow"
	end
	local ppos = player:getPosition()
	local now = os.time()
	local res = M.offerResult(s, {
		riding = M.isRiding(player),
		lockLeft = M.lockLeft(M.lastBlow[player:getId()], M.nowMs()),
		hostileNear = M.hostileNear(ppos, D.CALM_RADIUS) ~= nil,
		dist = ppos.z == tpos.z and math.max(math.abs(ppos.x - tpos.x), math.abs(ppos.y - tpos.y)) or 99,
		bolting = SpireHerds and SpireHerds.bolting and SpireHerds.bolting[target:getId()] or false,
	}, now)
	if REFUSE[res] then
		player:sendTextMessage(MESSAGE_STATUS, REFUSE[res])
		return res
	end
	if res == "rush" then
		M.bolt(player, "You rushed it. The pony throws up its head and the whole herd bolts!")
		if SpireHerds and SpireHerds.bolt then -- (after the bolt above, so the herd's own alarm does not count it twice)
			for _, c in ipairs(Game.getSpectators(tpos, false, false, 7, 7, 7, 7)) do
				if c:isMonster() and c:getName() == target:getName() then
					pcall(SpireHerds.bolt, c)
				end
			end
		end
		return "rush"
	end
	item:remove(1)
	s.offers = (s.offers or 0) + 1
	s.last = now
	if res == "done" then
		s.stage = "lead"
		M.setSaddle(player, s)
		M.startLead(player, target)
		return "done"
	end
	M.setSaddle(player, s)
	tpos:sendMagicEffect(CONST_ME_HEARTS or CONST_ME_MAGIC_GREEN)
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format(
		"The pony stretches its neck and takes the cake from your hand (%d of %d). Stand by it; offer the next in about a minute.",
		s.offers, D.OFFERINGS))
	return "ok"
end

-- ---------------------------------------------------------------- leading it home
M.LED_NAME = "Haltered Fell Pony"

function M.startLead(player, herdPony)
	local s = M.saddle(player)
	local m = M.ponyOfHerd(s.herd)
	local pos = herdPony and herdPony:getPosition() or player:getPosition()
	if herdPony then
		herdPony:remove() -- it leaves the herd (the herd's spawn brings another in time)
	end
	local pony = Game.createMonster(M.LED_NAME, pos, false, true)
	if not pony then
		pony = Game.createMonster(M.LED_NAME, player:getPosition(), true, true)
	end
	if not pony then
		player:sendTextMessage(MESSAGE_STATUS, "The pony won't come out of the herd here. Try again in the open.")
		s.stage, s.offers = "herd", D.OFFERINGS - 1
		M.setSaddle(player, s)
		return nil
	end
	if m then
		pony:setOutfit({ lookType = m.look })
		if pony.setName then
			pony:setName(m.name, "a haltered " .. m.name:lower())
		end
	end
	pony:setMaster(player)
	M.led[player:getId()] = pony:getId()
	M.ledBy[pony:getId()] = player:getId()
	M.walkLed(player:getId(), pony:getId())
	pos:sendMagicEffect(CONST_ME_HEARTS or CONST_ME_MAGIC_GREEN)
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "The pony lowers its head and lets you slip the halter on. Lead it home to Stablehand Wyn in Highrest, by the roads: any monster near it will spook it to a stop.")
	return pony
end

-- On the halter it walks in your footsteps, a step at a time, and stands while spooked. (A monster's own path-finding
-- will not take it into town streets, so it steps onto the tiles you walked over instead.)
M.LED_STEP_MS = 400
M.trail = M.trail or {}
function M.walkLed(pid, ponyId)
	local player, pony = Player(pid), Monster(ponyId)
	if not player or not pony or M.led[pid] ~= ponyId then
		M.trail[pid] = nil
		return
	end
	local pp, cp = player:getPosition(), pony:getPosition()
	local trail = M.trail[pid] or {}
	M.trail[pid] = trail
	local last = trail[#trail]
	if not last or last.x ~= pp.x or last.y ~= pp.y or last.z ~= pp.z then
		table.insert(trail, Position(pp.x, pp.y, pp.z))
		if #trail > D.LEAD_LOST * 2 then
			table.remove(trail, 1)
		end
	end
	if not M.spooked[pid] and pp.z == cp.z and math.max(math.abs(pp.x - cp.x), math.abs(pp.y - cp.y)) > 1 then
		-- the oldest footstep it is not already standing on and the player is not standing on
		while #trail > 0 and (trail[1].z ~= cp.z or (trail[1].x == cp.x and trail[1].y == cp.y)
			or math.max(math.abs(trail[1].x - cp.x), math.abs(trail[1].y - cp.y)) > 1) do
			if math.max(math.abs(trail[1].x - cp.x), math.abs(trail[1].y - cp.y)) > 1 and #trail > 1 then
				break -- (a step it cannot reach in one: take it anyway below, the trail is the way)
			end
			table.remove(trail, 1)
		end
		local nextStep = trail[1]
		if nextStep and not (nextStep.x == pp.x and nextStep.y == pp.y) then
			local t = Tile(nextStep)
			if t and not t:getTopCreature() then
				pony:teleportTo(nextStep, true)
				table.remove(trail, 1)
			end
		end
	end
	addEvent(M.walkLed, M.LED_STEP_MS, pid, ponyId)
end

function M.ledPony(player)
	local id = M.led[player:getId()]
	local c = id and Monster(id)
	return c
end

-- The led pony goes back to its meadow (you went too far ahead, changed level, or left); one more offering there
-- brings it back. Progress is never lost.
function M.loseLead(player, why)
	local pony = M.ledPony(player)
	if pony then
		M.ledBy[pony:getId()] = nil
		pony:getPosition():sendMagicEffect(CONST_ME_POFF)
		pony:remove()
	end
	M.led[player:getId()] = nil
	M.spooked[player:getId()] = nil
	local s = M.saddle(player)
	if s.stage == "lead" then
		s.stage, s.offers, s.last = "herd", D.OFFERINGS - 1, 0
		M.setSaddle(player, s)
		M.markMeadow(player, s)
		if why then
			player:sendTextMessage(MESSAGE_EVENT_ADVANCE, why .. " It knows you now: one more oat cake at its meadow brings it back.")
		end
	end
end

-- Once a second while leading: follow, stop when spooked, notice home
function M.leadBeat(player)
	local pony = M.ledPony(player)
	local s = M.saddle(player)
	if s.stage ~= "lead" then
		return
	end
	if not pony then
		M.loseLead(player, "Your pony has slipped its halter and trotted back to its meadow.")
		return
	end
	local pp, cp = player:getPosition(), pony:getPosition()
	if pp.z ~= cp.z or math.max(math.abs(pp.x - cp.x), math.abs(pp.y - cp.y)) > D.LEAD_LOST then
		M.loseLead(player, "You went too far ahead: your pony has slipped its halter and trotted back to its meadow.")
		return
	end
	local pid = player:getId()
	local prowler = M.hostileNear(cp, D.LEAD_SPOOK)
	if prowler and not M.spooked[pid] then
		M.spooked[pid] = true
		pony:changeSpeed(-pony:getSpeed() + 1) -- it stops dead and waits (it never runs through a pack)
		player:sendTextMessage(MESSAGE_STATUS, string.format("Your pony stops dead, ears flat: deal with the %s first.", prowler:getName():lower()))
	elseif not prowler and M.spooked[pid] then
		M.spooked[pid] = nil
		pony:changeSpeed(pony:getBaseSpeed() - pony:getSpeed())
		player:sendTextMessage(MESSAGE_STATUS, "Your pony shakes its mane and walks on.")
	end

	local home = M.wynPos()
	if home and home.z == cp.z and math.max(math.abs(home.x - cp.x), math.abs(home.y - cp.y)) <= D.DELIVER_RADIUS
		and not M.homeSaid[pid] then
		M.homeSaid[pid] = true
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Home! Ask Stablehand Wyn to {saddle} it.")
	end
end

function M.ponyHome(player)
	local pony, home = M.ledPony(player), M.wynPos()
	if not pony or not home then
		return false
	end
	local cp = pony:getPosition()
	return home.z == cp.z and math.max(math.abs(home.x - cp.x), math.abs(home.y - cp.y)) <= D.DELIVER_RADIUS
end

-- The saddle (design 5.5): the reward once per account, the story for every character
function M.finish(player)
	local s = M.saddle(player)
	local m = M.ponyOfHerd(s.herd or 1)
	local pony = M.ledPony(player)
	if pony then
		M.ledBy[pony:getId()] = nil
		pony:remove()
	end
	M.led[player:getId()], M.spooked[player:getId()], M.homeSaid[player:getId()] = nil, nil, nil
	s.stage = "done"
	s.doneAt = os.time()
	M.setSaddle(player, s)
	local acc = player:getAccountId()
	if M.paid(acc) then
		return "story"
	end
	gstore():set("paid-" .. acc, os.time())
	M.grant(player, m.id)
	if SpireTeasers and SpireTeasers.giveTitle then
		SpireTeasers.giveTitle(player, D.TITLE)
	else
		player:kv():scoped("spirebound-titles"):set(D.TITLE, os.time())
	end
	if SpireChronicle and SpireChronicle.add then
		pcall(SpireChronicle.add, player, "quest", 1)
	end
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format(
		"%s: you have a %s, in the stable of every character on your account. Pick it in your outfit window, then out of doors your mount key rides it.", D.QUEST, m.name))
	return "paid"
end

-- ---------------------------------------------------------------- the stable keepers
M.WYN = "Stablehand Wyn"
M.IWAN = "Ropemaker Iwan"
M.ODELL = "Stablemaster Odell"

M.TEXT = {
	wynGreet = "Hello, |PLAYERNAME|! The yard's open: hay in the racks and the doors up. Ask me about the {first saddle}, or the {board}.",
	wynJob = "I keep Highrest's stable, and it's open at last. I teach climbers to gentle the Fell Ponies, and I keep the board of every beast on this floor that will take a saddle.",
	wynShut = "Shut, for now. No beast on the Highlands has been gentled to the saddle yet. When one is, this yard opens first, and I'll be here with the brushes.",
	wynOpen = "Open! The doors are up and the stalls are full of hay. Mounts are Highland beasts gentled to the saddle: one speed for all of them, a little quicker than walking, and never in a fight. Ask me about the {first saddle}, or the {board} of every mount on this floor.",
	offer = "The Fell Ponies on the Downs will take a rider, if you're patient. No killing and no luck in it: walk up calm, hold out an oat cake, stand by it, three times about a minute apart. Hurt one, or fight near the herd, and they bolt: you find them again at their other meadow, and what you'd done still counts. Will you try? Say {yes}.",
	start = "Good. First a halter: Ropemaker Iwan on the Ropewalk lays them. Take him a coil of rope and a few coins. Here are three oat cakes for the ponies. Come back if you run short.",
	halterWait = "Iwan on the Ropewalk, for the halter. A coil of rope and %d gold.",
	herd = "This week it's %s. Oat cake, a calm hand, three times about a minute apart: %d of %d so far.",
	lead = "Bring it here, to the yard. By the roads, mind: monsters spook a haltered pony to a stop.",
	saddle = "Hold still, now. There. Saddled, and the stall's yours. Ride out, climber: the yard's open to you.",
	story = "Saddled. You've a pony in the stable already, on every one of your names: this one goes to the herders' string, and it'll remember you.",
	done = "You've ridden out already. Ask me about the {board} if you want to know what else on this floor will take a saddle.",
	cakes = "Here: oat cakes. You'll want three.",
	notOpen = "Not yet. The stair to this floor has to be won first.",
	noMeadows = "The Fell Ponies haven't come down onto the Downs yet. Give them a few days, and ask me again.",
	iwanAsk = "A halter for Wyn's ponies? A coil of rope and %d gold, and I'll lay you one now. Say {yes}.",
	iwanNoRope = "I need a coil of rope to lay it from, and %d gold. I sell rope: ask for a {trade}.",
	iwanNoGold = "That's %d gold for the laying, climber.",
	iwanDone = "There: a good rope halter, laid tight. Mind the ponies don't see it until the third cake.",
	iwanNot = "A halter? What for? Wyn in the stable yard is the one who knows about beasts.",
	odellGreet = "|PLAYERNAME|! Mind the hay: there's beasts in it now. Odell's Stable is open. Ask me about the {stable}, the {mounts}, or an {errand}.",
	odellOpen = "My stalls are open! Up on Floor 2 the Highland beasts take a saddle now. You don't get one down here: you tame one up there, on the Downs, and Stablehand Wyn in Highrest will show you how. Then I'll stable it and show it off for you here, and every climber in Hearthgate can see where you've been.",
	odellMounts = "Mounts: Highland beasts, gentled on Floor 2. A Fell Pony first, from Stablehand Wyn in Highrest; rarer beasts for those who hunt and explore up there. Every one carries you the same, a little quicker than walking, and never in a fight. Climb, climber. The tower's the way to the saddle.",
	broadcast = "The Axe-Lord has fallen, and the stair to the Highlands stands open... and on the Highlands, they say, a beast has let a rider up. The stables of Highrest and Hearthgate open their doors.",
	shutDoor = "Shut. The stalls stand empty until the first Highland beast is gentled to the saddle.",
	sign = "Highrest Stable. Open: ask Stablehand Wyn about the first saddle.",
	odellSign = "Odell's Stable. Open: Highland beasts stabled and shown.",
	odellSignShut = "Odell's Stable. Stalls kept ready.",
	signShut = "Highrest Stable. Shut for now: the stalls stand empty.",
}

-- Wyn's board: every Floor 2 mount, what you have, a hint for what you don't
function M.boardLines(player)
	local out, have = {}, M.accountMounts(player:getAccountId())
	for _, m in ipairs(D.MOUNTS) do
		if have["m" .. m.id] then
			table.insert(out, m.name .. ": in your stable.")
		else
			table.insert(out, m.name .. ": " .. m.hint)
		end
	end
	return out
end

function M.wynTalk(npc, handler, player, msg)
	local lower = msg:lower()
	local pid = player:getId()
	local open = M.ridingOpen()
	local s = M.saddle(player)
	local function say(t)
		handler:say(t, npc, player)
	end
	if not open then
		if MsgContains(lower, "stable") or MsgContains(lower, "mount") or MsgContains(lower, "mounts") or MsgContains(lower, "ride")
			or MsgContains(lower, "riding") or MsgContains(lower, "horse") or MsgContains(lower, "saddle") or MsgContains(lower, "pony") then
			say(M.TEXT.wynShut)
			return true
		end
		return false
	end
	if M.offered[pid] == "wyn" and (lower == "yes" or lower:find("^yes")) then
		M.offered[pid] = nil
		if s.stage then
			say(M.TEXT.done)
			return true
		end
		M.setSaddle(player, { stage = "halter", started = os.time() })
		player:addItem(D.OAT_CAKE, D.OFFERINGS)
		say(M.TEXT.start)
		return true
	end
	if MsgContains(lower, "job") then
		say(M.TEXT.wynJob)
		return true
	end
	if MsgContains(lower, "board") then
		local lines = M.boardLines(player)
		say("The board, then. " .. table.concat(lines, " "))
		return true
	end
	if lower:find("saddle", 1, true) or MsgContains(lower, "quest") or MsgContains(lower, "report") or MsgContains(lower, "pony")
		or MsgContains(lower, "ponies") or MsgContains(lower, "cake") or MsgContains(lower, "cakes") then
		if s.stage == "lead" then
			if M.ponyHome(player) then
				local r = M.finish(player)
				say(r == "paid" and M.TEXT.saddle or M.TEXT.story)
			else
				say(M.TEXT.lead)
			end
		elseif s.stage == "herd" then
			-- exploit review 2026-12-23: three top-ups in the quest for lost cakes, not a free supply (Wyn sells cakes only to
			-- those who finished the quest)
			local short = D.OFFERINGS - (s.offers or 0) - player:getItemCount(D.OAT_CAKE)
			if short > 0 and (s.topUps or 0) < M.CAKE_TOPUPS then
				player:addItem(D.OAT_CAKE, short)
				s.topUps = (s.topUps or 0) + 1
				M.setSaddle(player, s)
				say(M.TEXT.cakes)
			elseif short > 0 then
				say("That's all the cakes I can spare you. Use the ones you have well.")
			end
			M.markMeadow(player, s)
			say(string.format(M.TEXT.herd, M.meadowWords(s), s.offers or 0, D.OFFERINGS))
		elseif s.stage == "halter" then
			say(string.format(M.TEXT.halterWait, D.HALTER_GOLD))
		elseif s.stage == "done" then
			say(M.TEXT.done)
		elseif not M.meadowPos(1, 1) then
			say(M.TEXT.noMeadows) -- (a map without the ponies' meadows yet: nobody starts a quest they cannot finish)
		else
			M.offered[pid] = "wyn"
			say(M.TEXT.offer)
		end
		return true
	end
	if MsgContains(lower, "stable") or MsgContains(lower, "mount") or MsgContains(lower, "mounts") or MsgContains(lower, "ride")
		or MsgContains(lower, "riding") or MsgContains(lower, "horse") then
		say(M.TEXT.wynOpen)
		return true
	end
	return false
end

function M.iwanTalk(npc, handler, player, msg)
	local lower = msg:lower()
	local pid = player:getId()
	local s = M.saddle(player)
	if M.offered[pid] == "iwan" and (lower == "yes" or lower:find("^yes")) then
		M.offered[pid] = nil
		if s.stage ~= "halter" then
			handler:say(M.TEXT.iwanNot, npc, player)
			return true
		end
		if player:getItemCount(D.ROPE) < D.HALTER_ROPE then
			handler:say(string.format(M.TEXT.iwanNoRope, D.HALTER_GOLD), npc, player)
			return true
		end
		if not player:removeMoneyBank(D.HALTER_GOLD) then
			handler:say(string.format(M.TEXT.iwanNoGold, D.HALTER_GOLD), npc, player)
			return true
		end
		player:removeItem(D.ROPE, D.HALTER_ROPE)
		player:addItem(D.HALTER, 1)
		s.stage, s.herd, s.meadow, s.offers = "herd", M.weekHerd(os.time()), 1, 0
		M.setSaddle(player, s)
		M.markMeadow(player, s)
		handler:say(M.TEXT.iwanDone, npc, player)
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format("%s: gentle one of %s.", D.QUEST, M.meadowWords(s)))
		return true
	end
	if MsgContains(lower, "halter") then
		if s.stage ~= "halter" then
			handler:say(s.stage and "One halter's all you need, climber. Look after it." or M.TEXT.iwanNot, npc, player)
			return true
		end
		M.offered[pid] = "iwan"
		handler:say(string.format(M.TEXT.iwanAsk, D.HALTER_GOLD), npc, player)
		return true
	end
	return false
end

-- Talk entry for Highrest's stable people (called before their usual talk). Returns true when handled.
function M.talk(npc, handler, player, msg, npcName)
	if msg:sub(1, 1) == "!" then
		return false
	end
	if npcName == M.WYN then
		return M.wynTalk(npc, handler, player, msg)
	elseif npcName == M.IWAN then
		return M.iwanTalk(npc, handler, player, msg)
	end
	return false
end

-- Odell's lines once the stable is open (lib/spirebound/teasers.lua asks); nil = his old lines
function M.odellLine(lower)
	if not M.ridingOpen() then
		return nil
	end
	if MsgContains(lower, "mounts") or MsgContains(lower, "mount") or MsgContains(lower, "ride") or MsgContains(lower, "riding") then
		return M.TEXT.odellMounts
	end
	if MsgContains(lower, "stable") or MsgContains(lower, "floor") or MsgContains(lower, "tower") or MsgContains(lower, "news")
		or MsgContains(lower, "highlands") then
		return M.TEXT.odellOpen
	end
	return nil
end

-- Wyn sells oat cake only to riders (design 5: "Wyn starts selling oat cake")
function M.mayBuy(player, itemId)
	if itemId ~= D.OAT_CAKE then
		return true
	end
	return M.saddle(player).stage == "done" or M.paid(player:getAccountId())
end

-- ---------------------------------------------------------------- the Crowned Calf (design 6)
function M.onBossKill(name, credit, roll)
	if name ~= "Crowned Aurochs" then
		return nil
	end
	local calf = M.byKey("crowned_calf")
	local waits, accOf = {}, {}
	for _, n in ipairs(credit or {}) do
		local p = Player(n)
		if p and not M.accountHas(p:getAccountId(), calf.id) then
			waits[n] = gstore():get("calf-" .. p:getAccountId()) or 0
			accOf[n] = p:getAccountId()
		end
	end
	if next(waits) == nil then
		return nil
	end
	local winner = M.calfWinner(waits, roll or math.random())
	for n, acc in pairs(accOf) do
		gstore():set("calf-" .. acc, n == winner and 0 or (waits[n] + 1))
	end
	if winner then
		local p = Player(winner)
		M.grant(p, calf.id)
		p:sendTextMessage(MESSAGE_EVENT_ADVANCE, "A Crowned Calf noses out of the hall after you, and will not be sent back. It is in your stable now, on every character of your account.")
		if Game.broadcastMessage then
			Game.broadcastMessage(winner .. " leads a Crowned Calf out of the Crowned Aurochs' hall.", MESSAGE_EVENT_ADVANCE)
		end
	end
	return winner
end

-- ---------------------------------------------------------------- HL15: the other Floor 2 beasts (design 6)
-- The Horned Grazer Yearling (salt, at the edge of the Grazing Downs, once the grown grazers near you are dealt with),
-- the Hornwater Steer (bunches of reed, at the herds' drinking bank at dusk) and the Chime Hart (salt, at the last
-- blazed fir, only for someone who has rung the bone chime). Each is gentled with calm offerings, standing by it, no
-- monster near you, not straight after a fight; the last offering puts the mount in the account's stable (once per
-- account; the story plays again on another character). Numbers: tools/gen_mounts.py WILD. Placing the beasts and the
-- gathering: scripts/spirebound/mounts.lua.
M.GKV = "spirebound-gentle"     -- player kv: <mount key> = { offers, last, done }
M.wild = M.wild or {}           -- creature id -> mount key (the beasts standing in the world now)
M.hartFor = M.hartFor or {}     -- Chime Hart creature id -> the player id it came out for
M.gathered = M.gathered or {}   -- player id -> last gathering time

function M.wildKeyOf(name)
	for key, w in pairs(D.WILD) do
		if w.beast == name then
			return key
		end
	end
end

-- Pure: what an offering to a wild beast does: "ok" | "done" | "rush" | a refusal key (as offerResult, without the herd)
function M.gentleResult(w, s, c, now)
	if c.riding then
		return "riding"
	end
	if c.dist > D.OFFER_REACH then
		return "far"
	end
	if c.lockLeft > 0 then
		return "fight"
	end
	if c.hostileNear then
		return "prowler"
	end
	if (s.offers or 0) > 0 and now - (s.last or 0) < w.rush then
		return "rush"
	end
	if (s.offers or 0) + 1 >= w.offers then
		return "done"
	end
	return "ok"
end

function M.gentleState(player, key)
	return player:kv():scoped(M.GKV):get(key) or {}
end

function M.setGentleState(player, key, s)
	player:kv():scoped(M.GKV):set(key, s)
end

local WILD_WORDS = {
	grazer_yearling = { it = "the yearling", item = "salt", took = "The yearling licks the salt from your palm" },
	hornwater_steer = { it = "the steer", item = "reed", took = "The steer pulls the reeds out of your hand and chews, watching you" },
	chime_hart = { it = "the hart", item = "salt", took = "The hart lowers its head and takes the salt. Its antlers hum, very faintly" },
}

local WILD_REFUSE = {
	riding = "Get off your mount first: you'd frighten it.",
	far = "Get closer and hold it out, right by %s.",
	fight = "%s is still wide-eyed from the fighting. Wait for things to quieten.",
	prowler = "Something is prowling close by: %s won't come near you. Deal with it, then try again.",
	rush = "Too soon: %s steps back from your hand. Slower. Stand by it a while first.",
}

local function cap(s)
	return (s:gsub("^%l", string.upper))
end

-- Something held out (salt, a bunch of reed) to a creature. Returns a word for the tests: what happened.
function M.gentle(player, item, target)
	local key = target and target:isMonster() and M.wildKeyOf(target:getName())
	if not key then
		return "nothing"
	end
	local w, words = D.WILD[key], WILD_WORDS[key]
	local r = M.gentleInner(player, item, target, key, w, words)
	if M.debug then
		logger.info("[LOADTEST] rv hl15offer {} beast={} result={}", player:getName(), key, r)
	end
	return r
end

function M.gentleInner(player, item, target, key, w, words)
	if item:getId() ~= w.item then
		player:sendTextMessage(MESSAGE_STATUS, string.format("%s sniffs at it and turns away. It wants %s.", cap(words.it), words.item))
		return "wrongitem"
	end
	if key == "chime_hart" then
		if not (SpireSecrets and SpireSecrets.hasFound(player, "f2s6")) then
			player:sendTextMessage(MESSAGE_STATUS, "The hart looks straight through you, as if you had never made a sound.")
			return "unheard"
		end
		if M.hartFor[target:getId()] ~= player:getId() then
			player:sendTextMessage(MESSAGE_STATUS, "The hart is not waiting for you.")
			return "notyours"
		end
	end
	local s = M.gentleState(player, key)
	local ppos, tpos = player:getPosition(), target:getPosition()
	local now = os.time()
	local res = M.gentleResult(w, s, {
		riding = M.isRiding(player),
		lockLeft = M.lockLeft(M.lastBlow[player:getId()], M.nowMs()),
		hostileNear = M.hostileNear(ppos, D.CALM_RADIUS) ~= nil,
		dist = ppos.z == tpos.z and math.max(math.abs(ppos.x - tpos.x), math.abs(ppos.y - tpos.y)) or 99,
	}, now)
	if WILD_REFUSE[res] then
		local text = cap(string.format(WILD_REFUSE[res], words.it))
		player:sendTextMessage(MESSAGE_STATUS, text)
		return res
	end
	item:remove(1)
	s.offers = (s.offers or 0) + 1
	s.last = now
	if res == "done" then
		s.offers, s.done = 0, now
		M.setGentleState(player, key, s)
		return M.gentled(player, key, target)
	end
	M.setGentleState(player, key, s)
	tpos:sendMagicEffect(CONST_ME_HEARTS or CONST_ME_MAGIC_GREEN)
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format("%s (%d of %d). Stand by it; offer the next in a little while.",
		words.took, s.offers, w.offers))
	return "ok"
end

local GENTLED = {
	grazer_yearling = "The yearling butts its stubby horns gently against your hand and follows you. Wyn's herders take it down to the stable: a %s, in the stable of every character on your account.",
	hornwater_steer = "The steer shakes the lake water off its horns and walks after you as if it had always meant to. The herders lead it up to the stable: a %s, in the stable of every character on your account.",
	chime_hart = "The hart steps close, and the chime's long note sounds once more, from nowhere. It is yours: a %s, in the stable of every character on your account.",
}
M.GENTLED_STORY = "%s comes with you a little way, then turns back to the wild. You've one in the stable already, on every one of your names."

-- The last offering: the mount for the account (once), the beast leaves the world
function M.gentled(player, key, target)
	local m = M.byKey(key)
	local pos = target:getPosition()
	M.wild[target:getId()], M.hartFor[target:getId()] = nil, nil
	if key == "grazer_yearling" then
		M.yearlingBack = os.time() + D.YEARLING_BACK
	elseif key == "hornwater_steer" then
		M.steerGentled = true -- (no other steer comes down this evening)
	end
	target:remove()
	pos:sendMagicEffect(CONST_ME_HEARTS or CONST_ME_MAGIC_GREEN)
	if M.accountHas(player:getAccountId(), m.id) then
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format(M.GENTLED_STORY, cap(WILD_WORDS[key].it)))
		return "story"
	end
	M.grant(player, m.id)
	if SpireChronicle and SpireChronicle.add then
		pcall(SpireChronicle.add, player, "quest", 1)
	end
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format(GENTLED[key], m.name) ..
		" Pick it in your outfit window, then out of doors your mount key rides it.")
	return "paid"
end

-- Pure: may this character gather again (salt, a bunch of reed)? "ok" | "wait" (just did) | "day" (the day's share is
-- taken: a bunch of reed sells, so gathering must never be a farm). g = { day, salt, reed } of this character.
function M.mayGather(last, now, g, kind)
	if last ~= nil and now - last < D.GATHER_WAIT then
		return "wait"
	end
	if g and g.day == math.floor(now / 86400) and (g[kind] or 0) >= D.GATHER_DAY[kind] then
		return "day"
	end
	return "ok"
end

function M.gather(player, kind)
	local pid, now = player:getId(), os.time()
	local store = player:kv():scoped(M.GKV)
	local g = store:get("gather") or {}
	local may = M.mayGather(M.gathered[pid], now, g, kind)
	if may == "wait" then
		player:sendTextMessage(MESSAGE_STATUS, kind == "salt" and "You've just chipped some off. Give it a moment."
			or "You've just cut a bunch. Give it a moment.")
		return "wait"
	elseif may == "day" then
		player:sendTextMessage(MESSAGE_STATUS, kind == "salt" and "The crust is chipped bare where you can reach. It will be white again tomorrow."
			or "You've cut the good reed along here. It will stand thick again tomorrow.")
		return "day"
	end
	M.gathered[pid] = now
	local day = math.floor(now / 86400)
	if g.day ~= day then
		g = { day = day }
	end
	g[kind] = (g[kind] or 0) + 1
	store:set("gather", g)
	if kind == "salt" then
		player:addItem(D.SALT, 1)
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "You chip a lump of salt from the white crust on the stone.")
	else
		player:addItem(D.REED, 1)
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "You cut a bunch of reed at the water's edge.")
	end
	if M.debug then
		logger.info("[LOADTEST] rv hl15gather {} kind={}", player:getName(), kind)
	end
	return "ok"
end

-- The Chime Hart comes out at the last blazed fir for someone who has rung the bone chime (scripts/spirebound/
-- floor2_secrets.lua calls this when a player has waited there). Returns the hart, or nil.
function M.hartWait(player, firPos)
	if not (SpireSecrets and SpireSecrets.hasFound(player, "f2s6")) then
		return nil
	end
	local m = M.byKey("chime_hart")
	if M.accountHas(player:getAccountId(), m.id) and M.gentleState(player, "chime_hart").done then
		return nil -- (yours already, and this character has gentled one: it does not come again)
	end
	for id, pid in pairs(M.hartFor) do
		if pid == player:getId() and Monster(id) then
			return Monster(id)
		end
	end
	local hart = Game.createMonster(D.WILD.chime_hart.beast, firPos, true, false) -- (beside you, never on your tile)
	if not hart then
		return nil
	end
	M.wild[hart:getId()], M.hartFor[hart:getId()] = "chime_hart", player:getId()
	hart:getPosition():sendMagicEffect(CONST_ME_SOUND_WHITE or CONST_ME_MAGIC_BLUE)
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Somewhere far off the chime's long note sounds again, and a pale hart steps out from between the firs. It stands, and waits, and watches you.")
	local hid = hart:getId()
	addEvent(function()
		local h = Monster(hid)
		if h then
			h:getPosition():sendMagicEffect(CONST_ME_POFF)
			h:remove()
		end
		M.wild[hid], M.hartFor[hid] = nil, nil
	end, D.HART_STAY * 1000)
	return hart
end

-- The quest log lines for the beasts a character has started on (none until the first offering: nothing to spoil)
function M.wildJournalLines(player)
	local out = {}
	for _, key in ipairs({ "grazer_yearling", "hornwater_steer", "chime_hart" }) do
		local s, w = M.gentleState(player, key), D.WILD[key]
		if (s.offers or 0) > 0 then
			table.insert(out, string.format("%s: %d of %d offerings of %s taken. Stand by it, no monster near you.",
				M.byKey(key).name, s.offers, w.offers, WILD_WORDS[key].item))
		end
	end
	return out
end
