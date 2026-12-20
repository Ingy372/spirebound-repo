-- Real-character checks for QA5 weapon qualities, run by `python3 tools/loadtest.py review --only QA5` on a test copy.
-- Only when the server was started with SPIRE_LOADTEST=1, and only for the loadbotN@localhost test accounts. Each command
-- sets up or reads one thing; kills go through the real loot path (the monster dies, its corpse is filled), NPC talk and
-- trades come from the bot's own game packets. Results are "[LOADTEST] rv q5..." lines that tools/loadtest.py reads.
--   /q5 roll k=v ...          fix this character's dice for its next kill (chance, quality, class, family, mw, other, named)
--   /q5 kill <monster>        a real monster beside you dies to your hit; logs what it left (quality weapons in the
--                             corpse are then taken into the backpack) and what came to you (Masterwork goes to you)
--   /q5 count <n>             the hidden count of dangerous kills since the last Masterwork
--   /q5 prep <gear id> <quality> [tier] [fam]   that weapon in your hand, bonded to you, plus shards and gold
--   /q5 hand                  the weapon in hand: id, quality, tier, familiarity, bonded to you, its name and look text
--   /q5 state                 every quality weapon carried, shards, bank, the hidden count
if os.getenv("SPIRE_LOADTEST") ~= "1" then
	return
end

-- AR1: these readings are about the class weapons; Tibia's own pieces a test character carries are gear now too and
-- are left out (the Armoury's own checks are in dev_review.lua)
local function classState(it)
	local s = SpireGear.state(it)
	if s and s.ordinary then
		return nil
	end
	return s
end

local function isBot(player)
	local q = db.storeQuery("SELECT `email` FROM `accounts` WHERE `id` = " .. player:getAccountId())
	local email = q and Result.getString(q, "email")
	if q then
		Result.free(q)
	end
	return email and email:match("^loadbot%d*@localhost$") ~= nil
end

local function out(what, player, fields)
	local parts = {}
	for k, v in pairs(fields or {}) do
		table.insert(parts, k .. "=" .. tostring(v):gsub(" ", "_"))
	end
	table.sort(parts)
	logger.info("[LOADTEST] rv {} {} {}", what, player:getName(), table.concat(parts, " "))
end

local function weapons(player)
	local list = {}
	for _, it in ipairs(SpireGear.carried(player)) do
		local s = classState(it)
		if s and s.quality then
			table.insert(list, string.format("%s:%s:t%d", s.id, s.quality, s.tier))
		end
	end
	table.sort(list)
	return list
end

local function shards(player)
	local t = SpireGearData.tokens[1]
	return player:getItemCount(t.rough), player:getItemCount(t.cut), player:getItemCount(t.flawless)
end

local function mwCount(player)
	return player:kv():scoped("spirebound"):get("mw_count") or 0
end

local q5 = TalkAction("/q5")
function q5.onSay(player, words, param)
	if not isBot(player) then
		return false
	end
	local cmd, rest = param:match("^%s*(%a+)%s*(.*)$")
	if cmd == "roll" then
		local t = {}
		for k, v in rest:gmatch("(%a+)=([%d.]+)") do
			t[k] = tonumber(v)
		end
		SpireGear.testRolls[player:getId()] = t
		out("q5roll", player, { n = #rest })
	elseif cmd == "kill" then
		local before = {}
		for _, w in ipairs(weapons(player)) do
			before[w] = (before[w] or 0) + 1
		end
		local pid, count0 = player:getId(), mwCount(player)
		local p0 = player:getPosition()
		local m = Game.createMonster(rest, Position(p0.x + 1, p0.y, p0.z), true, true)
		if not m then
			out("q5kill", player, { monster = rest, made = 0 })
			return true
		end
		local at = m:getPosition()
		doTargetCombatHealth(player, m, COMBAT_PHYSICALDAMAGE, -m:getMaxHealth() * 3, -m:getMaxHealth() * 3, CONST_ME_NONE)
		addEvent(function()
			local p = Player(pid)
			if not p then
				return
			end
			-- what the corpse holds (or what autoloot already moved into the backpack)
			local dropped = {}
			local bp = p:getSlotItem(CONST_SLOT_BACKPACK)
			local t = Tile(at)
			for _, it in ipairs(t and t:getItems() or {}) do
				if it:isContainer() then
					for _, c in ipairs(it:getItems(true) or {}) do
						local s = classState(c)
						if s and s.quality then
							table.insert(dropped, string.format("%s:%s", s.id, s.quality))
							if bp then
								c:moveTo(bp)
							end
						end
					end
					it:remove()
				end
			end
			local came = {}
			local seen = {}
			for _, w in ipairs(weapons(p)) do
				seen[w] = (seen[w] or 0) + 1
				if seen[w] > (before[w] or 0) then
					table.insert(came, w)
				end
			end
			out("q5kill", p, { monster = rest, made = 1, corpse = #dropped > 0 and table.concat(dropped, ",") or "none",
				new = #came > 0 and table.concat(came, ",") or "none", before = count0, count = mwCount(p),
				masterwork = (table.concat(came, ","):find(":masterwork", 1, true)) and 1 or 0, level = p:getLevel() })
		end, 400)
	elseif cmd == "count" then
		player:kv():scoped("spirebound"):set("mw_count", tonumber(rest) or 0)
		out("q5count", player, { count = mwCount(player) })
	elseif cmd == "prep" then
		local id, quality, tier, fam = rest:match("^(%S+)%s+(%a+)%s*(%d*)%s*(%d*)")
		if not player:getSlotItem(CONST_SLOT_BACKPACK) then
			local bp = Game.createItem(2854, 1)
			player:addItemEx(bp, false, CONST_SLOT_BACKPACK, FLAG_NOLIMIT)
		end
		local item = SpireGear.equip(player, id)
		if item then
			local T = SpireGearData.FAMILIARITY_POINTS[1]
			local f = tonumber(fam) or 0
			SpireGear.setState(item, { quality = quality, tier = tonumber(tier) or 0, famPoints = f > 0 and T[f] or 0 })
			SpireGear.claim(item, player)
		end
		local t = SpireGearData.tokens[1]
		for _, sid in ipairs({ t.rough, t.cut, t.flawless }) do
			SpireGive.reward(player, sid, 6)
		end
		player:setBankBalance(player:getBankBalance() + 30000)
		out("q5prep", player, { ok = item and 1 or 0 })
	elseif cmd == "hand" then
		local h = player:getSlotItem(CONST_SLOT_LEFT)
		local s = h and classState(h)
		out("q5hand", player, { gear = s and s.id or "none", quality = s and (s.quality or "none") or "none", tier = s and s.tier or -1,
			fam = s and s.fam or -1, mine = s and s.bond == player:getGuid() and 1 or 0, name = h and h:getName() or "none",
			attack = h and (h:getAttribute(ITEM_ATTRIBUTE_ATTACK) or 0) or 0, look = h and (h:getAttribute(ITEM_ATTRIBUTE_DESCRIPTION) or ""):sub(1, 90) or "none" })
	elseif cmd == "state" then
		local r, c, f = shards(player)
		local w = weapons(player)
		out("q5state", player, { weapons = #w > 0 and table.concat(w, ",") or "none", rough = r, cut = c, flawless = f,
			bank = player:getBankBalance(), money = player:getBankBalance() + player:getMoney(), count = mwCount(player) })
	end
	return true
end
q5:separator(" ")
q5:groupType("normal")
q5:register()
