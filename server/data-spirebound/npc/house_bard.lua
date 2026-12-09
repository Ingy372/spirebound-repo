-- A house's Bard, bought in the Spire Shop (roadmap SH3; lib/spirebound/staff.lua). Plays a tune when asked; guests
-- hear it. Never banks, stores, buys or sells.
local npcName = "Hired Bard"
SpireStaff.registerNpc("bard", npcName, "a bard tuning a battered lute",
	"A song, |PLAYERNAME|? Ask for a {tune}.")
