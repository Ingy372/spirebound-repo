#!/usr/bin/env python3
"""The finished-place checker (roadmap MW8, docs/reviews/floor1-map-review-2026-12-06.md, "The standard from now on").

Measures three of the standard's rules on a built map, so a map cannot quietly slide back into "an AI built this":
  rule 2  BARE     no flat stretch wider than a screen (15 x 11 tiles, either way round) of one ground with nothing on it
  rule 3  TWIN     no two hunting grounds, caves or public buildings sharing a plan
  rule 4  STRAIGHT no straight outline longer than a screen on anything natural (a hedge face, a forest edge, a coast)

Water, deep swamp, cave rock and the black "nothing" ground are never counted as bare: a lake is meant to be open.
Roads and streets are not natural, so a straight road is rule 5's business (the winding routine), not rule 4's.

Usage:  python tools/finished_check.py              report every finding on Floor 1 (builds the map in memory)
        python tools/finished_check.py --floor 2    the same for another floor (builds the whole map, as the server
                                                    gets it); each finding says whether it is on the open land or in a
                                                    place of its own (a hunting ground, the town, the tower part, a cave)
        python tools/finished_check.py --strict     exit with an error if anything is found
        python tools/finished_check.py --summary    counts only
        python tools/finished_check.py --plant      self-test: plants a bare room and checks that it is caught
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "maps"))

SCREEN = (15, 11)
FLOOR1 = (1000, 1000, 1400, 1400)
GRASS = {4526, 4515, 4517, 4518, 4519, 4520, 4521, 4522, 106}
CAVE_DIRT = {351, 352, 353, 354, 355}
NEVER_BARE = {101, 4597, 4609, 4610, 4680, 4740, 4741, 0}        # cave rock, water, deep swamp, nothing
NEVER_BARE |= set(range(4597, 4645))                               # every water tile
try:                                                               # roofs: only seen from outside, meant to be plain
    from mapgen import ROOFS as _R
    NEVER_BARE |= {r["g"] for r in _R.values()}
except ImportError:
    pass
GROUND_KIND = {}                                                   # ground id -> kind code (variants of one look share)
for _g in GRASS:
    GROUND_KIND[_g] = 1
for _g in CAVE_DIRT:
    GROUND_KIND[_g] = 2
for _g in range(4394, 4411):                                       # rock soil (maps/cave_grounds.py)
    GROUND_KIND[_g] = 3
for _g in range(19271, 19278):                                     # grey sand
    GROUND_KIND[_g] = 4
FLAT_ITEMS = {2576, 2577, 2578, 2579, 2580, 2581, 2582, 2583, 2584, 2585, 2586, 2587, 2588, 2589, 2590}  # carpets: ground-like
# things that make an outline "natural" (rule 4): trees, bushes, thorns, ferns, rocks, reeds, dirt-wall pieces
NATURAL_GROUNDS = {1128, 101, 4680, 4740, 4741} | set(range(4597, 4645))
STRAIGHT_LIMIT = 15
# what tools/mapgen.py allows before it fails the build (MW8, 2026-12-06). Bare stretches and shared plans are at zero.
# The 29 straight edges left are inside hunting grounds, where the open side is a tuned trail: maps/straighten.py only
# cuts alcoves there (a bush it once set by Reedmarsh's island path cut a route off), and an alcove may not open an outer
# wall. Breaking them needs the trails reshaped; lower STRAIGHT to 0 when that is done.
LIMITS = {"BARE": 0, "TWIN": 0, "STRAIGHT": 0}      # 2026-12-21: 14 -> 8 (MW6 world-edge notches) -> 5 (MW8) -> 0 (MW9)
# the other floors' limits (HL1, 2026-12-07): never more than this, lowered as each part of the floor is rebuilt.
# Floor 2's open land is at zero bare stretches; what is left is in the boxes HL2 to HL4 replace (grounds, town, tower).
FLOOR_LIMITS = {2: {"BARE": 0, "STRAIGHT": 0, "TWIN": 0}}    # HL2: the grounds and caves have plans of their own
TWIN_LIMIT = 0.6                     # walkable shapes overlapping this much (after turning) = one plan


def _natural_items():
    import scenery as S
    import wilds
    import dungeon as DG
    ids = set(S.SCENERY) | set(wilds.TREES_ALL_BROAD + wilds.FIRS + wilds.ROCKS + wilds.REEDS)
    ids |= set(DG.CAVE_STRAIGHT.values()) | set(DG.CAVE_INNER.values()) | set(DG.CAVE_OUTER.values())
    ids |= set(DG.STALAGMITES) | {3698, 3751, 3754, 7024}
    return ids


def kind_of(gid, items):
    """Kind code of a tile for rule 2, or -1 when it never counts. Carpets make a kind of their own (a solid carpet
    rectangle is as bare as a stone floor)."""
    if gid in NEVER_BARE:
        return -1
    for iid, _a in items:
        if iid in FLAT_ITEMS:
            return 100000 + iid
    return GROUND_KIND.get(gid, 10 + gid)


def _levels(m, box):
    x1, y1, x2, y2 = box
    return sorted({z for (x, y, z) in m.ground if x1 <= x < x2 and y1 <= y < y2})


def _grids(m, box, z):
    x1, y1, x2, y2 = box
    W, H = x2 - x1, y2 - y1
    kind = np.full((H, W), -1, dtype=np.int64)
    bare = np.zeros((H, W), dtype=bool)
    for (x, y, zz), g in m.ground.items():
        if zz != z or not (x1 <= x < x2 and y1 <= y < y2):
            continue
        its = m.items.get((x, y, z), [])
        k = kind_of(g, its)
        if g == 1128 and (x, y, z - 1) in m.ground:            # rock under a mountain top: never seen
            k = -1
        kind[y - y1, x - x1] = k
        bare[y - y1, x - x1] = k >= 0 and all(i in FLAT_ITEMS for i, _a in its)
    return kind, bare


def _windows(mask, w, h):
    """Top-left corners of every w x h window that is all True."""
    H, W = mask.shape
    if H < h or W < w:
        return np.zeros((0, 2), dtype=int)
    s = np.zeros((H + 1, W + 1), dtype=np.int32)
    s[1:, 1:] = np.cumsum(np.cumsum(mask, 0), 1)
    tot = s[h:, w:] - s[:-h, w:] - s[h:, :-w] + s[:-h, :-w]
    return np.argwhere(tot == w * h)


def _clusters(cells):
    """Group window corners (y, x) that touch into clusters."""
    cells = set(map(tuple, cells))
    out = []
    while cells:
        start = cells.pop()
        todo, grp = [start], [start]
        while todo:
            y, x = todo.pop()
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    q = (y + dy, x + dx)
                    if q in cells:
                        cells.remove(q)
                        todo.append(q)
                        grp.append(q)
        out.append(grp)
    return out


class Namer:
    """Names a spot by the hunting ground, building or named point it is in or nearest to."""

    def __init__(self, m):
        self.grounds = []
        for L in getattr(m, "wilds", []):
            xs = [p[0] for p in L["rect"]]; ys = [p[1] for p in L["rect"]]
            self.grounds.append((L["c"].get("title", L["id"]), min(xs), min(ys), max(xs), max(ys)))
        self.points = [(n, p) for n, p in m.points.items()]

    def __call__(self, x, y, z):
        for name, a, b, c, d in self.grounds:
            if z == 7 and a <= x <= c and b <= y <= d:
                return name
        best, bd = None, 1e9
        for n, (px, py, pz) in self.points:
            if pz != z:
                continue
            d = abs(px - x) + abs(py - y)
            if d < bd:
                best, bd = n, d
        return f"near {best} ({bd} tiles)" if best and bd < 60 else "open country"


def bare_stretches(m, box=FLOOR1, levels=None, screen=SCREEN):
    namer = Namer(m)
    out = []
    for z in levels or _levels(m, box):
        kind, bare = _grids(m, box, z)
        for k in np.unique(kind[bare]):
            mask = bare & (kind == k)
            if mask.sum() < screen[0] * screen[1]:
                continue
            for w, h in (screen, screen[::-1]):
                hits = _windows(mask, w, h)
                if not len(hits):
                    continue
                for grp in _clusters(hits):
                    ys = [c[0] for c in grp]; xs = [c[1] for c in grp]
                    bx1, by1 = box[0] + min(xs), box[1] + min(ys)
                    bx2, by2 = box[0] + max(xs) + w - 1, box[1] + max(ys) + h - 1
                    out.append(dict(rule="BARE", z=z, box=(bx1, by1, bx2, by2), kind=int(k),
                                    where=namer((bx1 + bx2) // 2, (by1 + by2) // 2, z)))
    # windows both ways round overlap: keep one finding per area
    merged = []
    for f in sorted(out, key=lambda f: (f["z"], f["box"])):
        for g in merged:
            a, b = f["box"], g["box"]
            if f["z"] == g["z"] and f["kind"] == g["kind"] and not (a[2] < b[0] or b[2] < a[0] or a[3] < b[1] or b[3] < a[1]):
                g["box"] = (min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3]))
                break
        else:
            merged.append(f)
    return merged


def straight_outlines(m, box=FLOOR1, levels=None, limit=STRAIGHT_LIMIT):
    """Runs longer than `limit` where a natural solid mass meets open walkable ground along one straight line."""
    import wilds
    block = wilds.blockers()
    natural = _natural_items()
    namer = Namer(m)
    roads = getattr(m, "road_tiles", set())
    out = []
    x1, y1, x2, y2 = box
    for z in levels or _levels(m, box):
        def nat(x, y):
            p = (x, y, z)
            g = m.ground.get(p)
            if g is None:
                return False
            if g in NATURAL_GROUNDS:
                return True
            return any(i in natural and i in block for i, _a in m.items.get(p, []))

        def opn(x, y):
            p = (x, y, z)
            return p not in roads and wilds.walkable(m, p, block)

        NAT = {(x, y) for (x, y, zz) in m.ground if zz == z and x1 <= x < x2 and y1 <= y < y2 and nat(x, y)}
        if not NAT:
            continue
        # four faces: the open side is south, north, east or west of the natural tile
        for dx, dy, along in ((0, 1, "x"), (0, -1, "x"), (1, 0, "y"), (-1, 0, "y")):
            face = {(x, y) for x, y in NAT if opn(x + dx, y + dy)}
            seen = set()
            for x, y in sorted(face, key=lambda t: (t[1], t[0]) if along == "x" else (t[0], t[1])):
                if (x, y) in seen:
                    continue
                n = 0
                while ((x + n, y) if along == "x" else (x, y + n)) in face:
                    seen.add((x + n, y) if along == "x" else (x, y + n))
                    n += 1
                if n > limit:
                    end = (x + n - 1, y) if along == "x" else (x, y + n - 1)
                    out.append(dict(rule="STRAIGHT", z=z, box=(x, y, end[0], end[1]), length=n,
                                    side={(0, 1): "south", (0, -1): "north", (1, 0): "east", (-1, 0): "west"}[(dx, dy)],
                                    where=namer((x + end[0]) // 2, (y + end[1]) // 2, z)))
    return out


def _mask(m, tiles_box, z, block, g=24):
    """The walkable shape of an area resampled to g x g cells (fraction walkable per cell)."""
    x0, y0, w, h = tiles_box
    import wilds
    a = np.zeros((h, w))
    for yy in range(h):
        for xx in range(w):
            a[yy, xx] = 1.0 if wilds.walkable(m, (x0 + xx, y0 + yy, z), block) else 0.0
    ys = (np.arange(g + 1) * h / g).astype(int); xs = (np.arange(g + 1) * w / g).astype(int)
    out = np.zeros((g, g))
    for i in range(g):
        for j in range(g):
            cell = a[ys[i]:max(ys[i + 1], ys[i] + 1), xs[j]:max(xs[j + 1], xs[j] + 1)]
            out[i, j] = cell.mean() if cell.size else 0
    return out


def _likeness(a, b):
    """1.0 = the same shape: the overlap of the two walkable shapes (shared walkable cells over all walkable cells), tried
    in all four turns and both mirrors. Calibrated 2026-12-06: grounds built on one skeleton score 0.6 to 0.7, grounds
    with plans of their own stay under 0.55."""
    best = 0.0
    A = a > 0.5
    for k in range(4):
        for flip in (False, True):
            B = np.rot90(b, k)
            if flip:
                B = np.fliplr(B)
            B = B > 0.5
            best = max(best, (A & B).sum() / max(1, (A | B).sum()))
    return float(best)


def floor_box(n):
    """The x1, y1, x2, y2 box of floor n (Floor 1's is bigger; floors 2 and up are 300 x 300 at maps/floors.py origin)."""
    if n == 1:
        return FLOOR1
    from floors import origin, SIZE
    x, y = origin(n)
    return (x, y, x + SIZE, y + SIZE)


def twins(m, limit=TWIN_LIMIT, floor=1):
    """Pairs of hunting grounds or caves whose walkable shapes match (after turning and mirroring)."""
    import wilds
    block = wilds.blockers()
    areas = []
    B = floor_box(floor)
    for L in getattr(m, "wilds", []):
        xs = [p[0] for p in L["rect"]]; ys = [p[1] for p in L["rect"]]
        if L["c"].get("floor", 1) != floor or not (B[0] <= min(xs) < B[2] and B[1] <= min(ys) < B[3]):
            continue
        areas.append(("ground", L["c"].get("title", L["id"]), (min(xs), min(ys), max(xs) - min(xs) + 1, max(ys) - min(ys) + 1), 7))
    for cv in getattr(m, "caves", []):
        bx, by = cv["box"][:2]
        if B[0] <= bx < B[2] and B[1] <= by < B[3]:                          # this floor's caves only
            areas.append(("cave", cv["id"], cv["box"], cv["landing"][2]))
    masks = [(kind, name, _mask(m, b, z, block)) for kind, name, b, z in areas]
    out = []
    for i in range(len(masks)):
        for j in range(i + 1, len(masks)):
            if masks[i][0] != masks[j][0]:
                continue
            s = _likeness(masks[i][2], masks[j][2])
            if s >= limit:
                out.append(dict(rule="TWIN", a=masks[i][1], b=masks[j][1], kind=masks[i][0], likeness=round(s, 3)))
    return out


def run(m, box=FLOOR1, levels=None, floor=1):
    if floor != 1:
        box = floor_box(floor)
    return bare_stretches(m, box, levels) + straight_outlines(m, box, levels) + twins(m, floor=floor)


def area_of(m, f, floor=1):
    """Where a finding is: "open land", or the place of its own it is in (hunting ground, town, tower part, cave,
    upper level), for the floors whose parts are built by separate tasks."""
    if f["rule"] == "TWIN":
        return f["kind"] + "s"
    x1, y1, x2, y2 = f["box"]
    cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
    if f["z"] > 7:
        return "cave"
    for L in getattr(m, "wilds", []):
        xs = [p[0] for p in L["rect"]]; ys = [p[1] for p in L["rect"]]
        if min(xs) - 3 <= cx <= max(xs) + 3 and min(ys) - 3 <= cy <= max(ys) + 3:
            return "ground"
    for tier, a, b, c, d, z in m.zones:
        if z in (None, f["z"]) and a <= cx <= c and b <= cy <= d:
            if tier == "town":
                return "town"
            if tier in ("bossroom", "deadzone", "contested"):
                return "tower part"
    seals = [s["box"] for s in getattr(m, "seals", []) if s.get("floor", 1) == floor]
    if any(a <= cx <= c and b <= cy <= d for a, b, c, d in seals):
        return "tower part"
    if f["z"] < 7:
        return "upper level"
    return "open land"


def describe(f):
    if f["rule"] == "BARE":
        x1, y1, x2, y2 = f["box"]
        return f"BARE     z{f['z']} {x1},{y1} to {x2},{y2} ({x2 - x1 + 1}x{y2 - y1 + 1}) {f['where']}"
    if f["rule"] == "STRAIGHT":
        x1, y1, x2, y2 = f["box"]
        return f"STRAIGHT z{f['z']} {x1},{y1} to {x2},{y2} ({f['length']} tiles, open {f['side']}) {f['where']}"
    return f"TWIN     {f['kind']}s {f['a']} and {f['b']} share a plan ({f['likeness']:.0%} alike)"


def build_floor1():
    import mapgen
    import layout_floor1
    m = mapgen.Map()
    layout_floor1.build(m)
    m.finish()
    return m


def build_world():
    """The whole map as tools/mapgen.py builds it (floors after the first share its random numbers)."""
    import mapgen
    import layout_floor1
    import layout_floor
    import lighting
    m = mapgen.Map()
    layout_floor1.build(m)
    lighting.build(m, (layout_floor1.X0, layout_floor1.Y0, layout_floor1.SIZE, layout_floor1.SIZE),
                   (layout_floor1.X0 + layout_floor1.TOWN["x"], layout_floor1.Y0 + layout_floor1.TOWN["y"]))
    for n in mapgen.BUILT_FLOORS:
        layout_floor.build(m, n)
    lighting.build_floor2(m)                  # HL12, as tools/mapgen.py
    import floor2_herds
    floor2_herds.place(m)
    mapgen.link_floors(m)
    m.finish()
    return m


def main(argv):
    floor = int(argv[argv.index("--floor") + 1]) if "--floor" in argv else 1
    if floor != 1:
        return main_floor(floor, argv)
    m = build_floor1()
    if "--plant" in argv:                                  # self-test: a bare 20 x 14 stone room in the far corner
        for y in range(1380, 1394):
            for x in range(1380, 1400):
                m.ground[(x, y, 3)] = 416
                m.items.pop((x, y, 3), None)
        found = [f for f in bare_stretches(m, levels=[3]) if f["z"] == 3]
        if not found:
            sys.exit("FAIL: the planted bare room was not caught")
        print("plant test: the planted bare room was caught:", describe(found[0]))
        return
    found = run(m)
    by = {}
    for f in found:
        by.setdefault(f["rule"], []).append(f)
    print(f"finished-place check (Floor 1): {len(by.get('BARE', []))} bare stretches, "
          f"{len(by.get('STRAIGHT', []))} straight natural outlines, {len(by.get('TWIN', []))} shared plans")
    if "--summary" not in argv:
        for f in found:
            print("  " + describe(f))
    if "--strict" in argv and found:
        sys.exit("FAIL: Floor 1 is not finished (docs/reviews/floor1-map-review-2026-12-06.md, the standard)")


def main_floor(floor, argv):
    m = build_world()
    found = run(m, floor=floor)
    by = {}
    for f in found:
        by.setdefault(f["rule"], []).append(f)
    print(f"finished-place check (Floor {floor}): {len(by.get('BARE', []))} bare stretches, "
          f"{len(by.get('STRAIGHT', []))} straight natural outlines, {len(by.get('TWIN', []))} shared plans")
    places = {}
    for f in found:
        places.setdefault(area_of(m, f, floor), {}).setdefault(f["rule"], 0)
        places[area_of(m, f, floor)][f["rule"]] += 1
    for a in sorted(places):
        print(f"  {a}: " + ", ".join(f"{v} {k.lower()}" for k, v in sorted(places[a].items())))
    if "--summary" not in argv:
        for f in found:
            print(f"  [{area_of(m, f, floor)}] " + describe(f))
    if "--strict" in argv and found:
        sys.exit(f"FAIL: Floor {floor} is not finished")


if __name__ == "__main__":
    main(sys.argv[1:])
