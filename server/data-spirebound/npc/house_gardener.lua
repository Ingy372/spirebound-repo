-- A house's Gardener, bought in the Spire Shop (roadmap SH3; lib/spirebound/staff.lua). The garden's beds flower in the
-- colour the owner picks. Never banks, stores, buys or sells.
local npcName = "Hired Gardener"
SpireStaff.registerNpc("gardener", npcName, "a gardener with soil on both knees",
	"Good day, |PLAYERNAME|. Which colour for the beds: white, red, blue or yellow?")
