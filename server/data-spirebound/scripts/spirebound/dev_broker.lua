-- Real-character checks for Vesper's riddle sale and talk (roadmap AI3; tools/review_broker.py). Like dev_hl6.lua:
-- only when the server was started with SPIRE_LOADTEST=1 (tools/loadtest.py does that on its own test copy; the live
-- server never sets it), and only for the loadbotN@localhost test accounts. The commands only set the scene; the
-- client talks to Vesper, walks and sells through the game's own path. Each logs a "[LOADTEST] rv ..." line.
--   /ai3 prep x           the Empty Camp unsold on this test copy and unknown to this character; 2,000 gold in the
--                         bank; today's riddle not bought yet; stand beside Vesper
--   /ai3 state x          log the bank, whether the riddle is held, found and sold, and today's count
--   /ai3 camp <file>      stand beside the Empty Camp's place and write the step onto it (n/e/s/w) into the file
--   /ai3 back x           stand beside Vesper again
--   /ai3 keyoff x         the pretend bridge acts as if there were no AI key
--   /ai3 reset x          the Empty Camp unsold again (the test database is shared by every check on this copy)
-- Vesper's own lines are logged by scripts/spirebound/broker_talk.lua ("rv vespersaid", in this mode only).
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

local ID = "s9" -- the Empty Camp: a small Floor 1 secret found by stepping on its place
local LETTER = { [1] = { [0] = "w" }, [-1] = { [0] = "e" }, [0] = { [1] = "n", [-1] = "s" } }

local function beside(player, name)
	local npc = Npc(name)
	if npc then
		local p = npc:getPosition()
		player:teleportTo(Position(p.x, p.y + 1, p.z), true)
	end
	return npc ~= nil
end

local function state(player, what)
	local journal = 0 -- the riddle shows in the Journal's Secrets tab
	local _, rows = SpireJournal.secrets(player)
	for _, s in ipairs(SpireSecrets.list) do
		if s.id == ID then
			for _, r in ipairs(rows) do
				if r:find(s.hint, 1, true) then journal = 1 end
			end
		end
	end
	logger.info("[LOADTEST] rv {} {} bank={} held={} found={} sold={} today={} offers={} journal={}", what, player:getName(),
		player:getBankBalance(), SpireSecrets.holdsRiddle(player, ID) and 1 or 0, SpireSecrets.hasFound(player, ID) and 1 or 0,
		SpireSecrets.publicBy(ID) and 1 or 0, SpireBroker.boughtToday(player), #SpireBroker.offersFor(player), journal)
end

-- the test's stand-in for "no AI key": tools/review_broker.py's pretend bridge reads this row
local function keyOff(on)
	db.query("INSERT INTO `spirebound_broker_state` (`k`, `v`) VALUES ('test_keyoff', '" .. (on and 1 or 0)
		.. "') ON DUPLICATE KEY UPDATE `v` = VALUES(`v`)")
end

local ai3 = TalkAction("/ai3")
function ai3.onSay(player, words, param)
	if not isBot(player) then
		return false
	end
	local cmd, a = param:match("^%s*(%a+)%s*(%S*)")
	if cmd == "prep" then
		for _, id in ipairs({ ID, "s11" }) do -- s11, the Coward Pup: the second riddle, refused by the one-a-day rule
			SpireSecrets.unpublish(id)
			SpireSecrets.forget(player, id)
			SpireSecrets.heldRiddles(player):remove(id)
		end
		keyOff(false)
		player:kv():scoped("spirebound-broker"):remove("day")
		player:kv():scoped("spirebound-broker"):remove("count")
		player:setBankBalance(2000)
		local ok = beside(player, "Vesper")
		logger.info("[LOADTEST] rv aithreeprep {} vesper={}", player:getName(), ok and 1 or 0)
		state(player, "aithreestate")
	elseif cmd == "state" then
		state(player, "aithreestate")
	elseif cmd == "camp" then
		local p = WorldPoints["secret_" .. ID]
		local step = ""
		for _, d in ipairs({ { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 } }) do
			local q = Position(p.x + d[1], p.y + d[2], p.z)
			local t = Tile(q)
			if t and t:isWalkable(false, true, false, false, false) then
				player:teleportTo(q, true)
				step = LETTER[d[1]][d[2]]
				break
			end
		end
		local f = io.open(a, "w")
		if f then
			f:write(step)
			f:close()
		end
		logger.info("[LOADTEST] rv aithreecamp {} step={}", player:getName(), step ~= "" and step or "none")
	elseif cmd == "back" then
		beside(player, "Vesper")
	elseif cmd == "keyoff" then
		keyOff(true)
		logger.info("[LOADTEST] rv aithreekeyoff {}", player:getName())
	elseif cmd == "reset" then
		keyOff(false)
		SpireSecrets.unpublish(ID)
		logger.info("[LOADTEST] rv aithreereset {} sold={}", player:getName(), SpireSecrets.publicBy(ID) and 1 or 0)
	end
	return true
end
ai3:separator(" ")
ai3:groupType("normal")
ai3:register()
