#!/usr/bin/env python3
"""Hireable companions (roadmap AI4; design docs/superpowers/specs/2026-12-21-hireable-companions-design.md; Jay took
the recommendations on Q163 and Q164, 2026-12-22). Writes scripts/spirebound/companion_data.lua (never hand-edit it)
and checks the rules. `python tools/gen_companions.py --check` only checks; tools/balance.py --check runs the checks.

Jay's decisions (Q163): a companion is about 60% of a real player of the hirer's level and an hour of one costs about
10% of an hour's hunting income; each companion takes a party member's share of the experience, which is lost.
Claude's calls (Jay can veto) are marked below. The numbers of the player they are 60% of come from the same model the
economy uses (tools/gen_economy.py dps, the vocations' health per level), never from spell numbers: the mender's heal and
the shieldbearer's taunt are read in the game from the spell table rows named here (lib/spirebound/spells.lua), so a
change to those spells moves the companions with them.
"""
from __future__ import annotations

import contextlib
import csv
import io
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "maps")]
OUT = ROOT / "server" / "data-spirebound" / "scripts" / "spirebound" / "companion_data.lua"

STRENGTH = 0.60          # Jay, Q163: about 60% of a real player of the hirer's level
PRICE_SHARE = 0.10       # Jay, Q163: about 10% of an hour's hunting income per hour
HOUR = 3600              # one hour of the hirer's play
MAX_PER_PARTY = 2        # design: up to two companions ...
MAX_REAL_PLAYERS = 2     # ... for a party of one or two real players
MAX_PER_ACCOUNT = 2      # Claude's call (attacker's read): two characters of one account can't hold four between them
MIN_LEVEL = 8            # Claude's call: the Company Board's first group content (Waspgrass Nest, lucky climber) opens at 8
MAX_LEVEL = 400
FOLLOW_RANGE = 12        # Claude's call: a companion more than this far from its hirer is brought back to them

# the kind of player each companion stands for (base vocation id) and the spell rows it reads in the game
ROLES = {
    "shieldbearer": dict(name="Hired Shieldbearer", voc=4, damage=0.5, taunt="Challenge", guard=0.30,
                         about="holds monsters' attention with a taunt and a heavy guard"),
    "mender": dict(name="Hired Mender", voc=2, damage=0.2, heal="Mend Other", selfHeal="Dewfall",
                   about="heals the one who hired it and its fellow companion"),
    "striker": dict(name="Hired Striker", voc=4, damage=1.0,
                    about="melee damage"),
}
# Claude's call: the mender's magic level, as a real Mystic of that level has it on average (about a third of the level,
# from the night testers' Mystics: magic level 11-14 at levels 30-35). Used only with Mend Other's own formula.
MAGIC_PER_LEVEL = 0.36
LINES = {   # Q164: fixed lines only at launch
    "hello": ["At your side, {hirer}.", "Lead on, {hirer}. I've got you.", "Point me at it."],
    "hurt": ["I can't take much more of this!", "Getting thin here, {hirer}!"],
    "kill": ["One less.", "Down it goes.", "Next!"],
    "bye": ["That's my hour. Good climbing, {hirer}.", "Paid in full. Take care up there."],
}


# Jay (2026-12-22, on Q164: "keep companions barred from all bosses"): every monster the generator makes as a boss, every
# hidden beast, rare roamer and named one-off (their death events), and the addon hunts' named quarry.
BARRED_EVENTS = {"SpireMiniBossDeath", "SpireRoamerDeath", "SpireBossDeath", "SpireTwinFangDeath"}
ADDON_HUNTS = ["Deadeye Sorrel", "The Page-Thief", "Glasswing"]


def barred():
    with contextlib.redirect_stdout(io.StringIO()):
        import gen_monsters as gm
    every = {**gm.MONSTERS, **gm.floor_monsters()}
    names = {n for n, d in every.items() if d.get("boss") or BARRED_EVENTS & set(d.get("events", []))}
    return sorted(names | {n for n in ADDON_HUNTS if n in every})


def gain_hp():
    x = (ROOT / "server/core-overrides/XML/vocations.xml").read_text(encoding="utf-8")
    return {int(i): int(h) for i, h in re.findall(r'<vocation id="(\d)"[^>]*?gainhp="(\d+)"', x)}


def player_hp(level, voc):
    return 150 + gain_hp()[voc] * (level - 1)   # the engine: 150 at level 1, the vocation's gain each level after


def economy():
    with contextlib.redirect_stdout(io.StringIO()):
        import gen_economy as g
    return g


def floor_gold():
    rows = []
    with open(ROOT / "data/balance_floors.csv", newline="") as f:
        for r in csv.DictReader(f):
            lo, hi = (int(x) for x in r["levels"].split("-"))
            rows.append((lo, hi, float(r["gold_h"])))
    return rows


def gold_per_hour(level, g=None, floors=None):
    """An hour's hunting income at this level: Floor 1's fitted curve to level 35, then each floor's own number."""
    g = g or economy()
    if level <= 35:   # Floor 1: what its own grounds pay a Vanguard there (coins and NPC loot), averaged over them
        here = [r["gold_h"] + r["loot_npc_h"] for c in g.CAMPS for r in g.ROWS
                if r["id"] == c["id"] and r["vocation"] == "Vanguard" and c["levels"][0] <= max(level, 5) <= c["levels"][1]]
        if not here:   # past the top ground's levels: the top grounds
            top = max(c["levels"][1] for c in g.CAMPS)
            here = [r["gold_h"] + r["loot_npc_h"] for c in g.CAMPS for r in g.ROWS
                    if r["id"] == c["id"] and r["vocation"] == "Vanguard" and c["levels"][1] == top]
        return sum(here) / len(here)
    for lo, hi, gold in floors or floor_gold():
        if lo <= level <= hi:
            return gold
    return (floors or floor_gold())[-1][2]


def price(level, g=None, floors=None):
    return max(50, int(round(PRICE_SHARE * gold_per_hour(level, g, floors), -1)))


def stats(level, role):
    r = ROLES[role]
    hp = round(STRENGTH * player_hp(level, r["voc"]))
    per_hit = STRENGTH * r["damage"] * 2 * economy().dps(level)   # one hit every 2 seconds, the economy's player
    return dict(hp=hp, lo=max(1, math.floor(per_hit * 0.8)), hi=max(1, math.ceil(per_hit * 1.2)))


def exp_kept(real, companions):
    """What each real player keeps of their share: a companion takes a share of its own, and that share is lost."""
    return real / (real + companions)


def problems():
    out = []
    g, floors = economy(), floor_gold()
    for level in (8, 15, 25, 35, 50, 80):
        p = price(level, g, floors)
        share = p / gold_per_hour(level, g, floors)
        if not 0.08 <= share <= 0.12 and p > 50:
            out.append(f"companions: an hour at level {level} costs {p}, {share:.0%} of an hour's income (want about 10%)")
        for role in ROLES:
            s = stats(level, role)
            real = player_hp(level, ROLES[role]["voc"])
            if s["hp"] > 0.65 * real:
                out.append(f"companions: a {role} at level {level} has {s['hp']} health, over 65% of a player's {real}")
        hit = (stats(level, "striker")["lo"] + stats(level, "striker")["hi"]) / 2 / 2   # per second
        if hit > 0.65 * g.dps(level):
            out.append(f"companions: a striker at level {level} deals {hit:.1f} a second, over 65% of a player's {g.dps(level)}")
    if exp_kept(1, 2) > 0.34:
        out.append("companions: a climber with two companions must keep at most a third of the experience")
    # a real party of three earns about twice a solo climber with two companions, per head (design)
    party3 = g.party_share(1, 3, 3) if hasattr(g, "party_share") else 0.7
    if party3 < 1.8 * exp_kept(1, 2):
        out.append(f"companions: a real party of three ({party3:.2f} a head) must earn about twice a solo with two companions")
    spells = (ROOT / "server/data-spirebound/lib/spirebound/spells.lua").read_text(encoding="utf-8")
    for role, r in ROLES.items():
        for key in ("heal", "selfHeal", "taunt"):
            if key in r and f'name = "{r[key]}"' not in spells:
                out.append(f"companions: the {role} reads the spell \"{r[key]}\", which the spell table no longer has")
    for must in ("Gate Hound", "Axe-Lord of the Stair", "The Oathkeeper", "Hollowfang"):
        if must not in barred():
            out.append(f"companions: {must} must be barred")
    if MAX_PER_PARTY > 2 or MAX_REAL_PLAYERS > 2:
        out.append("companions: the design allows two companions, for a party of one or two real players")
    return out


def lua_str(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def render():
    g, floors = economy(), floor_gold()
    L = ["-- Generated by tools/gen_companions.py: change the generator, not this file.",
         "-- Hireable companions (roadmap AI4, docs/superpowers/specs/2026-12-21-hireable-companions-design.md).",
         "SpireCompanionData = {",
         f"\tSTRENGTH = {STRENGTH}, HOUR = {HOUR}, MAX_PER_PARTY = {MAX_PER_PARTY}, MAX_REAL_PLAYERS = {MAX_REAL_PLAYERS},",
         f"\tMAX_PER_ACCOUNT = {MAX_PER_ACCOUNT}, MIN_LEVEL = {MIN_LEVEL}, MAX_LEVEL = {MAX_LEVEL}, FOLLOW_RANGE = {FOLLOW_RANGE},",
         f"\tMAGIC_PER_LEVEL = {MAGIC_PER_LEVEL},", "\tORDER = { \"shieldbearer\", \"mender\", \"striker\" },", "\troles = {"]
    for role, r in ROLES.items():
        extra = "".join(f", {k} = {lua_str(r[k])}" for k in ("heal", "selfHeal", "taunt") if k in r)
        guard = f", guard = {r['guard']}" if "guard" in r else ""
        L.append(f"\t\t{role} = {{ name = {lua_str(r['name'])}, voc = {r['voc']}{extra}{guard}, about = {lua_str(r['about'])} }},")
    L.append("\t},")
    L.append("\t-- by level: price of an hour, and each role's health and hit (lo, hi)")
    L.append("\tlevels = {")
    for level in range(1, MAX_LEVEL + 1):
        parts = [f"price = {price(level, g, floors)}"]
        for role in ROLES:
            s = stats(level, role)
            parts.append(f"{role} = {{ {s['hp']}, {s['lo']}, {s['hi']} }}")
        L.append(f"\t\t[{level}] = {{ {', '.join(parts)} }},")
    L.append("\t},")
    L.append("\t-- monsters no companion touches (bosses, hidden beasts, rare roamers, named quarry)")
    L.append("\tbarred = { " + ", ".join(f"[{lua_str(n)}] = true" for n in barred()) + " },")
    L.append("\tlines = {")
    for k, v in LINES.items():
        L.append(f"\t\t{k} = {{ " + ", ".join(lua_str(x) for x in v) + " },")
    L.append("\t},")
    L.append("}")
    return "\n".join(L) + "\n"


def main():
    probs = problems()
    for p in probs:
        print("PROBLEM:", p)
    if "--check" not in sys.argv:
        OUT.write_bytes(render().encode("utf-8"))
        print(f"wrote {OUT.name}: 3 roles, levels 1-{MAX_LEVEL}; an hour at level 25 costs {price(25)}; {len(probs)} problems")
    sys.exit(1 if probs else 0)


if __name__ == "__main__":
    main()
