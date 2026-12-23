#!/usr/bin/env python3
"""Rewards worth keeping on Floor 1 (design: docs/superpowers/specs/2026-12-07-rewards-worth-keeping-design.md).

One table for four things, read by the other generators (never hand-edit their output):
  * ARMOUR_LOOT  ordinary Tibia armour that Floor 1's fitting monsters, elites and bosses drop (merged into
                 tools/gen_monsters.py's loot by merge_loot, so tools/gen_economy.py counts it too);
  * EXTRA_LOOT   two or three fitting extra lines for the monsters whose tables were one line or none;
  * PRICES       what Trader Osric pays for the new drops (tools/junk_prices.py reads it);
  * BOSS         the Gate Hound's and the Axe-Lord's own rewards, each with a limit on bad luck;
  * QUESTS       one thing to keep for every Floor 1 quest and story chapter that paid only gold and experience;
  * KEEPSAKES / AURAS  the new house keepsakes and auras those rewards hand out.
tools/gen_rewards.py writes the Lua the game reads (scripts/spirebound/reward_data.lua) and checks the rules.
"""
from __future__ import annotations

# ---------------------------------------------------------------- the armour ladder (Claude's call, Jay can veto)
# Ordinary Tibia pieces keep their Tibia names (Jay, Q85). Only pieces any class may wear: Tibia's "knight and paladin
# only" pieces (golden, crown, knight, magic plate) stay on the floors above, where tools/gen_monsters.py GEAR already
# drops them. Nothing here beats a class armour at tier 5 (Hearthward Mail 15, the robes 12): noble armor (11) is the
# strongest body piece and comes only from elites and hidden beasts.
# Animals drop no plate: wolves and boars give fur pieces, the snapper a shell shield, the thorn elite leafy legs.
# Bandits, ruin guards and the labyrinth's garrison carry the metal. (item id, chance per 100,000, max count)
SOLDIER_HELMET, VIKING_HELMET, IRON_HELMET, STEEL_HELMET, WARRIOR_HELMET, DARK_HELMET = 3375, 3367, 3353, 3351, 3369, 3384
FUR_CAP, MYSTIC_TURBAN = 7458, 3574
PLATE_ARMOR, NOBLE_ARMOR, MAMMOTH_CAPE = 3357, 3380, 7463
CHAIN_LEGS, STUDDED_LEGS, PLATE_LEGS, ELVEN_LEGS = 3558, 3362, 3557, 3401
LEATHER_BOOTS, FUR_BOOTS = 3552, 7457
COPPER_SHIELD, PLATE_SHIELD, VIKING_SHIELD, BATTLE_SHIELD, DWARVEN_SHIELD, TORTOISE_SHIELD = 3430, 3410, 3431, 3413, 3425, 6131

ARMOUR_LOOT = {
    # levels 9-20: the animal grounds' elites and hidden beasts (fur, shell, leaves)
    "Old Bristleback": [(FUR_BOOTS, 4000, 1), (FUR_CAP, 4000, 1)],
    "Grey Alpha": [(FUR_CAP, 1500, 1)],
    "Moonhowl": [(FUR_CAP, 5000, 1), (MAMMOTH_CAPE, 2500, 1)],
    "Mossback Snapper": [(VIKING_SHIELD, 6000, 1), (TORTOISE_SHIELD, 3000, 1)],
    "Blackthorn": [(ELVEN_LEGS, 4000, 1)],
    "Hollowfang": [(MAMMOTH_CAPE, 25000, 1)],
    "Briar Mother": [(ELVEN_LEGS, 30000, 1)],
    "Old Tusk": [(FUR_BOOTS, 30000, 1)],
    # levels 19-27: the bandits
    "Road Bandit": [(SOLDIER_HELMET, 1200, 1), (CHAIN_LEGS, 1500, 1), (COPPER_SHIELD, 900, 1)],
    "Bandit Crossbowman": [(VIKING_HELMET, 1200, 1), (STUDDED_LEGS, 2000, 1), (LEATHER_BOOTS, 2000, 1)],
    "Hedge Hexer": [(MYSTIC_TURBAN, 1500, 1)],
    "Bandit Captain": [(IRON_HELMET, 3000, 1), (PLATE_LEGS, 2500, 1), (BATTLE_SHIELD, 2000, 1), (PLATE_ARMOR, 800, 1)],
    "Bandit Lieutenant": [(PLATE_ARMOR, 12000, 1), (STEEL_HELMET, 8000, 1)],
    "The Paymaster": [(STEEL_HELMET, 15000, 1), (DWARVEN_SHIELD, 12000, 1)],
    "Ironpurse": [(NOBLE_ARMOR, 15000, 1)],
    # levels 23-35: the ruin guards, the labyrinth's garrison and its bosses
    "Ruin Sentinel": [(PLATE_SHIELD, 1500, 1), (PLATE_LEGS, 1000, 1), (STEEL_HELMET, 300, 1), (PLATE_ARMOR, 300, 1)],
    "Ruin Archer": [(IRON_HELMET, 900, 1), (CHAIN_LEGS, 1000, 1)],
    "Stairwarden": [(PLATE_ARMOR, 1500, 1), (PLATE_LEGS, 2000, 1), (STEEL_HELMET, 1500, 1), (DWARVEN_SHIELD, 1200, 1)],
    "Granite Warden": [(PLATE_ARMOR, 15000, 1), (STEEL_HELMET, 12000, 1), (DWARVEN_SHIELD, 10000, 1), (NOBLE_ARMOR, 2500, 1)],
    "The Unfinished": [(NOBLE_ARMOR, 20000, 1), (WARRIOR_HELMET, 25000, 1)],
    "Drowned Warden": [(DARK_HELMET, 20000, 1), (PLATE_LEGS, 40000, 1)],
    "Axe-Lord of the Stair": [(PLATE_ARMOR, 25000, 1), (STEEL_HELMET, 25000, 1)],
}

# ---------------------------------------------------------------- thin tables (inventory section 8)
# Cheap, fitting extra lines; small game stays almost worthless so it never becomes a farm (Q94).
ARMOUR_IDS = {i for rows in ARMOUR_LOOT.values() for i, _c, _m in rows}
EXTRA_LOOT = {
    "Meadow Hare": [(3595, 20000, 1), (12172, 1500, 1)],          # carrot, rabbit's foot
    "Dapple Fawn": [(10297, 2000, 1), (3595, 15000, 1)],          # antlers, carrot
    "Acorn Squirrel": [(10296, 30000, 2), (836, 10000, 1)],       # acorn, walnut
    "Hopper Toad": [(30975, 8000, 1), (3723, 8000, 1)],           # bunch of reed, white mushroom
    "Sproutling": [(3129, 8000, 1), (647, 5000, 1)],              # leaves (3129: 10195 is a plant on the map and cannot be taken), seeds
    "Meadow Wolf": [(3012, 500, 1), (3582, 8000, 1)],             # wolf tooth chain, ham
    "Field Shardling": [(16124, 5000, 1), (9057, 400, 1)],        # blue crystal splinter, small topaz
    "Thornsnap": [(9643, 6000, 1), (10300, 3000, 1)],             # thorn, carniphila seeds
}

# What Trader Osric pays (close to Tibia's NPC prices, lower for the rare pieces so a lucky drop is worth selling to a
# player, not an NPC; never more than any NPC charges for the same item). Claude's call, Jay can veto.
PRICES = {
    SOLDIER_HELMET: ("soldier helmet", 16), VIKING_HELMET: ("viking helmet", 66), IRON_HELMET: ("iron helmet", 150),
    WARRIOR_HELMET: ("warrior helmet", 1000), DARK_HELMET: ("dark helmet", 250), FUR_CAP: ("fur cap", 100),
    MYSTIC_TURBAN: ("mystic turban", 150), NOBLE_ARMOR: ("noble armor", 900), MAMMOTH_CAPE: ("mammoth fur cape", 300),
    CHAIN_LEGS: ("chain legs", 25), STUDDED_LEGS: ("studded legs", 15), PLATE_LEGS: ("plate legs", 115),
    ELVEN_LEGS: ("elven legs", 300), LEATHER_BOOTS: ("leather boots", 1), FUR_BOOTS: ("fur boots", 200),
    COPPER_SHIELD: ("copper shield", 50), PLATE_SHIELD: ("plate shield", 45), VIKING_SHIELD: ("viking shield", 85),
    BATTLE_SHIELD: ("battle shield", 95), DWARVEN_SHIELD: ("dwarven shield", 100), TORTOISE_SHIELD: ("tortoise shield", 150),
    3595: ("carrot", 1), 12172: ("rabbit's foot", 50), 10297: ("antlers", 50), 10296: ("acorn", 10), 836: ("walnut", 1),
    3723: ("white mushroom", 2), 3129: ("some leaves", 5), 647: ("seeds", 5), 16124: ("blue crystal splinter", 15),
    9057: ("small topaz", 200), 9643: ("thorn", 10), 10300: ("carniphila seeds", 30),
}
# a ground's armour may add at most this share to what its coins pay an hour (the "gold fountain" guard, Claude's call)
ARMOUR_GOLD_SHARE = 0.12


def merge_loot(monsters):
    """Called by tools/gen_monsters.py right after its MONSTERS table: adds the rows above (never twice)."""
    for table in (ARMOUR_LOOT, EXTRA_LOOT):
        for name, rows in table.items():
            loot = monsters[name].setdefault("loot", [])
            have = {i for i, _c, _m in loot}
            loot.extend(r for r in rows if r[0] not in have)
    return monsters


# ---------------------------------------------------------------- boss rewards (Claude's calls, Jay can veto)
# Each credited fighter rolls each row once per kill. The chance grows with every kill that missed it and is certain
# at `cap` (the same rule as Masterwork: chance = base * (1 + k / cap)). kind: "item" (a tradeable named item, house
# decoration or keepsake: it can drop again and be sold to another player), "aura" (the character keeps it; no roll
# once owned), "shield" (the one sidegrade). Placeholders stand in for the pictures until Jay approves the art.
BOSS = {
    # field boss, back 10 minutes after each kill, 3 or more players: about four kills an hour for a group
    "Gate Hound": [
        dict(id="gate_hound_pelt", kind="item", base=0.04, cap=28),
        dict(id="pass_chain_link", kind="item", base=0.02, cap=50),
        dict(id="embers_of_the_pass", kind="aura", base=0.008, cap=100),
    ],
    # floor boss, a raid; the private hall takes a party once every 20 hours
    "Axe-Lord of the Stair": [
        dict(id="vanes_broken_haft", kind="item", base=0.30, cap=5),
        dict(id="vanes_signet", kind="item", base=0.12, cap=12),
        dict(id="rearguards_oath", kind="aura", base=0.05, cap=24),
        dict(id="rearguard_shield", kind="shield", base=0.10, cap=12),
    ],
}

# The one sidegrade (Claude's call): the floor's best shield drop is defense 26 (dwarven, tortoise). The Rearguard
# Shield blocks a little less and adds a little armour: the same strength, a different feel. Placeholder: dark shield.
SIDEGRADE = dict(id="rearguard_shield", name="Rearguard Shield", item=3421, defense=24, armor=2,
                 text="Aldric Vane's own shield, notched forty-one times along the rim. It blocks less than a dwarven "
                      "shield and turns a little of every blow.")
BEST_SHIELD = 26  # dwarven or tortoise shield, the best Floor 1 drop

# Named items (item = a spare Tibia item of its own, used nowhere else in our game, drawn in the client with our icon:
# art/items/install.json, FB6; the haft and the shield still share nothing, so they kept theirs; text = the look line)
ITEMS = {
    "gate_hound_pelt": dict(name="Gate Hound Pelt", item=26117, deco=True,
                            text="The singed pelt of the Gate Hound, still warm at the edges. A trophy for a house floor."),
    "pass_chain_link": dict(name="Pass-Chain Link", item=9115, deco=True,
                            text="A link of the chain that held the Gate Hound at the Pass. It was forged to hold the "
                                 "hound in, not to keep climbers out."),
    "vanes_broken_haft": dict(name="Vane's Broken Haft", item=3119, deco=True,
                              text="The haft of the Axe-Lord's first axe, snapped in the last phase of the fight. A trophy "
                                   "for a house wall."),
    "vanes_signet": dict(name="Vane's Signet", item=7924, deco=True,
                         text="The signet of Captain Aldric Vane. Inside the band, forty-one small notches; one is "
                              "scratched out."),
}

AURAS = {   # effect = the engine constant and its number if this engine lacks the name
    "embers_of_the_pass": dict(name="Embers of the Pass", every=3, effects=[("CONST_ME_FIREATTACK", 5)]),
    "rearguards_oath": dict(name="Rearguard's Oath", every=4, effects=[("CONST_ME_HOLYDAMAGE", 40), ("CONST_ME_YELLOW_RINGS", 33)]),
    "shardlight": dict(name="Shardlight", every=3, effects=[("CONST_ME_ENERGYHIT", 12)]),
    "watchfire": dict(name="Watchfire", every=4, effects=[("CONST_ME_FIREWORK_YELLOW", 30)]),
}

# ---------------------------------------------------------------- quests (Claude's calls, Jay can veto)
# One thing to keep for each quest and story chapter that paid only gold and experience (inventory section 8). Quests
# that already give a title, an addon, gear or a keepsake keep what they have. kinds: keepsake (a house keepsake, once
# per character), title, aura, item (an ordinary Tibia item, kept by its Tibia name).
QUESTS = {
    "t1_1": dict(kind="title", title="Blooded"),                                          # First Blood
    "q1_1": dict(kind="keepsake", id="millcross_stew_pot"),                               # Bread for the Road
    "q1_4": dict(kind="keepsake", id="empty_wasp_comb"),                                  # Wasp Nest
    "q1_5": dict(kind="item", item=FUR_CAP, name="fur cap"),                              # Pelts for the Hall
    "q1_iron1": dict(kind="keepsake", id="mole_claw_rivet"),                              # Iron for the Stair (1 of 2)
    "q1_2": dict(kind="item", item=SOLDIER_HELMET, name="soldier helmet"),                # The Lost Patrol
    "q1_2b": dict(kind="keepsake", id="teodrics_whistle"),                                # The Last of the Patrol
    "s1_1": dict(kind="keepsake", id="corwins_lucky_float"),                              # Snapper Season
    "s1_2": dict(kind="keepsake", id="stuffed_burrow_mole"),                              # Mole Hills
    "s1_3": dict(kind="keepsake", id="alphas_grey_pelt"),                                 # The Alpha
    "s1_4": dict(kind="aura", id="shardlight"),                                           # Shard Hunt
    "p1_sluice": dict(kind="keepsake", id="sluice_keepers_seal"),                         # The Old Sluice
    "k1_stairkey": dict(kind="title", title="Keybearer"),                                 # The Stair Key
    "fc1": dict(kind="keepsake", id="monument_rubbing"),                                  # First Climb 1
    "fc2": dict(kind="title", title="Trail-Reader"),                                      # First Climb 2
    "fc3": dict(kind="keepsake", id="agnas_flour_scoop"),                                 # First Climb 3
    "fc5": dict(kind="keepsake", id="pay_chest_lock"),                                    # First Climb 5
    "fc6": dict(kind="aura", id="watchfire"),                                             # First Climb 6
    "fc7": dict(kind="keepsake", id="rearguards_inkwell"),                                # First Climb 7
}
# (First Climb 4 already gives a keepsake by the player's choice; chapter 8 gives a title and the perk.)

KEEPSAKES = {   # item = a spare Tibia item of its own drawn with our icon (art/items/install.json), or Tibia's own for an ordinary thing
    # (the whistle, the lock, the inkwell, the rubbing and the scoop are ordinary things: they keep Tibia's own item, Q85)
    "millcross_stew_pot": dict(name="Millcross Stew Pot", item=7932,
                               text="Miller Agna's spare stew pot. The climbers ate from it for a week."),
    "empty_wasp_comb": dict(name="Empty Wasp Comb", item=8760,
                            text="A wasp comb from the fields north of the gate, empty and quiet at last."),
    "mole_claw_rivet": dict(name="Mole-Claw Rivet", item=9154,
                            text="A rivet made from a burrow mole's claw. The Hall's armourer swears they never rust."),
    "teodrics_whistle": dict(name="Teodric's Watch Whistle", item=12602,
                             text="Patrolman Teodric's whistle. He blew it every night in the cellar, in case anyone came."),
    "corwins_lucky_float": dict(name="Corwin's Lucky Float", item=8759,
                                text="A cork float from Fisher Corwin's best net. He says it has never come back empty."),
    "stuffed_burrow_mole": dict(name="Stuffed Burrow Mole", item=10294,
                                text="Miller Agna stuffed the biggest mole from the grain road and gave it to you. It "
                                     "looks surprised."),
    "alphas_grey_pelt": dict(name="Alpha's Grey Pelt", item=4832,
                             text="The grey pelt of a pack leader from Wolf Copse, cured at the Hunters' Hall."),
    "sluice_keepers_seal": dict(name="Sluice-Keeper's Seal", item=9041,
                                text="A bronze seal from the strongbox under the old sluice. The builders stamped every "
                                     "barge with it."),
    "monument_rubbing": dict(name="Monument Rubbing", item=2815,
                             text="A charcoal rubbing of the Monument's scraped top rows. Almost a name, here and there."),
    "agnas_flour_scoop": dict(name="Agna's Flour Scoop", item=3468,
                              text="The scoop the miller's girl used to fill the First Climb's bread sacks."),
    "pay_chest_lock": dict(name="Pay Chest Lock", item=29992,
                           text="A lock the bandits cut from a chest they thought was Vane's. It held only rocks."),
    "rearguards_inkwell": dict(name="Rearguard's Inkwell", item=3509,
                               text="The dry inkwell from Aldric Vane's field desk. He wrote one letter with it, and never "
                                    "sent it."),
}


def pity_wait(base, cap):
    """Expected kills to the first drop under the growing chance (kills counted since the last one)."""
    alive, expect = 1.0, 0.0
    for k in range(cap):
        p = min(1.0, base * (1 + k / cap))
        expect += alive * p * (k + 1)
        alive *= 1 - p
    return expect + alive * cap


def gold_share_problems(rows, gold_per_hour, armour_per_hour):
    """rows: ground ids; returns the grounds whose armour pays more than ARMOUR_GOLD_SHARE of their coins."""
    out = []
    for g in rows:
        if gold_per_hour[g] and armour_per_hour[g] > ARMOUR_GOLD_SHARE * gold_per_hour[g]:
            out.append(f"{g}: armour drops pay {armour_per_hour[g]:.0f} gold an hour to NPCs, more than "
                       f"{ARMOUR_GOLD_SHARE:.0%} of its {gold_per_hour[g]:.0f} coins an hour")
    return out
