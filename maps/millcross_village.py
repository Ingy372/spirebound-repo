"""Millcross's cottages and lanes (second look, 2026-12-07; the lead's note on the old village: "eight houses still stand
in a 4-by-2 grid of near-identical boxes on a ruler-straight ring road").

The village is laid out like a place that grew: lanes that bend and change width (two tiles, three at the square and
the junctions), a small square in front of the inn with its well, and eight cottages that share no plan:
  a long house, two L-shaped houses (a wing joined on), a small one with a lean-to shed, a two-storey one, and three
  turned to face their lane, the well or the green rather than all facing north;
set back by different amounts, each with a path of its own to the lane and a yard thing of its own (a woodpile, a
vegetable bed, a water trough, sunflowers, a hen run, a cart, a hay stack, a paddock).

Doors, house numbers and names, the inn, the well and the town's temple spot are kept; only the cottages' shapes and
places change (the saved house tiles of Millcross's houses must be cleared once when this goes live).
Its own random numbers; layout_floor1 puts the map's numbers back where the old village left them afterwards.
"""
import random
from collections import deque

import house_plans as HP
import scenery as S
import spire_foot as SF

# rel. to the village's corner; A = the house, wing = a room joined on (an L), leanto = a shed against it (own opening)
HOUSES = [
    dict(A=(2, 11, 13, 6), door="s", style="timber", yard="woodpile"),                          # the long house
    dict(A=(3, 24, 8, 7), door="e", style="sand", wing=(3, 30, 5, 5), yard="vegbed"),           # L, door to the lane
    dict(A=(10, 37, 6, 6), door="n", style="brick", leanto=(6, 38, 5, 4), gap=(8, 41), yard="trough"),
    dict(A=(19, 34, 8, 8), door="n", style="timber", storeys=2, yard="sunflowers"),             # two storeys
    dict(A=(34, 23, 8, 7), door="w", style="sand", yard="hens"),                                # turned to the square
    dict(A=(38, 33, 9, 7), door="e", style="white", yard="cart"),
    dict(A=(55, 30, 8, 6), door="w", style="brick", wing=(58, 35, 5, 6), yard="hay"),           # L, the wing to the back
    dict(A=(54, 12, 8, 7), door="w", style="timber", yard="paddock"),                           # turned to the green
]
# the lanes, as bends; the width at each bend (2 or 3)
LANES = [
    ([(6, 21), (10, 20), (17, 18), (22, 17), (28, 17), (33, 18), (41, 19), (46, 21), (51, 22), (57, 24), (63, 23)],
     [2, 2, 2, 3, 3, 2, 3, 2, 3, 2, 3]),                                                         # the main lane
    ([(40, -3), (40, 4), (42, 11), (41, 18)], [2, 2, 2, 3]),                                     # the Watch Road comes in
    ([(12, 20), (13, 27), (14, 32), (19, 33), (23, 33)], [3, 2, 2, 2, 2]),                       # the west lane
    ([(29, 19), (31, 26), (32, 32), (35, 38), (35, 44)], [3, 2, 2, 2, 3]),                       # the south lane, to the Copse Road
    ([(51, 22), (53, 29), (51, 34), (48, 36)], [3, 2, 2, 2]),                                    # the east lane, to a door
]
MELON, SUNFLOWER, SUNFLOWERS, TROUGH, BUCKET, CHOPPED, BLOCK = 3593, 3667, 3666, 2524, 2873, 2742, 2743
PITCHFORK, RAKE, SCYTHE, SHOVEL, FEATHER, CART = 3451, 3452, 3453, 3457, 5890, 5543
FENCE_H, FENCE_V = 17233, 17232


def _brush(cx, cy, w):
    lo = -(w // 2)
    return [(cx + a, cy + b) for a in range(lo, lo + w) for b in range(lo, lo + w)]


def _lay(m, x, y, z, path_only=False):
    p = (x, y, z)
    if p not in m.ground or p in m.house or any(i in SF._wall_pieces() for i, _a in m.items.get(p, [])):
        return False
    if m.ground[p] not in S.GRASS_IDS and p not in m.road_tiles and m.ground[p] not in (103, 351, 352, 353, 354, 355):
        return False
    m.ground[p] = m.pick("dirt")
    m.clear_items(x, y, z)
    m.road_tiles.add(p)
    return True


def lane(m, ox, oy, z, pts, widths, rng):
    """A lane through the bends, each stretch nudged a tile off the straight line now and then, width as given."""
    for (a, wa), (b, wb) in zip(zip(pts, widths), zip(pts[1:], widths[1:])):
        n = max(abs(b[0] - a[0]), abs(b[1] - a[1]), 1)
        nudge, left = 0, rng.randint(4, 7)
        for i in range(n + 1):
            t = i / n
            x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            left -= 1
            if left <= 0 and 2 < i < n - 2:
                nudge, left = rng.choice((-1, 0, 1)), rng.randint(4, 7)
            if i >= n - 2:
                nudge = 0
            horiz = abs(b[0] - a[0]) >= abs(b[1] - a[1])
            cx, cy = int(round(x)) + (0 if horiz else nudge), int(round(y)) + (nudge if horiz else 0)
            w = wa if t < 0.5 else wb
            for tx, ty in _brush(ox + cx, oy + cy, w):
                _lay(m, tx, ty, z)


def path_to_lane(m, start, z, reach=25):
    """A one-tile path of dirt from a door's step to the nearest lane tile."""
    prev, todo = {start: None}, deque([start])
    while todo:
        x, y = todo.popleft()
        if (x, y, z) in m.road_tiles and (x, y) != start:
            t = prev[(x, y)]
            while t is not None:
                _lay(m, t[0], t[1], z)
                t = prev[t]
            return True
        if abs(x - start[0]) + abs(y - start[1]) > reach:
            continue
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + a, y + b)
            p = (q[0], q[1], z)
            if q in prev or p not in m.ground or p in m.house:
                continue
            if any(i in SF._wall_pieces() or i in DOORS for i, _a in m.items.get(p, [])):
                continue
            prev[q] = (x, y)
            todo.append(q)
    return False


DOORS = set()


def _doors():
    from mapgen import FAMILIES
    return {f[k] for f in FAMILIES.values() for k in ("door_h", "door_v")}


def _rect(r):
    x, y, w, h = r
    return {(xx, yy) for xx in range(x, x + w) for yy in range(y, y + h)}


def join(m, A, B, z, style, floor="wood", hid=None, merge=True, gaps=()):
    """Two buildings that share a wall line become one outline (an L): the walls are laid again round the whole shape,
    piece by piece from their neighbours (Map.autowall), with windows along the longer runs. merge=True opens the shared
    wall (the wing is a room of house hid); merge=False keeps it (a lean-to shed with its own opening in gaps)."""
    from mapgen import FAMILIES
    f = FAMILIES[style]
    walls = SF._wall_pieces()
    U = _rect(A) | _rect(B)
    out = {t for t in U if any((t[0] + a, t[1] + b) not in U for a in (-1, 0, 1) for b in (-1, 0, 1))}
    shared = (_rect(A) - {t for t in _rect(A) if all((t[0] + a, t[1] + b) in _rect(A) for a in (-1, 0, 1) for b in (-1, 0, 1))}) \
        & (_rect(B) - {t for t in _rect(B) if all((t[0] + a, t[1] + b) in _rect(B) for a in (-1, 0, 1) for b in (-1, 0, 1))})
    shared -= out
    doors = {t for t in U if any(i in DOORS for i, _a in m.items.get((t[0], t[1], z), []))}
    wall = (out | (set() if merge else shared)) - doors - set(gaps)
    added = 0
    for t in U - doors:
        p = (t[0], t[1], z)
        m.items[p] = [(i, a) for i, a in m.items.get(p, []) if i not in walls]
        if not m.items[p]:
            del m.items[p]
        if t not in wall and t not in out:
            m.ground[p] = m.pick(floor)
            if hid is not None and merge and p not in m.house:
                m.house[p] = hid
                added += 1
    for t in gaps:
        m.ground[(t[0], t[1], z)] = m.pick(floor)
    m.autowall(wall, z, style)
    for x, y in gaps:                                           # a shed's opening gets the family's open door: a bare
        if not m.items.get((x, y, z)):                          # gap reads as a missing piece (Jay, 2026-12-22)
            m.put(x, y, z, f["door_h"] if (x - 1, y) in wall or (x + 1, y) in wall else f["door_v"])
    for x, y in sorted(wall):                                   # windows along the longer runs, away from doors and corners
        near = any(abs(x - d[0]) <= 1 and abs(y - d[1]) <= 1 for d in doors | set(gaps))
        if near or (x + y) % 4:
            continue
        p = (x, y, z)
        if (x - 1, y) in wall and (x + 1, y) in wall and (x, y - 1) not in wall and (x, y + 1) not in wall and f["wh"]:
            m.items[p] = [(f["wh"], b"")]
        elif (x, y - 1) in wall and (x, y + 1) in wall and (x - 1, y) not in wall and (x + 1, y) not in wall and f["wv"]:
            m.items[p] = [(f["wv"], b"")]
    flags = m.flags.get((A[0] + 1, A[1] + 1, z), 0)
    for t in U:
        if flags:
            m.flags[(t[0], t[1], z)] = flags
    return added


def _yard(m, kind, A, door, z, rng):
    """The yard thing of each cottage, on the side away from the lane where it fits."""
    x, y, w, h = A
    put = lambda xx, yy, iid: SF._place(m, xx, yy, z, iid)
    if kind == "woodpile":                                     # logs stacked along the west wall, a chopping block
        for yy in range(y + 1, y + h - 1):
            put(x - 2, yy, rng.choice([CHOPPED, 2264, 2290]))
        put(x - 3, y + 2, BLOCK)
    elif kind == "vegbed":                                     # a vegetable bed behind the house: melons in dirt rows
        for xx in range(x - 6, x - 1):                         # (west of the house, rows running north-south)
            for yy in range(y + 1, y + 6):
                if (xx, yy, z) in m.ground and (xx, yy, z) not in m.road_tiles and (xx, yy, z) not in m.house:
                    m.ground[(xx, yy, z)] = 103 if xx % 2 == 0 else m.pick("grass")
                    if xx % 2 == 0 and yy % 2 == 1:
                        put(xx, yy, MELON)
        put(x - 4, y + 6, RAKE)
    elif kind == "trough":                                     # a water trough and a bucket by the door
        put(x + w, y + 2, TROUGH)
        put(x + w, y + 4, BUCKET)
    elif kind == "sunflowers":                                 # sunflowers along the sunny wall, a bench
        for yy in range(y + 1, y + h - 1, 2):
            put(x + w, yy, rng.choice([SUNFLOWER, SUNFLOWERS]))
        put(x - 1, y + 3, SF.BENCH)
    elif kind == "hens":                                       # a fenced hen run: nests, straw, feathers, a trough
        hx, hy = x + w + 1, y + 1
        for xx in range(hx, hx + 5):
            for yy in (hy, hy + 4):
                put(xx, yy, FENCE_H)
        for yy in range(hy + 1, hy + 4):
            put(hx + 4, yy, FENCE_V)
        put(hx + 1, hy + 1, SF.NEST[0]); put(hx + 2, hy + 1, SF.NEST[1])
        put(hx + 1, hy + 3, rng.choice(SF.STRAW)); put(hx + 3, hy + 2, FEATHER); put(hx + 2, hy + 3, TROUGH)
        # MW7 (2026-12-21): a hen run is scratched bare: dirt under it, more straw, a third nest
        for xx in range(hx, hx + 4):
            for yy in range(hy + 1, hy + 4):
                p = (xx, yy, z)
                if p in m.ground and p not in m.house and p not in m.road_tiles:
                    m.ground[p] = 103
        put(hx + 3, hy + 1, SF.NEST[0]); put(hx + 1, hy + 2, rng.choice(SF.STRAW)); put(hx + 3, hy + 3, rng.choice(SF.STRAW))
    elif kind == "cart":                                       # a farm cart by the house, sacks beside it, a shovel
        put(x + 2, y + h + 1, CART)
        put(x + 5, y + h + 1, SF.CRATES[0]); put(x + 6, y + h + 1, SF.CRATES[0])
        put(x + 4, y + h + 2, SHOVEL)
    elif kind == "hay":                                        # hay stacked against the wing, a pitchfork, a scythe
        for k in range(4):
            put(x - 1 - (k % 2), y + h + 1 + k, rng.choice(SF.STRAW))
        put(x - 2, y + h + 4, PITCHFORK); put(x - 1, y + h + 5, SCYTHE)
    elif kind == "paddock":                                    # a small paddock behind (east): fence, a trough, straw
        px, py = x + w + 1, y
        for xx in range(px, px + 6):
            for yy in (py, py + 6):
                put(xx, yy, FENCE_H)
        for yy in range(py + 1, py + 6):
            put(px + 5, yy, FENCE_V)
        put(px + 2, py + 3, TROUGH); put(px + 3, py + 1, rng.choice(SF.STRAW)); put(px + 1, py + 5, rng.choice(SF.STRAW))
        # MW7 (2026-12-21): the paddock looked empty: its ground trodden to mud round the trough and the gate side,
        # hay along the back fence, a bucket and a saddle-rack of sorts (a barrel) in the corner
        for xx in range(px, px + 5):
            for yy in range(py + 1, py + 6):
                p = (xx, yy, z)
                if p in m.ground and p not in m.house and p not in m.road_tiles and (abs(xx - px - 2) + abs(yy - py - 3) <= 2 or xx == px):
                    m.ground[p] = 103
        for yy in range(py + 1, py + 6, 2):
            put(px + 4, yy, rng.choice(SF.STRAW))
        put(px + 1, py + 2, BUCKET); put(px + 4, py + 2, SF.BARREL)


def build(m, mx, my, z, hid, claim, rng=None):
    """Lanes, the square, eight cottages. Returns the next free house number."""
    global DOORS
    DOORS = _doors()
    rng = rng or random.Random(4401)
    box = {(x, y, z) for x in range(mx, mx + 64) for y in range(my, my + 44)}
    m.road_tiles -= box                                         # the old roads under the village grass are gone
    for pts, widths in LANES:
        lane(m, mx, my, z, pts, widths, rng)
    S.patch(m, mx + 25, my + 18, 5, 2, z, "dirt", wobble=0.3)    # the square in front of the inn, with its well
    for yy in range(my + 15, my + 21):
        for xx in range(mx + 20, mx + 31):
            if m.ground.get((xx, yy, z)) in (103, 351, 352, 353, 354, 355) or (xx, yy, z) in m.road_tiles:
                _lay(m, xx, yy, z)
    for yy in range(my + 17, my + 22):                          # under the well and round it: one ground, or it is dropped
        for xx in range(mx + 23, mx + 28):
            _lay(m, xx, yy, z)
    path_to_lane(m, (mx + 25, my + 14), z)                       # the inn's step
    _lay(m, mx + 25, my + 14, z)
    SF._place(m, mx + 23, my + 21, z, SF.BENCH); SF._place(m, mx + 28, my + 18, z, SF.BENCH)
    m.sign(mx + 4, my + 20, z, "Millcross notices. LOST: one brown hen, answers to nothing. Return to the cottage by the "
                               "square. WANTED: hands for the harvest, ask Miller Agna.")   # where the main lane ends
    for k, H in enumerate(HOUSES):
        ax, ay, aw, ah = H["A"]
        x0, y0 = mx + ax, my + ay
        claim(f"cottage {hid}", x0, y0, aw, ah)
        plan = HP.pick(hid)
        storeys = H.get("storeys", 1)
        m.house_building(hid, f"Millcross Cottage {hid}", x0, y0, aw, ah, z, town=2,
                         rent=HP.rent_for(800, aw, ah, plan, storeys=storeys, standard=42), door_side=H["door"],
                         style=H["style"], storeys=storeys)
        HP.fit(m, hid, x0, y0, aw, ah, z, H["door"], H["style"], plan, storeys=storeys)
        if H.get("wing"):
            wx, wy, ww, wh = H["wing"]
            m.building(mx + wx, my + wy, ww, wh, z, floor="wood", door_side=None, style=H["style"], windows=False)
            added = join(m, (x0, y0, aw, ah), (mx + wx, my + wy, ww, wh), z, H["style"], hid=hid)
            m.houses[hid]["size"] += added
            inner = (aw - 2) * (ah - 2) * storeys
            m.houses[hid]["rent"] = max(100, int(round(m.houses[hid]["rent"] * (inner + added) / inner / 50.0)) * 50)
            cx, cy = mx + wx + ww // 2, my + wy + wh // 2              # the wing: a bench, a chair, a dresser
            SF._place(m, cx, cy, z, SF.BENCH); SF._place(m, cx, cy + 1, z, SF.CHAIR_N)  # (fixed pieces: a house may hold
            SF._place(m, mx + wx + ww - 2, my + wy + wh - 2, z, HP.DRESSER)            # nothing movable)
        if H.get("leanto"):
            lx, ly, lw, lh = H["leanto"]
            gx, gy = H["gap"]
            m.building(mx + lx, my + ly, lw, lh, z, floor="wood", door_side=None, style=H["style"], pz=False, windows=False)
            join(m, (x0, y0, aw, ah), (mx + lx, my + ly, lw, lh), z, H["style"], merge=False, gaps=[(mx + gx, my + gy)])
            for xx in range(mx + lx + 1, mx + lx + lw - 2):            # firewood stacked in the shed
                SF._place(m, xx, my + ly + 1, z, rng.choice([CHOPPED, 2264, 2290]))
            SF._place(m, mx + lx + 1, my + ly + 2, z, BLOCK)
        ex, ey, _ = m.houses[hid]["entry"]
        path_to_lane(m, (ex, ey), z)
        _lay(m, ex, ey, z)
        _yard(m, H["yard"], (x0, y0, aw, ah), H["door"], z, rng)
        hid += 1
    for px, py in ((mx + 16, my + 14), (mx + 47, my + 26), (mx + 29, my + 30)):   # shade trees where the lanes part
        if S.free(m, px, py, z) and (px, py, z) not in m.road_tiles:
            S.prop(m, px, py, z, 3619)
    SF._place(m, mx + 27, my + 30, z, SF.BENCH)                  # under the tree on the middle lawn, flowers round it
    for dx, dy in ((-2, -1), (-3, 1), (0, 2), (-1, 3), (2, 1)):
        SF._place(m, mx + 29 + dx, my + 30 + dy, z, rng.choice(S.FLOWERS))
    return hid
