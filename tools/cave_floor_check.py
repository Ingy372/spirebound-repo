"""The cave floor check (Jay, 2026-12-23, after looking at the caves: "they all have the same exact floor style ... it
doesnt have to be totally unique every time, but we dont want every dungeon looking the same").

Every place below ground (level 8 and deeper) on a floor is one cave or dungeon level: the tiles a player can walk
between, at least MIN_AREA of them. Its floor style is the look most of its floor is laid in (variants of one look, such
as the five dirt floors, count as one). The check fails a floor where more than about a third of its caves share one
floor style: more than max(2, ceil(N / 3)) of N. A handful of styles shared sensibly passes; one style everywhere does
not. maps/cave_grounds.py gives each place its own.

    python tools/cave_floor_check.py            Floors 1 and 2 as tools/mapgen.py builds them
    python tools/cave_floor_check.py --plant    self-test: every cave on Floor 1 laid in dirt floor again, caught
The map build (tools/mapgen.py) runs it and fails on any finding.
"""
import collections
import math
import os
import sys

sys.path[:0] = [os.path.dirname(__file__), os.path.join(os.path.dirname(__file__), "..", "maps")]

MIN_AREA = 200                           # a smaller patch is a room of a bigger place (a pit, a cistern), not a cave
FLOORS = (1, 2)
NOT_FLOOR = {101, 100, 1128}             # cave rock, nothing, mountain
STYLE_OF = {}                            # ground id -> style name, for looks laid in several variants
for _g in range(351, 356):
    STYLE_OF[_g] = "dirt floor"
for _g in range(4394, 4411):
    STYLE_OF[_g] = "rock soil"
for _g in range(19271, 19278):
    STYLE_OF[_g] = "gray sand"
for _g in (429, 430):
    STYLE_OF[_g] = "stone tile"
WATER = set(range(4597, 4645)) | {622}


def style(g):
    return STYLE_OF.get(g, f"ground {g}")


def limit(n):
    return max(2, math.ceil(n / 3))


def places(m, floor, block=None):
    """[(style, size, (x, y, z) of a tile)] for every cave or dungeon level on the floor."""
    import wilds
    from finished_check import floor_box
    block = wilds.blockers() if block is None else block
    x1, y1, x2, y2 = floor_box(floor)
    tiles = {p for p, g in m.ground.items() if p[2] >= 8 and x1 <= p[0] < x2 and y1 <= p[1] < y2
             and g not in NOT_FLOOR and g not in WATER and g not in block}
    seen, out = set(), []
    for p in sorted(tiles):
        if p in seen:
            continue
        comp, todo = [], [p]
        seen.add(p)
        while todo:
            x, y, z = todo.pop()
            comp.append((x, y, z))
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (x + a, y + b, z)
                if q in tiles and q not in seen:
                    seen.add(q)
                    todo.append(q)
        if len(comp) >= MIN_AREA:
            kinds = collections.Counter(style(m.ground[q]) for q in comp)
            out.append((kinds.most_common(1)[0][0], len(comp), min(comp)))
    return out


def check(m):
    """Findings: dict(floor, style, count, of, places) for each floor where one style is laid in too many caves."""
    found = []
    for fl in FLOORS:
        ps = places(m, fl)
        by = collections.Counter(s for s, _n, _p in ps)
        for s, n in by.items():
            if n > limit(len(ps)):
                found.append(dict(floor=fl, style=s, count=n, of=len(ps),
                                  places=[p for st, _n, p in ps if st == s]))
    return found


def describe(f):
    return (f"Floor {f['floor']}: {f['count']} of its {f['of']} caves are laid in {f['style']} (at most "
            f"{limit(f['of'])}), e.g. at " + ", ".join(f"{x},{y},{z}" for x, y, z in f["places"][:4]))


def summary(m):
    return "; ".join(f"Floor {fl}: {len(ps)} caves, {len({s for s, _n, _p in ps})} floor styles, most shared "
                     f"{max(collections.Counter(s for s, _n, _p in ps).values())} (at most {limit(len(ps))})"
                     for fl in FLOORS for ps in [places(m, fl)] if ps)


def _plant(m):
    """Every cave on Floor 1 laid back in dirt floor (what Jay saw)."""
    from finished_check import floor_box
    x1, y1, x2, y2 = floor_box(1)
    for p, g in list(m.ground.items()):
        if p[2] >= 8 and x1 <= p[0] < x2 and y1 <= p[1] < y2 and g not in NOT_FLOOR and g not in WATER \
                and g < 1000 and g not in (385, 469, 470):
            m.ground[p] = 351


def main(argv):
    import finished_check as FC
    m = FC.build_world()
    if "--plant" in argv:
        _plant(m)
        found = [f for f in check(m) if f["floor"] == 1]
        if not found:
            sys.exit("FAIL: the planted caves all laid in one floor were not caught")
        print("plant test: caught:", describe(found[0]))
        return
    found = check(m)
    print("cave floor check: " + summary(m))
    for f in found:
        print("  " + describe(f))
    if "--list" in argv:
        for fl in FLOORS:
            for s, n, p in places(m, fl):
                print(f"  Floor {fl} {p}: {n} tiles, {s}")
    if found:
        sys.exit(1)


if __name__ == "__main__":
    main(sys.argv[1:])
