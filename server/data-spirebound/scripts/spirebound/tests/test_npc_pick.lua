-- NF1: one NPC answers a greeting (scripts/spirebound/npc_pick.lua). The rule, then every pair of Floor 1 NPCs that
-- stand within hearing of each other, from their real places on the map. The same pairs are spoken to through real
-- network packets by tools/loadtest.py review --only NF1.

local P = SpireNpcPick

SpireTest.add("NF1: the picker's rule (named, busy, facing, nearest, ties by name)", function()
	local ivo, quill = { name = "Alchemist Ivo", x = 10, y = 9 }, { name = "Tailor Quill", x = 14, y = 9 }
	local c = { ivo, quill }
	SpireTest.eq(P.choose(11, 10, DIRECTION_WEST, "hi", c, false).name, "Alchemist Ivo", "facing Ivo: Ivo")
	SpireTest.eq(P.choose(13, 10, DIRECTION_EAST, "hi", c, false).name, "Tailor Quill", "facing Quill: Quill")
	SpireTest.eq(P.choose(11, 10, DIRECTION_WEST, "hi quill", c, false).name, "Tailor Quill", "saying the name wins over facing")
	SpireTest.eq(P.choose(11, 10, DIRECTION_WEST, "hello tailor", c, false).name, "Tailor Quill", "the title works too")
	SpireTest.eq(P.choose(11, 10, DIRECTION_SOUTH, "hi", c, false).name, "Alchemist Ivo", "facing neither: the nearest")
	local pick, why = P.choose(11, 10, DIRECTION_WEST, "hi", c, true)
	SpireTest.eq(pick == nil and why == "busy", true, "already talking to another NPC: nobody new answers")
	SpireTest.eq(P.choose(11, 10, DIRECTION_WEST, "hi ivo", c, true).name, "Alchemist Ivo", "unless the player names one")
	local a, b = { name = "Zed", x = 9, y = 10 }, { name = "Abe", x = 13, y = 10 }
	SpireTest.eq(P.choose(11, 10, DIRECTION_SOUTH, "hi", { a, b }, false).name, "Abe", "a tie goes by name")
	SpireTest.eq(P.choose(11, 10, DIRECTION_SOUTH, "hi", { b, a }, false).name, "Abe", "whatever order they bid in")
	local none, why2 = P.choose(11, 10, DIRECTION_WEST, "hi bryn", c, false, { "Quartermaster Bryn" })
	SpireTest.eq(none == nil and why2 == "elsewhere", true, "naming an NPC too far away to hear: the neighbours stay quiet")
	SpireTest.eq(P.named("hi there", "Guide Pell"), false, "an ordinary greeting names nobody")
	SpireTest.eq(P.named("hi ivory", "Alchemist Ivo"), false, "only whole words count")
	SpireTest.eq(P.installed, true, "the shared NPC code is hooked")
end)

SpireTest.add("NF1: every Floor 1 and 2 pair in hearing of each other: the one you face answers, a name picks the other", function()
	local pairs_ = P.npcPairs(P.FLOORS)
	SpireTest.eq(#pairs_ >= 6, true, "the known neighbours are found (" .. #pairs_ .. " pairs)")
	local names, bad = {}, {}
	for _, pr in ipairs(pairs_) do
		local c = { { name = pr.a.name, x = pr.a.pos.x, y = pr.a.pos.y }, { name = pr.b.name, x = pr.b.pos.x, y = pr.b.pos.y } }
		local face = P.choose(pr.spot.x, pr.spot.y, pr.dir, "hi", c, false)
		local word = P.nameWords(pr.b.name)
		local other = P.choose(pr.spot.x, pr.spot.y, pr.dir, "hi " .. word[#word], c, false)
		if face.name ~= pr.a.name or other.name ~= pr.b.name then
			bad[#bad + 1] = pr.a.name .. "/" .. pr.b.name
		end
		names[#names + 1] = pr.a.name .. " > " .. pr.b.name
	end
	logger.info("[Spirebound] NF1 Floor 1 and 2 NPC pairs within hearing ({}): {}", #names, table.concat(names, "; "))
	SpireTest.eq(#bad, 0, "every pair picks right: " .. table.concat(bad, ", "))
	local f2 = P.townNpcs({ [2] = true })
	logger.info("[Spirebound] NF1 Floor 2 NPCs in the check: {}", #f2)
	SpireTest.eq(#f2 >= 15, true, "Floor 2's people, map and script-placed, are in the check (" .. #f2 .. ")")
	local found = table.concat(names, ";")
	for _, want in ipairs({ "Alchemist Ivo > Tailor Quill", "Merchant Wenna > Quartermaster Bryn", "Weaponsmith Garrick > Armorer Hesta" }) do
		SpireTest.eq(found:find(want, 1, true) ~= nil, true, "the night run's pair " .. want .. " is in the list")
	end
end)
