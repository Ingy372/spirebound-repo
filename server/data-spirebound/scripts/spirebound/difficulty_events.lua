-- Wires the difficulty rules (lib/spirebound/difficulty.lua) into the game.

-- In-memory: last time an outside player damaged a Death Game character, by guid.
local lastOutsideHit = {}

-- XP bonus (through SpireHooks: the engine ignores what an EventCallback returns here, lib/spirebound/hooks.lua)
SpireHooks.xp("difficulty", function(player, target, exp, rawExp)
	local mode = Difficulty.get(player)
	local withBonus = Difficulty.applyXp(mode, exp)
	if withBonus > exp then -- remember what the harder mode's bonus gave (stepping down takes it back, Q14)
		local s = player:kv():scoped("spirebound")
		s:set("bonusXp", (s:get("bonusXp") or 0) + (withBonus - exp))
	end
	local focus = SpireTasks.focusFactor and SpireTasks.focusFactor(player) or 1 -- Hunting Focus from the task shop
	return math.floor(withBonus * SpireCavebot.xpFactor(player) * SpireSiege.factor(player) * focus)
end)

-- Heavier death XP loss for Hardcore (and for Death Game deaths saved by PvP), none for a Normal climber below 30.
-- Through SpireHooks (lib/spirebound/hooks.lua): until 2026-12-23 this was an EventCallback, which Canary 3.6.1 hands
-- only a copy of the amount, so the engine took its own loss and printed it ("You lost 415 experience" to a level-12
-- Normal climber it then said was spared; first-hours playtest). The engine's own Player:onLoseExperience is
-- honoured: the amount returned here is the amount taken and the amount the death message names.
SpireHooks.lose("difficulty", function(player, exp)
	local lost = Difficulty.finalDeathLoss(Difficulty.get(player), exp, player:getLevel(), player:getExperience())
	if lost == 0 and exp > 0 and player:getHealth() <= 0 then -- G12 (a real death, not a GM taking levels away): the catch-up rule kept it all; say so after the respawn (the death window doesn't)
		player:kv():scoped("spirebound"):set("youngGrace", exp)
	end
	lost = math.floor(lost * SpirePvP.deathLossMultiplier(player:getSkull()))
	if player:getHealth() <= 0 then
		-- Kept as a safety net (party playtest 2026-11-26, hand-off P1-5b): the experience the player should end with is
		-- written down and set right at the next login (SpireDifficulty.settleExperience). Now that the engine takes
		-- the returned amount, the login finds nothing to fix.
		player:kv():scoped("spirebound"):set("deathExpTarget", math.max(0, player:getExperience() - lost))
	end
	return lost
end)

-- Catch-up: skills train twice as fast below level 50 (DESIGN.md 15)
SpireHooks.skill("difficulty", function(player, skill, tries)
	if player:getLevel() < 50 then
		tries = tries * 2
	end
	-- Hardcore skill debt from a death is paid off first
	local debts = player:kv():scoped("spirebound-skilldebt")
	local debt = debts:get(tostring(skill))
	if debt and debt > 0 then
		local left
		tries, left = Difficulty.payDebt(debt, tries)
		debts:set(tostring(skill), left)
		if left == 0 then
			player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Your Hardcore death penalty for this skill is paid off.")
		end
	end
	return tries
end)

-- Loot bonus: an extra, scaled loot roll for Hardcore / Death Game corpse owners
local loot = EventCallback("SpireDifficultyLoot")
function loot.monsterOnDropLoot(monster, corpse)
	local player = Player(corpse:getCorpseOwner())
	if not player or not player:canReceiveLoot() then
		return
	end
	local bonus = (Difficulty.lootBonus[Difficulty.get(player)] or 0) + (SpireSiege.factor(player) - 1) -- Siege holders: +5%
	local mType = monster:getType()
	if bonus <= 0 or not mType then
		return
	end
	corpse:addLoot(mType:generateLootRoll({ factor = bonus, gut = false }, {}, player))
end
loot:register()

-- Track outside-player damage on Death Game characters
local hits = CreatureEvent("SpireDeathGameHits")
function hits.onHealthChange(creature, attacker, primaryDamage, primaryType, secondaryDamage, secondaryType, origin)
	local victim = creature:getPlayer()
	local hitter = attacker and attacker:getPlayer()
	if not hitter and attacker and attacker:getMaster() then
		hitter = attacker:getMaster():getPlayer() -- summons count as their owner
	end
	-- the size of the hit (the engine hands damage over as negative numbers, some spells as positive ones)
	local amount = primaryType == COMBAT_HEALING and 0 or (math.abs(primaryDamage) + math.abs(secondaryDamage))
	if victim and amount > 0 and attacker and attacker:isMonster() and not attacker:getMaster() then
		SpireDeathGame.noteMonsterHit(attacker:getId(), victim:getGuid(), os.time()) -- for the "dragged in" rule
	end
	if victim and hitter and hitter ~= victim and amount > 0 and Difficulty.get(hitter) == Difficulty.DEATHGAME then
		SpireDeathGame.noteVictimStrike(hitter:getGuid(), victim:getGuid(), os.time())   -- the Death Game player struck first
	end
	if victim and hitter and hitter ~= victim and amount > 0 and Difficulty.get(victim) == Difficulty.DEATHGAME then
		local outside = Difficulty.countsAsOutsidePlayer(Difficulty.playerInfo(victim), Difficulty.playerInfo(hitter))
		SpireDeathGame.noteHit(victim:getGuid(), { guid = hitter:getGuid(), outside = outside,
			skulled = SpirePvP.isSkulled(hitter:getSkull()), murderer = hitter:getSkull() == SKULL_RED or hitter:getSkull() == SKULL_BLACK,
			bossroom = SpirePvP.zoneAt(victim:getPosition()) == "bossroom" }, amount, os.time())
		if outside then
			lastOutsideHit[victim:getGuid()] = os.time()
		end
	end
	return primaryDamage, primaryType, secondaryDamage, secondaryType
end
hits:register()

-- Young climbers' help (Difficulty.GUARD, Difficulty.YOUNG_MANA). Ordinary monsters only: never a player's hit, a
-- summon's, a floor boss's or a hidden mini-boss's, whose fights were measured without it.
local guard = CreatureEvent("SpireYoungGuard")
function guard.onHealthChange(creature, attacker, primaryDamage, primaryType, secondaryDamage, secondaryType, origin)
	local player = creature:getPlayer()
	local m = attacker and attacker:isMonster() and not attacker:getMaster() and attacker:getMonster()
	if player and m and primaryType ~= COMBAT_HEALING then
		local share = Difficulty.guardShare(player:getVocation():getBaseId(), player:getLevel())
		local mt = share > 0 and m:getType()
		if mt and not mt:isRewardBoss() and not SpireTrophies.byBoss(m:getName()) then
			primaryDamage = Difficulty.guarded(primaryDamage, share)
			secondaryDamage = Difficulty.guarded(secondaryDamage, share)
		end
	end
	return primaryDamage, primaryType, secondaryDamage, secondaryType
end
guard:register()

SpireDifficulty = SpireDifficulty or {}
local YOUNG_MANA_SUBID = 81
function SpireDifficulty.youngMana(player, level)
	player:removeCondition(CONDITION_REGENERATION, CONDITIONID_DEFAULT, YOUNG_MANA_SUBID)
	local gain = Difficulty.youngMana(player:getVocation():getBaseId(), level or player:getLevel())
	if gain > 0 then
		local c = Condition(CONDITION_REGENERATION, CONDITIONID_DEFAULT)
		c:setParameter(CONDITION_PARAM_SUBID, YOUNG_MANA_SUBID)
		c:setParameter(CONDITION_PARAM_MANAGAIN, gain)
		c:setParameter(CONDITION_PARAM_MANATICKS, 2000)
		c:setTicks(-1)
		player:addCondition(c)
	end
	return gain
end

local grow = CreatureEvent("SpireYoungMana")
function grow.onAdvance(player, skill, oldLevel, newLevel)
	if skill == SKILL_LEVEL then
		SpireDifficulty.youngMana(player, newLevel)
	end
	return true
end
grow:register()

-- G12: a Normal climber below level 30 who dies is told after the respawn that it cost no experience. Up to level 21
-- the engine's own adventurer's blessing takes no experience before our loss hook ever runs, so the death itself is
-- noted here (the loss hook adds how much was kept when it does run).
local young = CreatureEvent("SpireYoungDeath")
function young.onDeath(player)
	if Difficulty.get(player) <= Difficulty.NORMAL and player:getLevel() < Difficulty.FREE_DEATH_LEVEL then
		local s = player:kv():scoped("spirebound")
		if (tonumber(s:get("youngGrace")) or 0) == 0 then
			s:set("youngGrace", 1)
		end
	end
	return true
end
young:register()

-- Death Game: PvE death retires the character; PvP-saved deaths do not
local death = CreatureEvent("SpireDeathGameDeath")
function death.onDeath(player, corpse, killer, mostDamageKiller, unjustified, mostDamageUnjustified)
	if Difficulty.get(player) ~= Difficulty.DEATHGAME then
		return true
	end
	local guid = player:getGuid()
	local victimInfo = Difficulty.playerInfo(player)
	-- who struck the killing blow (summons count as their owner)
	local k = nil
	local kp = killer and (killer:getPlayer() or (killer:getMaster() and killer:getMaster():getPlayer()))
	if kp and kp ~= player then
		k = { guid = kp:getGuid(), outside = Difficulty.countsAsOutsidePlayer(victimInfo, Difficulty.playerInfo(kp)) }
	elseif killer and killer:isMonster() then
		local fought = (killer:getDamageMap() or {})[player:getId()] ~= nil   -- the victim was fighting it too
		k = { monsterId = killer:getId(), victimFought = fought }
	end
	local verdict, why = SpireDeathGame.judge(guid, player:getMaxHealth(), k, os.time(), function(otherGuid)
		local other = Player(otherGuid)
		return other ~= nil and Difficulty.countsAsOutsidePlayer(victimInfo, Difficulty.playerInfo(other))
	end)
	if verdict == "saved" then
		logger.info("[Spirebound] Death Game character {} saved, not retired ({})", player:getName(), why)
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "This was not the tower's doing (" .. why .. "). It spares your life this time.")
	else
		local cause = killer and killer:getName() or "the tower"
		Difficulty.retire(player, cause)
		SpireDeathGame.free(guid)
		player:save()
		SpireSave.now("Death Game retirement")
		Game.broadcastMessage(string.format("%s, a Death Game climber of level %d, has fallen to %s. Their name is carved on the Memorial.", player:getName(), player:getLevel(), cause), MESSAGE_EVENT_ADVANCE)
		logger.info("[Spirebound] Death Game character {} retired (killed by {})", player:getName(), cause)
	end
	lastOutsideHit[guid] = nil
	SpireDeathGame.forget(guid)
	return true
end
death:register()

-- The Deathbound title (account-wide): a Death Game character that reaches level 50 alive
local bound = CreatureEvent("SpireDeathbound")
function bound.onAdvance(player, skill, oldLevel, newLevel)
	if skill == SKILL_LEVEL and oldLevel < Difficulty.FREE_DEATH_LEVEL and newLevel >= Difficulty.FREE_DEATH_LEVEL then
		SpireDifficulty.endFreeBlessings(player)
	end
	if skill == SKILL_LEVEL and SpireDeathGame.earnsDeathbound(Difficulty.get(player), newLevel, Difficulty.isRetired(player)) then
		local acc = SpireSeason.accountKv(player:getAccountId())
		local titles = acc:get("titles") or {}
		local t = "Deathbound (Season " .. SpireSeason.current() .. ")"
		if not titles[t] then
			titles[t] = SpireSeason.current()
			acc:set("titles", titles)
			player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Level 50 on the Death Game: you have earned the title Deathbound.")
		end
	end
	return true
end
bound:register()

-- GM: /restore <name> brings back a character retired by an unfair death (server crash or server lag)
local restore = TalkAction("/restore")
function restore.onSay(player, words, param)
	if not player:getGroup():getAccess() then
		return true
	end
	local ok, why = SpireDeathGame.restore(param or "")
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, ok and (param .. " is restored and may log in again.") or ("Not restored: " .. why))
	SpireMod.log(player:getName(), "restore", param, ok and "restored" or why)
	return false
end
restore:separator(" ")
restore:groupType("gamemaster")
restore:register()

-- Login: block retired characters, register per-player events
local login = CreatureEvent("SpireDifficultyLogin")
function login.onLogin(player)
	if Difficulty.isRetired(player) then
		player:sendCancelMessage("This character fell in the Death Game and rests on the Memorial.")
		return false
	end
	player:registerEvent("SpireDeathGameHits")
	player:registerEvent("SpireDeathGameDeath")
	player:registerEvent("SpireYoungDeath")
	player:registerEvent("SpireYoungGuard")
	player:registerEvent("SpireYoungMana")
	SpireDifficulty.youngMana(player)
	player:registerEvent("SpireDeathbound")
	player:registerEvent("SpireHardcorePrepareDeath")
	player:registerEvent("SpireHardcoreItemDrop")
	SpireHardcore.settleDeath(player)
	-- Until 2026-11-26 the difficulty bonus was counted in "bonusXp" but never given (the engine ignored it), and
	-- stepping down takes "bonusXp" back: start every older character's count again, once.
	local sk = player:kv():scoped("spirebound")
	if not sk:get("bonusXpReal") then
		sk:set("bonusXpReal", true)
		sk:set("bonusXp", 0)
	end
	SpireDifficulty.settleExperience(player)
	SpireDifficulty.endFreeBlessings(player)
	SpireDifficulty.youngBlessings(player)
	local s = player:kv():scoped("spirebound")
	local kept = tonumber(s:get("youngGrace"))
	if kept and kept > 0 then -- G12 (Grok session 3): tell a young climber their death cost no experience, and why
		s:set("youngGrace", 0)
		local pid = player:getId()
		addEvent(function() -- after the login messages, so it isn't lost among them
			local p = Player(pid)
			if p then p:sendTextMessage(MESSAGE_EVENT_ADVANCE, Difficulty.youngGraceText(kept)) end
		end, 5000)
	end
	return true
end
login:register()

-- Party playtest 2026-11-26 (hand-off P1-5b, P1-5c) ------------------------
SpireDifficulty = SpireDifficulty or {}

-- At login after a death: give back (or, for Hardcore and skulls, take) the difference between what the engine took
-- and what our rules say. Returns the change made (positive = given back).
function SpireDifficulty.settleExperience(player)
	local s = player:kv():scoped("spirebound")
	local target = tonumber(s:get("deathExpTarget"))
	if not target then
		return 0
	end
	s:remove("deathExpTarget")
	local now = player:getExperience()
	if now < target then
		player:addExperience(target - now, false)
		return target - now
	elseif now > target then
		player:removeExperience(now - target, false)
		return target - now
	end
	return 0
end

-- The engine's free "adventurer's blessing" ends at level 21; after that a death without blessings drops the whole
-- backpack and some gear, while the game promises Normal climbers below level 30 that they are spared. Keep the
-- promise: a Normal (or Casual) climber below 30 gets every blessing back at each login, so also after each respawn.
-- Hardcore and Death Game keep their item risk; from level 30 on, blessings are bought from the priest
-- (the free ones are taken back on reaching 30, so the first death there is the standard one).
SpireDifficulty.BLESSINGS = 8
function SpireDifficulty.youngBlessings(player)
	if Difficulty.get(player) > Difficulty.NORMAL or player:getLevel() >= Difficulty.FREE_DEATH_LEVEL then
		return 0
	end
	-- CR7 (2026-12-22): the record names each blessing given free, so reaching 30 takes back only those. It said only
	-- "some were free", and reaching 30 took every blessing: a Hardcore climber who bought the priest's five below 30 and
	-- then stepped down to Normal lost them at 30 (the free ones filled only the missing three).
	local s = player:kv():scoped("spirebound")
	local had = s:get("freeBless")
	local free = type(had) == "table" and had or {}
	local given = 0
	for b = 1, SpireDifficulty.BLESSINGS do
		if not player:hasBlessing(b) then
			player:addBlessing(b, 1)
			given = given + 1
			free[tostring(b)] = true
		end
	end
	if given > 0 then
		s:set("freeBless", had == true and true or free) -- an old record ("true": which ones is not known) stays as it was
	end
	return given
end

-- The priest's five prayers (blessings 2 to 6): the ones the player still lacks and what they cost together. He charged
-- all five even when some were already carried (exploit review 2026-12-22); now only the missing ones are paid for.
function SpireDifficulty.priestPrice(player)
	local missing = {}
	for i = 2, 6 do
		if not player:hasBlessing(i) then
			missing[#missing + 1] = i
		end
	end
	return missing, Blessings.getBlessingCost(player:getLevel(), false) * #missing
end

function SpireDifficulty.priestOfferText(player)
	local missing, cost = SpireDifficulty.priestPrice(player)
	if #missing == 0 then
		return "You already carry every prayer I know."
	elseif #missing == 5 then
		return "For " .. cost .. " gold I will pray all five protections over you. They soften the experience you lose when you die. Do you want them?"
	elseif #missing == 1 then
		return "For " .. cost .. " gold I will pray the last protection you lack over you. It softens the experience you lose when you die. Do you want it?"
	end
	return "For " .. cost .. " gold I will pray the " .. #missing .. " protections you still lack over you. They soften the experience you lose when you die. Do you want them?"
end

-- !bless (Jay, 2026-12-28: "you shouldnt have to talk to someone for a blessing, we need to use the command !bless"):
-- every blessing the player still lacks, at the priest's price, paid from the backpack and then the bank, wherever they
-- stand. Refused in a fight outside a safe zone (or a dying player would buy them with the last breath) and, as the priest does, to murderers
-- (Claude's call, Jay can veto both). Returns whether any were bought, and the line to show.
function SpireDifficulty.inSafeZone(player)
	local tile = Tile(player:getPosition())
	return tile ~= nil and tile:hasFlag(TILESTATE_PROTECTIONZONE)
end

function SpireDifficulty.buyBlessings(player)
	local missing, cost = SpireDifficulty.priestPrice(player)
	if #missing == 0 then
		return false, "You already carry every blessing."
	elseif SpirePvP and SpirePvP.isMurderer(player) then
		return false, "No blessing is sold to a murderer."
	elseif player:getCondition(CONDITION_INFIGHT) and not SpireDifficulty.inSafeZone(player) then
		return false, "You can't be blessed in a fight. Get away first, then say !bless."
	elseif not player:removeMoneyBank(cost) then
		return false, "Your blessings cost " .. cost .. " gold. You don't have that much, in your backpack and the bank together."
	end
	for _, b in ipairs(missing) do
		player:addBlessing(b, 1)
	end
	player:getPosition():sendMagicEffect(CONST_ME_HOLYAREA)
	return true, "You are blessed, for " .. cost .. " gold: your next death costs you less."
end

local bless = TalkAction("!bless")
function bless.onSay(player, words, param)
	local _, line = SpireDifficulty.buyBlessings(player)
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, line)
	return false
end
bless:separator(" ")
bless:groupType("normal")
bless:register()

-- Reaching level 30: the free blessings end. Ones the character never paid for are taken back, so a Normal climber's
-- first death from 30 on costs what Tibia's usual death costs (bought blessings are kept: we only take back gifts).
-- Takes back the blessings the game gave for free (never bought). Returns how many.
function SpireDifficulty.takeBackFreeBlessings(player)
	local s = player:kv():scoped("spirebound")
	local free = s:get("freeBless")
	if not free then
		return 0
	end
	s:remove("freeBless")
	local taken = 0
	for b = 1, SpireDifficulty.BLESSINGS do
		if player:hasBlessing(b) and (free == true or free[tostring(b)]) then -- only the ones the game gave (CR7)
			player:removeBlessing(b, 1)
			taken = taken + 1
		end
	end
	return taken
end

function SpireDifficulty.endFreeBlessings(player)
	if player:getLevel() < Difficulty.FREE_DEATH_LEVEL or Difficulty.get(player) > Difficulty.NORMAL then
		return 0
	end
	local taken = SpireDifficulty.takeBackFreeBlessings(player)
	if taken > 0 or player:getLevel() == Difficulty.FREE_DEATH_LEVEL then
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Level 30: from now on a death costs experience and can cost items, as anywhere in the tower. Say !bless to buy blessings that soften it.")
	end
	return taken
end

-- Hardcore: skill debt and extra item drops (roadmap 2.14b) --------------
SpireHardcore = {}
local SKILLS = { SKILL_FIST, SKILL_CLUB, SKILL_SWORD, SKILL_AXE, SKILL_DISTANCE, SKILL_SHIELD, SKILL_FISHING }

local function snapshot(player)
	local snap = { magic = { player:getBaseMagicLevel(), player:getManaSpent() } }
	for _, s in ipairs(SKILLS) do
		snap[tostring(s)] = { player:getSkillLevel(s), player:getSkillTries(s) }
	end
	return snap
end

-- Called at login: compare with the snapshot taken just before death and add the Hardcore extra as debt
function SpireHardcore.settleDeath(player)
	local store = player:kv():scoped("spirebound")
	local snap = store:get("deathsnap")
	if not snap then
		return
	end
	store:remove("deathsnap")
	local voc = player:getVocation()
	local debts = player:kv():scoped("spirebound-skilldebt")
	local total = 0
	for _, s in ipairs(SKILLS) do
		local b = snap[tostring(s)]
		if b then
			local lost = Difficulty.lostTries(function(l) return voc:getRequiredSkillTries(s, l) end, b[1], b[2], player:getSkillLevel(s), player:getSkillTries(s))
			local add = Difficulty.skillDebt(Difficulty.HARDCORE, lost)
			if add > 0 then
				debts:set(tostring(s), (debts:get(tostring(s)) or 0) + add)
				total = total + add
			end
		end
	end
	local m = snap.magic
	if m then
		local lost = Difficulty.lostTries(function(l) return voc:getRequiredManaSpent(l) end, m[1], m[2], player:getBaseMagicLevel(), player:getManaSpent())
		local add = Difficulty.skillDebt(Difficulty.HARDCORE, lost)
		if add > 0 then
			debts:set(tostring(SKILL_MAGLEVEL), (debts:get(tostring(SKILL_MAGLEVEL)) or 0) + add)
			total = total + add
		end
	end
	if total > 0 then
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Hardcore: your death costs extra training. Your next skill and magic progress goes to paying it off first.")
	end
end

local prep = CreatureEvent("SpireHardcorePrepareDeath")
function prep.onPrepareDeath(player, killer, realDamage)
	if Difficulty.get(player) == Difficulty.HARDCORE then
		player:kv():scoped("spirebound"):set("deathsnap", snapshot(player))
	end
	return true
end
prep:register()

local AMULET_OF_LOSS = 3057
local DROP_SLOTS = { CONST_SLOT_HEAD, CONST_SLOT_NECKLACE, CONST_SLOT_ARMOR, CONST_SLOT_RIGHT, CONST_SLOT_LEFT, CONST_SLOT_LEGS, CONST_SLOT_FEET, CONST_SLOT_RING, CONST_SLOT_AMMO }

-- Roadmap R6: the extra Hardcore item drop. Its arguments were in the wrong order (blessings were ignored and a
-- skulled death raised an error); now each one is passed by name. Returns how many items fell into the corpse.
function SpireHardcore.onDeath(player, corpse, mode)
	if not corpse or (mode or Difficulty.get(player)) ~= Difficulty.HARDCORE then
		return 0
	end
	local neck = player:getSlotItem(CONST_SLOT_NECKLACE)
	if neck and neck:getId() == AMULET_OF_LOSS then
		neck:remove() -- no amulet protects a Hardcore character (DESIGN.md 5.5)
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Your amulet of loss shatters. It cannot protect a Hardcore climber.")
	end
	local blessings = 0
	for b = 1, 8 do
		if player:hasBlessing(b) then
			blessings = blessings + 1
		end
	end
	local skull = player:getSkull()
	local tile = Tile(player:getPosition())
	local chance = Difficulty.extraItemDropChance(Difficulty.HARDCORE, blessings, false, skull == SKULL_RED or skull == SKULL_BLACK,
		tile ~= nil and tile:hasFlag(TILESTATE_PVPZONE))
	if chance <= 0 then
		return 0
	end
	local dropped = 0
	for _, slot in ipairs(DROP_SLOTS) do
		local item = player:getSlotItem(slot)
		if item and math.random(1, 1000) <= chance * 10 then
			item:moveTo(corpse)
			dropped = dropped + 1
		end
	end
	return dropped
end

local drop = CreatureEvent("SpireHardcoreItemDrop")
function drop.onDeath(player, corpse, killer, mostDamageKiller, unjustified, mostDamageUnjustified)
	SpireHardcore.onDeath(player, corpse)
	return true
end
drop:register()
