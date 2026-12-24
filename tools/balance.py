#!/usr/bin/env python3
"""Spirebound balance tables for the real 10-floor game (roadmap R10, REVIEW 2.8 / 6.1 / 3.7 / 3.12).

ONE place for the per-floor targets. tools/gen_monsters.py reads them (floor 2-10 experience and coin drops are scaled
from them) and the hunting tasks are generated from them, so the game and the model can't disagree.

    python tools/balance.py            -> writes BALANCE.md, data/balance_floors.csv and lib/spirebound/tasks_floors.lua (every floor's tasks)
    python tools/balance.py --check    -> the same, and exits with an error on any bad number (run on GitHub too)
    python tools/balance.py --selftest -> proves the check really fails on a bad price

The model (Claude's call, Jay can veto): a hunter at the middle level of the floor's band, damage per second 4 + level,
8 seconds to reach the next monster, at most 300 kills an hour; experience stages from server/core-overrides/stages.lua.
Floor 1 has its own detailed model (tools/gen_economy.py, ECONOMY.md); here it is one row so the curve can be checked.
"""
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------- targets (one row per floor)
# hours: hand-hunting hours to climb the floor's level band; gold: gross coins per hour at the middle level
# (before supplies). Floor 1 comes from ECONOMY.md (about 9.5 model hours to level 35, about 7k gold/h at the top).
TARGETS = {
    1: dict(hours=12, gold=7000),
    2: dict(hours=16, gold=11000),   # HL8: Q149 (assumed), Floor 2 lasts 16-20 hours of real play
    3: dict(hours=16, gold=14000),
    4: dict(hours=18, gold=18000),
    5: dict(hours=22, gold=22000),
    6: dict(hours=26, gold=27000),
    7: dict(hours=30, gold=32000),
    8: dict(hours=35, gold=38000),
    9: dict(hours=40, gold=44000),
    10: dict(hours=45, gold=50000),
}
# CR6: the floors players can reach this season. The reward generator's gold-fountain guard prices Floor 1's drops at
# the best price any shop on these floors pays (tools/gen_rewards.py). The work that opens the next floor adds it here
# first, so a shop up there that pays more for a Floor 1 drop is caught before it goes live (gen_rewards.py --check
# also names, as a warning, what opening the next floor would break). Floor 3 added 2026-12-21 (CR6b): it can open this
# season once the Crowned Aurochs falls, and its outfitter no longer out-pays Floor 1 for plate armour and the steel helmet.
OPEN_FLOORS = (1, 2, 3)
SUPPLY_MAX_SHARE = 0.6        # supplies may eat at most 60% of the coins (else hunting there is a loss)
# Jay, 2026-12-24 ("approve pt3-nf2-nr6-numbers-2026-12-24"; docs/reviews/2026-12-24-pt3-nf2-nr6-numbers.md):
# - a careful solo Arcanist or Mystic, carrying potions, dies at most SOLO_CASTER_DEATHS_H times an hour on a hunting
#   ground at its lowest posted level. CASTER_DEATHS holds the night runs' measurements that count (a tester with the
#   class fixes, potions bought, at the ground's lowest posted level, at least a quarter of an hour on the ground); the
#   check fails a ground over the limit. Runs with known tester faults (the 6 December runs) are not entered.
# - Burrow Hills is Floor 1's fast ground on purpose: about 1.5 times the levelling ladder's experience for an
#   efficient test character (82,500 an hour at level 13 against the model's 53,400, 2026-11-28), about the plan at a
#   real player's pace. FAST_GROUNDS keeps the note; the ladder check in tools/gen_economy.py still holds its model.
SOLO_CASTER_DEATHS_H = 1.0
CASTER_DEATHS = [
    # (ground id, class, level at the ground, hours on it, deaths, date, night run) -- NF2's level 11 stretch goes here
]
FAST_GROUNDS = {"burrow_hills": "Floor 1's fast ground (Jay accepted 2026-12-24): about 1.5x the ladder for an efficient hunter"}


def caster_death_problems(rows=None, camps=None):
    """The careful solo caster's limit: each measurement at a ground's lowest posted level, over the limit, fails."""
    rows = CASTER_DEATHS if rows is None else rows
    out = []
    for ground, voc, level, hours, deaths, date, run in rows:
        lo = (camps or {}).get(ground)
        if lo is not None and level > lo + 1:
            continue                                 # measured above the ground's lowest posted level: not this limit
        if hours >= 0.25 and deaths / hours > SOLO_CASTER_DEATHS_H:
            out.append(f"{ground}: a solo {voc} at level {level} died {deaths / hours:.1f} times an hour ({date}, {run}); "
                       f"the limit is {SOLO_CASTER_DEATHS_H:g} (Jay, 2026-12-24)")
    return out
TASK_GOLD_SHARE = 0.3         # a hunting task pays at most 30% of what the hunting time it takes earns on its floor
TASK_POINTS = {"camp": 1, "elite": 2, "apex": 3}
# Jay, 2026-12-23 ("Yes they should pay xp as well"; earlier: testers take tasks because "they give more xp per hour"):
# a hunting task's hand-in pays a fifth of the base experience of the kills it asked for, times the climber's stage at
# hand-in (lib/spirebound/tasks.lua), so hunting with a task earns 20% more experience an hour than without. The guard:
# a climber who only ever hunts with tasks still takes at least TASK_CLIMB_FLOOR of each floor's planned hours.
# (Claude's call, Jay can veto: Q in QUESTIONS.md.)
TASK_XP_SHARE = 0.2
# Jay, 2026-12-23 (Q170): "the first 3 tasks you completed were called daily tasks, and they gave a huge chunk of xp.
# every task after the dailies just gave you a scaled amount of xp like you explained"; "yes, three dailies total. one
# at 100, two at 70". Per character, per day (the day turns at the 10:00 server save), counted at hand-in: the first
# hand-in pays 100% of its kills' base experience, the second and third 70%, every later one TASK_XP_SHARE.
TASK_DAILY = (1.0, 0.7, 0.7)
# The guard: hunting with tasks (1, 2 or 8 hours a day) must still take this share of a floor's planned hours. The
# planned hours are the pace without tasks; the dailies make task hunters faster on purpose (Jay, 2026-12-23: "accept
# the faster pace. we can always adjust later if it turns out to not be the right call"). Was 0.8 with the plain fifth;
# with 100/70/70 the slowest-playing climber (1 hour a day) reaches 57% of Floor 2's hours, so the line is 0.55.
TASK_CLIMB_FLOOR = 0.55
TASK_CLIMB_WARN_ONLY = False    # True reports a shortfall as a warning instead of failing the check
TASK_HOURS_A_DAY = (1, 2, 8)    # the players the guard models: one, two and eight hours of hunting a day, with tasks
WARNINGS = []                   # what --check reports without failing
HOUSE_HOURS = (2, 20)         # a typical house in a floor's town should cost 2-20 hours of that floor's coins
HOUSE_TARGET = 8              # R10c: floors 2-10 price their houses at about this many hours of that floor's coins
TOWN_OF_FLOOR = {1: 1}        # floor -> town id (floors 2-10: town n + 1, see maps/layout_floor.py)
ELITE_GOLD, APEX_GOLD = 2.0, 3.0   # elites and apex monsters carry this many times a camp monster's coins
GOLD, PLAT = 3031, 3035

# ---------------------------------------------------------------- spawn rules (DESIGN.md 9.4, Jay 2026-11-16)
# Every monster has a habit (how it spawns: its group shape) and a weight (how much it counts towards the danger
# budget: 1 = the floor's ordinary monster). First guesses from each monster's health, hit and speed (Claude's call).
HABIT_KINDS = ("loner", "pair", "pack", "swarm", "colony", "sentry")
HABITS = {
    "Field Rat": ("swarm", 0.4), "Hopper Toad": ("pair", 1.0), "Sproutling": ("colony", 0.7),
    "Meadow Wasp": ("colony", 0.5), "Burrow Mole": ("colony", 1.0), "Bristle Boar": ("pair", 1.5),   # QA14 (Q73, Claude's call): ones and twos
   
    "Meadow Wolf": ("pack", 1.0), "Grey Alpha": ("pack", 2.0), "Reed Snapper": ("pair", 1.0),
    "Thornsnap": ("sentry", 1.3), "Field Shardling": ("pair", 1.0), "Road Bandit": ("sentry", 1.0),
    "Bandit Captain": ("sentry", 2.5), "Ruin Sentinel": ("sentry", 1.3), "Ruin Archer": ("sentry", 1.0), "Stairwarden": ("sentry", 2.2),
    "Stonehorn Ram": ("pack", 2.0),
    "Bandit Crossbowman": ("sentry", 1.0), "Hedge Hexer": ("sentry", 1.1),     # S4: the mixed packs' ranged one and caster
    # small game on the open lawns (Q94): loners, harmless, a tenth of an ordinary monster
    "Meadow Hare": ("loner", 0.1), "Dapple Fawn": ("loner", 0.1), "Thistle Hen": ("loner", 0.1), "Acorn Squirrel": ("loner", 0.1),
    # Floor 1 elites (FLOOR1_REVIEW.md F1-11): alone, rare, each counts for about two and a half
    "Old Bristleback": ("loner", 2.5), "Moonhowl": ("loner", 2.5), "Mossback Snapper": ("loner", 2.5),
    "Blackthorn": ("loner", 2.5), "Prism Shardling": ("loner", 2.5), "Granite Warden": ("loner", 2.5),
    # AD4 rare roamers (tools/gen_adventure.py): out one at a time for 15 minutes; the toad flees, so it is light
    "Goldback Toad": ("loner", 1.5), "Frenzied Boar": ("loner", 2.5), "Pale Stag": ("loner", 2.5), "The Paymaster": ("loner", 2.5),
    # Floor 1's last levels (tools/gen_dusk.py): the Dusk elites, out only during a Dusk writ, one at a time per writ
    "The Undermother": ("loner", 3.0), "Duskfang": ("loner", 3.0), "Old Siltjaw": ("loner", 3.0), "Gloamthorn": ("loner", 3.0),
    "The Dimming Prism": ("loner", 3.0), "Lanternless Kett": ("loner", 3.0), "The Grey Foreman": ("loner", 3.0),
    "Vigil-Captain Ossery": ("loner", 3.0),
    # Floor 2 (maps/floor2_plan.py, R13b/S6): every habit once, weights against Floor 2's ordinary monster
    "Horned Grazer": ("pair", 1.0), "Dust Strider": ("swarm", 0.5), "Ridge Cat": ("loner", 1.6),
    "Blight Wasp": ("colony", 0.6), "Hill Cutthroat": ("sentry", 1.1), "Stonehide Bull": ("pack", 1.5),
    "Herd Bull": ("loner", 2.5), "Mesa Wyrmling": ("loner", 3.0),
    # Floor 3 (maps/floor3_plan.py, S6)
    "Bark Mantis": ("pair", 1.0), "Spore Bat": ("swarm", 0.5), "Fog Lurker": ("loner", 1.6),
    "Moss Crawler": ("colony", 0.7), "Lantern Wisp": ("sentry", 1.0), "Rootbound Husk": ("pack", 1.5),
    "Moss Elder": ("loner", 2.5), "Grove Hydraling": ("loner", 3.0),
    # Floor 4 (maps/floor4_plan.py, S6)
    "Drowned Footman": ("pair", 1.0), "Lake Eel": ("swarm", 0.5), "Helm Knight": ("loner", 1.8),
    "Tide Crab": ("colony", 0.8), "Reed Witch": ("sentry", 1.0), "Castle Hound": ("pack", 1.2),
    "Drowned Sergeant": ("loner", 2.5), "Siege Beast": ("loner", 3.0),
}
# Floor 2's garrison, named elites and roamers (HL7): their habits live with them in tools/floor2_monsters.py
from floor2_monsters import HABITS as _FLOOR2_HABITS  # noqa: E402
HABITS.update(_FLOOR2_HABITS)
# Group shapes per habit: the sizes a group of that habit may have, by band (nest = the colony's nest or a den).
HABIT_SIZES = {"loner": (1, 1), "pair": (1, 2), "pack": (3, 5), "swarm": (1, 8), "colony": (1, 12), "sentry": (1, 4)}
# Every hunting ground has a type. budget = the most weight that may come at one player at once, by band;
# reward = target experience/gold per person per hour against the floor's training baseline; players = who it is for.
# H14 (Jay, 2026-11-25: "challenge, not calm"): roughly double the old budgets past the calm zone; a nest may overwhelm a
# player of the ground's level on purpose (DESIGN.md 9.4). The gate (approach) stays at 0.
GROUND_TYPES = {
    "training": dict(budget=dict(approach=0, calm=5, middle=8, deep=10, nest=16), reward=1.0, players=(1, 1)),
    "class": dict(budget=dict(approach=0, calm=6, middle=9, deep=16, nest=22), reward=1.2, players=(1, 1)),
    "mixed": dict(budget=dict(approach=0, calm=6, middle=9, deep=16, nest=22), reward=1.1, players=(1, 2)),
    "group": dict(budget=dict(approach=0, calm=8, middle=14, deep=22, nest=28), reward=1.5, players=(3, 4)),
    "large": dict(budget=dict(approach=0, calm=12, middle=20, deep=28, nest=36), reward=1.75, players=(4, 8)),
}
CLASSES = ("Vanguard", "Ranger", "Arcanist", "Mystic")
PARTY_MAX = 8                                   # DESIGN.md 7.1: a large-group ground fits in one party


def weight(name):
    return HABITS[name][1]


def budget(gtype, band):
    """The danger budget of a band in a ground of this type. A party level is a group ground inside any ground."""
    if band == "party":
        return GROUND_TYPES["group"]["budget"]["deep"]
    return GROUND_TYPES[gtype]["budget"][band]


def spawn_rule_problems():
    """DESIGN.md 9.4 as checks: every ground has a type, every class a ground, every monster a habit."""
    sys.path.insert(0, str(ROOT / "maps"))
    from floor1_plan import CAMPS, DESIGNS, APEX
    out = []
    for h, w in HABITS.values():
        if h not in HABIT_KINDS or w <= 0:
            out.append(f"bad habit or weight: {h} {w}")
    for t, d in GROUND_TYPES.items():
        b = [d["budget"][k] for k in ("approach", "calm", "middle", "deep", "nest")]
        if b[0] != 0 or b != sorted(b):
            out.append(f"ground type {t}: the budget must be 0 at the gate and rise inward ({b})")
    grounds = CAMPS + [APEX]
    classes = {}
    for c in grounds:
        t = c.get("type")
        if t not in GROUND_TYPES:
            out.append(f"{c['title']}: no ground type (one of {', '.join(GROUND_TYPES)})")
        if t == "class":
            if c.get("cls") not in CLASSES:
                out.append(f"{c['title']}: a class ground must name its class")
            classes.setdefault(c.get("cls"), []).append(c["title"])
        mons = {m for g in c.get("groups", []) + c.get("den_groups", []) for m, _n in g}
        if c.get("design"):
            for lv in DESIGNS[c["design"]]["levels"].values():
                for cl in lv["clearings"]:
                    if isinstance(cl[6], list):
                        mons |= {m for grp in cl[6] for m, _n in grp}
        for part in ("courtyard", "inner", "cave"):
            mons |= {m for g in c.get(part, {}).get("groups", []) for m, _n in g}
        for mname in sorted(mons):
            if mname not in HABITS:
                out.append(f"{c['title']}: {mname} has no habit")
    for k in CLASSES:
        if k not in classes:
            out.append(f"Floor 1 has no class ground for the {k}")
    if sum(1 for c in grounds if c.get("type") == "large") > 1:
        out.append("Floor 1 has more than one large-group ground (Jay: occasional)")
    if not any(c.get("type") == "group" or c.get("den") for c in grounds):
        out.append("Floor 1 has no group ground")
    for n in range(2, 11):
        out += floor_recipe_problems(n)
    return out


def floor_recipe_problems(n):
    """DESIGN.md 9.4 layer 3 for a floor with its own plan (maps/floor<n>_plan.py): 1-2 training grounds, one class
    ground per class, 2-3 mixed, at least one group ground (or party cave), at most one large; every monster has a habit
    and its group sizes fit that habit; no two grounds share a habit in the same kind of layout."""
    import importlib
    sys.path.insert(0, str(ROOT / "maps"))
    try:
        plan = importlib.import_module(f"floor{n}_plan")
    except ImportError:
        return []
    out, F = [], f"Floor {n}"
    grounds = plan.CAMPS + [plan.APEX]
    count = lambda t: sum(1 for c in grounds if c.get("type") == t)     # noqa: E731
    if not 1 <= count("training") <= 2:
        out.append(f"{F}: wants 1 or 2 training grounds, has {count('training')}")
    if not 2 <= count("mixed") <= 3:
        out.append(f"{F}: wants 2 or 3 mixed grounds, has {count('mixed')}")
    if count("large") > 1:
        out.append(f"{F}: more than one large-group ground")
    if not (count("group") or any(c.get("den") for c in plan.CAMPS)):
        out.append(f"{F}: no group ground")
    have = {c.get("cls") for c in grounds if c.get("type") == "class"}
    out += [f"{F}: no class ground for the {k}" for k in CLASSES if k not in have]
    looks = {}
    for c in plan.CAMPS:
        if c.get("type") not in GROUND_TYPES:
            out.append(f"{F} {c['title']}: no ground type")
        for g in c.get("groups", []) + c.get("den_groups", []):
            for mname, k in g:
                if mname not in HABITS:
                    out.append(f"{F} {c['title']}: {mname} has no habit")
                    continue
                lo, hi = HABIT_SIZES[HABITS[mname][0]]
                if len(g) == 1 and not lo <= k <= hi:
                    out.append(f"{F} {c['title']}: a group of {k} {mname} does not fit its habit ({HABITS[mname][0]})")
        lead = max({mn for g in c["groups"] for mn, _k in g}, key=lambda mn: sum(k for g in c["groups"] for x, k in g if x == mn))
        key = (HABITS.get(lead, ("?",))[0], c["wall"], c["core"])
        if key in looks:
            out.append(f"{F}: {c['title']} and {looks[key]} use the same habit in the same kind of layout")
        looks[key] = c["title"]
    return out


def stage(level):
    """Experience stage for a level, read from the real stages file."""
    text = (ROOT / "server/core-overrides/stages.lua").read_text(encoding="utf-8")
    block = text.split("experienceStages", 1)[1].split("}\n", 1)[0]
    for lo, hi, mult in re.findall(r"minlevel = (\d+),(?: maxlevel = (\d+),)? multiplier = (\d+)", block):
        if int(lo) <= level and (not hi or level <= int(hi)):
            return int(mult)
    return 1


def xp_for(level):
    return int(50 / 3 * (level ** 3 - 6 * level ** 2 + 17 * level - 12))


# Review A3-1/E-1 (measured on a real character, 2026-11-26): the engine adds its own experience bonuses on top of our
# stages (Canary data/events/scripts/player.lua): 1.5x below level 50, and 1.5x more while stamina is above 39 hours
# (a rested character's first 3 hours of the day). The models report both; the targets and generators still use the
# plain stages. Q83 (Jay, 2026-11-27: "Yes, 11-15 hours"): the low-level bonus is now taken back out on every kill
# (server/core-patches/player_events_append.lua), so only the rested-stamina bonus is left.
ENGINE_LOW_LEVEL = (50, 1.0)
ENGINE_STAMINA = 1.5


def engine_bonus(level, rested=True):
    low = ENGINE_LOW_LEVEL[1] if level < ENGINE_LOW_LEVEL[0] else 1.0
    return low * (ENGINE_STAMINA if rested else 1.0)


def real_stage(level, rested=True):
    """What a kill really gives, as a multiple of the monster's base experience (measured: 22.5x at levels 1-8, 9x at
    9-20, 6.75x at 21-50 for a rested character)."""
    return stage(level) * engine_bonus(level, rested)


def rate_loot():
    """The engine multiplies every drop chance by this (server/config-overrides.lua rateLoot), capped at 100%."""
    m = re.search(r"^rateLoot\s*=\s*([\d.]+)", (ROOT / "server/config-overrides.lua").read_text(encoding="utf-8"), re.M)
    return float(m.group(1)) if m else 1.0


def dps(level):
    return 4 + level


def kills_per_hour(hp, level):
    return min(3600 / (hp / dps(level) + 8), 300)


def band_hours(xp_per_kill, hp, lo, hi, stage_fn=None):
    """Hand-hunting hours from level lo to hi at this floor's monsters (plain stages unless stage_fn is given)."""
    sf = stage_fn or stage
    return sum((xp_for(l + 1) - xp_for(l)) / (xp_per_kill * kills_per_hour(hp, l) * sf(l)) for l in range(lo, hi))


def xp_scale(n, base_xp_per_kill, hp, band):
    """By how much floor n's monster experience must be multiplied to hit its hours target."""
    return band_hours(base_xp_per_kill, hp, *band) / TARGETS[n]["hours"]


def coin_loot(gold_per_kill):
    """Coin loot rows (gold, then platinum) that drop about gold_per_kill on average."""
    rows = [(GOLD, 100000, 100)]                          # 50.5 gold on average
    rest = gold_per_kill - 50.5
    if rest > 0:
        if rest <= 100:
            rows.append((PLAT, int(round(rest / 100 * 100000)), 1))
        else:
            mx = max(1, int(round(2 * rest / 100 - 1)))
            rows.append((PLAT, 100000, mx))
    return rows


def coin_value(loot, rate=1.0):
    """Average coins per kill from loot rows (rate = the engine's loot rate; the generators use the plain 1)."""
    v = 0.0
    for iid, chance, mx in loot:
        p = min(1.0, chance * rate / 100000)
        if iid == GOLD:
            v += p * (mx + 1) / 2
        elif iid == PLAT:
            v += p * (mx + 1) / 2 * 100
    return v


def task_pay(kill_xp, nth):
    """The base experience the nth hand-in of the day pays (1 = the first) for a task whose kills gave kill_xp."""
    return int(kill_xp * (TASK_DAILY[nth - 1] if nth <= len(TASK_DAILY) else TASK_XP_SHARE))


def task_day_hours(band_hours, task_hours, hours_a_day):
    """Hours to climb a band of band_hours plain hunting for someone who hunts hours_a_day with a task always taken:
    each day's whole tasks pay the dailies first, then the share, each as a part of the kills' own experience."""
    n = int(hours_a_day / task_hours + 1e-9)
    paid = sum(TASK_DAILY[i] if i < len(TASK_DAILY) else TASK_XP_SHARE for i in range(n))
    return band_hours / (1 + paid * task_hours / hours_a_day)


def task_hours_by_floor(rows, tasks):
    """Per floor: the average task's hours (its count at the floor's kills an hour), and the climb in hours for each of
    TASK_HOURS_A_DAY."""
    out = {}
    for r in rows:
        mine = [t for t in tasks if t.get("floor") == r["floor"] and not t.get("dusk")]
        if not mine or not r["kills_h"]:
            continue
        th = sum(t["count"] for t in mine) / len(mine) / r["kills_h"]
        out[r["floor"]] = dict(task_hours=th, plain=r["band_hours"],
                               climb={h: task_day_hours(r["band_hours"], th, h) for h in TASK_HOURS_A_DAY})
    return out


def task_xp(count, monster_xp):
    """A task's base experience on hand-in: TASK_XP_SHARE of the base experience of the kills it asks for (the game
    multiplies it by the climber's stage at hand-in, as it does a kill's)."""
    return int(TASK_XP_SHARE * count * monster_xp)


def task_cap(n, monster, count, band):
    """The most a task may pay: 30% of the floor's gold target over the time its kills take."""
    lo, hi = band
    hours = count / kills_per_hour(monster["hp"], (lo + hi) // 2)
    return TASK_GOLD_SHARE * TARGETS[n]["gold"] * hours


def floor_gold_per_kill(n, hp, band):
    lo, hi = band
    return TARGETS[n]["gold"] / kills_per_hour(hp, (lo + hi) // 2)


# ---------------------------------------------------------------- the report and the checks
def potion_for(level, prices):
    """The health potion a hunter of this level drinks: (heal, price). Prices come from the real shops."""
    # strong from level 14 (server/core-overrides/scripts/actions/items/potions.lua, PT4 2026-11-26; Tibia says 50)
    table = [(7643, 875, 130), (239, 600, 80), (236, 300, 14), (266, 150, 0)]  # ultimate, great, strong, plain
    for iid, heal, min_level in table:
        if level >= min_level and iid in prices:
            return heal, prices[iid]
    return 150, prices.get(266, 50)


def floor_pay_problems(monsters, floors):
    """Q178 (Jay, 2026-12-23): climbing must pay. At a floor's first, middle and last level its hunting monsters give more
    experience an hour than the floor below's do (until 2026-12-23 Floor 2 out-paid Floor 3 by 1.8 times from level 61,
    and nothing noticed: each floor was only checked against its own hours). Floor 1 has its own model (ECONOMY.md)."""
    def pay(n, level):
        camp = [monsters[c] for c in floors[n]["camp"]]
        hp, xp = (sum(m[k] for m in camp) / len(camp) for k in ("hp", "xp"))
        return xp * kills_per_hour(hp, level)
    out = []
    for n in sorted(floors):
        if n < 3 or n - 1 not in floors:
            continue
        lo, hi = floors[n]["band"]
        for level in (lo, (lo + hi) // 2, hi):
            here, below = pay(n, level), pay(n - 1, level)
            if here <= below:
                out.append(f"Floor {n} pays {here:.0f} experience an hour at level {level}, no more than Floor {n - 1}'s "
                           f"{below:.0f}: nobody would climb (Q178)")
    return out


def rows_and_problems(monsters, floors, prices, houses, tasks):
    rows, problems = [], []
    for n in sorted(floors):
        f = floors[n]
        lo, hi = f["band"]
        mid = (lo + hi) // 2
        camp = [monsters[c] for c in f["camp"]]
        hp = sum(m["hp"] for m in camp) / len(camp)
        xp = sum(m["xp"] for m in camp) / len(camp)
        gold = sum(coin_value(m["loot"]) for m in camp) / len(camp)
        kph = kills_per_hour(hp, mid)
        hours = band_hours(xp, hp, lo, hi)
        real_hours = band_hours(xp, hp, lo, hi, real_stage)          # with the engine's bonuses (review A3-1)
        real_gold = sum(coin_value(m["loot"], rate_loot()) for m in camp) / len(camp)   # with the engine's loot rate (review E-1; 1 since QA20)
        melee = sum(max((-a[2] for a in m["attacks"] if a[0] == "melee"), default=0) for m in camp) / len(camp)
        taken = melee / 2 * 0.6 * 0.8 * (hp / dps(mid)) / 2 * kph
        heal, price = potion_for(mid, prices)
        supplies = taken * 0.35 / heal * price
        town = TOWN_OF_FLOOR.get(n, n + 1)
        sizes = sorted(houses.get(town, []))
        net = max(1, gold * kph - supplies)
        median = sizes[len(sizes) // 2] if sizes else 0
        # R10c: a house's price per tile is set per floor so a typical house costs about HOUSE_TARGET hours of that
        # floor's coins (Floor 1 keeps the engine's 1,000 a tile). !buyhouse charges it (server/core-overrides).
        per_tile = 1000 if n == 1 or not median else max(1000, int(round(net * HOUSE_TARGET / median / 50.0)) * 50)
        house = median * per_tile
        house_h = house / net if house else 0
        row = dict(floor=n, levels=f"{lo}-{hi}", kills_h=round(kph), base_xp_h=round(xp * kph), gold_h=round(gold * kph),
                   supplies_h=round(supplies), band_hours=round(hours, 1), house_price=house, house_hours=round(house_h, 1),
                   house_per_tile=per_tile, real_band_hours=round(real_hours, 1), real_gold_h=round(real_gold * kph))
        rows.append(row)
        t = TARGETS[n]
        if n >= 2 and abs(hours - t["hours"]) > 0.15 * t["hours"]:
            problems.append(f"Floor {n}: {hours:.1f} hours to climb its levels, target {t['hours']}")
        if n >= 2 and abs(gold * kph - t["gold"]) > 0.15 * t["gold"]:
            problems.append(f"Floor {n}: {gold * kph:.0f} gold an hour, target {t['gold']} (a gold flood or a drought)")
        if supplies > SUPPLY_MAX_SHARE * gold * kph:
            problems.append(f"Floor {n}: supplies ({supplies:.0f}/h) eat more than {SUPPLY_MAX_SHARE:.0%} of the coins ({gold * kph:.0f}/h)")
        if house and not (HOUSE_HOURS[0] <= house_h <= HOUSE_HOURS[1]):
            problems.append(f"Floor {n}: a typical house costs {house_h:.1f} hours of hunting (want {HOUSE_HOURS[0]}-{HOUSE_HOURS[1]})")
    problems += floor_pay_problems(monsters, floors)
    for t in tasks:
        m = monsters.get(t["monster"])
        if not m:
            problems.append(f"task {t['id']}: no monster called {t['monster']}")
            continue
        n = t.get("floor", 1)
        cap = t.get("cap") or task_cap(n, m, t["count"], floors[n]["band"])
        if t["gold"] > cap + 1:
            problems.append(f"task {t['id']}: pays {t['gold']} gold, more than {TASK_GOLD_SHARE:.0%} of what its hunting time earns ({cap:.0f})")
        xp_cap = task_xp(t["count"], m["xp"])
        if t.get("xp", 0) > xp_cap:
            problems.append(f"task {t['id']}: pays {t['xp']} base experience, more than {TASK_XP_SHARE:.0%} of its kills' ({xp_cap})")
        if t.get("killxp") is not None and t["killxp"] != t["count"] * m["xp"]:
            problems.append(f"task {t['id']}: its kills' experience is {t['killxp']}, want {t['count'] * m['xp']}")
    WARNINGS.clear()
    for n, v in task_hours_by_floor(rows, tasks).items():   # someone who hunts 1, 2 or 8 hours a day, always with a task
        for h, climb in v["climb"].items():
            if climb < TASK_CLIMB_FLOOR * TARGETS[n]["hours"]:
                line = (f"Floor {n}: hunting {h} hour{'s' if h > 1 else ''} a day with tasks climbs its levels in {climb:.1f} "
                        f"hours, under {TASK_CLIMB_FLOOR:.0%} of its {TARGETS[n]['hours']}-hour target")
                (WARNINGS if TASK_CLIMB_WARN_ONLY else problems).append(line)
    for name, (buy, sell) in prices.get("_pairs", {}).items():
        if sell and buy and sell >= buy:
            problems.append(f"price loop: {name} sells for {sell} but can be bought for {buy}")
    return rows, problems


def load_game():
    sys.path.insert(0, str(ROOT / "tools"))
    sys.path.insert(0, str(ROOT / "maps"))
    from gen_monsters import MONSTERS, floor_monsters
    from floors import FLOORS
    from floor1_plan import CAMPS
    from gen_npcs import NPCS
    monsters = {**MONSTERS, **floor_monsters()}
    floors = dict(FLOORS)
    # floor 1 as one row: its experience grounds from level 9 up (the early ones are minutes long)
    f1 = [c for c in CAMPS if c["role"] == "xp" and c["levels"][0] >= 9]
    floors[1] = dict(band=(9, 35), camp=[c["mix"][0][0] for c in f1])
    prices, pairs = {}, {}
    for d in NPCS.values():
        for name, cid, buy, sell in d.get("shop", []):
            if buy:
                prices[cid] = min(prices.get(cid, buy), buy)
            b, s = pairs.get(name, (None, None))
            pairs[name] = (min(b, buy) if b and buy else (b or buy), max(s, sell) if s and sell else (s or sell))
    prices["_pairs"] = pairs
    houses = {}
    xml = (ROOT / "server/data-spirebound/world/spirebound-house.xml").read_text()
    # a typical ORDINARY house: estates, gold mansions and Spire Manor have their own prices (tools/house_ladder.py)
    for name, town, size in re.findall(r'name="([^"]*)" houseid="\d+"[^>]*townid="(\d+)" size="(\d+)"', xml):
        if not re.search(r"(Estate|Mansion|Spire Manor)$", name):
            houses.setdefault(int(town), []).append(int(size))
    tasks = floor_tasks(monsters, floors)
    return monsters, floors, prices, houses, tasks


NOT_TASKS = {"Pen Rat",   # the Arrival Yard's tutorial rats (Claude's call, Jay can veto)
             # small game on the open lawns (Q94): harmless, they pay almost nothing, never a hunting task (2026-11-27:
             # 54fd3380 put them on the Taskmaster's list as 50-kill, 280-gold tasks)
             "Meadow Hare", "Dapple Fawn", "Thistle Hen", "Acorn Squirrel",
             "Sluice Warden"}          # the Underkeep Wing 1 mini-boss (one at a time, half-hour respawn): not a 20-kill task
NOT_TASKS |= set(__import__("floor2_monsters").HERDS)     # HL12: Floor 2's herds are small game too


def floor_of(x, y):
    from floors import origin, SIZE
    if 1000 <= x <= 1399 and 1000 <= y <= 1399:
        return 1
    for n in range(2, 11):
        ox, oy = origin(n)
        if ox <= x < ox + SIZE and oy <= y < oy + SIZE:
            return n
    return 0


def spawn_counts():
    """{floor: {monster: how many spawn on that floor}} from the real map's spawn file."""
    xml = (ROOT / "server/data-spirebound/world/spirebound-monster.xml").read_text(encoding="utf-8")
    out = {}
    for x, y, body in re.findall(r'<monster centerx="(\d+)" centery="(\d+)"[^>]*>(.*?)</monster>\s*(?=<monster centerx|</monsters>)', xml, re.S):
        n = floor_of(int(x), int(y))
        for name in re.findall(r'name="([^"]+)"', body):
            out.setdefault(n, {})
            out[n][name] = out[n].get(name, 0) + 1
    return out


def floor1_camps():
    """Floor 1 hunting grounds from the detailed economy (tools/gen_economy.py): monster -> (kills/h, gold/h, low level)."""
    from floor1_plan import CAMPS
    eco = {r["id"]: r for r in csv.DictReader(open(ROOT / "data/economy_floor1.csv")) if r["vocation"] == "Vanguard"}
    out = {}
    for c in CAMPS:
        r = eco.get(c["id"])
        if r and c["mix"][0][0] not in out:
            out[c["mix"][0][0]] = (int(r["kills_h"]), int(r["gold_h"]), c["levels"][0])
    return out


def floor_tasks(monsters, floors):
    """Every floor's full task list (Jay, 2026-11-13: each floor's taskmaster offers that floor's huntable monsters).
    One task per monster that spawns on the floor (bosses and NOT_TASKS left out). A task takes about 15-20 minutes
    of that monster and pays 80% of the most the check allows (TASK_GOLD_SHARE of what that hunting time earns)."""
    out = []
    camps1 = floor1_camps()
    for n, counts in sorted(spawn_counts().items()):
        if n < 1:
            continue
        f = floors[n]
        for name, spawns in sorted(counts.items(), key=lambda kv: (monsters.get(kv[0], {}).get("hp", 0), kv[0])):
            m = monsters.get(name)
            if not m or m.get("boss") or name in NOT_TASKS:
                continue
            if HABITS.get(name, ("",))[0] == "loner" and HABITS[name][1] >= 2.5 and n == 1:
                continue                     # a lone elite (one every 15 minutes) can't be a 20-kill task (H8, 2026-11-25)
            if n == 1 and name in camps1:
                kph, gph, low = camps1[name]
                count = max(20, min(100, int(kph * 0.25) // 5 * 5))
                cap = TASK_GOLD_SHARE * gph * count / kph
                points = 1 if low < 15 else 2
            else:
                kind = "apex" if name == f.get("apex") else "elite" if (name == f.get("elite") or spawns <= 9) else "camp"
                count = {"camp": 80, "elite": 40, "apex": 25}[kind] if n > 1 else {"camp": 50, "elite": 20, "apex": 20}[kind]
                cap = task_cap(n, m, count, f["band"])
                points = TASK_POINTS[kind] + n // 3 + (1 if n == 1 and kind == "camp" else 0)
            step = 100 if cap >= 2000 else 10
            gold = max(step, int(cap * 0.8) // step * step)
            out.append(dict(id=f"t{n}_{re.sub(r'[^a-z]', '', name.lower())}", floor=n, monster=name, count=count,
                            gold=gold, points=points, xp=task_xp(count, m["xp"]), killxp=count * m["xp"], cap=cap))
    return out


def write(rows, problems, tasks):
    (ROOT / "data").mkdir(exist_ok=True)
    import crystals                                  # Waycrystals: priced from each floor's income (DESIGN.md 3.7)
    gold_h = {r["floor"]: r["gold_h"] for r in rows}
    (ROOT / "server/data-spirebound/lib/spirebound/crystals_data.lua").write_text(crystals.lua(gold_h), encoding="utf-8")
    with open(ROOT / "data/balance_floors.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    lua = ["-- GENERATED by tools/balance.py (roadmap R10). Do not edit by hand.",
           "-- Every floor's hunting tasks: one per monster that spawns there; each pays 80% of the most the check allows.",
           "-- The experience a hand-in pays: the day's first hand-ins pay DAILY's shares of the task's kills' base experience",
           "-- (killXp), every later one SHARE; times the climber's stage (Jay, Q170).",
           f"SpireTasks.DAILY = {{ {', '.join(repr(x) for x in TASK_DAILY)} }}",
           f"SpireTasks.SHARE = {TASK_XP_SHARE!r}",
           "SpireTasks.floorList = {"]
    for t in tasks:
        if True:
            lua.append(f'\t{{ id = "{t["id"]}", floor = {t["floor"]}, monster = "{t["monster"]}", count = {t["count"]}, '
                       f'gold = {t["gold"]}, points = {t["points"]}, xp = {t["xp"]}, killXp = {t["killxp"]} }},')
    lua.append("}")
    lua.append("for _, t in ipairs(SpireTasks.floorList) do\n\ttable.insert(SpireTasks.list, t)\nend")
    (ROOT / "server/data-spirebound/lib/spirebound/tasks_floors.lua").write_text("\n".join(lua) + "\n", encoding="utf-8")
    hp = ["-- Generated by tools/balance.py (R10c). Gold per house tile on each floor; !buyhouse charges it.",
          "SpireHouses = SpireHouses or {}", "SpireHouses.PRICE_PER_TILE = {"]
    hp += ["\t[%d] = %d," % (r["floor"], r["house_per_tile"]) for r in rows]
    hp.append("}")
    (ROOT / "server/data-spirebound/lib/spirebound/house_prices.lua").write_text("\n".join(hp) + "\n", encoding="utf-8")
    import house_ladder                              # the housing ladder (DESIGN.md 7.3, 7.5)
    lad = house_ladder.ladder(rows)
    (ROOT / "server/data-spirebound/lib/spirebound/house_ladder.lua").write_text(house_ladder.lua(lad), encoding="utf-8")
    L = ["# Spirebound balance: all ten floors", "",
         "*Generated by `python tools/balance.py` (roadmap R10). Do not edit by hand: change the targets at the top of "
         "that file and rerun. The monster generator reads the same targets.*", "",
         "For a hunter at the middle level of each floor, hunting by hand. Floor 1 in detail is in ECONOMY.md.", "",
         "| Floor | Levels | Kills/h | Base XP/h | Gold/h | Supplies/h | Hours to climb | Typical house | Hours to afford it |",
         "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        L.append(f"| {r['floor']} | {r['levels']} | {r['kills_h']} | {r['base_xp_h']:,} | {r['gold_h']:,} | {r['supplies_h']:,} | "
                 f"{r['band_hours']} | {r['house_price']:,} | {r['house_hours']} |")
    total = sum(r["band_hours"] for r in rows)
    L += ["", f"Climbing all ten floors by hand: about {total:.0f} hours by the model (real play is slower).", "",
          "## What the real game changes (review A3-1 and E-1, 2026-11-26)",
          f"The engine adds 1.5x more experience while stamina is above 39 hours (Tibia's rested bonus, the first 3 hours of a "
          f"day) and multiplies every drop chance by {rate_loot():g} (capped at 100%). Its hidden 1.5x below level 50 is taken "
          "back out on every kill (Q83, Jay 2026-11-27: Floor 1 should take 11-15 hours). The table above uses the plain "
          "numbers; this column is what a fully rested character gets. Loot waits on Q84.", "",
          "| Floor | Hours to climb (plan) | With the engine's bonuses | Gold/h (plan) | With loot rate |", "|---|---|---|---|---|"]
    for r in rows:
        L.append(f"| {r['floor']} | {r['band_hours']} | {r['real_band_hours']} | {r['gold_h']:,} | {r['real_gold_h']:,} |")
    off = [r for r in rows if r["floor"] >= 2 and abs(r["real_band_hours"] - TARGETS[r["floor"]]["hours"]) > 0.15 * TARGETS[r["floor"]]["hours"]]
    L += ["", "No longer within 15% of the hours target once the bonuses are counted: "
          + (", ".join(f"Floor {r['floor']} ({r['real_band_hours']} h against {TARGETS[r['floor']]['hours']})" for r in off) or "none") + ".", "",
          "## Waycrystals (a gold sink, DESIGN.md 3.7)",
          "Each floor's crystal costs about 4 minutes of that floor's hunting income (a trip there and back about 8): "
          + ", ".join(f"Floor {r['floor']} {__import__('crystals').price(r['floor'], {x['floor']: x['gold_h'] for x in rows}):,}" for r in rows) + ".",
          "The fares between the floor towns (R10b): every town with a Runewright ("
          + ", ".join(f"Floor {n}" for n in __import__('crystals').FARE_TOWNS) + ") sells every one of those towns' crystals, "
          "so the trip up and the trip home are paid for on either end (walking the floors stays free).", "",
          "## Cooking (QA1, a levelled skill with small fight boosts)",
          "Meals give one boost for 30 minutes of play (Fine +25%, Masterwork +50% from cooks 20 and 40 levels above the dish); "
          "a Masterwork Floor 1 meal's damage stays under a quarter of what Floor 1's best gear adds: "
          + "; ".join(f"{d['name']} (Cooking {d['level']}, {d['family']})" for d in __import__('gen_depth').DISHES) + ".", "",
          *house_ladder.markdown(lad), "",
          *fold_markdown(),
          "## Rules the check enforces", f"- Each floor's climb within 15% of its hours target, and its coins within 15% of its gold target.",
          f"- Supplies never eat more than {SUPPLY_MAX_SHARE:.0%} of the coins.",
          f"- A typical house on Floors 1-2 costs {HOUSE_HOURS[0]}-{HOUSE_HOURS[1]} hours of hunting.",
          f"- A hunting task pays at most {TASK_GOLD_SHARE:.0%} of what the hunting time it takes earns on its floor.",
          f"- A hunting task's hand-in pays part of its kills' base experience (times the climber's stage): the day's first three "
          f"(the daily tasks) {', '.join(f'{x:.0%}' for x in TASK_DAILY)}, every later one {TASK_XP_SHARE:.0%} (Jay, Q170). "
          f"Hunting with tasks should still take {TASK_CLIMB_FLOOR:.0%} of each floor's planned hours"
          + (" (reported as a warning until Jay decides)." if TASK_CLIMB_WARN_ONLY else "."),
          "- No shop sells anything back for as much as it charges.", "",
          "## Climbing with hunting tasks (Jay, Q170)",
          "Hours to climb each floor's levels for someone who always hunts with a task, by hours of hunting a day "
          "(each task takes the floor's average task time; the dailies come first each day):", "",
          "| Floor | Without tasks | A task takes | " + " | ".join(f"{h} h a day" for h in TASK_HOURS_A_DAY) + " | Target |",
          "|---" * (4 + len(TASK_HOURS_A_DAY)) + "|",
          *[f"| {n} | {v['plain']:.1f} h | {v['task_hours'] * 60:.0f} min | " + " | ".join(f"{v['climb'][h]:.1f} h" for h in TASK_HOURS_A_DAY)
            + f" | {TARGETS[n]['hours']} h |" for n, v in task_hours_by_floor(rows, tasks).items()], "",
          (lambda d: f"Floor 1's last levels ({d.BAND[0]}-{d.BAND[1]}) hunted only at Dusk: {d.band_hours_at_dusk():.1f} h without "
           f"tasks; with a band task always taken (one takes {d.band_task_hours() * 60:.0f} min) "
           + ", ".join(f"{v:.1f} h at {h} h a day" for h, v in d.band_hours_at_dusk_tasks().items())
           + f" (tools/gen_dusk.py; held to {TASK_CLIMB_FLOOR:.0%} of its {d.BAND_HOURS_MIN:g} h least).")(__import__("gen_dusk")), "",
          *([f"**Warnings (the guard, {TASK_CLIMB_FLOOR:.0%} of the target):**"] + ["- " + w for w in WARNINGS] + [""] if WARNINGS else []),
          *boss_mechanics_lines(),
          *challenge_lines(),
          "## Checks", "All checks pass." if not problems else "**Problems:**\n" + "\n".join("- " + p for p in problems)]
    (ROOT / "BALANCE.md").write_text("\n".join(L) + "\n", encoding="utf-8")


# ---------------------------------------------------------------- the sword-skill fold (roadmap SK1)
# Sword skills are shelved (Jay, 2026-12-11; legacy/sword_skills/). So that no class kills slower than it did with them,
# the share of its damage they dealt is folded into what it still deals to monsters (weapon hits and attack spells):
# one multiplier per class and level, written to lib/spirebound/fold_data.lua and applied by SpireFold in
# SpireProgress.onDealt. The share is MEASURED, not guessed: docs/playtests/measure/before.json is the testers hunting
# three Floor 1 grounds (at levels 10, 15 and 22) with the skills still in the game and the server's damage meter on
# (night.py measure). The share rose with the ground (tougher monsters in groups took more skill hits), so the fold
# follows the level: the first ground's share up to its level, a straight line between the measured levels, and the
# last ground's share from its level on. Above level 22 nothing was measured: the last number is held, not guessed up.
FOLD_CLASSES = {"Arcanist": 1, "Mystic": 2, "Ranger": 3, "Vanguard": 4}        # base vocation ids
# The one correction from the first after-measurement (docs/playtests/measure/before_vs_after_first.md): the Ranger
# dealt 12% less damage and killed 9% slower, so what the fold adds for it is a quarter larger; and Vanguards and
# Rangers drank about a quarter more mana potions (48 to 59 and 74 to 94 an hour: with the free sword skills gone they
# cast spells in the gaps), so their attack spells give a quarter of their mana back.
FOLD_TUNE = {"Vanguard": 1.0, "Ranger": 1.25, "Arcanist": 1.0, "Mystic": 1.0}
FOLD_MANA_BACK = {"Vanguard": 0.25, "Ranger": 0.25}
# SP2 (2026-12-21, docs/superpowers/specs/2026-12-21-spell-progression-design.md section 6): the casters got nothing from
# the fold (the testers never used their wand and rod skills), yet from level 15 they deal 55 to 75% of the fighters'
# damage. Their own damage to monsters rises in a straight line from x1 at CASTER_STEP_FROM to this at CASTER_STEP_TO,
# and is held from there. Short of parity on purpose (casters hit many monsters at once).
CASTER_STEP = {"Arcanist": 1.30, "Mystic": 1.30}
CASTER_STEP_FROM, CASTER_STEP_TO = 10, 22
CASTER_STEP_MAX = 1.40         # more than this and the casters pass the fighters on one monster
FOLD_MAX = 3.0                 # the Vanguard's skills dealt about two thirds of its damage on the Bandit Road (x2.9); more than x3 is a mistake
FOLD_KILLS_WITHIN = 0.10       # the after-measurement: each class's kills an hour within 10% of before
FOLD_MANA_MORE = (0.15, 6)     # ... and no class drinking clearly more mana: at most +15% or +6 potions an hour
FOLD_MEASURE = ROOT / "docs" / "playtests" / "measure"
FOLD_LUA = ROOT / "server" / "data-spirebound" / "lib" / "spirebound" / "fold_data.lua"


def fold_shares(before=None):
    """{class: {level: share}}: the share of a class's damage to monsters that came from sword skills on each measured
    ground (by the level it was hunted at); None for a class with nothing measured."""
    import json
    f = FOLD_MEASURE / "before.json"
    if before is None:
        before = json.loads(f.read_text(encoding="utf-8")) if f.exists() else None
    out = {}
    for cls in FOLD_CLASSES:
        by = {c["level"]: c["damage_h"] for c in (before or {}).get("cells", []) if c["cls"] == cls and c.get("damage_h") and c["damage_h"]["all"]}
        out[cls] = {lv: d["skill"] / d["all"] for lv, d in sorted(by.items())} or None
    return out


def fold_table(shares=None, tune=None):
    """{class: [(from level, multiplier), ...]}: damage kept = (1 - share) x multiplier = 1 at every measured level."""
    shares, tune, out = shares or fold_shares(), tune or FOLD_TUNE, {}
    for cls in FOLD_CLASSES:
        by = shares.get(cls)
        if not by:
            continue
        lvs = sorted(by)
        steps = []
        for lv in [1] + list(range(lvs[0] + 1, lvs[-1] + 1)):
            lo = max([x for x in lvs if x <= lv], default=lvs[0])
            hi = min([x for x in lvs if x >= lv], default=lvs[-1])
            k = by[lo] if hi == lo else by[lo] + (by[hi] - by[lo]) * (lv - lo) / (hi - lo)
            m = round(1 + tune[cls] * (1 / (1 - k) - 1), 3)      # (the correction scales what is added, never the hit itself)
            if not steps or steps[-1][1] != m:
                steps.append((lv, m))
        if cls in CASTER_STEP:      # SP2: the casters' step on top
            base = lambda lv: [m for from_lv, m in steps if from_lv <= lv][-1]
            share = lambda lv: min(1.0, max(0.0, (lv - CASTER_STEP_FROM) / (CASTER_STEP_TO - CASTER_STEP_FROM)))
            stepped = []
            for lv in sorted({from_lv for from_lv, _ in steps} | set(range(CASTER_STEP_FROM + 1, CASTER_STEP_TO + 1))):
                m = round(base(lv) * (1 + (CASTER_STEP[cls] - 1) * share(lv)), 3)
                if not stepped or stepped[-1][1] != m:
                    stepped.append((lv, m))
            steps = stepped
        out[cls] = steps
    return out


RANKS_LUA = ROOT / "server" / "data-spirebound" / "lib" / "spirebound" / "spell_ranks.lua"
RANK_BONUS_MAX = 0.10          # a signature spell at rank 3 (design 5.4: for casters at most 8% of their damage)
WARD_COST_MIN = 0.75           # a mana shield at rank 3 never pays less than this per point of damage
RANK_CASTS_MIN = 300           # rank 2 is hours of play, never a first evening


def rank_problems(text=None):
    """SP2: the numbers of spells that grow by being cast stay inside their limits (lib/spirebound/spell_ranks.lua)."""
    import re
    text = text if text is not None else (RANKS_LUA.read_text(encoding="utf-8") if RANKS_LUA.exists() else "")
    def nums(name):
        m = re.search(r"\b%s = \{([^}]*)\}" % name, text)
        return [float(x) for x in re.findall(r"[\d.]+", m.group(1))] if m else []
    out = []
    bonus, cost, casts, ward = nums("BONUS"), nums("WARD_COST"), nums("CASTS"), nums("WARD_CASTS")
    if len(bonus) != 3 or len(cost) != 3 or len(casts) != 2 or len(ward) != 2:
        return ["spell ranks: lib/spirebound/spell_ranks.lua no longer gives three ranks (BONUS, WARD_COST, CASTS, WARD_CASTS)"]
    if bonus[0] != 0 or sorted(bonus) != bonus or bonus[-1] > RANK_BONUS_MAX:
        out.append(f"spell ranks: the strength per rank is {bonus}, it must start at 0, rise, and stop at {RANK_BONUS_MAX}")
    if cost[0] != 1 or sorted(cost, reverse=True) != cost or cost[-1] < WARD_COST_MIN:
        out.append(f"spell ranks: the shield's mana per point is {cost}, it must start at 1, fall, and stop at {WARD_COST_MIN}")
    if casts[0] < RANK_CASTS_MIN or casts[1] <= casts[0] or ward[1] <= ward[0]:
        out.append(f"spell ranks: casts for rank 2 and 3 are {casts} (shield {ward}): rank 2 needs at least {RANK_CASTS_MIN} casts and rank 3 more")
    return out


def caster_step_problems(step=None):
    step = step or CASTER_STEP
    out = []
    for cls, m in step.items():
        if not 1.0 <= m <= CASTER_STEP_MAX:
            out.append(f"casters' step: the {cls}'s is x{m}, outside 1 to {CASTER_STEP_MAX}")
    if sorted(step) != ["Arcanist", "Mystic"]:
        out.append("casters' step: it is for the Arcanist and the Mystic only (the fighters have the fold)")
    return out


def fold_lua(table):
    L = ["-- GENERATED by tools/balance.py (the FOLD section). Do not edit: change the numbers there and rerun it.",
         "-- [base vocation id] = { { from level, multiplier of the player's own damage to monsters }, ... }",
         "SpireFoldData = {"]
    for cls, voc in sorted(FOLD_CLASSES.items(), key=lambda kv: kv[1]):
        if cls in table:
            L.append(f"\t[{voc}] = {{ " + ", ".join(f"{{ {lv}, {m:.3f} }}" for lv, m in table[cls]) + f" }}, -- {cls}")
    L += ["}", "-- [base vocation id] = the share of an attack spell's mana that comes back to the caster", "SpireFoldMana = {"]
    for cls, share in sorted(FOLD_MANA_BACK.items(), key=lambda kv: FOLD_CLASSES[kv[0]]):
        L.append(f"\t[{FOLD_CLASSES[cls]}] = {share:.2f}, -- {cls}")
    return "\n".join(L + ["}"]) + "\n"


def fold_compare(before, after):
    """[(class, kills/h before, after, mana potions/h before, after)] over the grounds both runs measured."""
    rows = []
    for cls in CLASSES:
        b = {c["ground"]: c for c in before["cells"] if c["cls"] == cls and not c.get("error")}
        a = {c["ground"]: c for c in after["cells"] if c["cls"] == cls and not c.get("error")}
        both = sorted(set(a) & set(b))
        if both:
            n = len(both)
            rows.append((cls, sum(b[g]["kills_h"] for g in both) / n, sum(a[g]["kills_h"] for g in both) / n,
                         sum(b[g]["manaPots_h"] for g in both) / n, sum(a[g]["manaPots_h"] for g in both) / n))
    return rows


def fold_problems(shares=None, tune=None, after=None, written=None):
    import json
    problems = []
    shares = shares or fold_shares()
    for cls, k in shares.items():
        if not k:
            problems.append(f"sword-skill fold: no measured damage for the {cls} (docs/playtests/measure/before.json: run night.py measure before)")
    table = fold_table(shares, tune)
    for cls, steps in table.items():
        last = 0
        for lv, m in steps:
            if not 1.0 <= m <= FOLD_MAX:
                problems.append(f"sword-skill fold: the {cls} from level {lv} is x{m}, outside 1 to {FOLD_MAX}")
            if m < last:
                problems.append(f"sword-skill fold: the {cls}'s fold falls at level {lv} ({m} after {last})")
            last = m
    problems += caster_step_problems()
    if written is None:
        problems += rank_problems()
    text = written if written is not None else (FOLD_LUA.read_text(encoding="utf-8") if FOLD_LUA.exists() else "")
    if text != fold_lua(table):
        problems.append("sword-skill fold: lib/spirebound/fold_data.lua is not what tools/balance.py writes (rerun it, commit both)")
    f, g = FOLD_MEASURE / "before.json", FOLD_MEASURE / "after.json"
    if after is None and written is None and f.exists() and g.exists():     # (the self-test brings its own runs)
        after = (json.loads(f.read_text(encoding="utf-8")), json.loads(g.read_text(encoding="utf-8")))
    if after:
        for cls, kb, ka, mb, ma in fold_compare(*after):
            if kb and abs(ka - kb) / kb > FOLD_KILLS_WITHIN:
                problems.append(f"sword-skill fold: the {cls} kills {ka:.0f} an hour, {ka / kb - 1:+.0%} from {kb:.0f} before (limit {FOLD_KILLS_WITHIN:.0%})")
            if ma > mb * (1 + FOLD_MANA_MORE[0]) and ma > mb + FOLD_MANA_MORE[1]:
                problems.append(f"sword-skill fold: the {cls} drinks {ma:.0f} mana potions an hour, up from {mb:.0f}")
    return problems


def fold_markdown():
    import json
    shares, table = fold_shares(), fold_table()
    lvs = sorted({lv for by in shares.values() if by for lv in by})
    L = ["## The sword-skill fold (SK1)",
         "Sword skills are shelved (Jay, 2026-12-11). The share of each class's damage they dealt, measured with the testers on "
         "three Floor 1 grounds before they went (`docs/playtests/measure/before.md`), is folded into its weapon hits and "
         "attack spells against monsters. It costs no mana. The share rose with the ground, so the fold follows the level: "
         "the first ground's number up to its level, a straight line between the measured levels, the last number from there on "
         "(nothing above was measured). "
         + "Attack spells give " + ", ".join(f"the {c} {s:.0%}" for c, s in FOLD_MANA_BACK.items()) + " of their mana back "
         "(after the first re-measurement: with the free sword skills gone these two cast more spells). "
         + "The casters' step (SP2, 2026-12-21): the testers never used the wand and rod skills, so the fold gave the casters "
         "nothing, yet from level 15 they deal 55 to 75% of the fighters' damage. Their damage to monsters rises from x1 at level "
         + f"{CASTER_STEP_FROM} to " + " and ".join(f"x{m:.2f} (the {c})" for c, m in CASTER_STEP.items()) + f" at level {CASTER_STEP_TO}, and is held.", "",
         "| Class | " + " | ".join(f"Share from sword skills at level {lv} | Hits and spells now" for lv in lvs) + " |",
         "|---|" + "---|---|" * len(lvs)]
    for cls in CLASSES:
        if cls in table:
            at = lambda lv: [m for from_lv, m in table[cls] if from_lv <= lv][-1]
            L.append(f"| {cls} | " + " | ".join(f"{shares[cls].get(lv, 0):.0%} | x{at(lv):.2f}" for lv in lvs) + " |")
    f, g = FOLD_MEASURE / "before.json", FOLD_MEASURE / "after.json"
    if f.exists() and g.exists():
        L += ["", "Measured again after the change (`docs/playtests/measure/before_vs_after.md`):", "",
              "| Class | Kills/hour before | after | Mana potions/hour before | after |", "|---|---|---|---|---|"]
        for cls, kb, ka, mb, ma in fold_compare(json.loads(f.read_text(encoding="utf-8")), json.loads(g.read_text(encoding="utf-8"))):
            L.append(f"| {cls} | {kb:.0f} | {ka:.0f} ({ka / kb - 1:+.0%}) | {mb:.0f} | {ma:.0f} |")
    else:
        L += ["", "Not yet measured again after the change."]
    return L + [""]


# ---------------------------------------------------------------- gear progression (docs/superpowers/specs/2026-11-23-gear-progression-design.md)
def fare_problems(gold_h=None):
    """R10b: the fares between the floor towns. Every town with a Runewright sells the Waycrystal of every such town,
    at that floor's price (tools/crystals.py FARE_TOWNS): the fare up and the fare home, both gold sinks."""
    import crystals
    import gen_npcs
    import highrest_people
    out = []
    shops = {1: ("Runewright Mael", gen_npcs.NPCS["hearthgate_runewright"]["shop"]),
             2: ("Runewright Tesk", highrest_people.shops()["runewright"])}
    for town in crystals.FARE_TOWNS:
        who, rows = shops.get(town, ("Floor %d's Runewright" % town, []))
        sold = {cid: buy for _n, cid, buy, _s in rows}
        for n in crystals.FARE_TOWNS:
            iid, want = crystals.CRYSTALS[n][1], crystals.price(n, gold_h)
            if sold.get(iid) != want:
                out.append(f"{who} should sell the {crystals.name(n)} for {want} gold (the fare between the towns), "
                           f"sells it for {sold.get(iid)}")
    return out


def gear_problems():
    """Ceiling rule (4.3), shop rule (4.9), pacing of style (4.2) and Hearth Shards (4.4)."""
    import gen_gear as g
    out = []
    p = g.weapon_power
    f1max, f2new = p(1, 5, 10, True), p(2, 0, 0, False)
    if not 0.90 <= f2new / f1max <= 0.95:
        out.append(f"gear: a new Floor 2 weapon is {f2new / f1max:.0%} of a maxed Floor 1 weapon (want 90-95%)")
    if not f1max < p(2, 2, 5, False):
        out.append("gear: a maxed Floor 1 weapon beats a Floor 2 weapon at tier 2, familiarity 5")
    h = g.hours_to_pass(2)
    if not 2 <= h <= 3:
        out.append(f"gear: a Floor 2 weapon passes a maxed Floor 1 weapon after {h:.1f} h (want 2-3 h)")
    # WA6 (Q112 b): an ascended weapon is as strong as a Fine weapon two floors up (one step below the best quality there)
    # with its faster hits, and never as strong as a Masterwork one; the game's table matches the model
    for fl in g.ASCEND_FLOORS:
        for tier in range(g.MAX_TIER + 1):
            asc, top = g.ascended_power(fl, tier, 10), g.weapon_power(fl + 2, tier, 10, True)
            if not top * g.QUALITY["average"] < asc < top * g.QUALITY["masterwork"]:
                out.append(f"gear: an ascended Floor {fl} weapon at tier {tier} is {asc:.3f}, want between an Average ({top:.3f}) and a "
                           f"Masterwork ({top * g.QUALITY['masterwork']:.3f}) Floor {fl + 2} weapon")
        if not g.ascended_power(fl, 0, 10) > p(fl, g.MAX_TIER, 10, True):
            out.append(f"gear: ascending a Floor {fl} weapon makes it weaker than it was")
    import re as _re
    lua = (ROOT / "server/data-spirebound/lib/spirebound/gear_data.lua").read_text(encoding="utf-8")
    for fl in g.ASCEND_FLOORS:
        m = _re.search(r"\[%d\] = \{ floor = %d, base = ([\d.]+)" % (fl, fl + 2), lua)
        if not m or abs(float(m.group(1)) - g.floor_numbers(fl + 2)[0]) > 1e-3:
            out.append(f"gear: gear_data.lua's ascension table for Floor {fl} is missing or stale (run tools/gen_gear.py)")
    if not g.shop_power() < p(1, 2, 0, False):
        out.append("gear: shop starter weapon is not beaten by the Floor 1 main weapon at tier 2")
    if not g.shop_power() > 1.0:
        out.append("gear: shop starter weapon is no better than shop gear")
    # ST1 (style trees v2): no finished style deals more than about 25% extra damage (Reaver's off-hand strike and
    # Stormbreaker's cleave are counted at their full share), and every extreme final pays with a minus
    for voc, (key, _n, paths) in g.STYLE.items():
        for pk, *_rest, finals in paths:
            for fk, *_f in finals:
                dmg = 0.0
                for k in (key, pk, fk):
                    for kind, v in g.PASSIVES[k]:
                        if kind in ("damage", "damage_noshield", "far_damage", "single_damage"):
                            dmg += 10 * v
                        if kind == "offhand":
                            dmg += 10 * v * 0.66 / 2          # an off-hand blade is about two thirds of a main weapon
                if dmg > 0.40 or (pk != "reaver" and dmg > 0.27):
                    out.append(f"style: {fk} finishes at +{dmg:.0%} damage (want at most about 25%; Reaver about 35-40%)")
                if fk in g.EXTREME_FINALS and fk != "blightcaller" and not any(v < 0 for _k, v in g.PASSIVES[fk]):
                    out.append(f"style: {fk} is an extreme final with no minus")
    for stage, (lo, hi) in {1: (35, 40), 2: (80, 90), 3: (250, 300)}.items():
        lvl = g.style_stage_level(stage)
        if not lo <= lvl <= hi:
            out.append(f"gear: style stage {stage} finishes at level {lvl} (want {lo}-{hi})")
    lvl = g.shard_tier5_level()
    if not 30 <= lvl <= 35:
        out.append(f"gear: a solo player saving every shard reaches tier 5 at level {lvl} (want 30-35)")
    return out


def quality_problems(over=None):
    """QA5 weapon qualities (docs/superpowers/specs/2026-12-06-weapon-qualities-design.md 5, 7, 9): the drop pace, the
    limit on bad luck, the ceiling between floors, tier still worth more than quality, a Poor drop still beats the
    NPC shops, and a melee weapon's attack at least 1 apart between neighbouring qualities. `over` replaces numbers in
    tools/gen_gear.py for this check only (the selftest breaks one on purpose)."""
    import gen_gear as g
    missing = object()
    saved = {k: getattr(g, k, missing) for k in (over or {})}
    try:
        for k, v in (over or {}).items():
            setattr(g, k, v)
        return _quality_problems(g)
    finally:
        for k, v in saved.items():
            if v is missing:
                delattr(g, k)
            else:
                setattr(g, k, v)


def _quality_problems(g):
    out = []
    q = g.QUALITY
    if not (q["poor"] < q["average"] == 1.0 < q["fine"] < q["masterwork"]):
        out.append(f"quality: the four strengths must rise Poor < Average (1.0) < Fine < Masterwork, got {q}")
    tol = g.PACE_TOLERANCE
    gen = getattr(g, "_TEST_GENERATED", None) or g.generated_quality()   # what the game loads (gear_data.lua)
    h = g.quality_hours(gen)
    for key, want in (("any_easy", g.PACE_HOURS["any"]), ("any_hard", g.PACE_HOURS["any"]), ("fine", g.PACE_HOURS["fine"]),
                      ("masterwork", g.PACE_HOURS["masterwork"])):
        if not (1 - tol) * want <= h[key] <= (1 + tol) * want:
            out.append(f"quality: an own-class {key.replace('_', ' ')} weapon takes {h[key]:.1f} h of hunting (want about {want} h; "
                       "rerun tools/gen_gear.py?)")
    if h["cap"] > 2 * h["masterwork_kills"] * 1.001:
        out.append(f"quality: the Masterwork limit on bad luck is kill {h['cap']}, over twice the average wait ({h['masterwork_kills']:.0f} kills)")
    if g.PITY_TIMES > 2:
        out.append(f"quality: the limit on bad luck is {g.PITY_TIMES} times the average wait (want at most 2)")
    # tier still matters more: an Average weapon at tier 5 beats a Masterwork one at tier 2 (same familiarity)
    if not g.quality_power(1, 5, 0, False, "average") > g.quality_power(1, 2, 0, False, "masterwork"):
        out.append("quality: a Masterwork weapon at tier 2 beats an Average one at tier 5 (tier must matter more)")
    # the ceiling between floors (spec 7): measured Average against Average (gear_problems), and a fresh Average Floor 2
    # weapon passes a maxed Masterwork Floor 1 weapon within 5 hours of Floor 2 hunting. On familiarity alone it never
    # does (1.71 against 1.77), so the fresh weapon is counted with its free field temper (tier 1, SpireGear.temper),
    # which every climber gets early on a floor (builder's note, 2026-12-06).
    top = g.quality_power(1, g.MAX_TIER, 10, True, "masterwork")
    hours = next((k * g.FAM_HOURS_PER_LEVEL for k in range(11) if g.quality_power(2, 1, k, False, "average") > top), 99)
    if hours > 5:
        out.append(f"quality: a fresh Average Floor 2 weapon (field-tempered) passes a maxed Masterwork Floor 1 weapon after {hours:.1f} h (want at most 5 h)")
    # a Poor class weapon beats the NPC shops' plain weapons (power 1) but not the donation shop's starter
    poor = g.quality_power(1, 0, 0, False, "poor")
    if not 1.0 < poor < g.shop_power():
        out.append(f"quality: a Poor class weapon is {poor:.3f}, want above the NPC shops (1.0) and below the shop starter ({g.shop_power():.3f})")
    for fl, (atk, _d) in list(g.MELEE_STATS.items()) + list(g.SPEAR_STATS.items()):
        for tier in range(g.MAX_TIER + 1):
            vals = [g.melee_attack(atk, tier, x) for x in g.QUALITIES]
            if any(b - a < 1 for a, b in zip(vals, vals[1:])):
                out.append(f"quality: Floor {fl} melee attack at tier {tier} is {vals} by quality (want at least 1 apart)")
    rc = [g.refine_cost(x) for x in g.QUALITIES]
    if rc[2] is not None or rc[3] is not None:
        out.append("quality: the Weaponsmith refines only up to Fine (Masterwork is never made)")
    return out


def reward_problems():
    """S1b: what a ground pays per person against its type (GROUND_TYPES reward), from tools/gen_economy.py's model.
    Solo grounds: experience and gold against the floor's smoothed solo ladder, within 0.75x-1.5x of the type's target.
    Party levels (a group of 3-4): each member earns at least 0.95x the group target times what a solo hunter earns on
    the same ground (team hunting beats solo, DESIGN.md 7.1)."""
    import csv
    f = ROOT / "data" / "economy_rewards.csv"
    if not f.exists():
        return ["data/economy_rewards.csv is missing: run tools/gen_economy.py"]
    out = []
    for r in csv.DictReader(open(f, encoding="utf-8")):
        target = GROUND_TYPES[r["type"]]["reward"]
        if r["kind"] == "solo":
            ratio = float(r["ratio"])
            if not 0.75 * target <= ratio <= 1.5 * target:
                out.append(f"reward: {r['ground']} ({r['type']}) pays {ratio}x the floor baseline, want {target}x (0.75x-1.5x of it)")
        elif float(r["vs_solo"]) < 0.95 * target:
            out.append(f"reward: a party of four in {r['ground']} earns {r['vs_solo']}x a solo hunter there, want {target}x")
    return out


# The Vanguard's challenge and Rally Cry (Jay, 2026-12-24: "it should be a totally different spell. let rally cry be a
# buff and either exeta res ..."): the numbers are read from the spell table, so this section never drifts from the game.
def challenge_lines():
    import re
    src = (ROOT / "server/data-spirebound/lib/spirebound/spells.lua").read_text(encoding="utf-8")
    def row(name):
        m = re.search(r'\{ name = "%s",[^\n]*' % re.escape(name), src)
        line = m.group(0) if m else ""
        return {k: v for k, v in re.findall(r'(\w+) = ("[^"]*"|[\w.]+)', line)}
    c, r = row("Challenge"), row("Rally Cry")
    side = 2 * int(c.get("radius", 0)) + 1
    return ["## The Vanguard's challenge and Rally Cry (2026-12-24)",
            f"- **Challenge** (words {c.get('words')}): level {c.get('level')}, {c.get('mana')} mana, every {c.get('cd')} s; every wild "
            f"monster in the {side}x{side} around the Vanguard, bosses included, walks to them and attacks only them for {c.get('hold')} s. "
            "These are Tibia's own numbers for its challenge spell; the hold is Jay's (2026-12-23). A 7x7 upgrade comes later from a quest (FB22).",
            f"- **Rally Cry**: level {r.get('level')}, {r.get('mana')} mana, every {r.get('cd')} s; the Vanguard and their party within "
            f"{r.get('radius')} tiles move {float(r.get('speed', 0)):.0%} faster for {r.get('duration')} s and are freed from slows. It challenges "
            "nothing. Up for about a third of the time: weaker and shorter than the Arcanist's Tailwind (level 40), and no damage shield, "
            "so it does not double the Standard of Defiance (Claude's call, Jay can veto).", ""]


# Boss mechanics (design docs/superpowers/specs/2026-12-23-boss-mechanics-floors-1-2-design.md): each telegraphed
# mechanic's warning and damage, read from the boss scripts' own tables (NAME_MS = warning, NAME = { min, max }), and what
# it costs a level-30 and a level-50 character of each kind who ignores it. Health: 185 at level 8, then 5 (casters),
# 10 (Ranger) or 15 (Vanguard) a level.
BOSS_MECHANICS = [
    # (boss, the script, its table, [(key, name, what to do)])
    ("Axe-Lord of the Stair", "bosses_floor1.lua", "SpireBoss.AXE", [
        ("CLEAVE", "Marked Cleave (every 8 s; was a 1-tile mark every 6 s)", "step off the orange 3x3"),
        ("CLOSER", "Come Closer (phases 2-3, every 50 s in phase 2)", "stand within 4 of him (on the teal)"),
        ("WHIRL", "Whirl (phases 2-3, 25 s after Come Closer)", "get off the orange within 2 of him"),
        ("CUT", "The Stair Cut (phase 3, two waves 4 s apart; never enraged)", "step onto the teal stripe each wave"),
    ]),
    ("Gate Hound", "bosses_floor1.lua", "SpireBoss.HOUND", [
        ("HOWL", "The Howl (every 20 s)", "step in to his side, out to 3, or behind a pillar"),
        ("LUNGE", "Lunge (every 15 s, at the furthest within 3-8)", "step sideways out of the orange lane"),
        ("SCORCH", "Scorch Circle (at 50% and 25%; fire 2-5 tiles out)", "stand on the teal tiles next to him"),
    ]),
    # Floor 2: one warning for all (F2.WARN_MS), the damage in F2.DMG; "MS|DMG" reads them from anywhere in the script
    ("Horn Brute", "bosses_floor2.lua", None, [
        ("F2.WARN_MS|brute_charge", "The Charge (every 14 s, 9 s below 35%)", "step out of the lane; a wall behind you stuns him"),
        ("F2.WARN_MS|brute_stamp", "The Stamp (every 20 s; was 17)", "spread out off each other's orange 3x3"),
        ("F2.RUSH_IN_MS|rush_in", "Bull Rush In (at 50% and 20%)", "stand on the teal ring within 2 of him"),
    ]),
    ("Crowned Aurochs", "bosses_floor2.lua", None, [
        ("F2.WARN_MS|sweep", "Horn sweep (every 9 s, 8 s below 30%; was 7 / 6)", "don't stand in front of him by the tank"),
        ("F2.WARN_MS|aurochs_charge", "The Charge (phases 1 and 3)", "out of the 3-wide lane, or behind a pillar"),
        ("F2.WARN_MS|stampede", "Stampede (phase 2, every 18 s)", "onto a teal line between the bands"),
        ("F2.SHADOW_MS|shadow", "Crown's Shadow (phases 2-3, every 30 s)", "stand on the teal ring within 2 of him"),
        ("F2.WARN_MS|ring", "Quake Rings (phase 3, every 10 s, four rings 0.7 s apart)", "step in behind a passing ring"),
    ]),
    ("Sluice Warden", "underkeep_bosses.lua", None, [
        ("U.WARN_MS|flood", "The Flood (every 14 s; was 1 s of warning)", "onto a teal dry row"),
        ("U.UNDERTOW_MS|undertow", "Undertow (at 50%; slowed 3 s after)", "stand on the teal tiles next to him"),
    ]),
    ("Drain Matron", "underkeep_bosses.lua", None, [
        ("U.SICK_MS|burst", "Drain Sickness (every 16 s; the carrier's 5x5 now orange)", "the carrier walks away; others keep off the orange"),
        ("U.SILT_MS|silt", "Silt Bloom (every 20 s, up to three pools; plus poison)", "step off the orange 3x3"),
    ]),
    # step 5: one each (boss_one_mech.lua, O.DEFS: key "ONE|<monster>")
    ("Old Tusk", "boss_one_mech.lua", None, [("ONE|Old Tusk", "Gore Charge (every 13 s; his random charge is gone)", "out of the 6-tile lane")]),
    ("Hollowfang", "boss_one_mech.lua", None, [("ONE|Hollowfang", "Pounce (every 12 s, at the furthest; its random charge is gone)", "off the orange 3x3")]),
    ("Briar Mother", "boss_one_mech.lua", None, [("ONE|Briar Mother", "Thorn Ring (every 15 s; plus poison)", "in close, on the teal")]),
    ("Drowned Warden", "boss_one_mech.lua", None, [("ONE|Drowned Warden", "Tide Pull (every 16 s; pulled 2 tiles in)", "stand on the teal next to him")]),
    ("Ironpurse", "boss_one_mech.lua", None, [("ONE|Ironpurse", "Caltrops (every 18 s; they stay 10 s, the same again each second)", "off the orange, and stay off")]),
    ("The Unfinished", "boss_one_mech.lua", None, [("ONE|The Unfinished", "Collapse (every 16 s)", "get 3 tiles away")]),
    ("Greymane", "boss_one_mech.lua", None, [("ONE|Greymane", "Pack Howl (every 14 s)", "off the ring 2 tiles out")]),
    ("The Hive Regent", "boss_one_mech.lua", None, [("ONE|The Hive Regent", "Swarm Cloud (every 18 s, three 3x3; plus poison)", "off the orange")]),
    ("Old Bellwether", "boss_one_mech.lua", None, [("ONE|Old Bellwether", "Bell Charge (every 15 s)", "out of the lane")]),
    ("Sunscale", "boss_one_mech.lua", None, [("ONE|Sunscale", "Sun Glare (every 18 s, 2-4 tiles out)", "in close, on the teal")]),
]


def boss_health(level, per):
    return 185 + per * (level - 8)


def boss_mechanics_lines():
    out = ["## Boss mechanics (2026-12-23)",
           "Every warned mechanic: the red fangs (effect 448) mean leave that tile, the round mint light (449) means stand there; never under "
           "1.8 s of warning. Each is paid for: the boss lands no ordinary blow while a big one winds up, and the random "
           "marks come less often. Damage is before the enrage timer. The last columns: one ignored hit at its most, as a "
           "share of a level-30 / level-50 character's health (caster, Ranger, Vanguard; more with gear).", "",
           "| Boss | Mechanic | Answer | Warning | Damage | Level 30 caster / Ranger / Vanguard | Level 50 |",
           "|---|---|---|---|---|---|---|"]
    for boss, script, table, rows in BOSS_MECHANICS:
        src = (ROOT / "server/data-spirebound/scripts/spirebound" / script).read_text(encoding="utf-8")
        m = re.search(re.escape(table) + r"\s*=\s*\{(.*?)\n\}", src, re.S) if table else None
        body = m.group(1) if m else ""
        for key, name, answer in rows:
            if key.startswith("ONE|"):
                block = re.search(r'\["' + re.escape(key[4:]) + r'"\]\s*=\s*\{(.*?)\n\t?(?:\["|\})', src, re.S)
                blk = block.group(1) if block else ""
                ms = re.search(r"\bms\s*=\s*(\d+)", blk)
                dmg = re.search(r"\bdmg\s*=\s*\{\s*(-?\d+),\s*(-?\d+)\s*\}", blk)
            elif "|" in key:
                msname, dkey = key.split("|")
                ms = re.search(r"(?:^|[\s,])" + re.escape(msname) + r"\s*=\s*(\d+)", src, re.M)
                dmg = re.search(r"\b" + dkey + r"\s*=\s*\{\s*(-?\d+),\s*(-?\d+)\s*\}", src)
            else:
                ms = re.search(r"\b" + key + r"_MS\s*=\s*(\d+)", body)
                dmg = re.search(r"\b" + key + r"\s*=\s*\{\s*(-?\d+),\s*(-?\d+)\s*\}", body)
            if not (ms and dmg):
                out.append(f"| {boss} | {name} | {answer} | ? | ? (not found in {script}) | | |")
                continue
            lo, hi = abs(int(dmg.group(1))), abs(int(dmg.group(2)))
            share = lambda lvl: " / ".join(f"{hi / boss_health(lvl, per):.0%}" for per in (5, 10, 15))
            out.append(f"| {boss} | {name} | {answer} | {max(int(ms.group(1)), 1800) / 1000:.1f} s | {lo}-{hi} | {share(30)} | {share(50)} |")
    return out + [""]


def main(argv):
    monsters, floors, prices, houses, tasks = load_game()
    if "--selftest" in argv:
        bad = dict(prices)
        bad["_pairs"] = {**prices["_pairs"], "test potion": (100, 150)}
        _rows, probs = rows_and_problems(monsters, floors, bad, houses, tasks)
        assert any("price loop: test potion" in p for p in probs), "the check must fail on a bad price"
        greedy = tasks + [dict(id="t_greedy", monster=floors[2]["camp"][0], count=10, gold=10 ** 6)]
        _rows, probs = rows_and_problems(monsters, floors, prices, houses, greedy)
        assert any("t_greedy" in p for p in probs), "the check must fail on an overpaid task"
        m0 = floors[2]["camp"][0]
        greedy_xp = tasks + [dict(id="t_greedy_xp", monster=m0, count=10, gold=1, xp=10 * monsters[m0]["xp"])]
        _rows, probs = rows_and_problems(monsters, floors, prices, houses, greedy_xp)
        assert any("t_greedy_xp" in p for p in probs), "the check must fail on a task that pays too much experience"
        global TASK_XP_SHARE, TASK_CLIMB_WARN_ONLY
        was, TASK_XP_SHARE, warn = TASK_XP_SHARE, 3.0, TASK_CLIMB_WARN_ONLY   # tasks that outrun a floor's hours...
        TASK_CLIMB_WARN_ONLY = False
        _rows, probs = rows_and_problems(monsters, floors, prices, houses, tasks)
        assert any("a day with tasks" in p for p in probs), "...must fail the check when the guard is on"
        TASK_CLIMB_WARN_ONLY = True
        _rows, probs = rows_and_problems(monsters, floors, prices, houses, tasks)
        assert not any("a day with tasks" in p for p in probs) and WARNINGS, "...and only warn while it is a warning"
        TASK_XP_SHARE, TASK_CLIMB_WARN_ONLY = was, warn
        assert task_pay(1000, 1) == 1000 and task_pay(1000, 3) == 700 and task_pay(1000, 4) == int(1000 * TASK_XP_SHARE)
        # Q178: Floor 3's monsters at the experience they gave before the fix must fail the check (and the real ones pass)
        assert not floor_pay_problems(monsters, floors), floor_pay_problems(monsters, floors)
        poor3 = {**monsters, **{c: dict(monsters[c], xp=monsters[c]["xp"] / 3.45) for c in floors[3]["camp"]}}
        _rows, probs = rows_and_problems(poor3, floors, prices, houses, tasks)
        assert any("Floor 3 pays" in p and "nobody would climb" in p for p in probs), "a floor that pays less than the one below must fail"
        # QA5: broken weapon-quality entries must fail the check (and the real ones pass)
        assert not quality_problems(), quality_problems()
        broken = {"QUALITY": {"poor": 0.95, "average": 1.0, "fine": 1.05, "masterwork": 1.30}}   # Masterwork worth 7 tiers
        assert any("tier must matter more" in p for p in quality_problems(broken)), "a too-strong Masterwork must fail"
        assert any("limit on bad luck" in p for p in quality_problems({"PITY_TIMES": 3})), "a 3x bad-luck limit must fail"
        import gen_gear as _g
        hand = dict(_g.generated_quality(), hard=_g.generated_quality()["hard"] * 4)       # a hand-edited, 4x too generous table
        assert any("any hard weapon takes" in p for p in quality_problems({"_TEST_GENERATED": hand})), "a broken drop table must fail"
        cruel = dict(_g.generated_quality(), cap=_g.generated_quality()["cap"] * 3)         # the bad-luck limit set at 3x
        assert any("limit on bad luck is kill" in p for p in quality_problems({"_TEST_GENERATED": cruel})), "a cruel cap must fail"
        # AR1 the Armoury: a found rung far above the quest weapon, a raid too small for the boss and one kind well ahead
        # of the others must each fail (and the real numbers pass)
        assert not _g.armoury_problems(), _g.armoury_problems()
        assert any("want 1.05-1.15" in p for p in _g.armoury_problems({"FOUND_POWER": (0.40, 0.0075)})), "a too-strong found rung must fail"
        assert any("over 5 minutes" in p for p in _g.armoury_problems({"BOSS_CHECK": {1: dict(_g.BOSS_CHECK[1], raid=2)}})), "a raid too small must fail"
        assert any("ahead of another" in p for p in _g.armoury_problems({"KIND_SHAPE": dict(_g.KIND_SHAPE, axe=(0.10, 0.45))})), "an axe well ahead must fail"
        import floor2_monsters                     # HL7: Floor 2 materials ten times too dear must fail
        dear = {k: v * 10 for k, v in floor2_monsters.material_prices(monsters).items()}
        assert any("materials pay" in p for p in floor2_monsters.problems(monsters, dear)), "dear Floor 2 materials must fail"
        assert not floor2_monsters.problems(monsters), floor2_monsters.problems(monsters)
        import gen_mounts                          # HL10: a mount faster than the rest, or riding worth 30 levels, must fail
        _keep = gen_mounts.MOUNTS[0].get("speed")
        gen_mounts.MOUNTS[0]["speed"] = gen_mounts.MOUNT_SPEED + 5
        assert any("its own speed" in p for p in gen_mounts.problems()), "a faster mount must fail"
        gen_mounts.MOUNTS[0].pop("speed")
        _ms = gen_mounts.MOUNT_SPEED
        gen_mounts.MOUNT_SPEED = 30 * gen_mounts.SPEED_PER_LEVEL
        assert any("levels of speed" in p for p in gen_mounts.problems()), "riding worth 30 levels must fail"
        gen_mounts.MOUNT_SPEED = _ms
        assert not gen_mounts.problems(), gen_mounts.problems()
        ok = {c: {10: 0.2, 20: 0.5} for c in FOLD_CLASSES}
        good = fold_lua(fold_table(ok))
        assert not fold_problems(ok, written=good), fold_problems(ok, written=good)
        tv = dict(fold_table(ok)["Vanguard"])
        assert abs(tv[1] * 0.8 - 1) < 0.001 and abs(tv[20] * 0.5 - 1) < 0.001, "the fold must give back exactly what the skills dealt"
        ta, flat = dict(fold_table(ok)["Arcanist"]), {c: {10: 0.0, 22: 0.0} for c in FOLD_CLASSES}
        tf = fold_table(flat)["Arcanist"]
        assert tf[0] == (1, 1.0) and tf[-1] == (CASTER_STEP_TO, CASTER_STEP["Arcanist"]) and dict(tf)[16] == 1.15, f"the casters' step must rise from 10 to 22: {tf}"
        assert fold_table(flat)["Vanguard"] == [(1, 1.0)], "the casters' step is not for the fighters"
        assert any("outside 1 to" in p for p in caster_step_problems({"Arcanist": 1.6, "Mystic": 1.3})), "a casters' step over the limit must fail"
        assert any("only" in p for p in caster_step_problems({"Arcanist": 1.3, "Mystic": 1.3, "Ranger": 1.1})), "a fighter with a casters' step must fail"
        ranks_ok = "CASTS = { 400, 2500 },\nBONUS = { 0, 0.05, 0.10 },\nWARD_CASTS = { 40, 250 },\nWARD_COST = { 1, 0.9, 0.8 },"
        assert not rank_problems(ranks_ok), rank_problems(ranks_ok)
        assert any("strength per rank" in p for p in rank_problems(ranks_ok.replace("0.10", "0.25"))), "a rank 3 worth 25% must fail"
        assert any("mana per point" in p for p in rank_problems(ranks_ok.replace("0.8 }", "0.5 }"))), "a shield at half cost must fail"
        assert any("casts for rank" in p for p in rank_problems(ranks_ok.replace("400", "40", 1))), "rank 2 in an evening must fail"
        assert not rank_problems(), rank_problems()
        assert abs(tv[15] * 0.65 - 1) < 0.002 and max(tv) == 20, "a straight line between the measured levels, held after the last"
        assert any("outside 1 to" in p for p in fold_problems({c: {10: 0.7} for c in FOLD_CLASSES}, written=good)), "a fold over the limit must fail"
        assert any("no measured damage" in p for p in fold_problems({**ok, "Mystic": None}, written=good)), "an unmeasured class must fail"
        assert any("not what tools/balance.py writes" in p for p in fold_problems(ok, written="-- edited by hand")), "a hand-edited fold must fail"
        cell = lambda cls, k, m: dict(cls=cls, ground="g", kills_h=k, manaPots_h=m)
        runs = lambda k, m: (dict(cells=[cell(c, 100, 20) for c in CLASSES]), dict(cells=[cell(c, k, m) for c in CLASSES]))
        assert not fold_problems(ok, after=runs(95, 22), written=good)
        assert any("kills 80 an hour" in p for p in fold_problems(ok, after=runs(80, 20), written=good)), "slower kills must fail"
        assert any("mana potions" in p for p in fold_problems(ok, after=runs(100, 40), written=good)), "more mana must fail"
        print("balance selftest: OK (a bad price, an overpaid task and broken weapon qualities all fail the check)")
        return 0
    rows, problems = rows_and_problems(monsters, floors, prices, houses, tasks)
    problems += spawn_rule_problems()
    problems += gear_problems()
    problems += fare_problems()                    # R10b: the fares between the floor towns
    problems += quality_problems()                 # QA5 weapon qualities
    import gen_gear as _ar                         # AR1 the Armoury: boss clear, found rungs 5-15% up, kinds even, ladders rise
    problems += _ar.armoury_problems() + _ar.ar2_problems()
    problems += reward_problems()
    import house_ladder                            # the housing ladder rises by grade, by move and by floor
    problems += house_ladder.problems(house_ladder.ladder(rows))
    import gen_adventure                           # AD4/AD5: roamers and dig spots fit their grounds and danger budgets
    problems += gen_adventure.problems()
    import gen_depth                               # QA1/FD2/FD5: meals stay small next to gear, features stay small, Works sink gold
    gen_depth.build()
    problems += gen_depth.problems()
    import gen_dusk                                # Floor 1's last levels: Dusk keeps the band's hours and the danger budgets
    gen_dusk.build()
    problems += gen_dusk.problems()
    import gen_teasers                             # FU2/FU3: teasers stay rare and unsellable, the Stair Camp stays fair
    gen_teasers.build()
    problems += gen_teasers.problems()
    import gen_rewards                             # rewards worth keeping: armour ladder, no gold fountain, boss pity, quest keeps
    problems += gen_rewards.problems()
    import gen_companions                          # AI4 hired companions: 60% of a player, 10% of an hour's income, the share
    problems += gen_companions.problems()
    import floor2_monsters                         # HL7: every Floor 2 monster drops a material, priced to the floor's coins
    problems += floor2_monsters.problems(monsters)
    import economy_floor2                          # HL8: Floor 2's supply check, materials' uses and hours (Q149)
    problems += economy_floor2.problems()
    import gen_mounts                              # HL10: one riding speed for every mount (ten levels' worth), the calf's limit
    problems += gen_mounts.problems()
    # QA1 (cooking design 4: "food never beats gear"): a Masterwork Floor 1 meal's damage bonus stays under a share of
    # what Floor 1's best weapon adds over a fresh one
    import gen_gear as _gg
    gear_gain = _gg.weapon_power(1, _gg.MAX_TIER, 10, True) - 1
    top = max(gen_depth.FAMILIES[d["family"]]["per"][gen_depth.tier_of(d["level"]) - 1] for d in gen_depth.DISHES
              if d["family"] in ("spiced", "broth")) / 100 * gen_depth.QUALITY[0][2]
    if top > gen_depth.MEAL_CEILING_SHARE * gear_gain:
        problems.append(f"cooking: a Masterwork Floor 1 meal adds {top:.1%} damage, over {gen_depth.MEAL_CEILING_SHARE:.0%} of the gear's {gear_gain:.0%}")
    FOLD_LUA.write_bytes(fold_lua(fold_table()).encode("utf-8"))     # (LF line ends, as the other generated Lua)
    problems += fold_problems()
    problems += caster_death_problems()
    # the check proves itself: a planted measurement over the limit must fail and one under it must pass
    if not caster_death_problems([("planted", "Mystic", 11, 1.0, 3, "-", "-")]) or caster_death_problems([("planted", "Mystic", 11, 1.0, 1, "-", "-")]):
        problems.append("the careful solo caster's death limit check does not work")
    write(rows, problems, tasks)
    print(f"wrote BALANCE.md, data/balance_floors.csv and tasks_floors.lua ({len(rows)} floors, {len(tasks)} tasks)")
    if WARNINGS:
        print("BALANCE WARNINGS (not failing):\n" + "\n".join(WARNINGS))
    if problems:
        print("BALANCE PROBLEMS:\n" + "\n".join(problems))
        if "--check" in argv:
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
