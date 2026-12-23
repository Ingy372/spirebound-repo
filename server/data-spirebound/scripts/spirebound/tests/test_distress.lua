-- Roadmap AI8: the distress flag. The cases are tools/distress.py's own (generated into distress_data.lua), so the
-- game and the helpers trip on exactly the same words: self-harm or harm in three languages, and the near-misses.
SpireTest.add("distress: words of self-harm or harm trip it in three languages, game talk does not", function()
	for _, c in ipairs(SpireDistressData.cases) do
		SpireTest.eq(SpireDistress.check(c[1]) ~= nil, c[2], c[1])
	end
	SpireTest.eq(SpireDistress.check("Quero morrer"), "pt", "Portuguese")
	SpireTest.eq(SpireDistress.check("quiero matarme"), "es", "Spanish")
	SpireTest.eq(SpireDistress.check("i want to die"), "en", "English")
	for lang, line in pairs(SpireDistressData.lines) do
		SpireTest.eq(line:find("%d") == nil, true, "no number or country in the " .. lang .. " line")
	end
	SpireTest.eq(SpireDistress.line("pt"):find("emergência") ~= nil, true, "each language has its own line")
	SpireTest.eq(SpireDistress.line("de"), SpireDistressData.lines.en, "another language: the English line")
end)
