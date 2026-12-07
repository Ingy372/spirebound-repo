-- HL8: Floor 2's economy. Every Floor 2 material has a use at the Quartermaster of Highrest (crafting_floor2.lua,
-- written by tools/economy_floor2.py), and Floor 2 runs on one experience stage (no jump at level 51).
SpireTest.add("floor 2 economy: the Quartermaster of Highrest turns every Floor 2 material into supplies", function()
	local list = SpireCraft.forNpc("Quartermaster of Highrest")
	SpireTest.eq(#list >= 9, true, "Floor 2's recipes are loaded")
	local used = {}
	for _, r in ipairs(list) do
		SpireTest.eq(ItemType(r.item):getId() ~= 0, true, r.name .. " makes a real item")
		SpireTest.eq(r.gold < r.worth, true, r.name .. " is worth crafting")
		for _, need in ipairs(r.needs) do
			used[need[1]] = true
			SpireTest.eq(ItemType(need[1]):getId() ~= 0, true, r.name .. ": material " .. need[1] .. " is a real item")
		end
	end
	for monster, mat in pairs(SpireFloor2Data.materials) do
		SpireTest.eq(used[mat.item] == true, true, monster .. "'s " .. mat.name .. " has a use (no dead drop)")
		SpireTest.eq(SpireCraft.where2[mat.item] ~= nil, true, mat.name .. ": the crafter can say where it drops")
	end
	local said
	local handler = { say = function(_, text) said = text end }
	SpireTest.eq(SpireCraft.talk(nil, handler, nil, "craft", "Quartermaster of Highrest"), true, "the Quartermaster answers 'craft'")
	SpireTest.eq(said:find("onyx arrows", 1, true) ~= nil and said:find("20 strong health potions", 1, true) ~= nil, true,
		"and lists the onyx arrows and the horn brew by what they make")
end)

SpireTest.add("floor 2 economy: one experience stage from level 21 to 60", function()
	for _, level in ipairs({ 35, 50, 51, 55, 60 }) do
		SpireTest.eq(getRateFromTable(experienceStages, level, 1), 3, "xp rate at level " .. level)
	end
end)
