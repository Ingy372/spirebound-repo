-- Real-character checks for the 2026-12-21 night queue (tools/loadtest.py review --only FG1 / NR15 / HB19). Like
-- dev_review.lua: only when the server was started with SPIRE_LOADTEST=1 (a test copy; the live server never sets it),
-- and only for the loadbotN@localhost test accounts. Each command logs a "[LOADTEST] rv nq<what> <name> ..." line the
-- tool reads.
--   /nq boardprep <file>   FG1: off the Company Board (no cooldown), the board's window closed; stand beside
--                          Hearthgate's Company Board (point company_board) and write its "x y z id stackpos" into
--                          <file> (for the bot's "usefile"); logs whether the board stands there
--   /nq boardstate         FG1: log whether you are listed, for what and with which note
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

local function write(file, line)
	local f = file and file ~= "" and io.open(file, "w")
	if f then
		f:write(line .. "\n")
		f:close()
	end
end

local BOARD = 2597 -- the notice board item (maps/hearthgate.py)

local function boardItem(at)
	local tile = at and Tile(at)
	return tile and tile:getItemById(BOARD)
end

local nq = TalkAction("/nq")
function nq.onSay(player, words, param)
	if not isBot(player) then
		return false
	end
	local cmd, rest = param:match("^%s*(%a+)%s*(.*)$")
	local name = player:getName()
	if cmd == "boardprep" then
		local C = SpireCompany
		C.entries[player:getId()] = nil
		C.lastChange[player:getId()] = nil
		player:unregisterEvent("SpireCompanyWindow")
		local at = WorldPoints and WorldPoints.company_board
		local board = boardItem(at)
		local stood = 0
		if board then
			for _, d in ipairs({ { 0, 1, DIRECTION_NORTH }, { 0, -1, DIRECTION_SOUTH }, { 1, 0, DIRECTION_WEST }, { -1, 0, DIRECTION_EAST } }) do
				local p = Position(at.x + d[1], at.y + d[2], at.z)
				local t = Tile(p)
				if t and t:getGround() and not t:hasFlag(TILESTATE_BLOCKSOLID) and not t:getTopCreature() then
					player:teleportTo(p, true)
					player:setDirection(d[3])
					stood = 1
					break
				end
			end
			write(rest, string.format("%d %d %d %d %d", at.x, at.y, at.z, board:getId(), Tile(at):getThingIndex(board)))
		end
		logger.info("[LOADTEST] rv nqboardprep {} board={} stood={} first={}", name, board and 1 or 0, stood,
			C.contents()[1] and C.contents()[1].key or "none")
	elseif cmd == "boardstate" then
		local e = SpireCompany.entries[player:getId()]
		local noteIndex = 0
		for i, n in ipairs(SpireCompany.NOTES) do
			if e and n == e.note then
				noteIndex = i
			end
		end
		logger.info("[LOADTEST] rv nqboard {} listed={} content={} note={}", name, e and 1 or 0, e and e.content or "none", noteIndex)
	end
	return true
end
nq:separator(" ")
nq:groupType("normal")
nq:register()
