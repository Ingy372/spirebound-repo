#!/usr/bin/env python3
"""Floor 1's last levels and its evening loop (docs/superpowers/specs/2026-12-07-floor1-last-levels-design.md):
Dusk writs, the Dusk elites, the band's tasks, the last story's rewards, the bestiary page and the trophy shelf.

One table, generated files (never hand-edit them):
    server/data-spirebound/lib/spirebound/dusk_data.lua   read by lib/spirebound/dusk.lua and evening.lua
The Dusk elites are monsters: tools/gen_monsters.py takes them from `elite_monsters()` here.

Money and experience come from the Floor 1 economy model (data/economy_rewards.csv, tools/gen_economy.py) and the
danger budgets from tools/balance.py. `problems()` is called by `python tools/balance.py --check`.
Every number here is Claude's call (Jay can veto).
Usage: python tools/gen_dusk.py
"""
from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_LUA = ROOT / "server/data-spirebound/lib/spirebound/dusk_data.lua"
sys.path.insert(0, str(ROOT / "tools"))

GOLD, PLAT = 3031, 3035
ROUGH, CUT, FLAWLESS, EMBER, MAP = 16124, 16119, 16120, 9636, 5706
STRONG_HP, GREAT_HP = 236, 239

# ---------------------------------------------------------------- the band and the targets
BAND = (31, 35)
LEVEL = 33                      # the band's middle: Dusk packs are scaled to a hunter of this level
MIN_LEVEL = 30                  # who may buy a writ
TOP_GROUNDS = ("old_quarry", "fallen_bastion")   # the floor's top solo grounds (the plan's levels 26-30)
XP_TIMES = 1.25                 # Dusk hunting pays this many times the top ground's experience an hour ...
GOLD_TIMES = 1.15               # ... and this many times its gold
XP_CEILING, GOLD_CEILING = 1.5, 1.5   # the checks: never more than half again (the band's hours must hold)
XP_FLOOR = 1.1                  # and always more than the top ground, or nobody would bother
BAND_HOURS_MIN = 2.0            # levels 31-35 must stay at least this many plan hours even hunting only at Dusk

WRIT_MINUTES = 45
WRIT_COOLDOWN_H = 20
WRIT_FEE_MINUTES = 10           # the writ costs about 10 minutes of the top ground's gold (a gold sink)
ELITE_AFTER = 30                # the Dusk elite comes out after this many Dusk kills by the writ's party
SPAWN_EVERY = 25                # seconds between Dusk packs while the party is inside the ground
GATE_QUIET = 10                 # no Dusk pack within this many tiles of the ground's gate (only the gate stays quiet)
SPAWN_NEAR = (5, 9)             # a pack comes out this many tiles from the hunter (Ambush: 1-2)

# The eight grounds and their Dusk versions. kinds: the ground's own monsters a Dusk pack is made of (first = most).
# pack: monsters in one pack; alive: the most Dusk monsters out at once for one writ (checked against the danger budget).
GROUNDS = {
    "burrow_hills": dict(kinds=["Burrow Mole"], pack=3, alive=6, trick="undermine",
                         elite=dict(name="The Undermother", look=2361, corpse=27646, race="blood",
                                    trick_text="a hurt Dusk mole vanishes and comes up beside another party member")),
    "wolf_copse": dict(kinds=["Meadow Wolf", "Grey Alpha"], pack=4, alive=8, trick="howl",
                       elite=dict(name="Duskfang", look=2330, corpse=5968, race="blood",
                                  trick_text="when one Dusk wolf is hurt, every Dusk wolf near it speeds up")),
    "reed_marsh": dict(kinds=["Reed Snapper"], pack=3, alive=6, trick="undertow",
                       elite=dict(name="Old Siltjaw", look=2332, corpse=6073, race="blood",
                                  trick_text="a Dusk snapper's bite can slow you hard for a moment")),
    "thornsnap_hollow": dict(kinds=["Thornsnap"], pack=3, alive=6, trick="seeds",
                             elite=dict(name="Gloamthorn", look=2362, corpse=6047, race="venom",
                                        trick_text="a Dusk thornsnap leaves poison on the ground where it dies")),
    "shard_fields": dict(kinds=["Field Shardling"], pack=3, alive=6, trick="refract",
                         elite=dict(name="The Dimming Prism", look=2363, corpse=16177, race="undead",
                                    trick_text="a Dusk shardling throws part of the damage it takes back at its attacker")),
    "bandit_road": dict(kinds=["Road Bandit", "Bandit Crossbowman", "Hedge Hexer"], pack=3, alive=6, trick="ambush",
                        elite=dict(name="Lanternless Kett", look=2202, corpse=18050, race="blood",
                                   trick_text="Dusk packs come out right beside you, not ahead")),
    "old_quarry": dict(kinds=["Ruin Sentinel", "Ruin Archer"], pack=3, alive=5, trick="rockfall",
                       elite=dict(name="The Grey Foreman", look=2335, corpse=13865, race="undead",
                                  trick_text="a shadow marks the tile under a Dusk fighter's target, then rock falls there")),
    "fallen_bastion": dict(kinds=["Ruin Archer", "Ruin Sentinel"], pack=3, alive=5, trick="rally",
                           elite=dict(name="Vigil-Captain Ossery", look=2214, corpse=18074, race="undead",
                                      trick_text="when a Dusk fighter falls, the others near it heal")),
}
ELITE_HP = 2800                 # a Dusk elite: a hard fight for one level-33 hunter, a quick one for a party
ELITE_XP_MINUTES = 6            # its experience: about 6 minutes of Dusk hunting
ELITE_WEIGHT = 3.0              # how much it counts against the danger budget (a floor boss counts 3)
ELITE_HIT = 150                 # its strongest hit, at most (level 33: about 400-600 health)

# The Dusk loot line: extra coins on every Dusk kill (to reach the gold target) and these chances (existing items)
LOOT_LINE = [(ROUGH, 0.03, 1), (CUT, 0.006, 1), (EMBER, 0.004, 1), (MAP, 0.004, 1)]

# The week (reset Monday) and the lifetime titles
WEEK_STEPS = [dict(marks=3, points=5, items=[(CUT, 2)], text="5 task points and 2 cut Hearth Shards"),
              dict(marks=6, points=0, items=[(FLAWLESS, 1)], text="a flawless Hearth Shard")]
MARK_TITLES = [(10, "Duskwalker"), (30, "Warden of the Dusk")]
TASK_POINTS_WORTH = 0         # (task points buy cosmetics and short boosts only: no gold value)

# The band's tasks at Taskmaster Rhen (level 30): counted on Dusk kills only
BAND_TASKS = [dict(id="t1_dusk", monster="Dusk-touched monster", count=60, points=3, kind="dusk"),
              dict(id="t1_duskelite", monster="Dusk elite", count=2, points=4, kind="elite")]

# "After the Last Page": three quests from Archivist Maren (levels 31, 33, 35); experience is about 10-15 minutes of
# Dusk hunting each (like the First Climb's chapters)
ERRANDS = [dict(id="e1_shadow", level=31, minutes=10, gold=3000),
           dict(id="e2_linnet", level=33, minutes=12, gold=3500),
           dict(id="e3_watch", level=35, minutes=15, gold=5000, flawless=1, title="Last of the Watch")]

# ---------------------------------------------------------------- the evening loop
# The Floor 1 bestiary: open-world monsters only (the Underkeep and the hidden beasts are secrets: nothing may point at
# them). kills needed per entry by kind.
BESTIARY_KILLS = {"small": 10, "camp": 100, "elite": 5, "roamer": 1, "dusk": 1, "boss": 1}
BESTIARY = [
    ("Pen Rat", "small"), ("Meadow Hare", "small"), ("Dapple Fawn", "small"), ("Thistle Hen", "small"),
    ("Acorn Squirrel", "small"),
    ("Field Rat", "camp"), ("Hopper Toad", "camp"), ("Mire Toad", "camp"), ("Sproutling", "camp"), ("Meadow Wasp", "camp"),
    ("Bristle Boar", "camp"), ("Burrow Mole", "camp"), ("Meadow Wolf", "camp"), ("Grey Alpha", "camp"),
    ("Reed Snapper", "camp"), ("Thornsnap", "camp"), ("Field Shardling", "camp"), ("Road Bandit", "camp"),
    ("Bandit Crossbowman", "camp"), ("Hedge Hexer", "camp"), ("Bandit Captain", "camp"), ("Ruin Sentinel", "camp"),
    ("Ruin Archer", "camp"), ("Stonehorn Ram", "camp"), ("Stairwarden", "camp"),
    ("Old Bristleback", "elite"), ("Moonhowl", "elite"), ("Mossback Snapper", "elite"), ("Blackthorn", "elite"),
    ("Prism Shardling", "elite"), ("Granite Warden", "elite"),
    ("Goldback Toad", "roamer"), ("Frenzied Boar", "roamer"), ("Pale Stag", "roamer"), ("The Paymaster", "roamer"),
    ("Gate Hound", "boss"), ("Axe-Lord of the Stair", "boss"),
] + [(g["elite"]["name"], "dusk") for g in GROUNDS.values()]
BESTIARY_REWARDS = [dict(third=1, title="Field Naturalist"),
                    dict(third=2, aura="hunters_tally", auraName="Hunter's Tally"),
                    dict(third=3, title="Floor 1 Bestiarist")]
SHELF_TITLE = "Keeper of the Shelf"
SECRET_FLOOR_TITLE = "Cartographer of Floor %d"   # DESIGN.md 8.1: "Cartographer" for every secret on a floor


# ---------------------------------------------------------------- model
def eco():
    out = {}
    for r in csv.DictReader(open(ROOT / "data/economy_rewards.csv", encoding="utf-8")):
        if r["kind"] == "solo":
            out[r["id"]] = r
    return out


def grounds_data():
    text = (ROOT / "server/data-spirebound/lib/spirebound/wilds_data.lua").read_text(encoding="utf-8")
    return {m[0]: dict(title=m[1], type=m[2], lo=int(m[3]), hi=int(m[4])) for m in
            re.findall(r'\{ id = "([a-z_]+)", title = "([^"]*)", type = "([a-z]+)".*?lo = (\d+), hi = (\d+)', text)}


def targets():
    e = eco()
    xp = max(float(e[g]["per_person_base_xp_h"]) for g in TOP_GROUNDS)
    gold = max(float(e[g]["per_person_gold_h"]) for g in TOP_GROUNDS)
    return xp, gold


def model():
    """Per ground: health and hit multipliers, the extra experience and coins per Dusk kill, the danger it brings."""
    from balance import kills_per_hour, coin_value, weight, budget, dps
    from gen_monsters import MONSTERS
    gd = grounds_data()
    top_xp, top_gold = targets()
    want_xp, want_gold = top_xp * XP_TIMES, top_gold * GOLD_TIMES
    ref_hp = sum(MONSTERS[k]["hp"] for k in ("Ruin Sentinel", "Ruin Archer")) / 2
    out = {}
    for gid, g in GROUNDS.items():
        d = gd[gid]
        mid = (d["lo"] + d["hi"]) / 2
        kinds = g["kinds"]
        hp = sum(MONSTERS[k]["hp"] for k in kinds) / len(kinds)
        xp = sum(MONSTERS[k]["xp"] for k in kinds) / len(kinds)
        coins = sum(coin_value(MONSTERS[k]["loot"]) for k in kinds) / len(kinds)
        hp_times = round(min(4.0, max(1.3, ref_hp * 1.3 / hp)), 2)    # a Dusk monster takes about as long as a top-ground one
        hit_times = round(min(2.6, max(1.2, (LEVEL / mid) ** 0.9)), 2)  # hits scaled from the ground's level to 33
        kph = kills_per_hour(hp * hp_times, LEVEL)
        bonus_xp = max(0, int(want_xp / kph - xp))           # base experience added to each Dusk kill (stage applied in game)
        bonus_gold = max(0, int(want_gold / kph - coins))    # coins added to each Dusk body
        # danger to a level-33 hunter, as a share of the ground's deep band to a hunter of the ground's own level:
        # damage relative to health (hits x mid/33) times time alive (health x dps(mid)/dps(33))
        rel = hit_times * (mid / LEVEL) * hp_times * dps(mid) / dps(LEVEL)
        load = sum(weight(kinds[i % len(kinds)]) for i in range(g["alive"])) * rel
        out[gid] = dict(mid=mid, type=d["type"], title=d["title"], hp_times=hp_times, hit_times=hit_times, kph=round(kph),
                        bonus_xp=bonus_xp, bonus_gold=bonus_gold, rel=round(rel, 2), load=round(load, 1),
                        deep=budget(d["type"], "deep"), nest=budget(d["type"], "nest"),
                        xp_h=round((xp + bonus_xp) * kph), gold_h=round((coins + bonus_gold) * kph))
    return out


def elite_xp():
    top_xp, _ = targets()
    return int(top_xp * XP_TIMES * ELITE_XP_MINUTES / 60 / 10) * 10


def elite_monsters():
    """The eight Dusk elites as tools/gen_monsters.py monster entries (existing looks, no colour change)."""
    out = {}
    xp = elite_xp()
    for gid, g in GROUNDS.items():
        e = g["elite"]
        kinds = g["kinds"]
        ranged = gid in ("bandit_road", "old_quarry", "fallen_bastion", "shard_fields")
        attacks = [("melee", -60, -ELITE_HIT)]
        if gid == "reed_marsh":
            attacks.append(("slow", -220, 2500, 1, "CONST_ME_WATERSPLASH"))
        elif gid == "thornsnap_hollow":
            attacks.append(("slow", -160, 2500, 3, "CONST_ME_CARNIPHILA"))
        elif gid == "shard_fields":
            attacks.append(("energy", -60, -130, 4))
        elif gid == "wolf_copse":
            attacks.append(("howl", -50, -110, 2))
        elif gid == "bandit_road":
            attacks += [("bolt", -50, -120, 6), ("drunk", 0, 4000, 3)]
        elif gid in ("old_quarry", "fallen_bastion"):
            attacks.append(("cleave", -60, -130, 1))
        else:
            attacks.append(("physical", -50, -110, 3))
        summons = [(kinds[0], 2)] if gid in ("burrow_hills", "bandit_road") else []
        out[e["name"]] = dict(
            desc=e["name"].lower() if not e["name"].startswith("The ") else "the " + e["name"][4:].lower(),
            look=(e["look"], 0, 0, 0, 0, 0), corpse=e["corpse"], hp=ELITE_HP, xp=xp, speed=120, race=e["race"],
            attacks=attacks, armor=24, defense=24, light=(3, 132), dist=3 if ranged else 1,
            loot=[(GOLD, 100000, 100), (PLAT, 100000, 6), (CUT, 50000, 1), (FLAWLESS, 8000, 1), (STRONG_HP, 40000, 3),
                  (GREAT_HP, 20000, 2)],
            voices=["The light is going.", "Dusk belongs to us."], summons=summons, events=["SpireDuskElite"])
    return out


def band_hours_at_dusk():
    """Levels 31-35 if every hour were Dusk hunting (the fastest the plan allows), in plan hours (plain stages)."""
    from balance import xp_for, stage
    m = model()
    best = max(v["xp_h"] for v in m.values())
    return sum((xp_for(l + 1) - xp_for(l)) / (best * stage(l)) for l in range(*BAND))


def band_task_hours():
    """The band's average task at Taskmaster Rhen, in hours of Dusk hunting (the 60 Dusk kills, or two writs' elites)."""
    m = model()
    kph = sum(v["kph"] for v in m.values()) / len(m)
    hours = [t["count"] / kph if t["kind"] == "dusk" else t["count"] * (ELITE_AFTER / kph + 0.1) for t in BAND_TASKS]
    return sum(hours) / len(hours)


def band_hours_at_dusk_tasks():
    """{hours a day: plan hours} for levels 31-35 hunting only at Dusk with a band task always taken: the game pays the
    day's first three hand-ins (the daily tasks) 100/70/70% of their kills' base experience and every later one the
    share (lib/spirebound/tasks.lua, Jay Q170), on top of the kills; counted the way tools/balance.py counts each floor."""
    from balance import task_day_hours, TASK_HOURS_A_DAY
    plain, th = band_hours_at_dusk(), band_task_hours()
    return {h: task_day_hours(plain, th, h) for h in TASK_HOURS_A_DAY}


def writ_fee():
    _, gold = targets()
    return int(round(gold * WRIT_FEE_MINUTES / 60 / 100) * 100)


def band_task_rows():
    from balance import TASK_GOLD_SHARE, task_xp
    m = model()
    gold_h = sum(v["gold_h"] for v in m.values()) / len(m)
    kph = sum(v["kph"] for v in m.values()) / len(m)
    dusk_kill_xp = sum(v["xp_h"] / v["kph"] for v in m.values()) / len(m)   # a Dusk kill's base experience, with its bonus
    rows = []
    for t in BAND_TASKS:
        if t["kind"] == "dusk":
            hours = t["count"] / kph
            xp = task_xp(t["count"], dusk_kill_xp)
            killxp = int(t["count"] * dusk_kill_xp)
        else:   # one elite = one writ's 30 Dusk kills plus the fight
            hours = t["count"] * (ELITE_AFTER / kph + 0.1)
            xp = task_xp(t["count"], elite_xp())
            killxp = t["count"] * elite_xp()
        cap = TASK_GOLD_SHARE * gold_h * hours
        step = 100 if cap >= 2000 else 10
        # Jay, 2026-12-23: tasks pay experience too (the share is tools/balance.py's TASK_XP_SHARE)
        rows.append(dict(t, gold=max(step, int(cap * 0.8) // step * step), xp=xp, killXp=killxp, cap=round(cap), minLevel=MIN_LEVEL))
    return rows


def errand_rows():
    top_xp, _ = targets()
    out = []
    for e in ERRANDS:
        out.append(dict(e, exp=int(top_xp * XP_TIMES * e["minutes"] / 60 / 100) * 100))
    return out


# ---------------------------------------------------------------- output
def lua(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return repr(v)
    if isinstance(v, str):
        return '"' + v.replace("\\", "\\\\").replace('"', '\\"') + '"'
    if isinstance(v, (list, tuple)):
        return "{ " + ", ".join(lua(x) for x in v) + " }"
    if isinstance(v, dict):
        return "{ " + ", ".join(f"{k} = {lua(x)}" for k, x in v.items()) + " }"
    raise TypeError(v)


def build():
    m = model()
    L = ["-- Generated by tools/gen_dusk.py: edit the tables there, not this file.",
         "SpireDuskData = {",
         f"\tminLevel = {MIN_LEVEL}, level = {LEVEL}, writMinutes = {WRIT_MINUTES}, cooldown = {WRIT_COOLDOWN_H * 3600},",
         f"\tfee = {writ_fee()}, eliteAfter = {ELITE_AFTER}, spawnEvery = {SPAWN_EVERY}, gateQuiet = {GATE_QUIET},",
         f"\tspawnNear = {lua(list(SPAWN_NEAR))}, rough = {ROUGH}, cut = {CUT}, flawless = {FLAWLESS},",
         "\tlootLine = { " + ", ".join(lua(dict(item=i, chance=c, count=n)) for i, c, n in LOOT_LINE) + " },",
         "\tweek = { " + ", ".join(lua(dict(marks=s["marks"], points=s["points"], items=[list(x) for x in s["items"]], text=s["text"]))
                                  for s in WEEK_STEPS) + " },",
         "\tmarkTitles = " + lua([list(x) for x in MARK_TITLES]) + ",",
         "\tgrounds = {"]
    for gid, g in GROUNDS.items():
        v = m[gid]
        L.append(f"\t\t{gid} = " + lua(dict(title=v["title"], kinds=g["kinds"], pack=g["pack"], alive=g["alive"], trick=g["trick"],
                                            trickText=g["elite"]["trick_text"], elite=g["elite"]["name"],
                                            hpTimes=v["hp_times"], hitTimes=v["hit_times"], bonusXp=v["bonus_xp"],
                                            bonusGold=v["bonus_gold"])) + ",")
    L.append("\t},")
    L.append("\torder = " + lua(list(GROUNDS)) + ",")
    L.append("\ttasks = {")
    L += [f"\t\t{lua({k: v for k, v in t.items() if k != 'cap'})}," for t in band_task_rows()]
    L.append("\t},")
    L.append("\terrands = {")
    L += [f"\t\t{e['id']} = {lua({k: v for k, v in e.items() if k != 'id'})}," for e in errand_rows()]
    L.append("\t},")
    L.append("\tbestiary = {")
    L += [f"\t\t{lua(dict(name=n, kind=k, need=BESTIARY_KILLS[k]))}," for n, k in BESTIARY]
    L.append("\t},")
    L.append("\tbestiaryRewards = " + lua(BESTIARY_REWARDS) + ",")
    L.append(f"\tshelfTitle = {lua(SHELF_TITLE)}, secretFloorTitle = {lua(SECRET_FLOOR_TITLE)},")
    L.append("}")
    OUT_LUA.write_bytes(("\n".join(L) + "\n").encode("utf-8"))
    return m


def problems():
    """Checks for tools/balance.py --check: Dusk keeps the band's hours, the danger budgets and the task rule."""
    from gen_monsters import MONSTERS
    out = []
    gd = grounds_data()
    top_xp, top_gold = targets()
    m = model()
    for gid, v in m.items():
        if gid not in gd:
            out.append(f"dusk: ground {gid} does not exist")
            continue
        for k in GROUNDS[gid]["kinds"]:
            if k not in MONSTERS:
                out.append(f"dusk: {gid}'s {k} is not a monster")
        if v["xp_h"] > XP_CEILING * top_xp:
            out.append(f"dusk: {gid} pays {v['xp_h']} experience an hour, over {XP_CEILING}x the top ground ({top_xp:.0f})")
        if v["xp_h"] < XP_FLOOR * top_xp:
            out.append(f"dusk: {gid} pays {v['xp_h']} experience an hour, under {XP_FLOOR}x the top ground: nobody would bother")
        if v["gold_h"] > GOLD_CEILING * top_gold:
            out.append(f"dusk: {gid} pays {v['gold_h']} gold an hour, over {GOLD_CEILING}x the top ground ({top_gold:.0f})")
        if v["load"] > v["deep"]:
            out.append(f"dusk: {gid}'s Dusk monsters weigh {v['load']} to a level-{LEVEL} hunter, over the {v['type']} "
                       f"ground's deep budget ({v['deep']})")
        if v["load"] + ELITE_WEIGHT * v["rel"] > v["nest"]:
            out.append(f"dusk: {gid}'s Dusk monsters and elite weigh more than the {v['type']} ground's nest budget ({v['nest']})")
        if GROUNDS[gid]["elite"]["name"] not in MONSTERS:
            out.append(f"dusk: {GROUNDS[gid]['elite']['name']} is not in tools/gen_monsters.py (run it)")
    hours = band_hours_at_dusk()
    if hours < BAND_HOURS_MIN:
        out.append(f"dusk: levels {BAND[0]}-{BAND[1]} would take {hours:.1f} plan hours at Dusk, under {BAND_HOURS_MIN}")
    # With a task always taken the dailies make the band faster on purpose (Jay, Q170: "accept the faster pace"): held to
    # the same guard as every floor's climb, TASK_CLIMB_FLOOR of the band's least hours (2026-12-23: 1.5-1.9 h of 2.0).
    from balance import TASK_CLIMB_FLOOR
    for h, th in band_hours_at_dusk_tasks().items():
        if th < TASK_CLIMB_FLOOR * BAND_HOURS_MIN:
            out.append(f"dusk: levels {BAND[0]}-{BAND[1]} would take {th:.1f} plan hours at Dusk with tasks ({h} h a day), "
                       f"under {TASK_CLIMB_FLOOR:.0%} of {BAND_HOURS_MIN}")
    for t in band_task_rows():
        if t["gold"] > t["cap"]:
            out.append(f"dusk: task {t['id']} pays {t['gold']}, over the task rule's {t['cap']}")
    names = [n for n, _k in BESTIARY]
    if len(set(names)) != len(names):
        out.append("bestiary: a monster is listed twice")
    for n in names:
        if n not in MONSTERS:
            out.append(f"bestiary: {n} is not a monster")
    for e in errand_rows():
        if e["exp"] > top_xp * XP_TIMES * 0.3:
            out.append(f"dusk: quest {e['id']} pays more than 18 minutes of Dusk hunting")
    return out


if __name__ == "__main__":
    m = build()
    print(f"wrote {OUT_LUA.name}: {len(m)} Dusk grounds, writ fee {writ_fee()} gold, elite experience {elite_xp()}, "
          f"levels {BAND[0]}-{BAND[1]} at least {band_hours_at_dusk():.1f} plan hours at Dusk")
    print(f"  with a task always taken (a task takes {band_task_hours() * 60:.0f} min): "
          + ", ".join(f"{h} h a day {v:.1f} h" for h, v in band_hours_at_dusk_tasks().items()))
    for gid, v in m.items():
        print(f"  {gid}: health x{v['hp_times']}, hits x{v['hit_times']}, {v['kph']} kills/h, +{v['bonus_xp']} xp "
              f"+{v['bonus_gold']} gold a kill -> {v['xp_h']} xp/h, {v['gold_h']} gold/h; danger {v['load']}/{v['deep']}")
    for t in band_task_rows():
        print(f"  task {t['id']}: {t['count']} for {t['gold']} gold (cap {t['cap']}), {t['points']} points")
    for p in problems():
        print("PROBLEM:", p)
