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

-- 6.3, third batch: a giver's line is built from parts (offer, reward, "Say {yes} or {no}."), and a step sits inside
-- "Not done yet: ...". Every Floor 1 quest and every keeper line must come out whole in both languages.
SpireTest.add("languages: Floor 1's quests and keepers come out whole, never half English", function()
	local T = SpireI18n.translate
	local q = SpireQuests.get("q1_1")
	local offer = q.offer .. " " .. SpireQuests.rewardText(q.reward) .. " Say {yes} or {no}."
	local pt = T("pt", offer)
	for _, part in ipairs({ "Cace 15 Bristle Boars", "Recompensa: 600 de ouro, ", "Diga {yes} ou {no}." }) do
		SpireTest.eq(pt:find(part, 1, true) ~= nil, true, "an offer, its reward and the question, each part translated: " .. pt)
	end
	SpireTest.eq(T("es", "Not done yet: " .. string.format(q.step, 3, 15)),
		"Aún no has terminado: Caza Bristle Boars en el prado de los jabalíes (al suroeste de Hearthgate): 3 de 15.",
		"a step inside a line is translated too")
	SpireTest.eq(T("pt", "Say {yes} or {no}. A sentence nobody translated."), "Say {yes} or {no}. A sentence nobody translated.",
		"a line with one unknown part stays all English")
	local missing = {}
	for _, lang in ipairs({ "pt", "es" }) do
		for _, quest in ipairs(SpireQuests.list) do
			local plain = quest.floor == 1 and quest.offer ~= "" and (not quest.kind or quest.kind == "collect" or quest.kind == "escort" or quest.kind == "deliver")
			if plain then
				local rw = SpireQuests.rewardText(quest.reward)
				local lines = { quest.offer .. (rw ~= "" and (" " .. rw) or "") .. " Say {yes} or {no}.", quest.report, quest.thanks }
				if quest.kind ~= "deliver" then
					table.insert(lines, "Not done yet: " .. string.format(quest.step, 1, quest.count or 1))
				end
				for _, choice in pairs(quest.choices or {}) do
					table.insert(lines, choice.thanks)
				end
				for _, line in ipairs(lines) do
					if T(lang, line) == line then
						table.insert(missing, lang .. " " .. quest.id .. ": " .. line:sub(1, 50))
					end
				end
			end
		end
		for key, text in pairs(SpireTeasers.TEXT) do
			for part, line in pairs(text) do
				if T(lang, line) == line then
					table.insert(missing, lang .. " keeper " .. key .. "." .. part)
				end
			end
		end
	end
	SpireTest.eq(table.concat(missing, "; "), "", "every Floor 1 quest line and keeper line has its translation")
end)

-- 6.3, fourth batch: Floor 1's secret riddles, where they reach the player (a bottle's note, a rumour)
SpireTest.add("languages: Floor 1's riddles and rumours in Portuguese and Spanish", function()
	local T = SpireI18n.translate
	local missing = {}
	for _, lang in ipairs({ "pt", "es" }) do
		for _, s in ipairs(SpireSecrets.list) do
			if s.floor == 1 and s.hint and T(lang, s.hint) == s.hint then
				table.insert(missing, lang .. " " .. s.id)
			end
		end
	end
	SpireTest.eq(table.concat(missing, ", "), "", "every Floor 1 riddle has its translation")
	local s2 = SpireSecrets.list[2]
	local note = T("pt", "A note in a shaky hand: \"" .. s2.hint .. "\" (Your Journal keeps the riddle.)")
	SpireTest.eq(note:find(T("pt", s2.hint), 1, true) ~= nil and note:find("Um bilhete", 1, true) == 1, true,
		"a bottle's note carries the riddle in the same language: " .. note)
	SpireTest.eq(T("es", "Hunters whisper that something bigger than the rest leads the beasts of Wolf Copse. (Your Journal's Discoveries page remembers it.)"),
		"Los cazadores susurran que algo más grande que el resto guía a las bestias de Wolf Copse. (La página de Descubrimientos de tu Diario lo recuerda.)",
		"a rumour names the ground in its place")
end)

-- 6.3, fifth batch: the First Climb (Floor 1's story): every chapter's offer, step and thanks, the choice, the townsfolk
SpireTest.add("languages: the First Climb's eight chapters in Portuguese and Spanish", function()
	local T = SpireI18n.translate
	local missing = {}
	for _, lang in ipairs({ "pt", "es" }) do
		local lines = { SpireFirstClimb.REPORT, (SpireFirstClimb.monumentHeader(false):gsub("\n$", "")) }
		for _, q in ipairs(SpireFirstClimb.CHAPTERS) do
			local rw = SpireQuests.rewardText(q.reward)
			table.insert(lines, q.offer .. (rw ~= "" and (" " .. rw) or "") .. " Say {yes} or {no}.")
			if q.thanks ~= "" then
				table.insert(lines, q.thanks)
			end
			for _, s in ipairs(q.steps) do
				table.insert(lines, "Not done yet: " .. (s.count and string.format(s.text, 1, s.count) or s.text))
			end
		end
		for _, c in pairs(SpireFirstClimb.CHOICES) do
			table.insert(lines, c.thanks)
		end
		for who, line in pairs(SpireFirstClimb.LORE) do
			table.insert(lines, line)
		end
		for _, line in ipairs(lines) do
			if T(lang, line) == line then
				table.insert(missing, lang .. ": " .. line:sub(1, 50))
			end
		end
	end
	SpireTest.eq(table.concat(missing, "; "), "", "every First Climb line has its translation")
end)

-- 6.3: After the Last Page (Floor 1's last story) and the Dusk writs
SpireTest.add("languages: Floor 1's last story and the Dusk writs in Portuguese and Spanish", function()
	local T = SpireI18n.translate
	local missing = {}
	for _, lang in ipairs({ "pt", "es" }) do
		local lines = {}
		for _, q in ipairs(SpireQuests.list) do
			if q.kind == "errand" then
				local rw = SpireQuests.rewardText(q.reward)
				table.insert(lines, q.offer .. (rw ~= "" and (" " .. rw) or "") .. " Say {yes} or {no}.")
				table.insert(lines, q.thanks)
				table.insert(lines, q.report)
				for _, s in ipairs(q.steps) do
					table.insert(lines, "Not done yet: " .. (s.count and string.format(s.text, 1, s.count) or s.text))
				end
			end
		end
		local D = SpireDuskData
		for _, gid in ipairs(D.order) do
			local g = D.grounds[gid]
			table.insert(lines, string.format("%s at dusk: %s. Its Dusk elite is %s. %d gold for the writ. Say {yes}.", g.title, g.trickText, g.elite, D.fee))
			table.insert(lines, SpireDusk.statusLine({ ground = gid, untilTime = 600, kills = 3 }, 0))
		end
		table.insert(lines, string.format("You hold %d Dusk Marks this week and %d in all. Three in a week pay %s; six pay %s.", 2, 9, D.week[1].text, D.week[2].text))
		for _, line in ipairs(lines) do
			local out = T(lang, line)
			if out == line or out:find(" gold for the writ", 1, true) or out:find("Dusk kills before", 1, true) or out:find("task points and", 1, true) then
				table.insert(missing, lang .. ": " .. line:sub(1, 60))
			end
		end
	end
	SpireTest.eq(table.concat(missing, "; "), "", "every line of the last story and the Dusk writs has its translation")
end)

-- 6.3: the First Climb's records are read in a book window, translated line by line
SpireTest.add("languages: the First Climb's records read in Portuguese and Spanish, every line", function()
	local T = SpireI18n.translate
	local missing = {}
	for _, lang in ipairs({ "pt", "es" }) do
		for _, r in ipairs(SpireFirstClimb.RECORDS) do
			for line in (r.text .. "\n"):gmatch("(.-)\n") do
				if line ~= "" and line ~= "- Aldric Vane" and T(lang, line) == line then
					table.insert(missing, lang .. " " .. r.id .. ": " .. line:sub(1, 40))
				end
			end
		end
	end
	SpireTest.eq(table.concat(missing, "; "), "", "every line of every record has its translation")
end)

-- 6.3, Floor 2: the Herd Road's eight chapters (tools/i18n_npc_floor2.py)
SpireTest.add("languages: the Herd Road in Portuguese and Spanish", function()
	local T = SpireI18n.translate
	local HR = SpireHighrest
	local missing = {}
	for _, lang in ipairs({ "pt", "es" }) do
		local lines = { HR.REPORT }
		for _, q in ipairs(HR.CHAPTERS) do
			local rw = SpireQuests.rewardText(q.reward)
			table.insert(lines, q.offer .. (rw ~= "" and (" " .. rw) or "") .. " Say {yes} or {no}.")
			if q.thanks and q.thanks ~= "" then
				table.insert(lines, q.thanks)
			end
			for _, s in ipairs(q.steps) do
				table.insert(lines, "Not done yet: " .. (s.count and string.format(s.text, 1, s.count) or s.text))
				if s.say then
					table.insert(lines, s.say)
				end
			end
		end
		for _, c in pairs(HR.CHOICES) do
			if c.thanks then
				table.insert(lines, c.thanks)
			end
		end
		for _, it in pairs(HR.ITEMS) do
			table.insert(lines, it.desc)
		end
		for _, line in ipairs(lines) do
			if T(lang, line) == line then
				table.insert(missing, lang .. ": " .. line:sub(1, 50))
			end
		end
	end
	SpireTest.eq(table.concat(missing, "; "), "", "every Herd Road line has its translation")
end)

-- 6.3, Floor 2: Highrest's people asked about their job, the first climb and the Highlands, and Floor 2's riddles
SpireTest.add("languages: Highrest's talk and Floor 2's riddles in Portuguese and Spanish", function()
	local T = SpireI18n.translate
	local missing = {}
	for _, lang in ipairs({ "pt", "es" }) do
		for name, p in pairs(SpireHighrest.PEOPLE or {}) do
			for _, key in ipairs({ "job", "climb", "highlands" }) do
				if p[key] and T(lang, p[key]) == p[key] then
					table.insert(missing, lang .. " " .. name .. "." .. key)
				end
			end
			for _, t in ipairs(p.talk or {}) do
				if T(lang, t.line) == t.line then
					table.insert(missing, lang .. " " .. name .. " talk")
				end
			end
		end
		for _, s in ipairs(SpireSecrets.list) do
			if s.floor == 2 and s.hint and T(lang, s.hint) == s.hint then
				table.insert(missing, lang .. " " .. s.id)
			end
		end
	end
	SpireTest.eq(table.concat(missing, ", "), "", "every Highrest talk line and Floor 2 riddle has its translation")
	SpireTest.eq(T("pt", "I'm Odila. A sentence nobody translated."), "I'm Odila. A sentence nobody translated.",
		"a line whose inner part is unknown stays all English")
end)

-- 6.3, Floor 2: the Highland records, read line by line
SpireTest.add("languages: the Highland records read in Portuguese and Spanish, every line", function()
	local T = SpireI18n.translate
	local missing = {}
	for _, lang in ipairs({ "pt", "es" }) do
		for _, r in ipairs(SpireHighrest.RECORDS) do
			for line in (r.text .. "\n"):gmatch("(.-)\n") do
				if line ~= "" and line ~= "- L. M.\"" and T(lang, line) == line then
					table.insert(missing, lang .. " " .. (r.id or "?") .. ": " .. line:sub(1, 40))
				end
			end
		end
	end
	SpireTest.eq(table.concat(missing, "; "), "", "every line of every Highland record has its translation")
end)

-- 6.3, Floor 2: the First Saddle (Stablehand Wyn, Ropemaker Iwan, Odell's stable)
SpireTest.add("languages: the First Saddle's people in Portuguese and Spanish", function()
	local T = SpireI18n.translate
	local missing = {}
	for _, lang in ipairs({ "pt", "es" }) do
		for key, line in pairs(SpireMounts.TEXT) do
			if key ~= "herd" then
				local filled = line:find("%%d") and string.format(line, 250) or line
				if T(lang, filled) == filled then
					table.insert(missing, lang .. " " .. key)
				end
			end
		end
	end
	SpireTest.eq(table.concat(missing, ", "), "", "every First Saddle line has its translation")
end)
