-- "Know Your Town", the new climber's walk round Hearthgate, and Doorwarden Elka's room (Jay, 2026-12-28).
local T = SpireTownTour

SpireTest.add("tour: every stop is a real NPC on the map, the taskmaster is the last", function()
	local homes = SpireNpcPick.homes()
	for _, s in ipairs(T.STOPS) do
		SpireTest.eq(homes[s.name] ~= nil, true, s.name .. " stands somewhere")
		SpireTest.eq(s.next:find(s.name, 1, true) ~= nil, true, s.name .. "'s line names them")
	end
	SpireTest.eq(homes[T.ELKA] ~= nil, true, "Elka stands in her room")
	SpireTest.eq(T.STOPS[#T.STOPS].name, T.LAST, "Rhen is last (Jay)")
	SpireTest.eq(SpireTasks.get(T.TASK).monster, "Field Rat", "the task is the Ratwarren's")
end)

SpireTest.add("tour: any order counts, each stop once, Rhen waits for the rest", function()
	local mask = T.see(T.see(0, 3), 1)
	SpireTest.eq(T.count(mask), 2, "two seen")
	SpireTest.eq(T.see(mask, 3), mask, "the same one twice is still one")
	SpireTest.eq(T.nextStop(mask), 2, "the first one missed is next")
	SpireTest.eq(T.onlyLastLeft(mask), false, "Rhen waits")
	for i = 1, #T.STOPS - 1 do
		mask = T.see(mask, i)
	end
	SpireTest.eq(T.onlyLastLeft(mask), true, "all but Rhen")
	SpireTest.eq(T.nextStop(mask), #T.STOPS, "Rhen is next")
	SpireTest.eq(T.nextStop(T.see(mask, #T.STOPS)), nil, "all seen")
	SpireTest.eq(T.nextStop(-1), 1, "a storage never set reads as nobody seen")
	SpireTest.eq(T.stepLine(0):sub(1, 29), "Tour of Hearthgate: 0 of 10. ", "the quest log counts")
end)

SpireTest.add("tour: the room after Bramblejaw has its portal and holds who arrives; the hooks are on", function()
	local p = WorldPoints.welcome_exit
	local tile = p and Tile(Position(p.x, p.y, p.z))
	SpireTest.eq(tile ~= nil and tile:getItemById(1949) ~= nil, true, "the blue portal up")
	SpireTest.eq(T.inRoom(WorldPoints.welcome_arrival), true, "the arrival is in the room")
	SpireTest.eq(T.inRoom(WorldPoints.proving_arrival), false, "the hall is not the room")
	SpireTest.eq(T.installed, true, "greetings pass through the tour")
	SpireTest.eq(T.elka ~= nil, true, "Elka can speak first")
	SpireTest.eq(SpireQuests.available(T.quest(), -1, {}), false, "no giver offers it as an ordinary quest")
end)

SpireTest.add("tour: every line has its Portuguese and Spanish", function()
	local lines = { T.NOT_YET, T.BUSY, T.DIRECTIONS, T.DONE, T.STARTED, T.LOG_LAST, T.stepLine(0) }
	for _, s in ipairs(T.STOPS) do
		table.insert(lines, s.say)
		table.insert(lines, s.next)
	end
	for _, lang in ipairs({ "pt", "es" }) do
		for _, l in ipairs(lines) do
			SpireTest.eq(SpireI18n.translate(lang, l) ~= l, true, lang .. ": " .. l:sub(1, 60))
		end
	end
end)

SpireTest.add("tasks: every kill says how many are left", function()
	SpireTest.eq(SpireTasks.killLine("Field Rat", 12, 75), "Field Rat task: 12 of 75, 63 left.", "the count after a kill")
	SpireTest.eq(SpireTasks.killLine("Field Rat", 74, 75), "Field Rat task: 74 of 75, 1 left.", "the last but one")
end)
