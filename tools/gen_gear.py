#!/usr/bin/env python3
"""Gear and weapon progression data (docs/superpowers/specs/2026-11-23-gear-progression-design.md).

One table for every Spirebound weapon, armour piece, shop starter piece, tier token (Hearth Shards) and style tree,
plus the numbers behind them. tools/balance.py --check enforces the ceiling rule, the shop rule and the pacing.

Weapon power is a damage multiplier on everything the holder deals (melee, arrows, spells):
    power = (1 + base + tier * TIER_STEP + awakening) * (1 + FAM_BONUS * familiarity)
Familiarity (0-10) and style (3 stages x 10 levels) are counted in raw monster experience (before stages and bonuses).

Run: python tools/gen_gear.py   (writes server/data-spirebound/lib/spirebound/gear_data.lua and data/item_renames.json)
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ARCANIST, MYSTIC, RANGER, VANGUARD = 1, 2, 3, 4

MAX_TIER = 5
FAM_BONUS = 0.015              # +1.5% damage per familiarity level (spec 4.3)
FAM_HOURS_PER_LEVEL = 0.35     # model hours of hunting at the weapon's floor per familiarity level (10 = 3.5 h)
F2_SHARE = 0.925               # a new weapon is 92.5% of a maxed weapon from the floor below (spec: 90-95%)

# per floor: the main weapon's base bonus, the bonus per tier, the awakening bonus (floor 1 is set; the rest follow
# the ceiling rule from the floor below)
FLOOR1 = dict(base=0.10, step=0.04, awaken=0.10)
STEP_GROWTH, AWAKEN_GROWTH = 1.5, 1.5
SHOP_BONUS = 0.08              # shop starter weapon (spec 4.9): better than NPC gear (0), below Floor 1 tier 2


def floor_numbers(n):
    """(base, step, awaken) for floor n's weapons."""
    base, step, awaken = FLOOR1["base"], FLOOR1["step"], FLOOR1["awaken"]
    for _ in range(1, n):
        top = (1 + base + MAX_TIER * step + awaken) * (1 + FAM_BONUS * 10)
        base = F2_SHARE * top - 1
        step, awaken = step * STEP_GROWTH, awaken * AWAKEN_GROWTH
    return base, step, awaken


def weapon_power(floor, tier, fam, awakened):
    base, step, awaken = floor_numbers(floor)
    return (1 + base + tier * step + (awaken if awakened else 0)) * (1 + FAM_BONUS * fam)


def shop_power():
    return 1 + SHOP_BONUS


# WA6 Ascension (spec 2026-11-27-weapon-review.md 5.2; Jay, Q112: "for now im leaning b"): an awakened weapon carried
# to the next floor's boss at familiarity 10 becomes as strong as a Fine weapon two floors above its own (a Floor 1
# weapon ascended at the Floor 2 boss is a Fine Floor 3 weapon in strength: one step below the best quality there),
# plus its own perk: the holder's hits come about 5% sooner (the engine sets attack speed by vocation, so it counts as
# the same damage per second). balance.py checks it stays below a Masterwork weapon of that floor.
ASCEND_SPEED = 0.045           # (Claude's call, Jay can veto)
ASCEND_SHARE = 0.10            # the holder dealt at least 10% of the boss's damage (spec 5.2 rule 4, Claude's call)
ASCEND_REST_FAM = 2            # laying an ascended weapon to rest: the weapon in hand gains 2 familiarity levels (Q106)
ASCEND_FLOORS = (1,)           # weapons of these floors can ascend (one floor up); more when their floors are real


def ascended_power(floor, tier, fam, awakened=True):
    """An ascended weapon of `floor`: a Fine weapon of floor + 2 in the same state, with the faster hits."""
    return weapon_power(floor + 2, tier, fam, awakened) * QUALITY["fine"] * (1 + ASCEND_SPEED)


# ---------------------------------------------------------------- weapons and armour
# (id, name, floor, vocation, family, source, base item id, awakened name)
# source: main = the floor's quest weapon (pick a family), drop = a rare alternative from the floor's harder monsters
WEAPONS = [
    ("f1_vanguard_sword", "Hearthguard Sword", 1, VANGUARD, "sword", "main", 25930, "Stairlord's Edge"),
    ("f1_vanguard_axe", "Hearthguard Axe", 1, VANGUARD, "axe", "main", 25935, "Stairlord's Cleaver"),
    ("f1_vanguard_club", "Hearthguard Mace", 1, VANGUARD, "club", "main", 25940, "Stairlord's Maul"),
    ("f1_ranger_bow", "Trailwarden Bow", 1, RANGER, "bow", "main", 8026, "Stair-Iron Longbow"),
    ("f1_ranger_crossbow", "Trailwarden Crossbow", 1, RANGER, "crossbow", "main", 8023, "Stair-Iron Crossbow"),
    # QA17 (Jay, 2026-11-27, Q88: "yes rangers should have spears they can use"): a spear that is never thrown away,
    # so it can carry tiers. Built on the hunting spear, which tools/build_server.py makes unbreakable and level 1.
    ("f1_ranger_spear", "Trailwarden Spear", 1, RANGER, "spear", "main", 17110, "Stair-Iron Spear"),
    ("f1_arcanist_wand", "Wand of Hearth Sparks", 1, ARCANIST, "wand", "main", 16115, "Wand of the Long Stair"),
    ("f1_mystic_rod", "Reedroot Rod", 1, MYSTIC, "rod", "main", 28716, "Rod of the Long Stair"),
    ("f1_vanguard_drop", "Briarguard Sabre", 1, VANGUARD, "sword", "drop", 3308, "Briarguard Sabre, Awakened"),
    ("f1_ranger_drop", "Copsewood Bow", 1, RANGER, "bow", "drop", 9378, "Copsewood Bow, Awakened"),
    ("f1_arcanist_drop", "Wand of Ember Script", 1, ARCANIST, "wand", "drop", 21348, "Wand of Ember Script, Awakened"),
    ("f1_mystic_drop", "Thornward Rod", 1, MYSTIC, "rod", "drop", 21350, "Thornward Rod, Awakened"),
    # Floor 2: two or three choices per class (spec 4.6)
    ("f2_vanguard_main", "Highland Edge", 2, VANGUARD, "sword", "main", 3345, "Aurochs-Crown Blade"),
    ("f2_vanguard_axe", "Hornbreaker Axe", 2, VANGUARD, "axe", "main", 26050, "Aurochs-Crown Axe"),
    ("f2_vanguard_drop", "Mesa Warhammer", 2, VANGUARD, "club", "drop", 3208, "Mesa Warhammer, Awakened"),
    ("f2_ranger_main", "Ridgecat Longbow", 2, RANGER, "bow", "main", 20082, "Crowned Longbow"),
    ("f2_ranger_cross", "Strider Arbalest", 2, RANGER, "crossbow", "main", 20085, "Crowned Arbalest"),
    ("f2_ranger_drop", "Mesa Recurve", 2, RANGER, "bow", "drop", 8030, "Mesa Recurve, Awakened"),
    ("f2_arcanist_main", "Wand of Dust Storms", 2, ARCANIST, "wand", "main", 12603, "Wand of the Crowned Herd"),
    ("f2_arcanist_drop", "Wand of Mesa Lightning", 2, ARCANIST, "wand", "drop", 16096, "Wand of Mesa Lightning, Awakened"),
    ("f2_mystic_main", "Highwind Rod", 2, MYSTIC, "rod", "main", 16118, "Rod of the Crowned Herd"),
    ("f2_mystic_drop", "Grazer-Bone Rod", 2, MYSTIC, "rod", "drop", 16117, "Grazer-Bone Rod, Awakened"),
]
# Melee weapons get an attack and defence of their own, written onto the item (lib/spirebound/gear.lua setState), so a
# class's sword, axe and mace hit alike and no shop sword out-damages the barracks' weapon (Floor 1 review B4-1,
# 2026-11-26; Claude's call, Jay can veto: QUESTIONS.md). floor: (attack at tier 0, defence); +1 attack per tier.
# Floors without an entry keep their base item's numbers.
MELEE_FAMILIES = ("sword", "axe", "club")
# Floor 2 (RV4, 2026-12-07; Claude's call, Jay can veto): attack 25 = a maxed Floor 1 weapon's (20 + 5 tiers), so the
# ceiling rule still holds in real hits: the power number above already puts a fresh Floor 2 weapon at about 92.5% of
# a maxed Floor 1 one, and equal attack keeps it there. Defence 19 keeps Floor 1's 3 : 4 to attack (18.75, rounded).
MELEE_STATS = {1: (20, 15), 2: (25, 19)}
MELEE_ATTACK_PER_TIER = 1
# The Ranger's spear (QA17) carries its own attack the same way: a plain spear's 25 (an arrow's too), +1 per tier.
SPEAR_STATS = {1: (25, 0)}
SHOP_MELEE_STATS = (18, 14)    # the shop's Climber's Sword: above the smith's longsword (17), below the barracks' weapon
# a rare drop starts like the main weapon, with a different small bonus (spec 4.5)
# The perks are built in lib/spirebound/gear.lua (perkHit, perkHealFactor): life_leech and mana_leech give back that
# share of each hit, crit is the chance of a hit doing CRIT_BONUS more, heal is extra healing done.
DROP_PERK = {VANGUARD: ("life_leech", 0.02), RANGER: ("crit", 0.03), ARCANIST: ("mana_leech", 0.02), MYSTIC: ("heal", 0.04)}
CRIT_BONUS = 0.5
# Adventure layer 4.2 (2026-11-27): a rare weapon gets its own picture so others can tell it apart (until Grok's icons
# arrive). Bow 9378 has the plain bow's numbers. The wand and rod pictures are stronger items (13-25 damage against
# the starter wand's and rod's 8-18), so their damage is scaled back to the quest weapon's: a rare weapon never
# out-damages the quest path (gear spec 2026-11-23). base item id -> damage multiplier.
# FB6 (2026-12-23): the four rare weapons and three keepsakes wear our own icons (Jay: "approve pl6-nine-more-icons"),
# and an item is drawn once in the client, so each stands on a spare Tibia item of its kind used nowhere else in our
# game: the sabre on 3308, the wand on 21348 and the rod on 21350 (weak fire and ice wands, 4-8 a shot, scaled UP to
# the starter wand's), the boots on 3556; the bow (9378), pendant (3014) and signet (3063) already stood alone.
# FB6, Floor 2 (Jay, 2026-12-23: "approve pl6-floor2-gear-17"): the fourteen class pieces stand on spares too. A spare
# keeps only its number and its picture: the server build writes the whole of the old item's entry onto it (SPARE_LIKE,
# data/item_spares.json: level, damage, mana, range, armour, weight, who may wield it), so no play number changes with
# an icon. That holds for the Floor 1 wand and rod as well: they are the old 13-25 wands again (3 mana a shot), scaled
# down to the starter wand's as before.
BASE_DAMAGE = {3074: (8, 18), 3066: (8, 18), 3075: (13, 25), 3070: (13, 25), 21348: (13, 25), 21350: (13, 25)}
# PL6 (Jay approved the pictures, 2026-12-24): things that are not gear and moved to an item of their own for their
# picture: the First Climb's and Highrest's papers (page, letter, log book), the Monument Rubbing, Agna's Flour Scoop
# (Tibia's spoon has a tool action) and Floor 1's six fish. new item -> the Tibia item it stood on and still plays as
# (the fish eat the same: tools/build_server.py copies the food line too; lib/spirebound/fishing.lua OWN cooks them).
OWN_ITEM_LIKE = {641: 2815, 637: 2818, 2837: 2821, 638: 2815, 4050: 3468,
                 3597: 3578, 3732: 7159, 3594: 3579, 3731: 3581, 6574: 7158, 7373: 3580,
                 7374: 3578, 7375: 7159, 7376: 3579, 7377: 3581, 6569: 7158, 3598: 3580, 8010: 3580}
OWN_FISH_NAMES = {3597: ("hearth minnow", "hearth minnows", "The commonest catch in Floor 1's waters. Cooks as fish."),
                  3732: ("river perch", "river perches", "Caught in Floor 1's waters. Cooks as green perch."),
                  3594: ("silver carp", "silver carp", "A heavy catch from Floor 1's waters. Cooks as salmon."),
                  3731: ("mudskipper", "mudskippers", "A rare catch from Floor 1's muddy shallows."),
                  6574: ("golden trout", "golden trout", "A rare catch from Floor 1's waters."),
                  7373: ("moonscale eel", "moonscale eels", "Caught in Floor 1's waters only at night."),
                  # Floor 2's seven (Jay, 2026-12-24: "approve pl6-batch19-floor2-fish-r2")
                  7374: ("highland trout", "highland trout", "The commonest catch in Floor 2's waters. Cooks as fish."),
                  7375: ("stone loach", "stone loaches", "Caught on the stony beds of Floor 2's waters. Cooks as green perch."),
                  7376: ("ridge char", "ridge char", "A heavy catch from Floor 2's cold streams. Cooks as salmon."),
                  7377: ("wind minnow", "wind minnows", "A quick catch from Floor 2's waters."),
                  6569: ("silverjaw", "silverjaws", "A rare hunter of Floor 2's waters."),
                  3598: ("dusk grayling", "dusk graylings", "Caught in Floor 2's waters only at night."),
                  8010: ("old hornback", "old hornbacks", "The legend of Floor 2's waters.")}
# PL6 (Jay, 2026-12-24: "approve pl6-floor1-class-gear", "approve pl6-climbers-set"): Floor 1's eight class weapons, four
# class armours and the Climber's shop set stand on items of their own for their pictures. new item -> the Tibia item
# each stood on and still plays as. Merged into SPARE_LIKE below.
F1_GEAR_LIKE = {25930: 3264, 25935: 3274, 25940: 3286, 8026: 3350, 8023: 3349, 17110: 3347, 16115: 3074, 28716: 3066,
                3397: 3359, 3398: 3372, 8040: 3361, 8039: 3361,
                25931: 3264, 16164: 3350, 27457: 3074, 25700: 3066, 3404: 3359, 9014: 3372, 7993: 3361, 8038: 3361}
SPARE_LIKE = {3345: 3271, 26050: 3274, 3208: 3286, 20082: 3350, 20085: 3349, 8030: 3350, 12603: 3073, 16096: 3073, 16118: 3067, 16117: 3067, 40533: 3357, 9383: 3362, 3563: 3378, 3566: 3378, 21348: 3075, 21350: 3070}
SPARE_LIKE.update(F1_GEAR_LIKE)
SCALE_TO = {3075: 3074, 3070: 3066, 21348: 3074, 21350: 3066}
# WA9 (2026-12-23, the lead picked the star-metal look): an ascended weapon wears its own icon, so each Floor 1 class
# weapon has a second spare item of its kind that it becomes at ascension (scripts/spirebound/ascension.lua, and
# old_copies.lua for one ascended before this). The spare plays exactly as the weapon's own item (SPARE_LIKE).
ASCENDED_ITEM = {"f1_vanguard_sword": 25915, "f1_vanguard_axe": 25920, "f1_vanguard_club": 25925, "f1_ranger_bow": 12733,
                 "f1_ranger_crossbow": 16163, "f1_ranger_spear": 21158, "f1_arcanist_wand": 12741, "f1_mystic_rod": 12732,
                 "f1_vanguard_drop": 25916, "f1_ranger_drop": 14246, "f1_arcanist_drop": 25760, "f1_mystic_drop": 27458}
def base_scale(base):
    if base not in SCALE_TO:
        return None
    lo, hi = BASE_DAMAGE[SCALE_TO[base]]
    lo2, hi2 = BASE_DAMAGE[base]
    return round((lo + hi) / (lo2 + hi2), 4)
# Floor 1 review B4-2 (2026-11-26): 3% from Ruin Sentinels (48 spawns) and Rams (42) made a "rare" weapon fall every
# 33 kills. Now 0.5%, from the two elites and the Ram only, and the looter's own class is twice as likely as each other.
DROP_FROM = {1: ["Bandit Captain", "Grey Alpha", "Stonehorn Ram"], 2: ["Herd Bull", "Stonehide Bull", "Mesa Wyrmling"]}
DROP_CHANCE = 0.005
DROP_OWN_CLASS_WEIGHT = 2      # each other class counts 1

# ---------------------------------------------------------------- weapon qualities (QA5)
# docs/superpowers/specs/2026-12-06-weapon-qualities-design.md (Jay approved, Q135). Every class weapon in WEAPONS carries
# one of four qualities, a single multiplier on its power number. Armour, shop gear and Tibia items have none.
QUALITIES = ("poor", "average", "fine", "masterwork")
QUALITY = {"poor": 0.95, "average": 1.00, "fine": 1.05, "masterwork": 1.10}
QUALITY_WORD = {"poor": "Poor", "average": "Average", "fine": "Fine", "masterwork": "Masterwork"}   # every quality shows its word (Jay, 2026-12-06)
# Where they drop (spec 5): Poor and Average from the ordinary monsters of every ground from level 6 up; Fine as well
# on the harder half (the cut-shard grounds, from level 12); Masterwork only from the dangerous monsters below.
QUALITY_FROM_LEVEL = 6
FINE_FROM_LEVEL = 12
OWN_CLASS_SHARE = 0.5          # half the drops are for the killer's class, the other half for one of the other three
POOR_SHARE = 0.6               # of the Poor-or-Average drops, this share is Poor (Claude's call)
PACE_HOURS = {"any": 2, "fine": 8, "masterwork": 40}   # hours of hunting per own-class drop (spec 5, Q135)
PACE_TOLERANCE = 0.2           # balance.py --check: within 20% of the target
# Masterwork sources: the six named elites (their ground's top level, for the over-level rule), the Gate Hound and the
# Axe-Lord (0 = any level). The hidden beasts (lib/spirebound/trophies.lua) and the Arbiter's one-of-a-kind monsters
# count too; they are found in the game, never named here (the wiki reads this file). Grey Alpha and Bandit Captain
# lead packs on solo grounds (450 s respawn), so they drop Fine like other harder-ground monsters (Claude's call).
MASTERWORK_ELITES = {"Old Bristleback": "boar_meadow", "Moonhowl": "wolf_copse", "Mossback Snapper": "reed_marsh",
                     "Blackthorn": "thornsnap_hollow", "Prism Shardling": "shard_fields", "Granite Warden": "old_quarry"}
MASTERWORK_BOSSES = ("Gate Hound", "Axe-Lord of the Stair")
OVERLEVEL = 10                 # an elite kill counts only up to 10 levels above its ground's top level (no safe farming)
DANGEROUS_PER_HOUR = 4         # the model: dangerous kills an hour of group or elite hunting at your level
PITY_TIMES = 2                 # the limit on bad luck: the unluckiest wait is at most twice the average (spec 5)
NAMED_MASTERWORK_SHARE = 0.2   # a rare named weapon is Fine, or one time in five Masterwork (spec 5, Q135 call 5)
REFINE_FROM_TIER = {"poor": 2, "average": 5}   # refine costs what that tier costs (spec 6); Masterwork is never made
SALVAGE = {"poor": ("rough", 1), "average": ("cut", 1), "fine": ("flawless", 1), "masterwork": ("flawless", 2)}

# (id, name, floor, vocation, source, base item id, armour bonus)
ARMOUR = [
    ("f1_vanguard_armour", "Hearthward Mail", 1, VANGUARD, "quest", 3397, 2),
    ("f1_ranger_armour", "Trailwarden Greaves", 1, RANGER, "quest", 3398, 2),
    ("f1_arcanist_armour", "Millward Mantle", 1, ARCANIST, "quest", 8040, 3),
    ("f1_mystic_armour", "Thornward Robe", 1, MYSTIC, "quest", 8039, 3),
    # Floor 2's bonuses put each piece level with the best found piece of its level, as Floor 1's are (2026-12-23: at
    # +2 they sat below what Highrest's shops sell at level 32, so the ladder check refused them and they were unlisted)
    ("f2_vanguard_armour", "Hornbreaker Plate", 2, VANGUARD, "quest", 40533, 3),     # 13, with the crown armor
    ("f2_ranger_armour", "Strider Leggings", 2, RANGER, "quest", 9383, 7),           # 9, one over elven legs
    ("f2_arcanist_armour", "Mesa-Weave Coat", 2, ARCANIST, "quest", 3563, 6),        # 11, with the lightning robe
    ("f2_mystic_armour", "Grazer-Hide Coat", 2, MYSTIC, "quest", 3566, 6),
]
TIER_ARMOR = {1: 1, 2: 2}     # armour points per tier

# shop starter set (spec 4.9): (vocation, weapon base, weapon name, armour base, armour name, armour bonus)
# Secret gear (adventure layer 4.1; Jay, 2026-11-27: "1-3 exclusive items total that can only be obtained through
# secrets per floor"). Claude's calls: ring, amulet or boots only (never a weapon or armour, so it never beats the quest
# weapon path), once per character; tradeable like other gear (Jay, Q100: "secret gear can be traded."). Bonuses stay at or under the hidden beasts'
# trophies (SECRET_CAPS), checked below. (id, name, floor, slot, placeholder item, bonus, text)
SECRET_GEAR = [
    ("millrace_boots", "Millrace Boots", 1, "feet", 3556, {"speed": 5}, "+5 movement speed"),
    ("shrinekeepers_pendant", "Shrinekeeper's Pendant", 1, "necklace", 3014, {"health": 0.03, "mana": 0.03}, "+3% maximum health and mana"),
    ("wardens_signet", "Warden's Signet", 1, "ring", 3063, {"skill": 1}, "+1 to your class's main skill"),
]
SECRET_CAPS = {"speed": 5, "health": 0.03, "mana": 0.03, "skill": 1}
for _g in SECRET_GEAR:
    assert _g[3] in ("feet", "necklace", "ring"), f"{_g[0]}: secret gear is a ring, an amulet or boots"
    for _k, _v in _g[5].items():
        assert _v <= SECRET_CAPS[_k], f"{_g[0]}: {_k} {_v} is over the cap {SECRET_CAPS[_k]}"
assert sum(1 for g in SECRET_GEAR if g[2] == 1) <= 3, "at most three secret gear pieces per floor (Jay: 1-3)"

SHOP = [
    (VANGUARD, 25931, "Climber's Sword", 3404, "Climber's Mail", 1),
    (RANGER, 16164, "Climber's Bow", 9014, "Climber's Greaves", 1),
    (ARCANIST, 27457, "Climber's Wand", 7993, "Climber's Mantle", 1),
    (MYSTIC, 25700, "Climber's Rod", 8038, "Climber's Robe", 1),
]

# ---------------------------------------------------------------- tier tokens (spec 4.4)
TOKENS = {
    1: dict(rough=(16124, "rough Hearth Shard", "rough Hearth Shards", "Dropped by every monster on Floor 1's hunting grounds."),
            cut=(16119, "cut Hearth Shard", "cut Hearth Shards", "Dropped on Floor 1's harder grounds: Wolf Copse, Reedmarsh, Thornsnap Hollow, Shard Fields, the Bandit Road, the Old Quarry, and their caves."),
            flawless=(16120, "flawless Hearth Shard", "flawless Hearth Shards", "Dropped by Floor 1's elites (Grey Alpha, Bandit Captain), in the Old Watchtower and on group grounds.")),
    2: dict(rough=(16122, "rough Highland Shard", "rough Highland Shards", "Dropped by every monster on Floor 2's hunting grounds."),
            cut=(16121, "cut Highland Shard", "cut Highland Shards", "Dropped on Floor 2's harder grounds and caves."),
            flawless=(16127, "flawless Highland Shard", "flawless Highland Shards", "Dropped by Floor 2's elites and on its group grounds.")),
}
# tier t needs 3 shards of this grade plus gold (spec 4.4); gold per floor = fee * floor
# Level needed to wield a piece at each tier (Jay, 2026-11-27, Q86: "yes" to "tier 3: level 20, tier 5: level 30").
# Tiers 1-2 (the field temper's tiers) need nothing. Floor 2 is the same steps shifted by its band (Claude's call).
TIER_LEVEL = {1: {3: 20, 4: 25, 5: 30}, 2: {3: 46, 4: 51, 5: 56}}
TIER_COST = {1: ("rough", 500), 2: ("rough", 1000), 3: ("cut", 2000), 4: ("cut", 3500), 5: ("flawless", 6000)}
SHARDS_PER_TIER = 3
# Floor Beacons (DESIGN 3.6, roadmap M1): the token that lights a town Beacon's fire bowl (server: lib/spirebound/beacons.lua)
BEACON_EMBER = (9636, "Beacon Ember", "Beacon Embers",
                "Light a fire bowl of a town's Beacon with it: +5% experience and loot for everyone on that floor for an hour. "
                "Dropped by field bosses, hidden beasts, and sometimes elites and apex monsters.")
# Spire Chronicle (DESIGN 4, roadmap M3): the house trophy for finishing a season's Chronicle (lib/spirebound/chronicle.lua)
CHRONICLE_CUP = (5805, "Chronicle Cup", "Chronicle Cups",
                 "Awarded for finishing a season's Spire Chronicle. It looks best on a shelf in your house.")
RESPEC_ITEM = (28650, "Mastery Respec Scroll", "Mastery Respec Scrolls",
               "Use it to choose your style again: your Mastery points stay. Sold only in the shop; one use.")
CUT_FROM_LEVEL = 12            # Floor 1 grounds whose lowest level is 12 or more drop cut shards
FLAWLESS_MONSTERS = {1: ["Grey Alpha", "Bandit Captain", "Stonehorn Ram", "Old Bristleback", "Moonhowl", "Mossback Snapper",
                         "Blackthorn", "Prism Shardling", "Granite Warden"]}
NO_SHARDS = {"Pen Rat"}       # the Arrival Yard's tutorial rats
# review item 10: 42 Stonehorn Rams at the elite rate made flawless shards common; a monster listed here has its own chance
SHARD_RATE = {"Stonehorn Ram": {"flawless": 0.01}}
REFORGE_FEE = 1000             # change family at the Weaponsmith (per floor of the weapon); tier kept, familiarity 0
REISSUE_FEE = 2000             # a lost main weapon replaced by its quest giver (per floor), tier 0
RETUNE_FEE = 1500              # WA5: move tiers from one of your Floor n weapons to another (per floor), minus one tier


# ---------------------------------------------------------------- the Armoury (AR1)
# docs/superpowers/specs/2026-12-09-armoury-weapons-and-gear-for-every-taste-design.md (Jay approved approach B,
# 2026-12-11: "lets go with B. 1. yes. they can be stronger 2. yes"). Every weapon and armour piece a player can wear
# has a kind, a level to wield and a source, and takes quality and tiers (weapons familiarity too). The class weapons
# above (WEAPONS: quest and rare named) keep their entries; this table adds Tibia's own items (Tibia's names, Q85) and
# the nine pieces of our own (AR5: drawn by us, approved by Jay 2026-12-21, OWN_PIECES below).
# (item id, name, class, kind, hands, level to wield, rung, source)
#   rung: starter (shop, levels 1-8), common (hunting grounds 8-18), uncommon (harder grounds 18-26),
#         rare (elites, bosses, secrets 26-30)            source: shop, ground, elite, boss, secret
# Thrown weapons and ammunition are used up (stackable): they are on the ladder with a kind, level and source but take
# no tiers, quality or familiarity, like the used-up rings and amulets (Claude's call: a stack cannot carry one tier).
ARMOURY_WEAPONS = [
    # Vanguard swords (spec 4.5)
    (3273, "sabre", VANGUARD, "sword", 1, 1, "starter", "shop"),
    (3264, "sword", VANGUARD, "sword", 1, 4, "starter", "shop"),
    (3300, "katana", VANGUARD, "sword", 1, 8, "common", "ground"),   # (spec 4.5's third sword: its name holds a banned place name)
    (3285, "longsword", VANGUARD, "sword", 1, 11, "common", "shop"),
    (3297, "serpent sword", VANGUARD, "sword", 1, 14, "common", "ground"),
    (3307, "scimitar", VANGUARD, "sword", 1, 17, "common", "ground"),
    (7774, "jagged sword", VANGUARD, "sword", 1, 20, "uncommon", "ground"),
    (3271, "spike sword", VANGUARD, "sword", 1, 26, "rare", "elite"),
    (3280, "fire sword", VANGUARD, "sword", 1, 28, "rare", "boss"),
    (3301, "broadsword", VANGUARD, "sword", 2, 14, "common", "ground"),
    (3265, "two handed sword", VANGUARD, "sword", 2, 22, "uncommon", "ground"),
    # Vanguard axes
    (3268, "hand axe", VANGUARD, "axe", 1, 1, "starter", "shop"),
    (3274, "axe", VANGUARD, "axe", 1, 4, "starter", "shop"),
    (3276, "hatchet", VANGUARD, "axe", 1, 8, "common", "ground"),
    (3329, "daramian axe", VANGUARD, "axe", 1, 14, "common", "ground"),
    (7773, "steel axe", VANGUARD, "axe", 1, 20, "uncommon", "ground"),
    (3316, "orcish axe", VANGUARD, "axe", 1, 26, "rare", "elite"),
    (3317, "barbarian axe", VANGUARD, "axe", 1, 28, "rare", "boss"),
    (3266, "battle axe", VANGUARD, "axe", 2, 17, "common", "ground"),
    # Vanguard clubs
    (3270, "club", VANGUARD, "club", 1, 1, "starter", "shop"),
    (3336, "studded club", VANGUARD, "club", 1, 4, "starter", "shop"),
    (3337, "bone club", VANGUARD, "club", 1, 8, "common", "ground"),
    (3286, "mace", VANGUARD, "club", 1, 11, "common", "shop"),
    (3310, "iron hammer", VANGUARD, "club", 1, 17, "common", "ground"),
    (3327, "daramian mace", VANGUARD, "club", 1, 20, "uncommon", "ground"),
    (3282, "morning star", VANGUARD, "club", 1, 26, "rare", "elite"),
    (3311, "clerical mace", VANGUARD, "club", 1, 28, "rare", "boss"),
    (3305, "battle hammer", VANGUARD, "club", 2, 17, "common", "ground"),
    (7425, "taurus mace", VANGUARD, "club", 2, 22, "uncommon", "ground"),
    # Ranger bows and crossbows (two-handed, as in Tibia); two of each of our own for the upper rungs (AR5)
    (3350, "bow", RANGER, "bow", 2, 1, "starter", "shop"),
    (7438, "elvish bow", RANGER, "bow", 2, 13, "common", "ground"),
    (8029, "ashwood longbow", RANGER, "bow", 2, 20, "uncommon", "ground"),
    (8028, "hawkline recurve", RANGER, "bow", 2, 28, "rare", "elite"),
    (3349, "crossbow", RANGER, "crossbow", 2, 1, "starter", "shop"),
    (14247, "ironbrace crossbow", RANGER, "crossbow", 2, 20, "uncommon", "ground"),
    (5803, "galewind arbalest", RANGER, "crossbow", 2, 28, "rare", "elite"),
    # Ranger thrown weapons (used up: no tiers). The hunting spear is the Trailwarden Spear's own picture, so it is not
    # on the ordinary ladder (QA17).
    (3277, "spear", RANGER, "thrown", 1, 1, "starter", "shop"),
    (3298, "throwing knife", RANGER, "thrown", 1, 8, "common", "ground"),
    (3287, "throwing star", RANGER, "thrown", 1, 20, "uncommon", "ground"),
    (7378, "royal spear", RANGER, "thrown", 1, 26, "rare", "elite"),
    # Ranger ammunition (used up): the Ranger's second ladder (spec 4.4); sniper and elemental arrows from Floor 2
    (3447, "arrow", RANGER, "arrow", 0, 1, "starter", "shop"),
    (3448, "poison arrow", RANGER, "arrow", 0, 12, "common", "shop"),
    (3449, "burst arrow", RANGER, "arrow", 0, 20, "uncommon", "ground"),
    (3446, "bolt", RANGER, "bolt", 0, 1, "starter", "shop"),
    (7363, "piercing bolt", RANGER, "bolt", 0, 20, "uncommon", "ground"),
    # Arcanist wands: Tibia's ladder by level, each its own element (spec 4.4)
    (3074, "wand of vortex", ARCANIST, "wand", 1, 1, "starter", "shop"),
    (3075, "wand of dragonbreath", ARCANIST, "wand", 1, 13, "common", "ground"),
    (3072, "wand of decay", ARCANIST, "wand", 1, 20, "uncommon", "ground"),
    (8093, "wand of draconia", ARCANIST, "wand", 1, 24, "uncommon", "ground"),
    (3073, "wand of cosmic energy", ARCANIST, "wand", 1, 28, "rare", "elite"),
    # Mystic rods
    (3066, "snakebite rod", MYSTIC, "rod", 1, 1, "starter", "shop"),
    (3070, "moonlight rod", MYSTIC, "rod", 1, 13, "common", "ground"),
    (3069, "necrotic rod", MYSTIC, "rod", 1, 20, "uncommon", "ground"),
    (8083, "northwind rod", MYSTIC, "rod", 1, 24, "uncommon", "ground"),
    (3065, "terra rod", MYSTIC, "rod", 1, 28, "rare", "elite"),
]
# AR4: Floor 2 continues every ladder (spec 4.8: levels 30 to 60) from the same generator, around the Floor 2 quest
# weapons (level 35) and rare named weapons (level 45). Tibia's own pieces and names. Rungs on Floor 2: starter (sold in
# Highrest, 30-35), common (the open grounds, 36-43), uncommon (the harder grounds and the garrison, 44-52), rare
# (elites, roamers and the bosses, 54-60). Below the quest rung a piece continues Floor 1's found line (it is stronger
# than anything on Floor 1 and weaker than the Floor 2 quest weapon); from the harder grounds up it is a found rung
# above the Floor 2 quest weapon, as on Floor 1 (Claude's calls, Jay can veto).
ARMOURY_WEAPONS_F2 = [
    (3295, "bright sword", VANGUARD, "sword", 1, 30, "starter", "shop"),
    (7408, "wyvern fang", VANGUARD, "sword", 1, 38, "common", "ground"),
    (7385, "crimson sword", VANGUARD, "sword", 1, 46, "uncommon", "ground"),
    (7383, "relic sword", VANGUARD, "sword", 1, 54, "rare", "elite"),
    (7384, "mystic blade", VANGUARD, "sword", 1, 58, "rare", "boss"),
    (3281, "giant sword", VANGUARD, "sword", 2, 40, "common", "ground"),
    (7402, "dragon slayer", VANGUARD, "sword", 2, 52, "uncommon", "ground"),
    (3318, "knight axe", VANGUARD, "axe", 1, 30, "starter", "shop"),
    (3344, "beastslayer axe", VANGUARD, "axe", 1, 38, "common", "ground"),
    (7380, "headchopper", VANGUARD, "axe", 1, 46, "uncommon", "ground"),
    (7456, "noble axe", VANGUARD, "axe", 1, 54, "rare", "elite"),
    (3320, "fire axe", VANGUARD, "axe", 1, 58, "rare", "boss"),
    (3275, "double axe", VANGUARD, "axe", 2, 36, "common", "ground"),
    (3269, "halberd", VANGUARD, "axe", 2, 44, "uncommon", "ground"),
    (3302, "dragon lance", VANGUARD, "axe", 2, 56, "rare", "elite"),
    (3333, "crystal mace", VANGUARD, "club", 1, 30, "starter", "shop"),
    (3324, "skull staff", VANGUARD, "club", 1, 38, "common", "ground"),
    (7424, "lunar staff", VANGUARD, "club", 1, 46, "uncommon", "ground"),
    (7452, "spiked squelcher", VANGUARD, "club", 1, 54, "rare", "elite"),
    (3279, "war hammer", VANGUARD, "club", 2, 36, "common", "ground"),
    (3322, "dragon hammer", VANGUARD, "club", 2, 44, "uncommon", "ground"),
    (8027, "composite hornbow", RANGER, "bow", 2, 50, "uncommon", "ground"),
    (8021, "modified crossbow", RANGER, "crossbow", 2, 46, "uncommon", "ground"),
    (8022, "chain bolter", RANGER, "crossbow", 2, 58, "rare", "elite"),
    (7367, "enchanted spear", RANGER, "thrown", 1, 44, "uncommon", "ground"),
    (7365, "onyx arrow", RANGER, "arrow", 0, 35, "starter", "shop"),
    (7364, "sniper arrow", RANGER, "arrow", 0, 44, "uncommon", "ground"),
    (3450, "power bolt", RANGER, "bolt", 0, 40, "common", "shop"),
    (3071, "wand of inferno", ARCANIST, "wand", 1, 33, "starter", "shop"),
    (8092, "wand of starstorm", ARCANIST, "wand", 1, 40, "common", "ground"),
    (8094, "wand of voodoo", ARCANIST, "wand", 1, 50, "uncommon", "ground"),
    (3067, "hailstorm rod", MYSTIC, "rod", 1, 33, "starter", "shop"),
    (8084, "springsprout rod", MYSTIC, "rod", 1, 40, "common", "ground"),
    (8082, "underworld rod", MYSTIC, "rod", 1, 50, "uncommon", "ground"),
]
RUNG_BAND = {1: (8, 18), 2: (35, 44)}      # per floor: starter up to the first level, uncommon and rare from the second
CONSUMABLE_KINDS = ("thrown", "arrow", "bolt")
# Levels to wield of the class weapons above (every weapon has one, spec 4.1). The quest weapon is given at level 10
# (Captain Dorrow); a rare named weapon is an upper rung (Claude's call). Floor 2's follow its band (35-60).
CLASS_WEAPON_LEVEL = {(1, "main"): 10, (1, "drop"): 20, (2, "main"): 35, (2, "drop"): 45}
# Elemental melee weapons (spec 4.4): this share of the fitted attack is dealt as the element, the rest physical.
ELEMENTAL = {3297: ("earth", 0.3), 3280: ("fire", 0.3)}

# The strength of a piece (Claude's call, spec 4.2): one number per piece on one scale.
#  - Below the quest rung a melee weapon's strength is its attack, fitted to a line by level (Tibia's own order and
#    roughly its numbers: level 1 = 12, level 17-18 = 19). It adds no power, as today's shop steel does not.
#  - From the quest rung up every melee weapon carries the floor's attack (20; two-handed 25) and its rung is a power
#    bonus, the same multiplier the quest weapon carries (1 + bonus + tier step ...), so it counts for spells too.
#  - Bows, crossbows, wands and rods have no attack of their own on our scale: their rung is the power bonus. A wand's
#    or rod's own shots are scaled to the starter wand's damage (8-18), so Tibia's stronger wands don't double up.
LOW_ATTACK = (12, 19, 17)           # attack at level 1, at level 1 + span (and above), span in levels
REF_ATTACK = {1: 20, 2: 25}         # one-handed attack from the quest rung up, per floor (MELEE_STATS[n][0])
TWO_HANDED = 1.25                   # a two-handed weapon hits about a quarter harder (spec 4.4); per tier too
LOW_POWER_PER_LEVEL = 0.005         # a bow, crossbow, wand or rod below the quest rung: +0.5% per level to wield
FOUND_POWER = (0.17, 0.0075)        # a found rung above the quest weapon: power bonus at level 20, plus per level
FOUND_POWER_F2 = (0.585, 0.006, 44)  # Floor 2's found rungs: bonus at level 44, plus per level (5-15% over its quest weapon)
NAMED_POWER_LEVEL_F2 = 50
NAMED_POWER_LEVEL = 24              # a rare named weapon's power is the found rung of this level (and it keeps its perk)
KIND_SHAPE = {"sword": (0.0, 0.75), "axe": (0.03, 0.45), "club": (0.015, 0.6)}   # (extra power, defence per attack)
WAND_REF_DAMAGE = (8, 18)           # Floor 1's wand and rod reference: the starter wand's and rod's damage
WAND_REF_F2 = (37, 53)              # Floor 2's: its quest wand's and rod's picture (wand of cosmic energy, hailstorm rod)
TIBIA_WAND_DAMAGE = {3074: (8, 18), 3075: (13, 25), 3072: (23, 37), 8093: (23, 37), 3073: (37, 53),
                     3066: (8, 18), 3070: (13, 25), 3069: (23, 37), 8083: (23, 37), 3065: (37, 53),
                     3071: (56, 74), 8092: (56, 74), 8094: (56, 74), 3067: (56, 74), 8084: (56, 74), 8082: (56, 74)}
THROWN_ATTACK = {3277: 25, 3298: 26, 3287: 28, 7378: 29, 7367: 31}   # used up: below the Trailwarden Spear (25 + tiers, with power)
AMMO_ATTACK = {3447: 25, 3448: 25, 3449: 27, 3446: 30, 7363: 32, 7365: 29, 7364: 31, 3450: 34}

# Armour (spec 4.6): (item id, name, kind, weight, level, rung, source[, armour or defence of our own]). Weight: plate
# (Vanguard), scale (Ranger: scale and leather), cloth (Arcanist and Mystic), any. Tibia's armour values are kept
# except where the ladder would go down (the last field); pieces that are a class quest armour's picture keep theirs.
ARMOURY_ARMOUR = [
    # helmets
    (3355, "leather helmet", "helmet", "any", 1, "starter", "shop"),
    (3352, "chain helmet", "helmet", "plate", 4, "starter", "shop"),
    (3354, "brass helmet", "helmet", "plate", 8, "common", "ground"),
    (3375, "soldier helmet", "helmet", "plate", 12, "common", "ground"),
    (3353, "iron helmet", "helmet", "plate", 14, "common", "ground"),
    (3351, "steel helmet", "helmet", "plate", 18, "uncommon", "ground"),
    (3384, "dark helmet", "helmet", "plate", 22, "uncommon", "ground", 7),
    (3369, "warrior helmet", "helmet", "plate", 28, "rare", "elite"),
    (3376, "studded helmet", "helmet", "scale", 6, "starter", "shop"),
    (3367, "viking helmet", "helmet", "scale", 14, "common", "ground"),
    (3405, "ranger's hood", "helmet", "scale", 26, "rare", "elite", 5),
    (3573, "magician hat", "helmet", "cloth", 8, "common", "ground"),
    (3574, "mystic turban", "helmet", "cloth", 14, "common", "ground", 2),
    (6096, "starweave hat", "helmet", "cloth", 26, "rare", "elite", 3),
    # body
    (3358, "chain armor", "body", "plate", 4, "starter", "shop"),
    (3359, "brass armor", "body", "plate", 8, "starter", "shop"),
    (3357, "plate armor", "body", "plate", 18, "uncommon", "ground"),
    (3383, "dark armor", "body", "plate", 22, "uncommon", "ground", 11),
    (3380, "noble armor", "body", "plate", 28, "rare", "elite", 12),
    (3378, "studded armor", "body", "scale", 6, "starter", "shop"),
    (3377, "scale armor", "body", "scale", 14, "common", "ground"),
    (17829, "ranger's cloak", "body", "scale", 26, "rare", "elite", 10),
    (3361, "leather armor", "body", "cloth", 1, "starter", "shop"),
    (3565, "cape", "body", "cloth", 6, "starter", "shop", 5),
    (7991, "magician's robe", "body", "cloth", 12, "common", "ground"),
    (8042, "spirit cloak", "body", "cloth", 24, "rare", "elite"),
    # legs
    (3559, "leather legs", "legs", "any", 1, "starter", "shop"),
    (3558, "chain legs", "legs", "plate", 4, "starter", "shop"),
    (3372, "brass legs", "legs", "plate", 10, "common", "shop"),
    (3557, "plate legs", "legs", "plate", 18, "uncommon", "ground"),
    (3362, "studded legs", "legs", "scale", 6, "starter", "shop"),
    (3401, "elven legs", "legs", "scale", 26, "rare", "elite", 8),
    (5918, "silkweave skirt", "legs", "cloth", 18, "uncommon", "ground", 3),
    # boots
    (3552, "leather boots", "boots", "any", 1, "starter", "shop"),
    (7457, "fur boots", "boots", "any", 10, "common", "ground"),
    # off hand: shields (defence) and spellbooks
    (3412, "wooden shield", "shield", "plate", 1, "starter", "shop"),
    (3426, "studded shield", "shield", "plate", 4, "starter", "shop"),
    (3411, "brass shield", "shield", "plate", 8, "common", "shop"),
    (3410, "plate shield", "shield", "plate", 12, "common", "ground"),
    (3431, "viking shield", "shield", "plate", 14, "common", "ground"),
    (3413, "battle shield", "shield", "plate", 18, "uncommon", "ground"),
    (3425, "dwarven shield", "shield", "plate", 22, "uncommon", "ground"),
    (6131, "tortoise shield", "shield", "plate", 28, "rare", "elite", 28),
    (3059, "spellbook", "spellbook", "cloth", 1, "starter", "shop"),
    (21400, "ember-bound grimoire", "spellbook", "cloth", 26, "rare", "elite", 16),
]
# AR5: our own nine pieces (spec 4.5, 4.6). Each is a spare Tibia item of the same kind (a bow, a crossbow, a helmet,
# a body armour, legs, a spellbook: it shoots, is worn and blocks as that kind does) that stands nowhere in our game,
# drawn in the client with our own approved icon (art/output/<icon>/icon.png, Jay 2026-12-21: "the steer and the icons
# look good, approved"; tools/make_item_icons.py --game, tools/install_effects.py) and renamed on the server. Only
# their own classes may wear them (lib/spirebound/gear.lua SpireGear.canWield). (item id: icon, plural, article)
OWN_PIECES = {
    8029: ("item_ashwood_longbow", "ashwood longbows", "an"),
    8028: ("item_hawkline_recurve", "hawkline recurves", "a"),
    14247: ("item_ironbrace_crossbow", "ironbrace crossbows", "an"),
    5803: ("item_galewind_arbalest", "galewind arbalests", "a"),
    3405: ("item_rangers_hood", "ranger's hoods", "a"),
    17829: ("item_rangers_cloak", "ranger's cloaks", "a"),
    6096: ("item_starweave_hat", "starweave hats", "a"),
    5918: ("item_silkweave_skirt", "silkweave skirts", "a"),
    21400: ("item_ember_bound_grimoire", "ember-bound grimoires", "an"),
}
# Floor 2 (AR4): (item id, name, kind, weight, level, rung, source, armour or defence of our own). Every value is our own,
# so no ladder goes down from Floor 1's top (Tibia's numbers jump about on these pieces).
ARMOURY_ARMOUR_F2 = [
    (3391, "crusader helmet", "helmet", "plate", 32, "starter", "shop", 8),
    (3385, "crown helmet", "helmet", "plate", 40, "common", "ground", 9),
    (3392, "royal helmet", "helmet", "plate", 50, "uncommon", "ground", 10),
    (3210, "hat of the mad", "helmet", "cloth", 40, "common", "ground", 3),
    (3370, "knight armor", "body", "plate", 32, "starter", "shop", 12),
    (3381, "crown armor", "body", "plate", 46, "uncommon", "ground", 13),
    (3360, "golden armor", "body", "plate", 56, "rare", "elite", 14),
    (3399, "elven mail", "body", "scale", 38, "common", "ground", 10),
    (3567, "blue robe", "body", "cloth", 40, "common", "ground", 9),
    (825, "lightning robe", "body", "cloth", 50, "uncommon", "ground", 11),
    (3371, "knight legs", "legs", "plate", 32, "starter", "shop", 8),
    (3382, "crown legs", "legs", "plate", 46, "uncommon", "ground", 9),
    (645, "blue legs", "legs", "cloth", 40, "common", "ground", 4),
    (3554, "steel boots", "boots", "plate", 46, "uncommon", "ground", 3),
    (3419, "crown shield", "shield", "plate", 32, "starter", "shop", 29),
    (3415, "guardian shield", "shield", "plate", 40, "common", "ground", 31),
    (3416, "dragon shield", "shield", "plate", 48, "uncommon", "ground", 33),
    (8072, "spellbook of enlightenment", "spellbook", "cloth", 33, "starter", "shop", 18),
    (8073, "spellbook of warding", "spellbook", "cloth", 50, "uncommon", "ground", 22),
]
TIBIA_ARMOUR = {3355: 1, 3352: 2, 3354: 3, 3375: 5, 3353: 5, 3351: 6, 3384: 6, 3369: 8, 3376: 2, 3367: 4, 3573: 1, 3574: 1,
                3358: 6, 3359: 8, 3357: 10, 3383: 10, 3380: 11, 3378: 5, 3377: 9, 3361: 4, 3565: 1, 7991: 6, 8042: 8,
                3559: 1, 3558: 3, 3372: 5, 3557: 7, 3362: 2, 3401: 4, 3552: 1, 7457: 2,
                3412: 14, 3426: 15, 3411: 16, 3410: 17, 3431: 22, 3413: 23, 3425: 26, 6131: 26, 3059: 14}
DEFENCE_KINDS = ("shield", "spellbook")
WEIGHT_CLASSES = {"plate": (VANGUARD,), "scale": (RANGER,), "cloth": (ARCANIST, MYSTIC), "any": (VANGUARD, RANGER, ARCANIST, MYSTIC)}
SHIELD_TIER_DEFENCE = 1             # a tier on a shield or spellbook adds defence, as a tier on armour adds armour
# The class quest armour's place on its ladder (spec 4.6): (kind, weight) and the level it is earned at
CLASS_ARMOUR_SLOT = {"f1_vanguard_armour": ("body", "plate", 19), "f1_ranger_armour": ("legs", "scale", 19),
                     "f1_arcanist_armour": ("body", "cloth", 19), "f1_mystic_armour": ("body", "cloth", 19),
                     "f2_vanguard_armour": ("body", "plate", 52), "f2_ranger_armour": ("legs", "scale", 52),
                     "f2_arcanist_armour": ("body", "cloth", 52), "f2_mystic_armour": ("body", "cloth", 52)}
# The checks (spec 4.2, 6): the quest weapon at tier 5 clears its floor's boss with the raid the boss is tuned for;
# every found rung above it is 5-15% stronger at the same tier and quality; no kind ahead by more than a few percent.
BOSS_CHECK = {1: dict(boss="Axe-Lord of the Stair", raid=9, level=30, fam=5, minutes=5)}
FOUND_WINDOW = (1.05, 1.15)
KIND_SPREAD = 0.04                  # "a few percent"
ARMOURY_CHECK_FAM = 0               # the 5-15% window is measured with familiarity alike on both (none)


def low_attack(level):
    a0, a1, span = LOW_ATTACK
    return min(a1, round(a0 + (a1 - a0) * (level - 1) / span))


def found_power(level, floor=1):
    if floor == 2:
        return round(FOUND_POWER_F2[0] + FOUND_POWER_F2[1] * (level - FOUND_POWER_F2[2]), 4)
    return round(FOUND_POWER[0] + FOUND_POWER[1] * (level - 20), 4)


def _piece(row, floor=1):
    iid, name, voc, kind, hands, level, rung, source = row
    return dict(item=iid, name=name, vocation=voc, kind=kind, hands=hands, level=level, rung=rung, source=source, floor=floor,
                consumable=kind in CONSUMABLE_KINDS)


def armoury_weapon(row, floor=1):
    """One ordinary weapon's numbers: power bonus, attack and defence (melee), element, own-shot scale (wands, rods),
    and whether it takes tiers."""
    p = _piece(row, floor)
    iid, kind, level, rung, hands = p["item"], p["kind"], p["level"], p["rung"], p["hands"]
    above = rung in ("uncommon", "rare")
    if floor == 2 and kind not in CONSUMABLE_KINDS:
        # Floor 2 (AR4): below its quest rung a piece continues Floor 1's found line; from the harder grounds up it is
        # Floor 2's found rung; melee attack is Floor 1's below the quest weapon's level and Floor 2's from it
        pb = found_power(level, 2) if above else found_power(level, 1)
        if kind in MELEE_FAMILIES:
            extra, def_share = KIND_SHAPE[kind]
            one = REF_ATTACK[2] if level >= CLASS_WEAPON_LEVEL[(2, "main")] else REF_ATTACK[1]
            p.update(pbase=round(pb + extra, 4), defense=round(one * def_share), attack=round(one * (TWO_HANDED if hands == 2 else 1)),
                     tierAttack=TWO_HANDED if hands == 2 else 1)
        else:
            p["pbase"] = pb
            if kind in ("wand", "rod") and iid in TIBIA_WAND_DAMAGE:
                lo, hi = TIBIA_WAND_DAMAGE[iid]
                p["scale"] = round(sum(WAND_REF_F2) / (lo + hi), 4)
        return p
    if kind in CONSUMABLE_KINDS:
        p.update(pbase=0.0, attack=(THROWN_ATTACK if kind == "thrown" else AMMO_ATTACK).get(iid))
        return p
    if kind in MELEE_FAMILIES:
        extra, def_share = KIND_SHAPE[kind]
        one = REF_ATTACK[1] if above else low_attack(level)
        atk = round(one * (TWO_HANDED if hands == 2 else 1))
        p["pbase"] = round((found_power(level) if above else 0.0) + extra, 4)
        p["defense"] = round(one * def_share)
        el = ELEMENTAL.get(iid)
        if el:
            p["element"] = (el[0], round(atk * el[1]))
            atk -= p["element"][1]
        p["attack"] = atk
        p["tierAttack"] = TWO_HANDED if hands == 2 else 1
    else:
        p["pbase"] = found_power(level) if above else round(LOW_POWER_PER_LEVEL * (level - 1), 4)
        if kind in ("wand", "rod") and iid in TIBIA_WAND_DAMAGE:
            lo, hi = TIBIA_WAND_DAMAGE[iid]
            ref = sum(WAND_REF_DAMAGE)
            if lo + hi != ref:
                p["scale"] = round(ref / (lo + hi), 4)
    return p


def armoury_weapons():
    return [armoury_weapon(r) for r in ARMOURY_WEAPONS] + [armoury_weapon(r, 2) for r in ARMOURY_WEAPONS_F2]


def armoury_armour():
    out = []
    for fl, row in [(1, r) for r in ARMOURY_ARMOUR] + [(2, r) for r in ARMOURY_ARMOUR_F2]:
        iid, name, kind, weight, level, rung, source = row[:7]
        own = row[7] if len(row) > 7 else None
        base = TIBIA_ARMOUR.get(iid)
        out.append(dict(item=iid, name=name, kind=kind, weight=weight, classes=WEIGHT_CLASSES[weight], level=level, rung=rung,
                        source=source, floor=fl, stat="defense" if kind in DEFENCE_KINDS else "armor",
                        value=own if own is not None else base, tibia=base, refit=own is not None and own != base))
    return out


def class_weapon_level(floor, source):
    return CLASS_WEAPON_LEVEL[(floor, source)]


def named_power(floor):
    """A rare named weapon's power bonus: the found rung of NAMED_POWER_LEVEL (Floor 1); Floor 2 keeps the floor base
    until its own ladder is made (AR4)."""
    return found_power(NAMED_POWER_LEVEL) if floor == 1 else found_power(NAMED_POWER_LEVEL_F2, 2) if floor == 2 else floor_numbers(floor)[0]


def class_pieces():
    """The class weapons (quest and rare named) as Armoury pieces, for the checks."""
    out = []
    for wid, name, fl, voc, fam, src, base, _awake in WEAPONS:
        if fl not in (1, 2):
            continue
        p = dict(item=base, name=name, vocation=voc, kind=fam if fam != "spear" else "thrown", hands=1 if fam in MELEE_FAMILIES + ("wand", "rod", "spear") else 2,
                 level=class_weapon_level(fl, src), rung="quest" if src == "main" else "named", source=src, floor=fl, id=wid,
                 pbase=floor_numbers(fl)[0] if src == "main" else named_power(fl), consumable=False)
        if fam in MELEE_FAMILIES:
            p.update(attack=MELEE_STATS[fl][0], tierAttack=1)
        elif fam == "spear":
            p.update(attack=SPEAR_STATS[fl][0], tierAttack=1)
        out.append(p)
    return out


def piece_strength(p, tier, quality, fam=0):
    """Damage of a piece against a plain level-1 weapon (1.0): its power, times attack / 20 for melee weapons."""
    step = floor_numbers(p["floor"])[1]
    power = (1 + p["pbase"] + tier * step) * (1 + FAM_BONUS * fam) * QUALITY[quality]
    if p["kind"] in MELEE_FAMILIES and p.get("attack"):
        atk = p["attack"] + (p.get("element") or (None, 0))[1]
        power *= melee_attack(atk, tier * p.get("tierAttack", 1), quality) / REF_ATTACK[1]   # one scale for every floor
    return power


def boss_seconds(floor):
    """How long the boss's tuned raid takes with every member's quest weapon at tier 5, Average, familiarity as set
    (the hunting model's damage a second at that level, tools/balance.py dps)."""
    import re
    c = BOSS_CHECK[floor]
    b = _model()
    text = (ROOT / "tools/gen_monsters.py").read_text(encoding="utf-8")
    m = re.search(r'"%s": dict\(.*?hp=(\d+)' % re.escape(c["boss"]), text, re.S)
    hp = int(m.group(1))
    power = weapon_power(floor, MAX_TIER, c["fam"], False)
    return hp / (c["raid"] * b.dps(c["level"]) * power), hp, power


def armoury_problems(over=None):
    """AR1 checks; `over` replaces module numbers for this check only (balance.py's selftest breaks one on purpose)."""
    g = sys.modules[__name__]
    missing = object()
    saved = {k: getattr(g, k, missing) for k in (over or {})}
    try:
        for k, v in (over or {}).items():
            setattr(g, k, v)
        return _armoury_problems()
    finally:
        for k, v in saved.items():
            if v is missing:
                delattr(g, k)
            else:
                setattr(g, k, v)


def _armoury_problems():
    out = []
    weapons = armoury_weapons()
    pieces = [w for w in weapons if not w["consumable"]] + class_pieces()
    for w in weapons + armoury_armour():
        for k in ("kind", "level", "source", "rung"):
            if w.get(k) in (None, ""):
                out.append(f"armoury: {w['name']} has no {k}")
        if w["source"] not in ("shop", "ground", "elite", "boss", "secret"):
            out.append(f"armoury: {w['name']} has an unknown source {w['source']}")
        lo_, hi_ = RUNG_BAND[w["floor"]]
        if w["rung"] == "starter" and w["level"] > lo_ or w["rung"] in ("uncommon", "rare") and w["level"] < hi_:
            out.append(f"armoury: {w['name']} at level {w['level']} does not fit its rung ({w['rung']})")
    ids = [w["item"] for w in weapons + armoury_armour() if w["item"]]
    if len(ids) != len(set(ids)):
        out.append("armoury: an item is on the ladder twice")
    # 1. the quest weapon at tier 5 clears the boss
    for fl, c in BOSS_CHECK.items():
        secs, hp, power = boss_seconds(fl)
        if secs > c["minutes"] * 60:
            out.append(f"armoury: a raid of {c['raid']} at level {c['level']} with tier 5 quest weapons needs {secs:.0f} s for "
                       f"{c['boss']} ({hp} health), over {c['minutes']} minutes")
    # 2. found rungs above the quest weapon: 5-15% stronger at the same tier and quality (two-handed: against 1.25x)
    quests = {(p["floor"], p["vocation"], p["kind"]): p for p in pieces if p["rung"] == "quest"}
    lo, hi = FOUND_WINDOW
    for p in pieces:
        if p["rung"] not in ("uncommon", "rare", "named"):
            continue
        q = quests.get((p["floor"], p["vocation"], p["kind"])) or quests.get((p["floor"], p["vocation"], "sword"))
        if not q:
            continue
        two = p["kind"] in MELEE_FAMILIES and p["hands"] == 2
        for tier in range(MAX_TIER + 1):
            for qual in QUALITIES:
                hand = 1
                if two:   # a two-handed weapon's extra quarter is its hands, not its rung: measured apart (below)
                    hand = melee_attack(p["attack"], tier * p["tierAttack"], qual) / melee_attack(q["attack"], tier, qual)
                    if not TWO_HANDED - 0.06 <= hand <= TWO_HANDED + 0.06:
                        out.append(f"armoury: {p['name']} hits {hand:.2f}x a one-handed weapon at tier {tier}, {qual} (want about {TWO_HANDED})")
                r = piece_strength(p, tier, qual, ARMOURY_CHECK_FAM) / piece_strength(q, tier, qual, ARMOURY_CHECK_FAM) / hand
                if not lo - 1e-9 <= r <= hi + 1e-9:
                    out.append(f"armoury: {p['name']} is {r:.3f}x {q['name']} at tier {tier}, {qual} (want {lo}-{hi})")
                    break
            else:
                continue
            break
    # 3. no kind ahead by more than a few percent at the same class, level, hands, tier and quality
    groups = {}
    for p in pieces:
        if p["rung"] in ("quest", "named"):
            continue
        groups.setdefault((p["vocation"], p["level"], p["hands"]), []).append(p)
    for (voc, level, hands), ps in groups.items():
        if len({p["kind"] for p in ps}) < 2:
            continue
        for tier in range(MAX_TIER + 1):
            vals = {p["name"]: piece_strength(p, tier, "average") for p in ps}
            top, low = max(vals.values()), min(vals.values())
            if top / low > 1 + KIND_SPREAD + 1e-9:
                out.append(f"armoury: at level {level} tier {tier} one kind is {top / low - 1:.1%} ahead of another ({vals})")
                break
    # 4. each ladder rises: within a class, kind and hands, nothing at a higher level is weaker than a lower one
    ladders = {}
    for p in pieces:
        if p["rung"] in ("quest", "named"):
            continue      # the quest weapon is the free backbone at level 10, stronger than the shop steel just above it;
                          # a rare named weapon sits a few levels above its own (it is checked against the quest weapon)
        ladders.setdefault((p["vocation"], p["kind"], p["hands"]), []).append(p)
    for key, ps in ladders.items():
        best = None
        for level in sorted({p["level"] for p in ps}):
            here = [piece_strength(p, 0, "average") for p in ps if p["level"] == level]
            if best is not None and min(here) < best[0] - 1e-9:
                out.append(f"armoury: the {key[1]} ladder goes down at level {level} ({min(here):.3f} after {best[0]:.3f} at level {best[1]})")
            if best is None or max(here) > best[0]:
                best = (max(here), level)
    arm = armoury_armour() + [dict(name=a[1], kind=CLASS_ARMOUR_SLOT[a[0]][0], weight=CLASS_ARMOUR_SLOT[a[0]][1], level=CLASS_ARMOUR_SLOT[a[0]][2],
                                   value=TIBIA_ARMOUR[SPARE_LIKE.get(a[5], a[5])] + a[6], item=a[5]) for a in ARMOUR if a[0] in CLASS_ARMOUR_SLOT]
    for kind in {a["kind"] for a in arm}:
        for weight in {a["weight"] for a in arm}:
            ladder = sorted([a for a in arm if a["kind"] == kind and a["weight"] in (weight, "any") and a.get("value") is not None],
                            key=lambda a: a["level"])
            for a, b in zip(ladder, ladder[1:]):
                if b["value"] < a["value"]:
                    out.append(f"armoury: {weight} {kind} goes down: {b['name']} ({b['value']}, level {b['level']}) after {a['name']} ({a['value']}, level {a['level']})")
    for a in armoury_armour():
        if a["refit"] and any(a["item"] == r[5] for r in ARMOUR):
            out.append(f"armoury: {a['name']} is a class armour's picture; its armour must stay Tibia's")
    return out


def armoury_items():
    """What tools/build_server.py writes into items.xml for the ordinary pieces: attack, defence, element, armour, level."""
    out = {}
    for w in armoury_weapons():
        if not w["item"]:
            continue
        e = dict(level=w["level"])
        if w.get("attack") is not None and (w["kind"] in MELEE_FAMILIES or w["consumable"]):
            e["attack"] = w["attack"]
        if w.get("defense") is not None:
            e["defense"] = w["defense"]
        if w.get("element"):
            e["element"] = list(w["element"])
        out[str(w["item"])] = e
    for a in armoury_armour():
        if a["item"]:
            e = dict(level=a["level"])
            if a["refit"]:
                e[a["stat"]] = a["value"]
            out[str(a["item"])] = e
    loot = all_loot()        # AR2: the look text of a piece nobody has touched (kind, level, where it comes from)
    for p in ladder_pieces():
        if p["item"]:
            out[str(p["item"])]["description"] = description_text(p, loot)
    return out


# ---------------------------------------------------------------- AR2: the ladders in the world (Claude's calls, Jay can veto)
# Prices by rung (spec 4.3, 4.7: "shops buy low and sell only the bottom rungs"). One curve for every class and kind, so
# two pieces on the same rung cost the same (a level 1 club and a level 1 sabre: 35 gold), two-handed a quarter more
# like its hit. Tibia's own shop prices were by kind, not by rung (a 5-gold club beside a 35-gold sabre, a 500-gold
# starter wand beside a 35-gold starter sword). Shops pay back 30%; for the pieces no shop sells Trader Osric pays 30%
# of what the curve would charge (rare pieces Tibia already priced keep Tibia's price: tools/junk_prices.py).
WEAPON_PRICE = (35, 0.65)                # buy = 35 x level^0.65, rounded to 5: level 1 = 35, 4 = 85, 11 = 165
ARMOUR_PRICE = {"helmet": 15, "body": 30, "legs": 20, "boots": 5, "shield": 15, "spellbook": 30}
SELL_SHARE = 0.30
FOUND_SELL_SHARE = 0.20               # what Osric pays for a piece no shop sells: the market is where found gear goes
USED_UP_PRICE = {3447: (1, None), 3446: (2, None), 3448: (3, None), 3277: (10, 3), 7365: (6, None), 3450: (7, None)}   # per arrow, bolt, spear
# who sells which shop piece (by kind); arrows and spears also at the Quartermaster, cloth at the tailor
SELLERS = {
    "hearthgate_weaponsmith": ("sword", "axe", "club", "bow", "crossbow", "thrown", "wand", "rod"),
    "hearthgate_fletcher": ("arrow", "bolt", "thrown", "bow", "crossbow"),
    "hearthgate_quartermaster": ("arrow", "bolt", "thrown"),
    "hearthgate_runewright": ("wand", "rod", "spellbook", "jewellery"),
    "hearthgate_armorer": ("helmet", "body", "legs", "boots", "shield"),
    "hearthgate_tailor": ("cloth",),
}
SELLER_NAME = {"hearthgate_weaponsmith": "Weaponsmith Garrick", "hearthgate_fletcher": "Fletcher Tamsin",
               "hearthgate_quartermaster": "Quartermaster Bryn", "hearthgate_runewright": "Runewright Mael",
               "hearthgate_armorer": "Armorer Hesta", "hearthgate_tailor": "Tailor Quill"}

# Used-up rings and amulets (spec 4.6): Tibia's own pieces and prices, sold in town and dropped; never tiered.
# (item id, name, buy, sell)
JEWELLERY = [(3052, "life ring", 900, 50), (3098, "ring of healing", 2000, 100), (3091, "sword ring", 500, 100),
             (3092, "axe ring", 500, 100), (3093, "club ring", 500, 100), (3053, "time ring", 2000, 100),
             (3084, "protection amulet", 700, 100), (3056, "bronze amulet", 100, 50), (3054, "silver amulet", 100, 50),
             (3572, "scarf", 15, 5)]

# Loot by who lives where (spec 4.3). Floor 1's grounds from level 8 to 18 are all beasts, so the common rungs come
# from them: gear dragged off fallen climbers, carried by the bigger beasts of each ground (the boar and mole grounds
# for level 8 to 12, the wolves, snappers and thornsnaps for 13 to 17). Bandits carry blades and maces, ruin guards
# axes and heavy steel, the hexer and the shardlings wands and rods, archers ammunition. Every ground carries something
# for each class (spec 4.7). The rare rungs come from elites and the bosses. Our own pieces (AR5) by the same rule: the
# archers carry the ashwood longbow and the ironbrace crossbow, the hexer and the bandits the silkweave skirt, Deadeye
# Sorrel and the Paymaster the hawkline recurve and the galewind arbalest, the bandit elites the ranger's hood and cloak,
# the shard elites and the Page-Thief the starweave hat and the ember-bound grimoire.
# chance per kill in 1/100,000 by rung; ammunition drops a handful
LOOT_CHANCE = {"common": 500, "uncommon": 400, "rare": 2000, "boss": 8000}
AMMO_DROP = 8
# A hunting-ground monster's piece never adds more than this much NPC gold per kill on average (pieces Tibia already
# priced high, such as the wand of decay at 1,000, drop that much more rarely), so the gear never turns a ground into
# a money ground and the grounds keep their pay against each other (tools/balance.py reward checks).
VALUE_CAP = 0.25
LADDER_LOOT = {
    "Bristle Boar": ["katana", "hatchet", "bone club", "throwing knife", "brass helmet", "magician hat"],
    "Burrow Mole": ["bone club", "hatchet", "throwing knife", "soldier helmet", "plate shield", "magician's robe"],
    "Meadow Wolf": ["katana", "elvish bow", "wand of dragonbreath", "moonlight rod", "fur boots"],
    "Grey Alpha": ["serpent sword", "daramian axe", "broadsword", "viking helmet", "scale armor", "mystic turban"],
    "Reed Snapper": ["serpent sword", "viking shield", "iron helmet", "elvish bow", "wand of dragonbreath", "moonlight rod"],
    "Thornsnap": ["scimitar", "battle axe", "iron hammer", "battle hammer", "scale armor", "mystic turban", "elvish bow"],
    "Field Shardling": ["scimitar", "iron hammer", "wand of dragonbreath", "necrotic rod", "throwing star"],
    "Road Bandit": ["jagged sword", "steel axe", "daramian mace", "throwing star", "plate legs", "battle shield", "silkweave skirt"],
    "Bandit Captain": ["two handed sword", "taurus mace", "dark helmet", "dark armor", "dwarven shield", "wand of draconia", "necrotic rod"],
    "Bandit Crossbowman": ["piercing bolt", "burst arrow", "throwing star", "ironbrace crossbow", "ashwood longbow"],
    "Hedge Hexer": ["wand of decay", "necrotic rod", "wand of draconia", "northwind rod", "silkweave skirt"],
    "Ruin Sentinel": ["steel axe", "two handed sword", "taurus mace", "daramian mace", "dark helmet", "dark armor"],
    "Ruin Archer": ["burst arrow", "piercing bolt", "throwing star", "wand of decay", "northwind rod", "ashwood longbow", "ironbrace crossbow"],
    # elites: the rare rungs
    "Bandit Lieutenant": ["spike sword", "orcish axe", "morning star", "royal spear", "ranger's hood", "ranger's cloak"],
    "The Paymaster": ["spike sword", "royal spear", "warrior helmet", "galewind arbalest"],
    "Deadeye Sorrel": ["royal spear", "burst arrow", "piercing bolt", "hawkline recurve", "galewind arbalest", "ranger's hood"],
    "Ironpurse": ["spike sword", "morning star", "ranger's cloak"],
    "Granite Warden": ["orcish axe", "morning star", "warrior helmet"],
    "The Unfinished": ["orcish axe", "warrior helmet"],
    "Prism Shardling": ["wand of cosmic energy", "terra rod", "spirit cloak", "starweave hat"],
    "Glasswing": ["wand of cosmic energy", "terra rod", "spirit cloak", "ember-bound grimoire"],
    "The Page-Thief": ["spirit cloak", "wand of cosmic energy", "terra rod", "starweave hat", "ember-bound grimoire"],
    # the bosses: the elemental and heaviest rare pieces
    "Gate Hound": ["fire sword", "barbarian axe", "clerical mace"],
    "Axe-Lord of the Stair": ["fire sword", "barbarian axe", "clerical mace"],
}
# AR4: Floor 2's ladders by who lives where, the same way: the grazers, striders, cats and wasps the commons (gear
# off fallen climbers), the Hill Cutthroats, the Stonehide Bulls and the labyrinth's garrison the uncommons, the
# named elites and roamers the rare rungs, the Horn Brute and the Crowned Aurochs the heaviest.
LADDER_LOOT_F2 = {
    "Horned Grazer": ["wyvern fang", "beastslayer axe", "skull staff", "wand of starstorm", "springsprout rod", "elven mail"],
    "Dust Strider": ["wyvern fang", "double axe", "war hammer", "wand of starstorm", "springsprout rod", "hat of the mad"],
    "Ridge Cat": ["giant sword", "beastslayer axe", "war hammer", "crown helmet", "guardian shield", "elven mail"],
    "Blight Wasp": ["skull staff", "double axe", "blue robe", "blue legs", "hat of the mad", "wand of starstorm", "springsprout rod"],
    "Hill Cutthroat": ["crimson sword", "headchopper", "lunar staff", "composite hornbow", "modified crossbow", "enchanted spear",
                       "sniper arrow", "crown legs"],
    "Stonehide Bull": ["dragon slayer", "halberd", "dragon hammer", "crown armor", "royal helmet", "dragon shield", "steel boots"],
    "Herd Bull": ["halberd", "dragon hammer", "crown armor", "royal helmet"],
    "Mesa Wyrmling": ["wand of voodoo", "underworld rod", "lightning robe", "spellbook of warding"],
    "Hornguard": ["crimson sword", "headchopper", "lunar staff", "crown armor", "dragon shield", "steel boots"],
    "Hornguard Slinger": ["composite hornbow", "modified crossbow", "enchanted spear", "sniper arrow", "wand of voodoo", "underworld rod"],
    # elites and roamers: the rare rungs
    "Greymane": ["relic sword", "noble axe", "spiked squelcher", "golden armor"],
    "Scarback": ["dragon lance", "relic sword", "golden armor"],
    "The Hive Regent": ["chain bolter", "wand of voodoo", "underworld rod", "lightning robe"],
    "Old Bellwether": ["noble axe", "spiked squelcher", "chain bolter"],
    "Sunscale": ["chain bolter", "dragon lance", "lightning robe"],
    # the bosses
    "Horn Brute": ["mystic blade", "fire axe", "golden armor"],
    "Crowned Aurochs": ["mystic blade", "fire axe", "dragon lance", "chain bolter"],
}
LADDER_LOOT.update(LADDER_LOOT_F2)
BOSSES_AR2 = ("Gate Hound", "Axe-Lord of the Stair", "Horn Brute", "Crowned Aurochs")
# Floor 2's traders (Highrest), by the kinds each sells: the bottom rungs of Floor 2, priced on the same curve
SELLERS_F2 = {"smith": ("sword", "axe", "club"), "armourer": ("helmet", "body", "legs", "boots", "shield"),
              "runewright": ("wand", "rod", "spellbook"), "quartermaster": ("arrow", "bolt")}
# rings and amulets: (monster, item id, chance)
JEWELLERY_LOOT = {
    "Road Bandit": [(3091, 400), (3092, 400), (3093, 400)],
    "Bandit Captain": [(3052, 800), (3053, 400)],
    "Hedge Hexer": [(3084, 600), (3056, 1200), (3054, 1200)],
    "Ruin Sentinel": [(3098, 2000), (3084, 1500)],
    "Ruin Archer": [(3572, 1500), (3052, 1500)],
    "Bandit Lieutenant": [(3098, 3000), (3053, 2000)],
}


def _r5(x):
    return max(5, int(round(x / 5.0)) * 5)


def ladder_pieces():
    """Every Floor 1 ladder piece as one dict (weapons and armour), with its price and NPC buy-back."""
    out = []
    for w in armoury_weapons():
        out.append(dict(w, group="weapon"))
    for a in armoury_armour():
        out.append(dict(a, group="armour", hands=None, consumable=False))
    for p in out:
        p["buy"], p["sell"] = piece_price(p)
    return out


def piece_price(p):
    """(shop price or None, what an NPC pays): by rung, never by kind."""
    if p["consumable"]:
        if p["item"] in USED_UP_PRICE:
            return USED_UP_PRICE[p["item"]]
        return None, None                       # found ammunition and thrown weapons: kept or sold to players
    if p["group"] == "weapon":
        curve = WEAPON_PRICE[0] * p["level"] ** WEAPON_PRICE[1] * (TWO_HANDED if p["hands"] == 2 else 1)
    else:
        curve = ARMOUR_PRICE[p["kind"]] * p["level"] ** WEAPON_PRICE[1]
    buy = _r5(curve)
    sell = max(1, int(round(buy * (SELL_SHARE if p["source"] == "shop" else FOUND_SELL_SHARE))))
    return (buy if p["source"] == "shop" else None), sell


def _sells(npc, p):
    kinds = SELLERS[npc]
    if npc == "hearthgate_tailor":
        return p.get("group") == "armour" and p["weight"] in ("cloth", "any") and p["kind"] in ("body", "legs")
    if p.get("group") == "armour" and p["kind"] == "spellbook":
        return "spellbook" in kinds
    return p["kind"] in kinds


def shop_rows(npc):
    """What one Hearthgate trader sells from the ladder: (name, item id, buy, sell), cheapest rung first."""
    rows = []
    for p in sorted(ladder_pieces(), key=lambda p: (p["level"], p["name"])):
        if p["floor"] == 1 and p["source"] == "shop" and p["item"] and p["buy"] and _sells(npc, p):
            rows.append((p["name"], p["item"], p["buy"], p["sell"]))
    if "jewellery" in SELLERS[npc]:
        rows += [(n, i, b, s) for i, n, b, s in JEWELLERY]
    return rows


def shop_rows_f2(shop):
    """What one Highrest trader adds from Floor 2's ladder (tools/highrest_people.py shops()): (name, id, buy, sell)."""
    kinds = SELLERS_F2.get(shop, ())
    return [(p["name"], p["item"], p["buy"], p["sell"]) for p in sorted(ladder_pieces(), key=lambda p: (p["level"], p["name"]))
            if p["floor"] == 2 and p["source"] == "shop" and p["item"] and p["buy"] and p["kind"] in kinds]


def ladder_loot():
    """{monster: [(item id, chance, max count)]}: the ladder pieces Floor 1's monsters carry (merged into
    tools/gen_monsters.py's loot, so the economy model counts what Trader Osric pays for them)."""
    by_name = {p["name"]: p for p in ladder_pieces()}
    grounds = _grounds()
    out = {}
    for monster, names in LADDER_LOOT.items():
        rows = []
        for n in names:
            p = by_name[n]
            if not p["item"]:
                raise SystemExit(f"{n} has no picture yet and cannot drop")
            chance = LOOT_CHANCE["boss"] if monster in BOSSES_AR2 else LOOT_CHANCE[p["rung"] if p["rung"] in LOOT_CHANCE else "common"]
            worth = _npc_worth().get(p["item"], 0)
            if monster in grounds and worth:
                chance = min(chance, max(20, int(VALUE_CAP * 100000 / worth)))
            rows.append((p["item"], chance, AMMO_DROP if p["kind"] in ("arrow", "bolt") else 1))
        rows += [(i, c, 1) for i, c in JEWELLERY_LOOT.get(monster, [])]
        out[monster] = rows
    return out


def _npc_worth():
    """What Trader Osric pays per item (tools/junk_prices.py: Tibia's older prices win for pieces no shop sells)."""
    from junk_prices import JUNK
    return {i: v for _n, i, v in JUNK}


def merge_ladder_loot(monsters):
    """Called by tools/gen_monsters.py after tools/floor1_rewards.py's merge: adds the ladder rows (never twice)."""
    for name, rows in ladder_loot().items():
        if name not in monsters:
            continue                     # Floor 2's monsters are merged when tools/gen_monsters.py builds Floor 2
        loot = monsters[name].setdefault("loot", [])
        have = {i for i, _c, _m in loot}
        loot.extend(r for r in rows if r[0] not in have)
    return monsters


def npc_sell_rows():
    """(name, item id, NPC price) for every ladder piece and ring an NPC buys back: Trader Osric's list
    (tools/junk_prices.py adds them; a shop piece's buy-back always replaces an older price, so it stays below the
    shop's own price)."""
    rows = [(p["name"], p["item"], p["sell"], p["source"] == "shop") for p in ladder_pieces() if p["item"] and p["sell"]]
    rows += [(n, i, s, True) for i, n, _b, s in JEWELLERY]
    return rows


def dropped_ids():
    """Item ids some Floor 1 monster carries from the ladder lists (Osric lists only what drops somewhere)."""
    return {r[0] for rows in all_loot().values() for r in rows}


def all_loot():
    """Every Floor 1 ladder drop: the armour of tools/floor1_rewards.py and the rows above."""
    from floor1_rewards import ARMOUR_LOOT
    out = {m: list(rows) for m, rows in ARMOUR_LOOT.items()}
    for m, rows in ladder_loot().items():
        out.setdefault(m, []).extend(rows)
    return out


def _hidden():
    """Monsters players must find for themselves (the hidden beasts of lib/spirebound/trophies.lua and the wiki's
    hidden list): no look text or ladder page names them."""
    import re
    out = set(re.findall(r'boss = "([^"]+)"', (ROOT / "server/data-spirebound/lib/spirebound/trophies.lua").read_text(encoding="utf-8")))
    f = ROOT / "data/wiki_secrets.json"
    if f.exists():
        out |= set(json.loads(f.read_text(encoding="utf-8")).get("hide", {}).get("monsters", []))
    return out


def _plural(name):
    if name.endswith("Wolf"):
        return name[:-1] + "ves"
    return name[:-3] + "men" if name.endswith("man") else name + "s"


def _grounds():
    sys.path[:0] = [str(ROOT / "maps")]
    from floor1_plan import CAMPS
    out = {}
    for c in CAMPS:
        for m in {x[0] for x in c.get("mix", [])}:
            out.setdefault(m, []).append(c["title"])
    # AR4: Floor 2's grounds (maps/floor2_plan.py: groups and dens name their monsters)
    import floor2_plan as F2P
    names = {F2P.GRAZER, F2P.STRIDER, F2P.CAT, F2P.WASP, F2P.CUT, F2P.BULL, F2P.ELITE}
    for c in F2P.CAMPS:
        text = repr(c.get("groups", [])) + repr(c.get("den_groups", []))
        for m in sorted(n for n in names if n in text):
            out.setdefault(m, []).append(c["title"])
    return out


def _join(names):
    names = list(dict.fromkeys(names))
    if len(names) > 3:
        return ", ".join(names[:3]) + " and others"
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def where_text(p, loot=None, rare=()):
    """Where a piece comes from, in one line (its description and the wiki)."""
    if p["source"] == "shop" and p.get("floor", 1) == 2:
        return "Sold in Highrest"
    if p["source"] == "shop":
        sellers = [SELLER_NAME[n] for n in SELLERS if _sells(n, p)]
        return "Sold by " + _join(sellers) if sellers else "Sold in town"
    loot = loot if loot is not None else all_loot()
    who = [(max(r[1] for r in rows if r[0] == p["item"]), m) for m, rows in loot.items()
           if p["item"] and any(r[0] == p["item"] for r in rows)]
    hidden = _hidden()
    secret = any(m in hidden for _c, m in who)
    foe = any(m in rare and m not in hidden for _c, m in who)       # the wiki's own hidden list (AR3 ladder pages)
    who = [cm for cm in who if cm[1] not in hidden and cm[1] not in rare]
    if (secret or foe) and not who:
        return "Carried by " + ("a rare foe" if foe else "a hidden beast")
    if who:
        grounds = _grounds()
        def one(m):
            g = grounds.get(m)
            return f"{_plural(m)} ({', '.join(g[:2])})" if g else ("the " + m if m in BOSSES_AR2 else m)
        # the commonest carriers first: hunting-ground monsters by chance, then elites and bosses
        who.sort(key=lambda cm: (cm[1] not in grounds, -cm[0], cm[1]))
        return "Dropped by " + _join([one(m) for _c, m in who] + (["a rare foe"] if foe else []) + (["a hidden beast"] if secret else []))
    if p["source"] == "quest":
        return "A quest reward"
    return "Not found yet: its picture is still being drawn"


KIND_TEXT = {"sword": "Sword", "axe": "Axe", "club": "Club", "bow": "Bow", "crossbow": "Crossbow", "wand": "Wand", "rod": "Rod",
             "thrown": "Throwing weapon", "arrow": "Arrows", "bolt": "Bolts", "helmet": "Helmet", "body": "Body armour",
             "legs": "Legs", "boots": "Boots", "shield": "Shield", "spellbook": "Spellbook"}
CLASS_TEXT = {ARCANIST: "Arcanist", MYSTIC: "Mystic", RANGER: "Ranger", VANGUARD: "Vanguard"}


def description_text(p, loot=None, rare=()):
    """The look text of a piece nobody has touched yet: kind, level and where it comes from (spec 4.3)."""
    kind = KIND_TEXT[p["kind"]]
    if p["group"] == "weapon" and p["hands"] in (1, 2) and p["kind"] not in ("wand", "rod", "bow", "crossbow"):
        kind += " (two-handed)" if p["hands"] == 2 else " (one-handed)"
    if p["group"] == "weapon":
        cls = "an " + CLASS_TEXT[p["vocation"]] if p["vocation"] == ARCANIST else "a " + CLASS_TEXT[p["vocation"]]
    else:
        cls = "any class" if p["weight"] == "any" else " or ".join(CLASS_TEXT[c] for c in WEIGHT_CLASSES[p["weight"]])
        cls = ("an " if cls.startswith("A") else "a ") + cls if p["weight"] != "any" else cls
    text = f"{kind} for {cls}, level {p['level']}. {where_text(p, loot, rare)}."
    pct = round((p.get("pbase") or 0) * 100)
    if p["group"] == "weapon" and not p["consumable"] and pct > 0:
        text += f" It adds {pct}% to your damage."   # AR4: what a player (and a tester) compares by (Claude's call)
    return text


# AR3: each class's ladders as players see them (the "Next upgrade" window, the wiki): the ordinary pieces with where
# they come from, and the class's own pieces in their place (the quest weapon and armour, the rare named weapon).
QUEST_WHERE = {"main": "Captain Dorrow gives it at level 10 (free; tier it at Weaponsmith Garrick)",
               "drop": "A rare named weapon: Floor 1's elites carry it, each class's own most often"}
QUEST_WHERE_F2 = {"main": "Highrest's quest weapon, from level 35 (tier it at the Highrest smith)",
                  "drop": "A rare named weapon: Floor 2's elites carry it, each class's own most often"}
QUEST_ARMOUR_LEVEL = 19          # Iron for the Stair, part 2 (lib/spirebound/climb.lua)
QUEST_ARMOUR_WHERE = "Iron for the Stair, part 2 (Hunter Brannoch, from level 19)"
QUEST_ARMOUR_WHERE_F2 = "The Hornbreaker's Due, part 2 (Scout Lowen in Highrest: five Stonehide Bulls, about level 52)"
FAMILY_KIND = {"spear": "thrown"}


def ladder_rows(rare=()):
    """Every Floor 1 ladder row: item, name, kind, hands, level, rung, classes, where, usedUp, own (a class piece).
    rare: monsters to word as "a rare foe" (the wiki passes the ones it keeps off its pages)."""
    loot = all_loot()
    out = []
    for p in ladder_pieces():
        classes = [p["vocation"]] if p["group"] == "weapon" else list(WEIGHT_CLASSES[p["weight"]])
        out.append(dict(item=p["item"], name=p["name"], kind=p["kind"], hands=p["hands"] or 0, level=p["level"], rung=p["rung"],
                        classes=classes, where=where_text(p, loot, rare), usedUp=p["consumable"], own=False, floor=p["floor"]))
    for wid, name, fl, voc, fam, src, base, _aw in WEAPONS:
        if fl in (1, 2) and src in QUEST_WHERE:
            out.append(dict(item=base, name=name, kind=FAMILY_KIND.get(fam, fam), hands=2 if fam in ("bow", "crossbow") else 1,
                            level=class_weapon_level(fl, src), rung="quest" if src == "main" else "named", classes=[voc],
                            where=(QUEST_WHERE if fl == 1 else QUEST_WHERE_F2)[src], usedUp=False, own=True, floor=fl))
    kind_of = {r[0]: r[2] for r in ARMOURY_ARMOUR if r[0]}
    for aid, name, fl, voc, src, base, _bonus in ARMOUR:
        if aid in CLASS_ARMOUR_SLOT:
            out.append(dict(item=base, name=name, kind=CLASS_ARMOUR_SLOT[aid][0], hands=0, level=CLASS_ARMOUR_SLOT[aid][2], rung="quest",
                            classes=[voc], where=QUEST_ARMOUR_WHERE if fl == 1 else QUEST_ARMOUR_WHERE_F2, usedUp=False, own=True, floor=fl))
    return out


def ar2_problems():
    """The AR2 checks: prices rise with the rung and never by kind, no buy-low/sell-high loop, every piece with a
    picture can be bought or found, every ground carries something for every class."""
    probs = []
    pieces = [p for p in ladder_pieces() if not p["consumable"]]
    by_level = {}
    for p in pieces:
        if p["group"] == "weapon":
            by_level.setdefault((p["level"], p["hands"]), set()).add(piece_price(dict(p, source="shop"))[0])
    for key, prices in by_level.items():
        if len(prices) > 1:
            probs.append(f"weapons of level {key[0]} cost different amounts: {sorted(prices)}")
    for p in ladder_pieces():
        if p["buy"] and p["sell"] and p["sell"] >= p["buy"]:
            probs.append(f"{p['name']}: an NPC pays {p['sell']} but it costs {p['buy']}")
    loot = all_loot()
    dropped = {r[0] for rows in loot.values() for r in rows}
    for p in ladder_pieces():
        if p["item"] and p["source"] != "shop" and p["item"] not in dropped:
            probs.append(f"{p['name']} can be neither bought nor found")
    classes = {}
    for p in ladder_pieces():
        if p["item"]:
            classes[p["item"]] = {p["vocation"]} if p["group"] == "weapon" else set(WEIGHT_CLASSES[p["weight"]])
    sys.path[:0] = [str(ROOT / "maps")]
    from floor1_plan import CAMPS
    for c in CAMPS:
        if c["levels"][0] < 9:
            continue                            # the starter grounds: the shops cover levels 1 to 8
        got = set()
        for m in {x[0] for x in c["mix"]}:
            for r in loot.get(m, []):
                got |= classes.get(r[0], set())
        missing = {ARCANIST, MYSTIC, RANGER, VANGUARD} - got
        if missing:
            probs.append(f"{c['title']} carries nothing for " + ", ".join(CLASS_TEXT[v] for v in sorted(missing)))
    return probs


def shard_monsters():
    """{monster: [grades]} on Floor 1: rough everywhere, cut where a monster only lives on grounds from level 12 up,
    flawless on elites and the apex (spec 4.4)."""
    sys.path[:0] = [str(ROOT / "maps")]
    from floor1_plan import CAMPS
    lowest = {}
    for c in CAMPS:
        for name in {m[0] for m in c.get("mix", [])}:
            lowest[name] = min(lowest.get(name, 99), c["levels"][0])
    for name in FLAWLESS_MONSTERS[1]:
        lowest.setdefault(name, 99)
    out = {}
    for name, lo in lowest.items():
        if name in NO_SHARDS:
            continue
        grades = ["rough"]
        if lo >= CUT_FROM_LEVEL:
            grades.append("cut")
        if name in FLAWLESS_MONSTERS[1]:
            grades.append("flawless")
        out[name] = grades
    return out

# ---------------------------------------------------------------- style trees (ST1: docs/superpowers/specs/2026-11-27-style-trees-v2.md,
# Jay approved sections 7-9 on 2026-11-28; numbers are Claude's call, tuned after playtests)
# Each class: two paths (jobs), each with an extreme final (it has a minus) and a balanced one.
# (key, name, role, what you gain, what you give up) for the choice window's cards; paths also carry their finals.
STYLE = {
    VANGUARD: ("vanguard", "Vanguard Mastery", [
        ("bulwark", "Bulwark", "the shield tank", "less damage taken while a shield is in hand; Shieldwall Vow guards the party", "nothing while you hold a shield", [
            ("ironwall", "Ironwall", "the fortress", "much less damage taken and more health; Iron Bastion taunts every monster near you and nobody can push you", "you deal 20% less damage"),
            ("bladeward", "Bladeward", "the knight", "less damage taken and a little more damage; Riposte Guard strikes back when you block", "nothing")]),
        ("reaver", "Reaver", "the off-hand fighter", "more damage with no shield; an off-hand blade strikes after every hit", "no shield, so no shield defence", [
            ("bloodedge", "Bloodedge", "the berserker", "the hardest-hitting Vanguard; off-hand strikes heal you; harder hits below half health", "you take 10% more damage"),
            ("stormbreaker", "Stormbreaker", "the cleaver", "more damage, and each hit also strikes the monsters beside your target", "nothing")])]),
    RANGER: ("ranger", "Ranger Mastery", [
        ("marksman", "Marksman", "the sharpshooter", "more damage from 4 tiles or further", "nothing", [
            ("deadeye", "Deadeye", "the boss sniper", "much more damage at range and critical hits", "10% less damage with area attacks"),
            ("volley_captain", "Volley Captain", "the hunter", "more damage with everything", "nothing")]),
        ("trapper", "Huntwarden", "control and support", "a little more damage and healing", "nothing", [
            ("snareweaver", "Snareweaver", "the trapper", "more damage, traps, Snare Net from the bow and slowing shots; holds last up to 25% longer", "nothing"),
            ("pathfinder", "Pathfinder", "the scout", "your party dodges more and moves faster, gets 0.3 s more warning of a boss's big hit, and sees invisible monsters near you", "10% less damage, and your heals are gone")])]),
    ARCANIST: ("arcanist", "Arcanist Mastery", [
        ("emberwright", "Emberwright", "raw destruction", "more damage", "nothing", [
            ("cinderheart", "Cinderheart", "the boss-breaker", "much more damage against a single target", "10% less damage with area spells"),
            ("ashwalker", "Ashwalker", "the wildfire", "more damage, burning ground", "nothing")]),
        ("stormbinder", "Stormbinder", "control and tempo", "more damage; slows and knock-backs last up to 20% longer", "nothing", [
            ("tempest", "Tempest", "the skirmisher", "more damage and speed", "nothing"),
            ("spellbreaker", "Spellbreaker", "the hexer", "your marks make a monster take 20% more damage from everyone and jump on when it dies; Hex Spread marks three at 10%", "10% less damage against unmarked targets")])]),
    MYSTIC: ("mystic", "Mystic Mastery", [
        ("wildcaller", "Wildcaller", "damage with crowd control", "more damage; roots and slows last up to 20% longer", "nothing", [
            ("blightcaller", "Blightcaller", "the damage dealer", "much more damage; thorns that poison the ground", "little crowd control"),
            ("frostwarden", "Frostwarden", "the controller", "roots and slows up to 25% longer, the briar wall, a freezing field", "a little less damage than Blightcaller")]),
        ("lifebinder", "Lifebinder", "support and healing", "more healing; Sanctuary Bloom", "nothing", [
            ("dawnmender", "Dawnmender", "the lifeline", "more healing and stronger party buffs; Second Dawn", "you deal 15% less damage"),
            ("briarmender", "Briarmender", "the battle healer", "more damage; Verdant Lash heals while it hurts", "a little less healing than a Lifebinder")])]),
}
# Keys that changed meaning in the second version: a character holding one picks again for free (style.lua)
RETIRED_KEYS = {"aegis_warden": "bladeward", "rootcaller": "blightcaller", "wardkeeper": "briarmender"}
# Passives per style level: [(kind, value per level), ...]; negative values are the extreme finals' minuses.
# Kinds (read by lib/spirebound/style.lua): damage, taken (less damage taken), taken_shield (only with a shield),
# damage_noshield (only without one), far_damage (4+ tiles), single_damage / area_damage (by attack shape), heal,
# speed, max_health, cc (longer holds and slows on monsters), buff (stronger party buffs), crit, unmarked_damage
# (Spellbreaker: against unmarked targets), offhand (Reaver: the off-hand strike's share), cleave (Stormbreaker),
# party_dodge (Pathfinder: party members near you dodge).
PASSIVES = {
    "vanguard": [("damage", 0.005)], "ranger": [("damage", 0.005)], "arcanist": [("damage", 0.005)], "mystic": [("damage", 0.005)],
    # Vanguard
    "bulwark": [("taken_shield", 0.006)],
    "ironwall": [("taken", 0.012), ("max_health", 0.015), ("damage", -0.02)],
    "bladeward": [("taken", 0.005), ("damage", 0.006)],
    "reaver": [("damage_noshield", 0.008), ("offhand", 0.01)],
    "bloodedge": [("damage", 0.012), ("offhand", 0.02), ("taken", -0.01)],
    "stormbreaker": [("damage", 0.01), ("cleave", 0.03)],
    # Ranger
    "marksman": [("far_damage", 0.01)],
    "deadeye": [("far_damage", 0.012), ("crit", 0.005), ("area_damage", -0.01)],
    "volley_captain": [("damage", 0.01)],
    "trapper": [("damage", 0.005), ("heal", 0.01)],
    "snareweaver": [("damage", 0.006), ("cc", 0.025)],
    "pathfinder": [("party_dodge", 0.005), ("speed", 2), ("damage", -0.01)],
    # Arcanist
    "emberwright": [("damage", 0.008)],
    "cinderheart": [("single_damage", 0.014), ("area_damage", -0.01)],   # +27% single in all, like Deadeye (the 25% ceiling)
    "ashwalker": [("damage", 0.01)],
    "stormbinder": [("damage", 0.006), ("cc", 0.02)],
    "tempest": [("damage", 0.01), ("speed", 1)],
    "spellbreaker": [("damage", 0.004), ("unmarked_damage", -0.01)],
    # Mystic
    "wildcaller": [("damage", 0.008), ("cc", 0.02)],
    "blightcaller": [("damage", 0.012)],
    "frostwarden": [("damage", 0.005), ("cc", 0.025)],
    "lifebinder": [("heal", 0.01)],
    "dawnmender": [("heal", 0.01), ("buff", 0.03), ("damage", -0.015)],
    "briarmender": [("heal", -0.005), ("damage", 0.01)],
}
EXTREME_FINALS = ("ironwall", "bloodedge", "deadeye", "pathfinder", "cinderheart", "spellbreaker", "dawnmender", "blightcaller")
CC_CAP = {"path": 0.20, "final": 0.25}       # 9.3: control bonus up to 20% on the paths, 25% on the control finals
STAGE_END_LEVEL = {1: 37, 2: 85, 3: 275}   # 9.1 (Jay, 2026-11-28): Mastery 20 around level 85 (was 110)   # character level at which each style stage finishes (spec pacing)


# ---------------------------------------------------------------- the hunting model (shared with tools/balance.py)
def _model():
    sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "maps")]
    import balance
    return balance


def raw_xp_to(level):
    """Raw monster experience (before stages) a character earns climbing from level 1 to `level`."""
    b = _model()
    return sum((b.xp_for(l + 1) - b.xp_for(l)) / b.stage(l) for l in range(1, level))


# The experience stages the Mastery steps were spaced with (up to 2026-12-23). When the stages change (Q178: 4x from level
# 61), every Mastery level keeps the character level it was planned for: Floor 2's pace stays, and Mastery 20 stays
# around level 85 (Jay, 2026-11-28). Only the experience each step needs moves.
STYLE_PLAN_STAGES = ((8, 10), (20, 4), (60, 3), (100, 15), (150, 10), (200, 7), (300, 5), (400, 3))


def style_thresholds():
    """30 cumulative raw-experience thresholds: style stage s level k needs STYLE_POINTS[(s-1)*10+k-1]. The steps are
    equal shares of each style stage on STYLE_PLAN_STAGES; each is then read as a (part) character level and priced in
    the raw experience that level needs on the stages the game uses now."""
    b = _model()
    plan = lambda l: next((m for top, m in STYLE_PLAN_STAGES if l <= top), 2)     # noqa: E731
    top = STAGE_END_LEVEL[3]
    planned, real = [0.0, 0.0], [0.0, 0.0]                                       # [level] = raw experience to reach it
    for l in range(1, top):
        step = b.xp_for(l + 1) - b.xp_for(l)
        planned.append(planned[-1] + step / plan(l))
        real.append(real[-1] + step / b.stage(l))
    out, prev, l = [], 0, 1
    for s in (1, 2, 3):
        end = planned[STAGE_END_LEVEL[s]]
        for k in range(1, 11):
            goal = prev + (end - prev) * k / 10
            while l < top - 1 and planned[l + 1] < goal:
                l += 1
            part = min(1.0, (goal - planned[l]) / (planned[l + 1] - planned[l]))
            out.append(round(real[l] + part * (real[l + 1] - real[l])))
        prev = end
    return out


def style_stage_level(stage):
    """The character level at which style stage `stage` finishes (inverse of raw_xp_to)."""
    goal, lvl = style_thresholds()[stage * 10 - 1], 1
    while raw_xp_to(lvl) < goal:
        lvl += 1
    return lvl


def floor_raw_xp_per_hour(n):
    """Raw monster experience per hour at floor n's middle level (balance.py's own model)."""
    b = _model()
    monsters, floors, *_ = b.load_game()
    lo, hi = floors[n]["band"]
    mid = (lo + hi) // 2
    rates = []
    for name in floors[n]["camp"]:
        m = monsters[name]
        rates.append(m["xp"] * b.kills_per_hour(m["hp"], mid))
    return sum(rates) / len(rates)


def fam_thresholds(n):
    per_hour = floor_raw_xp_per_hour(n)
    return [round(per_hour * FAM_HOURS_PER_LEVEL * k) for k in range(1, 11)]


def hours_to_pass(n):
    """Hours of hunting on floor n until a new floor-n weapon (familiarity only) beats a maxed floor n-1 weapon."""
    old = weapon_power(n - 1, MAX_TIER, 10, True)
    for k in range(0, 11):
        if weapon_power(n, 0, k, False) > old:
            return k * FAM_HOURS_PER_LEVEL
    return 99


def floor1_kills(lo, hi):
    """Expected kills while levelling from lo to hi on Floor 1 (the economy model's grounds, by level)."""
    b = _model()
    camps = b.floor1_camps()   # monster -> (kills/h, gold/h, low level)
    monsters, *_ = b.load_game()
    total = 0.0
    for l in range(lo, hi):
        name = max((m for m, c in camps.items() if c[2] <= l), key=lambda m: camps[m][2])
        kph = camps[name][0]
        total += (b.xp_for(l + 1) - b.xp_for(l)) / (monsters[name]["xp"] * b.stage(l))
    return total


# shard chances per kill (spec 4.4): solve so a solo player who saves every shard gets enough for tier 5 by ~level 32
SHARD_TARGET = {"rough": (10, 28, 2 * SHARDS_PER_TIER), "cut": (14, 31, 2 * SHARDS_PER_TIER), "flawless": (22, 33, SHARDS_PER_TIER)}
FLAWLESS_SHARE = 0.08          # in the model, about 1 kill in 12 on the harder grounds is an elite or a group-ground monster


def shard_chances():
    out = {}
    for grade, (lo, hi, need) in SHARD_TARGET.items():
        kills = floor1_kills(lo, hi) * (FLAWLESS_SHARE if grade == "flawless" else 1)
        out[grade] = min(1.0, need * 1.25 / kills)   # 25% spare: armour tiers and some to sell
    return out


def shard_tier5_level():
    """Level at which the expected shards cover a weapon's tier 1-5 for a solo player who keeps them all."""
    ch = shard_chances()
    for lvl in range(12, 60):
        got = {g: floor1_kills(SHARD_TARGET[g][0], lvl) * ch[g] * (FLAWLESS_SHARE if g == "flawless" else 1) for g in ch}
        if all(got[g] >= (2 if g != "flawless" else 1) * SHARDS_PER_TIER for g in got):
            return lvl
    return 99


# ---------------------------------------------------------------- weapon qualities: the drop tables (QA5)
def quality_power(floor, tier, fam, awakened, quality):
    return weapon_power(floor, tier, fam, awakened) * QUALITY[quality]


def melee_attack(base_attack, tier, quality):
    """The attack written on a melee weapon (lib/spirebound/gear.lua attackOf rounds the same way)."""
    import math
    return math.floor((base_attack + tier * MELEE_ATTACK_PER_TIER) * QUALITY[quality] + 0.5)


def ground_levels():
    sys.path[:0] = [str(ROOT / "maps")]
    from floor1_plan import CAMPS
    return {c["id"]: c["levels"] for c in CAMPS}


def quality_monsters():
    """{monster: "easy" | "hard"}: the ordinary monsters that drop quality weapons (spec 5). easy = Poor or Average,
    hard = Fine as well. From each monster's lowest ground (like the shards); never the dangerous ones, never the
    Arrival Yard's rats."""
    sys.path[:0] = [str(ROOT / "maps")]
    from floor1_plan import CAMPS
    lowest = {}
    for c in CAMPS:
        for name in {m[0] for m in c.get("mix", [])}:
            lowest[name] = min(lowest.get(name, 99), c["levels"][0])
    for name in FLAWLESS_MONSTERS[1]:
        lowest.setdefault(name, 99)          # the Watchtower's Ram and others off the plain grounds: harder ones
    out = {}
    for name, lo in lowest.items():
        if name in NO_SHARDS or name in MASTERWORK_ELITES or lo < QUALITY_FROM_LEVEL:
            continue
        out[name] = "hard" if lo >= FINE_FROM_LEVEL else "easy"
    return out


def quality_kph():
    """Model kills an hour on the grounds that drop quality weapons: easy (from level 6) and hard (from level 12),
    the median of the economy model's grounds (tools/balance.py floor1_camps)."""
    b = _model()
    camps = b.floor1_camps()
    def median(xs):
        xs = sorted(xs)
        return xs[len(xs) // 2] if len(xs) % 2 else (xs[len(xs) // 2 - 1] + xs[len(xs) // 2]) / 2
    easy = median([k for k, _g, lo in camps.values() if QUALITY_FROM_LEVEL <= lo < FINE_FROM_LEVEL])
    hard = median([k for k, _g, lo in camps.values() if lo >= FINE_FROM_LEVEL])
    return easy, hard


def quality_chances(pace=None):
    """Chance per kill that a quality weapon (of any class) drops, per kind of monster, and the Fine share of drops on
    the harder grounds. Solved so a hunter gets one for their own class every PACE_HOURS["any"] and a Fine one every
    PACE_HOURS["fine"]."""
    pace = pace or PACE_HOURS
    easy_kph, hard_kph = quality_kph()
    return dict(easy=1 / (pace["any"] * easy_kph * OWN_CLASS_SHARE),
                hard=1 / (pace["any"] * hard_kph * OWN_CLASS_SHARE),
                fine_share=pace["any"] / pace["fine"])


def pity_expected(p0, cap):
    """Expected dangerous kills until an own-class Masterwork when kill k (counted since the last one) gives it with
    chance p0 * (1 + k / cap), and kill `cap` always does (lib/spirebound/gear.lua masterworkChance)."""
    alive, expected = 1.0, 0.0
    for k in range(1, cap + 1):
        p = 1.0 if k >= cap else min(1.0, p0 * (1 + k / cap))
        expected += k * alive * p
        alive *= 1 - p
    return expected


def pity_numbers(pace_hours=None, per_hour=None, times=None):
    """(base chance, cap in kills, expected kills, expected hours) for an own-class Masterwork."""
    pace_hours = pace_hours or PACE_HOURS["masterwork"]
    per_hour = per_hour or DANGEROUS_PER_HOUR
    times = times or PITY_TIMES
    target = pace_hours * per_hour
    cap = int(round(times * target))
    lo, hi = 0.0, 1.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if pity_expected(mid, cap) > target:
            lo = mid
        else:
            hi = mid
    p0 = (lo + hi) / 2
    e = pity_expected(p0, cap)
    return p0, cap, e, e / per_hour


def generated_quality():
    """The quality numbers the game really loads, read back from gear_data.lua (so a stale or hand-edited table fails
    tools/balance.py --check): easy, hard, fine_share, own_share, base, cap."""
    import re
    text = (ROOT / "server/data-spirebound/lib/spirebound/gear_data.lua").read_text(encoding="utf-8")
    num = lambda pat: float(re.search(pat, text).group(1))  # noqa: E731
    return dict(easy=num(r"QUALITY_CHANCE = \{ easy = ([\d.]+)"), hard=num(r"QUALITY_CHANCE = \{[^}]*hard = ([\d.]+)"),
                fine_share=num(r"FINE_SHARE = ([\d.]+)"), own_share=num(r"OWN_CLASS_SHARE = ([\d.]+)"),
                base=num(r"MASTERWORK_BASE = ([\d.]+)"), cap=int(num(r"MASTERWORK_CAP = (\d+)")))


def quality_hours(gen=None):
    """Model hours per own-class drop with the game's numbers (gen: generated_quality(), or the solver's own):
    any quality on the easy and hard grounds, Fine on the hard ones, Masterwork (with the limit on bad luck)."""
    if gen is None:
        ch = quality_chances()
        p0, cap, _e, _h = pity_numbers()
        gen = dict(easy=ch["easy"], hard=ch["hard"], fine_share=ch["fine_share"], own_share=OWN_CLASS_SHARE, base=p0, cap=cap)
    easy_kph, hard_kph = quality_kph()
    own = gen["own_share"]
    mw_kills = pity_expected(gen["base"], gen["cap"])
    return dict(any_easy=1 / (gen["easy"] * easy_kph * own), any_hard=1 / (gen["hard"] * hard_kph * own),
                fine=1 / (gen["hard"] * gen["fine_share"] * hard_kph * own), masterwork=mw_kills / DANGEROUS_PER_HOUR,
                masterwork_kills=mw_kills, cap=gen["cap"])


def refine_cost(quality):
    """(grade, shards, gold) to refine a weapon of this quality one step (Floor 1), or None (Fine and Masterwork)."""
    t = REFINE_FROM_TIER.get(quality)
    if not t:
        return None
    grade, gold = TIER_COST[t]
    return grade, SHARDS_PER_TIER, gold


def elite_tops():
    lv = ground_levels()
    return {name: lv[g][1] for name, g in MASTERWORK_ELITES.items()}


# ---------------------------------------------------------------- output
def lua_str(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def main():
    L = ["-- GENERATED by tools/gen_gear.py (gear progression, docs/superpowers/specs/2026-11-23-gear-progression-design.md).",
         "-- Do not edit by hand.", "SpireGearData = {}", f"SpireGearData.MAX_TIER = {MAX_TIER}",
         f"SpireGearData.FAM_BONUS = {FAM_BONUS}", f"SpireGearData.SHARDS_PER_TIER = {SHARDS_PER_TIER}",
         f"SpireGearData.DROP_CHANCE = {DROP_CHANCE}",
         f"SpireGearData.MELEE_ATTACK_PER_TIER = {MELEE_ATTACK_PER_TIER}",
         f"SpireGearData.CRIT_BONUS = {CRIT_BONUS}", f"SpireGearData.DROP_OWN_CLASS_WEIGHT = {DROP_OWN_CLASS_WEIGHT}"]
    L.append("SpireGearData.floor = {")
    for n in (1, 2):
        base, step, awaken = floor_numbers(n)
        L.append(f"\t[{n}] = {{ base = {base:.4f}, step = {step:.4f}, awaken = {awaken:.4f}, armorStep = {TIER_ARMOR[n]} }},")
    L.append("}")
    L.append(f"SpireGearData.ASCEND_SPEED, SpireGearData.ASCEND_SHARE, SpireGearData.ASCEND_REST_FAM = {ASCEND_SPEED}, {ASCEND_SHARE}, {ASCEND_REST_FAM}")
    L.append("SpireGearData.ascend = { -- WA6: an ascended weapon of floor n has the numbers of floor n + 2, at Fine quality")
    for n in ASCEND_FLOORS:
        base, step, awaken = floor_numbers(n + 2)
        L.append(f"\t[{n}] = {{ floor = {n + 2}, base = {base:.4f}, step = {step:.4f}, awaken = {awaken:.4f} }},")
    L.append("}")
    L.append("SpireGearData.weapons = {")
    for wid, name, fl, voc, fam, src, base, awake in WEAPONS:
        perk = DROP_PERK[voc] if src == "drop" else None
        p = f', perk = "{perk[0]}", perkValue = {perk[1]}' if perk else ""
        if fam in MELEE_FAMILIES and fl in MELEE_STATS:
            p += f", attack = {MELEE_STATS[fl][0]}, defense = {MELEE_STATS[fl][1]}"
        elif fam == "spear" and fl in SPEAR_STATS:
            p += f", attack = {SPEAR_STATS[fl][0]}, defense = {SPEAR_STATS[fl][1]}"
        if base_scale(base):
            p += f", scale = {base_scale(base)}"
        if src == "drop":   # AR1: a rare named weapon is an upper rung (Jay, 2026-12-11: "they can be stronger")
            p += f", pbase = {named_power(fl)}"
        p += f", level = {class_weapon_level(fl, src)}"
        if wid in ASCENDED_ITEM:
            p += f", ascendedItem = {ASCENDED_ITEM[wid]}"
        L.append(f'\t{{ id = "{wid}", name = {lua_str(name)}, floor = {fl}, vocation = {voc}, family = "{fam}", source = "{src}", base = {base}, awakenedName = {lua_str(awake)}{p} }},')
    L.append("}")
    # AR1 the Armoury: Tibia's own weapons and armour, found by their item id (no attribute needed until one is tiered)
    L.append("SpireGearData.armoury = {")
    looks = {p["item"]: description_text(p, all_loot()) for p in ladder_pieces() if p["item"]}
    for w in armoury_weapons():
        if not w["item"] or w["consumable"]:
            continue
        p = f', pbase = {w["pbase"]}, hands = {w["hands"]}'
        if w.get("attack") is not None:
            p += f', attack = {w["attack"]}, defense = {w["defense"]}, tierAttack = {w["tierAttack"]}'
        if w.get("element"):
            p += f', element = "{w["element"][0]}", elementAttack = {w["element"][1]}'
        if w.get("scale"):
            p += f', scale = {w["scale"]}'
        p += f', look = {lua_str(looks[w["item"]])}'
        if w["item"] in OWN_PIECES:
            p += ", ours = true"           # AR5: one of our own nine: its class only
        L.append(f'\t[{w["item"]}] = {{ kind = "weapon", name = {lua_str(w["name"])}, family = "{w["kind"]}", vocation = {w["vocation"]}, floor = {w["floor"]}, '
                 f'level = {w["level"]}, rung = "{w["rung"]}", source = "{w["source"]}"{p} }},')
    for a in armoury_armour():
        if not a["item"]:
            continue
        L.append(f'\t[{a["item"]}] = {{ kind = "armour", name = {lua_str(a["name"])}, family = "{a["kind"]}", weight = "{a["weight"]}", '
                 f'classes = {{ {", ".join(str(c) for c in a["classes"])} }}, floor = {a["floor"]}, level = {a["level"]}, rung = "{a["rung"]}", '
                 f'source = "{a["source"]}", stat = "{a["stat"]}", look = {lua_str(looks[a["item"]])}'
                 f'{", ours = true" if a["item"] in OWN_PIECES else ""} }},')
    L.append("}")
    # the whole ladder, used-up pieces and our own unfinished ones too (descriptions, the wiki, "Next upgrade")
    # AR3: with where each comes from, and the class's own pieces in their place
    L.append("SpireGearData.ladder = {")
    for r in ladder_rows():
        L.append(f'\t{{ item = {r["item"] or "nil"}, name = {lua_str(r["name"])}, kind = "{r["kind"]}", hands = {r["hands"]}, level = {r["level"]}, '
                 f'rung = "{r["rung"]}", classes = {{ {", ".join(str(c) for c in r["classes"])} }}, where = {lua_str(r["where"])}'
                 f'{", usedUp = true" if r["usedUp"] else ""}{", own = true" if r["own"] else ""}, floor = {r["floor"]} }},')
    L.append("}")
    L.append(f"SpireGearData.SHIELD_TIER_DEFENCE = {SHIELD_TIER_DEFENCE}")
    # AR2: monsters off the hunting grounds that carry ladder pieces (elites, bosses): a quarter of their drops are Fine
    hard = sorted(m for m in LADDER_LOOT if m not in _grounds())
    L.append("SpireGearData.ladderHard = { " + ", ".join(f"[{lua_str(m)}] = true" for m in hard) + " }")
    L.append("SpireGearData.armour = {")
    for aid, name, fl, voc, src, base, bonus in ARMOUR:
        L.append(f'\t{{ id = "{aid}", name = {lua_str(name)}, floor = {fl}, vocation = {voc}, source = "{src}", base = {base}, bonus = {bonus} }},')
    L.append("}")
    L.append("SpireGearData.secretGear = {")
    for gid, name, fl, slot, base, bonus, text in SECRET_GEAR:
        b = ", ".join(f"{k} = {v}" for k, v in bonus.items())
        L.append(f'	{{ id = "{gid}", name = {lua_str(name)}, floor = {fl}, slot = "{slot}", base = {base}, {b}, text = {lua_str(text)} }},')
    L.append("}")
    L.append("SpireGearData.shop = {")
    for voc, wb, wn, ab, an, abon in SHOP:
        melee = f", attack = {SHOP_MELEE_STATS[0]}, defense = {SHOP_MELEE_STATS[1]}" if voc == VANGUARD else ""
        L.append(f'\t[{voc}] = {{ weapon = {{ id = "shop_weapon_{voc}", base = {wb}, name = {lua_str(wn)}, bonus = {SHOP_BONUS}{melee} }}, '
                 f'armour = {{ id = "shop_armour_{voc}", base = {ab}, name = {lua_str(an)}, bonus = {abon} }} }},')
    L.append("}")
    L.append("SpireGearData.dropFrom = {")
    for fl, names in DROP_FROM.items():
        L.append(f"\t[{fl}] = {{ " + ", ".join(lua_str(n) for n in names) + " },")
    L.append("}")
    L.append("SpireGearData.FAMILIARITY_POINTS = {")
    for n in (1, 2):
        L.append(f"\t[{n}] = {{ " + ", ".join(str(v) for v in fam_thresholds(n)) + " },")
    L.append("}")
    L.append("SpireGearData.tokens = {")
    for fl, grades in TOKENS.items():
        L.append(f"\t[{fl}] = {{ " + ", ".join(f"{g} = {v[0]}" for g, v in grades.items()) + " },")
    L.append("}")
    L.append("SpireGearData.tokenWhere = {")
    for fl, grades in TOKENS.items():
        for g, v in grades.items():
            L.append(f"\t[{v[0]}] = {lua_str(v[3])},")
    L.append("}")
    L.append("SpireGearData.TIER_LEVEL = {")
    for n, steps in TIER_LEVEL.items():
        L.append(f"	[{n}] = {{ " + ", ".join(f"[{t}] = {lv}" for t, lv in steps.items()) + " },")
    L.append("}")
    L.append("SpireGearData.TIER_COST = {")
    for t, (grade, gold) in TIER_COST.items():
        L.append(f'\t[{t}] = {{ grade = "{grade}", gold = {gold} }},')
    L.append("}")
    L.append("SpireGearData.style = {")
    for voc, (key, name, paths) in STYLE.items():
        ps = []
        for pk, pn, role, gain, cost, finals in paths:
            fs = ", ".join(f'{{ key = "{fk}", name = {lua_str(fn)}, role = {lua_str(fr)}, gain = {lua_str(fg)}, cost = {lua_str(fc)} }}'
                           for fk, fn, fr, fg, fc in finals)
            ps.append(f'{{ key = "{pk}", name = {lua_str(pn)}, role = {lua_str(role)}, gain = {lua_str(gain)}, cost = {lua_str(cost)}, finals = {{ {fs} }} }}')
        L.append(f'\t[{voc}] = {{ key = "{key}", name = {lua_str(name)}, paths = {{ {", ".join(ps)} }} }},')
    L.append("}")
    L.append("SpireGearData.PASSIVES = {")
    for k, parts in PASSIVES.items():
        L.append(f'\t{k} = {{ ' + ", ".join(f'{{ kind = "{kind}", per = {v} }}' for kind, v in parts) + " },")
    L.append("}")
    L.append("SpireGearData.RETIRED_STYLE = { " + ", ".join(f'{k} = "{v}"' for k, v in RETIRED_KEYS.items()) + " }")
    L.append(f"SpireGearData.CC_CAP = {{ path = {CC_CAP['path']}, final = {CC_CAP['final']} }}")
    L.append("SpireGearData.STYLE_POINTS = { " + ", ".join(str(v) for v in style_thresholds()) + " }")
    # weapon qualities (QA5)
    L.append("SpireGearData.QUALITY_ORDER = { " + ", ".join(f'"{q}"' for q in QUALITIES) + " }")
    L.append("SpireGearData.QUALITY = { " + ", ".join(f"{q} = {QUALITY[q]}" for q in QUALITIES) + " }")
    L.append("SpireGearData.QUALITY_WORD = { " + ", ".join(f"{q} = {lua_str(QUALITY_WORD[q])}" for q in QUALITIES) + " }")
    qc = quality_chances()
    L.append(f"SpireGearData.QUALITY_CHANCE = {{ easy = {qc['easy']:.6f}, hard = {qc['hard']:.6f} }}")
    L.append(f"SpireGearData.FINE_SHARE = {qc['fine_share']}")
    L.append(f"SpireGearData.POOR_SHARE = {POOR_SHARE}")
    L.append(f"SpireGearData.OWN_CLASS_SHARE = {OWN_CLASS_SHARE}")
    L.append("SpireGearData.qualityMonsters = {")
    for name, kind in sorted(quality_monsters().items()):
        L.append(f'	[{lua_str(name)}] = "{kind}",')
    L.append("}")
    L.append("SpireGearData.masterworkFrom = {")
    for name, top in sorted(elite_tops().items()):
        L.append(f"	[{lua_str(name)}] = {top},")
    for name in MASTERWORK_BOSSES:
        L.append(f"	[{lua_str(name)}] = 0,")
    L.append("}")
    p0, cap, _e, _h = pity_numbers()
    L.append(f"SpireGearData.MASTERWORK_BASE = {p0:.7f}")
    L.append(f"SpireGearData.MASTERWORK_CAP = {cap}")
    L.append(f"SpireGearData.OVERLEVEL = {OVERLEVEL}")
    L.append(f"SpireGearData.NAMED_MASTERWORK_SHARE = {NAMED_MASTERWORK_SHARE}")
    L.append("SpireGearData.REFINE = {")
    for q in QUALITIES:
        rc = refine_cost(q)
        if rc:
            L.append(f'	{q} = {{ to = "{QUALITIES[QUALITIES.index(q) + 1]}", grade = "{rc[0]}", count = {rc[1]}, gold = {rc[2]} }},')
    L.append("}")
    L.append("SpireGearData.SALVAGE = { " + ", ".join(f'{q} = {{ grade = "{g}", count = {n} }}' for q, (g, n) in SALVAGE.items()) + " }")
    L.append(f"SpireGearData.REFORGE_FEE = {REFORGE_FEE}")
    L.append(f"SpireGearData.REISSUE_FEE = {REISSUE_FEE}")
    L.append(f"SpireGearData.RETUNE_FEE = {RETUNE_FEE}")
    L.append("SpireGearData.tokenNames = {")
    for fl, grades in TOKENS.items():
        for g, v in grades.items():
            L.append(f"	[{v[0]}] = {{ {lua_str(v[1])}, {lua_str(v[2])} }},")
    L.append("}")
    L.append("SpireGearData.shardMonsters = {")
    for name, grades in sorted(shard_monsters().items()):
        own = SHARD_RATE.get(name, {})
        L.append(f"	[{lua_str(name)}] = {{ " + ", ".join(f"{g} = {own[g]}" if g in own else f"{g} = true" for g in grades) + " },")
    L.append("}")
    ch = shard_chances()
    L.append("SpireGearData.SHARD_CHANCE = { " + ", ".join(f"{g} = {v:.5f}" for g, v in ch.items()) + " }")
    # ST1b: the Path Trial's training waves come from the floor whose level band holds the player (maps/floors.py);
    # below Floor 2's band the trial keeps Floor 1's harder monsters (scripts/spirebound/calling.lua)
    import sys as _s
    _s.path.insert(0, str(ROOT / "maps"))
    from floors import FLOORS as _FLOORS
    L.append("SpireGearData.TRIAL_WAVES = {")
    for n, f in _FLOORS.items():
        L.append(f"	{{ floor = {n}, lo = {f['band'][0]}, hi = {f['band'][1]}, camp = {{ " + ", ".join(lua_str(c) for c in f["camp"]) + f" }}, elite = {lua_str(f['elite'])} }},")
    L.append("}")
    out = ROOT / "server/data-spirebound/lib/spirebound/gear_data.lua"
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    renames = {str(v[0]): dict(name=v[1], plural=v[2], description=v[3]) for g in TOKENS.values() for v in g.values()}
    renames[str(RESPEC_ITEM[0])] = dict(name=RESPEC_ITEM[1], plural=RESPEC_ITEM[2], description=RESPEC_ITEM[3])
    renames[str(CHRONICLE_CUP[0])] = dict(name=CHRONICLE_CUP[1], plural=CHRONICLE_CUP[2], description=CHRONICLE_CUP[3])
    renames[str(BEACON_EMBER[0])] = dict(name=BEACON_EMBER[1], plural=BEACON_EMBER[2], description=BEACON_EMBER[3])
    import crystals                                      # the ten Waycrystals (tools/crystals.py, DESIGN.md 3.7)
    renames.update(crystals.renames())
    # our own corpses (art/CORPSE_RULES.md, Jay approved 2026-11-26): spare Tibia corpse chains drawn with our art
    # (CORPSE_ITEMS in tools/make_creature_sheets.py), renamed for the monsters that leave them
    corpses = [([13865, 13866, 13867, 13868], "broken stone guardian", "broken stone guardians",
                "Carved stone and a cracked spear, all that is left of a guardian of the old ruins."),
               ([12340, 12337, 12338, 12339], "fallen underkeeper", "fallen underkeepers",
                "Old bones, a cage-helm and a cold lantern, tangled in the chain he dragged."),
               ([10430, 10431, 10432, 10433], "faded vault wraith", "faded vault wraiths",
                "An empty purple shroud beside the strongbox it guarded."),
               ([9001, 9002, 9003, 9004], "slain gate hound", "slain gate hounds",
                "Three heads on the ground, each still in its spiked iron collar."),
               ([4239, 4321, 4322, 4323], "dead mesa wyrmling", "dead mesa wyrmlings",
                "A young red drake of the mesa, slumped where it fell."),
               ([5984, 4062, 4063, 4064], "fallen Sunscale", "fallen Sunscales",
                "The golden drake of the far grounds, flat on its belly, its sail folded.")]
    for ids, name, plural, desc in corpses:
        for i in ids:
            renames[str(i)] = dict(name=name, plural=plural, description=desc)
    looks = {p["item"]: description_text(p, all_loot()) for p in ladder_pieces() if p["item"] in OWN_PIECES}
    for iid, (_icon, plural, article) in OWN_PIECES.items():          # AR5: our own nine, their names on the server
        name = next(p["name"] for p in ladder_pieces() if p["item"] == iid)
        renames[str(iid)] = dict(name=name, plural=plural, article=article, description=looks[iid])
    for iid, (name, plural, desc) in OWN_FISH_NAMES.items():           # PL6: Floor 1's six fish, on items of their own
        renames[str(iid)] = dict(name=name, plural=plural, description=desc)
    # PL6: Floor 1's class gear and the Climber's set stand on items of their own, so every copy of those items is
    # ours and carries our name (the client's Cyclopedia, market and action bar read it: tools/gen_client_names.py)
    own_gear = {w[6]: w[1] for w in WEAPONS if w[6] in F1_GEAR_LIKE}
    own_gear.update({a[5]: a[1] for a in ARMOUR if a[5] in F1_GEAR_LIKE})
    for row in SHOP:
        own_gear[row[1]], own_gear[row[3]] = row[2], row[4]
    assert set(own_gear) == set(F1_GEAR_LIKE), sorted(set(F1_GEAR_LIKE) ^ set(own_gear))
    for iid, name in own_gear.items():
        plural = name if name.endswith(("Greaves", "Sparks")) else name + ("es" if name.endswith("s") else "s")
        renames[str(iid)] = dict(name=name, plural=plural, article="a", description="")
    # WA9: an ascended weapon's item carries only that weapon, so every copy has its ascended name (the same words
    # SpireGear.setState writes on the item; the client's lists read this one)
    for w in WEAPONS:
        if w[0] in ASCENDED_ITEM:
            full = f"{w[7]}, Ascended"
            renames[str(ASCENDED_ITEM[w[0]])] = dict(name=full, plural=full, article="a", description="")
    (ROOT / "data/item_renames.json").write_text(json.dumps(renames, indent=1) + "\n", encoding="utf-8")
    spares = dict(SPARE_LIKE)
    for wid, _n, _fl, _voc, _fam, _src, base, _aw in WEAPONS:            # WA9: the ascended item plays as the weapon's own
        if wid in ASCENDED_ITEM:
            spares[ASCENDED_ITEM[wid]] = SPARE_LIKE.get(base, base)
    assert len(set(spares)) == len(SPARE_LIKE) + len(ASCENDED_ITEM), "an ascended item is used twice"
    assert not set(spares) & set(OWN_ITEM_LIKE), "a paper, keepsake or fish item is already a spare"
    spares.update(OWN_ITEM_LIKE)
    (ROOT / "data/item_spares.json").write_bytes((json.dumps({str(k): v for k, v in spares.items()}, indent=1) + "\n").encode("utf-8"))
    (ROOT / "data/armoury_items.json").write_bytes((json.dumps(armoury_items(), indent=1, sort_keys=True) + "\n").encode("utf-8"))
    for prob in armoury_problems() + ar2_problems():
        print("ARMOURY PROBLEM: " + prob)
    print(f"the Armoury: {len(ARMOURY_WEAPONS)} weapons and {len(ARMOURY_ARMOUR)} armour pieces on Floor 1's ladders, "
          f"{len(ARMOURY_WEAPONS_F2)} and {len(ARMOURY_ARMOUR_F2)} on Floor 2's "
          f"(data/armoury_items.json); the Axe-Lord falls in {boss_seconds(1)[0]:.0f} s to a raid with tier 5 quest weapons")
    print(f"wrote {out.name}: {len(WEAPONS)} weapons, {len(ARMOUR)} armour, {len(SHOP)} shop sets; data/item_renames.json")
    print("shard chances per kill: " + ", ".join(f"{g} {v:.2%}" for g, v in ch.items()))
    h = quality_hours()
    print(f"quality weapons per kill: easy {qc['easy']:.3%}, hard {qc['hard']:.3%} (Fine {qc['fine_share']:.0%} of those); "
          f"Masterwork base {p0:.4%}, sure at kill {cap}; own-class hours: any {h['any_easy']:.1f}/{h['any_hard']:.1f}, "
          f"Fine {h['fine']:.1f}, Masterwork {h['masterwork']:.1f}")


if __name__ == "__main__":
    main()
