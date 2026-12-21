-- 6.3 / 6.3b: Floor 1's people in Portuguese and Spanish (tools/i18n_npc_floor1.py -> lib/spirebound/i18n_pt.lua and
-- i18n_es.lua). A real client hearing it: tools/loadtest.py review --only 6.3.
SpireTest.add("languages: Hearthgate's people answer in Portuguese and Spanish, keywords kept in English", function()
	local T = SpireI18n.translate
	SpireTest.eq(T("pt", "Good climbing, Ana Lima."), "Boa escalada, Ana Lima.", "a farewell with the player's name")
	SpireTest.eq(T("es", "Posted. Bryn's head is now worth 500 gold."), "Publicado. La cabeza de Bryn vale ahora 500 de oro.",
		"a line the script builds, parts in their place")
	local greet = T("pt", "Hello, Ana! Rope, shovels, food, fishing gear: ask for a {trade}. Lost? Ask me where to {hunt}.")
	SpireTest.eq(greet:find("{trade}", 1, true) ~= nil and greet:find("{hunt}", 1, true) ~= nil and greet:find("Cordas", 1, true) ~= nil,
		true, "Wenna's greeting in Portuguese keeps {trade} and {hunt}")
	SpireTest.eq(T("es", "The weaponsmith. Ask me for a {trade}."), "Armas. Di {trade} para comerciar.", "a job line names the trade")
	SpireTest.eq(T("pt", "A line nobody translated."), "A line nobody translated.", "a missing line stays English")
	SpireTest.eq(SpireI18n.toLatin1("pás"), "p\225s", "accents go to the client as Latin-1")
end)
