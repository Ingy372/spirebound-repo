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
	-- the night run of 2026-12-23: beside Taskmaster Rhen, facing east, Bounty Warden Cass (four tiles off) answered
	local rhen, cass = { name = "Taskmaster Rhen", x = 1254, y = 1269 }, { name = "Bounty Warden Cass", x = 1258, y = 1270 }
	for _, d in ipairs({ DIRECTION_NORTH, DIRECTION_EAST, DIRECTION_SOUTH, DIRECTION_WEST }) do
		SpireTest.eq(P.choose(1254, 1270, d, "hi", { rhen, cass }, false).name, "Taskmaster Rhen",
			"beside Rhen, facing " .. d .. ": Rhen, not Cass four tiles off")
	end
	SpireTest.eq(P.choose(1254, 1270, DIRECTION_EAST, "hi cass", { rhen, cass }, false).name, "Bounty Warden Cass",
		"naming Cass still reaches her")
	local across = { name = "Banker Ansel", x = 20, y = 8 }
	local beside = { name = "Guildwarden Sela", x = 19, y = 10 }
	SpireTest.eq(P.choose(20, 10, DIRECTION_NORTH, "hi", { across, beside }, false).name, "Banker Ansel",
		"both within reach: the one faced across the counter answers")
	SpireTest.eq(P.choose(20, 10, DIRECTION_NORTH, "hi", { across }, { { x = 16, y = 12 } }).name, "Banker Ansel",
		"a conversation left open four tiles off does not keep the banker quiet")
	local held, whyHeld = P.choose(20, 10, DIRECTION_NORTH, "hi", { across }, { { x = 21, y = 11 } })
	SpireTest.eq(held == nil and whyHeld == "busy", true, "one left open within reach still holds")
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

-- The night run of 2026-12-23 (Rhen and Cass, Ansel and Sela): every NPC on Floors 1 and 2 has a tile beside it (or
-- across its counter) where a player saying "hi" gets that NPC whichever way they face; the bankers are checked by name.
SpireTest.add("NF1: every Floor 1 and 2 NPC answers 'hi' from beside it, whichever way the player faces", function()
	local list = P.townNpcs(P.FLOORS)
	local bad, bankers = {}, 0
	for _, a in ipairs(list) do
		local ap = a.home -- where it stands (it walks a step from there; the check is the same from one boot to the next)
		local ok, spots = false, 0
		for r = 1, P.REACH do
			for dx = -r, r do
				for dy = -r, r do
					local spot = Position(ap.x + dx, ap.y + dy, ap.z)
					local t = Tile(spot)
					if not ok and math.max(math.abs(dx), math.abs(dy)) == r and t and t:isWalkable(false, false, false, false, true) then
						-- (house tiles count: a manor's owner stands there to talk to the steward, the housekeeper, the cat)
						spots = spots + 1
						local cands = {}
						for _, b in ipairs(list) do
							local bp = b.home -- an NPC hears 4 tiles out
							if bp.z == ap.z and math.max(math.abs(bp.x - spot.x), math.abs(bp.y - spot.y)) <= 4 then
								cands[#cands + 1] = { name = b.name, x = bp.x, y = bp.y }
							end
						end
						local all = true
						for _, d in ipairs({ DIRECTION_NORTH, DIRECTION_EAST, DIRECTION_SOUTH, DIRECTION_WEST }) do
							local pick = P.choose(spot.x, spot.y, d, "hi", cands, false)
							all = all and pick ~= nil and pick.name == a.name
						end
						ok = all
					end
				end
			end
			if spots > 0 then
				break -- the nearest ring a player can stand on is where they talk from
			end
		end
		if a.name:find("Banker", 1, true) then
			bankers = bankers + 1
		end
		if not ok then
			bad[#bad + 1] = a.name .. string.format(" (%d,%d,%d)", ap.x, ap.y, ap.z)
		end
	end
	logger.info("[Spirebound] NF1 NPCs with no tile where 'hi' always gets them ({}): {}", #bad, table.concat(bad, "; "))
	SpireTest.eq(bankers >= 4, true, "the bankers are in the check (" .. bankers .. ")")
	SpireTest.eq(#bad, 0, "every NPC has a tile where 'hi' always gets it: " .. table.concat(bad, ", "))
end)

SpireTest.add("first hours: a new hi within reach starts an open talk over (Maelis and Tolliver seemed to ignore hi)", function()
	local maelis = { x = 1325, y = 1341 }
	SpireTest.eq(P.restart(maelis, { x = 1325, y = 1343 }), true, "two tiles in front of her desk: she says hello again")
	SpireTest.eq(P.restart(maelis, { x = 1325, y = 1342 }), true, "right beside her: hello again")
	SpireTest.eq(P.restart(maelis, { x = 1325, y = 1345 }), false, "four tiles off: the open talk is left alone")
	SpireTest.eq(P.greetOrBye("hi"), "greet", "hi is a greeting")
	SpireTest.eq(P.greetOrBye("Hello Maelis"), "greet", "hello with a name too")
	SpireTest.eq(P.greetOrBye("bye"), "bye", "bye")
	SpireTest.eq(P.greetOrBye("arcanist"), nil, "any other word: neither")
	SpireTest.eq(P.greetOrBye("this is high"), nil, "a word that only contains hi: neither")
end)
