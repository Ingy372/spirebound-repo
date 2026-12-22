-- The Company Board, the game side (lib/spirebound/company.lua): the window, !company, the Stair Camp's notice
-- board, the expiry pass and the Arbiter's notice when enough climbers wait for one piece of group content.
local C = SpireCompany
C.WINDOW, C.PICK, C.NOTE = 7601, 7602, 7603

local view = {} -- player id -> { rows = { leader ids }, content = key }
if SpireCleanup then
	SpireCleanup.add(function(pid) view[pid] = nil end)
end

local function send(player, w)
	w:sendToPlayer(player)
	player:registerEvent("SpireCompanyWindow")
end

function C.openBoard(player)
	C.expire()
	local rows = C.rows()
	local mine = C.entries[player:getId()]
	local text = #rows == 0 and "Nobody is listed right now. List yourself and the board does the rest: anyone who joins comes straight into your company."
		or "Pick a company and press Join: you go straight into its party. Levels are shown; the leader can remove anyone."
	if mine then
		text = text .. "\n\nYou are listed for " .. (C.content(mine.content) or { name = "?" }).name .. " (" .. mine.note .. ")."
	end
	local w = ModalWindow(C.WINDOW, "Company Board", text)
	local v = { rows = {} }
	for _, r in ipairs(rows) do
		table.insert(v.rows, r.entry.id)
		w:addChoice(#v.rows, C.rowText(r))
	end
	view[player:getId()] = v
	if #rows > 0 then
		w:addButton(1, "Join")
	end
	if mine then
		w:addButton(3, "Unlist")
	else
		w:addButton(2, "List me")
	end
	if SpireCompanions then
		w:addButton(5, "Hire") -- AI4: a hired companion (scripts/spirebound/companions.lua)
	end
	w:addButton(4, "Close")
	w:setDefaultEnterButton(#rows > 0 and 1 or (mine and 3 or 2))
	w:setDefaultEscapeButton(4)
	send(player, w)
	return true
end

local function openPick(player)
	local w = ModalWindow(C.PICK, "List me for...", "What are you looking for? Levels are where each starts.")
	for i, c in ipairs(C.contents()) do
		w:addChoice(i, string.format("%s (%d to %d climbers, level %d)", c.name, c.need, c.max, c.level))
	end
	w:addButton(1, "Next")
	w:addButton(2, "Back")
	w:setDefaultEnterButton(1)
	w:setDefaultEscapeButton(2)
	send(player, w)
end

local function openNote(player)
	local w = ModalWindow(C.NOTE, "A word for the board", "Pick the note others will read beside your name.")
	for i, n in ipairs(C.NOTES) do
		w:addChoice(i, n)
	end
	w:addButton(1, "List me")
	w:addButton(2, "Back")
	w:setDefaultEnterButton(1)
	w:setDefaultEscapeButton(2)
	send(player, w)
end

local window = CreatureEvent("SpireCompanyWindow")
function window.onModalWindow(player, windowId, buttonId, choiceId)
	if windowId ~= C.WINDOW and windowId ~= C.PICK and windowId ~= C.NOTE then
		return true
	end
	player:unregisterEvent("SpireCompanyWindow")
	local v = view[player:getId()] or { rows = {} }
	view[player:getId()] = v
	if windowId == C.WINDOW then
		if buttonId == 1 and v.rows[choiceId] then
			local _, msg = C.join(player, v.rows[choiceId])
			player:sendTextMessage(MESSAGE_EVENT_ADVANCE, msg)
		elseif buttonId == 2 then
			openPick(player)
		elseif buttonId == 3 then
			local _, msg = C.unlist(player)
			player:sendTextMessage(MESSAGE_EVENT_ADVANCE, msg)
		elseif buttonId == 5 and SpireCompanions then
			SpireCompanions.openWindow(player)
		end
	elseif windowId == C.PICK then
		local c = C.contents()[choiceId]
		if buttonId == 1 and c then
			v.content = c.key
			openNote(player)
		else
			C.openBoard(player)
		end
	elseif windowId == C.NOTE then
		if buttonId == 1 and v.content then
			local _, msg = C.list(player, v.content, choiceId)
			player:sendTextMessage(MESSAGE_EVENT_ADVANCE, msg)
		else
			openPick(player)
		end
	end
	return true
end
window:register()

local cmd = TalkAction("!company")
function cmd.onSay(player, words, param)
	if player:getGroup():getAccess() then
		player:sendCancelMessage("Gamemasters are never listed on the Company Board.")
		return true
	end
	C.openBoard(player)
	return true
end
cmd:separator(" ")
cmd:groupType("normal")
cmd:register()

-- The Stair Camp's notice board opens the Company Board (Hearthgate's names it until it has a board of its own)
if WorldPoints and WorldPoints.stair_camp_board then
	local board = Action()
	function board.onUse(player, item)
		return C.openBoard(player)
	end
	board:position(WorldPoints.stair_camp_board)
	board:register()
end

-- Hearthgate's Company Board, beside the town notice board (FG1, map point company_board)
if WorldPoints and WorldPoints.company_board then
	local townBoard = Action()
	function townBoard.onUse(player, item)
		return C.openBoard(player)
	end
	townBoard:position(WorldPoints.company_board)
	townBoard:register()
end

-- Every 5 seconds: entries that ended, and the Arbiter's notice to Floor 1 climbers of a fitting level
local function tellFloor(c, line)
	for _, p in ipairs(Game.getPlayers()) do
		local floor = Floors and Floors.at and Floors.at(p:getPosition()) or 1
		if floor == 1 and p:getLevel() >= c.level - 2 and not C.partyOf(p) and not C.entries[p:getId()] then
			p:sendTextMessage(MESSAGE_EVENT_ADVANCE, line)
		end
	end
end

local pass = GlobalEvent("SpireCompanyPass")
function pass.onThink(interval)
	for _, g in ipairs(C.expire()) do
		local p = Player(g.id)
		if p and g.reason == "full" then
			p:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Your company is whole. It has left the Company Board.")
		elseif p and g.reason == "time" then
			p:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Two hours on the Company Board: your entry has ended. List again if you still need climbers.")
		end
	end
	for _, n in ipairs(C.dueNotices()) do
		tellFloor(n.content, n.line)
	end
	return true
end
pass:interval(5000)
pass:register()
