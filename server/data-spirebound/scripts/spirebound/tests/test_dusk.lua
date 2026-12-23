-- Floor 1's last levels: Dusk writs, the Dusk elites, the band's tasks and "After the Last Page"
-- (lib/spirebound/dusk.lua, scripts/spirebound/dusk.lua). Real monsters on the real map, through the game's own code.
local K = SpireDusk
local D = SpireDuskData

local nextGuid = 970100
local function fakePlayer(pos, tag, level)
	nextGuid = nextGuid + 1
	local store = { scoped = function(_, name) return kv.scoped("spiretest-dusk-" .. tag .. "-" .. name) end }
	local storage = {}
	local p = { msgs = {}, exp = 0, guid = nextGuid, money = 100000 }
	function p:getGuid() return self.guid end
	function p:getId() return self.guid end
	function p:getName() return "Dusk Tester " .. tag end
	function p:getLevel() return level or 33 end
	function p:getParty() return nil end
	function p:getPosition() return pos end
	function p:kv() return store end
	function p:addExperience(n) self.exp = self.exp + n return true end
	function p:sendTextMessage(_, m) table.insert(self.msgs, m) end
	function p:sendCancelMessage(m) table.insert(self.msgs, m) end
	function p:getStorageValue(k) return storage[k] or -1 end
	function p:setStorageValue(k, v) storage[k] = v end
	function p:removeMoneyBank(n) if self.money >= n then self.money = self.money - n return true end return false end
	function p:addItemEx() return RETURNVALUE_NOERROR end
	function p:isPlayer() return true end
	return p
end

local function wipe(p)
	for _, name in ipairs({ K.KV, "spirebound-tasks", "spirebound-titles" }) do
		local s = p:kv():scoped(name)
		for _, key in ipairs({ "writ", "last", "marks", "week", "weekMarks", "weekPaid", "active", "kills", "points",
			"e2_linnet_seen", "e3_watch_seen", "Duskwalker" }) do
			s:remove(key)
		end
	end
end

-- a spot well inside a ground, past its gate's quiet band
local function deepSpot(gid)
	local g = SpireRoamers.ground(gid)
	local gate = WorldPoints["gate_" .. gid]
	local best, bestD
	for _, s in ipairs(g and g.spots or {}) do
		local pos = Position(s.x, s.y, s.z)
		local d = gate and math.max(math.abs(s.x - gate.x), math.abs(s.y - gate.y)) or 99
		if K.pastGate(pos, gate) and SpireRoamers.groundAt(pos) == gid and (not bestD or d > bestD) then
			best, bestD = pos, d
		end
	end
	return best
end

local function countIn(gid)
	local g = SpireRoamers.ground(gid)
	local cx, cy = math.floor((g.x1 + g.x2) / 2), math.floor((g.y1 + g.y2) / 2)
	local rx, ry = math.ceil((g.x2 - g.x1) / 2) + 1, math.ceil((g.y2 - g.y1) / 2) + 1
	local n = 0
	for _, c in ipairs(Game.getSpectators(Position(cx, cy, 7), false, false, rx, rx, ry, ry)) do
		if c:isMonster() and SpireRoamers.groundAt(c:getPosition()) == gid then n = n + 1 end
	end
	return n
end

local function cleanup(w)
	if w then
		K.finish(w, "test")
	end
end

SpireTest.add("dusk: eight grounds that exist, each with its elite, trick and numbers from the generator", function()
	SpireTest.eq(#D.order, 8, "eight Dusk grounds")
	local tricks = {}
	for _, gid in ipairs(D.order) do
		local g = D.grounds[gid]
		SpireTest.eq(SpireRoamers.ground(gid) ~= nil, true, gid .. " is a real ground")
		SpireTest.eq(MonsterType(g.elite) ~= nil, true, g.elite .. " is a monster")
		for _, k in ipairs(g.kinds) do
			SpireTest.eq(MonsterType(k) ~= nil, true, k .. " is a monster")
		end
		SpireTest.eq(g.hpTimes > 1 and g.hitTimes > 1 and g.bonusXp > 0, true, gid .. " is harder and pays more")
		SpireTest.eq(tricks[g.trick], nil, gid .. "'s trick is its own")
		tricks[g.trick] = true
		SpireTest.eq(deepSpot(gid) ~= nil, true, gid .. " has a spot past its gate")
	end
	SpireTest.eq(K.matchGround("wolf copse"), "wolf_copse", "a ground by name")
	SpireTest.eq(K.matchGround("The Bandit Road"), "bandit_road", "with 'the'")
	SpireTest.eq(K.matchGround("quarry"), "old_quarry", "by part of its name")
	SpireTest.eq(K.matchGround("no"), nil, "a short word is not a ground")
end)

SpireTest.add("dusk: who may buy a writ, the weekly track, the titles and the party share", function()
	SpireTest.eq((K.canBuy(29, nil, false, 1000)), false, "level 29: no")
	SpireTest.eq((K.canBuy(30, nil, false, 1000)), true, "level 30: yes")
	SpireTest.eq((K.canBuy(33, 1000, false, 1000 + D.cooldown - 60)), false, "once a day")
	SpireTest.eq((K.canBuy(33, 1000, false, 1000 + D.cooldown)), true, "the next day")
	SpireTest.eq((K.canBuy(33, nil, true, 1000)), false, "not while holding one")
	SpireTest.eq(#K.weekSteps(2, 0), 0, "two Marks: nothing yet")
	SpireTest.eq(K.weekSteps(3, 0)[1], 1, "three Marks: the first step")
	SpireTest.eq(#K.weekSteps(6, 1), 1, "six Marks after the first was paid: the second")
	SpireTest.eq(K.markTitle(9), nil, "no title at 9")
	SpireTest.eq(K.markTitle(10), "Duskwalker", "Duskwalker at 10")
	SpireTest.eq(K.markTitle(30), "Warden of the Dusk", "Warden of the Dusk at 30")
	SpireTest.eq(K.bonusShare(100, 5, 1), 500, "alone: all of it, times the stage")
	SpireTest.eq(K.bonusShare(100, 5, 4), 150, "a party of four: a fifth more, shared")
	SpireTest.eq(K.stageFor(33), getRateFromTable(experienceStages, 33, 1), "the bonus uses the real stage (it was 1 on Canary)")
	SpireTest.eq(K.stageFor(33) > 1, true, "level 33 is above stage 1")
	SpireTest.eq(K.packRoom(5, D.grounds.old_quarry), 0, "the Quarry's cap of five")
	SpireTest.eq(K.packRoom(0, D.grounds.wolf_copse), 4, "a full wolf pack")
end)

SpireTest.add("dusk: Reyne sells a writ through her talk, and the packs come out past the gate with the ground's own kinds", function()
	local spot = deepSpot("wolf_copse")
	local p = fakePlayer(spot, "reyne", 31)
	wipe(p)
	local said = {}
	local handler = { say = function(_, text) table.insert(said, text) end }
	SpireTest.eq(K.writTalk(nil, handler, p, "dusk"), true, "'dusk' is heard")
	SpireTest.eq(said[#said]:find("Which ground", 1, true) ~= nil, true, "she asks which ground")
	SpireTest.eq(K.writTalk(nil, handler, p, "wolf copse"), true, "a ground is heard")
	SpireTest.eq(said[#said]:find("Duskfang", 1, true) ~= nil, true, "she names the elite")
	SpireTest.eq(K.writTalk(nil, handler, p, "yes"), true, "yes buys it")
	local w = K.active[p:getGuid()]
	SpireTest.eq(w ~= nil and w.ground, "wolf_copse", "the writ is running")
	SpireTest.eq(p.money, 100000 - D.fee, "the fee was paid")
	SpireTest.eq(K.writTalk(nil, handler, p, "dusk"), true, "asked again")
	SpireTest.eq(said[#said]:find("Dusk writ: Wolf Copse", 1, true) ~= nil, true, "she gives the writ's status")
	local made = K.spawnPack(w, p)
	SpireTest.eq(made >= 2, true, "a pack came out (" .. made .. ")")
	local gate = WorldPoints.gate_wolf_copse
	for cid in pairs(w.spawned) do
		local m = Creature(cid)
		local pos = m:getPosition()
		SpireTest.eq(SpireRoamers.groundAt(pos), "wolf_copse", "inside Wolf Copse")
		SpireTest.eq(K.pastGate(pos, gate), true, "past the gate's quiet band")
		SpireTest.eq(table.contains(D.grounds.wolf_copse.kinds, m:getName()), true, "one of the ground's own kinds")
		SpireTest.eq(m:getMaxHealth() > MonsterType(m:getName()):maxHealth(), true, "more health than usual")
		SpireTest.eq(K.tag[cid] ~= nil, true, "tagged for the writ")
	end
	SpireTest.eq(K.spawnPack(w, p) <= D.grounds.wolf_copse.alive - made, true, "never more than the cap")
	cleanup(w)
	SpireTest.eq(K.active[p:getGuid()], nil, "the writ ended")
	wipe(p)
end)

SpireTest.add("dusk: a Dusk kill pays extra, hits harder, counts the band's task; the elite comes and pays a Mark", function()
	local spot = deepSpot("old_quarry")
	local p = fakePlayer(spot, "kill", 33)
	wipe(p)
	local before = countIn("old_quarry")
	local w = K.start(p, "old_quarry")
	-- the band's task, taken at Taskmaster Rhen's
	local rhen = Npc("Taskmaster Rhen")
	SpireTest.eq(rhen ~= nil, true, "Taskmaster Rhen is on the map")
	local near = fakePlayer(Position(rhen:getPosition().x, rhen:getPosition().y + 1, rhen:getPosition().z), "kill", 33)
	near.guid = p.guid
	local low = fakePlayer(Position(rhen:getPosition().x, rhen:getPosition().y + 1, rhen:getPosition().z), "low", 29)
	SpireTest.eq((SpireTasks.take(low, "t1_dusk")), false, "level 29 may not take the Dusk task")
	SpireTest.eq((SpireTasks.take(near, "t1_dusk")), true, "level 33 may")
	-- a real Dusk monster, killed through the kill counter
	local m = K.spawnOne(w, "Ruin Sentinel", spot, false)
	SpireTest.eq(m ~= nil, true, "a Dusk sentinel")
	local expBefore = p.exp
	K.onKill(p, m)
	SpireTest.eq(p.exp > expBefore, true, "extra experience on a Dusk kill")
	SpireTest.eq(SpireTasks.scope(p):get("kills"), 1, "the Dusk task counted it")
	SpireTest.eq(w.kills, 1, "the writ counted it")
	-- harder hits: the player's damage event scales a Dusk monster's hit
	local victim = { addCondition = function() end, getPosition = function() return spot end,
		isPlayer = function() return true end, getGuid = function() return p.guid end, getParty = function() return nil end }
	local dmg = K.hitEvent(victim, m, -100, COMBAT_PHYSICALDAMAGE, 0, COMBAT_NONE, ORIGIN_MELEE)
	SpireTest.eq(dmg, math.floor(-100 * D.grounds.old_quarry.hitTimes), "a Dusk hit is harder")
	local plain = Game.createMonster("Ruin Sentinel", spot, true, false)
	SpireTest.eq(K.hitEvent(victim, plain, -100, COMBAT_PHYSICALDAMAGE, 0, COMBAT_NONE, ORIGIN_MELEE), -100, "an ordinary one is not")
	plain:remove()
	m:remove()
	-- the 30th kill brings the elite out
	w.kills = D.eliteAfter - 1
	local last = K.spawnOne(w, "Ruin Archer", spot, false)
	K.onKill(p, last)
	SpireTest.eq(w.eliteOut, true, "the elite came out after " .. D.eliteAfter .. " kills")
	local elite
	for cid in pairs(w.spawned) do
		if K.tag[cid] and K.tag[cid].elite then elite = Creature(cid) end
	end
	SpireTest.eq(elite ~= nil and elite:getName(), "The Grey Foreman", "the Quarry's Dusk elite")
	SpireTest.eq(SpireRoamers.groundAt(elite:getPosition()), "old_quarry", "inside the Quarry")
	K.onKill(p, elite)
	local total, week = K.marks(p)
	SpireTest.eq(total, 1, "a Dusk Mark")
	SpireTest.eq(week, 1, "this week's first")
	SpireTest.eq(w.eliteDead, true, "the writ is done")
	SpireTest.eq(w.untilTime <= os.time() + 60, true, "it ends a minute later")
	if last then last:remove() end
	cleanup(w)
	SpireTest.eq(countIn("old_quarry"), before, "every test monster is gone again")
	SpireTasks.scope(p):remove("active")
	wipe(p)
	wipe(low)
end)

SpireTest.add("dusk: 'After the Last Page' opens after The First Climb at 31, 33, 35 and walks its steps", function()
	local e1, e2, e3 = K.errand("e1_shadow"), K.errand("e2_linnet"), K.errand("e3_watch")
	SpireTest.eq(e1 and e2 and e3 and true, true, "three quests in the list (the quest log shows them)")
	SpireTest.eq(e1.minLevel, 31, "the first at 31")
	SpireTest.eq(e3.minLevel, 35, "the last at 35")
	SpireTest.eq(e1.requires, "fc8", "after The First Climb")
	SpireTest.eq(e3.reportTo, "Quartermaster Reyne", "the last ends at the Stair Camp")
	for _, q in ipairs({ e1, e2, e3 }) do
		for n = 0, #q.steps - 1 do
			local line = SpireQuests.logText(q, 1, K.encode(n, 1))
			SpireTest.eq(type(line) == "string" and #line > 20 and not line:find("%%"), true, q.id .. " step " .. n)
		end
	end
	local ctx = { level = 31, vocation = 1 }
	SpireTest.eq(SpireQuests.available(e1, -1, { fc8 = true }, ctx), true, "open at 31 after chapter 8")
	SpireTest.eq(SpireQuests.available(e1, -1, {}, ctx), false, "not before chapter 8")
	SpireTest.eq(SpireQuests.available(e2, -1, { fc8 = true, e1_shadow = true }, ctx), false, "the second waits for 33")
	-- walk them on a stand-in
	local p = fakePlayer(deepSpot("fallen_bastion"), "story", 35)
	wipe(p)
	p:setStorageValue(e1.storage, 1)
	K.errandEvent(p, "writ", "wolf_copse")
	K.errandEvent(p, "mark", "wolf_copse")
	SpireTest.eq(p:getStorageValue(e1.storage), 2, "The Long Shadow: writ then Mark, then report")
	p:setStorageValue(e2.storage, 1)
	K.errandEvent(p, "read", "song")
	SpireTest.eq(K.decode(p:getStorageValue(e2.killStorage)), 0, "the wrong record does not count")
	K.errandEvent(p, "read", "margin")
	K.errandEvent(p, "grounds", "old_quarry")
	K.errandEvent(p, "grounds", "old_quarry")
	SpireTest.eq(select(2, K.decode(p:getStorageValue(e2.killStorage))), 1, "the same ground twice counts once")
	K.errandEvent(p, "grounds", "reed_marsh")
	local said = {}
	local handler = { say = function(_, text) table.insert(said, text) end }
	SpireTest.eq(K.errandTalk(nil, handler, p, "dusk", "Captain Dorrow"), true, "Dorrow hears 'dusk'")
	SpireTest.eq(p:getStorageValue(e2.storage), 2, "Linnet's Warning: ready to report")
	p:setStorageValue(e3.storage, 1)
	K.errandEvent(p, "elites", "Duskfang")
	SpireTest.eq(select(2, K.decode(p:getStorageValue(e3.killStorage))), 0, "another elite does not count")
	K.errandEvent(p, "elites", "The Grey Foreman")
	K.errandEvent(p, "elites", "Vigil-Captain Ossery")
	SpireTest.eq(p:getStorageValue(e3.storage), 2, "The Last Watch: both elites, then Reyne")
	SpireTest.eq(SpireQuests.logText(e3, 2, 0):find("Reyne", 1, true) ~= nil, true, "the log says Reyne")
	SpireTest.eq(K.errandTalk(nil, handler, p, "report", "Archivist Maren"), false, "Maren does not take the last report")
	SpireTest.eq(K.errandTalk(nil, handler, p, "report", "Quartermaster Reyne"), true, "Reyne does")
	SpireTest.eq(p:getStorageValue(e3.storage), 3, "done")
	SpireTest.eq(p:kv():scoped("spirebound-titles"):get("Last of the Watch") ~= nil, true, "the title")
	p:kv():scoped("spirebound-titles"):remove("Last of the Watch")
	wipe(p)
end)

SpireTest.add("dusk: Reyne and Taskmaster Rhen stand on the map, the band's tasks are on Rhen's menu", function()
	SpireTest.eq(Npc("Quartermaster Reyne") ~= nil, true, "Quartermaster Reyne is on the map")
	for _, t in ipairs(D.tasks) do
		local task = SpireTasks.get(t.id)
		SpireTest.eq(task ~= nil and task.floor, 1, t.id .. " on Floor 1's menu")
		SpireTest.eq(task.minLevel, 30, t.id .. " from level 30")
	end
end)
