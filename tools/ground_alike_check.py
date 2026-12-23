"""The above-ground dressing check: no two hunting grounds (or dressed hamlets) of a floor dressed alike.

Jay, 2026-12-23 ("same for all the other map work", after the caves got floors of their own). For each hunting ground
on Floors 1 and 2, and each hamlet in maps/ground_dressing.py, the mix of natural things on it (trees, bushes, ferns,
stones, flowers, by kind) is compared with every other place of its floor; two places whose mixes overlap by more than
LIMIT read as one place twice, and the map build fails. finished_check.py already fails shared layouts (TWIN); this is
the same rule for what stands on them.

    python tools/ground_alike_check.py           (needs a fresh world: run after tools/mapgen.py, or --world <pickle>)
    python tools/ground_alike_check.py --plant   (proof: dresses Boar Meadow like the Ratwarren and must fail)
"""
import collections
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "maps")]

LIMIT = 0.80
Z = 7


def natural(m):
    """Item ids counted as dressing: the plants and stones the wilds and this pass use."""
    import ground_dressing as G
    ids = set(G.BLOCKING) | set(G.WALKOVER) | set(G.ROCKS)
    for st in G.STYLES.values():
        for k in ("trees", "bits", "rocks"):
            ids |= set(st.get(k, []))
        ids |= {i for c in st.get("clumps", []) for i in c}
    return ids


def mixes(m):
    """{(floor, place): Counter of dressing things}."""
    import ground_dressing as G
    nat = natural(m)
    out = {}
    places = G.places(m)
    for g in getattr(m, "wilds", None) or []:
        if g["id"].startswith(("f3", "f4")):
            continue
        places.setdefault(g["c"]["title"], {(x, y) for x, y in g["rect"]})
    for name, tiles in places.items():
        x0 = min(x for x, _ in tiles) if tiles else 0
        floor = 1 if x0 < 2000 else 2
        c = collections.Counter()
        for x, y in tiles:
            for i, _a in m.items.get((x, y, Z), []):
                if i in nat:
                    c[i] += 1
        if sum(c.values()) >= 40:
            out[(floor, name)] = c
    return out


def overlap(a, b):
    ta, tb = sum(a.values()), sum(b.values())
    return sum(min(a[k] / ta, b[k] / tb) for k in set(a) | set(b))


def check(m, limit=LIMIT):
    mx = mixes(m)
    keys = sorted(mx)
    bad = []
    for i, a in enumerate(keys):
        for b in keys[i + 1:]:
            if a[0] == b[0]:
                o = overlap(mx[a], mx[b])
                if o > limit:
                    bad.append((round(o, 2), a[0], a[1], b[1]))
    return sorted(bad, reverse=True), len(keys)


def report(m):
    bad, n = check(m)
    for o, f, a, b in bad:
        print(f"  ALIKE floor {f}: {a} and {b} share {int(o * 100)}% of their dressing (limit {int(LIMIT * 100)}%)")
    print(f"ground dressing check: {n} places, {len(bad)} pairs dressed alike")
    return bad


def main(argv):
    import pickle
    import types
    if "--world" in argv:
        m = types.SimpleNamespace(**pickle.load(open(argv[argv.index("--world") + 1], "rb")))
    else:
        import finished_check as FC
        m = FC.build_world()
    if "--plant" in argv:
        import random
        import ground_dressing as G
        pool = list(mixes(m)[(1, "The Ratwarren")].elements())
        nat, rng = natural(m), random.Random(1)
        for x, y in G.places(m)["Boar Meadow"]:           # dress Boar Meadow out of the Ratwarren's own mix
            its = m.items.get((x, y, Z), [])
            for k, (i, a) in enumerate(its):
                if i in nat:
                    its[k] = (rng.choice(pool), a)
        bad = report(m)
        ok = any({"Boar Meadow", "The Ratwarren"} == {a, b} for _o, _f, a, b in bad)
        print("plant proof:", "PASS (caught)" if ok else "FAIL (not caught)")
        return 0 if ok else 1
    return 1 if report(m) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
