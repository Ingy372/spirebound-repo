-- First-hour play (2026-12-23): First Blood is paid when the Registrar signs a player in, if the three rats are down
-- and it was never reported. Guide Pell stands in the walled Arrival Yard; nobody walks back to him from Hearthgate.
local function fakePlayer(tag)
	local store = { scoped = function(_, name) return kv.scoped("spiretest-firstblood-" .. tag .. "-" .. name) end }
	local storage = {}
	local p = { msgs = {}, exp = 0, items = 0 }
	function p:getGuid() return 990000 + #tag end
	function p:getId() return self:getGuid() end
	function p:getName() return "First Blood Tester " .. tag end
	function p:kv() return store end
	function p:addExperience(n) self.exp = self.exp + n return true end
	function p:sendTextMessage(_, m) table.insert(self.msgs, m) end
	function p:getStorageValue(k) return storage[k] or -1 end
	function p:setStorageValue(k, v) storage[k] = v end
	function p:addItemEx(item) self.items = self.items + 1 if item then item:remove() end return RETURNVALUE_NOERROR end
	function p:isPlayer() return true end
	return p
end

SpireTest.add("first blood: the Registrar pays a finished First Blood that was never reported, once", function()
	local q = SpireQuests.get("t1_1")
	SpireTest.eq(q ~= nil, true, "First Blood exists")
	local chronicle = SpireChronicle and SpireChronicle.add
	if SpireChronicle then SpireChronicle.add = function() end end
	local ok, err = pcall(function()
		local p = fakePlayer("ready")
		p:kv():scoped("spirebound-titles"):remove("Blooded")
		p:kv():scoped("spirebound-rewards"):remove("q_t1_1")
		p:setStorageValue(q.storage, 2)
		SpireTest.eq(SpireQuests.payWithoutGiver(p, "t1_1", "First Blood: Guide Pell sends your reward."), true, "paid")
		SpireTest.eq(p:getStorageValue(q.storage), 3, "the quest is done (the quest box lets go)")
		SpireTest.eq(p.exp, q.reward.exp, "its experience")
		SpireTest.eq(p.items > 0, true, "its gold")
		SpireTest.eq(p:kv():scoped("spirebound-titles"):get("Blooded") ~= nil, true, "its title, Blooded")
		SpireTest.eq(p.msgs[1], "First Blood: Guide Pell sends your reward.", "the player is told who sent it")
		SpireTest.eq(SpireQuests.payWithoutGiver(p, "t1_1"), false, "never twice")
		SpireTest.eq(p.exp, q.reward.exp, "no second experience")

		local running = fakePlayer("running")
		running:setStorageValue(q.storage, 1)
		SpireTest.eq(SpireQuests.payWithoutGiver(running, "t1_1"), false, "not before the three rats")
		SpireTest.eq(running:getStorageValue(q.storage), 1, "left running")
		local never = fakePlayer("never")
		SpireTest.eq(SpireQuests.payWithoutGiver(never, "t1_1"), false, "nothing for a quest never taken")
		local reported = fakePlayer("reported")
		reported:setStorageValue(q.storage, 3)
		SpireTest.eq(SpireQuests.payWithoutGiver(reported, "t1_1"), false, "nothing for one already reported")
	end)
	if SpireChronicle then SpireChronicle.add = chronicle end
	if not ok then error(err, 0) end
end)

SpireTest.add("first blood: the Registrar's sign-in calls it", function()
	local f = io.open(DATA_DIRECTORY .. "/npc/registrar.lua", "r") or io.open("data-spirebound/npc/registrar.lua", "r")
	local text = f and f:read("*a") or ""
	if f then f:close() end
	SpireTest.eq(text:find('SpireQuests.payWithoutGiver(player, "t1_1"', 1, true) ~= nil, true, "registrar.lua pays First Blood at sign-in")
end)
