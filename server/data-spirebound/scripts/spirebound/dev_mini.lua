-- Real-character checks for the ten-minute mini events (roadmap J9; tools/ai4_review.py --only MINI). Only when the
-- server was started with SPIRE_LOADTEST=1 (the test copies), and only for the loadbotN@localhost test accounts.
--   /mini go <slot>      to Hearth Plaza beside the temple (a town), slots two tiles apart
--   /mini snow <min>     starts the real Snowball Fight (SpireSnow.start) for <min> minutes
--   /mini end            ends it now (SpireSnow.finish: the ranking and the gold)
--   /mini lms            opens the real Quick Last Man Standing sign-ups (SpireArena.open("lms", true))
--   /mini begin          starts it now with two fighters allowed (the test copy has two players, not four)
--   /mini close <slot>   beside the Arena's centre, slots two tiles apart (the arena drops fighters anywhere)
--   /mini read [tag]     gold carried, snowball points, arena state and the last Quick winner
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

local cmd = TalkAction("/mini")
function cmd.onSay(player, words, param)
	if not isBot(player) then
		return false
	end
	local S = SpireSnow -- looked up here: the scripts load in no fixed order
	local c, a = param:match("^%s*(%a+)%s*(%S*)")
	if c == "go" then
		local t = WorldPoints["temple_hearthgate"]
		local p = free(Position(t.x + 2 * (tonumber(a) or 0), t.y + 3, t.z))
		player:teleportTo(p, true)
		out("minigo", player, { x = p.x, y = p.y, zone = SpirePvP.zoneAt(p) })
	elseif c == "snow" then
		out("minisnow", player, { started = S.start(tonumber(a) or S.MINUTES) and 1 or 0 })
	elseif c == "end" then
		S.finish()
		out("miniend", player, {})
	elseif c == "lms" then
		local keep = SpireScope.OFF.arena -- the Arena is off for the friends test: lifted for this test run's sign-ups only
		SpireScope.OFF.arena = nil
		local opened = SpireArena.open("lms", true)
		SpireScope.OFF.arena = keep
		out("minilms", player, { opened = opened and 1 or 0 })
	elseif c == "begin" then
		local keep = SpireArena.MIN_PLAYERS
		SpireArena.MIN_PLAYERS = 2
		SpireArena.begin()
		SpireArena.MIN_PLAYERS = keep
		local st = SpireArena.current
		out("minibegin", player, { phase = st and st.phase or "none", n = st and #st.order or 0 })
	elseif c == "close" then -- the arena drops fighters at random spots: two test players are put in sight of each other
		local ctr = WorldPoints["arena_center"]
		local p = free(Position(ctr.x + 2 * (tonumber(a) or 0), ctr.y, ctr.z))
		player:teleportTo(p, true)
		out("miniclose", player, { x = p.x, y = p.y, zone = SpirePvP.zoneAt(p) })
	elseif c == "read" then
		local me = S.st and S.st.players[player:getGuid()]
		local paid = S.last and S.last.paid and S.last.paid[player:getName()]
		local st = SpireArena.current
		local q = SpireArena.lastQuick or {}
		local other
		for _, c in ipairs(Game.getSpectators(player:getPosition(), false, true, 8, 8, 6, 6)) do
			if c ~= player then
				other = c
			end
		end
		local ar = other and SpirePvP.attackResult(player, other) or -1
		out("miniread", player, { tag = a ~= "" and a or "-", money = player:getMoney(), joined = me and 1 or 0,
			points = me and me.points or 0, paid = paid or 0, arena = st and st.phase or "none",
			quick = (st and st.quick) and 1 or 0, winner = q.name or "-", wgold = q.gold or 0,
			zone = SpirePvP.zoneAt(player:getPosition()), hp = player:getHealth(), target = player:getTarget() and player:getTarget():getName() or "-",
			pz = Tile(player:getPosition()):hasFlag(TILESTATE_PROTECTIONZONE) and 1 or 0,
			nopvp = Tile(player:getPosition()):hasFlag(TILESTATE_NOPVPZONE) and 1 or 0, other = other and other:getName() or "-", ar = ar,
			otherid = other and other:getId() or 0, myid = player:getId(), secure = player:hasSecureMode() and 1 or 0 })
	end
	return true
end
cmd:separator(" ")
cmd:groupType("normal")
cmd:register()
