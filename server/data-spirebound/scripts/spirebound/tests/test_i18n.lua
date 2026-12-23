-- Roadmap 6.3: Portuguese and Spanish
SpireTest.add("i18n: exact sentences and patterns translate, unknown text stays English", function()
	SpireTest.eq(SpireI18n.translate("pt", "You left the sign-up list."), "Você saiu da lista de inscrição.", "pt exact")
	SpireTest.eq(SpireI18n.translate("es", "You left the sign-up list."), "Saliste de la lista de inscripción.", "es exact")
	SpireTest.eq(SpireI18n.translate("pt", "You fished up a white pearl."), "Você pescou a white pearl.", "pt pattern")
	SpireTest.eq(SpireI18n.translate("es", "You caught a Silver Carp (2.50 kg)!"), "¡Has pescado Silver Carp (2.50 kg)!", "es pattern with two captures")
	SpireTest.eq(SpireI18n.translate("pt", "Task: 30 of 50 Meadow Wolfs."), "Tarefa: 30 de 50 Meadow Wolf.", "task progress")
	SpireTest.eq(SpireI18n.translate("pt", "Something nobody translated."), "Something nobody translated.", "unknown stays English")
	SpireTest.eq(SpireI18n.translate("xx", "It is empty."), "It is empty.", "unknown language stays English")
end)

SpireTest.add("i18n: pt and es cover exactly the same sentences and every pattern is valid", function()
	local pt, es = SpireI18n.dict.pt, SpireI18n.dict.es
	for k in pairs(pt.exact) do
		if not es.exact[k] then error("missing Spanish: " .. k) end
	end
	for k in pairs(es.exact) do
		if not pt.exact[k] then error("missing Portuguese: " .. k) end
	end
	SpireTest.eq(#pt.rules, #es.rules, "same number of patterns")
	for i, r in ipairs(pt.rules) do
		SpireTest.eq(r[1], es.rules[i][1], "same pattern " .. i)
		local ok, err = pcall(string.gsub, "x", r[1], r[2])
		if not ok then error("bad pt rule " .. i .. ": " .. tostring(err)) end
		ok, err = pcall(string.gsub, "x", es.rules[i][1], es.rules[i][2])
		if not ok then error("bad es rule " .. i .. ": " .. tostring(err)) end
	end
end)

SpireTest.add("i18n: journal text has a translation for the tab titles and secret rows", function()
	SpireTest.eq(SpireI18n.translate("es", "Fishing log"), "Registro de pesca", "tab title")
	local row = SpireJournal.secretLine(SpireSecrets.list[1], true)
	SpireTest.eq(SpireI18n.translate("pt", row):find("encontrado", 1, true) ~= nil, true, "found row")
	local hidden = SpireJournal.secretLine(SpireSecrets.list[6], false)
	SpireTest.eq(SpireI18n.translate("pt", hidden):sub(1, 14), "[ ] Andar 1 - ", "hidden row")
end)

SpireTest.add("i18n: Registrar dialogue translates, keywords stay English, Latin-1 conversion works", function()
	local greet = "Welcome to Hearthgate, Test. Whichever path you choose gives you its weapon and its first spell. So choose: {vanguard}, {ranger}, {arcanist} or {mystic}?"
	local pt = SpireI18n.translate("pt", greet)
	SpireTest.eq(pt:find("Bem-vindo a Hearthgate, Test.", 1, true) ~= nil, true, "greeting translated")
	SpireTest.eq(pt:find("{vanguard}", 1, true) ~= nil, true, "keyword kept")
	local voc = "Vanguards hold the front line with sword, axe or club and a shield. Will you walk the path of the vanguard? {yes} or {no}?"
	SpireTest.eq(SpireI18n.translate("es", voc):find("{yes}", 1, true) ~= nil and SpireI18n.translate("es", voc) ~= voc, true, "vocation question")
	SpireTest.eq(SpireI18n.toLatin1("a\195\169b"), "a\233b", "UTF-8 e-acute becomes one Latin-1 byte")
	SpireTest.eq(SpireI18n.toLatin1("plain"), "plain", "ASCII unchanged")
end)

-- Beta job 7 (2026-12-22): the herd and meadow lines are built from parts, every herd and meadow translates
SpireTest.add("i18n: this week's herd and meadow translate in every combination, and the beta sweep lines", function()
	for herd = 1, #SpireMounts.HERD_WORDS do
		for meadow = 1, #SpireMounts.MEADOW_WORDS do
			local s = { herd = herd, meadow = meadow, offers = 1 }
			local lines = {
				string.format(SpireMounts.TEXT.herd, SpireMounts.meadowWords(s), 1, 3),
				string.format("%s: gentle one of %s.", "The First Saddle", SpireMounts.meadowWords(s)),
				string.format("These aren't the ponies Wyn named this week: look for %s.", SpireMounts.meadowWords(s)),
			}
			for _, line in ipairs(lines) do
				for _, lang in ipairs({ "pt", "es" }) do
					local out = SpireI18n.translate(lang, line)
					if out == line or not out:find("pastando", 1, true) then
						error(lang .. " missing: " .. line)
					end
				end
			end
		end
	end
	for _, line in ipairs({
		"The herd bolts! Your 2 offerings still count: they will settle at the far meadow.",
		"Heavy Strike has reached rank 2: it is 10% stronger.",
		"Ember Strike has learned Brand: it leaves the monster burning.",
		"Rank 2: 212 of 400 casts to rank 3",
		"A style ability of the Bulwark style: it comes when that style's Mastery reaches 10, not by level. Say !style.",
		"The week's rent for Harbour Lane 3 (500 gold) is due in about 2 days. Rent is taken from your bank account: put gold in it with any banker.",
		"The chest's lock is beyond you yet: it opens for climbers of level 10 and up.",
		"Your companions have gone. Their hire is over.",
		"An inn room has no mannequin. Rent a house for one.",
		"The shop opens when Spirebound launches. It sells cosmetics and house decorations only: never power.",
		"The yearling sniffs at it and turns away. It wants salt.",
	}) do
		for _, lang in ipairs({ "pt", "es" }) do
			if SpireI18n.translate(lang, line) == line then
				error(lang .. " missing: " .. line)
			end
		end
	end
	-- replies to the player commands (tools/i18n_commands.py; its sweep finds the ones still in English)
	for _, line in ipairs({
		"You are level 20. Protection ends at level 20, so other players can fight you outside town.",
		"You don't have that title.",
		"This house has 3 portals: say !portal set 1 to 3.",
		"Your report is number 12. A gamemaster's answer reaches you here, also if you are offline when it is written.",
		"Harbour Lane 3 (house)",
		"You bought a name change. It is kept on your account until you use it.",
		"You need 200 Spire Coins; you have 50.",
		"Your account has no cook to place. Buy one with !shop buy staff_cook.",
		"Your style: Bulwark 4/10.",
		"Your titles: Old Tusk's Bane. Shown: none. Say !title <name> or !title off.",
		"Next: choose Bulwark or Reaver. Your class trainer runs the Path Trial for each, then you choose (say calling to them). (Journal: Upgrade tab, or !upgrade)",
		"Dusk writs open at level 30 (Quartermaster Reyne at the Stair Camp). Dusk Marks: 0 this week, 0 in all.",
		"Task point shop (you have 14 points). Say !taskshop <number>:",
		"  an epitaph in your own words: 1",
		"Zorvak's record: Title: Wanderer of the Plains. Secrets found: 5. First finder (2).",
	}) do
		for _, lang in ipairs({ "pt", "es" }) do
			if SpireI18n.translate(lang, line) == line then
				error(lang .. " missing: " .. line)
			end
		end
	end
	SpireTest.eq(SpireI18n.translate("pt", "You are level 20. Protection ends at level 20, so other players can fight you outside town."),
		"Você está no nível 20. A proteção acaba no nível 20, então outros jogadores podem lutar com você fora da cidade.", "!pvp, whole")
	SpireTest.eq(SpireI18n.translate("es", "You bought Lindenhall 3 for 900 Spire Coins. It belongs to your account: every character on it can live there. Say !house inside to see what it can do."),
		"Compraste Lindenhall 3 por 900 Spire Coins. Pertenece a tu cuenta: todos sus personajes pueden vivir allí. Di !house dentro para ver lo que puede hacer.", "a bought house, whole: the wider \"You bought\" line must not catch it")
	-- the client's language picker: a fresh pick always counts, the client's language alone only for a character
	-- that has never chosen, and a language the game has no translation for never
	SpireTest.eq(SpireI18n.fromClient(nil, "pt", false), "pt", "never chosen: the client's language is taken")
	SpireTest.eq(SpireI18n.fromClient("es", "pt", false), nil, "chosen before: the client's language alone changes nothing")
	SpireTest.eq(SpireI18n.fromClient("es", "pt", true), "pt", "a fresh pick in the client replaces it")
	SpireTest.eq(SpireI18n.fromClient("pt", "pt", true), nil, "the same language again: nothing to do")
	SpireTest.eq(SpireI18n.fromClient(nil, "de", true), nil, "no German: the game has no translation for it")
	SpireTest.eq(SpireI18n.fromClient(nil, nil, true), nil, "no language named")
	SpireTest.eq(SpireI18n.translate("es", "Ember Strike has learned Brand: it leaves the monster burning."),
		"Ember Strike ha aprendido Brand: deja al monstruo ardiendo.", "spell gain, its part translated too")
end)
