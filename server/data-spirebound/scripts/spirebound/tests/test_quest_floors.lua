-- Jay, 2026-12-23: "a floor stays hidden until it is unlocked". The Journal's Quests tab listed the quests of every
-- floor as "Available" (seen 2026-12-24 on a Floor 2 character: Floors 3 to 10). A quest of a floor the character has
-- not reached is not open to them, so the Journal, the evening page and the minimap marks never name it. Played in a
-- client too: an ordinary character's Quests tab at Floor 1 and at Floor 2.
SpireTest.add("quests: a quest of a floor the character has not reached is not open to them", function()
	local seen = {}
	for _, q in ipairs(SpireQuests.list) do
		local f = q.floor or 1
		seen[f] = (seen[f] or 0) + 1
		local done = q.requires and { [q.requires] = true } or {}
		local ctx = { vocation = q.vocation or 0, level = 999, hasWeapon = true }
		for reached = 1, 10 do
			ctx.reached = reached
			local open = SpireQuests.available(q, -1, done, ctx)
			if f > reached then
				SpireTest.eq(open, false, q.id .. " (Floor " .. f .. ") is hidden from a character who has reached Floor " .. reached)
			elseif not q.auto and not q.vocation then
				SpireTest.eq(open, true, q.id .. " (Floor " .. f .. ") is open once Floor " .. reached .. " is reached")
			end
		end
	end
	SpireTest.eq((seen[2] or 0) > 0 and (seen[3] or 0) > 0 and (seen[10] or 0) > 0, true, "Floors 2, 3 and 10 have quests to hide")
end)

SpireTest.add("quests: the Journal's Quests tab names no floor above the one reached", function()
	local function tab(reachedFloor)
		local st = {}
		local at = reachedFloor == 2 and WorldPoints.f2_temple or Position(1258, 1271, 7)
		local p = {
			getId = function() return 424244 end,
			getGuid = function() return 424244 end,
			getName = function() return "Stand-in" end,
			getStorageValue = function(_, k) return st[k] or -1 end,
			setStorageValue = function(_, k, v) st[k] = v end,
			getLevel = function() return 60 end,
			getVocation = function() return { getBaseId = function() return 3 end } end,
			getPosition = function() return at end,
			getItemCount = function() return 0 end,
			kv = function() return { scoped = function() return { set = function() end, get = function() end } end } end,
			sendTextMessage = function() end,
		}
		local oldMounts, oldCamp, oldCompany = SpireMounts, SpireCamp, SpireCompany
		SpireMounts, SpireCamp, SpireCompany = nil, nil, nil -- (their lines need a real character; the quest list is what is read)
		local ok, _, lines = pcall(SpireJournal.quests, p)
		SpireMounts, SpireCamp, SpireCompany = oldMounts, oldCamp, oldCompany
		SpireTest.eq(ok, true, "the Quests tab is built for a character who reached Floor " .. reachedFloor .. ": " .. tostring(_))
		local floors = {}
		for _, l in ipairs(ok and lines or {}) do
			local f = tonumber(l:match("^%s*Floor (%d+) %- "))
			if f then
				floors[f] = (floors[f] or 0) + 1
			end
		end
		return floors
	end
	local one = tab(1)
	SpireTest.eq((one[1] or 0) > 0, true, "at Floor 1: Floor 1's quests are listed")
	for f = 2, 10 do
		SpireTest.eq(one[f], nil, "at Floor 1: no quest of Floor " .. f .. " is listed")
	end
	local two = tab(2)
	SpireTest.eq((two[2] or 0) > 0, true, "at Floor 2: Floor 2's quests are listed")
	for f = 3, 10 do
		SpireTest.eq(two[f], nil, "at Floor 2: no quest of Floor " .. f .. " is listed")
	end
end)
