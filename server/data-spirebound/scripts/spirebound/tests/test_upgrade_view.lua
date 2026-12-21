-- Gear progression spec 4.7: the "Next upgrade" window. The top line always names the thing and the place.
local function base(over)
	local v = { level = 15, weapon = nil, armour = nil, shards = { rough = 0, cut = 0, flawless = 0 }, steps = {},
		style = { stageName = "Ranger Mastery", level = 3, choiceReady = false }, trophies = {} }
	for k, x in pairs(over or {}) do
		v[k] = x
	end
	return v
end
local function weapon(tier)
	return { name = "Trailwarden Bow", floor = 1, tier = tier, fam = 4, power = 1.2 }
end

SpireTest.add("upgrade: below level 10 the next step is Captain Dorrow at level 10", function()
	local v = base({ level = 4, steps = { { key = "weapon", level = 10, text = "Get your weapon", where = "see Captain Dorrow at Hearthgate's north gate", done = false } } })
	SpireTest.eq(SpireUpgrade.nextLine(v), "Reach level 10, then see Captain Dorrow at Hearthgate's north gate.", "the first goal")
end)

SpireTest.add("upgrade: a ready story step comes first and says where", function()
	local v = base({ weapon = weapon(1), steps = { { key = "temper", level = 12, text = "Tempered in the Field", where = "hunt Meadow Wolves in Wolf Copse", done = false } } })
	SpireTest.eq(SpireUpgrade.nextLine(v), "Next: hunt Meadow Wolves in Wolf Copse.", "the quest step")
end)

SpireTest.add("upgrade: a tier ready at Garrick is named first, beside an open quest step (NF6)", function()
	local v = base({ weapon = weapon(1), shards = { rough = 3, cut = 0, flawless = 0 },
		steps = { { key = "temper", level = 12, text = "Tempered in the Field", where = "hunt Meadow Wolves in Wolf Copse", done = false } } })
	local line = SpireUpgrade.nextLine(v)
	SpireTest.eq(line:find("tier 2 is ready at Weaponsmith Garrick", 1, true) == 7, true, "the ready tier first: " .. line)
	SpireTest.eq(line:find("then hunt Meadow Wolves in Wolf Copse", 1, true) ~= nil, true, "and the quest step after it: " .. line)
	v.shards = { rough = 1, cut = 0, flawless = 0 }
	SpireTest.eq(SpireUpgrade.nextLine(v), "Next: hunt Meadow Wolves in Wolf Copse.", "no ready tier: the quest step alone")
end)

SpireTest.add("upgrade: with no step ready, the next tier's shards and where they drop", function()
	local v = base({ weapon = weapon(1), shards = { rough = 1, cut = 0, flawless = 0 } })
	local line = SpireUpgrade.nextLine(v)
	SpireTest.eq(line:find("2 more rough Hearth Shards", 1, true) ~= nil, true, "how many: " .. line)
	SpireTest.eq(line:find("any Floor 1 hunting ground", 1, true) ~= nil, true, "where: " .. line)
	v.weapon = weapon(2)
	line = SpireUpgrade.nextLine(v)
	SpireTest.eq(line:find("cut Hearth Shards", 1, true) ~= nil and line:find("Wolf Copse", 1, true) ~= nil, true, "cut shards and where: " .. line)
	v.weapon, v.shards = weapon(1), { rough = 3, cut = 0, flawless = 0 }
	line = SpireUpgrade.nextLine(v)
	SpireTest.eq(line:find("Weaponsmith Garrick", 1, true) ~= nil, true, "enough shards: go to the smith: " .. line)
end)

SpireTest.add("upgrade: a waiting style choice is the next step", function()
	local v = base({ weapon = weapon(3), style = { stageName = "Ranger Mastery", level = 10, choiceReady = true, options = { "Marksman", "Trapper" } } })
	SpireTest.eq(SpireUpgrade.nextLine(v), "Next: choose Marksman or Trapper. Your class trainer runs the Path Trial for each, then you choose (say calling to them).", "the choice")
end)

SpireTest.add("upgrade: everything done points at Floor 2", function()
	local w = weapon(5)
	w.awakened = true
	local v = base({ weapon = w, steps = { { key = "axe_lord", level = 30, text = "x", where = "y", done = true } } })
	SpireTest.eq(SpireUpgrade.nextLine(v):find("Floor 2", 1, true) ~= nil, true, "Floor 2's weapons")
end)

SpireTest.add("upgrade: the window has its sections, hides unfound trophies and fits the width", function()
	local v = base({ weapon = weapon(2), armour = { name = "Trailwarden Greaves", tier = 1 }, steps = SpireUpgrade.sampleSteps(), trophies = {} })
	local lines = SpireUpgrade.lines(v)
	local text = table.concat(lines, "\n")
	for _, head in ipairs({ "WEAPON", "ARMOUR", "FLOOR 1 PATH", "STYLE", "TROPHIES" }) do
		SpireTest.eq(text:find(head, 1, true) ~= nil, true, "has " .. head)
	end
	SpireTest.eq(text:find("none found yet", 1, true) ~= nil, true, "no trophy names before they are found")
	for _, l in ipairs(lines) do
		SpireTest.eq(#l <= 90, true, "line fits: " .. l)
	end
	SpireTest.eq(lines[1]:sub(1, 5) == "Next:" or lines[1]:sub(1, 5) == "Reach", true, "the next step comes first")
end)

-- P10: a familiarity bar in the Upgrade tab
SpireTest.add("upgrade view: the familiarity bar fills toward the next level", function()
	SpireTest.eq(SpireUpgrade.famBar(3, 60), "FAMILIARITY [######----] 60% to level 4 (kills with this weapon raise it)", "60%")
	SpireTest.eq(SpireUpgrade.famBar(0, 0):find("%[%-%-%-%-%-%-%-%-%-%-%]") ~= nil, true, "empty bar")
	SpireTest.eq(SpireUpgrade.famBar(10, nil), "FAMILIARITY [##########] 10/10, mastered", "maxed")
end)

-- Party playtest 2026-11-26 (hand-off P1-5): a weapon in the bag grows nothing, and the window now says so
SpireTest.add("upgrade view: a barracks weapon not in hand, or lost, is pointed out", function()
	local w = weapon(1)
	w.held = false
	local text = table.concat(SpireUpgrade.lines(base({ level = 12, weapon = w, style = { stageName = "Vanguard Mastery", level = 0 } })), "\n")
	SpireTest.eq(text:find("not in your hand", 1, true) ~= nil, true, "weapon line warns: " .. text)
	SpireTest.eq(text:find("Mastery only grows while you hold", 1, true) ~= nil, true, "style line warns")
	w.held = true
	text = table.concat(SpireUpgrade.lines(base({ level = 12, weapon = w, style = { stageName = "Vanguard Mastery", level = 2 } })), "\n")
	SpireTest.eq(text:find("not in your hand", 1, true), nil, "held: no warning")
	SpireTest.eq(text:find("Mastery only grows", 1, true), nil, "held: no style warning")
	text = table.concat(SpireUpgrade.lines(base({ level = 21, weaponLost = true })), "\n")
	SpireTest.eq(text:find("Garrick can {replace} it", 1, true) ~= nil, true, "lost weapon: where to replace it")
end)

-- AR3: the window lists each ladder of your class with the next rung and where it comes from
SpireTest.add("upgrade: a level 20 of each class sees the next rung of its ladders and where it comes from", function()
	local function find(voc, title)
		for _, g in ipairs(SpireUpgrade.ladder(voc, 20)) do
			if g.title == title then
				return g
			end
		end
	end
	local sw = find(4, "SWORDS")
	SpireTest.eq(sw and sw.next and sw.next.name, "spike sword", "a Vanguard's next sword is the spike sword")
	SpireTest.eq(sw.next.where:find("Dropped by", 1, true) ~= nil, true, "with where it drops: " .. sw.next.where)
	local th = find(3, "THROWN")
	SpireTest.eq(th and th.next and th.next.name, "royal spear", "a Ranger's next thrown weapon is the royal spear")
	local wd = find(1, "WANDS")
	SpireTest.eq(wd and wd.next and wd.next.name, "wand of draconia", "an Arcanist's next wand")
	local rd = find(2, "RODS")
	SpireTest.eq(rd and rd.next and rd.next.name, "northwind rod", "a Mystic's next rod")
	SpireTest.eq(find(1, "SWORDS"), nil, "no swords on a caster's page")
	local bw = find(3, "BOWS")
	SpireTest.eq(bw.now and bw.now.name, "Copsewood Bow", "a level 20 Ranger's best bow is its rare named bow, a rung above our own ashwood longbow at the same level (AR5)")
	local at19
	for _, g in ipairs(SpireUpgrade.ladder(3, 19)) do
		if g.title == "BOWS" then
			at19 = g
		end
	end
	SpireTest.eq(at19 and at19.next and at19.next.name, "ashwood longbow", "at level 19 the next bow is our own ashwood longbow, a real item")
	SpireTest.eq(bw.next and bw.next.name, "hawkline recurve", "and the next is the hawkline recurve")
	local lines = SpireUpgrade.ladderLines(3, 20)
	local joined = table.concat(lines, "\n")
	SpireTest.eq(joined:find("coming soon", 1, true), nil, "nothing is coming soon any more")
	SpireTest.eq(joined:find("Deadeye Sorrel", 1, true) ~= nil, true, "the recurve says who drops it")
end)

SpireTest.add("upgrade: the window's ladder section reaches the Journal for a real character's view", function()
	local v = base({ level = 20, voc = 4 })
	local L = SpireUpgrade.lines(v)
	local seen = false
	for _, l in ipairs(L) do
		seen = seen or l:find("YOUR LADDERS", 1, true) ~= nil
	end
	SpireTest.eq(seen, true, "the section is there")
	local none = SpireUpgrade.lines(base({ level = 1, voc = 0 }))
	for _, l in ipairs(none) do
		SpireTest.eq(l:find("YOUR LADDERS", 1, true), nil, "no section before a class is chosen")
	end
end)


SpireTest.add("upgrade: Floor 2's rungs show once Floor 2 is open (AR4)", function()
	local function find(voc, level, title, maxFloor)
		for _, g in ipairs(SpireUpgrade.ladder(voc, level, nil, maxFloor)) do
			if g.title == title then
				return g
			end
		end
	end
	local sw = find(4, 50, "SWORDS", 2)
	SpireTest.eq(sw and sw.now and sw.now.name, "crimson sword", "a level 50 Vanguard's best sword on Floor 2")
	SpireTest.eq(sw.next and sw.next.name, "relic sword", "and the next")
	local closed = find(4, 50, "SWORDS", 1)
	SpireTest.eq(closed.next, nil, "with Floor 2 closed, Floor 1's top is the end")
	local wd = find(1, 36, "WANDS", 2)
	SpireTest.eq(wd and wd.next and wd.next.name, "wand of starstorm", "a level 36 Arcanist's next wand")
end)
