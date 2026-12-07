#!/usr/bin/env python3
"""Floor 1 depth, Session D's tables (roadmap FD2, FD4, FD5; docs/superpowers/specs/2026-11-27-floor1-depth-design.md
4.2, 4.4 and 4.5): cooking on the hub fires, one feature per hunting ground, and the Town Works.

One table, generated files (never hand-edit them):
    server/data-spirebound/lib/spirebound/depth_data.lua   read by cooking.lua, ground_features.lua, works.lua
    data/item_renames_depth.json                           merged into items.xml by tools/build_server.py

Rules the check enforces (`problems()`, called by `python tools/balance.py --check`):
  - QA1: every dish belongs to a meal family, Floor 1 has a tier-2 dish, Floor 1's cooking reaches about Cooking 25
    (and balance.py keeps a Masterwork meal under a quarter of what the floor's best gear adds);
  - every dish is reachable from ingredients that drop, are fished or come from a ground feature;
  - a ground feature's reward stays under a few minutes of that ground's income (it adds variety, not a farm);
  - the Works are a gold sink: given gold is destroyed and the project size follows the active accounts.
Usage: python tools/gen_depth.py
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_LUA = ROOT / "server/data-spirebound/lib/spirebound/depth_data.lua"
OUT_JSON = ROOT / "data/item_renames_depth.json"

# ================================================================ QA1 cooking, a levelled skill with fight boosts
# Design: docs/superpowers/specs/2026-11-27-cooking-skill-design.md (Jay, Q111: "cooking should have fighting boosts
# behind it ... if it is possible to add it as a skill that can be leveled i think i would prefer it"; "make it so").
# Replaces FD4's comforts. Numbers are Claude's call, tuned in playtests.
# Stations: every fire below (hub campfires, coal basins, ovens, fireplaces, a lit Beacon bowl). Use one and the cooking
# window opens; ingredients go from the backpack to the dish in the backpack and never touch the ground (Jay, Q102).
FIRES = [1996, 1997, 2002, 2003, 2113, 2535, 2536, 2537, 2538, 2539, 2540, 2541, 2542, 30965]
FIRE_REACH = 1                     # stand next to the station (or on it) to cook

# The skill: Cooking 0-100, saved like Mastery. Level L to L+1 takes XP_BASE + XP_PER * L cooking experience.
COOK_MAX, XP_BASE, XP_PER = 100, 10, 2
TIER_LEVEL = {1: 0, 2: 20, 3: 40, 4: 60, 5: 80}      # the Cooking level each dish tier opens at
DISH_XP = {1: 3, 2: 6, 3: 10, 4: 15, 5: 22}            # experience a cooked dish gives, by tier
OUTGROWN = 20                      # a dish 20 levels below you gives no experience
BURN_AT, BURN_CLEAR = 0.20, 10     # 20% burn chance at the dish's own level, none 10 levels above it
BURN_XP_SHARE = 1 / 3              # a burnt dish still teaches a little
QUALITY = [(40, "Masterwork", 1.5), (20, "Fine", 1.25)]   # cook level above the dish's tier opening: name, effect

# Meals: one at a time, 30 minutes of play, gone on death. A feast (a dish of two or more ingredients, set out at a
# station for your party) lasts 60 minutes eaten, four servings, ten minutes by the fire, party only.
MEAL_MINUTES, FEAST_MEAL_MINUTES, FEAST_SERVINGS, FEAST_MINUTES = 30, 60, 4, 10
MEAL_TICK = 3                      # seconds between the meal's clock and mana ticks
# Meal families: effect per dish tier 1..5 (% unless noted). "Food never beats gear": balance.py checks the ceiling.
FAMILIES = {
    "hearty":   dict(name="Hearty", text="more maximum health", per=[3, 5, 7, 9, 12]),
    "spiced":   dict(name="Spiced", text="more melee and distance damage", per=[2, 3.5, 5, 6.5, 8]),
    "broth":    dict(name="Broth", text="more magic damage and faster mana", per=[2, 3.5, 5, 6.5, 8], mana=[2, 3, 4, 5, 6]),
    "ironskin": dict(name="Ironskin", text="less damage taken", per=[2, 3.5, 5, 6.5, 8]),
    "mender":   dict(name="Mender's", text="stronger healing", per=[3, 5, 7, 9, 12]),
    "keen":     dict(name="Keen", text="a higher critical hit chance", per=[1, 2, 3, 4, 5]),
    "ward_fire":   dict(name="Warding (fire)", text="less fire damage taken", per=[4, 7, 9, 12, 15]),
    "ward_ice":    dict(name="Warding (ice)", text="less ice damage taken", per=[4, 7, 9, 12, 15]),
    "ward_earth":  dict(name="Warding (earth)", text="less earth damage taken", per=[4, 7, 9, 12, 15]),
    "ward_energy": dict(name="Warding (energy)", text="less energy damage taken", per=[4, 7, 9, 12, 15]),
    "trail":    dict(name="Trail", text="faster walking", per=[10, 16, 22, 30, 40]),   # speed points
}
MEAL_CEILING_SHARE = 0.25          # a Masterwork Floor 1 meal's damage bonus stays under this share of Floor 1's best gear
TITLES = [(25, "Camp Cook"), (50, "Hearth Cook"), (100, "Master of the Hearth"), (None, "Plains Gourmet")]   # None = every Floor 1 dish

# Ingredients: item id -> (name in the game, where it comes from). Renamed placeholders say what they are.
INGREDIENTS = {
    3578: ("fish", "Hearth Minnow, from fishing"),
    7159: ("green perch", "River Perch, from fishing"),
    3579: ("salmon", "Silver Carp, from fishing"),
    901: ("Old Whiskers", "the legendary fish of Floor 1"),
    3577: ("meat", "boars, wolves, wasps and most beasts"),
    3582: ("ham", "Bristle Boars and their elders"),
    5902: ("honeycomb", "Meadow Wasps, and burnt-out nests in Waspgrass Fields"),
    3728: ("truffle", "dug where a Boar Meadow boar has rooted"),
    5678: ("turtle egg", "turtle nests on Reedmarsh's sandbars at low tide"),
    3588: ("bramble berry", "the bushes of the Bramble Run"),
    3738: ("sling herb", "Sproutlings and Hedge Hexers"),
}
RENAMED_INGREDIENTS = {   # placeholders that need a Spirebound name (the rest keep the client's own)
    901: ("Old Whiskers", "Old Whiskers", "The legendary catfish of Floor 1's waters, whiskers as long as your arm. Some say it cooks."),
    3728: ("truffle", "truffles", "A knobbly black truffle that smells of earth and rain. Cook it at a station."),
    5678: ("turtle egg", "turtle eggs", "A leathery turtle egg from a Reedmarsh sandbar. Cook it at a station."),
    3588: ("bramble berry", "bramble berries", "A dark, sweet berry from the Bramble Run."),
}

# Floor 1's dishes: recipe = the ingredients it takes (found by trying them together at a station), level = the
# Cooking level it needs, family = its meal. Tier comes from the level. hint = said plainly by an NPC (three of them).
DISHES = [
    dict(id="grilled_minnow", name="Grilled Minnow", item=13992, recipe=[3578], level=0, family="hearty", food=12),
    dict(id="seared_meat", name="Seared Meat", item=22187, recipe=[3577], level=0, family="spiced", food=15),
    dict(id="smoked_perch", name="Smoked Perch", item=14085, recipe=[7159], level=4, family="broth", food=13),
    dict(id="boar_roast", name="Boar Roast", item=12310, recipe=[3582], level=6, family="ironskin", food=30),
    dict(id="roast_truffle", name="Roast Truffle", item=3724, recipe=[3728], level=10, family="keen", food=8),
    dict(id="baked_turtle_egg", name="Baked Turtle Egg", item=10453, recipe=[5678], level=12, family="trail", food=10),
    dict(id="carp_steak", name="Carp Steak", item=10219, recipe=[3579], level=15, family="mender", food=18),
    dict(id="honey_glazed_ham", name="Honey-Glazed Ham", item=31560, recipe=[3582, 5902], level=20, family="hearty", food=35),
    dict(id="hunters_roast", name="Hunter's Roast", item=3583, recipe=[3582, 3728], level=22, family="spiced", food=40),
    dict(id="herb_crusted_perch", name="Herb-Crusted Perch", item=3602, recipe=[7159, 3738], level=24, family="broth", food=25,
         hint="Smoke a perch and press a sling herb into it at the fire, both together. A mage's supper."),
    dict(id="truffle_omelette", name="Truffle Omelette", item=17820, recipe=[5678, 3728], level=26, family="ironskin", food=20,
         hint="A turtle egg and a truffle, cooked together. Skin like bark for half an hour."),
    dict(id="bramble_tart", name="Bramble Tart", item=6393, recipe=[5678, 3588], level=28, family="ward_earth", food=20,
         hint="A turtle egg with a handful of bramble berries, baked together. Thorns and poison bite less after it."),
    dict(id="whiskers_pie", name="Whiskers Pie", item=16103, recipe=[901, 3577], level=30, family="ward_fire", food=40),
]
DISH_SELL = 0.1    # NPCs pay a tenth of what the ingredients would fetch (design: "NPCs buy dishes only for little")


def tier_of(level):
    return max(t for t, lv in TIER_LEVEL.items() if level >= lv)


def dish_desc(d):
    f = FAMILIES[d["family"]]
    names = " and ".join(INGREDIENTS[i][0] for i in d["recipe"])
    return f"{f['name']} meal (Cooking {d['level']}): {names}, cooked at a station. Eat it for {f['text']} for {MEAL_MINUTES} minutes of play."


# ================================================================ FD2 one feature per ground (design 4.2)
# id = ground id (the "Ground lore" row on the Discoveries page). gold = minutes of that ground's solo income a reward
# pays (data/economy_rewards.csv), kept small so no feature becomes a farm (the check caps it). Map spots: maps/floor1_features.py.
FEATURES = [
    dict(id="starter_west", name="The Ratcatcher's Bell", bell=dict(cooldown=1200, rats=12, monster="Field Rat", seconds=60)),
    dict(id="starter_east", name="The night lilies", lilies=dict(toads=2, monster="Hopper Toad", luck=3)),
    dict(id="starter_south", name="Seedlings", seedling=dict(chance=0.35, grow=120, elder="Elder Sproutling", item=3737,
                                                     # NF3 (lead's call, Jay can veto): at most 3 elders at once; one nobody
                                                     # fights for 10 minutes withers
                                                     max_elders=3, wither=600)),
    dict(id="wasp_fields", name="The wasp nests", nests=dict(regrow=600, wasps=3, monster="Meadow Wasp", queen="Nest Queen", honey=2)),
    dict(id="boar_meadow", name="Truffles", truffles=dict(every=20, chance=0.12, root=8, lasts=180, item=6482)),
    dict(id="burrow_hills", name="The mole tunnels", moles=dict(collapse=60, closed=5708)),
    dict(id="wolf_copse", name="The Howling Stone", howl=dict(cooldown=600, ground_gap=120, night_extra=3, monster="Meadow Wolf", stay=180)),
    dict(id="reed_marsh", name="The tide", tide=dict(every=1800, low=600, nests=3, eggs=2, sand=104, nest_item=14759,
                                                     chest_item=2472, chest_gold_min=4)),
    dict(id="thornsnap_hollow", name="The vine walls", vines=dict(every=1200, share=0.5, vine=3696)),
    dict(id="shard_fields", name="The chimes", chimes=dict(wind=180, cache_gold_min=6, shard_chance=0.3)),
    dict(id="bandit_road", name="The wanted poster", poster=dict(every=3600, stays=3000, monster="Bandit Lieutenant",
                                                                 badge=9218, bounty_min=8)),
    dict(id="old_quarry", name="The lift", lift=dict()),
    dict(id="apex_watchtower", name="The signal fire", signal=dict(hold=180, wave_every=30, wave=3, monster="Stonehorn Ram",
                                                                    burns=1200, gold_bonus=0.10)),
    dict(id="bramble_run", name="Bramble berries", berries=dict(rouse=0.15, monster="Thornsnap")),
    dict(id="smugglers_ridge", name="The contraband stashes", stash=dict(every=3600, glint=60, gold_min=5, guards=2,
                                                                         monster="Road Bandit")),
    dict(id="fallen_bastion", name="The old ballista", ballista=dict(cooldown=120, reach=12, dmg=(60, 120))),
]
FEATURE_GOLD_CAP_MIN = 10        # no feature reward pays more than ten minutes of its ground's solo income
BADGE = (9218, "Lieutenant's Badge", "Lieutenant's Badges", "A bandit lieutenant's tin badge. The wanted poster on the Bandit Road pays for it.")

# ================================================================ FD5 the Town Works (design 4.5)
# Size follows the accounts active in the last week so a project fills in about three to five days: each active account
# is expected to give about PER_ACCOUNT_DAY gold a day (about 15 minutes of a mid-Floor 1 hunter's coins), and a project
# wants FILL_DAYS of that. Given gold is destroyed (a sink). One account may give at most DAILY_CAP of a project a day.
WORKS = [
    dict(id="bridge", name="The River Bridge", title="Bridgewright",
         done="The broken bridge south of the Fisher's Huts is rebuilt: a short way across the river to the marsh side."),
    dict(id="lanterns", name="The Road Lanterns", title="Lamplighter",
         done="The lamp posts on the road to Millcross are lit."),
    dict(id="camp", name="The Stair Camp", title="Campmaster",
         done="The Stair Camp stands at the foot of the labyrinth: a fire to cook on, a healer's shrine and a supply crate."),
    dict(id="keepgate", name="The Watchtower Gate", title="Stairwright",
         done="The fallen north gate of the Old Watchtower's keep is cleared: a second way into the keep."),
    dict(id="garden", name="The Monument Garden", title="Gardener",
         done="Flower beds and benches round the Monument, and a plaque with every giver's name."),
]
PER_ACCOUNT_DAY = 1000
FILL_DAYS = 4
STEP = [1.0, 1.2, 1.4, 1.6, 1.8]      # later projects are a little bigger
MIN_SIZE = 20000                       # never smaller than this (five testers still need a few days)
DAILY_CAP = 0.25                       # one account gives at most a quarter of a project a day
CAMP_POTIONS = (266, 10)               # the Stair Camp's supply crate: ten health potions at the shop price

# ================================================================ helpers
def lua(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if v is None:
        return "nil"
    if isinstance(v, (int, float)):
        return repr(v)
    if isinstance(v, str):
        return '"' + v.replace("\\", "\\\\").replace('"', '\\"') + '"'
    if isinstance(v, (list, tuple)):
        return "{ " + ", ".join(lua(x) for x in v) + " }"
    if isinstance(v, dict):
        return "{ " + ", ".join(f"{k} = {lua(x)}" for k, x in v.items()) + " }"
    raise TypeError(v)


def solo_gold():
    out = {}
    for r in csv.DictReader(open(ROOT / "data/economy_rewards.csv", encoding="utf-8")):
        if r["kind"] == "solo":
            out[r["id"]] = float(r["per_person_gold_h"])
    return out


def build():
    L = ["-- Generated by tools/gen_depth.py: edit the tables there, not this file.",
         "SpireDepthData = SpireDepthData or {}",
         "SpireDepthData.cooking = {",
         f"\tfires = {lua(FIRES)}, reach = {FIRE_REACH}, tick = {MEAL_TICK},",
         f"\tmax = {COOK_MAX}, xpBase = {XP_BASE}, xpPer = {XP_PER}, outgrown = {OUTGROWN}, burnAt = {BURN_AT}, burnClear = {BURN_CLEAR}, burnXp = {BURN_XP_SHARE:.4f},",
         "\ttierLevel = { " + ", ".join(f"[{t}] = {lv}" for t, lv in TIER_LEVEL.items()) + " },",
         "\tdishXp = { " + ", ".join(f"[{t}] = {x}" for t, x in DISH_XP.items()) + " },",
         "\tquality = { " + ", ".join(f"{{ above = {a_}, name = {lua(n)}, mult = {m} }}" for a_, n, m in QUALITY) + " },",
         f"\tmealMinutes = {MEAL_MINUTES}, feastMealMinutes = {FEAST_MEAL_MINUTES}, feastServings = {FEAST_SERVINGS}, feastMinutes = {FEAST_MINUTES},",
         "\ttitles = { " + ", ".join(f"{{ {lua(n)}, {lua(t)} }}" for n, t in TITLES) + " },",
         "\tfamilies = {"]
    for k, f in FAMILIES.items():
        row = dict(name=f["name"], text=f["text"], per=f["per"])
        if f.get("mana"):
            row["mana"] = f["mana"]
        L.append(f"\t\t{k} = {lua(row)},")
    L.append("\t},")
    L.append("\tingredients = {")
    L += [f"\t\t[{iid}] = {lua(dict(name=n, from_=w)).replace('from_', 'from')}," for iid, (n, w) in INGREDIENTS.items()]
    L.append("\t},")
    L.append("\tdishes = {")
    for d in DISHES:
        row = {k: d[k] for k in ("id", "name", "item", "recipe", "level", "family", "food")}
        row["tier"] = tier_of(d["level"])
        if d.get("hint"):
            row["hint"] = d["hint"]
        L.append(f"\t\t{lua(row)},")
    L.append("\t},")
    L.append("}")
    gold = solo_gold()
    gold["apex_watchtower"] = gold.get("old_quarry", 10000)
    L.append("SpireDepthData.features = {")
    for f in FEATURES:
        row = dict(f)
        for key, sub in f.items():
            if isinstance(sub, dict):
                sub = dict(sub)
                for k in list(sub):
                    if k.endswith("_min"):      # minutes of the ground's income -> gold
                        sub[k[:-4]] = int(round(gold[f["id"]] * sub.pop(k) / 60 / 10) * 10)
                row[key] = sub
        L.append(f"	{lua(row)},")
    L.append("}")
    L.append("SpireDepthData.works = {")
    L.append(f"	perAccountDay = {PER_ACCOUNT_DAY}, fillDays = {FILL_DAYS}, minSize = {MIN_SIZE}, dailyCap = {DAILY_CAP},")
    L.append(f"	step = {lua(STEP)}, campPotions = {lua(list(CAMP_POTIONS))},")
    L.append("	projects = {")
    L += [f"		{lua(w)}," for w in WORKS]
    L.append("	},")
    L.append("}")
    OUT_LUA.write_bytes(("\n".join(L) + "\n").encode("utf-8"))
    renames = {}
    for iid, (n, p, desc) in RENAMED_INGREDIENTS.items():
        renames[str(iid)] = dict(name=n, plural=p, description=desc)
    for d in DISHES:
        assert str(d["item"]) not in renames, f"item {d['item']} used twice"
        renames[str(d["item"])] = dict(name=d["name"], plural=d["name"] + ("" if d["name"].endswith("s") else "s"),
                                       description=dish_desc(d))
    renames[str(BADGE[0])] = dict(name=BADGE[1], plural=BADGE[2], description=BADGE[3])
    OUT_JSON.write_bytes((json.dumps(renames, indent=1) + "\n").encode("utf-8"))
    return renames


def problems():
    out = []
    items = [d["item"] for d in DISHES]
    if len(set(items)) != len(items):
        out.append("cooking: two dishes share an item")
    if not 10 <= len(DISHES) <= 15:
        out.append(f"cooking: {len(DISHES)} dishes, the design says about twelve per floor")
    recipes = [tuple(sorted(d["recipe"])) for d in DISHES]
    if len(set(recipes)) != len(recipes):
        out.append("cooking: two dishes share a recipe")
    for d in DISHES:
        if d["family"] not in FAMILIES:
            out.append(f"cooking: {d['name']} has no meal family")
        if not 1 <= len(d["recipe"]) <= 3 or any(i not in INGREDIENTS for i in d["recipe"]):
            out.append(f"cooking: {d['name']} needs one to three known ingredients")
    if not any(tier_of(d["level"]) == 2 for d in DISHES):
        out.append("cooking: Floor 1 needs a tier-2 dish (design 7: a fresh cook unlocks one)")
    if sum(1 for d in DISHES if d.get("hint")) != 3:
        out.append("cooking: the design wants three dishes an NPC hints at")
    # Floor 1 cooks reach about Cooking 25 by cooking what they hunt: about 300 dishes, most of them tier 1
    xp, lvl = 300 * DISH_XP[1] * 0.8 + 300 * DISH_XP[2] * 0.2, 0
    while lvl < COOK_MAX and xp >= XP_BASE + XP_PER * lvl:
        xp -= XP_BASE + XP_PER * lvl
        lvl += 1
    if not 20 <= lvl <= 32:
        out.append(f"cooking: 300 Floor 1 dishes reach Cooking {lvl}, the design says about 25")
    if len(WORKS) != 5 or len(STEP) != len(WORKS):
        out.append("works: the design has five projects, each with a size step")
    for n in (5, 50, 500):
        days = max(MIN_SIZE, n * PER_ACCOUNT_DAY * FILL_DAYS) / (n * PER_ACCOUNT_DAY)
        if n >= 20 and not 3 <= days <= 5:
            out.append(f"works: with {n} active accounts the first project takes {days:.1f} days, the design says 3 to 5")
    gids = [f["id"] for f in FEATURES]
    if len(set(gids)) != len(gids):
        out.append("features: a ground has two features")
    for f in FEATURES:
        for sub in f.values():
            if isinstance(sub, dict):
                for k, v in sub.items():
                    if k.endswith("_min") and v > FEATURE_GOLD_CAP_MIN:
                        out.append(f"features: {f['name']} pays {v} minutes of income, the cap is {FEATURE_GOLD_CAP_MIN}")
    return out


if __name__ == "__main__":
    r = build()
    print(f"wrote {OUT_LUA.name} ({len(DISHES)} dishes) and {OUT_JSON.name} ({len(r)} renamed items)")
    p = problems()
    if p:
        print("PROBLEMS:\n" + "\n".join(p))
