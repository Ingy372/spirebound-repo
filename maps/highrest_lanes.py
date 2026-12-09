"""Highrest's outskirts (roadmap HL14, Q152): ordinary gold houses on new lanes outside the town's walls, so its seven
paid homes (the six estates and the Spire Manor's share of the floor) are about one home in five, as the housing design
asks (DESIGN.md 7.3). Bought with !buyhouse at the door like every gold house; Floor 2's price per tile
(lib/spirebound/house_prices.lua) sets what each costs.

Where they stand: the Shelf, the open grass north of the town wall where the Pass road leaves the North Gate. Herders'
and climbers' homes, smaller and plainer than the town's, in Highrest's stone and timber under moss and shingle:

  Wether Lane      west of the Pass road, between the road and the nest rock: eight houses, four each side, small
                   and medium; the lane ends at a well and a bench under the rock.
  Ridgeview Lane   east of the Pass road, under Hornpath Ridge: ten houses, five each side; the lane ends at a cairn
                   lamp and a bench looking out over the Shelf.
  the Pass Road    big houses (two storeys, or long ones) along the road itself, between the gate and the Steppe and
                   Ridge turnings, their doors on the road.

Every house picks its own plan inside (maps/house_plans.py: no two neighbours alike); widths, depths, styles, roofs and
storeys vary along each row so no two neighbours share an outline. A house only goes where the Floor 2 Site allows
(never a road, water, rock, a hunting ground with its margin or a gate's sight); one that cannot fit is left out and
named in the build's output, so the count is always the real one. Fronts stay clear two tiles deep, nothing natural
within a tile of a wall. Lamps come from the lighting pass (maps/lighting.py lights every lane tile).

House ids 230-259 (Highrest's own 200-205, the estates 220-229). Hooked in by maps/floor2_houses.py build().
Everything here is (Claude's call, Jay can veto).
"""
import random

import house_plans as HP
import scenery as S

Z = 7
FIRST_HID = 230
ROOF = {"stone": "shingle", "timber": "moss"}
FENCE_H, FENCE_V = 17233, 17232
LAMP_POST, BENCH, WELL, CAIRN, TROUGH, WOODPILE, HAY = 8660, 2370, 1930, 8503, 2524, 2742, 2786

# the lanes: (name, bends, width). Each starts on the Pass road.
LANES = [
    ("Wether Lane", [(2148, 1195), (2134, 1195), (2121, 1196)], 2),
    ("Ridgeview Lane", [(2150, 1201), (2166, 1201), (2181, 1202)], 2),
]
# rows of houses on a lane: x span (inclusive), top row, depth, door side, widths in order, (style, storeys) in order
ROWS = [
    dict(lane="Wether Lane", x=(2120, 2146), y=1185, h=8, door="s", widths=[5, 6, 5, 6],
         kinds=[("timber", 1), ("stone", 1), ("timber", 2), ("stone", 1)]),
    dict(lane="Wether Lane", x=(2120, 2146), y=1199, h=7, door="n", widths=[6, 5, 5, 6],
         kinds=[("stone", 1), ("timber", 1), ("stone", 1), ("timber", 2)]),
    dict(lane="Ridgeview Lane", x=(2153, 2182), y=1194, h=6, door="s", widths=[5, 5, 6, 5, 5],
         kinds=[("stone", 2), ("timber", 1), ("stone", 1), ("timber", 1), ("stone", 1)]),
    dict(lane="Ridgeview Lane", x=(2153, 2182), y=1204, h=5, door="n", widths=[6, 5, 5, 5, 5],
         kinds=[("timber", 1), ("stone", 1), ("timber", 1), ("stone", 2), ("timber", 1)]),
]
# big houses along the Pass road, doors on the road: (x, y, w, h, door, style, storeys). East of the road they keep out
# of Hornpath Ridge's margin and the sight of its gate; west of it, of the Steppe's.
ROADSIDE = [
    (2153, 1185, 8, 7, "w", "stone", 2),
    (2153, 1177, 8, 7, "w", "timber", 1),
    (2153, 1156, 8, 6, "w", "stone", 1),
    (2153, 1148, 8, 7, "w", "timber", 2),
    (2139, 1175, 7, 7, "e", "timber", 2),
    (2139, 1168, 7, 6, "e", "stone", 1),
    (2139, 1145, 7, 7, "e", "stone", 2),
]
YARDS = ["woodpile", "hay", "trough", "flowers", "bench"]


def _fits(T, x0, y0, w, h, margin=1, door=None):
    """Why this rectangle (and a tile round it) cannot be built on, or None. The tile row in front of the door may be
    a road (a house on the Pass road opens onto it)."""
    for y in range(y0 - margin, y0 + h + margin):
        for x in range(x0 - margin, x0 + w + margin):
            front = (door == "w" and x < x0) or (door == "e" and x >= x0 + w) or (door == "n" and y < y0) or                     (door == "s" and y >= y0 + h)
            why = T.bad(x, y, roads_ok=front)
            if why:
                return why, (x, y)
    return None


def _house(T, hid, name, x0, y0, w, h, door, style, storeys, built):
    """One house, or a line saying why it was left out."""
    why = _fits(T, x0, y0, w, h, door=door)
    if why:
        return f"{name} left out: {why[0]} at {why[1]}"
    m = T.m
    T.clear(x0 - 1, y0 - 1, w + 2, h + 2)
    plan = HP.pick(hid)
    rent = HP.rent_for(3500 if w * h < 40 else 4500, w, h, plan, storeys=storeys)
    m.house_building(hid, name, x0, y0, w, h, Z, town=T.ctx["town_id"], rent=rent, door_side=door, style=style,
                     storeys=storeys)
    m.buildings[-1]["roof"] = ROOF[style]
    HP.fit(m, hid, x0, y0, w, h, Z, door, style, plan, storeys=storeys)
    dx, dy, _ = m.houses[hid]["door"]
    ex, ey, _ = m.houses[hid]["entry"]
    sx, sy = ex - dx, ey - dy
    for k in range(1, 3):                                 # the front: two deep, three wide, clear
        for d in (-1, 0, 1):
            q = (dx + sx * k + sy * d, dy + sy * k + sx * d)
            T.keep.add(q)
            m.clear_items(q[0], q[1], Z)
    T.zones += [(x0, y0, w, h, Z - k) for k in range(storeys)]
    built.append(hid)
    return None


def _walk(T, hid):
    """A short dirt walk from the door to the nearest lane or road tile, when the front does not touch one."""
    m = T.m
    ex, ey, _ = m.houses[hid]["entry"]
    dx, dy, _ = m.houses[hid]["door"]
    sx, sy = ex - dx, ey - dy
    x, y = ex, ey
    path = []
    for _ in range(6):
        if (x, y, Z) in m.road_tiles:
            break
        path.append((x, y))
        x, y = x + sx, y + sy
    else:
        return
    for (px, py) in path:
        if (px, py, Z) not in m.house:
            m.ground[(px, py, Z)] = 416                   # trodden gravel
            m.clear_items(px, py, Z)
            T.keep.add((px, py))


def _yard(T, rng, hid, kind):
    """Something of the household's beside the house, on the side away from the neighbours' fronts."""
    m = T.m
    x0, y0, w, h, _ = m.houses[hid]["rect"]
    dx, dy, _ = m.houses[hid]["door"]
    ex, ey, _ = m.houses[hid]["entry"]
    # the corner of the front beside the door, one tile out from the wall
    if ey != dy:
        fy = ey
        spots = [(x0 + 1, fy), (x0 + w - 2, fy)]
    else:
        fx = ex
        spots = [(fx, y0 + 1), (fx, y0 + h - 2)]
    spots = [p for p in spots if p not in T.keep and abs(p[0] - dx) + abs(p[1] - dy) > 1]
    if not spots:
        return
    x, y = spots[0]
    iid = {"woodpile": WOODPILE, "hay": HAY, "trough": TROUGH, "bench": BENCH,
           "flowers": rng.choice(S.FLOWERS)}[kind]
    T.put(x, y, iid)


def _garden(T, rng, hid):
    """A fenced kitchen plot behind a house whose back looks onto open Shelf (never into a margin, a road or the wall)."""
    m = T.m
    x0, y0, w, h, _ = m.houses[hid]["rect"]
    _dx, dy, _ = m.houses[hid]["door"]
    ey = m.houses[hid]["entry"][1]
    if ey <= dy:                                          # only the north rows: their backs face the open Shelf
        return False
    g = (x0, y0 - 6, x0 + w - 1, y0 - 2)
    if _fits(T, g[0], g[1], g[2] - g[0] + 1, g[3] - g[1] + 1) or any(
            m.items.get((x, y, Z)) and not all(i in S.SCENERY for i, _a in m.items[(x, y, Z)])
            for x in range(g[0], g[2] + 1) for y in range(g[1], g[3] + 1)):
        return False
    T.clear(g[0], g[1], g[2] - g[0] + 1, g[3] - g[1] + 1, T.grass)
    gate = ((g[0] + g[2]) // 2, g[3])
    for x in range(g[0], g[2] + 1):
        for y in (g[1], g[3]):
            if (x, y) != gate:
                T.put(x, y, FENCE_H)
    for y in range(g[1] + 1, g[3]):
        for x in (g[0], g[2]):
            T.put(x, y, FENCE_V)
    T.keep.add((gate[0], gate[1] + 1))
    for y in range(g[1] + 1, g[3]):
        for x in range(g[0] + 1, g[2]):
            if x % 2 == 0:
                m.ground[(x, y, Z)] = 104                 # turned soil
                if y % 2 == 1 and rng.random() < 0.7:
                    T.put(x, y, rng.choice([2738, 2739, 3605]))
    return True


def build(T):
    """Builds the lanes and their houses on the Floor 2 Site T (maps/floor2_houses.py). Returns the ids built."""
    rng = random.Random(1414)
    m = T.m
    for name, pts, width in LANES:
        T.lane(pts, width=width)
    hid, built, left = FIRST_HID, [], []
    numbers = {}
    for row in ROWS:
        x = row["x"][0]
        for w, (style, storeys) in zip(row["widths"], row["kinds"]):
            if x + w - 1 > row["x"][1]:
                break
            numbers[row["lane"]] = numbers.get(row["lane"], 0) + 1
            name = f"{row['lane']} {numbers[row['lane']]}"
            why = _house(T, hid, name, x, row["y"], w, row["h"], row["door"], style, storeys, built)
            if why:
                left.append(why)
            hid += 1
            x += w + 1
    for k, (x, y, w, h, door, style, storeys) in enumerate(ROADSIDE, 1):
        why = _house(T, hid, f"Pass Road {k}", x, y, w, h, door, style, storeys, built)
        if why:
            left.append(why)
        hid += 1
    for i, h_ in enumerate(built):
        _walk(T, h_)
        if not _garden(T, rng, h_):
            _yard(T, rng, h_, YARDS[i % len(YARDS)])
    # each lane ends at something: Wether Lane at a well and a bench under the nest rock, Ridgeview Lane at a cairn
    # lamp and a bench looking out over the Shelf
    (wx, wy) = LANES[0][1][-1]
    T.put(wx - 2, wy, WELL)
    T.put(wx - 2, wy + 2, BENCH)
    (rx, ry) = LANES[1][1][-1]
    T.put(rx + 2, ry, CAIRN)
    T.put(rx + 2, ry - 1, LAMP_POST)
    T.put(rx + 2, ry + 2, BENCH)
    m.sign(2146, 1193, Z, "Wether Lane. Herders' houses, sold for gold: say !buyhouse at a door.")
    m.sign(2152, 1199, Z, "Ridgeview Lane. Houses under Hornpath Ridge, sold for gold: say !buyhouse at a door.")
    m.points["f2_wether_lane"] = (2134, 1195, Z)
    m.points["f2_ridgeview_lane"] = (2166, 1201, Z)
    print(f"Highrest outskirts: {len(built)} gold houses on Wether Lane, Ridgeview Lane and the Pass Road"
          + (f"; left out: {'; '.join(left)}" if left else ""))
    return built
