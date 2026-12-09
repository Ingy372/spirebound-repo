-- A house's Doorkeeper, bought in the Spire Shop (roadmap SH3; lib/spirebound/staff.lua). Greets visitors by name and
-- writes them in a guest book the owner can read. Never banks, stores, buys or sells.
local npcName = "Hired Doorkeeper"
SpireStaff.registerNpc("doorkeeper", npcName, "a doorkeeper with a guest book under one arm",
	"Welcome, |PLAYERNAME|. Every visitor goes in the {book}.")
