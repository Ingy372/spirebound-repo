-- J9: ten-minute mini events between the world events (the Tower Quiz is the third, scripts/spirebound/quiz.lua).
-- A world event comes every 3 hours (SpireEvents.INTERVAL); the quiz sits halfway on weekends. These two take the
-- quarter marks: 45 minutes after a world event a Snowball Fight in the towns; 45 minutes before the next one the Quick
-- Last Man Standing in the Arena when enough fighters are online (Q59: the arena events wait for players), and another
-- Snowball Fight when there are not, or while the Arena is switched off for the friends test, so the slot is never empty. Every number here is Claude's call (Q173).
--
-- The Snowball Fight: for 10 minutes anyone standing in a town says !snowball to join, then !snowball again to throw at
-- the nearest other thrower within 6 tiles in sight (one throw every 2 seconds, 3 in 4 hit). A hit is a point; the same
-- target counts again only after 10 seconds, so two friends cannot farm each other. No damage, nothing lost. At the end
-- the three best throwers get gold (as the Tower Quiz's prize for their level: all of it, half, a quarter).
SpireSnow = SpireSnow or { st = nil, last = nil }
local S = SpireSnow
S.MINUTES = 10
S.COOLDOWN = 2
S.RANGE = 6
S.HIT = 0.75
S.SAME_TARGET = 10
S.SHARE = { 1, 0.5, 0.25 }
S.MIN_ONLINE = 2

-- Pure: the nearest thrower in range and in sight. others = { { id, name, dist, sight } }; ties go by name
function S.pickTarget(others, range)
	local best
	for _, o in ipairs(others) do
		if o.sight and o.dist <= range and (not best or o.dist < best.dist or (o.dist == best.dist and o.name < best.name)) then
			best = o
		end
	end
	return best
end

-- Pure: does this hit score? (the same thrower on the same target scores once per S.SAME_TARGET seconds)
function S.scores(lastAt, now)
	return lastAt == nil or now - lastAt >= S.SAME_TARGET
end

-- Pure: the ranking, best first, from { [id] = { name, points } }; nobody with no points places
function S.ranking(players)
	local list = {}
	for id, p in pairs(players) do
		if p.points > 0 then
			table.insert(list, { id = id, name = p.name, points = p.points })
		end
	end
	table.sort(list, function(a, b)
		if a.points ~= b.points then
			return a.points > b.points
		end
		return a.name < b.name
	end)
	return list
end

-- Pure: the gold for a place (1-3) at a level
function S.prize(level, place)
	local share = S.SHARE[place]
	if not share then
		return 0
	end
	return math.floor(math.min(2000, 50 * math.max(1, level)) * share)
end

local function inTown(player)
	return SpirePvP and SpirePvP.zoneAt(player:getPosition()) == "town"
end

function S.start(minutes)
	if S.st then
		return false
	end
	S.st = { players = {}, startedAt = os.time(), endsAt = os.time() + (minutes or S.MINUTES) * 60 }
	local token = S.st
	Game.broadcastMessage(string.format("Snowball Fight in the towns for %d minutes! Stand in any town and say !snowball to join, then !snowball to throw. The three best throwers win gold.",
		minutes or S.MINUTES), MESSAGE_EVENT_ADVANCE)
	logger.info("[Spirebound] Snowball Fight started")
	addEvent(function()
		if S.st == token then
			S.finish()
		end
	end, (minutes or S.MINUTES) * 60 * 1000)
	return true
end

function S.finish()
	local st = S.st
	if not st then
		return
	end
	S.st = nil
	local rank = S.ranking(st.players)
	local lines = {}
	S.last = { rank = rank, paid = {} }
	local paidAccount = {} -- one prize per account (exploit review 2026-12-23)
	for place = 1, math.min(3, #rank) do
		local r = rank[place]
		local p = Player(r.name)
		if p and paidAccount[p:getAccountId()] then
			p = nil
		end
		if p then
			paidAccount[p:getAccountId()] = true
		end
		local gold = p and S.prize(p:getLevel(), place) or 0
		if p and gold > 0 then
			SpireGive.gold(p, gold)
			p:getPosition():sendMagicEffect(CONST_ME_FIREWORK_YELLOW)
		end
		S.last.paid[r.name] = gold
		table.insert(lines, string.format("%s %d (%d gold)", r.name, r.points, gold))
	end
	if #lines == 0 then
		Game.broadcastMessage("The Snowball Fight is over. Nobody landed a snowball this time.", MESSAGE_EVENT_ADVANCE)
	else
		Game.broadcastMessage("The Snowball Fight is over! Best throwers: " .. table.concat(lines, ", ") .. ".", MESSAGE_EVENT_ADVANCE)
	end
	logger.info("[Spirebound] Snowball Fight over: {}", #lines > 0 and table.concat(lines, ", ") or "no hits")
end

local function sightClear(a, b)
	local ok, clear = pcall(function()
		return a:isSightClear(b, true)
	end)
	return not ok or clear
end

function S.throw(player)
	local st = S.st
	local me = st.players[player:getGuid()]
	local now = os.time()
	if now - (me.thrownAt or 0) < S.COOLDOWN then
		return
	end
	local here = player:getPosition()
	local others = {}
	for _, c in ipairs(Game.getSpectators(here, false, true, S.RANGE, S.RANGE, S.RANGE, S.RANGE)) do
		local o = c:getPlayer()
		if o and o ~= player and st.players[o:getGuid()] then
			local q = o:getPosition()
			table.insert(others, { id = o:getGuid(), name = o:getName(), creature = o,
				dist = math.max(math.abs(q.x - here.x), math.abs(q.y - here.y)), sight = q.z == here.z and sightClear(here, q) })
		end
	end
	local t = S.pickTarget(others, S.RANGE)
	if not t then
		player:sendTextMessage(MESSAGE_STATUS, "No other thrower within 6 tiles. Get closer to someone who has joined!")
		return
	end
	me.thrownAt = now
	local q = t.creature:getPosition()
	here:sendDistanceEffect(q, CONST_ANI_SNOWBALL or CONST_ANI_SMALLICE)
	if math.random() >= S.HIT then
		q:sendMagicEffect(CONST_ME_POFF)
		player:sendTextMessage(MESSAGE_STATUS, t.name .. " dodged your snowball.")
		return
	end
	q:sendMagicEffect(CONST_ME_ICEATTACK)
	me.hits = me.hits or {}
	local scored = S.scores(me.hits[t.id], now)
	-- exploit review 2026-12-23: two characters of one player (one account, or one address) score nothing off each other
	if scored and S.samePlayer(player, t.creature) then
		t.creature:sendTextMessage(MESSAGE_STATUS, player:getName() .. " got you with a snowball!")
		player:sendTextMessage(MESSAGE_STATUS, "No point for hitting your own other character.")
		return
	end
	if scored then
		me.hits[t.id] = now
		me.points = me.points + 1
	end
	t.creature:sendTextMessage(MESSAGE_STATUS, player:getName() .. " got you with a snowball!")
	player:sendTextMessage(MESSAGE_STATUS, scored and string.format("Hit %s! Points: %d.", t.name, me.points)
		or string.format("Hit %s again, but no point: pick on someone else for a moment.", t.name))
end

-- two characters of one player: the same account, or the same address (a second account on the same PC)
function S.samePlayer(a, b)
	if not a or not b or not b:isPlayer() then
		return false
	end
	if a:getAccountId() == b:getAccountId() then
		return true
	end
	local ia, ib = a:getIp(), b:getIp()
	return ia ~= nil and ia ~= 0 and ia == ib
end

local cmd = TalkAction("!snowball")
function cmd.onSay(player, words, param)
	local st = S.st
	if not st then
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "There is no Snowball Fight right now. One comes to the towns every few hours.")
		return true
	end
	if not st.players[player:getGuid()] then
		if not inTown(player) then
			player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "The Snowball Fight is in the towns: go to one and say !snowball there.")
			return true
		end
		st.players[player:getGuid()] = { name = player:getName(), points = 0 }
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "You joined the Snowball Fight! Say !snowball to throw at the nearest other thrower.")
		return true
	end
	if not inTown(player) then
		player:sendTextMessage(MESSAGE_STATUS, "Snowballs only fly in the towns.")
		return true
	end
	S.throw(player)
	return true
end
cmd:separator(" ")
cmd:groupType("normal")
cmd:register()

-- ---------------------------------------------------------------- the schedule
SpireMini = SpireMini or {}
local M = SpireMini

-- Pure: may the Quick Last Man Standing open, with these levels online (staff left out by the caller)?
function M.quickReady(levels)
	local n = 0
	for _, lv in ipairs(levels) do
		if lv >= SpireArena.QUICK.MIN_LEVEL then
			n = n + 1
		end
	end
	return n >= SpireArena.MIN_PLAYERS
end

-- Pure: what the slot runs ("snow", "lms" or nil): `late` is the slot 45 minutes before a world event
function M.pick(late, online, levels, arenaBusy)
	if online < S.MIN_ONLINE then
		return nil
	end
	if late and not arenaBusy and M.quickReady(levels) then
		return "lms"
	end
	return "snow"
end

-- Pure: does an evening arena event open within the next 10 minutes? (a Quick run then would hold the arena and the
-- evening's sign-ups, which open only on the hour, would be missed)
function M.eveningSoon(hour, minute)
	for _, h in ipairs(SpireArena.HOURS) do
		if (hour + 1) % 24 == h and minute >= 50 then
			return true
		end
	end
	return false
end

function M.run(late)
	local levels = {}
	local online, accounts = 0, {}
	for _, p in ipairs(Game.getPlayers()) do
		if p:getGroup():getAccess() == false then
			if not accounts[p:getAccountId()] then -- (players, not characters: one account's two make no crowd)
				accounts[p:getAccountId()] = true
				online = online + 1
			end
			table.insert(levels, p:getLevel())
		end
	end
	-- the arena busy, switched off for the friends test (SpireScope, Q22), or wanted on the hour: a Snowball Fight instead
	local what = M.pick(late, online, levels, SpireArena.current ~= nil or SpireScope.off("arena") or M.eveningSoon(tonumber(os.date("%H")), tonumber(os.date("%M"))))
	if what == "lms" then
		SpireArena.open("lms", true)
	elseif what == "snow" then
		S.start()
	end
	return what
end

local function loop(late)
	M.run(late)
	addEvent(loop, SpireEvents.INTERVAL / 2 * 1000, not late)
end

local startup = GlobalEvent("SpireMiniStartup")
function startup.onStartup()
	addEvent(loop, SpireEvents.INTERVAL / 4 * 1000, false) -- 45 minutes after the first world event, then every 90 minutes
	return true
end
startup:register()
