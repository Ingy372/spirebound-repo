-- FU2: the four keepers (talk at each stage, errand, reaction to their teaser) and the four teasers from their real
-- sources (lib/spirebound/teasers.lua; design docs/superpowers/specs/2026-12-07-teasers-and-countdown-design.md).
local T, D = SpireTeasers, SpireTeaserData

local function standIn(name, level)
	local items, kvs, msgs = {}, {}, {}
	local p = { items = items, msgs = msgs }
	local function scoped(scope)
		kvs[scope] = kvs[scope] or {}
		local s = kvs[scope]
		return { get = function(_, k) return s[k] end, set = function(_, k, v) s[k] = v end, remove = function(_, k) s[k] = nil end }
	end
	function p:getId() return 990000 + #name end
	function p:getName() return name end
	function p:getLevel() return level or 20 end
	function p:getAccountId() return 990000 end
	function p:kv() return { scoped = function(_, scope) return scoped(scope) end } end
	function p:getItemCount(id) return items[id] or 0 end
	function p:removeItem(id, n)
		if (items[id] or 0) < n then return false end
		items[id] = items[id] - n
		return true
	end
	function p:addItem(id, n) items[id] = (items[id] or 0) + (n or 1) return true end
	function p:sendTextMessage(_, text) table.insert(msgs, text) end
	function p:title(t) return scoped("spirebound-titles"):get(t) end
	return p
end

local function talker()
	local h = { said = nil }
	function h:say(text) self.said = text end
	return h
end

SpireTest.add("FU2 keepers: each NPC exists and says what floor it waits for, at every stage of the tower", function()
	local spot = WorldPoints.temple_hearthgate
	for key, k in pairs(D.keepers) do
		local npc = Game.createNpc(k.npc, Position(spot.x + 2, spot.y + 2, spot.z), false, true)
		SpireTest.eq(npc ~= nil, true, k.npc .. " is a real NPC")
		if npc then npc:remove() end
		local h, p = talker(), standIn("Keeper Test " .. key)
		for stage, rec in pairs({ sealed = {}, unsealed = { fieldBossDeadAt = 1 }, beaten = { fieldBossDeadAt = 1, bossDeadAt = 2 } }) do
			T.testRec = rec
			SpireTest.eq(T.stage(), stage, "stage read from the floor record")
			SpireTest.eq(T.talk(nil, h, p, key, k.npc), true, k.npc .. " answers its trade word")
			SpireTest.eq(h.said:find("Floor " .. k.floor, 1, true) ~= nil, true, k.npc .. " names Floor " .. k.floor .. " (" .. stage .. ")")
			SpireTest.eq(h.said:find(T.TEXT[key][stage], 1, true) ~= nil, true, k.npc .. " speaks of the " .. stage .. " tower")
			T.talk(nil, h, p, "any news of the tower?", k.npc)
			SpireTest.eq(h.said, T.TEXT[key][stage], k.npc .. ": the stage line on its own")
		end
		T.talk(nil, h, p, k.brings, k.npc)
		SpireTest.eq(h.said, T.TEXT[key][k.brings], k.npc .. " explains " .. k.brings)
	end
	T.testRec = nil
end)

SpireTest.add("FU2 keepers: the errand is refused without the items, pays its title once, and the keeper reacts to its teaser", function()
	T.testRec = {}
	for key, k in pairs(D.keepers) do
		local h, p = talker(), standIn("Errand Test " .. key)
		T.talk(nil, h, p, "do you have an errand?", k.npc)
		SpireTest.eq(h.said, T.TEXT[key].errand, k.npc .. " offers the errand")
		p:addItem(k.item, k.count - 1)
		T.talk(nil, h, p, "yes", k.npc)
		SpireTest.eq(h.said, T.TEXT[key].missing, k.npc .. ": one short is refused")
		SpireTest.eq(p:getItemCount(k.item), k.count - 1, "nothing taken when refused")
		p:addItem(k.item, 1)
		T.talk(nil, h, p, "errand", k.npc)
		T.talk(nil, h, p, "yes", k.npc)
		SpireTest.eq(h.said, T.TEXT[key].thanks, k.npc .. " thanks and pays")
		SpireTest.eq(p:getItemCount(k.item), 0, "the items are handed over")
		SpireTest.eq(p:title(k.title) ~= nil, true, "title " .. k.title .. " given")
		T.talk(nil, h, p, "errand", k.npc)
		SpireTest.eq(h.said, T.TEXT[key].done, k.npc .. ": the errand is once only")
		local tk, t = T.teaserOfKeeper(key)
		T.talk(nil, h, p, "show", k.npc)
		SpireTest.eq(h.said:find("Show me what", 1, true) ~= nil, true, k.npc .. ": nothing to show")
		p:addItem(t.id, 1)
		T.talk(nil, h, p, "show", k.npc)
		SpireTest.eq(h.said, T.TEXT[key].item, k.npc .. " reacts to the " .. t.name)
		SpireTest.eq(p:getItemCount(t.id), 1, "showing takes nothing")
	end
	T.testRec = nil
end)

-- The engine finishes a death a moment after the killing blow, so the four source monsters are killed shortly after a
-- test boot starts (before the runner, which starts after 1 second) and the test then looks in their bodies.
local SPOTS = { ["Burrow Mole"] = "centre_burrow_hills", ["Field Shardling"] = "centre_shard_fields", -- ground centres
	["Bandit Captain"] = "centre_bandit_road", ["Bandit Crossbowman"] = "centre_smugglers_ridge" } -- (camps can be safe zones)
local killed = {} -- source -> { pos, id, pz }
local killsDone = false
-- the runner waits until every one of the four bodies is really dead (the engine finishes a death on its next creature
-- check), so no test sees one alive or counts it on its ground
SpireTest.waitFor("FU2 teaser sources dead", function()
	if not killsDone then
		return false
	end
	for _, k in pairs(killed) do
		if Creature(k.id) then
			return false
		end
	end
	return true
end)
local early = GlobalEvent("SpireTestTeaserKills")
function early.onStartup()
	if os.getenv("SPIRE_TESTS") ~= "1" then
		return true
	end
	addEvent(function()
		T.forcedChance = 1
		for _, t in pairs(D.teasers) do
			local base = WorldPoints[SPOTS[t.source]]
			local m = base and Game.createMonster(t.source, Position(base.x, base.y, base.z), true, true)
			if m then
				local pos, tl = m:getPosition(), Tile(m:getPosition())
				killed[t.source] = { pos = pos, id = m:getId(), pz = tl and tl:hasFlag(TILESTATE_PROTECTIONZONE) }
				m:addHealth(-m:getMaxHealth() * 10) -- not a blockable hit (a guard can turn a physical one aside)
			end
		end
		killsDone = true
	end, 300)
	return true
end
early:register()

SpireTest.add("FU2 teasers: renamed items, rare, unsellable, and each one drops from its real source's death", function()
	T.forcedChance = nil
	for key, t in pairs(D.teasers) do
		SpireTest.eq(ItemType(t.id):getName(), t.name, t.name .. " carries its own name")
		SpireTest.eq(ItemType(t.id):isMovable(), true, t.name .. " can be traded")
		SpireTest.eq(t.chance > 0 and t.chance < 0.01, true, t.name .. " is rare")
		SpireTest.eq(T.dropFor(t.source, 0.5), nil, "an ordinary roll drops nothing")
		SpireTest.eq(T.dropFor("Field Rat", 0), nil, "other monsters never drop it")
		local k = killed[t.source]
		SpireTest.eq(k ~= nil, true, "placed a " .. t.source)
		SpireTest.eq(k.pz, false, t.source .. " stood outside a safe zone")
		local alive = Creature(k.id)
		if alive then alive:remove() end
		SpireTest.eq(alive, nil, "the " .. t.source .. " died")
		local found
		local tile = Tile(k.pos)
		for _, it in ipairs(tile and tile:getItems() or {}) do
			if it:isContainer() and it:getItemCountById(t.id) > 0 then
				found = it
			end
		end
		SpireTest.eq(found ~= nil, true, t.name .. " lies in the " .. t.source .. "'s body")
		if found then found:remove() end
	end
end)

SpireTest.add("FU2/FU3 map: wherever the map has a keeper's or the quartermaster's point, that NPC stands there", function()
	local want = { stair_quartermaster = SpireCampData.quartermaster }
	for key, k in pairs(D.keepers) do
		want["keeper_" .. key] = k.npc
	end
	for point, name in pairs(want) do
		local pt = WorldPoints[point]
		if pt then
			local found = false
			for _, c in ipairs(Game.getSpectators(pt, false, false, 1, 1, 1, 1)) do
				if c:isNpc() and c:getName() == name then found = true end
			end
			SpireTest.eq(found, true, name .. " stands at " .. point)
		end
	end
end)
