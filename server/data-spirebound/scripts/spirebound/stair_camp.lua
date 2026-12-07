-- The Stair Camp in the game (roadmap FU3; rules in lib/spirebound/stair_camp.lua).
local C = SpireCamp

-- scouting: every 2 seconds, note the labyrinth sector each climber stands in
local scan = GlobalEvent("SpireCampScan")
function scan.onThink(interval)
	if not C.isOpen() then
		return true
	end
	local box = C.labBox()
	if not box then
		return true
	end
	for _, p in ipairs(Game.getPlayers()) do
		local pos = p:getPosition()
		if box.zs[pos.z] and not p:getGroup():getAccess() then
			local sector = C.noteStep(p, pos)
			if sector then
				p:sendTextMessage(MESSAGE_STATUS_SMALL, "Stair Camp: labyrinth sector " .. sector .. " scouted. Report it to Quartermaster Reyne.")
			end
		end
	end
	return true
end
scan:interval(2000)
scan:register()

-- opening day: the Axe-Lord's first kill (by any path) pays the camp out once; the notice board shows the bar
local function updateBoard()
	local pt = WorldPoints and WorldPoints.stair_camp_board
	if not pt then
		return
	end
	local tile = Tile(pt)
	local item = tile and tile:getTopDownItem()
	if item then
		item:setAttribute(ITEM_ATTRIBUTE_DESCRIPTION, table.concat(C.lines(nil), "\n"))
	end
end

local watch = GlobalEvent("SpireCampOpeningDay")
function watch.onThink(interval)
	if not C.isOpen() and not C.state().paidAt then
		C.openingDay()
	end
	updateBoard()
	return true
end
watch:interval(60000)
watch:register()

local startup = GlobalEvent("SpireCampStartup")
function startup.onStartup()
	addEvent(updateBoard, 5000)
	return true
end
startup:register()

-- Charted: +10% experience on Floor 1 for 48 hours after opening day
SpireHooks.xp("stair_camp", function(player, target, exp, rawExp)
	if target and target:isMonster() then
		local f = C.xpFactor(Floors.at(player:getPosition()))
		if f > 1 then
			return math.floor(exp * f)
		end
	end
	return exp
end)

local status = TalkAction("!camp")
function status.onSay(player, words, param)
	player:showTextDialog(SpireTeaserData.teasers.sea_chart.id, table.concat(C.lines(player), "\n"))
	return true
end
status:groupType("normal")
status:register()

-- GM: /camp target <n> | /camp add <points> | /camp open | /camp reset
local gm = TalkAction("/camp")
function gm.onSay(player, words, param)
	local args = param:split(" ")
	local s = C.state()
	if args[1] == "target" and tonumber(args[2]) then
		s.target = math.max(3, math.floor(tonumber(args[2])))
		C.save(s)
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Stair Camp target set to " .. s.target .. ".")
	elseif args[1] == "add" and tonumber(args[2]) then
		local n, why = C.add(player, math.floor(tonumber(args[2])), "gm")
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Added " .. n .. " (" .. tostring(why) .. ").")
	elseif args[1] == "open" then
		local on = C.openingDay()
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, on and ("Opening day paid: " .. #on .. " benefits.") or "Already paid out.")
	elseif args[1] == "reset" then
		C.reset()
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Stair Camp reset.")
	else
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, table.concat(C.lines(player), "\n"))
	end
	return true
end
gm:separator(" ")
gm:groupType("god")
gm:register()
