-- The night run's hands (tools/nightrun, design docs/superpowers/specs/2026-12-06-night-run-playtesters-design.md 6.1).
-- Used by autopilot.lua when the run file says "fair": true. Everything here comes from what a player can see:
--   * the spells: the client's own spellbook (gamelib/spells.lua, the window a player opens) for this class and level,
--     never the server's test command "/pilot fightkit" (sword skills and their bar are shelved: legacy/sword_skills);
--   * a spell it has not learned yet is found out the way a player finds out: the server says no, and it stops trying
--     until its next level;
--   * gear: the "You see ..." line a Look gives (attack, armour, who may wield it, weight);
--   * prices: what the shops' trade windows offered (remembered in nightrun_prices.json in the client's folder).
-- Nothing here reads damage or loot numbers from the server.
NightHands = {}
local H = NightHands

-- player:getVocation() in the client is the CLIENT number of the class (server/core-overrides/XML/vocations.xml,
-- clientid=), not the server's: Vanguard 1, Ranger 2, Arcanist 3, Mystic 4 (promoted 11-14). The spellbook's
-- "vocations" lists hold the SERVER numbers (Arcanist 1, Mystic 2, Ranger 3, Vanguard 4, promoted +4).
-- (triage 2026-12-07: mixing the two gave every tester another class's spells, heal level and ammo rule)
local VOCN = { [1] = 'Vanguard', [2] = 'Ranger', [3] = 'Arcanist', [4] = 'Mystic',
    [11] = 'Vanguard', [12] = 'Ranger', [13] = 'Arcanist', [14] = 'Mystic' }
local SERVER_VOC = { [1] = 4, [2] = 3, [3] = 1, [4] = 2, [11] = 8, [12] = 7, [13] = 5, [14] = 6 }
H.VOCN = VOCN
function H.serverVoc(clientVoc) return SERVER_VOC[clientVoc] or clientVoc end
H.use = {}          -- words -> { considered, used, refused, kind, name }
H.unlearned = {}    -- words the server refused as not learned / not this class (until the next level)
H.lastCast = nil    -- { words, t }
H.looks = {}        -- item key -> parsed look
H.lookQueue = {}
H.pendingLook = nil
H.prices = {}       -- lower-case item name -> best sell price seen in a trade window
H.notes = {}        -- things for the head (equip made, refusals...), emptied into each state

local function clock() return g_clock.millis() / 1000 end

function H.note(s)
    H.notes[#H.notes + 1] = s
    if #H.notes > 30 then table.remove(H.notes, 1) end
end

-- ------------------------------------------------------------------------------------------------ the spell kit
local function learnLevel(s, voc)
    local name = VOCN[voc]
    local lv = name and (s.description or ''):match('(%d+) %(' .. name .. '%)')
    return tonumber(lv) or s.level or 1
end

-- (SP2) "At level 58 it becomes Rapid Volley.": from that level the book's own words say the spell is gone
local function becameAt(s)
    return tonumber((s.description or ''):match('At level (%d+) it becomes '))
end

-- (2026-12-23) the spell's own kind from the game's spell table (tools/gen_spellbook.py writes it into the spellbook
-- entry), in the testers' words. Rally Cry's line was reworded and the old match below read it as 'other': no tester
-- tank taunted. A kind that is neither here nor in H.UNUSED fails tools/nightrun/spellkit.py --selftest.
H.KIND = {
    attack_target = 'attack_target', strike = 'strike', attack_area = 'attack_area', zone = 'zone',
    heal_self = 'heal', heal = 'heal', heal_burst = 'heal', heal_last_stand = 'heal_last',
    heal_target = 'heal_target', hot_target = 'ally_target', heal_party = 'heal_party', heal_zone = 'ally_party',
    heal_chain = 'ally_party', taunt = 'taunt', party_buff = 'party_buff', dr_party = 'dr_party', dr_self = 'dr_self',
    food = 'food', manashield = 'manashield', banner = 'dr_party',
}
-- the kinds the testers do not cast (movement, utility, summons, forms, and spells aimed at a single friend)
H.UNUSED = {
    blink = true, breach = true, break_free = true, cleanse = true, conjure = true, dash = true,
    decoy = true, dr_adjacent = true, dr_target = true, find_person = true, form = true, gravity = true, haste = true,
    invisible = true, leap_away = true, levitate = true, light = true, mana_party = true, mark = true,
    party_haste = true, purify = true, reflect = true, reveal = true, riposte = true, root = true, seed = true,
    slow_area = true, snare_ring = true, summon = true, trail_dash = true, undying = true, vine_wall = true,
}

-- what the spell does: its kind from the game's table, else what the spellbook's one-line description says
function H.kindOf(s)
    local d = (s.description or ''):lower()
    if s.kind then
        local k = H.KIND[s.kind]
        -- ground that only slows names no element and stays out of the fight kit (as the line match below does)
        if k == 'zone' and not d:find('hurts whatever stands in it with ') then return 'other' end
        return k or 'other'
    end
    if d:find('^heals you and your party') then return 'heal_party' end
    if d:find('^heals everyone of your party') or d:find('^a heal that jumps') then return 'ally_party' end
    if d:find('^heals a friend %(say the name') then return 'heal_target' end
    if d:find('^heals a friend a little') then return 'ally_target' end
    if d:find('^heals you') or d:find('^a burst of healing') then return 'heal' end
    if d:find('^a big heal') then return 'heal_last' end
    if d:find('^strikes your target') then return 'attack_target' end
    if d:find('^a heavy melee blow') then return 'strike' end
    if d:find('^hits every monster') then return 'attack_area' end
    -- (2026-12-23) Rally Cry's line became "Makes nearby monsters walk to you and attack only you ..." (1b2fb5fe): the
    -- old match read it as 'other' and the tank of a boss fight never cast it
    if d:find('^makes nearby monsters attack you') or d:find('^makes nearby monsters walk to you') then return 'taunt' end
    if d:find('^strengthens you and your party') then return 'party_buff' end
    if d:find('^your party takes less damage') then return 'dr_party' end
    if d:find('^you take less damage') then return 'dr_self' end
    if d:find('^makes food') then return 'food' end
    if d:find('^damage takes your mana before your health') then return 'manashield' end
    -- (SP2) ground that hurts what stands in it: an attack for a crowd. Ground that only slows names no element
    -- and stays out of the fight kit.
    if d:find('^leaves burning ground that hurts whatever stands in it with ') then return 'zone' end
    return 'other'
end

local function track(words, name, kind)
    local u = H.use[words]
    if not u then
        u = { considered = 0, used = 0, refused = 0, kind = kind, name = name }
        H.use[words] = u
    end
    return u
end

-- (2026-12-22) style abilities and Lost Arts come from Mastery and story quests, not from levels: a player's spell
-- list marks the ones not earned, and the tester reads the same word (it used to try each one once and be refused).
-- note: what the spell list was last told (its spellRanks); nil before the server has spoken
function H.ownsSpecialPure(name, special, note)
    if not special then return true end
    if type(note) ~= 'table' or not note.told then return false end
    return type(note.held) ~= 'table' or note.held[name] == nil
end

function H.ownsSpecial(name, s)
    local list = modules and modules.game_spelllist
    return H.ownsSpecialPure(name, s.special, list and list.spellRanks)
end

-- as opening the spell list does: ask the server what the character has (ranks, next unlock, what is not owned)
function H.askSpellList()
    pcall(function()
        local protocol = g_game.getProtocolGame()
        if protocol and protocol.sendExtendedJSONOpcode then
            protocol:sendExtendedJSONOpcode(210, { t = 'spellranks' })
        end
    end)
end

-- the kit in the same shape autopilot.lua's useKit reads ("/pilot fightkit" used to fill it)
function H.buildKit(player)
    local voc, lvl, maxMana = player:getVocation(), player:getLevel(), player:getMaxMana()
    local k = { attack = {}, heal = {}, skills = {}, ally = {}, buff = {}, food = {}, owned = {}, shield = {} }
    local book = SpellInfo and SpellInfo.Default or {}
    H.askSpellList()
    for name, s in pairs(book) do
        if table.contains(s.vocations or {}, H.serverVoc(voc)) and learnLevel(s, voc) <= lvl and H.ownsSpecial(name, s)
                and (s.mana or 0) <= maxMana and not H.unlearned[s.words] and lvl < (becameAt(s) or math.huge) then
            local kind = H.kindOf(s)
            local cd = math.max(1, (s.exhaustion or 2000) / 1000)
            local e = { words = s.words, mana = s.mana or 0, cd = cd, name = name }
            track(s.words, name, kind)
            k.owned[#k.owned + 1] = name
            if kind == 'attack_target' then
                e.range = 4; table.insert(k.attack, e)
            elseif kind == 'strike' or kind == 'attack_area' or kind == 'zone' then
                e.range = 1; e.area = kind ~= 'strike'; table.insert(k.attack, e)
            elseif kind == 'heal' or kind == 'heal_last' then
                e.last = kind == 'heal_last'; table.insert(k.heal, e)
            elseif kind == 'heal_target' then -- no name heals yourself
                table.insert(k.heal, { words = s.words, mana = e.mana, cd = cd, name = name })
                table.insert(k.ally, { words = s.words, mana = e.mana, cd = cd, kind = 'target', name = name })
            elseif kind == 'heal_party' then
                table.insert(k.heal, { words = s.words, mana = e.mana, cd = cd, name = name })
                table.insert(k.ally, { words = s.words, mana = e.mana, cd = cd, kind = 'party', name = name })
            elseif kind == 'ally_party' then
                e.kind = 'party'; table.insert(k.ally, e)
            elseif kind == 'ally_target' then
                e.kind = 'target'; table.insert(k.ally, e)
            elseif kind == 'taunt' or kind == 'party_buff' or kind == 'dr_party' or kind == 'dr_self' then
                e.kind = kind; e.dur = 0; table.insert(k.buff, e)
            elseif kind == 'food' then
                table.insert(k.food, e)
            elseif kind == 'manashield' then -- (Jay, 2026-12-09: casters hunt behind a mana shield)
                table.insert(k.shield, e)
            end
        end
    end
    -- cheapest heal first (useKit casts the first it can afford), the big last-stand heal last
    table.sort(k.heal, function(a, b)
        if (a.last or false) ~= (b.last or false) then return not a.last end
        return a.mana < b.mana
    end)
    return k
end

function H.describeKit(k)
    local function names(list)
        local out = {}
        for _, e in ipairs(list) do out[#out + 1] = e.name or e.words end
        return table.concat(out, ', ')
    end
    return string.format('attack [%s] heal [%s] ally [%s] buff [%s] food [%s]', names(k.attack), names(k.heal),
        names(k.ally), names(k.buff), names(k.food))
end

-- class thresholds (design 6.1: "by health thresholds that depend on the class")
-- (Jay, 2026-12-22: "i always ran my bot healing spells below 70-80% and then potions below 50 ... its easy for monsters
-- to combo and kill the hunter if they are that low") heal spells below 75% and health potions below 50% for every class
-- (Jay, 2026-12-26, which replaces those marks: "vanguards and rangers can spell heal at 90% helath. they can potion heal
-- health at 65% / casters can spell heal at 99% health (they should have mana shield up always) and heal mana with potion
-- at 70% mana.") A caster's health potion stays the last resort it was, at 50%
local HEAL_AT = { Vanguard = 0.90, Ranger = 0.90, Arcanist = 0.99, Mystic = 0.99 }
-- casters drink health potions only as a last resort: they heal health with their spells and live on mana potions
-- (Jay, 2026-12-09: "using almost solely magic potions. their healings bots should be set to use magic spells to heal")
local POTION_AT = { Vanguard = 65, Ranger = 65, Arcanist = 50, Mystic = 50 }
local MANA_AT = { Arcanist = 0.70, Mystic = 0.70 }   -- casters: a mana potion below this share of their mana
function H.manaAt(voc) return MANA_AT[VOCN[voc] or ''] end
local HOLD = { Vanguard = 4, Ranger = 2, Arcanist = 2, Mystic = 2 }   -- monsters next to it before it backs off when hurt
function H.healAt(voc) return HEAL_AT[VOCN[voc] or ''] or 0.6 end
function H.potionAt(voc) return POTION_AT[VOCN[voc] or ''] or 45 end
function H.hold(voc) return HOLD[VOCN[voc] or ''] or 2 end

-- (2026-12-22) by the spell's own words (e.key): a heal said with a name, mend other "Pilot X", was counted under
-- nothing, so the night report listed Mend Other as "owned but never cast" while it was cast
function H.considered(e)
    local u = H.use[e.key or e.words]
    if u then u.considered = u.considered + 1 end
end

function H.cast(e)
    local u = H.use[e.key or e.words]
    if u then u.used = u.used + 1; u.mana = (u.mana or 0) + (e.mana or 0) end
    H.lastCast = { words = e.words, t = clock() }
end

-- (Jay, 2026-12-22) the rotation a player plays (rotation.lua, made by tools/gen_rotation.py from the spell list):
-- a spell's role at this level (everyday / big / area / other), its damage for its mana, how many an area holds, and
-- its shape. nil for a spell the rotation does not list (a style ability, a Lost Art).
function H.role(words, clientVoc, lvl)
    local R = NightRotation and NightRotation.spells[words]
    local roles = R and R.roles[VOCN[clientVoc] or '']
    if not roles then return nil end
    local i = 1
    for j, b in ipairs(NightRotation.bands) do
        if lvl >= b then i = j end
    end
    return roles[i], R.dpm[i], R.cap, R.shape
end

-- (the lead, 2026-12-22) damage by spell for the report: the game's "loses N hitpoints due to your attack" lines within
-- a second of a spell are that spell's (an area spell's lines are added up), the rest the weapon's
H.weaponDamage = 0
function H.damageLine(text)
    local n = text:match('loses (%d+) hitpoints? due to your')   -- the game writes "due to your  attack" (two spaces)
    if not n then return false end
    local lc = H.lastCast
    local u = lc and clock() - lc.t < 1.0 and H.use[lc.words]
    if u then u.damage = (u.damage or 0) + tonumber(n) else H.weaponDamage = H.weaponDamage + tonumber(n) end
    return true
end

-- (2026-12-22, the spell session's finding) a drink the game refused, read from the game's own answer only: the
-- character itself says "Only Vanguards and Rangers of level 14 or above may drink this fluid." (potions.lua's
-- description, said by the drinker), or "Sorry, not possible." comes back, within 2 seconds of the drink. The old test
-- took any text with "can only be" or "may drink" as a refusal, and every weapon's look text says "It can only be
-- wielded properly by ...": a tester that looked at a weapon never drank that potion again in its session (15 of 25
-- caster deaths in NR16 and the 2026-12-22 band hours came after it). mine: the text is the character's own speech.
H.REFUSAL_WINDOW, H.REFUSAL_RETRY = 2, 600
function H.potionRefusal(text, mine, sinceDrink)
    if not sinceDrink or sinceDrink < 0 or sinceDrink > H.REFUSAL_WINDOW then return false end
    if text:find('^You see ') then return false end
    if mine and text:find('^Only [%w ,]- may drink this %a+%.$') then return true end
    if not mine and text == 'Sorry, not possible.' then return true end
    return false
end

-- a struck-off potion is tried again after a while (a level gained may have lifted the refusal)
function H.potionStillRefused(at, t)
    return at ~= nil and t - at < H.REFUSAL_RETRY
end

-- the server's answer to a cast it refused
local NOT_LEARNED = { 'learn this spell', 'vocation cannot', 'do not have enough level', 'need to learn', 'not learned',
    'mastery reaches', 'style ability', 'has become' }
function H.onText(text)
    if H.damageLine(text) then return end
    local lc = H.lastCast
    -- (2026-12-22) only the game's answer: never a look ("You see ... has become ...") or a line with a speaker
    if lc and clock() - lc.t < 1.5 and not text:find('^You see ') and not text:find('^[%a ]+: ') then
        local low = text:lower()
        for _, p in ipairs(NOT_LEARNED) do
            if low:find(p, 1, true) then
                H.unlearned[lc.words] = true
                local u = H.use[lc.words]
                if u then u.refused = u.refused + 1 end
                H.note('the server refused "' .. lc.words .. '": ' .. text)
                H.lastCast = nil
                return 'unlearned'
            end
        end
        if low:find('you are exhausted') or low:find('not enough mana') or low:find('you need a') then
            local u = H.use[lc.words]
            if u then u.refused = u.refused + 1 end
        end
    end
    if text:find('^You see ') and H.pendingLook then
        H.readLook(text)
    end
    -- (band run 2026-12-22, level 28) a refused arrow move rests the arrow rule 5 minutes: the Ranger moved looted
    -- arrows into a full quiver, and after losing its quiver into the ammo slot, every 5 s for three hours (1,038
    -- "You cannot dress this object there.", 40 "You cannot put more objects in this container.")
    if H.arrowRefusal(text, H.arrowTry and clock() - H.arrowTry) then H.arrowRest = clock() + H.ARROW_REST end
    if text:find('You advanced') then H.unlearned = {} end
end

-- ------------------------------------------------------------------------------------------------ gear (Look)
local SLOTNAME = { [InventorySlotHead] = 'head', [InventorySlotBody] = 'body', [InventorySlotLeg] = 'legs',
    [InventorySlotFeet] = 'feet', [InventorySlotLeft] = 'left', [InventorySlotRight] = 'right', [InventorySlotAmmo] = 'ammo' }
local WORDSLOT = { { 'helmet', InventorySlotHead }, { 'hat', InventorySlotHead }, { 'cap', InventorySlotHead }, { 'hood', InventorySlotHead },
    { 'coif', InventorySlotHead }, { 'legs', InventorySlotLeg }, { 'trousers', InventorySlotLeg }, { 'boots', InventorySlotFeet },
    { 'sandals', InventorySlotFeet }, { 'shoes', InventorySlotFeet }, { 'armor', InventorySlotBody }, { 'armour', InventorySlotBody },
    { 'robe', InventorySlotBody }, { 'coat', InventorySlotBody }, { 'tunic', InventorySlotBody }, { 'mail', InventorySlotBody },
    { 'shield', InventorySlotRight }, { 'arrow', InventorySlotAmmo }, { 'bolt', InventorySlotAmmo }, { 'spear', InventorySlotLeft },
    { 'cloak', InventorySlotBody }, { 'skirt', InventorySlotLeg }, { 'spellbook', InventorySlotRight }, { 'grimoire', InventorySlotRight } }
-- AR5: the Armoury's look names the kind first ("Body armour for a Ranger, level 26."), so a piece whose name says
-- nothing (our own ranger's cloak, silkweave skirt, ember-bound grimoire) still goes to the right slot
local KINDSLOT = { helmet = InventorySlotHead, armour = InventorySlotBody, legs = InventorySlotLeg, boots = InventorySlotFeet,
    shield = InventorySlotRight, spellbook = InventorySlotRight }

local function keyOf(it)
    return tostring(it:getId())
end

-- "You see a fine iron sword (Atk:15, Def:12 +1). It can only be wielded properly by vanguards of level 10 or higher.
--  It weighs 35.00 oz."
function H.readLook(text)
    local it = H.pendingLook
    H.pendingLook = nil
    if not it then return end
    local low = text:lower()
    local L = { text = text }
    L.atk = tonumber(text:match('Atk:%s*(%d+)')) or tonumber(text:match('Attack:%s*(%d+)'))
    L.def = tonumber(text:match('Def:%s*(%d+)'))
    L.arm = tonumber(text:match('Arm:%s*(%d+)'))
    -- AR4: what the Armoury's look text says (Spirebound and ladder pieces): the damage it adds, whom it is for,
    -- two-handed or not. "+17% damage" (a piece with tiers or quality) or "It adds 17% to your damage." (untouched)
    L.pct = tonumber(text:match('([%+%-]%d+)%% damage')) or tonumber(low:match('adds (%d+)%% to your damage'))
    L.forWho = low:match('spirebound %a+ for (an? %a+)') or low:match(' for (an? [%a ]-), level')
        or (low:find(' for any class', 1, true) and 'any class') or nil
    L.twoHanded = low:find('two-handed', 1, true) ~= nil
    local kindWord = low:match('[%.\n]%s*(%a+) for an? %a') or low:match('[%.\n]%s*(%a+) for any class')
    L.weapon = L.atk ~= nil or low:find('spirebound weapon', 1, true) ~= nil
        or kindWord == 'wand' or kindWord == 'rod' or kindWord == 'bow' or kindWord == 'crossbow'
    L.weight = tonumber(text:match('weighs ([%d%.]+) oz'))
    L.name = text:match('^You see an? (.-)[%.%(]') or text:match('^You see (.-)[%.%(]')
    local who, lv = low:match('wielded properly by (.-) of level (%d+)')
    L.who, L.level = who, tonumber(lv)
    -- the Armoury writes the level after whom a piece is for ("Helmet for a Vanguard, level 12."): without it the testers
    -- tried a level 12 helmet at level 10 every few seconds (NR10 run, 2026-12-20: "You need level 12 to wear this.")
    if not L.level then L.level = tonumber(low:match(' for an? [%a ]-, level (%d+)')) end
    if not who then L.who = low:match('can only be wielded by (.-)[%.,]') or low:match('only (%a+s) can') end
    L.slot = nil
    local cs = it.getClothSlot and select(2, pcall(function() return it:getClothSlot() end))
    if type(cs) == 'number' and cs > 0 then L.slot = cs end
    -- (the kind can be two words: "Body armour for a Ranger")
    local slotWord = low:match('[%.\n]%s*%a+ (%a+) for an? %a') or low:match('[%.\n]%s*%a+ (%a+) for any class') or kindWord
    if not L.slot and slotWord and KINDSLOT[slotWord] then L.slot = KINDSLOT[slotWord] end
    if not L.slot and L.name then
        for _, w in ipairs(WORDSLOT) do
            if L.name:lower():find(w[1], 1, true) then L.slot = w[2] break end
        end
    end
    if not L.slot and L.weapon then L.slot = InventorySlotLeft end
    H.looks[it.__key] = L
end

function H.canWear(player, L)
    local need = L.text and tonumber(L.text:match('needs level (%d+) to wear'))
    if need and need > player:getLevel() then return false end
    -- AR4: the Armoury says whom a piece is for ("for a Vanguard", "for an Arcanist or Mystic", "for any class")
    if L.forWho and not L.forWho:find('any class', 1, true) then
        local mine = (VOCN[player:getVocation()] or ''):lower()
        if mine == '' or not L.forWho:find(mine, 1, true) then return false end
    end
    if L.level and L.level > player:getLevel() then return false end
    if L.who then
        local mine = (VOCN[player:getVocation()] or ''):lower()
        if mine == '' or not L.who:find(mine, 1, true) then return false end
    end
    return true
end

local function score(L, slot)
    if not L then return nil end
    -- AR4: a weapon's damage is its attack (20, the floor's reference, for a bow, wand or rod) times what it adds
    -- (2026-12-22, the spell session's level 22 Mystic took off its level 13 moonlight rod for a level 1 Masterwork
    -- Reedroot Rod, "left 24 over 21"): a weapon whose look shows no attack (a wand, rod or bow) hits harder the higher
    -- its level, as Tibia's ladder does, so its base is 20 plus the level it asks for
    if slot == InventorySlotLeft then
        return (L.atk or (20 + (L.level or 0))) * (1 + (L.pct or 0) / 100) + 0.2 * (L.def or 0)
    end
    if slot == InventorySlotRight then return (L.def or 0) + (L.arm or 0) end
    if slot == InventorySlotAmmo then return L.atk or 0 end
    return L.arm or 0
end

H.score = score -- (for the tester checks)

-- every few seconds out of a fight: look at one unknown item (bag or worn), then wear what is plainly better
function H.gearTick(player, log)
    if g_game.isAttacking() then return end
    local t = clock()
    if H.pendingLook and t - (H.pendingLook.__t or 0) > 3 then H.pendingLook = nil end
    if H.pendingLook or t - (H.lastGear or 0) < 2.5 then return end
    H.lastGear = t
    -- a quiver (or any bag) worn in the ammo slot or in a hand is kept open, so its arrows can be counted like a player
    -- sees them (triage 2026-12-07: the Ranger wears its quiver in the right hand)
    local quiver = H.wornQuiver(player)
    if quiver and quiver:isContainer() and t - (H.quiverTry or 0) > 10 then
        local open = false
        for _, c in pairs(g_game.getContainers()) do
            local ci = c.getContainerItem and c:getContainerItem()
            if ci and ci:getId() == quiver:getId() then open = true end
        end
        if not open then
            H.quiverTry = t
            g_game.open(quiver, nil)
            return
        end
    end
    -- what is worn
    local worn = {}
    for slot, _ in pairs(SLOTNAME) do
        local it = player:getInventoryItem(slot)
        if it then
            it.__key = keyOf(it)
            worn[slot] = it
            if not H.looks[it.__key] then
                it.__t = t; H.pendingLook = it; g_game.look(it); return
            end
        end
    end
    -- what is carried
    for _, c in pairs(g_game.getContainers()) do
        for _, it in ipairs(c:getItems()) do
            it.__key = keyOf(it)
            if not H.looks[it.__key] and not H.skipLook[it:getId()] and not it:isStackable() then
                it.__t = t; H.pendingLook = it; g_game.look(it); return
            end
        end
    end
    for _, c in pairs(g_game.getContainers()) do
        for _, it in ipairs(c:getItems()) do
            local L = H.looks[keyOf(it)]
            local rightItem = worn[InventorySlotRight]
            local shieldOn = rightItem and (H.looks[keyOf(rightItem)] or {}).def and not rightItem:isContainer()
            if L and L.slot and SLOTNAME[L.slot] and (L.atk or L.arm or L.def or L.weapon) and H.canWear(player, L)
                and not (L.twoHanded and L.slot == InventorySlotLeft and shieldOn) then
                local cur = worn[L.slot]
                local mine = score(L, L.slot)
                local theirs = cur and score(H.looks[keyOf(cur)], L.slot) or -1
                if mine and theirs and mine > theirs + 0.5 then
                    g_game.move(it, { x = 65535, y = L.slot, z = 0 }, it:getCount())
                    local msg = string.format('equip: put on %s (%s %.0f over %.0f)', L.name or keyOf(it), SLOTNAME[L.slot], mine, theirs)
                    log(msg); H.note(msg)
                    H.looks[keyOf(it)] = nil -- look again once worn
                    if cur then H.looks[keyOf(cur)] = nil end
                    return
                end
            end
        end
    end
    -- carrying too much: drop what is worth least for its weight, as a player does (surplus food first, then loot no
    -- shop has offered money for); never coins, potions, ammunition, quest things or what it could wear
    if player:getFreeCapacity() < 30 then
        local worst, wv
        local food = 0
        for _, c in pairs(g_game.getContainers()) do
            for _, it in ipairs(c:getItems()) do
                local id = it:getId()
                if H.FOOD[id] then
                    food = food + it:getCount()
                    if food > 12 then worst, wv = it, -1 end
                elseif not H.KEEP[id] and not worst then
                    local L = H.looks[keyOf(it)]
                    local ok, md = pcall(function() return it:getMarketData() end)
                    local name = ((ok and md and md.name ~= '' and md.name) or (L and L.name) or ''):lower()
                    local price = H.prices[name]
                    if price ~= nil and price <= 2 and not (L and (L.atk or L.arm)) then worst, wv = it, price end
                end
            end
        end
        if worst then
            g_game.move(worst, player:getPosition(), worst:getCount())
            local msg = string.format('dropped item %d x%d (too heavy to carry, worth little)', worst:getId(), worst:getCount())
            log(msg); H.note(msg)
            return
        end
    end
    -- a ranger keeps its arrows where the bow takes them from: inside the quiver it wears, or else in the ammo slot
    -- (moving them onto a torch there swaps the torch into the bag). (triage 2026-12-07: a quiver in the right hand
    -- and a torch in the ammo slot left 9 arrows in the backpack all night, so the bow never shot)
    if VOCN[player:getVocation()] == 'Ranger' and t - (H.arrowTry or 0) > 5 and t >= (H.arrowRest or 0) then
        local q = H.wornQuiver(player)
        local ammo = player:getInventoryItem(InventorySlotAmmo)
        local target
        if q and q:isContainer() then
            target = q
        elseif not ammo or not H.isArrow(ammo) then
            target = { x = 65535, y = InventorySlotAmmo, z = 0 }
        end
        if target then
            for _, c in pairs(g_game.getContainers()) do
                local ci = c.getContainerItem and c:getContainerItem()
                if not (q and ci and ci:getId() == q:getId()) then
                    for _, it in ipairs(c:getItems()) do
                        if H.isArrow(it) and H.fitsBow(player, it) then
                            H.arrowTry = t
                            local to = target.getPosition and target:getPosition() or target
                            g_game.move(it, to, it:getCount())
                            log('equip: arrows into the ' .. (q and 'quiver' or 'ammo slot')); H.note('arrows ready to shoot')
                            return
                        end
                    end
                end
            end
        end
    end
end
-- the quiver a player wears: in the ammo slot, or (as Spirebound's rangers do) in a hand
function H.wornQuiver(player)
    for _, slot in ipairs({ InventorySlotAmmo, InventorySlotRight, InventorySlotLeft }) do
        local it = player:getInventoryItem(slot)
        if it and it:isContainer() then
            local L = H.looks[keyOf(it)]
            if slot == InventorySlotAmmo or (L and (L.name or ''):find('quiver')) or it:getId() == 35562 or it:getId() == 35848 then
                return it
            end
        end
    end
end
H.ARROW_REST = 300
function H.arrowRefusal(text, since)
    return since ~= nil and since >= 0 and since < 2
        and (text == 'You cannot dress this object there.' or text == 'You cannot put more objects in this container.')
end
-- bolts are for a crossbow and arrows for a bow: looted bolts (a bandit crossbowman drops them) stay in the bag
function H.fitsBow(player, it)
    local id = it:getId()
    local L = H.looks[keyOf(it)]
    local bolt = id == 3446 or ((L and L.name or ''):find('bolt') ~= nil)
    local crossbow = false
    for _, slot in ipairs({ InventorySlotLeft, InventorySlotRight }) do
        local w = player:getInventoryItem(slot)
        local WL = w and H.looks[keyOf(w)]
        if w and (w:getId() == 3349 or ((WL and WL.name or ''):find('crossbow') ~= nil)) then crossbow = true end
    end
    return bolt == crossbow
end
function H.isArrow(it)
    local id = it:getId()
    local L = H.looks[keyOf(it)]
    return it:isStackable() and (id == 3447 or id == 3446 or id == 3448 or id == 3449 or ((L and L.name or ''):find('arrow') ~= nil)
        or ((L and L.name or ''):find('bolt') ~= nil))
end
H.skipLook = {}
H.FOOD = { [3577] = true, [3578] = true, [3582] = true, [3585] = true, [3586] = true, [3587] = true, [3588] = true,
    [3589] = true, [3590] = true, [3591] = true, [3592] = true, [3593] = true, [3595] = true, [3600] = true, [3601] = true,
    [3606] = true, [3607] = true, [3725] = true }
H.KEEP = { [3031] = true, [3035] = true, [3043] = true, [266] = true, [268] = true, [236] = true, [237] = true, [238] = true,
    [239] = true, [3447] = true, [3446] = true, [3448] = true, [3277] = true, [3003] = true, [3457] = true, [3483] = true }

-- ------------------------------------------------------------------------------------------------ prices (trade window)
local PRICES = '/nightrun_prices.json'
function H.loadPrices()
    if g_resources.fileExists(PRICES) then
        local ok, p = pcall(json.decode, g_resources.readFileContents(PRICES))
        if ok and type(p) == 'table' then H.prices = p end
    end
end

-- tradeList rows: { item, name, weight, buy price, sell price }
function H.learnPrices(list)
    local changed = false
    for _, it in pairs(list or {}) do
        local name, sell = it[2] and it[2]:lower(), it[5] or 0
        if name and sell > 0 and (H.prices[name] or 0) < sell then
            H.prices[name] = sell
            changed = true
        end
    end
    if changed then pcall(function() g_resources.writeFileContents(PRICES, json.encode(H.prices)) end) end
end

-- carried loot by what a shop would pay for it (the head reads this to decide on a town trip)
function H.lootValue()
    local v = 0
    for _, c in pairs(g_game.getContainers()) do
        for _, it in ipairs(c:getItems()) do
            local L = H.looks[keyOf(it)]
            local ok, md = pcall(function() return it:getMarketData() end)
            local name = (ok and md and md.name ~= '' and md.name) or (L and L.name)
            if name then v = v + (H.prices[name:lower()] or 0) * math.max(1, it:getCount()) end
        end
    end
    return v
end

-- the spell report: every spell and skill it owns, how often it was weighed up, cast and refused
function H.report()
    local rows = {}
    for words, u in pairs(H.use) do
        rows[#rows + 1] = { words = words, u = u }
    end
    table.sort(rows, function(a, b) return a.words < b.words end)
    local out = {}
    for _, r in ipairs(rows) do
        out[#out + 1] = string.format('%s [%s]: considered %d, cast %d, refused %d', r.u.name or r.words, r.u.kind or '?',
            r.u.considered, r.u.used, r.u.refused)
    end
    return out
end

function H.spellTable()
    local t = {}
    for words, u in pairs(H.use) do
        t[words] = { name = u.name, kind = u.kind, considered = u.considered, used = u.used, refused = u.refused,
            mana = u.mana or 0, damage = u.damage or 0 }
    end
    t['(weapon)'] = { name = 'weapon or wand', kind = 'weapon', considered = 0, used = 0, refused = 0, mana = 0,
        damage = H.weaponDamage }
    return t
end
