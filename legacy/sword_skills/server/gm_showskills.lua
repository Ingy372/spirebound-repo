-- /showskills: a gamemaster's tour of every sword skill (Jay, 2026-12-11: "before we do any moving or re-arranging of it.
-- i need to see everything in game."). Plays each skill of a weapon in turn from where the gamemaster stands, in the
-- direction they face, with its name over their head. Needs no vocation, weapon or level; hits whatever is there.
--   /showskills            the list of weapons
--   /showskills sword      the six sword skills, one every three seconds (also: axe, club, bow, crossbow, spear, wand, rod)
--   /showskills twin       the three Twin Fang skills
--   /showskills all        everything, weapon by weapon
--   /showskills stop
local ORDER = { "sword", "axe", "club", "bow", "crossbow", "spear", "wand", "rod", "twin" }
local GAP = 3000
local running = {} -- playerId -> run number (a new run or "stop" cancels the old one)
SpireCleanup.add(function(pid) running[pid] = nil end)

local function skillsOf(group)
	local out = {}
	for _, s in ipairs(SwordSkills.list) do
		local mine = (group == "twin" and s.twinFang) or (group ~= "twin" and s.family == group and not s.twinFang)
		if mine then
			table.insert(out, s)
		end
	end
	table.sort(out, function(a, b) return (a.level or 1) < (b.level or 1) end)
	return out
end

local function ahead(player, tiles)
	local pos = player:getPosition()
	for _ = 1, tiles do
		pos:getNextPosition(player:getDirection())
	end
	return pos
end

local function play(pid, run, queue, i)
	local player = Player(pid)
	if not player or running[pid] ~= run then
		return
	end
	local s = queue[i]
	if not s then
		running[pid] = nil
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "That was the last one.")
		return
	end
	if type(s) == "string" then -- a heading between weapons
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, s)
		addEvent(play, 1500, pid, run, queue, i + 1)
		return
	end
	local ranged = s.family ~= "sword" and s.family ~= "axe" and s.family ~= "club"
	local var
	if s.area == "target" or s.area == "targetaround1" then
		local target = player:getTarget()
		var = target and Variant(target:getId()) or Variant(ahead(player, ranged and 4 or 1))
	elseif s.area == "front3" or s.area == "line3" or s.area == "line4" then
		var = Variant(ahead(player, 1))
	else
		var = Variant(player:getPosition())
	end
	local step = ({ opener = "opener", link = "link", finisher = "finisher" })[s.tag] or s.tag
	local note = string.format("%s (%s, %s, level %d, %g s)", s.name, s.family, step, s.level or 1, s.cd / 1000)
	player:say(s.name, TALKTYPE_MONSTER_SAY)
	player:sendTextMessage(MESSAGE_STATUS, note .. (s.twinFang and ", Twin Fang only" or "") .. (s.slow and ", slows" or "") .. (s.partyHeal and ", heals the party" or ""))
	SwordSkills.combats[s.key]:execute(player, var)
	addEvent(play, GAP, pid, run, queue, i + 1)
end

local show = TalkAction("/showskills")
function show.onSay(player, words, param)
	local what = (param or ""):lower():match("%a+")
	local pid = player:getId()
	if what == "stop" then
		running[pid] = nil
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Stopped.")
		return true
	end
	local queue = {}
	for _, group in ipairs(ORDER) do
		if what == "all" or what == group then
			local list = skillsOf(group)
			table.insert(queue, string.format("--- %s: %d skills ---", group == "twin" and "Twin Fang" or group, #list))
			for _, s in ipairs(list) do
				table.insert(queue, s)
			end
		end
	end
	if #queue == 0 then
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "/showskills sword | axe | club | bow | crossbow | spear | wand | rod | twin | all | stop\nFace open ground or a monster first; each skill plays where you look, three seconds apart.")
		return true
	end
	local run = (running[pid] or 0) + 1
	running[pid] = run
	play(pid, run, queue, 1)
	return true
end
show:separator(" ")
show:groupType("god")
show:register()
