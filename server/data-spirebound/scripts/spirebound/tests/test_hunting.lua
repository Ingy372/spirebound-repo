-- Floor 1 hunting ladder (BESTIARY.md) and the progression rules behind it.
SpireTest.add("hunting: the ladder sends each level to a sensible ground", function()
	local r1 = SpireHunt.recommend(1)
	SpireTest.eq(r1.xp.id, "starter_west", "level 1 starts with rats")
	local r12 = SpireHunt.recommend(12)
	SpireTest.eq(r12.xp.id, "wolf_copse", "level 12: the hardest ground whose range includes it")
	SpireTest.eq(r12.next.lo, 14, "the next step is level 14")
	local r20 = SpireHunt.recommend(20)
	SpireTest.eq(r20.xp.id, "shard_fields", "level 20 experience: shard fields")
	SpireTest.eq(r20.money.id == "bandit_road" or r20.money.id == "smugglers_ridge", true, "level 20 money: bandits (the Bandit Road or Smugglers' Ridge, 10.4)")
	SpireTest.eq(SpireHunt.recommend(100).beyond, true, "level 100 has outgrown floor 1")
end)

SpireTest.add("hunting: every level from 1 to 40 has a place to hunt, and every ground's monsters exist", function()
	for level = 1, 40 do
		local r = SpireHunt.recommend(level)
		if not r.xp and not r.money then
			error("no hunting ground for level " .. level)
		end
	end
	for _, c in ipairs(SpireHunt.camps) do
		for _, name in ipairs(c.monsters) do
			if not MonsterType(name) then
				error(c.id .. " lists unknown monster " .. name)
			end
		end
		if not WorldPoints["camp_" .. c.id] and c.id ~= "apex_watchtower" then
			error(c.id .. " has no place on the map")
		end
	end
	SpireTest.eq(SpireHunt.advice(1):find("Ratwarren", 1, true) ~= nil, true, "level 1 advice names the Ratwarren")
end)

SpireTest.add("hunting: new characters start in the Arrival Yard", function()
	SpireTest.eq(Town(50) ~= nil, true, "the Arrival Yard is a town")
	SpireTest.eq(Town(1) ~= nil, true, "Hearthgate is town 1")
	SpireTest.eq(WorldPoints.tutorial_spawn ~= nil, true, "the yard has a spawn point")
end)

SpireTest.add("hunting: promotion vocations exist for all four paths", function()
	for id = 1, 4 do
		SpireTest.eq(Vocation(id + 4) ~= nil, true, "promoted vocation for " .. id)
		SpireTest.eq(Vocation(id + 4):getBaseId(), id, "promotion keeps its base path")
	end
end)

-- First-hours playtest, 2026-12-23: a level 9 Arcanist was sent to Boar Meadow (a Vanguard ground) and died three times.
SpireTest.add("hunting: each class is sent to its own ground or a shared one, never another class's, at every level", function()
	for _, cls in pairs(SpireHunt.CLASS) do
		for level = 1, 40 do
			local r = SpireHunt.recommend(level, cls)
			SpireTest.eq(r.xp ~= nil or r.money ~= nil, true, cls .. " level " .. level .. " has somewhere to hunt")
			for _, slot in ipairs({ "xp", "money" }) do
				local c = r[slot]
				if c and c.type == "class" and c.cls ~= cls then
					-- allowed only when the level has no own-class, training or mixed ground of that kind at all
					for _, o in ipairs(SpireHunt.camps) do
						local kind = (o.role == "money") and "money" or "xp"
						if (kind == slot or (slot == "money" and o.role == "xp+money")) and level >= o.lo and level <= o.hi
							and SpireHunt.fit(o, cls) >= 2 then
							error(cls .. " level " .. level .. " " .. slot .. ": sent to " .. c.title .. " (" .. c.cls
								.. " ground) though " .. o.title .. " fits")
						end
					end
				end
			end
		end
	end
	SpireTest.eq(SpireHunt.recommend(9, "Arcanist").xp.id, "wasp_fields", "level 9 Arcanist: Waspgrass Fields")
	SpireTest.eq(SpireHunt.recommend(9, "Vanguard").xp.id, "boar_meadow", "level 9 Vanguard: Boar Meadow")
	SpireTest.eq(SpireHunt.recommend(9, "Ranger").xp.type ~= "class", true, "level 9 Ranger: a shared ground")
	SpireTest.eq(SpireHunt.recommend(15, "Mystic").xp.id, "thornsnap_hollow", "level 15 Mystic: Thornsnap Hollow")
	SpireTest.eq(SpireHunt.recommend(15, "Ranger").money.id, "reed_marsh", "level 15 Ranger money: Reedmarsh")
	SpireTest.eq(SpireHunt.advice(9, "Arcanist"):find("Boar Meadow", 1, true), nil, "the Arcanist's level 9 advice leaves out Boar Meadow")
end)

SpireTest.add("hunting: the advice reads a player's class from the vocation", function()
	local p = {}
	function p:getLevel() return 9 end
	function p:getVocation() return { getBaseId = function() return 1 end } end
	SpireTest.eq(SpireHunt.classOf(p), "Arcanist", "base vocation 1 is the Arcanist")
	SpireTest.eq(SpireHunt.adviceFor(p):find("Waspgrass Fields", 1, true) ~= nil, true, "the advice names Waspgrass Fields")
	function p:getVocation() return { getBaseId = function() return 0 end } end
	SpireTest.eq(SpireHunt.classOf(p), nil, "no class before a path is chosen")
end)
