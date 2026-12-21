-- Rewards worth keeping (docs/superpowers/specs/2026-12-07-rewards-worth-keeping-design.md): the Floor 1 armour drops
-- as the engine loaded them, the Gate Hound's and the Axe-Lord's own rewards through the boss death path's call, and
-- a quest's thing to keep through the quest giver's real "report" talk, with a stand-in player.
local HERE = WorldPoints.temple_hearthgate

local function standIn(tag)
	local p = { st = {}, got = {}, msgs = {}, id = 0x7FFE0000 + #tag, name = "Reward Tester " .. tag, xp = 0 }
	kv.scoped("spiretest-rewards-" .. tag .. "-spirebound-rewards"):remove("q_t1_1")
	local store = { scoped = function(_, name) return kv.scoped("spiretest-rewards-" .. tag .. "-" .. name) end }
	function p:getId() return self.id end
	function p:getGuid() return self.id end
	function p:getName() return self.name end
	function p:kv() return store end
	function p:getLevel() return 30 end
	function p:getVocation() return Vocation(4) end
	function p:getStorageValue(k) return self.st[k] or -1 end
	function p:setStorageValue(k, v) self.st[k] = v end
	function p:addExperience(n) self.xp = self.xp + n end
	function p:getPosition() return Position(HERE.x, HERE.y, HERE.z) end
	function p:getStoreInbox() return nil end
	function p:getItemCount() return 0 end
	function p:getMoney() return 0 end
	function p:getBankBalance() return 0 end
	function p:setBankBalance() end
	function p:addItemEx(item) table.insert(self.got, item) return RETURNVALUE_NOERROR end
	function p:sendTextMessage(_, text) table.insert(self.msgs, text) end
	function p:sendCancelMessage() end
	function p:getSlotItem() return nil end
	function p:isPzLocked() return false end
	return p
end

local function names(p)
	local out = {}
	for _, it in ipairs(p.got) do
		out[it:getName()] = it
	end
	return out
end

local function cleanup(p)
	for _, it in ipairs(p.got) do
		pcall(it.remove, it)
	end
end

SpireTest.add("rewards: the bad-luck limit makes a boss reward certain after cap misses", function()
	local row = SpireRewardData.boss["Gate Hound"][1]
	SpireTest.eq(SpireRewards.chance(row, 0), row.base, "the first kill: the base chance")
	SpireTest.eq(SpireRewards.chance(row, 10) > row.base, true, "it grows with every miss")
	SpireTest.eq(SpireRewards.chance(row, row.cap - 1), 1, "certain once the limit is reached")
end)

SpireTest.add("rewards: a Gate Hound kill hands credited fighters its own rewards (death path)", function()
	local p = standIn("hound")
	for _, row in ipairs(SpireRewardData.boss["Gate Hound"]) do
		p:kv():scoped("spirebound-rewards"):remove("b_" .. row.id)
	end
	SpireAuras.take(p, "embers_of_the_pass")
	local find = function(n) return n == p.name and p or nil end
	SpireRewards.testRolls[p.name] = 0.99 -- an unlucky kill: nothing, every count goes up
	SpireRewards.bossKill("Gate Hound", { p.name, "Somebody Offline" }, find)
	SpireTest.eq(#p.got, 0, "an unlucky roll gives nothing")
	SpireTest.eq(p:kv():scoped("spirebound-rewards"):get("b_gate_hound_pelt"), 1, "and counts the miss")
	SpireRewards.testRolls[p.name] = 0.0 -- a lucky kill: all three
	local won = SpireRewards.bossKill("Gate Hound", { p.name }, find)[p.name]
	SpireRewards.testRolls[p.name] = nil
	SpireTest.eq(#won, 3, "a lucky kill: pelt, chain link and aura")
	local got = names(p)
	SpireTest.eq(got["Gate Hound Pelt"] ~= nil, true, "the trophy pelt")
	SpireTest.eq(got["Pass-Chain Link"] ~= nil, true, "the keepsake chain link")
	SpireTest.eq(SpireAuras.has(p, "embers_of_the_pass"), true, "the aura Embers of the Pass")
	SpireTest.eq(got["Gate Hound Pelt"]:getCustomAttribute("sb_reward"), "gate_hound_pelt", "marked as the boss's own")
	SpireTest.eq(p:kv():scoped("spirebound-rewards"):get("b_gate_hound_pelt"), 0, "a drop resets the count")
	SpireRewards.testRolls[p.name] = 0.0
	won = SpireRewards.bossKill("Gate Hound", { p.name }, find)[p.name]
	SpireRewards.testRolls[p.name] = nil
	SpireTest.eq(#won, 2, "an aura you own is not rolled again; the items can drop again (to trade)")
	SpireAuras.take(p, "embers_of_the_pass")
	cleanup(p)
end)

SpireTest.add("rewards: the Axe-Lord's sidegrade shield is no stronger than the floor's best shield", function()
	local item = SpireRewards.makeItem("rearguard_shield")
	SpireTest.eq(item ~= nil, true, "the Rearguard Shield can be made")
	SpireTest.eq(item:getName(), "Rearguard Shield", "its own name")
	local def, arm = item:getAttribute(ITEM_ATTRIBUTE_DEFENSE), item:getAttribute(ITEM_ATTRIBUTE_ARMOR)
	SpireTest.eq(def <= ItemType(3425):getDefense(), true, "it blocks no more than a dwarven shield (" .. def .. ")")
	SpireTest.eq(arm > 0, true, "and turns a little of every blow (armour " .. arm .. ")")
	item:remove()
	SpireTest.eq(#SpireRewardData.boss["Axe-Lord of the Stair"], 4, "the Axe-Lord: trophy, keepsake, aura, shield")
end)

SpireTest.add("rewards: SpireGear.grantBoss carries the boss rewards (the death handler's own call)", function()
	local ok, err = pcall(SpireGear.grantBoss, "Gate Hound", { "Nobody Online At All" })
	SpireTest.eq(ok, true, "a kill whose fighters are offline runs cleanly: " .. tostring(err))
	SpireTest.eq(SpireRewards.bossWrapped, true, "the boss path is wrapped")
end)

SpireTest.add("rewards: a quest's thing to keep comes on the real report and shows in its reward text", function()
	local q = SpireQuests.get("t1_1")
	SpireTest.eq(SpireQuests.rewardText(q.reward):find("the title \"Blooded\"", 1, true) ~= nil, true,
		"First Blood's offer and log name its title: " .. SpireQuests.rewardText(q.reward))
	local p = standIn("quest")
	p:kv():scoped("spirebound-titles"):remove("Blooded")
	p:setStorageValue(q.storage, 2) -- three pen rats down: ready to report
	local said = {}
	local handler = { say = function(_, text) table.insert(said, text) end }
	local ok, err = pcall(SpireQuests.talk, nil, handler, p, "report", q.giver)
	SpireTest.eq(ok, true, "the report runs: " .. tostring(err))
	SpireTest.eq(p:getStorageValue(q.storage), 3, "First Blood is done")
	SpireTest.eq(p:kv():scoped("spirebound-titles"):get("Blooded") ~= nil, true, "the title Blooded is the character's")
	SpireTest.eq(SpireRewards.giveQuest(p, q), false, "and only once")
	cleanup(p)
	local keepsakes = 0
	for qid, keep in pairs(SpireRewardData.quests) do
		SpireTest.eq(SpireQuests.get(qid) ~= nil, true, qid .. " is a real quest")
		if keep.kind == "keepsake" then
			keepsakes = keepsakes + 1
			SpireTest.eq(SpireKeepsakes.get(keep.id) ~= nil, true, keep.id .. " is a keepsake")
		end
	end
	SpireTest.eq(keepsakes >= 10, true, "most of them are keepsakes for the house")
end)

SpireTest.add("rewards: a story chapter's keepsake comes with its report (First Climb 1)", function()
	local q = SpireQuests.get("fc1")
	local p = standIn("fc1")
	p:kv():scoped("spirebound-rewards"):remove("q_fc1")
	SpireKeepsakes.forget(p, "monument_rubbing")
	SpireTest.eq(SpireRewards.giveQuest(p, q), true, "chapter 1 hands over its keepsake")
	SpireTest.eq(names(p)["Monument Rubbing"] ~= nil, true, "the Monument Rubbing")
	SpireTest.eq(SpireQuests.rewardText(q.reward):find("Monument Rubbing", 1, true) ~= nil, true, "and its reward text says so")
	SpireKeepsakes.forget(p, "monument_rubbing")
	cleanup(p)
end)

-- RW2: a real Gate Hound kill gave its pelt to nobody, because the pelt (a laid carpet) can't be carried; the stand-in
-- player above takes anything. Every boss reward and quest keepsake must be something a character can carry.
SpireTest.add("rewards: every boss reward and keepsake can be carried (the pelt comes as a decoration kit)", function()
	for id, _ in pairs(SpireRewardData.items) do
		local item = SpireRewards.makeItem(id)
		SpireTest.eq(item ~= nil and ItemType(item:getId()):isPickupable(), true, id .. " can be carried")
		if item then
			item:remove()
		end
	end
	local pelt = SpireRewards.makeItem("gate_hound_pelt")
	SpireTest.eq(pelt:getCustomAttribute("unWrapId"), SpireRewardData.items["gate_hound_pelt"].item, "the pelt unwraps into its carpet")
	SpireTest.eq(pelt:getName(), "Gate Hound Pelt", "and keeps its own name")
	pelt:remove()
	for _, k in ipairs(SpireKeepsakes.LIST) do
		SpireTest.eq(ItemType(k.item):isPickupable(), true, k.id .. "'s keepsake can be carried")
	end
end)
