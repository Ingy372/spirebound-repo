-- /season: season tools for the owner (god only).
--   /season              -> current season number and what an end of season does
--   /season remix [n]    -> preview what season n (default: next) changes
--   /season calendar     -> the season's calendar (PL17): launch week, floors planned, Last Stand, wipe
--   /season end <number> -> archive everyone and wipe for the next season. Type the CURRENT season number to confirm.
--                           Nobody may be online except you. The server shuts down; then run windows\Season-Reset.bat.
local cmd = TalkAction("/season")
function cmd.onSay(player, words, param)
	local current = SpireSeason.current()
	local action, num = param:match("(%a+)%s*(%d*)")
	if action == "remix" then
		local n = tonumber(num) or current + 1
		local plan = SpireRemix.bossPlan(SpireFloorBosses, n)
		local lines = { string.format("Season %d remix preview (applies automatically when that season starts):", n), "" }
		for f = 2, 10 do
			local b, p = SpireFloorBosses[f], plan[f]
			if b and p then
				table.insert(lines, string.format("Floor %d: %s -> %s, %s -> %s", f, b.field, p.fieldPattern, b.boss, p.bossPattern))
			end
		end
		local moved = 0
		for id, p in pairs(SpireRemix.secretPlan(SpireSecrets.list, n)) do
			local s = SpireSecrets.get(id)
			if s and s.tier ~= p.tier then
				moved = moved + 1
			end
		end
		table.insert(lines, "")
		table.insert(lines, moved .. " secrets change reward size. Locations and hints stay.")
		player:showTextDialog(2821, table.concat(lines, "\n"))
		return false
	end
	if param == "calendar" then   -- PL17: the season's calendar (server/season_calendar.json)
		player:showTextDialog(2821, table.concat(SpireSeason.calendarLines(SpireSeason.startedAt()), "\n"))
		return false
	end
	if action ~= "end" then
		player:showTextDialog(2821, string.format("Season %d.\n\nSay '/season end %d' to end it: every character is archived to the Hall of Seasons, account-wide titles carry over, then the server shuts down and windows\\Season-Reset.bat wipes characters, houses, guilds, the market and world progress. Accounts are kept.", current, current))
		return false
	end
	if tonumber(num) ~= current then
		player:sendCancelMessage("To confirm, type the current season number: /season end " .. current)
		return false
	end
	if #Game.getPlayers() > 1 then
		player:sendCancelMessage("Everyone else must be logged out first.")
		return false
	end
	local q = db.storeQuery("SELECT `id`, `account_id`, `name`, `level`, `vocation` FROM `players` WHERE `group_id` < 4")
	local count = 0
	if q then
		repeat
			SpireSeason.archivePlayer(Result.getNumber(q, "id"), Result.getNumber(q, "account_id"), Result.getString(q, "name"),
				Result.getNumber(q, "level"), Result.getNumber(q, "vocation"), current)
			count = count + 1
		until not Result.next(q)
		Result.free(q)
	end
	kv.scoped("spirebound-season"):set("number", current + 1)
	kv.scoped("spirebound-season"):remove("startedAt") -- the next season's launch week starts with its own /launch start
	-- 8.3: the wipe itself runs offline (windows\Season-Reset.bat), so nothing the server holds in memory can be
	-- saved back over it. Save now, then shut down.
	logger.info("[Spirebound] season {} ended by {}: {} characters archived; the server shuts down for the wipe", current, player:getName(), count)
	player:showTextDialog(2821, string.format("Season %d is over. %d characters archived to the Hall of Seasons. The server now shuts down: run windows\\Season-Reset.bat to wipe and start Season %d.", current, count, current + 1))
	addEvent(function()
		saveServer()
		Game.setGameState(GAME_STATE_SHUTDOWN)
	end, 5000)
	return false
end
cmd:separator(" ")
cmd:groupType("god")
cmd:register()

local login = CreatureEvent("SpireSeasonLogin")
function login.onLogin(player)
	SpireSeason.applyLegacy(player)
	return true
end
login:register()

-- /launch start | stop | show (owner): when this season's launch began. The first 7 days are the launch week: the
-- harder grounds may grow to twice their size when full (QA15) and the cavebot is off on Floor 1 (QA16). Boss doors no
-- longer wait for a day (Q13, 2026-11-27).
local launch = TalkAction("/launch")
function launch.onSay(player, words, param)
	if not player:getGroup():getAccess() then
		return true
	end
	local s = kv.scoped("spirebound-season")
	if param == "start" or param == "stop" then
		SpireMod.log(player:getName(), "launch", param)
	end
	if param == "start" then
		s:set("startedAt", os.time())
	elseif param == "stop" then
		s:remove("startedAt")
	end
	local at = SpireSeason.startedAt()
	local text
	if not at then
		text = "No launch started. Say /launch start when the season opens."
	else
		text = string.format("Launch started %s. Launch week %s (until %s).", os.date("%d %b %H:%M", at),
			SpireSeason.inLaunchWeek() and "is ON" or "is over", os.date("%d %b %H:%M", at + SpireSeason.LAUNCH_WEEK))
	end
	player:showTextDialog(2821, "Season " .. SpireSeason.current() .. "\n" .. text)
	return false
end
launch:separator(" ")
launch:groupType("god")
launch:register()

-- R13: /scope test | launch | show (owner). "test" = the friends test (Floors 1-2, no arena, siege, shop or Season Path).
local scope = TalkAction("/scope")
function scope.onSay(player, words, param)
	if not player:getGroup():getAccess() then
		return true
	end
	if param == "test" or param == "launch" then
		SpireMod.log(player:getName(), "scope", param)
	end
	if param == "test" then
		kv.scoped("spirebound-scope"):set("friendsTest", true)
	elseif param == "launch" then
		kv.scoped("spirebound-scope"):set("friendsTest", false)
	end
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, SpireScope.active()
		and "Friends test: Floors 1-" .. SpireScope.MAX_FLOOR .. " only; arena, siege, shop and Season Path are off."
		or "Launch scope: every floor and feature is on.")
	return false
end
scope:separator(" ")
scope:groupType("god")
scope:register()
