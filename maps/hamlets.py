"""More houses on Floor 1 (roadmap QA24, Q20; design docs/superpowers/specs/2026-12-21-more-houses-and-inn-rooms-design.md).

About 120 ordinary gold houses in hamlets along the roads that already cross the open country: each lot faces a road
with a strip of front yard, its door to the road, one of the six house plans (maps/house_plans.py) so neighbours differ,
a path from the door, a kitchen garden where there is room. Each house takes the name of the nearest hamlet.

Nothing that exists moves: new house numbers start at 2001, a lot goes only where every tile (and a margin round it) is
open country (grass or meadow with nothing but loose scenery on it), never in a hunting ground, a town, a village, on a
road, next to a spawn (out here only small game), within five tiles of a named point, a sign, stairs or a teleport, or within two tiles of another building.
Built late in the Floor 1 build with its own random numbers (the map's shared ones are swapped out while it runs), so
nothing drawn earlier shifts.
"""
import random

import house_plans as HP
import outskirts as OS
import scenery as S

FIRST_ID = 2001
# hamlet: (anchor x, y relative to the floor's corner, town id, how many at most, wall styles, the sign's line)
HAMLETS = [
    ("Southfield", (268, 352), 1, 24, ("brick", "timber", "sand"),
     "Southfield. The town spilled out of its south gate here when the walls got crowded."),
    ("Ferryside", (122, 262), 1, 22, ("timber", "sand"),
     "Ferryside. Boatmen and net-menders; the river takes the rent if the bank gives way."),
    ("Millcross Lanes", (50, 230), 2, 26, ("timber", "brick", "white"),
     "Millcross Lanes. Field cottages; the mill buys what the boars leave."),
    ("Passfoot", (232, 120), 1, 22, ("stone", "brick"),
     "Passfoot. Stone houses for the folk who keep the Pass road open."),
    ("East Cross", (338, 270), 1, 22, ("sand", "timber", "white"),
     "East Cross. A trading hamlet where the Bandit Track and the Shard Track meet."),
    ("Watchside", (76, 150), 2, 34, ("stone", "timber"),
     "Watchside. Houses along the Watch Road, in sight of the old tower."),
    ("Copse End", (92, 285), 2, 16, ("timber", "brick"),
     "Copse End. Woodcutters' houses where the Copse Road leaves the trees."),
]
# QA26: two hamlets on lanes of their own, laid from the nearest road through open country (anchor, then the lane runs
# on past it the same way)
LANE_HAMLETS = [
    ("Oldfield", (70, 87), 2, 16, ("timber", "stone"),
     "Oldfield. The first farms west of the Watch Road, older than the town wall."),
    ("Highmeadow", (172, 114), 1, 12, ("stone", "brick"),
     "Highmeadow. Shepherds' houses on the slope below the Pass."),
    ("Larkfield", (367, 96), 1, 12, ("sand", "timber"),
     "Larkfield. A handful of houses in the north-east meadows."),
]
SIZES = [(7, 6), (8, 6), (9, 7), (7, 7), (10, 6), (8, 8), (11, 7)]
TARGET = 130
OS_WATER = set(range(4597, 4626))


def _blocked_sets(m, z, X0, Y0, size):
    """Tiles no lot may touch."""
    near = set()
    # spawns are not in this list: outside the grounds (kept four tiles off below) they are only small game, and a
    # critter whose spawn a new house covers is moved to open grass beside it (_move_critters)
    for x, y, pz in m.points.values():
        if pz == z:
            near |= {(x + a, y + b) for a in range(-5, 6) for b in range(-5, 6)}
    for (x, y, pz), its in m.items.items():
        if pz == z and any(i in (1949, 1948, 5258) for i, _a in its):            # teleports, stairs, ladders
            near |= {(x + a, y + b) for a in range(-5, 6) for b in range(-5, 6)}
        elif pz == z and any(i == 2012 for i, _a in its):                       # a sign (signposts line the roads)
            near |= {(x + a, y + b) for a in range(-2, 3) for b in range(-2, 3)}
    for (x, y, pz), g in m.ground.items():
        if pz == z and g in (413, 414, 369, 385, 469):
            near |= {(x + a, y + b) for a in range(-5, 6) for b in range(-5, 6)}
    rects = []
    for L in getattr(m, "wilds", []):
        xs = [p[0] for p in L["rect"]]; ys = [p[1] for p in L["rect"]]
        rects.append((min(xs) - 4, min(ys) - 4, max(xs) + 4, max(ys) + 4))
    for tier, x1, y1, x2, y2, zz in m.zones:
        if tier in ("town", "pz", "safe") and (zz is None or zz == z):
            rects.append((x1 - 3, y1 - 3, x2 + 3, y2 + 3))
    for b in m.buildings:
        if b["z"] == z:
            x0, y0, w, h = b["rect"]
            rects.append((x0 - 3, y0 - 3, x0 + w + 2, y0 + h + 2))
    return near, rects


PATHS = set()       # dirt that is an existing house's path (never built over)


def _open(m, x, y, z, near, rects, taken, dirt=True):
    p = (x, y, z)
    if p not in m.ground or (m.ground[p] not in S.GRASS_IDS and not (dirt and m.ground[p] == OS.DIRT and (x, y) not in PATHS)) \
            or p in m.road_tiles or p in m.house or (x, y) in near \
            or (x, y) in taken:
        return False
    if any(a <= x <= c and b <= y <= d for a, b, c, d in rects):
        return False
    return all(i in S.SCENERY for i, _a in m.items.get(p, []))


def _move_critters(m, box, z, taken):
    """Small game whose spawn a new house (and its margin) covers moves to the nearest open grass outside it."""
    x1, y1, x2, y2 = box
    for k, entry in enumerate(m.monsters):
        name, (x, y, pz), *rest = entry
        if pz != z or not (x1 <= x <= x2 and y1 <= y <= y2):
            continue
        for r in range(1, 12):
            spot = next(((x + a, y + b) for a in range(-r, r + 1) for b in range(-r, r + 1)
                         if max(abs(a), abs(b)) == r and not (x1 - 1 <= x + a <= x2 + 1 and y1 - 1 <= y + b <= y2 + 1)
                         and (x + a, y + b) not in taken and (x + a, y + b, z) in m.ground
                         and m.ground[(x + a, y + b, z)] in S.GRASS_IDS and (x + a, y + b, z) not in m.road_tiles
                         and (x + a, y + b, z) not in m.house and not m.items.get((x + a, y + b, z))), None)
            if spot:
                m.monsters[k] = (name, (spot[0], spot[1], z), *rest)
                break


def _lot(side, rx, ry, w, h):
    """The house rectangle for a road tile (rx, ry) on the given side of it, one tile of front yard between."""
    if side == "n":                                    # the road north of the house: door north
        return rx - w // 2, ry + 2
    if side == "s":
        return rx - w // 2, ry - 1 - h
    if side == "w":
        return rx + 2, ry - h // 2
    return rx - 1 - w, ry - h // 2                     # "e"


def build(m, X0, Y0, size, z=7):
    shared, m.rng = m.rng, random.Random(2001)
    rng = random.Random(2002)
    try:
        return _build(m, X0, Y0, size, z, rng)
    finally:
        m.rng = shared


def _house_paths(m, z):
    """Dirt reachable from an existing house's entry over dirt within 40 steps: its path."""
    out = set()
    for h in m.houses.values():
        ex, ey, ez = h["entry"]
        if ez != z:
            continue
        todo, seen = [(ex, ey, 0)], {(ex, ey)}
        while todo:
            x, y, d = todo.pop()
            out.add((x, y))
            if d >= 40:
                continue
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (x + a, y + b)
                if q not in seen and m.ground.get((q[0], q[1], z)) == OS.DIRT and (q[0], q[1], z) not in m.road_tiles:
                    seen.add(q)
                    todo.append((q[0], q[1], d + 1))
    return out


def _build(m, X0, Y0, size, z, rng):
    PATHS.clear()
    PATHS.update(_house_paths(m, z))
    near, rects = _blocked_sets(m, z, X0, Y0, size)
    taken = set()
    anchors = [(name, (X0 + ax, Y0 + ay), town, cap, styles, sign) for name, (ax, ay), town, cap, styles, sign in HAMLETS]
    count = {a[0]: 0 for a in anchors}
    roads = sorted((x, y) for (x, y, zz) in m.road_tiles if zz == z and X0 <= x < X0 + size and Y0 <= y < Y0 + size)
    roadset = set(roads)
    roads = list(roads)

    def hamlet_of(x, y):
        best = min(anchors, key=lambda a: (a[1][0] - x) ** 2 + (a[1][1] - y) ** 2)
        d2 = (best[1][0] - x) ** 2 + (best[1][1] - y) ** 2
        return best if d2 <= 55 ** 2 else None

    # roads near an anchor first, so each hamlet gathers round its own crossroads rather than strung out
    order = sorted(roads, key=lambda p: min((a[1][0] - p[0]) ** 2 + (a[1][1] - p[1]) ** 2 for a in anchors))
    state = dict(hid=FIRST_ID)
    built = []

    def try_lots(rx, ry, ham, roadset):
        for side in rng.sample(["n", "s", "e", "w"], 4):
            if count[ham[0]] >= ham[3] or len(built) >= TARGET:
                return
            w, h = rng.choice(SIZES)
            if side in ("e", "w"):
                w, h = h, w                            # a house end-on to a north-south road is deeper than wide
            x0, y0 = _lot(side, rx, ry, w, h)
            # the doorway must face this road tile across one tile of yard
            door = {"n": (x0 + w // 2, y0), "s": (x0 + w // 2, y0 + h - 1), "e": (x0 + w - 1, y0 + h // 2),
                    "w": (x0, y0 + h // 2)}[side]
            front = {"n": (door[0], door[1] - 2), "s": (door[0], door[1] + 2), "e": (door[0] + 2, door[1]),
                     "w": (door[0] - 2, door[1])}[side]
            if front not in roadset:
                continue
            box = [(x, y) for x in range(x0 - 1, x0 + w + 1) for y in range(y0 - 1, y0 + h + 1)]
            yard = {"n": [(door[0] + d, door[1] - 1) for d in (-1, 0, 1)], "s": [(door[0] + d, door[1] + 1) for d in (-1, 0, 1)],
                    "e": [(door[0] + 1, door[1] + d) for d in (-1, 0, 1)], "w": [(door[0] - 1, door[1] + d) for d in (-1, 0, 1)]}[side]
            inner = [(x, y) for x in range(x0, x0 + w) for y in range(y0, y0 + h)]
            # the lot on grass; its margin and the yard may be the road's dirt verge (dirt edges line every road)
            if not all(_open(m, x, y, z, near, rects, taken) for x, y in inner) or \
                    not all(_open(m, x, y, z, near, rects, taken, dirt=True) for x, y in box + yard if (x, y) not in inner):
                continue
            hid = state["hid"]
            assert hid < 2200, "hamlet house numbers run into the inn rooms (2201 up, maps/inn_rooms.py)"
            style = rng.choice(ham[4])
            hx0, hy0, hw, hh, plan = HP.footprint(hid, x0, y0, w, h, side)
            name = f"{ham[0]} {count[ham[0]] + 1}"
            m.house_building(hid, name, hx0, hy0, hw, hh, z, town=ham[2],
                             rent=HP.rent_for(500, hw, hh, plan, standard=20), door_side=side, style=style)
            HP.fit(m, hid, hx0, hy0, hw, hh, z, side, style, plan)
            _move_critters(m, (x0 - 1, y0 - 1, x0 + w, y0 + h), z, taken)
            for x, y in yard[1:2]:                     # the strip of yard between door and road is a path
                m.ground[(x, y, z)] = OS.DIRT
                m.items.pop((x, y, z), None)
            for x, y in box:
                taken.add((x, y))
            built.append(hid)
            count[ham[0]] += 1
            state["hid"] += 1

    # first pass: lots along the roads that are already there
    for rx, ry in order:
        if len(built) >= TARGET:
            break
        ham = hamlet_of(rx, ry)
        if ham and count[ham[0]] < ham[3]:
            try_lots(rx, ry, ham, roadset)
    # second pass: lots in the open country round each hamlet's anchor, the door turned to the nearest road and a
    # path laid to it afterwards (as the outside homes' paths, outskirts.house_paths)
    first_pass = len(built)
    roadgrid = {}
    for p in roads:
        roadgrid.setdefault((p[0] // 16, p[1] // 16), []).append(p)

    def nearest_road(x, y):
        best, bd = None, 10 ** 9
        for gx in range(x // 16 - 2, x // 16 + 3):
            for gy in range(y // 16 - 2, y // 16 + 3):
                for p in roadgrid.get((gx, gy), ()):
                    d = abs(p[0] - x) + abs(p[1] - y)
                    if d < bd:
                        best, bd = p, d
        return best, bd

    for ham in anchors:
        (ax, ay) = ham[1]
        cands = sorted(((bx - ax) ** 2 + (by - ay) ** 2, bx, by) for bx in range(ax - 55, ax + 56, 2)
                       for by in range(ay - 55, ay + 56, 2) if (bx - ax) ** 2 + (by - ay) ** 2 <= 55 ** 2)
        for _d, cx, cy in cands:
            if count[ham[0]] >= ham[3] or len(built) >= TARGET:
                break
            road, dist = nearest_road(cx, cy)
            if road is None or dist > 36:
                continue
            dx, dy = road[0] - cx, road[1] - cy
            side = ("e" if dx > 0 else "w") if abs(dx) > abs(dy) else ("s" if dy > 0 else "n")
            w, h = rng.choice(SIZES)
            if side in ("e", "w"):
                w, h = h, w
            x0, y0 = cx - w // 2, cy - h // 2
            door = {"n": (x0 + w // 2, y0), "s": (x0 + w // 2, y0 + h - 1), "e": (x0 + w - 1, y0 + h // 2),
                    "w": (x0, y0 + h // 2)}[side]
            step = {"n": (0, -1), "s": (0, 1), "e": (1, 0), "w": (-1, 0)}[side]
            box = [(x, y) for x in range(x0 - 1, x0 + w + 1) for y in range(y0 - 1, y0 + h + 1)]
            yard = [(door[0] + step[0] * k + step[1] * d, door[1] + step[1] * k + step[0] * d) for k in (1, 2) for d in (-1, 0, 1)]
            inner = [(x, y) for x in range(x0, x0 + w) for y in range(y0, y0 + h)]
            if not all(_open(m, x, y, z, near, rects, taken, dirt=False) for x, y in inner):
                continue
            if not all(_open(m, x, y, z, near, rects, taken) for x, y in box + yard if (x, y) not in inner):
                continue
            hid = state["hid"]
            style = rng.choice(ham[4])
            hx0, hy0, hw, hh, plan = HP.footprint(hid, x0, y0, w, h, side)
            m.house_building(hid, f"{ham[0]} {count[ham[0]] + 1}", hx0, hy0, hw, hh, z, town=ham[2],
                             rent=HP.rent_for(500, hw, hh, plan, standard=20), door_side=side, style=style)
            HP.fit(m, hid, hx0, hy0, hw, hh, z, side, style, plan)
            _move_critters(m, (x0 - 1, y0 - 1, x0 + w, y0 + h), z, taken)
            taken.update(box)
            taken.update(yard)
            built.append(hid)
            count[ham[0]] += 1
            state["hid"] += 1
    # third pass (QA26): a lane of its own for each lane hamlet, then lots along it
    for name, (lx, ly), town, cap, styles, sign in LANE_HAMLETS:
        ham = (name, (X0 + lx, Y0 + ly), town, cap, styles, sign)
        anchors.append(ham)
        count[name] = 0
        ax, ay = ham[1]
        road, dist = nearest_road(ax, ay)
        if road is None or dist > 45:
            continue
        ux, uy = (ax - road[0]), (ay - road[1])
        n = max(1, abs(ux) + abs(uy))
        ends = [(ax + round(ux * L / n), ay + round(uy * L / n)) for L in (22, 14)] + \
               [(ax + round(-uy * L / n), ay + round(ux * L / n)) for L in (22, 14)] + \
               [(ax + round(uy * L / n), ay + round(-ux * L / n)) for L in (22, 14)]
        for end in ends:
            legs = [(road, (ax, ay)), ((ax, ay), end)]
            tiles = []
            for (x1, y1), (x2, y2) in legs:         # Map.road goes along x first, then along y; two tiles wide
                tiles += [(x, y1) for x in range(min(x1, x2), max(x1, x2) + 1)]
                tiles += [(x2, y) for y in range(min(y1, y2), max(y1, y2) + 1)]
            tiles = {(x + a, y + b) for x, y in tiles for a in (0, 1) for b in (0, 1)}
            if all((x, y) in roadset or _open(m, x, y, z, near, rects, set()) for x, y in tiles):   # a lane may cross
                break                                                                            # lots' margins
        else:
            continue
        before = set(m.road_tiles)
        for a_, b_ in legs:
            m.road(a_, b_, z, width=2, wind=True)
        lane = sorted({(x, y) for (x, y, zz) in m.road_tiles - before if zz == z})
        roadset |= set(lane)
        roads.extend(lane)
        for p in lane:
            roadgrid.setdefault((p[0] // 16, p[1] // 16), []).append(p)
            taken.discard(p)
        for rx, ry in lane:
            if count[name] >= cap:
                break
            try_lots(rx, ry, ham, roadset)
    OS.house_paths(m, built[first_pass:], z, reach=40)
    hid = state["hid"]
    # a sign at each hamlet that got houses, on the road verge nearest its anchor
    for name, (ax, ay), _t, _c, _s, line in anchors:
        if not count[name]:
            continue
        for rx, ry in sorted(roads, key=lambda p: (p[0] - ax) ** 2 + (p[1] - ay) ** 2):
            spot = next(((rx + a, ry + b) for a, b in ((0, -1), (0, 1), (-1, 0), (1, 0))
                         if _open(m, rx + a, ry + b, z, set(), [], set()) and not m.items.get((rx + a, ry + b, z))), None)
            if spot:
                m.sign(spot[0], spot[1], z, line)
                break
    gardens = OS.gardens(m, built, z, rng)
    return dict(houses=len(built), gardens=gardens, **count)
