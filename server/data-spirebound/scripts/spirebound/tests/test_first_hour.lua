-- First-hour play (2026-12-23): what a new climber tripped on, kept fixed.

SpireTest.add("first hour: a hunt quest is offered only from the level of the ground its monster lives in", function()
	local pelts = SpireQuests.get("q1_5") -- Pelts for the Hall: twenty Meadow Wolves at Wolf Copse (levels 12-18)
	SpireTest.eq(SpireQuests.levelNeeded(pelts), 12, "Pelts for the Hall needs level 12")
	SpireTest.eq(SpireQuests.available(pelts, -1, {}, { level = 3, vocation = 4 }), false, "not offered at level 3")
	SpireTest.eq(SpireQuests.available(pelts, -1, {}, { level = 12, vocation = 4 }), true, "offered at level 12")
	-- every Floor 1 hunt: never below the lowest ground its monster is hunted in
	for _, q in ipairs(SpireQuests.list) do
		if q.floor == 1 and q.target and not q.auto then
			local lo
			for _, c in ipairs(SpireHunt.camps) do
				for _, m in ipairs(c.monsters) do
					if m == q.target then
						lo = math.min(lo or c.lo, c.lo)
					end
				end
			end
			if lo then
				SpireTest.eq((SpireQuests.levelNeeded(q) or 0) >= lo, true, q.id .. " (" .. q.target .. ") waits for level " .. lo)
			end
		end
	end
end)

SpireTest.add("first hour: a giver with work only for later says the level instead of 'no work'", function()
	local fresh = function() return -1 end
	local later = SpireQuests.nextLevelFor("Hunter Brannoch", fresh, {}, { level = 3, vocation = 4 })
	SpireTest.eq(type(later) == "number" and later > 3 and later <= 12, true, "Brannoch names a level between 4 and 12, got " .. tostring(later))
	SpireTest.eq(SpireQuests.nextLevelFor("Hunter Brannoch", fresh, {}, { level = 99, vocation = 4 }), nil, "nothing to wait for at 99")
	SpireTest.eq(SpireI18n.translate("pt", "I will have work for you at level 12. Come back then."), "Terei trabalho para você no nível 12. Volte nessa hora.", "Portuguese")
	SpireTest.eq(SpireI18n.translate("es", "I will have work for you at level 12. Come back then."), "Tendré trabajo para ti en el nivel 12. Vuelve entonces.", "Spanish")
end)

SpireTest.add("first hour: the arrival in Hearthgate is one short line in the middle, the advice in the Server Log", function()
	local p = { msgs = {} }
	function p:getLevel() return 3 end
	function p:getVocation() return { getBaseId = function() return 4 end } end
	function p:sendTextMessage(kind, m) table.insert(self.msgs, { kind = kind, text = m }) end
	SpireProving.welcome(p)
	local middle, log = {}, {}
	for _, m in ipairs(p.msgs) do
		table.insert(m.kind == MESSAGE_EVENT_ADVANCE and middle or log, m.text)
	end
	SpireTest.eq(#middle, 1, "one line in the middle")
	SpireTest.eq(#middle[1] <= 100, true, "and it is short: " .. middle[1])
	SpireTest.eq(table.concat(log, " "):find("levels", 1, true) ~= nil, true, "the hunting advice goes to the Server Log")
	SpireTest.eq(table.concat(log, " "):find("torch", 1, true) ~= nil, true, "the torch is explained")
	SpireTest.eq(SpireI18n.translate("pt", "Nights are dark outside town: use your torch to light it.") ~= "Nights are dark outside town: use your torch to light it.", true, "the torch line has Portuguese")
end)

SpireTest.add("first hour: a closed gate does not repeat the same hint within a few seconds", function()
	local now = 1000
	SpireTest.eq(SpireTutorial.hintDue(nil, nil, "A", now), true, "the first hint shows")
	SpireTest.eq(SpireTutorial.hintDue(now - 10, "A", "A", now), false, "the same hint 10 s later does not")
	SpireTest.eq(SpireTutorial.hintDue(now - 10, "A", "B", now), true, "a different hint 10 s later does")
	SpireTest.eq(SpireTutorial.hintDue(now - SpireTutorial.HINT_REPEAT, "A", "A", now), true, "the same hint shows again later")
end)

SpireTest.add("first hour: the area label names the hunting ground you stand in", function()
	for _, id in ipairs({ "starter_east", "starter_south" }) do
		local g
		for _, w in ipairs(SpireWilds.grounds) do
			if w.id == id then
				g = w
			end
		end
		local pos = Position(math.floor((g.x1 + g.x2) / 2), math.floor((g.y1 + g.y2) / 2), g.z)
		SpireTest.eq(SpireClient.placeName(pos), g.title, id .. " is labelled " .. g.title)
	end
	SpireTest.eq(SpireClient.placeName(Town(1):getTemplePosition()), Floors.names[1], "the town keeps the floor's name")
end)

SpireTest.add("first hour: the Registrar's sign-in line is said before the move into the Proving", function()
	local f = io.open(DATA_DIRECTORY .. "/npc/registrar.lua", "r") or io.open("data-spirebound/npc/registrar.lua", "r")
	SpireTest.eq(f ~= nil, true, "registrar.lua found")
	local src = f:read("*a")
	f:close()
	SpireTest.eq(src:find('npcHandler:say(string.format("It is written:', 1, true), nil, "not through the delayed handler")
	local said, moved = src:find("npc:say(written", 1, true), src:find("player:teleportTo(proving", 1, true)
	SpireTest.eq(said ~= nil and moved ~= nil and said < moved, true, "said, then moved")
	SpireTest.eq(src:find("as it always has", 1, true), nil, "the Normal rules read plainly")
end)

SpireTest.add("first hour: a reward that goes to the Store Inbox says how to open it, and how to change gold up", function()
	local function fake(gold)
		local p = { msgs = {} }
		function p:sendTextMessage(_, m) table.insert(self.msgs, m) end
		function p:getItemCount(id) return id == ITEM_GOLD_COIN and gold or 0 end
		return p
	end
	local rich = fake(700)
	SpireGive.inboxNote(rich, "Average Hearthguard Sword")
	local all = table.concat(rich.msgs, " | ")
	SpireTest.eq(all:find("Average Hearthguard Sword", 1, true) ~= nil, true, "names the item")
	SpireTest.eq(all:find("purse button", 1, true) ~= nil, true, "says how to open the Store Inbox")
	SpireTest.eq(all:find("platinum", 1, true) ~= nil, true, "a backpack of gold: says how to change it up")
	local poor = fake(30)
	SpireGive.inboxNote(poor)
	SpireTest.eq(#poor.msgs, 1, "little gold: only the how-to-open line")
	SpireTest.eq(SpireI18n.translate("pt", SpireGive.INBOX_HOW) ~= SpireGive.INBOX_HOW, true, "the how-to line has Portuguese")
	SpireTest.eq(SpireI18n.translate("es", SpireGive.GOLD_HOW) ~= SpireGive.GOLD_HOW, true, "the gold line has Spanish")
end)

SpireTest.add("first hour: Captain Dorrow's weapon reply is short, and 'quest' during the choice asks for the weapon first", function()
	for _, where in ipairs({ "hand", "bag", "inbox" }) do
		SpireTest.eq(#SpireGear.whereLine(where) <= 60, true, "short where-line for " .. where)
	end
	local said = {}
	local handler = { say = function(_, text) table.insert(said, text) end }
	local store = { get = function() return nil end, set = function() end }
	local p = { msgs = {} }
	function p:getId() return 990777 end
	function p:getLevel() return 10 end
	function p:getVocation() return { getBaseId = function() return 4 end } end
	function p:kv() return { scoped = function() return store end } end
	function p:sendTextMessage(_, m) table.insert(self.msgs, m) end
	SpireGear.dorrowTalk(nil, handler, p, "weapon")
	SpireTest.eq((said[1] or ""):find("Which kind", 1, true) ~= nil, true, "he asks which kind: " .. tostring(said[1]))
	SpireTest.eq(#(said[1] or "") <= 110, true, "in a short line")
	SpireGear.dorrowTalk(nil, handler, p, "quest")
	SpireTest.eq((said[2] or ""):find("Pick your weapon first", 1, true) ~= nil, true, "quest during the choice: " .. tostring(said[2]))
	SpireTest.eq(SpireI18n.translate("pt", said[2]) ~= said[2], true, "and it has Portuguese")
	SpireGear.dorrowTalk(nil, handler, p, "bye") -- no family said: the choice stays open; clear it for other tests
	SpireCleanup.run(990777)
end)
