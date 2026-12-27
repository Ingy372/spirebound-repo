-- SP2 (2026-12-21): the four class clocks of docs/superpowers/specs/2026-12-21-spell-progression-design.md section 3.
-- Pure checks of lib/spirebound/spells.lua; the real casts are tools/loadtest.py review --only SP2.
local CLOCK = {
	[4] = { -- Vanguard
		{ 1, "Heavy Strike" },
		{ 3, "Second Wind" },
		{ 5, "Shield Bash" },
		{ 9, "Rending Blow" },
		{ 12, "Crescent Cut" },
		{ 15, "Rally Cry" },
		{ 18, "Whirlwind" },
		{ 20, "Challenge" },
		{ 21, "Iron Reach" },
		{ 23, "Charge" },
		{ 26, "Bloodoath Strike" },
		{ 29, "Iron Hide" },
		{ 32, "Earthsplitter" },
		{ 34, "Intimidate" },
		{ 38, "Sunder" },
		{ 41, "Counterguard" },
		{ 45, "Tremor Stomp" },
		{ 49, "Battle Hymn" },
		{ 56, "Standard of Defiance" },
		{ 60, "Guardian Stance" },
	},
	[3] = { -- Ranger
		{ 1, "Piercing Shot" },
		{ 4, "Field Dressing" },
		{ 7, "Double Nock" },
		{ 11, "Recoil Shot" },
		{ 13, "Keen Sight" },
		{ 14, "Pinning Shot" },
		{ 16, "Scatter Shot" },
		{ 22, "Tracker's Mark" },
		{ 24, "Ricochet" },
		{ 25, "Hawk's Retreat" },
		{ 27, "Caltrops" },
		{ 30, "Radiant Shot" },
		{ 32, "Swift Foot" },
		{ 34, "Breach Arrow" },
		{ 36, "Mercy Shot" },
		{ 41, "Camouflage" },
		{ 44, "Sunburst Volley" },
		{ 47, "Lance Shot" },
		{ 55, "Eagle Eye" },
		{ 58, "Rapid Volley" },
	},
	[1] = { -- Arcanist
		{ 1, "Ember Strike" },
		{ 4, "Mending Spark" },
		{ 6, "Cinder Burst" },
		{ 7, "Mana Ward" },
		{ 9, "Volt Strike" },
		{ 12, "Arc Bolt" },
		{ 14, "Fireburst Wave" },
		{ 17, "Ember Barrage" },
		{ 21, "Repulse" },
		{ 22, "Arc Beam" },
		{ 24, "Emberfield" },
		{ 26, "Gale Step" },
		{ 27, "Conjure Fire Rune" },
		{ 29, "Blink" },
		{ 34, "Conjure Barrier Rune" },
		{ 37, "Gravity Well" },
		{ 40, "Tailwind" },
		{ 43, "Conjure Strike Rune" },
		{ 46, "Summon Ember Sprite" },
		{ 49, "Static Field" },
		{ 55, "Stormcall" },
		{ 58, "Arcane Empower" },
	},
	[2] = { -- Mystic
		{ 1, "Frost Strike" },
		{ 2, "Dewfall" },
		{ 5, "Mend Other" },
		{ 7, "Mist Veil" },
		{ 8, "Thorn Strike" },
		{ 11, "Sapdrain" },
		{ 13, "Purify" },
		{ 16, "Hailshards" },
		{ 17, "Springtide" },
		{ 21, "Frost Wave" },
		{ 23, "Rimebind" },
		{ 25, "Bramble Patch" },
		{ 28, "Conjure Healing Rune" },
		{ 31, "Bloomburst" },
		{ 32, "Barkskin" },
		{ 34, "Vinewall" },
		{ 36, "Mass Mend" },
		{ 39, "Tidecrash" },
		{ 43, "Rejuvenate" },
		{ 46, "Conjure Binding Rune" },
		{ 48, "Summon Wolf Companion" },
		{ 54, "Thornfield" },
		{ 57, "Linked Mend" },
	},
}
local GAINS = {
	{ 4, 53, "Heavy Strike", "Hew" },
	{ 3, 18, "Piercing Shot", "Ambush" },
	{ 3, 52, "Recoil Shot", "Hobble" },
	{ 1, 31, "Ember Strike", "Brand" },
	{ 1, 52, "Ember Barrage", "Comet" },
	{ 2, 52, "Hailshards", "Spike" },
}
local SHARED = { Kindle = true, Wayfinder = true, Cleanse = true, Skystep = true, ["Hearth Ration"] = true, Quickstep = true }

local function rowNamed(name)
	for _, r in ipairs(SpireSpells.list) do
		if r.name == name then
			return r
		end
	end
end

SpireTest.add("spell ladder: every class learns each spell at the level its clock says", function()
	for voc, clock in pairs(CLOCK) do
		local listed = {}
		for _, e in ipairs(clock) do
			local row = rowNamed(e[2])
			SpireTest.eq(row ~= nil, true, e[2] .. " exists")
			if row then
				SpireTest.eq(SpireSpells.allowed(row, voc), true, e[2] .. " belongs to class " .. voc)
				SpireTest.eq(SpireSpells.levelFor(row, voc), e[1], e[2] .. " level")
				listed[e[2]] = true
			end
		end
		-- and nothing else of the class's own unlocks at or below 60
		for _, row in ipairs(SpireSpells.list) do
			if not row.lostArt and not row.style and not SHARED[row.name] and SpireSpells.allowed(row, voc) and SpireSpells.levelFor(row, voc) <= 60 then
				SpireTest.eq(listed[row.name] == true, true, row.name .. " is on class " .. voc .. "'s clock")
			end
		end
	end
end)

SpireTest.add("spell ladder: upgrades arrive at their level and not before", function()
	for _, g in ipairs(GAINS) do
		local row = rowNamed(g[3])
		local found = SpireSpells.gainsAt(g[2], g[1])
		local ok = false
		for _, f in ipairs(found) do
			ok = ok or (f.row == row and f.gain.name == g[4])
		end
		SpireTest.eq(ok, true, g[3] .. " learns " .. g[4] .. " at " .. g[2])
		SpireTest.eq(SpireSpells.effective(row, g[2] - 1), row, g[3] .. " is plain a level earlier")
		SpireTest.eq(SpireSpells.effective(row, g[2]) ~= row, true, g[3] .. " is changed at its level")
		SpireTest.eq(SpireSpells.effective(row, g[2]), SpireSpells.effective(row, 400), g[3] .. ": the same upgraded row every time")
	end
	local hew = SpireSpells.effective(rowNamed("Heavy Strike"), 53)
	SpireTest.eq(SpireSpells.riderBonus(hew, 0.3), 0.33, "Hew on a monster below a third")
	SpireTest.eq(SpireSpells.riderBonus(hew, 0.5), 0, "Hew on a healthy monster")
	SpireTest.eq(rowNamed("Heavy Strike").execute, nil, "the plain row is untouched")
end)

SpireTest.add("spell ladder: folded spells are gone, and Double Nock becomes Rapid Volley", function()
	for voc = 1, 4 do
		SpireTest.eq(SpireSpells.allowed(rowNamed("Ambush Shot"), voc), false, "Ambush Shot is nobody's")
		SpireTest.eq(SpireSpells.allowed(rowNamed("Searing Brand"), voc), false, "Searing Brand is nobody's")
	end
	SpireTest.eq(rowNamed("Double Nock").untilLevel, SpireSpells.levelFor(rowNamed("Rapid Volley"), 3), "Double Nock ends where Rapid Volley starts")
	local level, names = SpireSpells.nextUnlock(52, 4)
	SpireTest.eq(level .. ":" .. table.concat(names, ","), "53:Heavy Strike: Hew", "the next unlock can be an upgrade")
end)

SpireTest.add("spell ladder: the new shape and the big moments", function()
	local front = SpireSpells.areaOffsets("front3", 1) -- facing east
	SpireTest.eq(#front, 3, "Crescent Cut covers three squares")
	for _, t in ipairs(front) do
		SpireTest.eq(t.dx == 1 and math.abs(t.dy) <= 1, true, "all three directly in front")
	end
	-- no two classes share a big moment, and none falls on the gear moments at 10, 19 and 20
	local BIG = { [4] = { "Crescent Cut", "Whirlwind", "Earthsplitter", "Tremor Stomp" }, [3] = { "Scatter Shot", "Ricochet", "Radiant Shot", "Sunburst Volley", "Lance Shot" },
		[1] = { "Cinder Burst", "Fireburst Wave", "Arc Beam", "Stormcall" }, [2] = { "Springtide", "Frost Wave", "Mass Mend", "Thornfield" } }
	local seen = {}
	for voc, names in pairs(BIG) do
		for _, n in ipairs(names) do
			local l = SpireSpells.levelFor(rowNamed(n), voc)
			SpireTest.eq(seen[l], nil, n .. " shares level " .. l .. " with " .. tostring(seen[l]))
			SpireTest.eq(l ~= 10 and l ~= 19 and l ~= 20, true, n .. " keeps off the gear levels")
			seen[l] = n
		end
	end
end)
