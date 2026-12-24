"""How a player would cast, worked out from the game's spell table (Jay, 2026-12-22: "i dont want them just spamming the
best most expensive spell ... figure out a pretty good idea of what players would probably do and give that spell logic
to them as well").

Reads server/data-spirebound/lib/spirebound/spells.lua (what a player reads in the spell list and the guide: mana,
cooldown, how hard it hits, its area) and writes:
  - client/modules/game_autopilot/rotation.lua: each attack spell's role for the testers' hands;
  - docs/playtests/night/ROTATIONS.md: the same as a short rotation per class and level, for Jay.

Roles (Claude's call, Jay can veto):
  everyday  the single-target spell with the best damage for its mana among the quick ones (cooldown 8 s or less):
            cast on cooldown on one monster, next to the weapon or wand;
  big       the single-target spell that hits hardest: only on a boss, an elite or a long fight;
  area      every area spell, valued by damage for its mana across the monsters it would hit, cast on three or more;
  other     single-target spells the everyday and big ones beat (kept off the bar, as a player does).
Style abilities and Lost Arts (earned, not learned by level) are left out: the hands use them as "big" spells. So are
the design's hidden spells (spellkit.sleepers(): found by playing, never named to the testers); the hands treat a spell
the rotation does not list by its shape alone (an area spell on three or more, else a big spell).
Damage is compared at a typical skill for the level (melee and distance about level + 30, magic about level / 3 + 5;
Claude's estimate): only the order matters, not the numbers.

A build tool (like tools/gen_spellbook.py), kept out of the testers' own files: it alone reads which spells the design
keeps hidden, so that nothing the testers run on names them.

Run: python tools/gen_rotation.py  (selftest: python tools/gen_rotation.py selftest)
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPELLS = ROOT / "server" / "data-spirebound" / "lib" / "spirebound" / "spells.lua"
OUT_LUA = ROOT / "client" / "modules" / "game_autopilot" / "rotation.lua"
OUT_MD = ROOT / "docs" / "playtests" / "night" / "ROTATIONS.md"
VOC = {"A": "Arcanist", "M": "Mystic", "R": "Ranger", "V": "Vanguard"}
CLASSES = ("Vanguard", "Ranger", "Arcanist", "Mystic")
# how many monsters an area can hold at most (a crowd of n is hit up to this many)
AREA_CAP = {"ring1": 8, "ring2": 16, "square1": 9, "target1": 9, "target2": 25, "target3": 49, "wave": 6, "beam": 3,
            "beam7": 4, "bigbeam": 6, "front3": 3, "ring3": 24, "cross": 5}
QUICK_CD = 8
LEVELS = (5, 10, 15, 20, 25, 30, 40, 50)


def _num(row, key, default=None):
    m = re.search(rf"\b{key} = (-?[\d.]+)", row)
    return float(m.group(1)) if m else default


def _str(row, key):
    m = re.search(rf'\b{key} = "([^"]*)"', row)
    return m.group(1) if m else None


def parse(text: str) -> list[dict]:
    """Pure: the attack spells of the table, one dict each (name, words, classes with their level, mana, cd, area...)."""
    out = []
    for line in text.splitlines():
        s = line.strip()
        if not s.startswith("{ name = ") or "retired" in s or "lostArt" in s or re.search(r"\bstyle = ", s):
            continue
        kind = _str(s, "kind")
        if kind not in ("attack_target", "attack_area"):
            continue
        head = s.split(" pulse = ")[0]
        levels = {}
        lv = re.search(r"\blevel = \{([^}]*)\}", head)
        vm = re.search(r"\bvoc = \{([^}]*)\}", head)
        if lv:
            for k, n in re.findall(r"\[(\w)\] = (\d+)", lv.group(1)):
                levels[VOC[k]] = int(n)
        elif vm:
            n = int(_num(head, "level", 1))
            for k in re.findall(r"\b([AMRV])\b", vm.group(1)):
                levels[VOC[k]] = n
        if not levels:
            continue
        out.append(dict(name=_str(head, "name"), words=_str(head, "words"), levels=levels, mana=_num(head, "mana", 0),
                        cd=_num(head, "cd", 2), kind=kind, area=_str(head, "area"), scale=_str(head, "scale") or "magic",
                        min=_num(head, "min", 0), max=_num(head, "max", 0), base=_num(head, "base", 0),
                        hits=_num(head, "hits", 1), range=_num(head, "range", 4 if kind == "attack_target" else 1),
                        until=_num(head, "untilLevel")))
    return out


def damage(sp: dict, level: int) -> float:
    """Pure: the spell's middle damage to one target at a typical skill for this level."""
    skill = level + 30 if sp["scale"] in ("melee", "distance") else level / 3 + 5
    return (level / 5 + skill * (sp["min"] + sp["max"]) / 2 + sp["base"] * 1.5) * (sp["hits"] or 1)


def roles(spells: list[dict], cls: str, level: int) -> dict[str, str]:
    """Pure: words -> everyday / big / area / other, for the spells this class has at this level."""
    have = [s for s in spells if s["levels"].get(cls, 999) <= level and not (s["until"] and level >= s["until"])]
    single = [s for s in have if s["kind"] == "attack_target" and s["mana"] > 0]
    out = {s["words"]: "area" for s in have if s["kind"] == "attack_area"}
    quick = [s for s in single if s["cd"] <= QUICK_CD] or single
    every = max(quick, key=lambda s: damage(s, level) / s["mana"], default=None)
    big = max(single, key=lambda s: damage(s, level), default=None)
    for s in single:
        out[s["words"]] = "everyday" if s is every else "big" if s is big else "other"
    return out


def write(spells: list[dict]) -> None:
    lua = ["-- GENERATED by tools/gen_rotation.py from lib/spirebound/spells.lua. Do not edit by hand.",
           "-- Each attack spell's role for the testers (docs/playtests/night/ROTATIONS.md): at each level band the role",
           "-- of a spell is that of the highest band at or below the character's level.",
           "NightRotation = { bands = { " + ", ".join(str(n) for n in LEVELS) + " }, spells = {"]
    for s in sorted(spells, key=lambda s: s["words"]):
        by = {}
        for cls in CLASSES:
            if cls in s["levels"]:
                by[cls] = [roles(spells, cls, n).get(s["words"], "-") for n in LEVELS]
        lua.append(f'    ["{s["words"]}"] = {{ dpm = {{ ' + ", ".join(
            f"{damage(s, n) / max(1, s['mana']):.2f}" for n in LEVELS) + f' }}, cap = {AREA_CAP.get(s["area"], 1)}, '
            f'area = {"true" if s["kind"] == "attack_area" else "false"}, shape = "{s["area"] or "target"}", roles = {{ '
            + ", ".join(f'{c} = {{ ' + ", ".join(f'"{r}"' for r in v) + " }" for c, v in by.items()) + " } },")
    lua.append("} }")
    lua.append("")
    OUT_LUA.write_bytes(("\r\n".join(lua)).encode())
    md = ["# How the testers cast (generated)", "",
          "*Made by `tools/gen_rotation.py` from the game's spell table. Jay, 2026-12-22: \"i dont want them just "
          "spamming the best most expensive spell ... figure out a pretty good idea of what players would probably do\".*",
          "", "Every class, every fight:", "",
          "1. **Keep the heal (and the mana shield) affordable.** Mana for one heal is never spent on attacks.",
          "2. **One monster:** the weapon or wand, a free skill when ready, and the everyday spell on cooldown. The big "
          "spell only on a boss, an elite, or a fight that has lasted over 10 seconds. No spell once the monster is "
          "under a quarter of its health (the weapon finishes it).",
          "3. **Three or more monsters in reach:** the area spell that does the most damage for its mana across the "
          "monsters it would hit, not the biggest one.",
          "4. **Buffs:** only in a long fight or a boss fight.",
          "5. **Low on mana** (under the heal plus a third of the pool): weapon only until it comes back by itself. Mana "
          "potions are drunk for the heal and the shield always; for speed only on a grind-phase trip, or when the fight "
          "is going badly (under half health, or three monsters on it). In the money phase they are not drunk for speed.",
          "6. **Party:** the Vanguard stands next to the boss and casts Challenge (exeta res) as its hold runs out, then fights; the healers heal (the tank first, under "
          "90%); the others wait for the tank's first Challenge before touching the boss.", "",
          "The spells by level (everyday, big, area; damage for mana compared at a typical skill, Claude's estimate):", ""]
    for cls in CLASSES:
        md += [f"## {cls}", "", "| From level | Everyday (one monster) | Big (bosses, long fights) | Area (3 or more) |",
               "|---|---|---|---|"]
        last = None
        for n in LEVELS:
            r = roles(spells, cls, n)
            names = {s["words"]: s["name"] for s in spells}
            ev = ", ".join(names[w] for w, v in r.items() if v == "everyday") or "weapon only"
            bg = ", ".join(names[w] for w, v in r.items() if v == "big") or "-"
            ar = sorted((w for w, v in r.items() if v == "area"),
                        key=lambda w: -next(damage(s, n) / max(1, s["mana"]) * AREA_CAP.get(s["area"], 1) for s in spells
                                            if s["words"] == w))
            row = (ev, bg, ", ".join(names[w] for w in ar) or "-")
            if row != last:
                md.append(f"| {n} | {row[0]} | {row[1]} | {row[2]} |")
                last = row
        md.append("")
    OUT_MD.write_bytes(("\n".join(md)).encode())


def selftest() -> bool:
    rows = ('\t{ name = "Jab", words = "jab", voc = { V }, level = 1, mana = 10, cd = 2, kind = "attack_target", scale = "melee", min = 0.5, max = 1.0 },\n'
            '\t{ name = "Slam", words = "slam", voc = { V }, level = 5, mana = 60, cd = 10, kind = "attack_target", scale = "melee", min = 2.0, max = 3.0 },\n'
            '\t{ name = "Spin", words = "spin", voc = { V }, level = 5, mana = 40, cd = 6, kind = "attack_area", area = "ring1", scale = "melee", min = 0.4, max = 0.7 },\n'
            '\t{ name = "Old", words = "old", voc = { V }, level = 1, mana = 5, cd = 2, kind = "attack_target", retired = "Jab" },\n'
            '\t{ name = "Spark", words = "spark", voc = "all", level = { [A] = 3, [V] = 9 }, mana = 20, cd = 2, kind = "attack_target", min = 1, max = 2 },\n')
    sp = parse(rows)
    r = roles(sp, "Vanguard", 6)
    ok = [s["words"] for s in sp] == ["jab", "slam", "spin", "spark"] and r == {"jab": "everyday", "slam": "big", "spin": "area"}
    ok = ok and roles(sp, "Arcanist", 3) == {"spark": "everyday"} and sp[3]["levels"] == {"Arcanist": 3, "Vanguard": 9}
    real = parse(SPELLS.read_text(encoding="utf-8"))
    ok = ok and len(real) > 40 and any(s["words"] == "heavy strike" for s in real)
    print("nightrun rotation selftest: " + ("ok" if ok else f"FAILED ({r}, {len(real)})"))
    return ok


if __name__ == "__main__":
    if sys.argv[1:] == ["selftest"]:
        sys.exit(0 if selftest() else 1)
    sp = parse(SPELLS.read_text(encoding="utf-8"))
    sys.path.insert(0, str(Path(__file__).parent / "nightrun"))
    import spellkit
    hidden = set(spellkit.sleepers())
    sp = [s for s in sp if s["name"] not in hidden]
    write(sp)
    print(f"{len(sp)} attack spells; wrote {OUT_LUA.relative_to(ROOT)} and {OUT_MD.relative_to(ROOT)}")
