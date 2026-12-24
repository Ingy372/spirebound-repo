-- FB22: the Challenge's long reach (Jay, 2026-12-24: "it can have a quest that has an upgrade that challenges all npcs in
-- a 7x7 at a certain point"). Rule checks, and the quest talked through the quest code as Bounty Warden Cass does. The
-- real path (the real NPC in Hearthgate, the real cast with monsters laid out) is played in a client with
-- "/rv chquest", "/rv spset reach" and "/rv spheld" (scripts/spirebound/dev_review.lua).
local function row(name)
	for _, r in ipairs(SpireSpells.list) do
		if r.name == name then
			return r
		end
	end
end

SpireTest.add("Long Reach: the upgrade widens Challenge from the 3x3 to the 7x7 and changes nothing else", function()
	local r = row("Challenge")
	SpireTest.eq(SpireSpells.challengeReach(r, false), 1, "before the quest: the 3x3")
	SpireTest.eq(SpireSpells.challengeReach(r, true), 3, "after the quest: the 7x7")
	SpireTest.eq(SpireQuests.CHALLENGE_REACH * 2 + 1, 7, "seven tiles across")
	SpireTest.eq(r.mana, 30, "mana unchanged")
	SpireTest.eq(r.cd, 2, "cooldown unchanged")
	SpireTest.eq(r.hold, SpireSpells.TAUNT_HOLD, "hold unchanged")
	local bearer = { radius = 3 }
	SpireTest.eq(SpireSpells.challengeReach(bearer, true), 3, "a wider taunt is never narrowed")
end)

SpireTest.add("Long Reach: three steps from Bounty Warden Cass, for a Vanguard of level 35 who has reached Floor 2", function()
	local ids = { "ch_1", "ch_2", "ch_3" }
	local seenGrounds = {}
	for i, id in ipairs(ids) do
		local q = SpireQuests.get(id)
		SpireTest.eq(q ~= nil, true, id .. " exists")
		SpireTest.eq(q.giver, "Bounty Warden Cass", id .. ": from the Bounty Warden")
		SpireTest.eq(q.vocation, 4, id .. ": Vanguards only")
		SpireTest.eq(q.minLevel, 35, id .. ": level 35")
		SpireTest.eq(q.floor, 2, id .. ": a Floor 2 quest in the Journal")
		SpireTest.eq(MonsterType(q.target) ~= nil, true, id .. ": " .. q.target .. " is a real monster")
		SpireTest.eq(q.requires, i > 1 and ids[i - 1] or nil, id .. ": in order")
		seenGrounds[q.target] = true
		local none = {}
		SpireTest.eq(SpireQuests.available(q, -1, i > 1 and { [ids[i - 1]] = true } or none, { vocation = 4, level = 35, reached = 2 }), true, id .. ": open to a level 35 Vanguard on Floor 2")
		SpireTest.eq(SpireQuests.available(q, -1, { ch_1 = true, ch_2 = true }, { vocation = 4, level = 34, reached = 2 }), false, id .. ": hidden at level 34")
		SpireTest.eq(SpireQuests.available(q, -1, { ch_1 = true, ch_2 = true }, { vocation = 3, level = 60, reached = 2 }), false, id .. ": hidden from a Ranger")
		SpireTest.eq(SpireQuests.available(q, -1, { ch_1 = true, ch_2 = true }, { vocation = 4, level = 60, reached = 1 }), false, id .. ": hidden before Floor 2 is reached")
	end
	local elite = false
	for _, e in ipairs(SpireFloor2Data.elites) do
		elite = elite or e.name == SpireQuests.get("ch_3").target
	end
	SpireTest.eq(elite, true, "the last step is one of Floor 2's elites")
	SpireTest.eq(SpireQuests.get("ch_1").target ~= SpireQuests.get("ch_2").target, true, "two different grounds' monsters first")
	SpireTest.eq(SpireQuests.get("ch_3").reward.challenge, true, "the last step pays the long reach")
	local cass = Npc("Bounty Warden Cass")
	local want = SpireQuests.giverPos("Bounty Warden Cass")
	SpireTest.eq(cass ~= nil and want ~= nil and cass:getPosition():getDistance(want) <= 2, true, "Cass stands where the Journal says")
end)

SpireTest.add("Long Reach: asked for, hunted and reported through the quest talk, the reach arrives with the last report", function()
	local st, told = {}, {}
	local p = {
		getId = function() return 424243 end,
		getStorageValue = function(_, k) return st[k] or -1 end,
		setStorageValue = function(_, k, v) st[k] = v end,
		addMoney = function() end,
		addExperience = function() end,
		getLevel = function() return 35 end,
		getVocation = function() return { getBaseId = function() return 4 end } end,
		getPosition = function() return WorldPoints.f2_temple end,
		kv = function() return { scoped = function() return { set = function() end, get = function() end } end } end,
		sendTextMessage = function(_, _, text) table.insert(told, text) end,
	}
	local said
	local handler = { say = function(_, text) said = text end }
	local giver = "Bounty Warden Cass"
	local oldGold, oldMark, oldAdd = SpireQuests.payGold, SpireQuests.markGivers, SpireChronicle.add
	SpireQuests.payGold, SpireQuests.markGivers, SpireChronicle.add = function() end, function() end, function() end
	local ok, err = pcall(function()
		SpireTest.eq(SpireQuests.hasChallengeReach(p), false, "no reach before the quest")
		for i = 1, 3 do
			local q = SpireQuests.get("ch_" .. i)
			SpireQuests.talk(nil, handler, p, "quest", giver)
			SpireTest.eq(said:find(q.offer, 1, true) ~= nil, true, "step " .. i .. " is offered")
			SpireQuests.talk(nil, handler, p, "yes", giver)
			SpireTest.eq(SpireQuests.state(p, q), 1, "step " .. i .. " is taken")
			SpireQuests.talk(nil, handler, p, "report", giver)
			SpireTest.eq(said:find("Not done yet", 1, true) ~= nil, true, "step " .. i .. ": no report before the kills")
			st[q.killStorage] = q.count
			st[q.storage] = 2
			if i == 3 then
				SpireTest.eq(SpireQuests.hasChallengeReach(p), false, "no reach before the last report")
			end
			SpireQuests.talk(nil, handler, p, "report", giver)
			SpireTest.eq(said, q.thanks, "step " .. i .. " is reported")
			SpireTest.eq(SpireQuests.state(p, q), 3, "step " .. i .. " is done")
		end
		SpireTest.eq(SpireQuests.hasChallengeReach(p), true, "the reach is learned")
		SpireTest.eq(told[#told]:find("within 3 steps", 1, true) ~= nil, true, "and the game says so")
		SpireQuests.talk(nil, handler, p, "quest", giver)
		SpireTest.eq(said, "I have no work for you right now.", "nothing is given twice")
	end)
	SpireQuests.payGold, SpireQuests.markGivers, SpireChronicle.add = oldGold, oldMark, oldAdd
	SpireTest.eq(ok, true, "the quest talk ran: " .. tostring(err))
end)

SpireTest.add("Long Reach: a challenge from three steps off holds a boss as it holds any monster", function()
	local spot = WorldPoints.camp_wolf_copse
	local caster = Game.createMonster("Bristle Boar", Position(spot.x, spot.y, spot.z), true, true)
	local boss = Game.createMonster("Gate Hound", Position(spot.x + 3, spot.y, spot.z), true, true)
	SpireTest.eq(caster ~= nil and boss ~= nil, true, "a stand-in caster and a boss three steps off")
	if caster and boss then
		local found = false
		for _, c in ipairs(SpireSpells.around(caster:getPosition(), SpireQuests.CHALLENGE_REACH)) do
			found = found or c == boss
		end
		SpireTest.eq(found, true, "the 7x7 finds the boss three steps off")
		local near = false
		for _, c in ipairs(SpireSpells.around(caster:getPosition(), 1)) do
			near = near or c == boss
		end
		SpireTest.eq(near, false, "the 3x3 does not")
		SpireTest.eq(SpireSpells.challenge(boss, caster, SpireSpells.TAUNT_HOLD), true, "the boss is challenged")
		SpireTest.eq(SpireSpells.challenged[boss:getId()] ~= nil, true, "and held")
		SpireSpells.challenged[boss:getId()] = nil
	end
	if boss then boss:remove() end
	if caster then caster:remove() end
end)
