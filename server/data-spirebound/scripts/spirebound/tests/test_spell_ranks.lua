-- SP2: spell ranks and the mana shield's rules (lib/spirebound/spell_ranks.lua); real casts: loadtest review --only SP2.
local function rowNamed(name)
	for _, r in ipairs(SpireSpells.list) do
		if r.name == name then
			return r
		end
	end
end

SpireTest.add("spell ranks: a ranked spell reaches rank 2 and 3 by casts, others stay rank 1", function()
	local ward, plain = rowNamed("Mana Ward"), rowNamed("Kindle")
	SpireTest.eq(SpireRanks.rank(ward, 0), 1, "a new shield")
	SpireTest.eq(SpireRanks.rank(ward, SpireRanks.WARD_CASTS[1] - 1), 1, "one cast short of rank 2")
	SpireTest.eq(SpireRanks.rank(ward, SpireRanks.WARD_CASTS[1]), 2, "rank 2")
	SpireTest.eq(SpireRanks.rank(ward, SpireRanks.WARD_CASTS[2]), 3, "rank 3")
	SpireTest.eq(SpireRanks.rank(ward, 1000000), 3, "never past rank 3")
	SpireTest.eq(SpireRanks.rank(plain, 1000000), 1, "a spell without ranks stays rank 1")
	local left, need = SpireRanks.toNext(ward, 10)
	SpireTest.eq(left .. "/" .. need, (SpireRanks.WARD_CASTS[1] - 10) .. "/" .. SpireRanks.WARD_CASTS[1], "casts to the next rank")
	SpireTest.eq(SpireRanks.toNext(ward, SpireRanks.WARD_CASTS[2]), nil, "nothing after rank 3")
	SpireTest.eq(SpireRanks.toNext(plain, 0), nil, "nothing for a spell without ranks")
end)

SpireTest.add("spell ranks: the shield pays less mana per hit as it ranks up, and never nothing", function()
	SpireTest.eq(SpireRanks.wardCost(100, 1), 100, "rank 1: point for point")
	SpireTest.eq(SpireRanks.wardCost(100, 2), 90, "rank 2")
	SpireTest.eq(SpireRanks.wardCost(100, 3), 80, "rank 3")
	SpireTest.eq(SpireRanks.wardCost(1, 3), 1, "a hit of 1 still costs 1")
	SpireTest.eq(SpireRanks.wardCost(0, 3), 0, "nothing costs nothing")
	local paid, rest = SpireRanks.wardSplit(100, 500, 3)
	SpireTest.eq(paid .. "/" .. rest, "80/0", "enough mana: the shield takes it all")
	paid, rest = SpireRanks.wardSplit(100, 40, 3)
	SpireTest.eq(paid .. "/" .. rest, "40/50", "the last 40 mana covers 50 damage at rank 3; the rest reaches health")
	paid, rest = SpireRanks.wardSplit(100, 40, 1)
	SpireTest.eq(paid .. "/" .. rest, "40/60", "at rank 1 it covers 40")
	for rank = 2, 3 do
		SpireTest.eq(SpireRanks.WARD_COST[rank] < SpireRanks.WARD_COST[rank - 1] and SpireRanks.WARD_COST[rank] >= 0.75, true, "rank " .. rank .. " is cheaper, but never by more than a quarter")
	end
end)

SpireTest.add("spell ranks: the shield warns once when mana falls through a quarter", function()
	SpireTest.eq(SpireRanks.wardWarns(600, 450, 2000, nil, 100), true, "falls through the line")
	SpireTest.eq(SpireRanks.wardWarns(1500, 1400, 2000, nil, 100), false, "well above")
	SpireTest.eq(SpireRanks.wardWarns(400, 300, 2000, nil, 100), false, "already below")
	SpireTest.eq(SpireRanks.wardWarns(600, 450, 2000, 95, 100), false, "warned a moment ago")
	SpireTest.eq(SpireRanks.wardWarns(600, 450, 2000, 80, 100), true, "warned long enough ago")
end)

SpireTest.add("spell ranks: each caster has one shield at level 7, the fighters none", function()
	SpireTest.eq(SpireRanks.wardRow(1).name, "Mana Ward", "Arcanist")
	SpireTest.eq(SpireRanks.wardRow(2).name, "Mist Veil", "Mystic")
	SpireTest.eq(SpireRanks.wardRow(3), nil, "Ranger")
	SpireTest.eq(SpireRanks.wardRow(4), nil, "Vanguard")
	for voc = 1, 2 do
		local row = SpireRanks.wardRow(voc)
		SpireTest.eq(SpireSpells.levelFor(row, voc) .. "/" .. row.mana, "7/20", "Jay's rule (Q155): level 7 and cheap")
	end
end)

SpireTest.add("spell ranks: the casters' step is in the fold table, the fighters' fold untouched", function()
	for voc = 1, 2 do
		SpireTest.eq(SpireFold.mult(voc, 10), 1, "no step up to level 10")
		SpireTest.eq(SpireFold.mult(voc, 16) > 1 and SpireFold.mult(voc, 16) < SpireFold.mult(voc, 22), true, "it rises between 10 and 22")
		SpireTest.eq(SpireFold.mult(voc, 22), SpireFold.mult(voc, 60), "held from 22")
		SpireTest.eq(SpireFold.mult(voc, 22) <= 1.4, true, "short of parity")
	end
	SpireTest.eq(SpireFold.mult(4, 22) > 2, true, "the Vanguard keeps its fold")
end)

SpireTest.add("spell ranks: three signature spells per class, 5% and 10% stronger, with their own looks per rank", function()
	local want = { [4] = "Heavy Strike/Whirlwind/Earthsplitter", [3] = "Piercing Shot/Scatter Shot/Ricochet", [1] = "Ember Strike/Fireburst Wave/Arc Beam", [2] = "Frost Strike/Mend Other/Frost Wave" }
	for voc, names in pairs(want) do
		local got = {}
		for _, row in ipairs(SpireSpells.list) do
			if row.ranks == true and SpireSpells.allowed(row, voc) then
				table.insert(got, { name = row.name, level = SpireSpells.levelFor(row, voc) })
				SpireTest.eq(#(row.evolve or {}), 2, row.name .. " has a look for rank 2 and for rank 3")
				local one, two, three = SpireSpells.visuals(row, 60, 1), SpireSpells.visuals(row, 60, 2), SpireSpells.visuals(row, 60, 3)
				local function key(v)
					return tostring(v.cast) .. "/" .. tostring(v.shoot) .. "/" .. tostring(v.effect) .. "/" .. tostring(v.impact2)
				end
				SpireTest.eq(key(one) ~= key(two) and key(two) ~= key(three), true, row.name .. " looks different at each rank")
				SpireTest.eq(key(SpireSpells.visuals(row, 200, 1)), key(one), row.name .. ": the look follows the rank, not the level")
			end
		end
		table.sort(got, function(a, b)
			return a.level < b.level
		end)
		local list = {}
		for _, g in ipairs(got) do
			table.insert(list, g.name)
		end
		SpireTest.eq(table.concat(list, "/"), names, "signature spells of class " .. voc)
	end
	local heavy, bash = rowNamed("Heavy Strike"), rowNamed("Shield Bash")
	SpireTest.eq(SpireRanks.strength(heavy, 0), 1, "rank 1")
	SpireTest.eq(SpireRanks.strength(heavy, 400), 1.05, "rank 2")
	SpireTest.eq(SpireRanks.strength(heavy, 2500), 1.10, "rank 3")
	SpireTest.eq(SpireRanks.strength(bash, 99999), 1, "a spell without ranks never grows")
	SpireTest.eq(SpireRanks.strength(rowNamed("Mana Ward"), 99999), 1, "the shield's rank is its mana cost, not its strength")
	SpireTest.eq(SpireRanks.line(heavy, 212), "Rank 1: 212 of 400 casts to rank 2", "the spell list's line")
	SpireTest.eq(SpireRanks.line(heavy, 400), "Rank 2: 400 of 2500 casts to rank 3", "at rank 2")
	SpireTest.eq(SpireRanks.line(heavy, 2600), "Rank 3, the highest (2600 casts)", "at rank 3")
end)

SpireTest.add("spell ranks: the spell list is told the ranked spells you have and one next unlock, nothing more", function()
	local p = SpireRanks.payload(12, 4, { ["heavy strike"] = 450 })
	SpireTest.eq(p.t, "spellranks", "the message kind")
	SpireTest.eq(#p.list, 1, "a level 12 Vanguard has one ranked spell (Whirlwind comes at 18)")
	SpireTest.eq(p.list[1].name .. "/" .. p.list[1].rank .. "/" .. p.list[1].casts .. "/" .. p.list[1].need, "Heavy Strike/2/450/2500", "its rank and count")
	SpireTest.eq(p.nextName .. "/" .. p.nextLevel, "Skystep/14", "the next unlock: a name and a level (Skystep is every class's)")
	SpireTest.eq(p.levels and p.levels["Cleanse"], 12, "the list is told this class's own level for a spell every class learns (a Vanguard's Cleanse is 12)")
	SpireTest.eq(p.levels and p.levels["Heavy Strike"], nil, "a class's own spell needs no such note")
	-- style abilities and Lost Arts are not known spells until earned (seen 2026-12-22: the list showed Hearthbreaker as known)
	SpireTest.eq(p.told, 1, "the list is told which special spells are not owned")
	SpireTest.eq(p.held["Hearthbreaker"] and p.held["Hearthbreaker"].kind, "Style ability", "a Vanguard without Mastery 10 does not own Hearthbreaker")
	SpireTest.eq(p.held["Hearthbreaker"].why:find("Mastery reaches 10", 1, true) ~= nil, true, "and is told how it is earned")
	SpireTest.eq(p.held["Shieldwall Vow"] and p.held["Shieldwall Vow"].why:find(" path: ", 1, true) ~= nil, true, "a path's ability names its path")
	SpireTest.eq(p.held["Heavy Strike"], nil, "an ordinary spell is never held")
	SpireTest.eq(p.held["Ember Crown"], nil, "another class's style ability is not this class's business")
	local lost = 0
	for _, e in pairs(p.held) do
		lost = lost + (e.kind == "Lost Art" and 1 or 0)
	end
	SpireTest.eq(lost > 0, true, "a Lost Art not yet learned is held too")
	local own = SpireRanks.payload(12, 4, {}, function(row) return row.name == "Hearthbreaker" end)
	SpireTest.eq(own.held["Hearthbreaker"], nil, "an owned style ability is an ordinary spell in the list")
	SpireTest.eq(own.held["Shieldwall Vow"] ~= nil, true, "the others stay held")
	-- what counts toward a rank (the exploit review's farming routes)
	SpireTest.eq(SpireRanks.realFoe({ monster = true, experience = 35 }), true, "a hit on a monster that gives experience counts")
	SpireTest.eq(SpireRanks.realFoe(nil), false, "a cast that hits nothing does not count")
	SpireTest.eq(SpireRanks.realFoe({ monster = false, experience = 0 }), false, "a strike on a friend does not count")
	SpireTest.eq(SpireRanks.realFoe({ monster = true, experience = 0 }), false, "a monster that gives no experience does not count")
	SpireTest.eq(SpireRanks.realFoe({ monster = true, summon = true, experience = 35 }), false, "a summon or companion does not count")
	SpireTest.eq(SpireRanks.realFoe({ monster = true, experience = 35, pz = true }), false, "nothing counts in a protection zone")
	SpireTest.eq(SpireRanks.healCredit(120, 0), 0, "a heal of health no monster took does not count")
	SpireTest.eq(SpireRanks.healCredit(0, 300), 0, "topping up a full bar does not count")
	SpireTest.eq(SpireRanks.healCredit(120, 80), 80, "a heal counts for the health a monster took")
	SpireTest.eq(SpireRanks.owedNow(30, 30), 30, "health a monster took is owed while it is missing")
	SpireTest.eq(SpireRanks.owedNow(30, 0), 0, "once it has grown back by itself nothing is owed")
	SpireTest.eq(SpireRanks.owedNow(30, 12), 12, "what is still missing is still owed")
	SpireTest.eq(SpireRanks.owedNow(nil, 50), 0, "no monster hit, nothing owed")
	SpireTest.eq(SpireRanks.against(3, true), 1, "a rank gives nothing against a player")
	SpireTest.eq(SpireRanks.against(3, false), 3, "against a monster the rank holds")
	local a = SpireRanks.payload(30, 1, {})
	SpireTest.eq(#a.list, 4, "a level 30 Arcanist: three signature spells and the shield")
	local top = SpireRanks.payload(700, 4, {})
	SpireTest.eq(top.nextLevel >= 0 and type(top.nextName) == "string", true, "past the last unlock the message still has its fields")
	for k in pairs(p) do
		SpireTest.eq(k == "t" or k == "list" or k == "levels" or k == "nextName" or k == "nextLevel" or k == "told" or k == "held", true, "no other field goes to the client: " .. k)
	end
end)

SpireTest.add("spell ranks: every class has big moments, each with an effect to play at the unlock", function()
	for voc = 1, 4 do
		local n = 0
		for _, row in ipairs(SpireSpells.list) do
			if row.big and SpireSpells.allowed(row, voc) and not row.style then
				n = n + 1
				SpireTest.eq(SpireSpells.visuals(row, 60, 3).effect ~= nil, true, row.name .. " has an effect for its unlock")
			end
		end
		SpireTest.eq(n >= 3, true, "class " .. voc .. " has at least three big unlocks, got " .. n)
	end
end)
