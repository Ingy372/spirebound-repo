-- Vesper's talk through the AI (roadmap AI3, lib/spirebound/broker.lua). The game never calls the AI itself: a line
-- goes into the table spirebound_broker_talk with what she may know (SpireBroker.contextFor), tools/broker_talk.py
-- (run by tools/login_server.py, the same service as "Ask the Arbiter") answers it inside the shared key and caps and
-- writes the checked answer back, and the game says it. The bridge writes a heartbeat into spirebound_broker_state;
-- with no heartbeat (no bridge, no AI key, the day's spending cap reached) she says a fixed line at once.
local B = SpireBroker

local TABLES = {
	[[CREATE TABLE IF NOT EXISTS `spirebound_broker_talk` (`id` INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
		`created` INT NOT NULL, `guid` INT NOT NULL, `lang` VARCHAR(4) NOT NULL DEFAULT 'en',
		`question` VARCHAR(400) NOT NULL, `context` TEXT NOT NULL, `status` VARCHAR(12) NOT NULL DEFAULT 'ask',
		`answer` VARCHAR(800) NOT NULL DEFAULT '', KEY (`status`)) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4]],
	[[CREATE TABLE IF NOT EXISTS `spirebound_broker_state` (`k` VARCHAR(32) NOT NULL PRIMARY KEY,
		`v` VARCHAR(64) NOT NULL) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4]],
}

function B.ensureTables()
	for _, q in ipairs(TABLES) do
		db.query((q:gsub("%s+", " ")))
	end
end

local startup = GlobalEvent("SpireBrokerStartup")
function startup.onStartup()
	B.ensureTables()
	db.query("DELETE FROM `spirebound_broker_talk` WHERE `created` < " .. (os.time() - 86400))
	return true
end
startup:register()

-- Pure: is the bridge awake? v = "<unix time>:<1 or 0>" as tools/broker_talk.py writes it
function B.aliveFrom(v, now)
	local at, on = tostring(v or ""):match("^(%d+):(%d)$")
	return at ~= nil and on == "1" and now - tonumber(at) <= B.ALIVE_SECONDS
end

function B.bridgeAlive(now)
	local q = db.storeQuery("SELECT `v` FROM `spirebound_broker_state` WHERE `k` = 'bridge'")
	local v = q and Result.getString(q, "v")
	if q then
		Result.free(q)
	end
	return B.aliveFrom(v, now or os.time())
end

-- The bridge's fixed lines (tools/broker_talk.py), named for the test log only
B.TAGS = {
	["Where and which way is what you pay to find out yourself. I sell riddles, nothing plainer. Say {riddles}."] = "where",
	["A riddle is all I sell, and I never explain one. That part of the bargain is yours."] = "hint",
	["What a secret pays is between me and whoever sells it. Say {riddles} if you want one."] = "pays",
	["Nice try. I have heard every trick in this town twice. Say {riddles} if you want to buy."] = "trick",
	["Mind your tongue, or take your business elsewhere."] = "rude",
	["I have said enough to you for one day. My {riddles} are still for sale."] = "limit",
}
for _, l in ipairs(B.IDLE) do
	B.TAGS[l] = "idle"
end
local LOADTEST = os.getenv("SPIRE_LOADTEST") == "1"

local function sayTo(npcId, pid, text)
	local npc, player = Npc(npcId), Player(pid)
	if not npc or not player or player:getPosition():getDistance(npc:getPosition()) > 6 then
		return
	end
	if LOADTEST then -- tools/review_broker.py reads which kind of line she said (never on a public server)
		logger.info("[LOADTEST] rv vespersaid {} tag={} letters={}", player:getName(), B.TAGS[text] or "ai", #text)
	end
	local h = B.handlers and B.handlers[npc:getName()]
	if h then
		h:say((SpireI18n and SpireI18n.toLatin1) and SpireI18n.toLatin1(text) or text, npc, player)
	else
		npc:say(text, TALKTYPE_PRIVATE_NP, false, player, npc:getPosition())
	end
end

-- Wait for the answer: every 400 ms, up to WAIT_SECONDS; then her fixed line
local function poll(rowId, npcId, pid, guid, started)
	local q = db.storeQuery("SELECT `status`, `answer` FROM `spirebound_broker_talk` WHERE `id` = " .. rowId)
	local status, answer = nil, nil
	if q then
		status, answer = Result.getString(q, "status"), Result.getString(q, "answer")
		Result.free(q)
	end
	if (status == "done" or status == "fixed") and answer and answer ~= "" then
		B.pending[guid] = nil
		sayTo(npcId, pid, answer)
		return
	end
	if os.time() - started >= B.WAIT_SECONDS or not status then
		B.pending[guid] = nil
		db.query("UPDATE `spirebound_broker_talk` SET `status` = 'late' WHERE `id` = " .. rowId .. " AND `status` = 'ask'")
		sayTo(npcId, pid, B.idleLine())
		return
	end
	addEvent(poll, 400, rowId, npcId, pid, guid, started)
end

-- Anything said to her that is not a keyword. Always handled (true): she answers in some way.
function B.talk(npc, handler, player, msg)
	B.handlers = B.handlers or {}
	B.handlers[npc:getName()] = handler
	local guid = player:getGuid()
	local text = (msg or ""):gsub("[%c]", " "):gsub("%s+", " "):sub(1, B.MAX_QUESTION)
	if text:match("^%s*$") then
		return false
	end
	local care = SpireDistress and SpireDistress.flag(player, "vesper", text) -- AI8: kind words, never the model
	if care then
		handler:say(care, npc, player)
		return true
	end
	if B.pending[guid] then
		handler:say(B.BUSY, npc, player)
		return true
	end
	local now = os.time()
	if not B.bridgeAlive(now) then
		sayTo(npc:getId(), player:getId(), B.idleLine())
		return true
	end
	local lang = SpireI18n and SpireI18n.langOf(player) or "en"
	db.query(string.format("INSERT INTO `spirebound_broker_talk` (`created`, `guid`, `lang`, `question`, `context`) VALUES (%d, %d, %s, %s, %s)",
		now, guid, db.escapeString(lang), db.escapeString(text), db.escapeString(B.contextFor(player, now))))
	local q = db.storeQuery("SELECT MAX(`id`) AS `id` FROM `spirebound_broker_talk` WHERE `guid` = " .. guid .. " AND `status` = 'ask'")
	local rowId = q and Result.getNumber(q, "id")
	if q then
		Result.free(q)
	end
	if not rowId or rowId == 0 then
		sayTo(npc:getId(), player:getId(), B.idleLine())
		return true
	end
	B.pending[guid] = rowId
	addEvent(poll, 400, rowId, npc:getId(), player:getId(), guid, now)
	return true
end
