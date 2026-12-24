-- NR15b (2026-12-23): a plain "hi" from two tiles (Registrar Maelis's door runner, Ropemaker Iwan's counter) reached no
-- NPC: the engine's list of who stands near a spot (Canary 3.6.1, src/map/spectators.cpp) keeps one box per spot for
-- its list of all creatures and its list of players only, so a small look for all creatures there followed by a wider
-- look for players only leaves a list of all creatures that holds only the first tile ring, and the player's words go
-- to that list. scripts/spirebound/npc_pick.lua builds the list afresh at the player's spot (P.freshen), finds the
-- NPCs tile by tile (P.npcsAround) and hands a greeting to each through its own hearing (P.handGreeting).
local P = SpireNpcPick

local SPOTS = {
	{ npc = "Registrar Maelis", at = Position(1325, 1343, 7), why = "the door runner every new player stops on" },
	{ npc = "Ropemaker Iwan", at = Position(2165, 1272, 7), why = "across his counter, where the First Saddle sends you" },
}

local function has(list, name)
	for _, c in ipairs(list or {}) do
		if c:getName() == name then
			return true
		end
	end
	return false
end

SpireTest.add("NR15b: from Maelis's door runner and Iwan's counter, the engine's list of who hears a player holds the NPC once freshened", function()
	for _, s in ipairs(SPOTS) do
		SpireTest.eq(Npc(s.npc) ~= nil, true, s.npc .. " is in the world")
		-- the pair of looks that left NPCs out: all creatures 1 tile round, then players only out to the view
		Game.getSpectators(s.at, false, false, 1, 1, 1, 1)
		Game.getSpectators(s.at, false, true, 8, 8, 6, 6)
		local stale = Game.getSpectators(s.at, false, false, 8, 8, 6, 6)
		logger.info("[Spirebound] NR15b at {} ({}): the engine's own list {} {}", s.npc, s.why,
			has(stale, s.npc) and "holds" or "LEAVES OUT", s.npc)
		P.freshen(s.at)
		SpireTest.eq(has(Game.getSpectators(s.at, false, false, 8, 8, 6, 6), s.npc), true,
			s.npc .. " is in the list of who hears a player at " .. s.why .. " (words said there)")
		SpireTest.eq(has(Game.getSpectators(s.at, false, false, 0, 0, 0, 0), s.npc), true,
			s.npc .. " is in the list the NPCs tab uses at " .. s.why)
	end
end)

SpireTest.add("NR15b: a greeting from Maelis's door runner and Iwan's counter is handed to that NPC, through its own hearing", function()
	for _, s in ipairs(SPOTS) do
		local found = has(P.npcsAround(s.at, P.TALK), s.npc)
		SpireTest.eq(found, true, s.npc .. " is found tile by tile within talking distance of " .. s.why)
		SpireTest.eq(type(P.sayFns[s.npc:lower()]), "function", s.npc .. "'s hearing is known to the greeting hand-over")
		local npc = Npc(s.npc)
		SpireTest.eq(npc and npc:isInTalkRange(s.at) or false, true, s.npc .. " hears " .. s.why)
	end
	local n = 0
	for _ in pairs(P.sayFns) do
		n = n + 1
	end
	SpireTest.eq(n >= 100, true, "every NPC's hearing is known (" .. n .. ")")
	SpireTest.eq(P.handOver("hi", ""), true, "'hi' is handed over")
	SpireTest.eq(P.handOver("Hello", "maelis"), true, "'hello maelis' is handed over")
	SpireTest.eq(P.handOver("trade", ""), false, "other words are not")
end)
