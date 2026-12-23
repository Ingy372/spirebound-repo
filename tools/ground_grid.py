"""The ground grid (SP2 part 2): which older Floor 1 ground is already close to the new one, class by class, at the
levels where a class learns a spell that hits more than one monster. The lead's rule (2026-12-22): measure first, then
place. An edge for an older ground goes only where this grid shows that ground within about a tenth of the new one.

    python tools/ground_grid.py plan [--minutes 10] [--budget 180] [--older 3] [--from 6] [--to 30]
        prints the cells, the rounds, the time they take and the measure command to run (it runs nothing itself)
    python tools/ground_grid.py read <label> [<label> ...]
        reads docs/playtests/measure/<label>.json (one or more runs of the plan) and writes <label>_grid.md: for every
        class and level, each older ground against the new one
    python tools/ground_grid.py selftest

This is us measuring, told where to stand (night.py measure --cells): the testers themselves are never told, which is
why this file is kept out of tools/nightrun/. It names no spell and no pairing of its own. The levels come from the client's spellbook, the grounds from the
public hunting guide.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "nightrun"))      # the testers' own tables (read only)
sys.path.append(str(Path(__file__).resolve().parent))

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "docs" / "playtests" / "measure"
CLASSES = ("Vanguard", "Ranger", "Arcanist", "Mystic")
VOC = {"Arcanist": 1, "Mystic": 2, "Ranger": 3, "Vanguard": 4}
MANY = {"attack_area", "zone"}          # the kinds of spell that hit more than one monster
ONE = {"attack_target", "strike"}       # the other attacks
# The public hunting guide's way up for each class where two grounds open at one level (design section 2)
WAY = {"Vanguard": ("bramble_run", "bandit_road", "old_quarry"), "Arcanist": ("bramble_run", "bandit_road", "old_quarry"),
       "Ranger": ("reed_marsh", "smugglers_ridge", "old_quarry"), "Mystic": ("thornsnap_hollow", "smugglers_ridge", "old_quarry")}
OVERHEAD = 5                            # minutes a round costs besides its hunting (restart, four log-ins, the walk)
NEAR = 0.10                             # "within about a tenth"


def unlock_levels(cls, lo=6, hi=30, kinds=MANY, spells=None, patterns=None):
    """The levels at which this class learns a spell of these kinds; levels one apart count once."""
    import spellkit as SK
    spells, patterns = spells or SK.book(), patterns or SK.hand_patterns()
    levels = sorted({SK.learn_level(s, cls) for s in spells.values()
                     if VOC[cls] in s["vocations"] and SK.kind_of(s["description"], patterns) in kinds
                     and lo <= SK.learn_level(s, cls) <= hi})
    out = []
    for lv in levels:
        if not out or lv - out[-1] > 1:
            out.append(lv)
    return out


def grounds_at(level, grounds, older=3, cls=None):
    """(the new grounds, the older ones) for a level: new = the grounds with the highest posted start a player of that
    level (or one level short) may hunt, the class's own way first (the public hunting guide); older = the nearest
    ones that start below them, at most 14 levels back."""
    open_ = [g for g in grounds if g["lo"] <= level + 1]
    if not open_:
        return [], []
    top = max(g["lo"] for g in open_)
    way = WAY.get(cls, ())
    new = sorted((g for g in open_ if g["lo"] == top),
                 key=lambda g: (g.get("cls") != cls, way.index(g["id"]) if g["id"] in way else 99, g["id"]))
    old = sorted((g for g in open_ if g["lo"] < top and g["lo"] >= level - 14), key=lambda g: (-g["lo"], g["id"]))[:older]
    return new, old


def cells(older=3, lo=6, hi=30, grounds=None, levels=None, others=None):
    """Every (class, ground, level) worth measuring, each with a tier (0 is measured first):
    0  a level that brings a spell for many monsters: the new ground and the nearest older one
    1  the same levels: the second older ground
    2  a level that brings any other attack: the new ground and the nearest older one
    3  what is left (a second new ground, farther older ones)"""
    if grounds is None:
        import head as HD
        grounds = HD.grounds()
    out, seen = [], set()

    def add(cls, lv, g, new, tier):
        if g and (cls, g["id"], lv) not in seen:
            seen.add((cls, g["id"], lv))
            out.append(dict(cls=cls, ground=g["id"], level=lv, new=new, tier=tier))
    for cls in CLASSES:
        many = (levels or {}).get(cls) if levels is not None else unlock_levels(cls, lo, hi)
        rest = (others or {}).get(cls, []) if levels is not None else unlock_levels(cls, lo, hi, kinds=MANY | ONE)
        rest = [lv for lv in rest if all(abs(lv - m) > 1 for m in many)]
        for lv, base in [(lv, 0) for lv in many] + [(lv, 2) for lv in rest]:
            new, old = grounds_at(lv, grounds, older, cls)
            pick = lambda xs, i: xs[i] if len(xs) > i else None
            add(cls, lv, pick(new, 0), True, base)
            add(cls, lv, pick(old, 0), False, base)
            add(cls, lv, pick(old, 1), False, 1 if base == 0 else 3)
            for g in new[1:]:
                add(cls, lv, g, True, 3)
            for g in old[2:]:
                add(cls, lv, g, False, 3)
    return out


def rounds(todo):
    """Pack the cells into rounds: at most one cell a class and one a ground in a round (no two testers share a
    ground's monsters). The class with the most cells sets the number of rounds."""
    left = sorted(todo, key=lambda c: (c["tier"], c["level"], c["cls"]))
    plan = []
    while left:
        rnd, seen_g = [], set()
        # the class with the most cells still to go is served first, so no class is left with a long tail
        for cls in sorted(CLASSES, key=lambda k: -sum(1 for c in left if c["cls"] == k)):
            pick = next((c for c in left if c["cls"] == cls and c["ground"] not in seen_g), None)
            if pick:
                rnd.append(pick)
                seen_g.add(pick["ground"])
                left.remove(pick)
        plan.append(rnd)
    return plan


def trim(todo, minutes, budget):
    """What fits the time: every class gets as many cells as there are rounds, lowest tier first, and a level's new
    ground and its older one are kept or dropped together."""
    most = max(1, budget // (minutes + OVERHEAD))
    out = []
    for cls in CLASSES:
        mine, kept = [c for c in todo if c["cls"] == cls], []
        groups = {}
        for c in mine:
            groups.setdefault((c["tier"], c["level"]), []).append(c)
        for key in sorted(groups):
            if len(kept) + len(groups[key]) <= most:
                kept += groups[key]
        out += kept
    while len(rounds(out)) > most:                  # grounds clashed: drop the last-tier cell of the fullest class
        worst = max(out, key=lambda c: (c["tier"], sum(1 for x in out if x["cls"] == c["cls"]), c["level"]))
        out = [c for c in out if not (c["cls"] == worst["cls"] and c["level"] == worst["level"] and c["tier"] == worst["tier"])]
    return out


def cells_text(plan):
    return ";".join(",".join(f"{c['cls']}:{c['ground']}:{c['level']}" for c in rnd) for rnd in plan)


def plan_text(minutes=10, budget=180, older=3, lo=6, hi=30):
    import head as HD
    titles = {g["id"]: g for g in HD.grounds()}
    full = cells(older, lo, hi)
    todo = trim(full, minutes, budget)
    plan = rounds(todo)
    took = len(plan) * (minutes + OVERHEAD)
    out = [f"The ground grid: {len(todo)} cells in {len(plan)} rounds, {minutes} minutes of hunting each, about {took} minutes in all "
           f"(budget {budget}).", ""]
    if len(todo) < len(full):
        out.append(f"{len(full) - len(todo)} cells of less weight were left out to fit the time (other attacks' levels, second and third older grounds).")
        out.append("")
    for cls in CLASSES:
        for lv in sorted({c["level"] for c in todo if c["cls"] == cls}):
            mine = [c for c in todo if c["cls"] == cls and c["level"] == lv]
            out.append(f"{cls} at {lv}: new " + ", ".join(titles[c["ground"]]["title"] for c in mine if c["new"])
                       + "; older " + (", ".join(titles[c["ground"]]["title"] for c in mine if not c["new"]) or "none"))
    out += ["", "Run it (the night server and the client must be free on the board; a proof run, never a night run):", "",
            f'python tools/nightrun/night.py measure sp2_grid --minutes {minutes} --cells "{cells_text(plan)}"', ""]
    return "\n".join(out)


def verdict(share):
    if share is None:
        return "no figure"
    if share > NEAR:
        return "already ahead: no spell is needed here, look at why"
    if share >= -NEAR:
        return "close: one spell can tip it"
    return "too far behind"


def read(labels, page=None, grounds=None):
    """The grid's table from one or more measure runs. Several runs of one cell are averaged, and their spread is shown."""
    page = page or PAGE
    if grounds is None:
        import head as HD
        grounds = HD.grounds()
    info = {g["id"]: g for g in grounds}
    got, commits = {}, []
    for label in labels:
        data = json.loads((page / f"{label}.json").read_text(encoding="utf-8"))
        commits.append(f"{label}: {data.get('commit')}, {data.get('minutes')} minutes a cell, {data.get('at')}")
        for c in data["cells"]:
            got.setdefault((c["cls"], c["level"], c["ground"]), []).append(c)
    out = ["# The ground grid", "", "Experience an hour, each older ground against the new one for that class and level. "
           "NOT FOR PLAYERS, and never for the testers.", ""] + [f"- {c}" for c in commits] + [""]
    found = []
    for cls in CLASSES:
        for lv in sorted({k[1] for k in got if k[0] == cls}):
            rows = {g: v for (c, l, g), v in got.items() if c == cls and l == lv}
            new, _old = grounds_at(lv, [info[g] for g in rows if g in info], older=99)
            new_ids = [g["id"] for g in new]

            def xp(g):
                good = [r["xp_h"] for r in rows[g] if not r.get("error") and r.get("xp_h") is not None]
                return sum(good) / len(good) if good else None
            base = max((xp(g) for g in new_ids if xp(g) is not None), default=None)
            out += [f"## {cls} at level {lv}", "", "| Ground | Posted | Experience an hour | Runs | Deaths | Against the new ground | Reading |", "|---|---|---|---|---|---|---|"]
            for g in sorted(rows, key=lambda g: (-info[g]["lo"], g) if g in info else (0, g)):
                x = xp(g)
                runs = ", ".join("broken" if r.get("error") else f"{r.get('xp_h', 0):,}" for r in rows[g])
                deaths = sum(r.get("deaths", 0) or 0 for r in rows[g] if not r.get("error"))
                title = info[g]["title"] if g in info else g
                posted = f"{info[g]['lo']} to {info[g]['hi']}" if g in info else "?"
                if g in new_ids:
                    out.append(f"| **{title}** (new) | {posted} | {x:,.0f} | {runs} | {deaths} | | |" if x is not None
                               else f"| **{title}** (new) | {posted} | no figure | {runs} | {deaths} | | |")
                    continue
                share = (x / base - 1) if x is not None and base else None
                say = verdict(share)
                out.append(f"| {title} | {posted} | {x:,.0f} | {runs} | {deaths} | {share:+.0%} | {say} |" if share is not None
                           else f"| {title} | {posted} | no figure | {runs} | {deaths} | | {say} |")
                if share is not None and abs(share) <= NEAR:
                    found.append((cls, lv, title, share))
            out.append("")
    out += ["## Pairs within a tenth", ""]
    out += [f"- {cls} at {lv}: {title} ({share:+.0%})" for cls, lv, title, share in found] or ["- none"]
    out += ["", "A cell that was measured once is one reading: a pair is placed only when two runs agree.", ""]
    return "\n".join(out), found


def selftest():
    grounds = [dict(id="a", title="A", lo=1, hi=4), dict(id="b", title="B", lo=5, hi=10), dict(id="c", title="C", lo=12, hi=18),
               dict(id="d", title="D", lo=19, hi=27), dict(id="e", title="E", lo=19, hi=26), dict(id="f", title="F", lo=23, hi=30)]
    new, old = grounds_at(18, grounds, older=2)
    assert [g["id"] for g in new] == ["d", "e"] and [g["id"] for g in old] == ["c", "b"], (new, old)
    new, old = grounds_at(24, grounds, older=9)
    assert [g["id"] for g in new] == ["f"] and "a" not in [g["id"] for g in old], (new, old)      # 14 levels back at most
    todo = cells(grounds=grounds, older=2, levels={"Vanguard": [18], "Ranger": [24], "Arcanist": [6], "Mystic": [18]},
                 others={"Vanguard": [12, 19], "Ranger": [8]})
    assert not [c for c in todo if c["cls"] == "Vanguard" and c["level"] == 19], "a level next to an area level is not measured twice"
    assert {c["tier"] for c in todo if c["cls"] == "Ranger" and c["level"] == 8} <= {2, 3}
    plan = rounds(todo)
    for rnd in plan:
        assert len({c["cls"] for c in rnd}) == len(rnd) and len({c["ground"] for c in rnd}) == len(rnd), rnd
    assert sum(len(r) for r in plan) == len(todo) and len({(c["cls"], c["ground"], c["level"]) for c in todo}) == len(todo)
    small = trim(todo, 10, 2 * 15)
    assert len(rounds(small)) <= 2 and all(c in todo for c in small) and any(c["new"] for c in small)
    for cls in CLASSES:                                 # an older ground is never kept without its new one
        for c in small:
            assert c["new"] or c["tier"] in (1, 3) or any(x["new"] and x["level"] == c["level"] and x["cls"] == c["cls"] for x in small), c
    assert verdict(0.2).startswith("already") and verdict(0.05).startswith("close") and verdict(-0.1).startswith("close") \
        and verdict(-0.3).startswith("too far") and verdict(None) == "no figure"
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        mk = lambda g, x, **kw: dict(cls="Vanguard", ground=g, level=18, xp_h=x, deaths=0, error=None, **kw)
        (tmp / "t.json").write_text(json.dumps(dict(label="t", commit="x", minutes=10, at="now", cells=[
            mk("d", 100000), mk("e", 90000), mk("c", 95000), mk("b", 40000), dict(cls="Vanguard", ground="a", level=18, error="broke")])))
        text, found = read(["t"], page=tmp, grounds=grounds)
        assert found == [("Vanguard", 18, "C", -0.05)] or (len(found) == 1 and found[0][2] == "C"), found
        assert "too far behind" in text and "broken" in text and "**D** (new)" in text
    import spellkit as SK
    text = Path(__file__).read_text(encoding="utf-8")
    assert not [n for n in SK.sleepers() if n in text], "this file must name no spell"
    print("grid selftest: ok")
    return True


def main(argv):
    def opt(name, default):
        return int(argv[argv.index(name) + 1]) if name in argv else default
    if argv[:1] == ["selftest"]:
        return 0 if selftest() else 1
    if argv[:1] == ["plan"]:
        print(plan_text(opt("--minutes", 10), opt("--budget", 180), opt("--older", 3), opt("--from", 6), opt("--to", 30)))
        return 0
    if argv[:1] == ["read"] and len(argv) > 1:
        text, _found = read(argv[1:])
        (PAGE / f"{argv[1]}_grid.md").write_text(text, encoding="utf-8")
        print(text)
        return 0
    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
