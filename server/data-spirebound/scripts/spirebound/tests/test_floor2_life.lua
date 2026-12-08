-- Floor 2's life and light (roadmap HL12): the herds on the open land (scripts/spirebound/floor2_herds.lua) and the
-- three evening events (scripts/spirebound/floor2_evening.lua), through the real monsters, map and events.
local H = SpireHerds
local E = SpireF2Evening
local KINDS = { "Highland Roe", "Fell Wether", "Heath Grouse" }

local function P(p)
	return Position(p.x, p.y, p.z)
end

local function freeNear(c, n)
	local out = {}
	for r = 0, 4 do
		for dx = -r, r do
			for dy = -r, r do
				if math.max(math.abs(dx), math.abs(dy)) == r and #out < n then
					local p = Position(c.x + dx, c.y + dy, c.z)
					local t = Tile(p)
					if t and t:getGround() and not t:hasProperty(CONST_PROP_BLOCKSOLID) and t:getCreatureCount() == 0
						and not t:hasFlag(TILESTATE_PROTECTIONZONE) then
						table.insert(out, p)
					end
				end
			end
		end
	end
	return out
end

SpireTest.add("floor2 life: the herd animals are harmless, shy small game", function()
	for _, name in ipairs(KINDS) do
		local mt = MonsterType(name)
		SpireTest.eq(mt ~= nil, true, name .. " is a monster")
		SpireTest.eq(mt:isHostile(), false, name .. " never attacks")
		SpireTest.eq(mt:runHealth() >= mt:maxHealth(), true, name .. " keeps away from people")
		SpireTest.eq(mt:experience() <= 20, true, name .. " pays small game's experience")
		SpireTest.eq(#mt:getAttackList(), 0, name .. " has no attack")
	end
end)

SpireTest.add("floor2 life: every herd grazes at its place on the map", function()
	local i, seen = 1, {}
	while WorldPoints["f2_herd_" .. i] do
		local c = WorldPoints["f2_herd_" .. i]
		local found = nil
		for _, m in ipairs(Game.getSpectators(P(c), false, false, 6, 6, 6, 6)) do
			if m:isMonster() and H.KINDS[m:getName()] then
				found = m:getName()
			end
		end
		SpireTest.eq(found ~= nil, true, "a herd at f2_herd_" .. i)
		seen[found] = true
		i = i + 1
	end
	SpireTest.eq(i - 1 >= 9, true, "at least nine herds on the open land (" .. (i - 1) .. ")")
	for _, name in ipairs(KINDS) do
		SpireTest.eq(seen[name], true, "a herd of " .. name)
	end
end)

SpireTest.add("floor2 life: pure, only the hurt one's own kind close by bolts", function()
	local near = {
		{ id = 1, name = "Highland Roe", x = 10, y = 10, z = 7 }, { id = 2, name = "Highland Roe", x = 14, y = 12, z = 7 },
		{ id = 3, name = "Highland Roe", x = 30, y = 10, z = 7 }, { id = 4, name = "Heath Grouse", x = 11, y = 10, z = 7 },
		{ id = 5, name = "Highland Roe", x = 11, y = 11, z = 6 }, { id = 6, name = "Highland Roe", x = 12, y = 10, z = 7, master = true },
	}
	local ids = H.mates({ name = "Highland Roe", x = 10, y = 10, z = 7 }, near, 7)
	SpireTest.eq(#ids, 2, "the roe itself and the one beside it")
	SpireTest.eq(ids[1] == 1 and ids[2] == 2, true, "ids 1 and 2")
end)

SpireTest.add("floor2 life: hurting one roe makes its herd bolt, a grouse beside them does not", function()
	local spots = freeNear(WorldPoints.f2_dusk_drink, 4)
	SpireTest.eq(#spots, 4, "room by the water")
	local roe, made = {}, {}
	for k = 1, 3 do
		local m = Game.createMonster("Highland Roe", spots[k], false, true)
		SpireTest.eq(m ~= nil, true, "a roe")
		table.insert(roe, m)
		table.insert(made, m)
	end
	local grouse = Game.createMonster("Heath Grouse", spots[4], false, true)
	table.insert(made, grouse)
	local before = {}
	for _, m in ipairs(made) do
		before[m:getId()] = m:getSpeed()
	end
	doTargetCombatHealth(0, roe[1], COMBAT_PHYSICALDAMAGE, -5, -5, CONST_ME_NONE)
	local ok, err = pcall(function()
		SpireTest.eq(roe[1]:getHealth() < roe[1]:getMaxHealth(), true, "the roe was hit")
		for k = 1, 3 do
			SpireTest.eq(roe[k]:getSpeed(), before[roe[k]:getId()] + H.BURST, "roe " .. k .. " bolts")
			SpireTest.eq(H.bolting[roe[k]:getId()], true, "roe " .. k .. " is bolting")
		end
		SpireTest.eq(grouse:getSpeed(), before[grouse:getId()], "the grouse keeps grazing")
		doTargetCombatHealth(0, roe[2], COMBAT_PHYSICALDAMAGE, -5, -5, CONST_ME_NONE)
		SpireTest.eq(roe[2]:getSpeed(), before[roe[2]:getId()] + H.BURST, "a second hit never stacks the burst")
		H.calm(roe[3]:getId())
		SpireTest.eq(roe[3]:getSpeed(), before[roe[3]:getId()], "calm again after the bolt")
	end)
	for _, m in ipairs(made) do
		H.calm(m:getId())
		m:remove()
	end
	if not ok then
		error(err, 0)
	end
end)

SpireTest.add("floor2 life: the Switchback's lamps, the herders' fire and the drinking place are on the map", function()
	local lamps = E.lampPoints()
	SpireTest.eq(#lamps >= 4, true, "lamps along the Switchback (" .. #lamps .. ")")
	for i, p in ipairs(lamps) do
		local t = Tile(P(p))
		SpireTest.eq(t and (t:getItemById(E.LAMP_LIT) or t:getItemById(E.LAMP_UNLIT)) ~= nil, true, "a lamp post at lamp " .. i)
	end
	SpireTest.eq(E.fireItem() ~= nil, true, "the herders' fire")
	SpireTest.eq(WorldPoints.f2_dusk_drink ~= nil, true, "the Hornwater's drinking place")
end)

SpireTest.add("floor2 life: pure, the lamps are lit before the light fades and stay lit until full daylight", function()
	SpireTest.eq(E.eveningHour(16), false, "afternoon: out")
	SpireTest.eq(E.eveningHour(17), true, "17:00, before the light fades at 18:00: lit")
	SpireTest.eq(E.eveningHour(23), true, "night: lit")
	SpireTest.eq(E.eveningHour(7), true, "07:00, the light still rising: lit")
	SpireTest.eq(E.eveningHour(8), false, "08:00, full daylight: out")
end)

SpireTest.add("floor2 life: pure, supper once a night", function()
	SpireTest.eq(E.supperDue(nil, 1000), true, "never eaten")
	SpireTest.eq(E.supperDue(1000, 1000 + E.SUPPER_EVERY - 1), false, "same night")
	SpireTest.eq(E.supperDue(1000, 1000 + E.SUPPER_EVERY), true, "the next night")
end)

SpireTest.add("floor2 life: nightfall lights the Switchback and the fire and brings the roe to the water; dawn undoes it", function()
	local was = E.night
	E.forceNight = nil
	local ok, err = pcall(function()
		E.set(false, true)
		for i, p in ipairs(E.lampPoints()) do
			SpireTest.eq(Tile(P(p)):getItemById(E.LAMP_UNLIT) ~= nil, true, "by day lamp " .. i .. " is out")
		end
		SpireTest.eq(E.fireItem():getId(), E.FIRE_COLD, "by day the fire is cold")
		SpireTest.eq(#E.roe, 0, "no roe at the water by day")
		-- nightfall, through the clock as the game runs it
		E.forceNight = true
		SpireTest.eq(E.isNight(), true, "night")
		E.set(E.isNight(), true)
		for i, p in ipairs(E.lampPoints()) do
			SpireTest.eq(Tile(P(p)):getItemById(E.LAMP_LIT) ~= nil, true, "at night lamp " .. i .. " is lit")
		end
		local fire = E.fireItem()
		SpireTest.eq(fire:getId(), E.FIRE_LIT, "at night the fire burns")
		SpireTest.eq(fire:getActionId(), E.FIRE_AID, "the fire can be used")
		SpireTest.eq(#E.roe, E.ROE_COUNT, "the roe come down to drink")
		for _, id in ipairs(E.roe) do
			local m = Monster(id)
			SpireTest.eq(m ~= nil and m:getName() == E.ROE, true, "a roe at the water")
			local q = m:getPosition()
			local d = WorldPoints.f2_dusk_drink
			SpireTest.eq(math.max(math.abs(q.x - d.x), math.abs(q.y - d.y)) <= 3, true, "on the bank")
		end
		-- dawn
		local ids = E.roe
		E.forceNight = false
		E.set(E.isNight(), true)
		for _, id in ipairs(ids) do
			SpireTest.eq(Monster(id), nil, "the roe have gone back up")
		end
		SpireTest.eq(E.fireItem():getId(), E.FIRE_COLD, "the fire is out at dawn")
	end)
	E.forceNight = nil
	E.set(was == nil and E.isNight() or was, true)
	if not ok then
		error(err, 0)
	end
end)

SpireTest.add("floor2 life: the herders share their supper at the night fire once, not by day", function()
	local store = { scoped = function(_, name) return kv.scoped("spiretest-f2life-" .. name) end }
	local p = { msgs = {}, items = {} }
	function p:kv() return store end
	function p:sendTextMessage(_, m) table.insert(self.msgs, m) end
	function p:addItem(id, n) table.insert(self.items, { id, n }) return true end
	p:kv():scoped(E.KV):remove("supper")
	local was = E.night
	local ok, err = pcall(function()
		E.set(false, true)
		local fire = E.fireItem()
		SpireTest.eq(E.supper(p, fire), false, "no supper at a cold fire")
		SpireTest.eq(p.msgs[#p.msgs]:find("cold", 1, true) ~= nil, true, "told the fire is cold")
		E.set(true, true)
		fire = E.fireItem()
		SpireTest.eq(E.supper(p, fire), true, "supper at the night fire")
		SpireTest.eq(#p.items, 1, "a share of the supper")
		SpireTest.eq(p.items[1][1], E.SUPPER_ITEM, "a ham")
		SpireTest.eq(p.msgs[#p.msgs]:find("herders make room", 1, true) ~= nil, true, "a herders' tale")
		SpireTest.eq(E.supper(p, fire), false, "once a night")
		SpireTest.eq(#p.items, 1, "no second share")
	end)
	p:kv():scoped(E.KV):remove("supper")
	E.set(false, true)
	E.night = nil
	if was ~= nil then
		E.set(was, true)
	end
	if not ok then
		error(err, 0)
	end
end)
