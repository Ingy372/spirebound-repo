-- Highrest, Floor 2's town (roadmap HL5): what its people say, and the Herd Road, the First Climb's chapter on Floor 2.
-- Who they are, their shops and where they stand: lib/spirebound/highrest_people.lua (tools/highrest_people.py).
-- Floor 2's jobs and errands: lib/spirebound/highrest_quests.lua. The game side (story objects, records, kills, the
-- bosses, putting people in their places): scripts/spirebound/herd_road.lua and scripts/spirebound/highrest_people.lua.
-- Story text points at landmarks only (the waystation, the waterfall pool, the herders' camp, the scorched hollow, the
-- Fallen's Rest) and never at a secret (Jay's riddle rule, DESIGN 8.1): no story object lies within 9 tiles of a secret
-- (scripts/spirebound/herd_road.lua places them; tests/test_highrest.lua checks it).
-- Everything here is Claude's call (Jay can veto).

SpireHighrest = SpireHighrest or {}
local HR = SpireHighrest

HR.GIVER = "Elder Odila"
HR.TITLE = "Walker of the Herd Road"
HR.REPORT = "Return to Elder Odila in the Moot House (north end of Highrest) and say 'report'."

-- ---------------------------------------------------------------- records found on the Herd Road (items to keep)
HR.RECORDS = {
	{ id = "hr_board", name = "the Climbers' Board (the oldest line)", item = 2821,
		text = "THE CLIMBERS' BOARD, by the door of the Tethered Ram\n\nThe oldest line, chalked over so many times it has worn into the wood:\n\n\"Thirty-six went up. None came down.\"\n\nUnder it, in a hundred hands, the names of every climber who has reached Highrest since. The newest are yours and your friends'." },
	{ id = "hr_day70", name = "a page of Ione's record (day 70)", item = 2815,
		text = "RECORD OF THE FIRST CLIMB, kept by Ione Castellan. Day 70.\n\nThe Highlands. Cold, and bones everywhere. The herders lent us a guide: a girl of nine with a crook taller than herself, who walked us up the herd road and laughed at our boots the whole way. She would not come past this hut. \"Bones from here on,\" she said.\n\nFour go up the mesas tomorrow to find the way to the Pass: Linnet, Sallow and the Hale brothers. The rest of us wait here. Sallow has gone back down to the town for rope first. Rope before boots, he says." },
	{ id = "hr_tin", name = "Linnet's note in a tin", item = 2815,
		text = "A note folded into a tin, wedged under the cairn by the waterfall pool:\n\n\"Sallow fell into the gorge the first day, he and his rope. The Hornwater brought him down to this pool, and we raised these stones over him. Rope before boots, he said. He had neither.\n\nThe way up is past the falls. Water at the falls, nowhere else.\n\n- L. M.\"" },
	{ id = "hr_falls", name = "Linnet's map scrap", item = 2818,
		text = "A scrap of map, wrapped in oilcloth under the same stones:\n\nFrom the falls, along the foot of the mesas, west. A hollow under the wyrms' rock, black with old fire: the Hales say there is a way up through it. North of that, the Pass.\n\nIn the margin, in Linnet's hand: \"Something with one horn stands in the Pass. It does not sleep.\"" },
	{ id = "hr_oath", name = "the Oath on the Hearthstone", item = 2818,
		text = "Cut into the herders' hearthstone at their camp, the letters still sharp:\n\n\"We who are left, twenty-six, swear at the herders' fire to go on. Nine lie under the herders' turf. Sallow lies in the gorge. The Hales are in the hollow. We go on.\n\n- for the First Climb, I. Castellan\"" },
	{ id = "hr_day90", name = "a page of Ione's record (day 90)", item = 2815,
		text = "RECORD OF THE FIRST CLIMB. Day 90.\n\nLinnet came back alone from the hollow. The Hale brothers went in and did not come out. She says the way up is not through the hollow: it is through the Pass, and the Pass is held." },
	{ id = "hr_day94", name = "a page of Ione's record (day 94)", item = 2815,
		text = "RECORD OF THE FIRST CLIMB. Day 94.\n\nWe argued all night. The herders have offered land on the terrace where they summer, and ten of us said yes. They will stay and build. I do not blame them. Sixteen go on.\n\nThe girl with the crook cried when we told her. Her father did not." },
	{ id = "hr_linnet", name = "Linnet Marsh's last note", item = 2815,
		text = "Linnet Marsh's last note, scorched at the edges:\n\n\"The Hales went in for a way round. There is no way round. The wyrms nest in whatever smells of the dead, and the hollow smells of nothing else.\n\nI go back to the others. We go through the Pass together, or not at all. If anyone finds this: the Pass opens for those who break the horn.\"" },
	{ id = "hr_banner", name = "a strip of the First Climb's banner", item = 2818,
		text = "A strip of grey Highland wool, stitched with an arrow over three strokes: the First Climb's supply mark. It was pinned under the Horn Brute's hoof.\n\nOn the back, in Ione's hand: \"Sixteen through the Pass. Day 101.\"" },
	{ id = "hr_lastpage", name = "the last page of the Highland record", item = 2815,
		text = "THE LAST PAGE OF THE HIGHLAND RECORD, in Ione Castellan's hand:\n\n\"Day 120. Eleven of us at the top of the Highlands. The great calf followed us all the way up the labyrinth, bawling. We should have turned it home. We go on, up the next stair.\n\nIf anyone reads this in Highrest: tell the girl with the crook she was right about the boots.\"" },
}

function HR.record(id)
	for _, r in ipairs(HR.RECORDS) do
		if r.id == id then
			return r
		end
	end
end

-- ---------------------------------------------------------------- the Herd Road: eight chapters from Elder Odila
-- Step kinds: use (an object in the world), talk (say 'climb' to someone), usewith (carry an item onto an object),
-- kill (count a monster; drops = records given by the kills, item = an item the last kill gives), spawned (the
-- monsters an object let out), boss (a party fight's credit), choice (chapter 4: the bell).
local CH = {
	{ id = "hr1", level = 36, title = "Thirty-Six on the Herd Road",
		offer = "You came up the herd road like everyone does, and walked past the board by the inn door without reading it. Everyone does that too. When I was nine years old, thirty-six strangers came up that same road with rope on their backs. Your Archivist below calls them the First Climb. Read the oldest line on the climbers' board in the Tethered Ram, then ask Innkeeper Morwen who chalked it?",
		steps = {
			{ kind = "use", object = "board", record = "hr_board", text = "Read the oldest line on the climbers' board in the Tethered Ram, the inn at the top of the Switchback (use the board by the door)." },
			{ kind = "talk", npc = "Innkeeper Morwen", text = "Ask Innkeeper Morwen, behind the Tethered Ram's bar, about the first climb (say 'climb').",
				say = "That line? My grandfather chalked it the night they left: 'Thirty-six went up. None came down.' He said they slept two nights here and then went up to the old waystation on the Bone Mesa, and that a herders' girl led them. Ask Elder Odila which girl. She'll pretend she doesn't know." },
		},
		thanks = "Thirty-six. Forty-one left your Hearthgate, the old song says: one turned back and four stayed to hold the stair. The rest came up here, cold and sure of themselves, and waited at the waystation on the Bone Mesa for someone to show them the way. Come back when you reach level 38, and go there." },
	{ id = "hr2", level = 38, title = "The Cold Hearth",
		offer = "The waystation on the Bone Mesa is a ruin now: a broken hut, a cold hearth, bones all round. North of town, beyond the second cliff, up on the Bone Mesa. Their record-keeper, Ione Castellan, wrote everything down. If she left a page anywhere on this floor, it's in that hearth. Will you look?",
		steps = {
			{ kind = "use", object = "hearth", record = "hr_day70", text = "Find the ruined waystation of the First Climb on the Bone Mesa (far north, beyond the second cliff, west of the Pass) and search its cold hearth." },
		},
		thanks = "\"A girl of nine with a crook taller than herself.\" ...That was me. I'd forgotten they laughed at my boots. I had no boots. And 'rope before boots': the Ropewalk still says it. Come back at level 41 and ask Ropemaker Iwan what his grandfather made for them." },
	{ id = "hr3", level = 41, title = "Rope Before Boots",
		offer = "Ione's page says their quartermaster, Sallow, went back down to town for rope. Ropemaker Iwan's grandfather laid it. Ask Iwan about the first climb, at the Ropewalk on Rimside, and follow the rope wherever it goes?",
		steps = {
			{ kind = "talk", npc = "Ropemaker Iwan", give = "coil", text = "Ask Ropemaker Iwan at the Ropewalk (the long shed on Rimside, south side of Highrest) about the first climb (say 'climb').",
				say = "Forty paces for each of them, and one coil nobody came for. It still has its tag: 'Sallow. For the gorge.' The herders say the Hornwater gave him back at the waterfall pool, and the climbers piled stones over him there. Take him his rope. It's waited long enough." },
			{ kind = "usewith", item = "coil", object = "pool", records = { "hr_tin", "hr_falls" }, text = "Carry Sallow's coil to the waterfall pool below the falls (north-east of Highrest) and lay it on the climbers' cairn there (use the coil on the cairn)." },
		},
		thanks = "Sallow fell into the gorge, the very first day. Thirty-five, then. And the others went on past the falls and west, toward the wyrms. Come back at level 44. There's something I've never told anyone, and it's time." },
	{ id = "hr4", level = 44, title = "The Stampede Year",
		offer = "The autumn after they came, the herds came down off the mesas early and wild, the way they do when something has frightened them, and ran straight over the waystation camp. My father and the herders buried nine of the company in the Fallen's Rest. We never knew their names. A herd bull wore their brass bell in its horns for years after, and the Herd Bulls on Hornpath Ridge are its children's children: one of them still wears it, the herders swear. Bring it back?",
		steps = {
			{ kind = "kill", target = "Herd Bull", count = 2, item = "bell", text = "Defeat Herd Bulls on Hornpath Ridge (north-east of Highrest; one leads at the far end of each loop). One of them wears the First Climb's bell: %d of 2." },
			{ kind = "choice", item = "bell", object = "marker", text = "Choose: hang the bell over the Fallen's Rest (between Rimside and the crags; use its marker with the bell in your bag), or bring it to Elder Odila for the Moot House (say 'report' to her with the bell)." },
		},
		thanks = "" }, -- the thanks depends on the choice (HR.CHOICES)
	{ id = "hr5", level = 47, title = "The Herders' Fire",
		offer = "When the stampede was done, the ones who were left walked to the herders' camp east of town and swore at the herders' hearthstone to go on. Herders have sworn oaths on that stone since before anyone counted years, and theirs is cut into it: read it. And the Hill Cutthroats sell old paper to anyone fool enough to buy it; there'll be pages of Ione's record among it, if I'm any judge. Take two from them?",
		steps = {
			{ kind = "use", object = "oathstone", record = "hr_oath", text = "Read the climbers' oath on the herders' hearthstone at their camp (on the Shelf, east of Highrest)." },
			{ kind = "kill", target = "Hill Cutthroat", count = 2, drops = { "hr_day90", "hr_day94" }, text = "Take pages of Ione's record from Hill Cutthroats (on the Dustwind Steppe, north of Highrest, or Cutthroat Mesa): %d of 2." },
		},
		thanks = "Ten of them stayed. Ten! I knew some of them all my life and never knew what they were. My father knew. That's why he didn't cry. Linnet's trail goes into the hollow under the Mesa Wyrm's Roost: come back at level 50." },
	{ id = "hr6", level = 50, title = "The Hollow Under the Roost",
		offer = "The Hale brothers went into the scorched hollow under the Mesa Wyrm's Roost, far north-west, and never came out. Linnet went in after them and came out alone. Something of theirs will still be there. Go carefully: the wyrmlings nest in anything that smells of the dead.",
		steps = {
			{ kind = "use", object = "pack", spawn = { "Mesa Wyrmling", 2 }, text = "Find the Hale brothers' burnt pack in the wyrm-scorched hollow under the Roost (far north-west) and search it." },
			{ kind = "spawned", count = 2, text = "Mesa Wyrmlings burst out of the burnt pack. Defeat them: %d of 2." },
			{ kind = "use", object = "pack", record = "hr_linnet", text = "Search the Hale brothers' burnt pack again." },
		},
		thanks = "\"The Pass opens for those who break the horn.\" So she went back, and they tried the Pass together. What stands in the Pass now is the same kind of thing that stood there then. Come back at level 54, and bring friends: breaking a horn takes more than one pair of hands." },
	{ id = "hr7", level = 54, title = "Break the Horn",
		offer = "The Horn Brute keeps the Pass, north of town, where the road climbs between the mesas. It isn't the beast that stood there when they came, but it wears the same horn. Bring it down with a party, and look for what it stands on. Will you?",
		steps = {
			{ kind = "boss", boss = "Horn Brute", record = "hr_banner", text = "Defeat the Horn Brute in the Pass (north of Highrest; a party fight). Something of the First Climb is under it." },
		},
		thanks = "Their supply mark, on our wool. They wore Highland wool through the Pass. Sixteen of them. Come back at level 58: the labyrinth beyond the Pass ends at the Crowned Aurochs' hall, and that is where their road on this floor ends." },
	{ id = "hr8", level = 58, title = "The Last Herd", rewardTitle = "Walker of the Herd Road",
		offer = "Past the Pass, through the labyrinth, and at the top of it the Crowned Aurochs: the oldest beast on the Highlands, crowned with horn. The herders say it was a calf when the First Climb came through, and followed them all the way up. Defeat it with your party and bring me what it carries. That ends their road on our floor.",
		steps = {
			{ kind = "boss", boss = "Crowned Aurochs", record = "hr_lastpage", text = "Defeat the Crowned Aurochs at the top of Floor 2's labyrinth (a party fight). The last page of Ione's Highland record is on it." },
		},
		thanks = "\"Tell the girl with the crook she was right about the boots.\" Thirty years and more, and she remembered me. I'll chalk a line under my grandfather's on the board: 'Eleven went on.' You're the twelfth. The herders give you the name Walker of the Herd Road, and the Moot owes you a Floor 2 perk: say {perk} to choose it." },
}

-- Chapter 4's choice: both pay the same; a different keepsake and title, and the look line says which
HR.CHOICES = {
	rest = { title = "Bellringer of the Fallen", keepsake = "hr_bell_rest", look = "hung the First Climb's bell over the Fallen's Rest",
		thanks = "You hung it over them. Good. When the wind's from the mesas you'll hear it all over town now, and the herders will know why. Take this, from the Moot. Come back at level 47." },
	moot = { title = "Keeper of the Moot", keepsake = "hr_bell_moot", look = "brought the First Climb's bell to the Moot",
		thanks = "Their bell. It'll hang over the Moot's table, and we'll ring it when a herd comes home whole. Thank you. Take this, from the Moot. Come back at level 47." },
}

-- items the story gives (base pictures until art: ART_REQUESTS.md)
HR.ITEMS = {
	coil = { id = 3003, name = "Sallow's coil", desc = "Forty paces of old Highland rope, still tagged: 'Sallow. For the gorge.' Lay it on the climbers' cairn at the waterfall pool." },
	bell = { id = 15832, name = "the First Climb's bell", desc = "A dented brass bell with an arrow over three strokes stamped on it. Hang it at the Fallen's Rest (use the marker there), or bring it to Elder Odila." },
}

HR.CHAPTERS = {}
local pay = HR.CHAPTER_PAY or {}
for i, c in ipairs(CH) do
	local r = pay[i] or { exp = 0, gold = 0 }
	local q = {
		id = c.id, floor = 2, kind = "herd", chapter = i, giver = HR.GIVER,
		name = string.format("The Herd Road (%d of 8): %s", i, c.title),
		storage = 52500 + i, killStorage = 52510 + i, minLevel = c.level,
		requires = i > 1 and CH[i - 1].id or nil, count = #c.steps,
		reward = { exp = r.exp, gold = r.gold, title = c.rewardTitle },
		offer = c.offer, steps = c.steps, report = HR.REPORT, thanks = c.thanks,
		step = c.steps[1].text,
	}
	table.insert(HR.CHAPTERS, q)
	table.insert(SpireQuests.list, q)
end

function HR.get(id)
	for _, q in ipairs(HR.CHAPTERS) do
		if q.id == id then
			return q
		end
	end
end

-- Pure: the quest-log line of a chapter at a progress value (step * 100 + the step's own counter)
function HR.stepLine(q, value)
	local step, sub = SpireFirstClimb.decode(value)
	local s = q.steps[math.min(step + 1, #q.steps)]
	if s.count then
		return string.format(s.text, math.min(sub, s.count), s.count)
	end
	return s.text
end

-- Pure: the first chapter not yet done, from a state reader st(q) -> storage value
function HR.current(st)
	for _, q in ipairs(HR.CHAPTERS) do
		local s = st(q)
		if s ~= 3 then
			return q, s
		end
	end
end

-- Pure: is this the chapter's step of this kind? (the step a character is on, 0-based)
function HR.stepIs(q, step, kind)
	local s = q and q.steps[step + 1]
	return s ~= nil and s.kind == kind, s
end

-- ---------------------------------------------------------------- townsfolk talk (every Highrest NPC calls this)
local perkOffer = {} -- player id -> true while choosing the Floor 2 perk
if SpireCleanup then
	SpireCleanup.add(function(pid) perkOffer[pid] = nil end)
end

local function state(player, q)
	return SpireQuests.state(player, q)
end

-- the Elder's own lines: the perk, a chapter that waits on a level, the bell
local function elderTalk(npc, handler, player, lower)
	local say = function(t) handler:say(t, npc, player) end
	local pid = player:getId()
	local opts = SpireQuests.PERKS[2] or {}
	if perkOffer[pid] then
		for _, o in ipairs(opts) do
			if MsgContains(lower, o.name:lower()) or MsgContains(lower, (o.key:gsub("_", " "))) then
				perkOffer[pid] = nil
				SpirePerks.choose(player, 2, o.key)
				say("Then the Moot writes it down, under your name: " .. o.name .. ".")
				return true
			end
		end
	end
	if MsgContains(lower, "perk") then
		if SpirePerks.get(player, 2) then
			say("Your Floor 2 perk is already written in the Moot's book.")
		elseif SpireQuests.floorStoryDone(player, 2) and opts[2] then
			perkOffer[pid] = true
			say(string.format("For the Walker of the Herd Road: choose one, {%s} (%s) or {%s} (%s).", opts[1].name, opts[1].text, opts[2].name, opts[2].text))
		else
			say("The Moot's perk is for whoever follows the First Climb to the end of their road on this floor: the Herd Road, chapter 8.")
		end
		return true
	end
	if MsgContains(lower, "report") and HR.onReportTalk then
		HR.onReportTalk(player) -- chapter 4: the bell brought to the Moot (then the report is paid as usual)
	end
	if MsgContains(lower, "quest") or MsgContains(lower, "mission") or MsgContains(lower, "help") then
		local q, st = HR.current(function(x) return state(player, x) end)
		if q and (st == -1 or st == 0) and q.minLevel and player:getLevel() < q.minLevel then
			local done = SpireQuests.doneIds(player)
			if not q.requires or done[q.requires] then
				say(string.format("The next stretch of the Herd Road, \"%s\", is hard going. Come back when you reach level %d.", (q.name:gsub("^.-: ", "")), q.minLevel))
				return true
			end
		end
	end
	if MsgContains(lower, "climb") or MsgContains(lower, "story") or MsgContains(lower, "herd road") then
		local last = HR.CHAPTERS[#HR.CHAPTERS]
		if last and state(player, last) == 3 then
			say("Eleven went on, up the next stair, and you followed them. My line's on the board under my grandfather's now. If you find them up there, tell them the girl with the crook says hello.")
			return true
		end
	end
	return false
end

function HR.talk(npc, handler, player, msg, name)
	if not msg or msg:sub(1, 1) == "!" then
		return false
	end
	local p = HR.PEOPLE and HR.PEOPLE[name]
	if not p then
		return false
	end
	local lower = msg:lower()
	local say = function(t) handler:say(t, npc, player) end
	if HR.stepTalk and HR.stepTalk(npc, handler, player, lower, name) then
		return true -- a Herd Road step said to this person (Morwen, Iwan)
	end
	if name == HR.GIVER and elderTalk(npc, handler, player, lower) then
		return true
	end
	if p.gear and SpireGear and SpireGear.talk and SpireGear.talk(npc, handler, player, msg, SpireGear.WEAPONSMITH) then
		return true -- the forge does the weaponsmiths' work (lib/spirebound/gear.lua), to the same book as Hearthgate's
	end
	if p.craft and SpireCraft and SpireCraft.talk(npc, handler, player, msg, name) then
		return true -- Floor 2's recipes (lib/spirebound/crafting_floor2.lua)
	end
	if p.giver and SpireQuests.talk(npc, handler, player, msg, name) then
		return true
	end
	for _, t in ipairs(p.talk or {}) do
		for _, w in ipairs(t.words) do
			if MsgContains(lower, w) then
				say(t.line)
				return true
			end
		end
	end
	if MsgContains(lower, "climb") then
		say(p.climb)
		return true
	end
	if MsgContains(lower, "highlands") or MsgContains(lower, "highland") or MsgContains(lower, "floor") then -- (whole words)
		say(p.highlands)
		return true
	end
	if MsgContains(lower, "job") or MsgContains(lower, "work") then
		say(p.job)
		return true
	end
	if MsgContains(lower, "name") then
		say("I'm " .. name .. ". " .. p.job)
		return true
	end
	if SpireHunt and MsgContains(lower, "hunt") then
		say(SpireHunt.advice(player:getLevel()))
		return true
	end
	return false
end
