-- Gear and weapon progression rules (docs/superpowers/specs/2026-11-23-gear-progression-design.md).
-- Data: lib/spirebound/gear_data.lua (tools/gen_gear.py). A weapon's tier, familiarity and awakening are stored on
-- the item (custom attributes), so they survive trades, the depot and restarts. Weapon power is a damage multiplier.
SpireGear = SpireGear or {}

local A_ID, A_TIER, A_FAM, A_AWAKE = "sb_gear", "sb_tier", "sb_fam", "sb_awake"
-- WA1 (Jay, 2026-11-27: familiarity "reset upon trade"; spec 2026-11-27-weapon-review.md 4): the character a weapon's
-- familiarity belongs to (its database id). Tier and awakening stay with the weapon; familiarity stays with the fighter.
local A_BOND = "sb_bond"
-- QA5 weapon qualities (docs/superpowers/specs/2026-12-06-weapon-qualities-design.md): "poor", "average", "fine" or
-- "masterwork", stored on the weapon beside its tier. A weapon made before qualities has none and counts as Average.
-- Quality stays through trades, the depot, death and restarts; it never changes by itself.
local A_QUAL = "sb_quality"
SpireGear.A_QUAL = A_QUAL
-- WA6 Ascension (scripts/spirebound/ascension.lua): the boss floor it ascended at, the carved line ("Ascended by ...")
-- and, once laid to rest at the Weaponsmith, a mark that it is a house trophy and can't be wielded again
local A_ASC, A_ASC_BY, A_REST = "sb_ascended", "sb_ascended_by", "sb_rested"
SpireGear.A_ASC, SpireGear.A_ASC_BY, SpireGear.A_REST = A_ASC, A_ASC_BY, A_REST

local defs = {}
for _, w in ipairs(SpireGearData.weapons) do
	defs[w.id] = { id = w.id, kind = "weapon", name = w.name, floor = w.floor, vocation = w.vocation, family = w.family,
		source = w.source, base = w.base, awakenedName = w.awakenedName, perk = w.perk, perkValue = w.perkValue,
		attack = w.attack, defense = w.defense, scale = w.scale, pbase = w.pbase, level = w.level,
		ascendedItem = w.ascendedItem } -- WA9: the item it becomes at ascension (its own star-metal picture)
end
-- AR1 the Armoury (docs/superpowers/specs/2026-12-09-armoury-weapons-and-gear-for-every-taste-design.md): Tibia's own
-- weapons and armour are gear too. A plain one (bought, dropped, never touched) is known by its item id and counts as
-- tier 0, Average; the first time something is written on it (a tier, familiarity, a quality) it is marked like any
-- other piece. Used-up pieces (thrown weapons, ammunition) are on the ladder only (SpireGearData.ladder).
local byItem = {}
for iid, a in pairs(SpireGearData.armoury or {}) do
	local id = "ar_" .. iid
	defs[id] = { id = id, kind = a.kind, ordinary = true, name = a.name, floor = a.floor, vocation = a.vocation or 0,
		classes = a.classes, family = a.family, source = a.source, rung = a.rung, level = a.level, base = iid,
		awakenedName = "awakened " .. a.name, attack = a.attack, defense = a.defense, tierAttack = a.tierAttack,
		scale = a.scale, pbase = a.pbase, hands = a.hands, weight = a.weight, stat = a.stat, bonus = 0, look = a.look, ours = a.ours }
	byItem[iid] = defs[id]
end
SpireGear.byItem = byItem
for _, a in ipairs(SpireGearData.armour) do
	defs[a.id] = { id = a.id, kind = "armour", name = a.name, floor = a.floor, vocation = a.vocation, source = a.source,
		base = a.base, bonus = a.bonus }
end
for voc, s in pairs(SpireGearData.shop) do
	defs[s.weapon.id] = { id = s.weapon.id, kind = "weapon", shop = true, name = s.weapon.name, floor = 1, vocation = voc,
		base = s.weapon.base, bonus = s.weapon.bonus, attack = s.weapon.attack, defense = s.weapon.defense }
	defs[s.armour.id] = { id = s.armour.id, kind = "armour", shop = true, name = s.armour.name, floor = 1, vocation = voc,
		base = s.armour.base, bonus = s.armour.bonus }
end
SpireGear.defs = defs

function SpireGear.def(id)
	return defs[id]
end

-- Pure: familiarity level (0-10) for raw points on a weapon of this floor
function SpireGear.famLevel(points, floor)
	local T = SpireGearData.FAMILIARITY_POINTS[floor] or SpireGearData.FAMILIARITY_POINTS[1]
	local lvl = 0
	for i, need in ipairs(T) do
		if (points or 0) >= need then
			lvl = i
		end
	end
	return lvl
end

-- Pure: percent of the way to the next familiarity level (0-99), or nil when maxed (FLOOR1_REVIEW.md F1-41)
function SpireGear.famProgress(points, floor)
	local T = SpireGearData.FAMILIARITY_POINTS[floor] or SpireGearData.FAMILIARITY_POINTS[1]
	local lvl = SpireGear.famLevel(points, floor)
	if lvl >= #T then
		return nil
	end
	local from, to = lvl == 0 and 0 or T[lvl], T[lvl + 1]
	return math.floor(((points or 0) - from) / (to - from) * 100)
end

-- Pure: damage multiplier of a weapon state { floor, tier, fam, awakened, shop }
function SpireGear.power(s)
	if not s then
		return 1
	end
	if s.shop then
		local voc = s.vocation or 3
		return 1 + SpireGearData.shop[voc].weapon.bonus
	end
	local f = SpireGearData.floor[s.floor]
	local pbase, speed = s.pbase, 1
	if s.ascended and SpireGearData.ascend and SpireGearData.ascend[s.floor] then
		-- WA6: an ascended weapon has the numbers of the floor two above its own (its quality is Fine), and its own perk:
		-- the holder's hits come sooner, counted as damage per second
		f, pbase, speed = SpireGearData.ascend[s.floor], nil, 1 + SpireGearData.ASCEND_SPEED
	end
	-- AR1: each piece has its own base (its rung on the ladder); the quest weapons use the floor's
	return (1 + (pbase or f.base) + (s.tier or 0) * f.step + (s.awakened and f.awaken or 0)) * (1 + SpireGearData.FAM_BONUS * (s.fam or 0))
		* SpireGear.qualityFactor(s.quality) * speed
end

-- ---------------------------------------------------------------- weapon qualities (QA5)
-- Pure: a quality's multiplier (nil or unknown: Average)
function SpireGear.qualityFactor(q)
	return SpireGearData.QUALITY[q or "average"] or 1
end

-- Pure: a known quality, or "average"
function SpireGear.qualityOf(q)
	return SpireGearData.QUALITY[q or ""] and q or "average"
end

-- Pure: the weapon's name with its quality word in front (every quality, Average too: Jay, 2026-12-06)
function SpireGear.qualityName(q, name)
	local word = SpireGearData.QUALITY_WORD[SpireGear.qualityOf(q)] or ""
	return word ~= "" and (word .. " " .. name) or name
end

-- Pure: "a" or "an" for a name
function SpireGear.articleFor(name)
	return (name or ""):match("^[AEIOUaeiou]") and "an" or "a"
end

-- Pure: the next quality up (nil at Masterwork)
function SpireGear.nextQuality(q)
	local order = SpireGearData.QUALITY_ORDER
	for i, x in ipairs(order) do
		if x == SpireGear.qualityOf(q) then
			return order[i + 1]
		end
	end
end

-- Pure: chance that a counted dangerous kill gives an own-class Masterwork, with `count` the counted kills since the
-- last one including this kill. It grows with the count and is certain at the cap (the limit on bad luck, spec 5;
-- tools/gen_gear.py pity_expected solves the same sum).
function SpireGear.masterworkChance(count)
	local cap = SpireGearData.MASTERWORK_CAP
	if count >= cap then
		return 1
	end
	return math.min(1, SpireGearData.MASTERWORK_BASE * (1 + count / cap))
end

-- Pure: does this kill count towards the Masterwork hunt? name = the monster's name; level = the character's level.
-- extra = true for the hidden beasts and the Arbiter's one-of-a-kind monsters (found in the game, not in the table).
-- An elite counts only up to OVERLEVEL levels above its ground's top level (nothing farmed safely gives one).
function SpireGear.isDangerous(name, level, extra)
	if extra then
		return true
	end
	local top = SpireGearData.masterworkFrom[name]
	if not top then
		return false
	end
	return top == 0 or level <= top + SpireGearData.OVERLEVEL
end

-- Pure: which class a weapon drop is for. own = the killer's class (1-4); roll in [0, 1). Half the time the killer's
-- own class, otherwise one of the other three, evenly.
function SpireGear.dropClass(own, roll)
	local share = SpireGearData.OWN_CLASS_SHARE
	if roll < share or own < 1 or own > 4 then
		return own
	end
	local others = {}
	for v = 1, 4 do
		if v ~= own then
			table.insert(others, v)
		end
	end
	local i = math.min(3, math.floor((roll - share) / (1 - share) * 3) + 1)
	return others[i]
end

-- Pure: one of a class's main weapons on a floor (roll in [0, 1)), its definition
function SpireGear.mainOfClass(vocation, floor, roll)
	local list = {}
	for _, w in ipairs(SpireGearData.weapons) do
		if w.vocation == vocation and w.floor == floor and w.source == "main" then
			table.insert(list, w.id)
		end
	end
	if #list == 0 then
		return nil
	end
	return defs[list[math.min(#list, math.floor(roll * #list) + 1)]]
end

-- Pure: does an ordinary kill drop a quality weapon, and of which quality? r = { chance, quality } rolls in [0, 1).
-- Returns "poor", "average", "fine" or nil.
function SpireGear.ordinaryQuality(monsterName, r)
	local kind = SpireGearData.qualityMonsters[monsterName]
	if not kind or r.chance >= SpireGearData.QUALITY_CHANCE[kind] then
		return nil
	end
	local q = r.quality
	if kind == "hard" then
		if q < SpireGearData.FINE_SHARE then
			return "fine"
		end
		q = (q - SpireGearData.FINE_SHARE) / (1 - SpireGearData.FINE_SHARE)
	end
	return q < SpireGearData.POOR_SHARE and "poor" or "average"
end

-- Pure (AR2): the quality of a ladder piece found in a corpse (roll in [0, 1)). Like QA5's quality drops: elites and
-- bosses ("hard") give a Fine one a quarter of the time, the rest are Poor or Average. Masterwork comes only from the
-- Masterwork hunt.
function SpireGear.ladderQuality(hard, roll)
	if hard then
		if roll < SpireGearData.FINE_SHARE then
			return "fine"
		end
		roll = (roll - SpireGearData.FINE_SHARE) / (1 - SpireGearData.FINE_SHARE)
	end
	return roll < SpireGearData.POOR_SHARE and "poor" or "average"
end

-- Pure: a rare named weapon's quality (roll in [0, 1)): Fine, or Masterwork one time in five (Q135 call 5)
function SpireGear.namedQuality(roll)
	return roll < SpireGearData.NAMED_MASTERWORK_SHARE and "masterwork" or "fine"
end

-- ---------------------------------------------------------------- rare-drop weapon perks (spec 4.5; review B4-2)
-- Pure: the line on the item
function SpireGear.perkText(perk, value)
	local pct = math.floor(value * 100 + 0.5)
	if perk == "life_leech" then
		return string.format("Rare: %d%% of the damage you deal returns as health", pct)
	elseif perk == "mana_leech" then
		return string.format("Rare: %d%% of the damage you deal returns as mana", pct)
	elseif perk == "crit" then
		return string.format("Rare: %d%% of your hits strike for %d%% more", pct, math.floor(SpireGearData.CRIT_BONUS * 100 + 0.5))
	elseif perk == "heal" then
		return string.format("Rare: your healing is %d%% stronger", pct)
	end
	return ""
end

-- Pure: what a hit of this size (a positive number) becomes with a perk. roll is in [0, 1).
-- Returns the new size, health given back, mana given back.
function SpireGear.perkHit(perk, value, size, roll)
	if perk == "crit" and roll < value then
		return math.floor(size * (1 + SpireGearData.CRIT_BONUS) + 0.5), 0, 0
	elseif perk == "life_leech" then
		return size, math.floor(size * value + 0.5), 0
	elseif perk == "mana_leech" then
		return size, 0, math.floor(size * value + 0.5)
	end
	return size, 0, 0
end

-- Pure: multiplier on healing done
function SpireGear.perkHealFactor(perk, value)
	return perk == "heal" and (1 + value) or 1
end

-- The perk of the rare weapon in this player's hand (only for its own class, like the damage bonus)
function SpireGear.perkOf(player)
	local item, d = SpireGear.mainWeapon(player)
	if d and d.perk and d.vocation == player:getVocation():getBaseId() then
		return d.perk, d.perkValue
	end
end

-- A player's own hit on a monster (called from the monsters' damage event). The amount can arrive negative or
-- positive: work on its size and keep the sign. Leeched health and mana arrive a moment later, never inside the event.
function SpireGear.onDealtPerk(attacker, target, amount)
	local player = attacker and attacker:getPlayer()
	if not player or amount == 0 then
		return amount
	end
	local perk, value = SpireGear.perkOf(player)
	if not perk then
		return amount
	end
	local sign = amount < 0 and -1 or 1
	local size, life, mana = SpireGear.perkHit(perk, value, math.abs(amount), math.random())
	if size > math.abs(amount) then
		target:getPosition():sendMagicEffect(CONST_ME_CRITICAL_DAMAGE)
	end
	if life > 0 or mana > 0 then
		local cap = target:getHealth() -- an overkill gives back no more than the monster had
		life, mana = math.min(life, cap), math.min(mana, cap)
		addEvent(function(pid, hp, mp)
			local p = Player(pid)
			if p and hp > 0 then
				p:addHealth(hp)
			end
			if p and mp > 0 then
				p:addMana(mp)
			end
		end, 50, player:getId(), life, mana)
	end
	return sign * size
end

-- Pure: does this kill drop a rare weapon, and for which class? `own` is the looter's class (1-4), chanceRoll and
-- classRoll are in [0, 1). The looter's own class is DROP_OWN_CLASS_WEIGHT times as likely as each other class.
function SpireGear.rareDrop(monsterName, own, chanceRoll, classRoll)
	local floor = nil
	for f, list in pairs(SpireGearData.dropFrom) do
		for _, n in ipairs(list) do
			if n == monsterName then
				floor = f
			end
		end
	end
	if not floor or chanceRoll >= SpireGearData.DROP_CHANCE then
		return nil
	end
	local w = SpireGearData.DROP_OWN_CLASS_WEIGHT
	local total = 0
	for voc = 1, 4 do
		total = total + (voc == own and w or 1)
	end
	local at, pick = classRoll * total, 4
	for voc = 1, 4 do
		at = at - (voc == own and w or 1)
		if at < 0 then
			pick = voc
			break
		end
	end
	return SpireGear.find(pick, floor, "drop", "weapon")
end

-- Pure: the attack written on a melee weapon of this definition at a tier and quality (nil: the base item's own
-- attack). Quality multiplies it like the power number, rounded (tools/gen_gear.py melee_attack rounds the same way).
function SpireGear.attackOf(d, tier, quality)
	if not d or not d.attack then
		return nil
	end
	if d.shop then
		return d.attack
	end
	-- a two-handed weapon gains a quarter more per tier, as it hits a quarter harder (AR1, d.tierAttack)
	return math.floor((d.attack + (tier or 0) * SpireGearData.MELEE_ATTACK_PER_TIER * (d.tierAttack or 1)) * SpireGear.qualityFactor(quality) + 0.5)
end

function SpireGear.defOf(item)
	if not item then
		return nil
	end
	local id = item:getCustomAttribute(A_ID)
	if id then
		return defs[id]
	end
	-- AR1: a plain Tibia weapon or armour piece on the ladder (never one another system has named: a keepsake)
	local d = byItem[item:getId()]
	if d and not item:hasAttribute(ITEM_ATTRIBUTE_NAME) then
		return d
	end
	return nil
end

-- Pure: is this definition one of Tibia's own pieces (AR1)?
function SpireGear.isOrdinary(d)
	return d ~= nil and d.ordinary == true
end

-- The item's state, or nil for an item that is not Spirebound gear
function SpireGear.state(item)
	local d = SpireGear.defOf(item)
	if not d then
		return nil
	end
	local points = tonumber(item:getCustomAttribute(A_FAM)) or 0
	return { id = d.id, kind = d.kind, floor = d.floor, vocation = d.vocation, shop = d.shop or false,
		tier = tonumber(item:getCustomAttribute(A_TIER)) or 0, famPoints = points,
		fam = d.kind == "weapon" and not d.shop and SpireGear.famLevel(points, d.floor) or 0,
		awakened = (tonumber(item:getCustomAttribute(A_AWAKE)) or 0) == 1,
		bond = tonumber(item:getCustomAttribute(A_BOND)),
		quality = ((d.kind == "weapon" or d.ordinary) and not d.shop) and SpireGear.qualityOf(item:getCustomAttribute(A_QUAL)) or nil,
		pbase = d.pbase, ordinary = d.ordinary or false,
		ascended = tonumber(item:getCustomAttribute(A_ASC)) ~= nil, ascendedAt = tonumber(item:getCustomAttribute(A_ASC)),
		ascendedBy = item:getCustomAttribute(A_ASC_BY), rested = (tonumber(item:getCustomAttribute(A_REST)) or 0) == 1,
		scale = d.scale } -- a wand's or rod's own shots scaled to the floor's starter wand (its picture is a stronger item)
end

-- Level needed to wield a piece at its tier (Jay, Q86; SpireGearData.TIER_LEVEL from tools/gen_gear.py). 0: none.
function SpireGear.levelFor(floor, tier)
	local steps = (SpireGearData.TIER_LEVEL or {})[floor] or {}
	local need = 0
	for t = 1, tier or 0 do
		need = math.max(need, steps[t] or 0)
	end
	return need
end

-- Pure: the level a piece needs: its own level to wield (AR1) or its tier's, whichever is higher
function SpireGear.needFor(d, tier)
	return math.max(d and d.level or 0, SpireGear.levelFor(d and d.floor or 1, tier))
end

-- Pure: may this class wear this piece? Only our own nine pieces (AR5, "ours") are kept to their classes; Tibia's
-- own pieces stay open to every class, as in Tibia. voc nil: not asked.
function SpireGear.classAllows(d, voc)
	if not d or not d.ours or not voc then
		return true
	end
	if d.kind == "weapon" then
		return d.vocation == voc
	end
	for _, c in ipairs(d.classes or {}) do
		if c == voc then
			return true
		end
	end
	return false
end

-- Pure-ish: may this player wield this item? true, or false + the level needed (false, 0: not for your class; AR5).
-- Items that aren't tiered gear: true.
function SpireGear.canWield(item, level, voc)
	local s = SpireGear.state(item)
	if not s or s.shop then
		return true
	end
	if not SpireGear.classAllows(SpireGear.defOf(item), voc) then
		return false, 0
	end
	if s.rested then
		return false, math.huge -- WA6: laid to rest, a house trophy now
	end
	local need = SpireGear.needFor(SpireGear.defOf(item), s.tier)
	if level < need then
		return false, need
	end
	return true
end

-- a character's name by database id (for the look text), remembered
local bondNames = {}
function SpireGear.bondName(guid)
	if not guid then
		return nil
	end
	if bondNames[guid] == nil then
		local q = db.storeQuery("SELECT `name` FROM `players` WHERE `id` = " .. math.floor(guid))
		bondNames[guid] = q and Result.getString(q, "name") or false
		if q then
			Result.free(q)
		end
	end
	return bondNames[guid] or nil
end

-- Pure: what happens to a weapon's familiarity when character `guid` takes it up. bond = the weapon's bond (or nil).
-- "keep" (it is theirs), "adopt" (no bond yet: from before WA1, or brand new; nothing is reset), "reset" (another's)
function SpireGear.bondChange(bond, guid)
	if bond == nil then
		return "adopt"
	end
	return bond == guid and "keep" or "reset"
end

-- The character takes up the weapon (holds it in hand or fights with it). Familiarity goes to 0 if it was another
-- character's. Returns what happened. Shop gear and armour have no familiarity.
function SpireGear.claim(item, player)
	local s, d = SpireGear.state(item), SpireGear.defOf(item)
	local guid = player.getGuid and player:getGuid() -- (test stand-ins have no database id)
	if not s or s.shop or d.kind ~= "weapon" or not guid then
		return "none"
	end
	local what = SpireGear.bondChange(s.bond, guid)
	if what == "keep" then
		return what
	end
	item:setCustomAttribute(A_BOND, guid)
	if what == "reset" then
		SpireGear.setState(item, { famPoints = 0 })
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, item:getName() .. " doesn't know you yet: its familiarity starts again with you.")
	else
		SpireGear.setState(item, {})
	end
	return what
end

-- AR1: what an ordinary piece is, in the words the ladder uses ("Sword, two-handed, level 22. Found on the hunting
-- grounds.")
SpireGear.KIND_WORD = { sword = "Sword", axe = "Axe", club = "Club", bow = "Bow", crossbow = "Crossbow", wand = "Wand",
	rod = "Rod", helmet = "Helmet", body = "Body armour", legs = "Legs", boots = "Boots", shield = "Shield",
	spellbook = "Spellbook" }
SpireGear.SOURCE_WORD = { shop = "Sold in town", ground = "Found on the hunting grounds", elite = "Carried by elites",
	boss = "Carried by bosses", secret = "Found through a secret" }
function SpireGear.kindText(d)
	if d.look then -- AR2: the generator's words (kind, class, level, where it comes from), as on the untouched item
		return d.look
	end
	local text = SpireGear.KIND_WORD[d.family] or d.family
	if d.kind == "weapon" and d.hands then
		text = text .. (d.hands == 2 and ", two-handed" or ", one-handed")
	end
	return string.format("%s, level %d. %s.", text, d.level or 1, SpireGear.SOURCE_WORD[d.source] or d.source)
end

SpireGear.CLASS_FOR = { [1] = "an Arcanist", [2] = "a Mystic", [3] = "a Ranger", [4] = "a Vanguard" }

local function describe(item, d, s)
	if d.shop then
		return "Climber's starter gear (shop). It cannot be upgraded."
	end
	if d.ordinary then
		local pct = math.floor((SpireGear.qualityFactor(s.quality) - 1) * 100 + 0.5)
		-- (AR4: the untouched look's "It adds N% to your damage." gives way to the real number below)
		local text = string.format("%s %s quality%s. Tier %d/%d", (SpireGear.kindText(d):gsub(" It adds %d+%% to your damage%.", "")),
			SpireGearData.QUALITY_WORD[s.quality] or "Average", pct ~= 0 and string.format(" (%+d%%)", pct) or "", s.tier, SpireGearData.MAX_TIER)
		local need = SpireGear.needFor(d, s.tier)
		if need > (d.level or 0) then
			text = text .. string.format(" (needs level %d to wear)", need)
		end
		if d.kind == "weapon" then
			local who = SpireGear.bondName(s.bond)
			text = text .. string.format(", familiarity %d/10%s: %+d%% damage", s.fam, who and (" with " .. who) or "",
				math.floor((SpireGear.power(s) - 1) * 100 + 0.5))
			local fpct = SpireGear.famProgress(s.famPoints, d.floor)
			if fpct then
				text = text .. string.format(" (%d%% to the next)", fpct)
			end
			if s.awakened then
				text = text .. ". Awakened"
			end
		end
		return text .. "."
	end
	-- AR4: the class it is for, so a player (and a tester) sees whose weapon a found one is
	local name = (d.kind == "weapon" and "weapon" or "armour") .. (SpireGear.CLASS_FOR[d.vocation] and (" for " .. SpireGear.CLASS_FOR[d.vocation]) or "")
	local text = string.format("Spirebound %s, Floor %d. Tier %d/%d", name, d.floor, s.tier, SpireGearData.MAX_TIER)
	if s.quality then -- QA5: the quality and what it is worth, in words a new player reads at once
		local pct = math.floor((SpireGear.qualityFactor(s.quality) - 1) * 100 + 0.5)
		text = string.format("Spirebound %s, Floor %d, %s quality%s. Tier %d/%d", name, d.floor,
			s.quality == "masterwork" and "Masterwork" or (s.quality:sub(1, 1):upper() .. s.quality:sub(2)),
			pct ~= 0 and string.format(" (%+d%%)", pct) or "", s.tier, SpireGearData.MAX_TIER)
	end
	local need = SpireGear.levelFor(d.floor, s.tier)
	if need > 0 then
		text = text .. string.format(" (needs level %d to wear)", need)
	end
	if d.kind == "weapon" then
		local who = SpireGear.bondName(s.bond)
		text = text .. string.format(", familiarity %d/10%s: %+d%% damage", s.fam, who and (" with " .. who) or "",
			math.floor((SpireGear.power(s) - 1) * 100 + 0.5))
		local pct = SpireGear.famProgress(s.famPoints, d.floor)
		if pct then
			text = text .. string.format(" (%d%% to the next)", pct)
		end
		if s.awakened then
			text = text .. ". Awakened"
		end
		if d.perk then
			text = text .. ". " .. SpireGear.perkText(d.perk, d.perkValue)
		end
	end
	return text .. "."
end

-- Write the state onto the item and refresh its name, armour and description. Fields left out keep their value.
function SpireGear.setState(item, new)
	local d = SpireGear.defOf(item)
	if not d then
		return false
	end
	if d.ordinary and not item:getCustomAttribute(A_ID) then
		item:setCustomAttribute(A_ID, d.id) -- AR1: from now on it carries its own record, like every other piece
	end
	if not d.shop then
		if new.tier ~= nil then
			item:setCustomAttribute(A_TIER, math.max(0, math.min(SpireGearData.MAX_TIER, new.tier)))
		end
		if new.famPoints ~= nil then
			item:setCustomAttribute(A_FAM, math.floor(new.famPoints))
		end
		if new.awakened ~= nil then
			item:setCustomAttribute(A_AWAKE, new.awakened and 1 or 0)
		end
		if new.quality ~= nil and (d.kind == "weapon" or d.ordinary) then
			item:setCustomAttribute(A_QUAL, SpireGear.qualityOf(new.quality))
		end
	end
	local s = SpireGear.state(item)
	local shown = (s.awakened and d.awakenedName) or d.name
	if s.ascended then
		shown = (d.awakenedName or d.name) .. ", Ascended" -- WA6: "Stairlord's Edge, Ascended"
	end
	local full = s.quality and SpireGear.qualityName(s.quality, shown) or shown
	item:setAttribute(ITEM_ATTRIBUTE_NAME, full)
	-- the article follows the new name ("a Fine Hearthguard Axe", not the plain axe's "an"), seen in the loot line
	if ITEM_ATTRIBUTE_ARTICLE then
		pcall(item.setAttribute, item, ITEM_ATTRIBUTE_ARTICLE, SpireGear.articleFor(full))
	end
	if d.kind == "armour" and d.stat == "defense" then -- AR1: a shield or spellbook: each tier adds defence
		item:setAttribute(ITEM_ATTRIBUTE_DEFENSE, math.floor((ItemType(d.base):getDefense() + s.tier * SpireGearData.SHIELD_TIER_DEFENCE)
			* SpireGear.qualityFactor(s.quality) + 0.5))
	elseif d.kind == "armour" then
		local step = d.shop and 0 or SpireGearData.floor[d.floor].armorStep
		item:setAttribute(ITEM_ATTRIBUTE_ARMOR, math.floor((ItemType(d.base):getArmor() + d.bonus + s.tier * step)
			* SpireGear.qualityFactor(s.quality) + 0.5))
	end
	if d.kind == "weapon" and d.attack then
		-- melee weapons carry their own attack and defence (Floor 1 review B4-1): one value per floor for sword, axe
		-- and mace alike, +1 attack per tier, so no shop sword out-damages the barracks' weapon
		item:setAttribute(ITEM_ATTRIBUTE_ATTACK, SpireGear.attackOf(d, s.tier, s.quality))
		item:setAttribute(ITEM_ATTRIBUTE_DEFENSE, d.defense)
	end
	local text = describe(item, d, s)
	if s.ascended then -- WA6: the carved line stays through trades; the perk; a trophy once laid to rest
		text = text .. " " .. (s.ascendedBy or "Ascended.") .. string.format(" Its holder's hits come %d%% sooner.",
			math.floor(SpireGearData.ASCEND_SPEED * 100 + 0.5))
		if s.rested then
			text = text .. " Laid to rest: a trophy for a house, never wielded again."
		end
	end
	item:setAttribute(ITEM_ATTRIBUTE_DESCRIPTION, text)
	return true
end

-- A new piece that is not anywhere yet (the caller places it). quality: weapons only (default Average).
function SpireGear.create(id, quality)
	local d = defs[id]
	local item = d and Game.createItem(d.base, 1)
	if not item then
		return nil
	end
	item:setCustomAttribute(A_ID, d.id)
	SpireGear.setState(item, { tier = 0, famPoints = 0, awakened = false, quality = ((d.kind == "weapon" or d.ordinary) and not d.shop) and (quality or "average") or nil })
	return item
end

-- Make a piece by its id into a player or a container.
-- Party playtest 2026-11-26 (hand-off P1-1): a plain player:addItem drops the item on the floor when the player is over
-- their carrying limit, so quest armour and the barracks weapon silently lay at the player's feet and decayed. For a
-- player the piece now ignores carrying weight (like the starter kit, lib/spirebound/give.lua); if the backpack has no
-- free slot either, it goes to the Store Inbox (always carried, never on the floor). Second result: "bag" or "inbox".
function SpireGear.make(into, id, quality)
	local d = defs[id]
	if not d then
		return nil
	end
	if into.isPlayer and into:isPlayer() then
		local item = SpireGear.create(id, quality)
		if not item then
			return nil
		end
		if d.kind == "weapon" and not d.shop and into.getGuid then
			item:setCustomAttribute(A_BOND, into:getGuid()) -- given to this character: bonded to them (WA1)
			SpireGear.setState(item, {})
		end
		if into:addItemEx(item, false, INDEX_WHEREEVER, FLAG_NOLIMIT) == RETURNVALUE_NOERROR then
			return item, "bag"
		end
		local inbox = into.getStoreInbox and into:getStoreInbox()
		if inbox and inbox:addItemEx(item, INDEX_WHEREEVER, FLAG_NOLIMIT) == RETURNVALUE_NOERROR then
			into:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Your backpack is full: " .. item:getName() .. " was put in your Store Inbox (the box in your equipment).")
			return item, "inbox"
		end
		item:remove()
		return nil
	end
	if into.getCapacity and into:getSize() >= into:getCapacity() then
		return nil -- a full container (asking the engine anyway logs an error)
	end
	local item = into:addItem(d.base, 1)
	if not item then
		return nil
	end
	item:setCustomAttribute(A_ID, d.id)
	SpireGear.setState(item, { tier = 0, famPoints = 0, awakened = false, quality = ((d.kind == "weapon" or d.ordinary) and not d.shop) and (quality or "average") or nil })
	return item
end

-- The Spirebound weapon in the player's hands (left or right), or nil
function SpireGear.mainWeapon(player)
	for _, slot in ipairs({ CONST_SLOT_LEFT, CONST_SLOT_RIGHT }) do
		local item = player:getSlotItem(slot)
		local d = SpireGear.defOf(item)
		if d and d.kind == "weapon" then
			return item, d
		end
	end
	return nil
end

-- Pure: the rare drop / armour / main weapon definitions for a vocation and floor
function SpireGear.find(vocation, floor, source, kind)
	for _, d in pairs(defs) do
		if not d.shop and not d.ordinary and d.vocation == vocation and d.floor == floor and d.source == source and (not kind or d.kind == kind) then
			return d
		end
	end
end

-- Give a player the piece for its vocation (used by quest rewards)
function SpireGear.give(player, floor, source)
	local d = SpireGear.find(player:getVocation():getBaseId(), floor, source)
	if not d then
		return nil
	end
	local item, where = SpireGear.make(player, d.id)
	if item and where == "bag" then
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "You received " .. d.name .. ". It is in your backpack: drag it onto your character to wear it.")
	end
	return item
end

-- Pure: does this kill drop a shard? chance per kill, kills since the last shard of this grade, a roll in [0, 1).
-- Pity (FLOOR1_REVIEW.md F1-42): at three times the expected wait the shard is guaranteed.
function SpireGear.shardRoll(chance, sinceLast, roll)
	return roll < chance or sinceLast >= math.floor(3 / chance)
end

-- ---------------------------------------------------------------- the Weaponsmith (spec 4.4, 4.5)
-- A wallet is { count(id), remove(id, n), money(), pay(n) }: a player's (SpireGear.playerWallet) or a test's.
function SpireGear.playerWallet(player)
	return {
		count = function(id) return player:getItemCount(id) end,
		remove = function(id, n) return player:removeItem(id, n) end,
		money = function() return player:getMoney() + player:getBankBalance() end,
		pay = function(n) return player:removeMoneyBank(n) end,
		level = function() return player:getLevel() end,
		refund = function(n) player:setBankBalance(player:getBankBalance() + n) end,
		-- FB8: the climber's own Last Blow Shards of a floor (scripts/spirebound/first_kill.lua)
		lastBlow = function(floor) return SpireFirstKill and SpireFirstKill.countShards(player, floor) or 0 end,
		useLastBlow = function(floor) return SpireFirstKill and SpireFirstKill.useShard(player, floor) end,
	}
end

local function shardName(id, n)
	local names = SpireGearData.tokenNames[id]
	return n == 1 and names[1] or names[2]
end

-- What the next tier costs: ok, { tier, shard, count, gold } or false, message (nothing is taken here)
function SpireGear.upgradeCheck(item, wallet)
	local s, d = SpireGear.state(item), SpireGear.defOf(item)
	if not s then
		return false, "That is not Spirebound gear."
	end
	if s.shop then
		return false, "Starter gear from the shop cannot be upgraded. A Spirebound weapon can: Captain Dorrow gives one at level 10."
	end
	if s.tier >= SpireGearData.MAX_TIER then
		return false, item:getName() .. " is already at its best: tier " .. SpireGearData.MAX_TIER .. "."
	end
	local need = SpireGear.needFor(d, s.tier + 1)
	if wallet.level and wallet.level() < need then
		return false, string.format("Tier %d needs level %d to wear, and you are level %d. Come back when you can carry it.", s.tier + 1, need, wallet.level())
	end
	local tokens = SpireGearData.tokens[d.floor]
	local cost = SpireGearData.TIER_COST[s.tier + 1]
	local shard, need, gold = tokens[cost.grade], SpireGearData.SHARDS_PER_TIER, cost.gold * d.floor
	local have = wallet.count(shard)
	-- FB8: a Last Blow Shard of this floor, owned by this climber, takes the place of all the shards (the gold is paid)
	local lastBlow = have < need and wallet.lastBlow and wallet.lastBlow(d.floor) > 0
	if have < need and not lastBlow then
		return false, string.format("Tier %d needs %d %s and %d gold; you have %d. %s", s.tier + 1, need, shardName(shard, need),
			gold, have, SpireGearData.tokenWhere[shard])
	end
	if wallet.money() < gold then
		return false, string.format("Tier %d costs %d gold as well as the shards.", s.tier + 1, gold)
	end
	return true, { tier = s.tier + 1, shard = shard, count = lastBlow and 0 or need, gold = gold, lastBlow = lastBlow and d.floor or nil }
end

function SpireGear.upgradeWith(item, wallet)
	local ok, cost = SpireGear.upgradeCheck(item, wallet)
	if not ok then
		return false, cost
	end
	if not wallet.pay(cost.gold) then
		return false, "You could not pay the fee."
	end
	if cost.lastBlow then
		wallet.useLastBlow(cost.lastBlow)
	else
		wallet.remove(cost.shard, cost.count)
	end
	SpireGear.setState(item, { tier = cost.tier })
	return true, string.format("Done: %s is now tier %d.%s", item:getName(), cost.tier,
		cost.lastBlow and " Your Last Blow Shard took the place of the shards." or "")
end

-- Remake a weapon in another family of its class and floor: tier kept, familiarity 0. Returns the new item or nil, message.
function SpireGear.reforgeWith(item, family, wallet, into)
	local s, d = SpireGear.state(item), SpireGear.defOf(item)
	if not s or d.kind ~= "weapon" or s.shop then
		return nil, "Only a Spirebound weapon can be reforged."
	end
	if d.source ~= "main" then -- AR1: a shop or found weapon is not a quest weapon in another shape
		return nil, "Only the quest weapon is reforged into another kind. Any other weapon I can {upgrade}, {refine} or {salvage}."
	end
	local target = nil
	for _, w in pairs(defs) do
		if not w.shop and w.kind == "weapon" and w.vocation == d.vocation and w.floor == d.floor and w.source == "main" and w.family == family then
			target = w
		end
	end
	if not target or target.id == d.id then
		return nil, "I can't reforge it into that. Your class's families on this floor: " .. SpireGear.familiesOf(d.vocation, d.floor) .. "."
	end
	local fee = SpireGearData.REFORGE_FEE * d.floor
	if wallet.money() < fee or not wallet.pay(fee) then
		return nil, string.format("A reforge costs %d gold.", fee)
	end
	local new = SpireGear.make(into, target.id, s.quality) -- QA5: the quality goes with it (a reforge never improves it)
	if not new then
		if wallet.refund then
			wallet.refund(fee) -- review item 10: the fee was kept when the new weapon could not be made
		end
		return nil, "You have no room for the new weapon. Your fee is back in your bank."
	end
	SpireGear.setState(new, { tier = s.tier, awakened = s.awakened, quality = s.quality })
	if SpireGear.isReissued(item) then
		SpireGear.markReissued(new) -- CR5: a reforged replacement is still a replacement
	end
	item:remove()
	return new, string.format("Reforged into %s, tier %d. Its familiarity starts again.", new:getName(), s.tier)
end

-- ---------------------------------------------------------------- refine and salvage at the Weaponsmith (QA5, spec 6)
-- Refine: Poor to Average, Average to Fine. Never fails. Masterwork is never made. Returns ok, { to, shard, count,
-- gold } or false, message (nothing is taken here).
function SpireGear.refineCheck(item, wallet)
	local s, d = SpireGear.state(item), SpireGear.defOf(item)
	if not s or d.kind ~= "weapon" or s.shop or not s.quality then
		return false, "Only a Spirebound class weapon has a quality I can refine."
	end
	if s.quality == "masterwork" then
		return false, item:getName() .. " is Masterwork already. Nothing I could do would make it better."
	end
	local cost = SpireGearData.REFINE[s.quality]
	if not cost then
		return false, "Fine is as far as my hammer goes. Masterwork is never made: only the Spire's most dangerous creatures carry one."
	end
	local shard, gold = SpireGearData.tokens[d.floor][cost.grade], cost.gold * d.floor
	local have = wallet.count(shard)
	if have < cost.count then
		return false, string.format("Refining it to %s takes %d %s and %d gold; you have %d. %s", cost.to:sub(1, 1):upper() .. cost.to:sub(2),
			cost.count, shardName(shard, cost.count), gold, have, SpireGearData.tokenWhere[shard])
	end
	if wallet.money() < gold then
		return false, string.format("Refining it costs %d gold as well as the shards.", gold)
	end
	return true, { to = cost.to, shard = shard, count = cost.count, gold = gold }
end

function SpireGear.refineWith(item, wallet)
	local ok, cost = SpireGear.refineCheck(item, wallet)
	if not ok then
		return false, cost
	end
	if not wallet.pay(cost.gold) then
		return false, "You could not pay the fee."
	end
	wallet.remove(cost.shard, cost.count)
	SpireGear.setState(item, { quality = cost.to })
	return true, string.format("Done: it is now %s. Same tier, same familiarity, better steel.", item:getName())
end

-- Salvage: break a quality weapon down for shards (Poor: a rough one, Average: a cut one, Fine: a flawless one,
-- Masterwork: two flawless, and only after asking twice). Tier is lost. Returns ok, { shard, count, quality } or
-- false, message.
function SpireGear.salvageCheck(item)
	local s, d = SpireGear.state(item), SpireGear.defOf(item)
	if not s or d.kind ~= "weapon" or s.shop or not s.quality then
		return false, "I only break down Spirebound class weapons."
	end
	if SpireGear.isReissued(item) then
		return false, "I made that one for you to replace a lost weapon. There's nothing in it worth breaking down."
	end
	if d.ordinary and d.rung ~= "uncommon" and d.rung ~= "rare" then
		-- AR1: shop steel and the common rungs would turn gold into shards; sell those to a shop instead
		return false, "There's nothing in common steel worth breaking down: sell it to a shop. I break down the rarer weapons, and the class weapons."
	end
	local out = SpireGearData.SALVAGE[s.quality]
	return true, { shard = SpireGearData.tokens[d.floor][out.grade], count = out.count, quality = s.quality, tier = s.tier }
end

-- CR5 exploit review: "replace" a lost weapon is easy to repeat (put the weapon in the depot or on the floor first),
-- and a replacement is Average steel, which salvage turned into a cut Hearth Shard: 2,000 gold became a shard as
-- often as anyone liked, skipping the hunt that shards are for. A replacement is marked; salvage refuses it, and a
-- reforge passes the mark on to the new weapon.
local A_REISSUED = "sb_reissued"
function SpireGear.markReissued(item)
	if item then
		item:setCustomAttribute(A_REISSUED, 1)
	end
end

function SpireGear.isReissued(item)
	return item ~= nil and (tonumber(item:getCustomAttribute(A_REISSUED)) or 0) == 1
end

-- Takes the weapon and gives the shards to the player (never onto the floor). Returns ok, message.
function SpireGear.salvageWith(item, player)
	local ok, plan = SpireGear.salvageCheck(item)
	if not ok then
		return false, plan
	end
	local name = item:getName()
	if not item:remove() then
		return false, "I couldn't take it from you."
	end
	if SpireGive and SpireGive.reward then
		SpireGive.reward(player, plan.shard, plan.count)
	else
		player:addItem(plan.shard, plan.count)
	end
	return true, string.format("Broken down: %s gave %d %s.", name, plan.count, shardName(plan.shard, plan.count))
end

function SpireGear.familiesOf(vocation, floor)
	local out = {}
	for _, w in ipairs(SpireGearData.weapons) do
		if w.vocation == vocation and w.floor == floor and w.source == "main" then
			table.insert(out, w.family)
		end
	end
	return table.concat(out, ", ")
end

-- Every item the player carries (slots and nested containers)
function SpireGear.carried(player)
	local out = {}
	local function walk(item)
		table.insert(out, item)
		if item:isContainer() then
			for i = 0, item:getSize() - 1 do
				walk(item:getItem(i))
			end
		end
	end
	for slot = CONST_SLOT_FIRST, CONST_SLOT_LAST do
		local it = player:getSlotItem(slot)
		if it then
			walk(it)
		end
	end
	-- the Store Inbox too: a reward that found no room waits there (SpireGear.make)
	local inbox = player.getStoreInbox and player:getStoreInbox()
	if inbox then
		for i = 0, inbox:getSize() - 1 do
			walk(inbox:getItem(i))
		end
	end
	return out
end

-- ---------------------------------------------------------------- the Floor 1 path (spec 4.5)
-- Pure: what Captain Dorrow says about the barracks' weapon: "no_class", "too_low", "offer" or "has"
SpireGear.MAIN_LEVEL = 10
function SpireGear.dorrowOffer(level, vocation, earnedId)
	if not SpireGearData.style[vocation] then
		return "no_class"
	end
	if earnedId then
		return "has"
	end
	if level < SpireGear.MAIN_LEVEL then
		return "too_low"
	end
	return "offer"
end

-- Pure: the main weapon of a family for a vocation and floor
function SpireGear.mainFor(vocation, floor, family)
	for _, d in pairs(defs) do
		if not d.shop and d.kind == "weapon" and d.source == "main" and d.vocation == vocation and d.floor == floor and d.family == family then
			return d
		end
	end
end

-- +1 tier, free (the temper quest). Only a raw weapon (below tier 2): review item 10, it could be saved to skip tier 5.
SpireGear.TEMPER_BELOW = 2
function SpireGear.temper(item)
	local s = SpireGear.state(item)
	if not s or s.shop or s.tier >= SpireGearData.MAX_TIER or s.tier >= SpireGear.TEMPER_BELOW then
		return false
	end
	SpireGear.setState(item, { tier = s.tier + 1 })
	return true
end

-- The awakening (the floor boss): its new name and final base power, once
function SpireGear.awaken(item)
	local s, d = SpireGear.state(item), SpireGear.defOf(item)
	if not s or s.shop or d.kind ~= "weapon" or s.awakened then
		return false
	end
	SpireGear.setState(item, { awakened = true })
	return true
end

-- Pure: what a credited fighter gets from a Floor 1 boss
SpireGear.BOSS_REWARDS = { ["Gate Hound"] = { shards = 3, grade = "cut", floor = 1 }, ["Axe-Lord of the Stair"] = { awaken = 1 } }
function SpireGear.bossReward(boss, hadShards)
	local r = SpireGear.BOSS_REWARDS[boss]
	if not r then
		return {}
	end
	return { shards = r.shards and (hadShards and 0 or r.shards) or 0, grade = r.grade, floor = r.floor, awaken = r.awaken }
end

-- WA5 (spec 2026-11-27-weapon-review.md 3.4, Claude's call): retune moves the tier of one of your Floor n weapons to
-- another. Pure: the target gets the source's tier minus one (never below its own), the source drops to tier 0.
function SpireGear.retunePlan(sourceTier, targetTier)
	return math.max(targetTier, sourceTier - 1), 0
end

-- The weapon in hand is the target; the source is your other Floor n weapon with the highest tier.
-- Returns ok, { source, target, newTier, fee } or false, message. Nothing is changed here.
function SpireGear.retuneCheck(player)
	local target, td = SpireGear.mainWeapon(player)
	if not target or not td or td.shop or td.kind ~= "weapon" then
		return false, "Hold the weapon that should take the tiers in your hand, and carry the one that gives them."
	end
	local ts = SpireGear.state(target)
	local source, ss
	for _, it in ipairs(SpireGear.carried(player)) do
		local s, d = SpireGear.state(it), SpireGear.defOf(it)
		if it ~= target and s and not s.shop and d.kind == "weapon" and d.floor == td.floor and (not ss or s.tier > ss.tier) then
			source, ss = it, s
		end
	end
	if not source then
		return false, "Carry another of your Floor " .. td.floor .. " weapons: its tiers are what I move."
	end
	local newTier = SpireGear.retunePlan(ss.tier, ts.tier)
	if newTier <= ts.tier then
		return false, string.format("%s is tier %d and %s tier %d: retuning would gain nothing.", source:getName(), ss.tier, target:getName(), ts.tier)
	end
	local need = SpireGear.needFor(td, newTier)
	if player:getLevel() < need then
		return false, string.format("Tier %d needs level %d to wear, and you are level %d.", newTier, need, player:getLevel())
	end
	return true, { source = source, target = target, newTier = newTier, fee = SpireGearData.RETUNE_FEE * td.floor }
end

function SpireGear.retuneWith(player, wallet)
	local ok, plan = SpireGear.retuneCheck(player)
	if not ok then
		return false, plan
	end
	if wallet.money() < plan.fee or not wallet.pay(plan.fee) then
		return false, string.format("A retune costs %d gold.", plan.fee)
	end
	SpireGear.setState(plan.target, { tier = plan.newTier })
	SpireGear.setState(plan.source, { tier = 0 })
	return true, string.format("Done: %s is now tier %d, and %s is back to tier 0.", plan.target:getName(), plan.newTier, plan.source:getName())
end

-- A Floor n weapon the player holds or carries (the one in hand first)
function SpireGear.floorWeapon(player, floor)
	local item, d = SpireGear.mainWeapon(player)
	if item and d.floor == floor and not d.shop then
		return item
	end
	for _, it in ipairs(SpireGear.carried(player)) do
		local dd = SpireGear.defOf(it)
		if dd and dd.kind == "weapon" and dd.floor == floor and not dd.shop then
			return it
		end
	end
end

function SpireGear.temperFor(player, floor)
	local item = SpireGear.floorWeapon(player, floor)
	if item and SpireGear.temper(item) then
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, item:getName() .. " is tempered: tier " .. SpireGear.state(item).tier .. ".")
	elseif item and SpireGear.state(item) and SpireGear.state(item).tier >= SpireGear.TEMPER_BELOW then
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, item:getName() .. " is already past raw steel (tier 2 or more): the field temper adds nothing to it.")
	else
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Bring your Floor 1 weapon next time and it will be tempered.")
	end
end

-- Give every credited fighter its boss reward (public and private kills alike). A fighter who died during the fight
-- (or logged out) is not in the game at the kill: the reward waits and arrives when they next log in (2026-11-26: two
-- test characters who fell before the Axe-Lord died lost their awakening).
-- (2026-11-28: was "spirebound-boss-pending", the same store SpireBoss keeps waiting titles in as a list; a fighter who
-- fell before the boss then got a script error at every login and could not get back into the game. Own store now;
-- collectPending also takes over the old text values.)
local PENDING = "spirebound-gear-pending"
local OLD_PENDING = "spirebound-boss-pending"

function SpireGear.grantBoss(boss, creditNames)
	if not SpireGear.BOSS_REWARDS[boss] then
		return
	end
	for _, name in ipairs(creditNames) do
		local p = Player(name)
		if p then
			SpireGear.giveBossReward(p, boss)
		else
			local waiting = kv.scoped(PENDING):get(name)
			kv.scoped(PENDING):set(name, (waiting and (waiting .. ";") or "") .. boss)
		end
	end
end

function SpireGear.collectPending(p)
	local waiting = kv.scoped(PENDING):get(p:getName())
	local old = kv.scoped(OLD_PENDING):get(p:getName())
	if type(old) == "string" then -- a reward saved in the shared store before the fix
		waiting = (waiting and (waiting .. ";") or "") .. old
		kv.scoped(OLD_PENDING):remove(p:getName())
	end
	if not waiting then
		return
	end
	kv.scoped(PENDING):remove(p:getName())
	for boss in tostring(waiting):gmatch("[^;]+") do
		p:sendTextMessage(MESSAGE_EVENT_ADVANCE, "You fell before the " .. boss .. " did, but your party finished the fight: your share is here.")
		SpireGear.giveBossReward(p, boss, true)
	end
end

-- WA5 (spec C6): the floor boss awakens the weapon in your hand. A fighter who was dead at the kill (late = true) gets
-- it on their Floor n weapon with the most familiarity bonded to them.
function SpireGear.awakenTarget(p, floor, late)
	if not late then
		local item, d = SpireGear.mainWeapon(p)
		if item and d and d.floor == floor and not d.shop and d.kind == "weapon" then
			return item
		end
		return nil
	end
	local rows = {}
	for _, it in ipairs(SpireGear.carried(p)) do
		local s, d = SpireGear.state(it), SpireGear.defOf(it)
		if s and d.kind == "weapon" then
			table.insert(rows, { item = it, floor = d.floor, shop = s.shop, awakened = s.awakened, bond = s.bond, fam = s.famPoints })
		end
	end
	local pick = SpireGear.pickLate(rows, floor, p:getGuid())
	return pick and pick.item or nil
end

-- Pure: of these weapon rows, the not yet awakened Floor n one with the most familiarity bonded to guid (or unbonded)
function SpireGear.pickLate(rows, floor, guid)
	local best
	for _, r in ipairs(rows) do
		if not r.shop and r.floor == floor and not r.awakened and (r.bond == nil or r.bond == guid) and (not best or r.fam > best.fam) then
			best = r
		end
	end
	return best
end

function SpireGear.giveBossReward(p, boss, late)
	do
		do
			local k = p:kv():scoped("spirebound")
			local flag = "boss_credit_" .. boss
			local plan = SpireGear.bossReward(boss, k:get(flag) ~= nil)
			k:set(flag, os.time())
			if boss == "Gate Hound" and SpireStairKey then
				SpireStairKey.update(p) -- one piece of the Stair Key
			end
			if plan.shards > 0 then
				SpireGive.reward(p, SpireGearData.tokens[plan.floor][plan.grade], plan.shards)
				p:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format("%s leaves you %d %s.", boss, plan.shards, SpireGearData.tokenNames[SpireGearData.tokens[plan.floor][plan.grade]][2]))
			end
			if plan.awaken then
				local item = SpireGear.awakenTarget(p, 1, late)
				if item and SpireGear.awaken(item) then
					p:getPosition():sendMagicEffect(CONST_ME_HOLYAREA)
					p:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Your weapon awakens: " .. item:getName() .. "!")
				elseif item then
					p:sendTextMessage(MESSAGE_EVENT_ADVANCE, item:getName() .. " is already awakened. To awaken another weapon, hold it at another kill.")
				else
					p:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Hold a Floor 1 weapon in your hand when you defeat the " .. boss .. " to awaken it.")
				end
			end
		end
	end
end

-- ---------------------------------------------------------------- secret gear (adventure layer 4.1)
-- A ring, an amulet or boots that only a secret gives (SpireGearData.secretGear, tools/gen_gear.py). Given to its
-- finder at first, then trades, drops, stores and sells like other gear (Jay, Q100). Bonuses work while worn.
local A_SECRET = "sb_secret"
SpireGear.SECRET_SLOTS = { feet = CONST_SLOT_FEET, necklace = CONST_SLOT_NECKLACE, ring = CONST_SLOT_RING }

function SpireGear.secretDef(id)
	for _, g in ipairs(SpireGearData.secretGear or {}) do
		if g.id == id then
			return g
		end
	end
end

function SpireGear.secretOf(item)
	if not item or not item.getCustomAttribute then
		return nil
	end
	local id = item:getCustomAttribute(A_SECRET)
	return id and SpireGear.secretDef(id) or nil
end

-- true if the item is secret gear or holds some (a bag with the boots in it)
function SpireGear.holdsSecret(item)
	if SpireGear.secretOf(item) then
		return true
	end
	if item and item.isContainer and item:isContainer() then
		for _, inner in ipairs(item:getItems(true) or {}) do
			if SpireGear.secretOf(inner) then
				return true
			end
		end
	end
	return false
end

function SpireGear.makeSecret(g)
	local item = Game.createItem(g.base, 1)
	if not item then
		return nil
	end
	item:setCustomAttribute(A_SECRET, g.id)
	item:setAttribute(ITEM_ATTRIBUTE_NAME, g.name)
	item:setAttribute(ITEM_ATTRIBUTE_DESCRIPTION, SpireGear.secretText(g))
	return item
end

-- Jay, 2026-11-27 (Q100): "secret gear can be traded." Only a secret makes one, but once found it is ordinary gear.
function SpireGear.secretText(g)
	return "Secret: " .. g.text .. " while worn. Only a hidden secret gives this."
end

-- Once per character. Returns true when given (or already owned).
function SpireGear.giveSecretGear(player, id)
	local g = SpireGear.secretDef(id)
	if not g then
		return false
	end
	local k = player:kv():scoped("spirebound-secret-gear")
	if k:get(id) then
		return true
	end
	local item = SpireGear.makeSecret(g)
	if not item then
		return false
	end
	local slot = SpireGear.SECRET_SLOTS[g.slot]
	local ok = (slot and not player:getSlotItem(slot) and player:addItemEx(item, false, slot, FLAG_NOLIMIT) == RETURNVALUE_NOERROR)
		or player:addItemEx(item, false, INDEX_WHEREEVER, FLAG_NOLIMIT) == RETURNVALUE_NOERROR
	if not ok then
		local inbox = player.getStoreInbox and player:getStoreInbox()
		ok = inbox and inbox:addItemEx(item, INDEX_WHEREEVER, FLAG_NOLIMIT) == RETURNVALUE_NOERROR
	end
	if not ok then
		item:remove()
		return false
	end
	k:set(id, os.time())
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format("You found %s! %s while worn. Only a secret gives this; keep it, trade it or sell it.", g.name, g.text))
	player:getPosition():sendMagicEffect(CONST_ME_FIREWORK_YELLOW or CONST_ME_GIFT_WRAPS)
	SpireGear.applySecret(player)
	return true
end

-- Pure: totals of worn secret gear rows
function SpireGear.secretTotals(rows)
	local t = { speed = 0, health = 0, mana = 0, skill = 0 }
	for _, g in ipairs(rows) do
		for k in pairs(t) do
			t[k] = t[k] + (g[k] or 0)
		end
	end
	return t
end

local SECRET_SUBID = 4610
local secretSpeed = {}
SpireCleanup.add(function(pid) secretSpeed[pid] = nil end)

function SpireGear.wornSecrets(player)
	local out = {}
	for _, slot in pairs(SpireGear.SECRET_SLOTS) do
		local g = SpireGear.secretOf(player:getSlotItem(slot))
		if g and SpireGear.SECRET_SLOTS[g.slot] == slot then
			table.insert(out, g)
		end
	end
	return out
end

function SpireGear.applySecret(player)
	local t = SpireGear.secretTotals(SpireGear.wornSecrets(player))
	player:removeCondition(CONDITION_ATTRIBUTES, CONDITIONID_DEFAULT, SECRET_SUBID)
	if t.health > 0 or t.mana > 0 or t.skill > 0 then
		local c = Condition(CONDITION_ATTRIBUTES)
		c:setParameter(CONDITION_PARAM_SUBID, SECRET_SUBID)
		c:setParameter(CONDITION_PARAM_TICKS, -1)
		if t.health > 0 then
			c:setParameter(CONDITION_PARAM_STAT_MAXHITPOINTSPERCENT, 100 + math.floor(t.health * 100 + 0.5))
		end
		if t.mana > 0 then
			c:setParameter(CONDITION_PARAM_STAT_MAXMANAPOINTSPERCENT, 100 + math.floor(t.mana * 100 + 0.5))
		end
		if t.skill > 0 then
			local voc = player:getVocation():getBaseId()
			if voc == 3 then
				c:setParameter(CONDITION_PARAM_SKILL_DISTANCE, t.skill)
			elseif voc == 4 then
				c:setParameter(CONDITION_PARAM_SKILL_MELEE, t.skill) -- sword, axe and club
			else
				c:setParameter(CONDITION_PARAM_STAT_MAGICPOINTS, t.skill)
			end
		end
		player:addCondition(c)
	end
	local pid = player:getId()
	local had = secretSpeed[pid] or 0
	if t.speed ~= had then
		player:changeSpeed(t.speed - had)
		secretSpeed[pid] = t.speed
	end
	return t
end
