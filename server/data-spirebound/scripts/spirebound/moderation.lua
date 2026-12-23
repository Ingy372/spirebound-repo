-- Moderation in game (roadmap R14). Rules and lists: lib/spirebound/moderation.lua.

-- !report <name>, <what happened>
local report = TalkAction("!report")
function report.onSay(player, words, param)
	local care = SpireDistress and SpireDistress.flag(player, "report", param) -- AI8: first, whatever shape the report has
	if care then
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, care)
	end
	local about, what = SpireMod.parseReport(param)
	if not about then
		player:sendCancelMessage("Say: !report <name>, <what happened>   (for example: !report Bad Guy, kept blocking the cave)")
		return false
	end
	local mine = player:kv():scoped("spirebound-mod")
	local ok, kept, why = SpireMod.reportAllowed(mine:get("reportTimes"), os.time())
	mine:set("reportTimes", kept)
	if not ok then
		player:sendCancelMessage(why)
		return false
	end
	local n = SpireMod.addReport(player:getName(), about, what)
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Thank you. A gamemaster will read your report.")
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format("Your report is number %d. A gamemaster's answer reaches you here, also if you are offline when it is written.", n))
	for _, p in ipairs(Game.getPlayers()) do
		if p:getGroup():getAccess() then
			p:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format("Report #%d from %s about %s: %s", n, player:getName(), about, what))
		end
	end
	logger.info("[Spirebound] report from {} about {}: {}", player:getName(), about, what)
	return false
end
report:separator(" ")
report:groupType("normal")
report:register()

-- !rules
local rules = TalkAction("!rules")
function rules.onSay(player, words, param)
	player:showTextDialog(2821, SpireMod.rulesText())
	return false
end
rules:groupType("normal")
rules:register()

-- GM: /mute <name>, <minutes>   /unmute <name>   /reports   /gmlog
local MUTE_SUB = 4900
local mute = TalkAction("/mute")
function mute.onSay(player, words, param)
	if not player:getGroup():getAccess() then
		return true
	end
	local name, minutes = (param or ""):match("^%s*([^,]+),%s*(%d+)")
	local target = name and Player(name)
	if not target then
		player:sendCancelMessage("Say: /mute <name>, <minutes>  (the player must be online)")
		return false
	end
	minutes = math.min(tonumber(minutes), 7 * 24 * 60)
	for _, kind in ipairs({ CONDITION_MUTED, CONDITION_CHANNELMUTEDTICKS }) do
		local c = Condition(kind)
		c:setParameter(CONDITION_PARAM_SUBID, MUTE_SUB)
		c:setParameter(CONDITION_PARAM_TICKS, minutes * 60 * 1000)
		target:addCondition(c)
	end
	target:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format("A gamemaster has muted you for %s. Say !rules to read the rules.", SpireWords.count(minutes, "minute", "minutes")))
	SpireMod.log(player:getName(), "muted", target:getName(), minutes .. " minutes")
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, target:getName() .. " is muted for " .. minutes .. " minutes.")
	return false
end
mute:separator(" ")
mute:groupType("gamemaster")
mute:register()

local unmute = TalkAction("/unmute")
function unmute.onSay(player, words, param)
	if not player:getGroup():getAccess() then
		return true
	end
	local target = Player(param or "")
	if target then
		target:removeCondition(CONDITION_MUTED, CONDITIONID_DEFAULT, MUTE_SUB)
		target:removeCondition(CONDITION_CHANNELMUTEDTICKS, CONDITIONID_DEFAULT, MUTE_SUB)
		SpireMod.log(player:getName(), "unmuted", target:getName())
	end
	return false
end
unmute:separator(" ")
unmute:groupType("gamemaster")
unmute:register()

-- /reports              the open and answered reports, with their numbers
-- /reports all          the closed ones too (the last 30)
-- /reports answer <n or name>, <text>   write back to the player (now, or at their next login); a name answers that
--                       player's newest report still open
-- /reports close <n or name>    dealt with      /reports clear   close every open and answered one
local reports = TalkAction("/reports")
function reports.onSay(player, words, param)
	if not player:getGroup():getAccess() then
		return true
	end
	local gm = player:getName()
	local verb, rest = (param or ""):match("^%s*(%a*)%s*(.-)%s*$")
	verb = (verb or ""):lower()
	if verb == "answer" then
		local who, text = rest:match("^#?([^,]-)%s*,%s*(.+)$")
		local id = who and SpireMod.reportNumber(who)
		if not id or #text < 2 then
			player:sendCancelMessage("Say: /reports answer <number or player>, <your answer>")
			return false
		end
		local r, why = SpireMod.answerReport(id, gm, text:sub(1, 300))
		if not r then
			player:sendCancelMessage(why)
			return false
		end
		local line = SpireMod.answerText(r.id, gm, r.answer)
		local target = Player(r.from)
		if target then
			target:sendTextMessage(MESSAGE_EVENT_ADVANCE, line)
		else
			SpireMod.queueAnswer(r.from, line)
		end
		SpireMod.log(gm, "answered", r.from, "report #" .. r.id .. ": " .. r.answer)
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format("Report #%d is answered; %s %s.", r.id, r.from,
			target and "has read it" or "reads it at the next login"))
		return false
	end
	if verb == "close" then
		local r, why = SpireMod.closeReport(SpireMod.reportNumber(rest:gsub("^#", "")) or -1, gm)
		if not r then
			player:sendCancelMessage(why or "Say: /reports close <number>")
			return false
		end
		SpireMod.log(gm, "closed", r.from, "report #" .. r.id)
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format("Report #%d is closed.", r.id))
		return false
	end
	if verb == "clear" then
		local n = 0
		for _, r in ipairs(SpireMod.pending(SpireMod.reports())) do
			if SpireMod.closeReport(r.id, gm) then
				n = n + 1
			end
		end
		SpireMod.log(gm, "closed", "", n .. " reports (/reports clear)")
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, n .. " reports closed.")
		return false
	end
	local all = verb == "all"
	local list = all and SpireMod.reports() or SpireMod.pending(SpireMod.reports())
	local lines = { all and "Reports (the last 30, closed ones too):" or "Open and answered reports (/reports answer <n>, <text>; /reports close <n>):" }
	for i = math.max(1, #list - (all and 29 or 99)), #list do
		local r = list[i]
		table.insert(lines, string.format("#%d %s [%s] %s about %s: %s%s", r.id, os.date("%d %b %H:%M", r.t), r.state, r.from,
			r.about, r.text, r.answer and (" -- answered by " .. (r.by or "?") .. ": " .. r.answer) or ""))
	end
	if #list == 0 then
		table.insert(lines, "(none)")
	end
	player:showTextDialog(2821, table.concat(lines, "\n"))
	return false
end
reports:separator(" ")
reports:groupType("gamemaster")
reports:register()

-- PL14: /ban <name>, <1d | 7d | 30d | forever>, <reason>   and   /unban <name>   (Canary's own /ban and /unban, which
-- take any number of days and log nothing of ours, are taken out by tools/build_server.py)
local ban = TalkAction("/ban")
function ban.onSay(player, words, param)
	if not player:getGroup():getAccess() then
		return true
	end
	local name, len, reason = SpireMod.parseBan(param)
	if not name then
		player:sendCancelMessage(len)
		return false
	end
	local accountId = Game.getPlayerAccountId(name)
	if not accountId or accountId == 0 then
		player:sendCancelMessage("There is no character called " .. name .. ".")
		return false
	end
	local target = Player(name)
	if target and target:getGroup():getAccess() then
		player:sendCancelMessage("A gamemaster cannot be banned here.")
		return false
	end
	local now = os.time()
	local kind, ends = SpireMod.BAN_STEPS[len].kind, SpireMod.banEnds(len, now)
	local before = SpireMod.history(name, kv.scoped("spirebound-gmlog"):get("entries") or {})
	if kind == "character" then
		SpireMod.setCharBan(name, ends, reason, player:getName())
	else
		db.query(string.format("INSERT INTO `account_bans` (`account_id`, `reason`, `banned_at`, `expires_at`, `banned_by`) VALUES (%d, %s, %d, %d, %d) "
			.. "ON DUPLICATE KEY UPDATE `reason` = VALUES(`reason`), `banned_at` = VALUES(`banned_at`), `expires_at` = VALUES(`expires_at`), "
			.. "`banned_by` = VALUES(`banned_by`)", accountId, db.escapeString(reason), now, ends, player:getGuid()))
	end
	local days = SpireMod.BAN_STEPS[len].days
	local what = (len == "forever" and "for good" or (days == 1 and "1 day" or days .. " days")) .. " (" .. kind .. "): " .. reason
	SpireMod.log(player:getName(), "banned", name, what)
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format("%s is banned %s. Before this: %d mutes, %d bans.", name, what,
		before.muted, before.banned))
	if target then
		target:sendTextMessage(MESSAGE_EVENT_ADVANCE, SpireMod.banText(kind, ends, reason, now))
		local tid = target:getId()
		addEvent(function()
			local p = Player(tid)
			if p then
				p:remove()
			end
		end, 1500)
	end
	return false
end
ban:separator(" ")
ban:groupType("gamemaster")
ban:register()

local unban = TalkAction("/unban")
function unban.onSay(player, words, param)
	if not player:getGroup():getAccess() then
		return true
	end
	local name = (param or ""):match("^%s*(.-)%s*$")
	local accountId = name ~= "" and Game.getPlayerAccountId(name) or 0
	if not accountId or accountId == 0 then
		player:sendCancelMessage("Say: /unban <name> (a character's name).")
		return false
	end
	local hadChar = SpireMod.clearCharBan(name)
	local hadAccount = false
	local q = db.storeQuery("SELECT 1 FROM `account_bans` WHERE `account_id` = " .. accountId)
	if q then
		hadAccount = true
		Result.free(q)
		db.query("DELETE FROM `account_bans` WHERE `account_id` = " .. accountId)
	end
	if not hadChar and not hadAccount then
		player:sendCancelMessage(name .. " is not banned.")
		return false
	end
	local what = (hadChar and "the character ban" or "") .. (hadChar and hadAccount and " and " or "") .. (hadAccount and "the account ban" or "")
	SpireMod.log(player:getName(), "unbanned", name, what .. " lifted")
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, name .. ": " .. what .. " lifted.")
	return false
end
unban:separator(" ")
unban:groupType("gamemaster")
unban:register()

-- PL14: /gms   who holds gamemaster rights (every character above an ordinary player, and every account above one)
local gms = TalkAction("/gms")
function gms.onSay(player, words, param)
	if not player:getGroup():getAccess() then
		return true
	end
	local lines = { "Who holds gamemaster rights:" }
	local q = db.storeQuery("SELECT a.`name` AS acc, a.`type` AS type, IFNULL(GROUP_CONCAT(CONCAT(p.`name`, ' (', p.`group_id`, ')') SEPARATOR ', '), '') AS chars "
		.. "FROM `accounts` a LEFT JOIN `players` p ON p.`account_id` = a.`id` AND p.`group_id` > 1 "
		.. "WHERE a.`type` > 1 OR p.`id` IS NOT NULL GROUP BY a.`id`")
	if q then
		repeat
			table.insert(lines, string.format("account %s (type %d): %s", Result.getString(q, "acc"), Result.getNumber(q, "type"),
				Result.getString(q, "chars") ~= "" and Result.getString(q, "chars") or "no character above a player"))
		until not Result.next(q)
		Result.free(q)
	end
	player:showTextDialog(2821, table.concat(lines, "\n"))
	return false
end
gms:groupType("gamemaster")
gms:register()

local gmlog = TalkAction("/gmlog")
function gmlog.onSay(player, words, param)
	if not player:getGroup():getAccess() then
		return true
	end
	local lines = { "Last GM actions:" }
	for _, e in ipairs(SpireMod.recentLog(30)) do
		table.insert(lines, string.format("%s %s %s %s %s", os.date("%d %b %H:%M", e.t), e.gm, e.action, e.target, e.detail))
	end
	player:showTextDialog(2821, table.concat(lines, "\n"))
	return false
end
gmlog:groupType("gamemaster")
gmlog:register()

-- the rules on a character's first login
local login = CreatureEvent("SpireRulesLogin")
function login.onLogin(player)
	-- PL14: a banned character reads why and is let out again (the account's other characters still play)
	local b = SpireMod.charBan(player:getName())
	if b and not player:getGroup():getAccess() then
		local pid, text = player:getId(), SpireMod.banText("character", b.ends, b.reason, os.time())
		-- the reason comes a moment after entering and again after the other login lines (the beta welcome is 4 s in), so
		-- it is the last thing on screen; then, with time to read it, the character is let out
		for _, ms in ipairs({ 1000, 4500 }) do
			addEvent(function()
				local p = Player(pid)
				if p then
					p:sendTextMessage(MESSAGE_EVENT_ADVANCE, text)
				end
			end, ms)
		end
		addEvent(function()
			local p = Player(pid)
			if p then
				p:remove()
			end
		end, 8000)
		logger.info("[Spirebound] banned character {} tried to log in", player:getName())
		return true
	end
	-- PL14: a GM's answers written while the player was offline
	local answers = SpireMod.takeAnswers(player:getName())
	if #answers > 0 then
		local pid = player:getId()
		addEvent(function()
			local p = Player(pid)
			if p then
				for _, line in ipairs(answers) do
					p:sendTextMessage(MESSAGE_EVENT_ADVANCE, line)
				end
			end
		end, 5000)
	end
	local s = player:kv():scoped("spirebound")
	if not s:get("rulesShown") then
		s:set("rulesShown", true)
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Welcome! Say !rules to read the rules, and !report <name>, <what happened> if someone breaks them.")
	end
	return true
end
login:register()
