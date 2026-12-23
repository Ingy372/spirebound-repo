-- J5b: Floor 2's economy played by a real, logged-in test character (tools/economy_play.py). Like dev_review.lua: only
-- when the server was started with SPIRE_LOADTEST=1 (tools/loadtest.py's Server does that on a test copy; the live server
-- never sets it), and only for the loadbotN@localhost test accounts. Each command does one thing through the game's own
-- code and logs an "[LOADTEST] ec ..." line the tool reads.
--   /ec prep                       Floor 2 open on this test copy, autoloot on, 2,000 gold in the bag and nothing in the
--                                  bank, room to carry, standing on the Grazing Downs
--   /ec gather <monster>|<item>|<n>[;<monster>|<item>|<n>...] [@ npc]   kill real <monster>s next to you, one at a
--                                  time, until the loot has put <n> of <item> in your backpack (at most 150 kills),
--                                  then the next; logs kills and what arrived, then stands you beside [npc] (out of the
--                                  wild herd's reach)
--   /ec goto <npc>                 stand beside that NPC
--   /ec state                      log gold, the Floor 2 materials and the strong potions you carry
--   /ec wait                       nothing (keeps the test character active between long steps)
--   /ec open <n>                   open the floors up to <n> on this test copy (tools/climb_play.py)
--   /ec exp                        log the level, the experience and the stamina
--   /ec reset                      close the floors again (the test database is shared between runs)
if os.getenv("SPIRE_LOADTEST") ~= "1" then
	return
end

local function isBot(player)
	local q = db.storeQuery("SELECT `email` FROM `accounts` WHERE `id` = " .. player:getAccountId())
	local email = q and Result.getString(q, "email")
	if q then
		Result.free(q)
	end
	return email and email:match("^loadbot%d*@localhost$") ~= nil
end

local JUNK = { 3352, 3359, 3282 } -- the Floor 2 gear the grazers and bulls drop (chain helmet, brass armor, morning star)
local WATCH = { horn = 12312, hide = 10307, plume = 11684, cord = 11448, hppot = 236, mppot = 237 }

local function state(player, what)
	local p = player:getPosition()
	local parts = {}
	for _, k in ipairs({ "horn", "hide", "plume", "cord", "hppot", "mppot" }) do
		table.insert(parts, k .. "=" .. player:getItemCount(WATCH[k]))
	end
	local bag = player:getSlotItem(CONST_SLOT_BACKPACK)
	logger.info("[LOADTEST] ec {} {} gold={} bank={} {} floortwo={} free={} autoloot={} x={} y={} z={}", what, player:getName(), player:getMoney(),
		player:getBankBalance(), table.concat(parts, " "), Floors.isOpen(2) and 1 or 0, bag and bag:getEmptySlots() or -1,
		Features and Features.AutoLoot and tostring(player:getFeature(Features.AutoLoot)) or "none", p.x, p.y, p.z)
end

local function gather(pid, jobs, k, kills, maxKills, npcName)
	local p = Player(pid)
	if not p then
		return
	end
	local job = jobs[k]
	if not job then -- every job done: out of the wild, beside the NPC the test goes to next
		local n = npcName ~= "" and Npc(npcName)
		if n then
			local np = n:getPosition()
			p:teleportTo(Game.getClosestFreeTile and Game.getClosestFreeTile(p, np) or Position(np.x, np.y + 1, np.z), true)
		end
		p:addHealth(p:getMaxHealth())
		state(p, "gathered")
		return
	end
	local have = p:getItemCount(job.item)
	if have >= job.want or kills >= maxKills then
		logger.info("[LOADTEST] ec gather {} monster={} item={} want={} have={} kills={}", p:getName(), (job.monster:gsub(" ", "_")),
			job.item, job.want, have, kills)
		return addEvent(gather, 100, pid, jobs, k + 1, 0, maxKills, npcName)
	end
	p:addHealth(p:getMaxHealth())
	local bag = p:getSlotItem(CONST_SLOT_BACKPACK)
	if bag and bag:getEmptySlots() < 4 then -- a full bag stops autoloot: drop the floor's gear, as a hunter would,
		for _, junk in ipairs(JUNK) do
			p:removeItem(junk, p:getItemCount(junk))
		end
		local coins = p:getMoney() -- and banks its coins (a stack of 100 gold takes a slot), as the bank NPC would
		if coins > 0 and p:removeMoney(coins) then
			p:setBankBalance(p:getBankBalance() + coins)
		end
	end
	local m = Game.createMonster(job.monster, p:getPosition(), true, true)
	if m then -- a real kill by the player: the monster's own loot roll fills its corpse, autoloot empties it into the bag
		doTargetCombatHealth(p, m, COMBAT_PHYSICALDAMAGE, -m:getMaxHealth() * 3, -m:getMaxHealth() * 3, CONST_ME_NONE)
	end
	addEvent(gather, 400, pid, jobs, k, kills + 1, maxKills, npcName)
end

local ec = TalkAction("/ec")
function ec.onSay(player, words, param)
	if not isBot(player) then
		return false
	end
	local cmd, rest = param:match("^%s*(%a+)%s*(.*)$")
	if cmd == "prep" then
		if not Floors.get(1).bossDeadAt then
			Floors.recordClear(1, { "Loadbot" }, nil, 0) -- Floor 2 open on this test copy (reset closes it again)
		end
		if Features and Features.AutoLoot then
			player:setFeature(Features.AutoLoot, 1)
		end
		player:removeMoney(player:getMoney())
		player:setBankBalance(0)
		player:addMoney(2000)
		player:setCapacity(1000000) -- the test kills a hundred monsters; their gear must not fill the bag
		local d = WorldPoints.loop_f2_downs_ne
		if d then
			player:teleportTo(Game.getClosestFreeTile and Game.getClosestFreeTile(player, d) or d, true)
		end
		state(player, "prep")
	elseif cmd == "open" then
		if SpireScope and not SpireScope.realFloorSealed then -- the friends test seals Floors 3 and up: lifted in this test
			SpireScope.realFloorSealed = SpireScope.floorSealed -- server's process only, as dev_review.lua does (reset puts it back)
			SpireScope.floorSealed = function()
				return false
			end
		end
		for n = 1, (tonumber(rest) or 2) - 1 do
			if not Floors.get(n).bossDeadAt then
				Floors.recordClear(n, { "Loadbot" }, nil, 0)
			end
		end
		logger.info("[LOADTEST] ec open {} floor={} open={}", player:getName(), tonumber(rest) or 2, Floors.isOpen(tonumber(rest) or 2) and 1 or 0)
	elseif cmd == "exp" then
		logger.info("[LOADTEST] ec exp {} level={} exp={} stamina={}", player:getName(), player:getLevel(), player:getExperience(), player:getStamina())
	elseif cmd == "gather" then
		local list, npcName = rest:match("^(.-)%s*@%s*(.*)$")
		list = list or rest
		local jobs = {}
		for monster, item, n in (list or ""):gmatch("([^;|]+)|(%d+)|(%d+)") do
			table.insert(jobs, { monster = monster, item = tonumber(item), want = tonumber(n) })
		end
		gather(player:getId(), jobs, 1, 0, 150, npcName or "")
	elseif cmd == "goto" then
		local n = Npc(rest)
		if n then
			local p = n:getPosition()
			player:teleportTo(Game.getClosestFreeTile and Game.getClosestFreeTile(player, p) or Position(p.x, p.y + 1, p.z), true)
		end
		state(player, "goto")
	elseif cmd == "state" then
		state(player, "state")
	elseif cmd == "reset" then
		for n = 1, 10 do
			Floors.reset(n)
		end
		if SpireScope and SpireScope.realFloorSealed then
			SpireScope.floorSealed, SpireScope.realFloorSealed = SpireScope.realFloorSealed, nil
		end
		state(player, "reset")
	end
	return true
end
ec:separator(" ")
ec:groupType("normal")
ec:register()
