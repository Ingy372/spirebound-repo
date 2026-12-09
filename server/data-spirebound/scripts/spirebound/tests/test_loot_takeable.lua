-- Night run 2026-12-09 (docs/playtests/night/2026-12-09-triage.md): the Sproutling's "leaves" (10195) and the
-- Hornguard's helm horn (15827) were pictures of things fixed to the map, which the engine will not put in a corpse
-- ("You cannot take this object"): the loot never dropped and every kill logged a script error. Every item any monster
-- can drop must be one a player can pick up.
SpireTest.add("loot: every item any monster drops can be picked up", function()
	local bad = {}
	for name, mt in pairs(Game.getMonsterTypes()) do
		for _, l in ipairs(mt:getLoot() or {}) do
			local id = l.itemId
			if id and id > 0 and not ItemType(id):isPickupable() then
				table.insert(bad, string.format("%s drops %d", tostring(name), id))
			end
		end
	end
	table.sort(bad)
	SpireTest.eq(table.concat(bad, "; "), "", "loot that cannot be picked up")
end)
