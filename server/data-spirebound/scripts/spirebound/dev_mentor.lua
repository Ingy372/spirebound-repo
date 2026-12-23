-- Real-character checks for Mentor mode (roadmap FB10; tools/ai4_review.py --only MENTOR). Only when the server was
-- started with SPIRE_LOADTEST=1 (the test copies), and only for the loadbotN@localhost test accounts.
--   /mm go <slot>        to a quiet spot on Floor 1's open ground (slot 0 the mentor, slot 1 the newer player beside)
--   /mm foe <file>       a Bristle Boar two steps east of this character, its id into the file (the mentor attacks it)
--   /mm read [tag]       experience, level, party size, Mentor mode, and the last hand-out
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
				if t and t:getGround() and not t:getTopCreature() and t:isWalkable(false, false, false, false, true)
					and not t:hasFlag(TILESTATE_PROTECTIONZONE) then
					return p
				end
			end
		end
	end
	return pos
end

-- open ground east of Hearthgate's starter fields, away from the hunting grounds' spawns (the PvP review's spot)
local SPOT = Position(1360, 1222, 7)

local cmd = TalkAction("/mm")
function cmd.onSay(player, words, param)
	if not isBot(player) then
		return false
	end
	local M = SpireMentor -- looked up here: the scripts load in no fixed order
	local c, a = param:match("^%s*(%a+)%s*(%S*)")
	if c == "go" then
		local p = free(Position(SPOT.x + (tonumber(a) or 0), SPOT.y, SPOT.z))
		player:teleportTo(p, true)
		for _, m in ipairs(Game.getSpectators(p, false, false, 8, 8, 6, 6)) do
			if m:isMonster() and not m:getMaster() then
				m:remove()
			end
		end
		out("mmgo", player, { x = p.x, y = p.y })
	elseif c == "foe" then
		local q = player:getPosition()
		local m = Game.createMonster("Bristle Boar", free(Position(q.x + 2, q.y, q.z)), false, true)
		if m and a ~= "" then
			local f = io.open(a, "w")
			if f then
				f:write(tostring(m:getId()))
				f:close()
			end
		end
		out("mmfoe", player, { made = m and 1 or 0 })
	elseif c == "read" then
		local party = player:getParty()
		local t = M.trace[1] or {}
		out("mmread", player, { tag = a ~= "" and a or "-", exp = player:getExperience(), level = player:getLevel(),
			party = party and (#(party:getMembers() or {}) + 1) or 0, mentor = (party and M.active(party)) and 1 or 0,
			kept = t.kept or 0, each = t.each or 0, to = t.to or 0 })
	end
	return true
end
cmd:separator(" ")
cmd:groupType("normal")
cmd:register()
