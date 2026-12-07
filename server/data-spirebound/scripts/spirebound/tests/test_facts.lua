-- Floor 1 review gap 6: the levels players read come from the rules themselves (lib/spirebound/facts.lua).
-- Each number is checked against the rule's real behaviour, then against the texts that state it.
local F = SpireFacts

local function noTokens(text, what)
	SpireTest.eq(text:find("#[%a_]+#") == nil, true, what .. " has every #fact# filled in")
end

SpireTest.add("Facts: each stated level is the level the rule really uses", function()
	local v = F.values()
	-- PvP: protected just below the line, not at it
	SpireTest.eq(v.pvp, SpirePvP.protectedBelow(), "PvP line read from the PvP rules")
	SpireTest.eq(SpirePvP.isProtected(v.pvp - 1, false, SpirePvP.protectedBelow()), true, "protected at level " .. (v.pvp - 1))
	SpireTest.eq(SpirePvP.isProtected(v.pvp, false, SpirePvP.protectedBelow()), false, "not protected at level " .. v.pvp)
	-- Death: free on Normal just below the line, paid at it
	SpireTest.eq(Difficulty.finalDeathLoss(Difficulty.NORMAL, 1000, v.free_death - 1, 100000), 0, "a Normal death below level " .. v.free_death .. " is free")
	SpireTest.eq(Difficulty.finalDeathLoss(Difficulty.NORMAL, 1000, v.free_death, 100000) > 0, true, "and costs experience at level " .. v.free_death)
	-- Spells: every path has an attack spell at level 1 and a heal by first_heal
	for voc = 1, 4 do
		local attack, heal
		for _, s in ipairs(SpireSpells.list) do
			if type(s.voc) == "table" and type(s.level) == "number" and not s.style and not s.lostArt then
				for _, x in ipairs(s.voc) do
					if x == voc then
						if s.kind == "attack_target" and s.level <= 1 then attack = true end
						if (s.kind == "heal_self" or s.kind == "heal_target") and s.level <= v.first_heal then heal = true end
					end
				end
			end
		end
		SpireTest.eq(attack, true, "path " .. voc .. " attacks with a spell from level 1")
		SpireTest.eq(heal, true, "path " .. voc .. " heals by level " .. v.first_heal)
	end
	-- Weapons, the Gate Hound, houses
	SpireTest.eq(v.weapon, SpireGear.MAIN_LEVEL, "Captain Dorrow's weapon level")
	SpireTest.eq(v.gate_party, 3, "the Gate Hound needs a party of 3")
	SpireTest.eq(v.house, configManager.getNumber(configKeys.HOUSE_BUY_LEVEL), "the house level from the server config")
end)

SpireTest.add("Facts: the letter, the Journal and the town criers state the real levels", function()
	local v = F.values()
	local letter = F.fill(SpireGuide.TEXT)
	noTokens(letter, "the starter letter")
	SpireTest.eq(letter:find("From level " .. v.gate_level .. ", bring " .. v.gate_party .. " or more", 1, true) ~= nil, true, "the letter names the Gate Hound's real level and party")
	SpireTest.eq(letter:find("At level 8 you learn your first spells", 1, true), nil, "the old wrong spell line is gone")
	SpireTest.eq(letter:find("a heal at level " .. v.first_heal, 1, true) ~= nil, true, "the letter names the first heal's level")
	local _, howto = SpireJournal.howto()
	local pvpLine, deathLine
	for _, l in ipairs(howto) do
		noTokens(l, "a Journal line")
		if l:find("attack that player", 1, true) then pvpLine = l end
		if l:find("What does dying cost", 1, true) then deathLine = l end
	end
	SpireTest.eq(pvpLine and pvpLine:find("below level " .. v.pvp .. " are protected", 1, true) ~= nil, true, "the Journal's PvP line says " .. v.pvp)
	SpireTest.eq(deathLine and deathLine:find("nothing below level " .. v.free_death, 1, true) ~= nil, true, "the Journal's death line says " .. v.free_death)
	SpireTest.eq(F.fill("#nothing_like_this#"), "#nothing_like_this#", "an unknown fact stays visible for the checker")
end)
