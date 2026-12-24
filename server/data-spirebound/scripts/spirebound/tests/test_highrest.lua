-- HL5: Highrest's people and the Herd Road (lib/spirebound/highrest.lua, highrest_people.lua, highrest_quests.lua)
SpireTest.add("highrest: the Herd Road has eight chapters in order, each with a log line for every step and state", function()
	local HR = SpireHighrest
	SpireTest.eq(#HR.CHAPTERS, 8, "eight chapters")
	local last = 0
	for i, q in ipairs(HR.CHAPTERS) do
		SpireTest.eq(q.giver, "Elder Odila", q.id .. " from Elder Odila")
		SpireTest.eq(q.floor, 2, q.id .. " is Floor 2's")
		SpireTest.eq(q.minLevel >= last and q.minLevel >= 35 and q.minLevel <= 60, true, q.id .. " level in Floor 2's band, never going down")
		last = q.minLevel
		if i > 1 then
			SpireTest.eq(q.requires, HR.CHAPTERS[i - 1].id, q.id .. " needs the chapter before")
		end
		SpireTest.eq((q.reward.exp or 0) > 0 and (q.reward.gold or 0) > 0, true, q.id .. " pays (from the Floor 2 economy)")
		for n = 0, #q.steps - 1 do
			local line = SpireQuests.logText(q, 1, SpireFirstClimb.encode(n, 1))
			SpireTest.eq(type(line) == "string" and #line > 20 and not line:find("%%"), true, q.id .. " step " .. n .. " log line")
		end
		for _, st in ipairs({ -1, 2, 3 }) do
			local line = SpireQuests.logText(q, st, 0)
			SpireTest.eq(line ~= nil and line ~= "", true, q.id .. " state " .. st)
		end
		SpireTest.eq(SpireQuests.get(q.id) == q, true, q.id .. " is in the quest list (so the quest log shows it)")
		for _, s in ipairs(q.steps) do
			if s.record then
				SpireTest.eq(HR.record(s.record) ~= nil, true, q.id .. ": record " .. s.record .. " exists")
			end
			if s.object then
				SpireTest.eq(HR.OBJECTS[s.object] ~= nil, true, q.id .. ": object " .. s.object .. " exists")
			end
			if s.npc then
				SpireTest.eq(HR.PEOPLE[s.npc] ~= nil, true, q.id .. ": " .. s.npc .. " is a Highrest person")
			end
		end
	end
	SpireTest.eq(HR.CHAPTERS[8].reward.title, "Walker of the Herd Road", "the title at the end")
	SpireTest.eq(HR.CHOICES.rest.title ~= HR.CHOICES.moot.title, true, "two different titles for chapter 4")
end)

SpireTest.add("highrest: the Floor 2 perk waits at the end of the Herd Road, and the old Floor 2 quests are jobs", function()
	local last = SpireHighrest.CHAPTERS[8]
	local fake = { getStorageValue = function(self, k) return k == last.storage and 3 or -1 end }
	SpireTest.eq(SpireQuests.floorStoryDone(fake, 2), true, "chapter 8 done: the perk")
	local fake2 = { getStorageValue = function(self, k) return k == last.storage and 1 or 3 end }
	SpireTest.eq(SpireQuests.floorStoryDone(fake2, 2), false, "everything else done but not chapter 8: no perk")
	SpireTest.eq(#(SpireQuests.PERKS[2] or {}), 2, "a choice of two")
	for _, q in ipairs(SpireQuests.list) do
		if q.floor == 2 and q.kind ~= "herd" then
			SpireTest.eq(q.side, true, q.id .. " is a side quest (does not hold back the perk)")
		end
	end
end)

SpireTest.add("highrest: every Floor 2 quest giver is a named Highrest person who can be found", function()
	local givers = {}
	for _, q in ipairs(SpireQuests.list) do
		if q.floor == 2 and q.giver ~= "Bounty Warden Cass" then -- (FB22: The Long Reach is hunted on Floor 2, its giver stands in Hearthgate)
			givers[q.giver] = true
		end
	end
	for g in pairs(givers) do
		local p = SpireHighrest.PEOPLE[g]
		SpireTest.eq(p ~= nil and p.giver == true, true, g .. " is a Highrest quest giver")
		SpireTest.eq(g:find(" of Highrest", 1, true) == nil, true, g .. " has a name of their own")
		SpireTest.eq(SpireQuests.WHERE[g] ~= nil, true, g .. " has a place")
		local pos = SpireQuests.giverPos(g)
		SpireTest.eq(pos ~= nil, true, g .. " stands somewhere")
		SpireTest.eq(SpireQuests.whereText(g):find("temple", 1, true) ~= nil, true, g .. ": the directions name Highrest's temple")
	end
	for old in pairs(SpireHighrest.RENAMED) do
		SpireTest.eq(Npc(old) == nil, true, "nobody called " .. old .. " stands in the world")
	end
end)

SpireTest.add("highrest: every person stands in the world, and the Herd Road's objects lie where they should", function()
	if not WorldPoints.f2_temple then
		return
	end
	for name, p in pairs(SpireHighrest.PEOPLE) do
		local npc = Npc(name)
		SpireTest.eq(npc ~= nil, true, name .. " stands in the world")
		if npc and p.point then
			local w, at = WorldPoints[p.point], npc:getPosition()
			SpireTest.eq(math.max(math.abs(w.x - at.x), math.abs(w.y - at.y)) <= 2 and w.z == at.z, true, name .. " at their spot (" .. p.point .. ")")
		end
		local at = npc and npc:getPosition()
		if p.inTown ~= false and at then -- inside Highrest (maps/highrest_plan.py TOWN: 90 x 70 tiles from 2105, 1210)
			SpireTest.eq(at.x >= 2105 and at.x < 2195 and at.y >= 1210 and at.y < 1280, true, name .. " stands in Highrest")
		end
	end
	for key in pairs(SpireHighrest.OBJECTS) do
		local at = SpireHighrest.placed[key]
		SpireTest.eq(at ~= nil, true, "the " .. key .. " is in the world")
		if at then
			local item = Tile(at) and Tile(at):getItemById(SpireHighrest.OBJECTS[key].item)
			SpireTest.eq(item ~= nil and item:getActionId() == SpireHighrest.AID[key], true, "the " .. key .. " can be used")
			-- the riddle rule (DESIGN 8.1): the story never leads anyone onto a secret
			for i = 1, 12 do
				local s = WorldPoints["f2_secret_" .. i]
				if s and s.z == at.z then
					SpireTest.eq(math.max(math.abs(s.x - at.x), math.abs(s.y - at.y)) >= SpireHighrest.SECRET_GAP, true, "the " .. key .. " is not on secret " .. i)
				end
			end
		end
	end
end)

SpireTest.add("highrest: people answer the First Climb and the Highlands in their own words", function()
	local said
	local handler = { say = function(self, text) said = text end }
	local store = { get = function() end, set = function() end }
	local fakePlayer = { getId = function() return 1 end, getLevel = function() return 40 end,
		getStorageValue = function() return -1 end, kv = function() return { scoped = function() return store end } end }
	local lines = {}
	for name, p in pairs(SpireHighrest.PEOPLE) do
		SpireTest.eq(#p.climb > 30 and #p.highlands > 30 and #p.job > 20, true, name .. " has lines of their own")
		SpireTest.eq(lines[p.climb] == nil and lines[p.highlands] == nil, true, name .. "'s lines are not someone else's")
		lines[p.climb], lines[p.highlands] = true, true
		if not p.giver and not p.gear and not p.craft then
			said = nil
			SpireHighrest.talk(nil, handler, fakePlayer, "highlands", name)
			SpireTest.eq(said, p.highlands, name .. " answers 'highlands'")
		end
	end
end)
