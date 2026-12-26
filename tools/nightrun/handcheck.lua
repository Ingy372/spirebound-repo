-- The testers' hands checked with real lines from the night logs (night.py selftest runs this through WSL lua5.1).
-- Prints "FAIL ..." lines for what is wrong and "handcheck ok" when all holds.
InventorySlotHead, InventorySlotNecklace, InventorySlotBack, InventorySlotBody, InventorySlotRight, InventorySlotLeft,
    InventorySlotLeg, InventorySlotFeet, InventorySlotFinger, InventorySlotAmmo = 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
local t = 0
g_clock = { millis = function() return t * 1000 end }
dofile(arg[1])
local H, bad = NightHands, 0
local function check(ok, what) if not ok then bad = bad + 1; print('FAIL ' .. what) end end

-- 1. a potion refusal is the game's answer to the drink only (2026-12-22: looking at a weapon struck off potions)
local WEAPON_LOOK = "You see a Masterwork Reedroot Rod.\nIt can only be wielded properly by mystics of level 1 or higher.\nClassification: 1 Tier: 0.\nIt weighs 19.00 oz."
check(not H.potionRefusal(WEAPON_LOOK, false, 0.5), "a weapon's look text read as a refused potion")
check(not H.potionRefusal("It can only be wielded properly by arcanists and mystics.", false, 0.5), "a look line read as a refused potion")
check(not H.potionRefusal("Pilot Dusk Ranger: only rangers may drink this fluid, I heard", false, 0.5), "another's chat read as a refusal")
check(H.potionRefusal("Only Vanguards and Rangers of level 14 or above may drink this fluid.", true, 0.4), "the game's real refusal (said by the drinker) not read")
check(not H.potionRefusal("Only Vanguards and Rangers of level 14 or above may drink this fluid.", true, 5), "a refusal long after the drink still counted")
check(H.potionRefusal("Sorry, not possible.", false, 0.3), "Sorry, not possible right after the drink not read")
check(H.potionStillRefused(100, 300) and not H.potionStillRefused(100, 100 + H.REFUSAL_RETRY + 1), "a struck-off potion is never tried again")

-- 2. a spell refusal is never read from a look or from someone's speech
H.lastCast = { words = 'exevo test', t = 0 }
check(H.onText("You see a scroll. Its ink has become pale.") ~= 'unlearned', "a look text read as a refused spell")
H.lastCast = { words = 'exevo test', t = 0 }
check(H.onText("Weaponsmith Garrick: your blade has become sharper") ~= 'unlearned', "an NPC's line read as a refused spell")
H.lastCast = { words = 'exevo test', t = 0 }
check(H.onText("You need to learn this spell first.") == 'unlearned', "the game's real spell refusal not read")

-- 3. a weapon is scored by what it does at its level (2026-12-22: a level 22 Mystic took a level 1 Masterwork rod)
local function looked(key, text)
    H.pendingLook = { __key = key, getClothSlot = function() return 0 end }
    H.readLook(text)
    return H.looks[key]
end
local moon = looked('m', "You see an Average moonlight rod.\nIt can only be wielded properly by mystics of level 13 or higher.\nClassification: 1 Tier: 0.\nIt weighs 21.00 oz.")
local reed = looked('r', WEAPON_LOOK .. "\nSpirebound weapon for a Mystic, Floor 1, Masterwork quality (+10%). Tier 0/5, familiarity 0/10 with Pilot Measure Mystic: +21% damage (0% to the next).")
check(H.score(moon, InventorySlotLeft) > H.score(reed, InventorySlotLeft) + 0.5, "a level 1 Masterwork rod beats a level 13 rod")

-- 4. a style ability or Lost Art is in the fight kit only when the spell list says the character owns it
-- (2026-12-22: the testers tried to cast Hearthbreaker and Ember Crown, which come from Mastery, not levels)
check(H.ownsSpecialPure('Heavy Strike', false, nil), "an ordinary spell kept out of the kit")
check(not H.ownsSpecialPure('Hearthbreaker', true, nil), "a style ability used before the server has spoken")
check(not H.ownsSpecialPure('Hearthbreaker', true, { told = false, held = {} }), "a style ability used before the server has spoken (list open)")
check(not H.ownsSpecialPure('Hearthbreaker', true, { told = true, held = { Hearthbreaker = { kind = 'Style ability' } } }), "a style ability not earned put in the kit")
check(H.ownsSpecialPure('Hearthbreaker', true, { told = true, held = { ['Shieldwall Vow'] = {} } }), "an earned style ability kept out of the kit")

-- 5. a heal said with a name counts as that spell cast (2026-12-22: Mend Other was cast and listed "never cast")
H.use = H.use or {}
H.use['mend other'] = { considered = 0, used = 0 }
H.considered({ words = 'mend other "Pilot Dusk Vanguard"', key = 'mend other' })
H.cast({ words = 'mend other "Pilot Dusk Vanguard"', key = 'mend other' })
check(H.use['mend other'].used == 1 and H.use['mend other'].considered == 1, "a heal said with a name not counted as cast")

-- 6. a refused arrow move rests the arrow rule; anything else, or a late line, does not
check(H.arrowRefusal("You cannot dress this object there.", 0.2), "a refused arrow move not read")
check(H.arrowRefusal("You cannot put more objects in this container.", 0.4), "a full quiver not read")
check(not H.arrowRefusal("You cannot dress this object there.", 5), "a late refusal read as the arrow move's")
check(not H.arrowRefusal("You cannot dress this object there.", nil), "a refusal with no arrow move read")

-- 7. (Jay, 2026-12-26) fighters: heal spells below 90%, health potions below 65%; casters: heal spells below 99%, mana
-- potions below 70% (their health potion stays the last resort, below 50%)
local WANT = { Vanguard = { 0.90, 65 }, Ranger = { 0.90, 65 }, Arcanist = { 0.99, 50, 0.70 }, Mystic = { 0.99, 50, 0.70 } }
for _, v in ipairs({ 'Vanguard', 'Ranger', 'Arcanist', 'Mystic' }) do
    local id
    for k, name in pairs(H.VOCN) do if name == v then id = k end end
    local w = WANT[v]
    check(id and H.healAt(id) == w[1] and H.potionAt(id) == w[2] and H.manaAt(id) == w[3], v .. ": Jay's heal, potion and mana marks")
end

-- 8. (Jay, 2026-12-22) the rotation: a spell's role by class and level, and damage lines given to the last spell
dofile((arg[1]:gsub('hands%.lua$', 'rotation.lua')))
local vid
for k, name in pairs(H.VOCN) do if name == 'Vanguard' then vid = k end end
check(H.role('heavy strike', vid, 20) == 'everyday', 'Heavy Strike is the Vanguard\'s everyday spell at 20')
check(H.role('crescent cut', vid, 15) == 'area' and H.role('crescent cut', vid, 10) == '-', 'Crescent Cut is an area spell from 15, not at 10')
H.use['heavy strike'] = H.use['heavy strike'] or { considered = 0, used = 0, refused = 0 }
H.cast({ words = 'heavy strike', mana = 20 })
H.damageLine('A Field Rat loses 31 hitpoints due to your  attack.')   -- the game's own line, two spaces
check(H.use['heavy strike'].damage == 31 and H.use['heavy strike'].mana == 20, 'damage and mana counted by spell')

print(bad == 0 and 'handcheck ok' or ('handcheck: ' .. bad .. ' failed'))
