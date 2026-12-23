-- Spell ranks (SP2, docs/superpowers/specs/2026-12-21-spell-progression-design.md 5.4 and 6). A few spells grow by
-- being cast: rank 2 and rank 3. Pure rules here; the counting and the effects are in scripts/spirebound/spells.lua.
--   signature spells (row.ranks == true): three per class, a little stronger and a grander look per rank
--   the two mana shields (row.ranks == "ward"): each point of damage the shield takes costs less mana per rank
SpireRanks = {
	CASTS = { 400, 2500 }, -- casts for rank 2 and rank 3 (about 3 and 18 hours of hunting with the spell)
	BONUS = { 0, 0.05, 0.10 }, -- stronger by this share at rank 1, 2, 3
	WARD_CASTS = { 40, 250 }, -- a shield is cast about twenty times an hour: about 2 and 12 hours
	WARD_COST = { 1, 0.9, 0.8 }, -- mana per point of damage the shield takes
	WARD_WARN = 0.25, -- the shield warns when mana falls below this share
	WARD_WARN_EVERY = 10, -- seconds between two warnings
	KV = "spirebound-casts", -- per character: spell words -> times cast
}

-- Pure: the thresholds for a row
function SpireRanks.steps(row)
	return row.ranks == "ward" and SpireRanks.WARD_CASTS or SpireRanks.CASTS
end

-- Pure: the rank (1 to 3) of a ranked row after this many casts; 1 for a row without ranks
function SpireRanks.rank(row, casts)
	if not row.ranks then
		return 1
	end
	local steps, rank = SpireRanks.steps(row), 1
	for i, need in ipairs(steps) do
		if (casts or 0) >= need then
			rank = i + 1
		end
	end
	return rank
end

-- Pure: casts still needed for the next rank, or nil at rank 3 (and for a row without ranks)
function SpireRanks.toNext(row, casts)
	if not row.ranks then
		return nil
	end
	for _, need in ipairs(SpireRanks.steps(row)) do
		if (casts or 0) < need then
			return need - (casts or 0), need
		end
	end
	return nil
end

-- Pure: the mana a shield of this rank pays for a hit of this size (never less than 1 for a real hit)
function SpireRanks.wardCost(damage, rank)
	if damage <= 0 then
		return 0
	end
	return math.max(1, math.floor(damage * (SpireRanks.WARD_COST[rank] or 1) + 0.5))
end

-- Pure: a hit of this size on a shield of this rank with this much mana: the mana it costs, and what goes through to
-- health when the mana runs out
function SpireRanks.wardSplit(size, mana, rank)
	local cost = SpireRanks.wardCost(size, rank)
	if cost <= mana then
		return cost, 0
	end
	local covered = math.floor(mana / (SpireRanks.WARD_COST[rank] or 1)) -- damage the last of the mana still covers
	return mana, math.max(0, size - covered)
end

-- Pure: should the shield warn? (mana fell through the warning line with this hit, and it has not warned just now)
function SpireRanks.wardWarns(manaBefore, manaAfter, maxMana, lastWarn, now)
	local line = maxMana * SpireRanks.WARD_WARN
	return manaBefore >= line and manaAfter < line and (not lastWarn or now - lastWarn >= SpireRanks.WARD_WARN_EVERY)
end

-- Pure: how much stronger a signature spell is at this many casts (1, 1.05, 1.10); 1 for every other spell
function SpireRanks.strength(row, casts)
	if row.ranks ~= true then
		return 1
	end
	return 1 + SpireRanks.BONUS[SpireRanks.rank(row, casts)]
end

-- Pure: the line the spell list shows ("Rank 2: 212 of 400 casts")
function SpireRanks.line(row, casts)
	local rank = SpireRanks.rank(row, casts)
	local left, need = SpireRanks.toNext(row, casts)
	if not need then
		return string.format("Rank %d, the highest (%d casts)", rank, casts or 0)
	end
	return string.format("Rank %d: %d of %d casts to rank %d", rank, casts or 0, need, rank + 1)
end

-- Pure: what the client's spell list is told: every ranked spell of this class the character has, with its count,
-- and the one next unlock (name and level, nothing else). counts: spell words -> casts
-- owns (optional): function(row) -> does this character own this style ability or Lost Art? Those come from Mastery
-- and from story quests, never by level, so the list is told which ones are not the character's yet and why (seen
-- 2026-12-22: the list showed Hearthbreaker and Ember Crown as known spells and the testers tried to cast them).
function SpireRanks.payload(level, baseVocation, counts, owns)
	local list = {}
	for _, row in ipairs(SpireSpells.list) do
		if row.ranks and not row.style and SpireSpells.allowed(row, baseVocation) and SpireSpells.levelFor(row, baseVocation) <= level then
			local casts = counts[row.words] or 0
			local _, need = SpireRanks.toNext(row, casts)
			table.insert(list, { name = row.name, rank = SpireRanks.rank(row, casts), casts = casts, need = need or 0, line = SpireRanks.line(row, casts) })
		end
	end
	-- the spells every class learns come at each class's own level: the client's list knows one level a spell, so it
	-- is told this class's (seen in a client 2026-12-22: a level 11 Vanguard's list showed Cleanse, which it learns at 12)
	local levels = {}
	for _, row in ipairs(SpireSpells.list) do
		if type(row.level) == "table" and not row.retired and SpireSpells.allowed(row, baseVocation) then
			levels[row.name] = SpireSpells.levelFor(row, baseVocation)
		end
	end
	local nextLevel, names = SpireSpells.nextUnlock(level, baseVocation)
	local held = {}
	for _, row in ipairs(SpireSpells.list) do
		if (row.style or row.lostArt) and SpireSpells.allowed(row, baseVocation) and not (owns and owns(row)) then
			held[row.name] = SpireRanks.heldNote(row, baseVocation)
		end
	end
	return { t = "spellranks", list = list, levels = levels, nextName = names and names[1] or "", nextLevel = nextLevel or 0, told = 1, held = held }
end

-- Pure: what the spell list says of a style ability or Lost Art the character does not own: a short kind for the
-- row and one line on how it is earned (the same facts the refusal to cast it gives)
function SpireRanks.heldNote(row, baseVocation)
	if row.lostArt then
		return { kind = "Lost Art", why = "A Lost Art: finish every story quest on Floor " .. row.lostArt .. " to learn it." }
	end
	local named = function(key)
		return SpireStyle and SpireStyle.name(baseVocation, key) or key
	end
	if row.final then
		return { kind = "Style ability", why = "A style ability of the " .. named(row.final) .. " style: it comes when that style's Mastery reaches 10, not by level. Say !style." }
	end
	if row.path then
		return { kind = "Style ability", why = "A style ability of the " .. named(row.path) .. " path: it comes when that path's Mastery reaches 10, not by level. Say !style." }
	end
	return { kind = "Style ability", why = "A style ability: it comes when your Mastery reaches 10, not by level. Say !style." }
end

-- Does this character own a style ability or Lost Art? The same checks as casting it (scripts/spirebound/spells.lua).
function SpireRanks.owner(player)
	local style = SpireStyle.get(player)
	return function(row)
		if row.lostArt then
			return SpireSpells.knowsLostArt(row, function(f)
				return SpireQuests.floorStoryDone(player, f)
			end)
		end
		if row.path and style.path ~= row.path then
			return false
		end
		if row.final and style.final ~= row.final then
			return false
		end
		return SpireStyle.hasAbility(player, row.style)
	end
end

-- A cast counts toward a rank only when it does its job in a real fight (the lead's rule after the exploit review,
-- docs/reviews/exploit-review-2026-12-22.md: ranks were farmed in an empty field, in the temple and on a friend).
-- Pure. foe = { monster, summon, experience, pz } (pz: the caster or the creature stands in a protection zone)
function SpireRanks.realFoe(foe)
	return foe ~= nil and foe.monster == true and not foe.summon and (foe.experience or 0) > 0 and not foe.pz
end

-- Pure: the health a heal gave back that a real foe had taken (0: nothing to count). healed is what the bar really
-- gained; owed is what real foes took from that character and no counted heal has yet given back.
function SpireRanks.healCredit(healed, owed)
	return math.max(0, math.min(healed or 0, owed or 0))
end

-- Pure: health a monster took is owed to a ranked heal only while it is still missing. Once natural regeneration, a
-- potion or anything else has given it back, the debt is gone: a later wound from something that is not a monster
-- (a fire field, a friend's blow) must not be healed for a count against it.
function SpireRanks.owedNow(owed, missing)
	return math.max(0, math.min(owed or 0, missing or 0))
end

-- Pure: the rank that works against this attacker: a rank never helps against a player
function SpireRanks.against(rank, attackerIsPlayer)
	return attackerIsPlayer and math.min(rank, 1) or rank
end

-- The row of a class's mana shield (nil for the fighters)
function SpireRanks.wardRow(baseVocation)
	for _, row in ipairs(SpireSpells.list) do
		if row.ranks == "ward" and SpireSpells.allowed(row, baseVocation) then
			return row
		end
	end
end

function SpireRanks.casts(player, row)
	return player:kv():scoped(SpireRanks.KV):get(row.words) or 0
end

function SpireRanks.send(player)
	local counts, store = {}, player:kv():scoped(SpireRanks.KV)
	for _, row in ipairs(SpireSpells.list) do
		if row.ranks then
			counts[row.words] = store:get(row.words) or 0
		end
	end
	SpireClient.send(player, SpireRanks.payload(player:getLevel(), player:getVocation():getBaseId(), counts, SpireRanks.owner(player)))
end

function SpireRanks.of(player, row)
	return SpireRanks.rank(row, SpireRanks.casts(player, row))
end
