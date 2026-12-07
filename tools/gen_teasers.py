#!/usr/bin/env python3
"""Floor 1 teasers and the Stair Camp (roadmap FU2, FU3; docs/superpowers/specs/2026-12-07-teasers-and-countdown-design.md).

One table, generated files (never hand-edit them):
    server/data-spirebound/lib/spirebound/teasers_data.lua   read by teasers.lua and stair_camp.lua
    data/item_renames_teasers.json                           merged into items.xml by tools/build_server.py

Rules the check enforces (`problems()`, called by `python tools/balance.py --check`):
  - each teaser drops about once per HOURS_PER_FIND hours of hunting its source (4 to 20 hours), from a monster that
    really lives on a Floor 1 ground, and no NPC buys it (it sells for nothing);
  - the Stair Camp fills in 3 to 10 days for four active players at the daily cap, an account's cap is above one
    character's and below two, and the opening-day ration is worth less than an hour of Floor 1 hunting.
Usage: python tools/gen_teasers.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "maps")]
OUT_LUA = ROOT / "server/data-spirebound/lib/spirebound/teasers_data.lua"
OUT_JSON = ROOT / "data/item_renames_teasers.json"

# ================================================================ FU2: rare drops that cannot be used yet
HOURS_PER_FIND = 8           # one per this many hours of hunting the source's ground (Claude's call, Jay can veto)
HOURS_RANGE = (4, 20)
KPH_STAND_IN = {             # monsters the economy model does not list: the ground's main monster stands in
    "Bandit Captain": "Road Bandit",
    "Bandit Crossbowman": "Road Bandit",
}
# key: (placeholder item id, name, plural, source monster, keeper key, look text)
TEASERS = {
    "egg": (4839, "strange warm egg", "strange warm eggs", "Burrow Mole", "kennel",
            "Dug up deep in the Burrow Hills. It is warm, and when you hold it to your ear something inside taps back. "
            "Nothing on this floor hatches it; the Kennelwarden in Hearthgate says the kennels open on Floor 3."),
    "star_iron": (5888, "lump of star-iron", "lumps of star-iron", "Field Shardling", "forge",
                  "Fallen with the shards. No forge on this floor burns hot enough to work it; the cold Great Forge in "
                  "Hearthgate waits for the fire of Floor 6."),
    "bridle": (12308, "oversized bridle", "oversized bridles", "Bandit Captain", "stable",
               "Stolen from a caravan that never came. Far too large for any horse in Hearthgate; Stablemaster Odell "
               "says the beasts that wear these graze on Floor 2."),
    "sea_chart": (24947, "sea-chart of unknown water", "sea-charts of unknown water", "Bandit Crossbowman", "harbour",
                  "A smuggler's chart of a coast and islands. None of this water is on Floor 1; the Harbour-master "
                  "says boats sail again on Floor 4."),
}

# ================================================================ FU2: the four keepers' errands (keepsake = title)
# key: (npc name, floor it waits for, what the floor brings, errand item id, count, item name, title)
KEEPERS = {
    "stable": ("Stablemaster Odell", 2, "mounts", 3582, 10, "pieces of ham", "Stablehand of Hearthgate"),
    "kennel": ("Kennelwarden Isla", 3, "pets", 5897, 5, "wolf paws", "Friend of the Kennel"),
    "harbour": ("Harbour-master Corlo", 4, "boats", 11492, 3, "rope belts", "Dry-Dock Sailor"),
    "forge": ("Forgemistress Brannagh", 6, "the great forge", 5880, 10, "pieces of iron ore", "Keeper of the Cold Forge"),
}

# ================================================================ FU3: the Stair Camp
QUARTERMASTER = "Quartermaster Reyne"
MIN_LEVEL = 8
DAILY_CAP, ACCOUNT_CAP = 120, 180           # points a day, per character and per account
TARGET = 2400                               # the bar; milestones at a third, two thirds, full
PLANNED_PLAYERS = 4                         # "four active players fill it in about five days"
SUPPLIES = {3582: ("ham", 2), 3577: ("meat", 1), 266: ("health potion", 2), 268: ("mana potion", 2)}
SHARDS = {16124: ("rough Hearth Shard", 5), 16119: ("cut Hearth Shard", 15), 16120: ("flawless Hearth Shard", 40)}
SECTOR_POINTS = 3                           # each labyrinth sector first walked today
SECTORS_X, SECTORS_Y = 4, 3                 # sectors a labyrinth level is split into (3 levels)
BENEFIT_HOURS = 48
MILESTONES = [
    ("stocked", "Stocked", "every climber may collect one Stair Ration from the quartermaster"),
    ("charted", "Charted", "+10% experience on Floor 1"),
    ("forged", "Forged", "the camp forge lights two Beacon bowls in Hearthgate for 24 hours"),
]
RATION = [(266, 10), (268, 10)]             # 10 health potions, 10 mana potions
RATION_PRICE = {266: 45, 268: 50}           # what the Hearthgate alchemist asks (gold), for the check
CHARTED_XP = 1.10
FORGED_BOWLS, FORGED_HOURS = 2, 24
TITLES = [(400, "Stair Camp Mainstay"), (150, "Stair Camp Stalwart"), (30, "Stair Camp Hand")]


def kph(monster):
    import balance
    camps = balance.floor1_camps()
    name = KPH_STAND_IN.get(monster, monster)
    return camps[name][0] if name in camps else None


def chance(monster):
    k = kph(monster)
    return 1 / (HOURS_PER_FIND * k) if k else None


def floor1_monsters():
    from floor1_plan import CAMPS
    return {m[0] for c in CAMPS for m in c.get("mix", [])}


def npc_buy_ids():
    ids = set()
    for f in (ROOT / "server/data-spirebound/npc").glob("*.lua"):
        for m in re.finditer(r"clientId = (\d+), sell = (\d+)", f.read_text(encoding="utf-8")):
            ids.add(int(m.group(1)))
    return ids


def floor1_gold_per_hour():
    import balance
    camps = balance.floor1_camps()
    return sorted(g for _k, g, _lo in camps.values())[len(camps) // 2]


def problems():
    out = []
    f1 = floor1_monsters()
    buys = npc_buy_ids()
    for key, (iid, name, _pl, src, keeper, _look) in TEASERS.items():
        c = chance(src)
        if c is None:
            out.append(f"teaser {name}: no kills-an-hour figure for {src}")
            continue
        hours = 1 / (c * kph(src))
        if not HOURS_RANGE[0] <= hours <= HOURS_RANGE[1]:
            out.append(f"teaser {name}: one per {hours:.1f} hours, outside {HOURS_RANGE}")
        if src not in f1:
            out.append(f"teaser {name}: {src} does not live on a Floor 1 hunting ground")
        if iid in buys:
            out.append(f"teaser {name} ({iid}): an NPC buys it, but teasers must sell for nothing")
        if keeper not in KEEPERS:
            out.append(f"teaser {name}: no keeper '{keeper}'")
    days = TARGET / (PLANNED_PLAYERS * DAILY_CAP)
    if not 3 <= days <= 10:
        out.append(f"Stair Camp: {PLANNED_PLAYERS} players at the cap fill it in {days:.1f} days (want 3 to 10)")
    if not DAILY_CAP < ACCOUNT_CAP < 2 * DAILY_CAP:
        out.append("Stair Camp: the account cap must be above one character's and below two")
    ration = sum(RATION_PRICE[i] * n for i, n in RATION)
    if ration >= floor1_gold_per_hour():
        out.append(f"Stair Camp: the ration ({ration} gold) is worth an hour of Floor 1 hunting or more")
    if sorted(t[0] for t in TITLES) != [t[0] for t in sorted(TITLES)] or TITLES[0][0] >= TARGET:
        out.append("Stair Camp: titles must be reachable below the target")
    return out


def lua_str(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def build():
    lines = ["-- Generated by tools/gen_teasers.py: edit the tables there, not this file.",
             "-- Floor 1 teasers and the Stair Camp (roadmap FU2, FU3).",
             "SpireTeaserData = {", "\tteasers = {"]
    for key, (iid, name, plural, src, keeper, look) in TEASERS.items():
        lines.append(f"\t\t{key} = {{ id = {iid}, name = {lua_str(name)}, plural = {lua_str(plural)}, source = {lua_str(src)}, "
                     f"keeper = {lua_str(keeper)}, chance = {chance(src):.6f} }},")
    lines += ["\t},", "\tkeepers = {"]
    for key, (npc, floor, brings, iid, n, iname, title) in KEEPERS.items():
        lines.append(f"\t\t{key} = {{ npc = {lua_str(npc)}, floor = {floor}, brings = {lua_str(brings)}, item = {iid}, "
                     f"count = {n}, itemName = {lua_str(iname)}, title = {lua_str(title)} }},")
    lines += ["\t},", "}", "",
              "SpireCampData = {",
              f"\tquartermaster = {lua_str(QUARTERMASTER)}, minLevel = {MIN_LEVEL}, dailyCap = {DAILY_CAP}, accountCap = {ACCOUNT_CAP},",
              f"\ttarget = {TARGET}, sectorPoints = {SECTOR_POINTS}, sectorsX = {SECTORS_X}, sectorsY = {SECTORS_Y},",
              f"\tbenefitHours = {BENEFIT_HOURS}, chartedXp = {CHARTED_XP}, forgedBowls = {FORGED_BOWLS}, forgedHours = {FORGED_HOURS},",
              "\tpoints = {"]
    for iid, (name, pts) in {**SUPPLIES, **SHARDS}.items():
        kind = "supplies" if iid in SUPPLIES else "shards"
        lines.append(f"\t\t[{iid}] = {{ name = {lua_str(name)}, points = {pts}, kind = {lua_str(kind)} }},")
    lines += ["\t},", "\tmilestones = {"]
    for i, (key, name, text) in enumerate(MILESTONES, 1):
        lines.append(f"\t\t{{ key = {lua_str(key)}, name = {lua_str(name)}, at = {TARGET * i // len(MILESTONES)}, text = {lua_str(text)} }},")
    lines += ["\t},", "\tration = { " + ", ".join(f"{{ {i}, {n} }}" for i, n in RATION) + " },", "\ttitles = {"]
    for at, t in TITLES:
        lines.append(f"\t\t{{ at = {at}, title = {lua_str(t)} }},")
    lines += ["\t},", "}", ""]
    OUT_LUA.write_bytes("\n".join(lines).encode("utf-8"))
    renames = {str(iid): dict(name=name, plural=plural, description=look)
               for iid, name, plural, _s, _k, look in TEASERS.values()}
    OUT_JSON.write_text(json.dumps(renames, indent=1) + "\n", encoding="utf-8")


def main():
    build()
    probs = problems()
    for key, (iid, name, _p, src, _k, _l) in TEASERS.items():
        print(f"{name}: from {src}, 1 in {1 / chance(src):,.0f} kills (about {HOURS_PER_FIND} hours)")
    print(f"wrote {OUT_LUA.relative_to(ROOT)} and {OUT_JSON.relative_to(ROOT)}")
    if probs:
        print("PROBLEMS:\n" + "\n".join(probs))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
