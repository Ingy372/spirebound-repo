-- A house's Cook, bought in the Spire Shop (roadmap SH3; lib/spirebound/staff.lua). Cooks your ingredients into the
-- same dishes, at the same cost, as cooking at the kitchen's fire yourself. Never banks, stores, buys or sells.
local npcName = "Hired Cook"
SpireStaff.registerNpc("cook", npcName, "a cook in a flour-dusted apron",
	"Hungry, |PLAYERNAME|? Name a dish from your Cookbook and I'll cook it from your ingredients.")
