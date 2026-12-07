-- The numbers player-facing text states, read from the same place as the rule itself (Floor 1 review gap 6,
-- docs/reviews/floor1-content-inventory-2026-12-07.md: four texts gave levels the game does not use).
-- Text writes a fact as #name# and passes through SpireFacts.fill(text) when it is shown, so a text cannot drift
-- from its rule again. tools/check_stated_numbers.py checks the texts that still write a number out (translated
-- lines, the website), and scripts/spirebound/tests/test_facts.lua checks the filled ones in the running game.
SpireFacts = SpireFacts or {}
local F = SpireFacts

-- Rules that had no shared home before (their scripts read them from here)
F.PRIEST_HEAL_LEVEL = 50 -- Priest Odran heals for free below this level (catch-up for new climbers)
F.PROMOTION_LEVEL = 20 -- the Ascendancy promotes from this level

local function step(key)
	for _, s in ipairs(SpireClimb and SpireClimb.FLOOR1 or {}) do
		if s.key == key then
			return s
		end
	end
	return {}
end

-- The level by which every path has learned a spell of this kind (kinds: a list of SpireSpells kinds)
local function spellLevel(kinds)
	local want = {}
	for _, k in ipairs(kinds) do
		want[k] = true
	end
	local worst
	for voc = 1, 4 do
		local best
		for _, s in ipairs(SpireSpells and SpireSpells.list or {}) do
			if want[s.kind] and not s.style and not s.lostArt and type(s.level) == "number" and type(s.voc) == "table" then
				for _, v in ipairs(s.voc) do
					if v == voc and (not best or s.level < best) then
						best = s.level
					end
				end
			end
		end
		if best and (not worst or best > worst) then
			worst = best
		end
	end
	return worst
end

-- name -> number, read fresh each time (several grow or are set at run time)
function F.values()
	local houseLevel = 20
	if configManager and configKeys and configKeys.HOUSE_BUY_LEVEL then
		houseLevel = configManager.getNumber(configKeys.HOUSE_BUY_LEVEL)
	end
	return {
		pvp = SpirePvP and SpirePvP.protectedBelow() or 20,
		pvp_opt_out = SpireArbiter and SpireArbiter.OPT_OUT_LEVEL or 10,
		free_death = Difficulty and Difficulty.FREE_DEATH_LEVEL or 30,
		first_attack = spellLevel({ "attack_target" }),
		first_heal = spellLevel({ "heal_self", "heal_target" }),
		weapon = SpireGear and SpireGear.MAIN_LEVEL or step("weapon").level,
		bandits = step("iron2").level,
		gate_level = step("gate_hound").level,
		gate_party = step("gate_hound").party,
		axe_level = step("axe_lord").level,
		axe_party = step("axe_lord").party,
		house = houseLevel,
		promotion = F.PROMOTION_LEVEL,
		priest_heal = F.PRIEST_HEAL_LEVEL,
		oath = SpireOathroom and SpireOathroom.LEVEL or nil,
		camp = SpireCampData and SpireCampData.minLevel or nil,
	}
end

-- Replaces each #name# with its number (unknown names stay as written, so the test can find them)
function F.fill(text)
	if type(text) ~= "string" or not text:find("#", 1, true) then
		return text
	end
	local v = F.values()
	return (text:gsub("#([%a_]+)#", function(name)
		if v[name] ~= nil then
			return tostring(v[name])
		end
	end))
end
