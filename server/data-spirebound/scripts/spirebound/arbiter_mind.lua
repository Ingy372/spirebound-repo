-- The Arbiter, version 2, game side of step 7 (roadmap AI2j; the thinking is in tools/arbiter/mind.py).
-- !petition (three a day; the Arbiter answers "Recorded."), the Day's Ledger line at login, the journal's habits
-- (what the daily plan says to try more and which ground to rest) feeding the instinct layer, and the options the
-- instinct lists for the tactics layer (the AI, when there is one, may only pick among them).

local A = SpireArbiter

local function now()
	return os.time()
end

A.PETITION = { perDay = 3, max = 200 }

A.TABLES8 = {
	[[CREATE TABLE IF NOT EXISTS `arbiter_petitions` (`id` INT NOT NULL AUTO_INCREMENT PRIMARY KEY, `at` INT NOT NULL,
		`guid` INT NOT NULL, `name` VARCHAR(64) NOT NULL, `text` VARCHAR(255) NOT NULL, `reviewed` TINYINT NOT NULL DEFAULT 0,
		KEY (`at`)) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4]],
	[[CREATE TABLE IF NOT EXISTS `arbiter_journal` (`day` INT NOT NULL PRIMARY KEY, `note` VARCHAR(1000) NOT NULL,
		`try_kind` VARCHAR(16) NOT NULL DEFAULT '', `avoid_ground` VARCHAR(32) NOT NULL DEFAULT '', `source` VARCHAR(8) NOT NULL DEFAULT 'rules',
		`days_ledger` VARCHAR(1000) NOT NULL DEFAULT '') ENGINE=InnoDB DEFAULT CHARSET=utf8mb4]],
}

local petition = TalkAction("!petition")
function petition.onSay(player, words, param)
	local text = (param or ""):gsub("[%c]", " "):gsub("%s+", " "):gsub("^%s+", ""):gsub("%s+$", "")
	if text == "" then
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "!petition <one sentence>: a bug, a wish, a complaint, or \"breach: ...\" for an exploit you found instead of using it. Three a day. The Arbiter reads them every week.")
		return true
	end
	local k = player:kv():scoped("spirebound-arbiter")
	local today = math.floor(now() / 86400)
	local n = k:get("petDay") == today and (k:get("petCount") or 0) or 0
	if n >= A.PETITION.perDay then
		player:sendCancelMessage("Three petitions a day. The ledger has the others.")
		return true
	end
	k:set("petDay", today)
	k:set("petCount", n + 1)
	db.query(string.format("INSERT INTO `arbiter_petitions` (`at`, `guid`, `name`, `text`) VALUES (%d, %d, %s, %s)", now(), player:getGuid(),
		db.escapeString(player:getName()), db.escapeString(text:sub(1, A.PETITION.max))))
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Recorded.")
	return true
end
petition:separator(" ")
petition:groupType("normal")
petition:register()

-- the Day's Ledger at login (written once a day by the helper, rule-based or by the strategy layer)
local login = CreatureEvent("SpireArbiterMindLogin")
function login.onLogin(player)
	local line = A.state("days_ledger_line")
	if line and line ~= "" then
		local pid = player:getId()
		addEvent(function()
			local p = Player(pid)
			if p then
				p:sendTextMessage(MESSAGE_EVENT_ADVANCE, "The Day's Ledger: " .. line)
				logger.info("[Spirebound] Arbiter Day's Ledger shown to {}", p:getName())
			end
		end, 3000)
	end
	return true
end
login:register()

-- the journal's habits: the instinct layer leans toward the kind the plan says to try, away from the ground to rest
local options = A.options
function A.options(s)
	local out = options(s)
	local try, avoid = A.state("habit_try") or "", A.state("habit_avoid") or ""
	if try == "" and avoid == "" then
		return out
	end
	for _, o in ipairs(out) do
		if o.kind == try then
			o.score = o.score + 10
			o.why = o.why .. "; today's experiment"
		end
		if o.ground and o.ground == avoid then
			o.score = o.score - 20
			o.why = o.why .. "; resting this ground (the journal)"
		end
	end
	table.sort(out, function(a, b)
		if a.score ~= b.score then
			return a.score > b.score
		end
		return (a.kind .. (a.ground or "")) < (b.kind .. (b.ground or ""))
	end)
	return out
end

-- the options the tactics layer may pick from (refreshed every two minutes while someone is online)
local publish = GlobalEvent("SpireArbiterOptions")
function publish.onThink(interval)
	pcall(function()
		local players = A.climbers()
		if #players == 0 then
			return
		end
		local levels = {}
		for _, p in ipairs(players) do
			table.insert(levels, p:getLevel())
		end
		local opts = A.options({ levels = levels, grounds = SpireWilds.grounds, minutes = {}, band = A.band(#players), floor = 1 })
		local parts = {}
		for i = 1, math.min(6, #opts) do
			table.insert(parts, opts[i].kind .. "@" .. (opts[i].ground or ""))
		end
		A.setState("options_now", (now() .. "|" .. table.concat(parts, ";")):sub(1, 255))
	end)
	return true
end
publish:interval(120 * 1000)
publish:register()

local startup = GlobalEvent("SpireArbiterMindStartup")
function startup.onStartup()
	for _, sql in ipairs(A.TABLES8) do
		db.query((sql:gsub("%s+", " ")))
	end
	return true
end
startup:register()
