-- Spirebound difficulty modes (DESIGN.md 5.4 and 6.6).
-- Pure rules live here so in-game tests can check them without a logged-in player.

Difficulty = {
	NONE = 0, -- not chosen yet (still in the Arrival Yard)
	NORMAL = 1,
	HARDCORE = 2,
	DEATHGAME = 3,
}

Difficulty.names = { [1] = "Normal", [2] = "Hardcore", [3] = "Death Game" }
Difficulty.xpBonus = { [0] = 0, [1] = 0, [2] = 0.25, [3] = 0.50 }
Difficulty.lootBonus = { [0] = 0, [1] = 0, [2] = 0.15, [3] = 0.30 }
Difficulty.deathXpLossMultiplier = { [0] = 1, [1] = 1, [2] = 1.5, [3] = 1.5 }
-- Normal characters below this level lose nothing on death (Jay, 2026-11-27, Q77: "i think it should be normal
-- characters below level 30"; was 50). From it on, the standard Tibia penalty applies.
Difficulty.FREE_DEATH_LEVEL = 30
Difficulty.PVP_SAVE_WINDOW = 60 -- seconds: outside-player damage this recent makes a Death Game death a PvP death

-- You may pick any mode once, then only ever move down (3 -> 2 -> 1).
function Difficulty.canChange(current, new)
	if not Difficulty.names[new] then
		return false
	end
	if current == Difficulty.NONE then
		return true
	end
	return new < current
end

function Difficulty.applyXp(mode, exp)
	return math.floor(exp * (1 + (Difficulty.xpBonus[mode] or 0)) + 0.5)
end

function Difficulty.applyDeathLoss(mode, lostExp)
	return math.floor(lostExp * (Difficulty.deathXpLossMultiplier[mode] or 1) + 0.5)
end

-- Tibia's unblessed death loss for a level (used for the Hardcore blessing cap)
function Difficulty.baseDeathLoss(level, totalExp)
	if level < 24 then
		return math.floor(totalExp * 0.1)
	end
	return math.floor(((level + 50) / 100) * 50 * (level * level - 5 * level + 8))
end

-- Final death loss. Hardcore: x1.5, and blessings can only remove half of the unblessed loss.
-- Catch-up (DESIGN.md 15): Normal characters below level 30 lose nothing.
function Difficulty.finalDeathLoss(mode, engineLoss, level, totalExp)
	if mode <= Difficulty.NORMAL and level < Difficulty.FREE_DEATH_LEVEL then
		return 0
	end
	local lost = Difficulty.applyDeathLoss(mode, engineLoss)
	if mode == Difficulty.HARDCORE then
		lost = math.max(lost, math.floor(Difficulty.baseDeathLoss(level, totalExp) * 0.5))
	end
	return lost
end

-- Pure (G12): what a young Normal climber is told after a death that cost nothing
function Difficulty.youngGraceText(kept)
	local amount = (kept and kept > 1) and string.format(" (you would have lost %d)", kept) or ""
	return "Your death cost you no experience" .. amount .. " and none of your items: climbers below level 30 on the Normal "
		.. "rules are spared. From level 30 on, a death costs experience and can cost items; the temple priest sells "
		.. "blessings that soften it."
end

-- Does damage from `attacker` count toward saving `victim` from Death Game deletion?
-- Both are plain tables: { guid, ip, guildId, partyId }. Friends can't "tag" you to make you immortal.
function Difficulty.countsAsOutsidePlayer(victim, attacker)
	if not attacker or not attacker.guid or attacker.guid == victim.guid then
		return false
	end
	if victim.ip and victim.ip ~= 0 and attacker.ip == victim.ip then
		return false
	end
	if victim.guildId and victim.guildId ~= 0 and attacker.guildId == victim.guildId then
		return false
	end
	if victim.partyId and attacker.partyId == victim.partyId then
		return false
	end
	return true
end

-- lastOutsideHit: os.time() of the last damage from an outside player (or nil).
function Difficulty.isPvPSavedDeath(lastOutsideHit, now)
	return lastOutsideHit ~= nil and (now - lastOutsideHit) <= Difficulty.PVP_SAVE_WINDOW
end

-- Player helpers ----------------------------------------------------------

local function scope(player)
	return player:kv():scoped("spirebound")
end

function Difficulty.get(player)
	return scope(player):get("difficulty") or Difficulty.NONE
end

function Difficulty.set(player, mode)
	local current = Difficulty.get(player)
	if not Difficulty.canChange(current, mode) then
		return false
	end
	scope(player):set("difficulty", mode)
	-- QA11 (Q80): Hardcore and Death Game keep free blessings only below level 8 (the engine's own, up to level 7), so the
	-- blessings the Arrival Yard gave for free (as to every Normal character) are taken back when one is chosen
	if mode >= Difficulty.HARDCORE and SpireDifficulty and SpireDifficulty.takeBackFreeBlessings then
		SpireDifficulty.takeBackFreeBlessings(player)
	end
	if current == Difficulty.DEATHGAME then
		scope(player):set("steppedDownAtLevel", player:getLevel())
	end
	if current ~= Difficulty.NONE and SpireDeathGame then -- Q14: stepping down costs the harder mode's extra experience
		local bonus = scope(player):get("bonusXp") or 0
		local cost = SpireDeathGame.stepDownCost(bonus, current, mode)
		if cost > 0 then
			player:removeExperience(math.min(cost, player:getExperience()), true)
			player:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format("Stepping down costs the %d extra experience your harder path gave you.", cost))
		end
		scope(player):set("bonusXp", bonus - cost)
	end
	return true
end

function Difficulty.isRetired(player)
	return scope(player):get("retired") == true
end

function Difficulty.retire(player, cause)
	scope(player):set("retired", true)
	kv.scoped("spirebound-memorial"):set(player:getName(), {
		level = player:getLevel(),
		vocation = player:getVocation():getName(),
		cause = cause or "unknown",
		time = os.time(),
	})
end

function Difficulty.playerInfo(player)
	local party = player:getParty()
	local head = party and (party:getLeader() or party:getMembers()[1]) -- KL1: a party can be left without a leader
	local guild = player:getGuild()
	return {
		guid = player:getGuid(),
		account = player:getAccountId(), -- CR5: two characters of one account may not collect bounties on each other
		ip = player:getIp(),
		guildId = guild and guild:getId() or 0,
		partyId = head and head:getGuid() or nil,
	}
end

-- Hardcore death penalties beyond XP (roadmap 2.14b) ---------------------
-- Skills: the engine takes its normal loss; Hardcore adds half of that again as a "skill debt" that eats your
-- next training of that skill (the engine has no way to remove skill progress from a script).
-- Items: Hardcore rolls a second, equal chance for every equipped item (backpack excluded) to fall into the corpse.
Difficulty.HARDCORE_SKILL_EXTRA = 0.5
Difficulty.ITEM_DROP_BASE = 10 -- percent per item with no blessings; each of 5 blessings removes a fifth

-- Pure: total progress lost between two (level, tries) states. req(level) = tries needed to REACH that level.
function Difficulty.lostTries(req, levelBefore, triesBefore, levelAfter, triesAfter)
	local lost = triesBefore - triesAfter
	for l = levelAfter + 1, levelBefore do
		lost = lost + req(l)
	end
	return math.max(0, lost)
end

-- Pure: extra skill debt for a death that lost `lost` tries
function Difficulty.skillDebt(mode, lost)
	if mode ~= Difficulty.HARDCORE then
		return 0
	end
	return math.floor(lost * Difficulty.HARDCORE_SKILL_EXTRA)
end

-- Pure: incoming training pays the debt first. Returns tries that still count, debt left.
function Difficulty.payDebt(debt, tries)
	if not debt or debt <= 0 then
		return tries, 0
	end
	if tries <= debt then
		return 0, debt - tries
	end
	return tries - debt, 0
end

-- Pure: Hardcore's extra drop chance (percent) per equipped item
function Difficulty.extraItemDropChance(mode, blessings, hasAmuletOfLoss, redOrBlackSkull, inArena)
	if mode ~= Difficulty.HARDCORE or hasAmuletOfLoss or redOrBlackSkull or inArena then
		return 0 -- red/black skulls already drop everything; arenas never drop
	end
	local b = math.max(0, math.min(5, blessings or 0))
	return Difficulty.ITEM_DROP_BASE * (5 - b) / 5
end

-- Help while a class is young (lead, 2026-12-26, for Jay's Q200 gold split: "every class profits comfortably to about
-- level 20"). The four-hour test of 26 December: two or three monsters strike at once where the money model counted one,
-- so a Vanguard drank more than it earned to level 19 and kept less than the Ranger after it; and an Arcanist of level 16
-- stood among six sproutlings without a kill, its shield eating every point of mana as it came back.
-- Share of an ordinary monster's hit that is turned aside: { level, share } points, straight lines between them.
Difficulty.GUARD = {
	[4] = { { 20, 0.30 }, { 30, 0.20 }, { 40, 0.20 }, { 50, 0 } }, -- Vanguard: struck by the most, and Jay's "cash cow"
	[3] = { { 20, 0.15 }, { 30, 0 } }, -- Ranger
	[1] = { { 20, 0.15 }, { 30, 0 } }, -- Arcanist and Mystic: their shield pays for every hit in mana
	[2] = { { 20, 0.15 }, { 30, 0 } },
}
-- Extra mana every two seconds for an Arcanist or a Mystic (the vocation gives about 1.3 in that time)
-- (second test of 26 December, 4 for both: the Arcanist still drank 0.46 mana potions a kill, 26 gold against 11 of loot,
-- and kept -3,064 gold an hour; the Mystic drank 0.18 and earned its way, but learned 57% slower than the Vanguard)
-- (third test, 8 and 6: the Arcanist kept about 100 gold an hour to level 20 and 550 past it, the Mystic lost about
-- 1,200 on the same 29 mana a kill: 8 for both)
-- (fourth test, 27 December, 8 for the Mystic: 611 kills against 266, level 20 in 1.5 hours, but still 244 gold an hour
-- short: 10 for both)
-- (all four classes on the same four grounds at level 15, 27 December, docs/playtests/measure/grounds_l15.md: the
-- monsters drop every class about the same, but the Arcanist spends 33 to 44 mana a kill, the Mystic 22 to 26, and a
-- mana potion's 100 mana cost 56 gold: 14 for the Arcanist, 12 for the Mystic)
Difficulty.YOUNG_MANA = {
	[1] = { { 20, 14 }, { 30, 0 } },
	[2] = { { 20, 12 }, { 30, 0 } },
}

-- Pure: the value at a level on such a line; flat before its first point and after its last.
function Difficulty.onLine(points, level)
	if level <= points[1][1] then
		return points[1][2]
	end
	for i = 2, #points do
		local a, b = points[i - 1], points[i]
		if level <= b[1] then
			return a[2] + (b[2] - a[2]) * (level - a[1]) / (b[1] - a[1])
		end
	end
	return points[#points][2]
end

function Difficulty.guardShare(base, level)
	local line = Difficulty.GUARD[base]
	return line and Difficulty.onLine(line, level) or 0
end

function Difficulty.youngMana(base, level)
	local line = Difficulty.YOUNG_MANA[base]
	return line and math.floor(Difficulty.onLine(line, level) + 0.5) or 0
end

-- Pure: the hit after the guard, sign kept (the engine hands damage over negative); a hit never becomes nothing.
function Difficulty.guarded(amount, share)
	if amount == 0 or share <= 0 then
		return amount
	end
	local size = math.max(1, math.floor(math.abs(amount) * (1 - share) + 0.5))
	return amount < 0 and -size or size
end
