-- The damage meter of measured hunting (tools/nightrun/measure.py, roadmap SK1): on a server started with
-- SPIRE_DMGSTAT=1 (the night server only), what each player deals to monsters is added up by source and written to
-- the server log twice a minute. It changes nothing in the game and is not even loaded on Jay's server.
if os.getenv("SPIRE_DMGSTAT") ~= "1" then
	return
end

SpireMeter = { totals = {} }

-- weapon: the ordinary hit of the weapon in hand (blade, arrow, wand); spell: a cast spell; skill: a shelved
-- sword skill (only where legacy/sword_skills is loaded again)
function SpireMeter.add(player, target, amount, origin)
	local t = SpireMeter.totals[player:getGuid()]
	if not t then
		t = { name = player:getName(), weapon = 0, spell = 0, skill = 0 }
		SpireMeter.totals[player:getGuid()] = t
	end
	local kind = "weapon"
	if origin == ORIGIN_SPELL then
		kind = (SwordSkills and SwordSkills.castingNow) and "skill" or "spell"
	end
	t[kind] = t[kind] + math.min(amount, target:getHealth()) -- what the monster really lost
end

local tick = GlobalEvent("SpireDamageMeter")
function tick.onThink(interval)
	for _, p in ipairs(Game.getPlayers()) do
		local t = SpireMeter.totals[p:getGuid()]
		if t then
			-- (through the logger: a plain print sits in a buffer for minutes when the log is a file)
			logger.info("[meter] {}|{}|{}|{}|{}|{}", t.name, os.time(), p:getLevel(), t.weapon, t.spell, t.skill)
		end
	end
	return true
end
tick:interval(30000)
tick:register()
