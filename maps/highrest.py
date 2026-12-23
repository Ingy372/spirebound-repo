"""Highrest, Floor 2's town (roadmap HL3). The plan and why it is laid out so: maps/highrest_plan.py.

Hooked in by maps/layout_floor.py (HOOKS[2]["town"]): build(ctx) builds the town in place of the placeholder box and
returns dict(rect=..., temple=...). It sets every point, NPC and house the box set (f2_temple, floor2_landing,
f2_down_src, beacon_2_1..4, the eight NPCs the server has, houses 200-205), and lays the floor's three main roads
itself (LAYS_ROADS) exactly as the placeholder did outside the walls, so the grounds' spurs meet them where they always
did; inside the walls the town's own streets take over.

Only real builders: walls through Map.autowall and Map.building, upper storeys through Map.storey and Map.stairs,
houses through Map.house_building and maps/house_plans.py, the knoll through Map.hill and Map.ramp, multi-piece objects
completed by Map.finish, rooms furnished by maps/furnish.py where they are still bare, streets lit by
maps/lighting.light_paths. Its own random numbers.
"""
import math
import random
from collections import deque

import furnish as FU
import highrest_plan as P
import house_plans as HP
import lighting as LI
import millcross_village as MV
import scenery as S
import spire_foot as SF

LAYS_ROADS = True
UPPER = (6, 5)                    # levels above the street that are town too (upper storeys, the knoll, roofs)
Z, UP = 7, 6

ROCKSOIL, GRASS_T, DRIED = [4394, 4395], [4515, 4526, 4526, 4517, 4518], [970, 971]
SLAB, SLAB2, GREYTILE, WOOD = 430, 429, 429, 408
MOUNTAIN = 1128
BENCH, TABLE, CHAIR_N, CHAIR_S, CHAIR_E, CHAIR_W = 2370, 2315, 2364, 2362, 2363, 2365
BARRELS, CRATES = [2523, 116], [2519, 117, 118]
BALE_WHITE, BALE_YELLOW, SPOOL, YARN_WINCH, LOOM_A, LOOM_B = 142, 143, 5886, 21825, 21821, 21822
HIDE_RACKS = [2738, 2739, 2740, 2741]
FURS = [2587, 2588, 2591]
WELL = 1930
CAIRN = 8503                       # a heap of mossy stones
CRACK = 6298
TROUGH, BUCKET, CART, BASKET, BACK_BASKET = 2524, 2873, 5543, 2855, 12644
ROPES = [6981, 6982, 6983]
HEMP_ROPE, ROPE_LADDER = 20206, 5542
NETS = [2745, 2746, 2747, 2748]
CRANE = 3493
WINCH_DRUM = 17940
TELESCOPE = 3484
ANVIL, BELLOWS, FORGE_FIRE, COAL = 3458, 35181, 2115, 2113
ORE, ORE_WAGON = 5880, 7131
KETTLE, FIRE_PIT = 11811, 1997
ARMOUR_RACK, WEAPON_RACK, WEAPON_RACK2, TROPHY = 6112, 6110, 5852, 872
BOOKCASE_N, BOOKCASE_W, CHEST = 2437, 2438, 2472
ALTAR = 3515
FIRE_BOWL = 30964                  # the Floor Beacon's bowl
BED = 2487
FENCE_POSTS = [2171, 2172, 2173]   # a wooden rail fence (the cliff railing)
FENCE_H, FENCE_V = 17233, 17232
FENCE_GATE = 2177                  # closed fence gate
TIMBER_DOOR_SHUT = 1640            # the timber family's closed door on a horizontal wall
STRAW = SF.STRAW
PICK, SHOVEL = 3456, 3457
LARCH = [3614, 3682]
GREEN_TAPESTRY = SF.TAPESTRY["green"]


# ------------------------------------------------------------------------------------------------ helpers
class Town:
    def __init__(self, ctx):
        self.ctx, self.m = ctx, ctx["m"]
        self.ox, self.oy = ctx["X0"] + P.TOWN[0], ctx["Y0"] + P.TOWN[1]
        self.rng = random.Random(2301)
        self.streets = set()          # town tiles of every street, lane and path (x, y)
        self.solid = set()            # town tiles inside a building's rectangle (walls included)
        self.rock = set()             # town tiles raised as rock nobody walks on
        self.knoll = set()            # town tiles of the temple's knoll (walkable, level 6)
        self.keep = set()             # tiles dressing must leave alone (door steps, NPC spots, gates)
        self.doors = []               # (x, y, side) of every door, town coordinates

    def w(self, x, y):
        return self.ox + x, self.oy + y

    def p(self, x, y, z=Z):
        return (self.ox + x, self.oy + y, z)

    def inside(self, x, y):
        return 0 <= x < P.W and 0 <= y < P.H

    def free(self, x, y, z=Z):
        p = self.p(x, y, z)
        return p in self.m.ground and not self.m.items.get(p) and self.m.ground[p] != MOUNTAIN

    def put(self, x, y, iid, z=Z, force=False):
        """Place a thing on a free tile (fixtures are locked as SF._put does). Never on a street, a door step or a
        kept tile, unless force."""
        if not force and (z == Z and ((x, y) in self.keep or (x, y) in self.streets)):
            return False
        if not self.free(x, y, z):
            return False
        for dx, dy, _piece in _parts().get(iid, []):   # a bench, a fur, a well: all its tiles free and on one ground
            q = (x + dx, y + dy)
            if not self.free(*q, z) or (z == Z and (q in self.streets or q in self.keep) and not force):
                return False
        for dx, dy, _piece in _parts().get(iid, []):
            self.m.ground[self.p(x + dx, y + dy, z)] = self.m.ground[self.p(x, y, z)]
        SF._put(self.m, *self.w(x, y), z, iid)
        return True

    def sign(self, x, y, text, z=Z):
        p = self.p(x, y, z)
        self.m.clear_items(*p)
        self.m.sign(*p, text)
        self.keep.add((x, y))


_PARTS = {}


def _parts():
    """Multi-piece objects (tools/object_parts.json): item id -> [[dx, dy, piece], ...]."""
    if not _PARTS:
        import json
        from pathlib import Path
        path = Path(__file__).resolve().parent.parent / "tools" / "object_parts.json"
        _PARTS.update({int(k): v for k, v in json.loads(path.read_text())["parts"].items()})
    return _PARTS


def _noise(x, y, seed, scale=6.0):
    return S.noise(x / scale * 3.0, y / scale * 3.0, seed)


def _brush(cx, cy, w):
    lo = -(w // 2)
    return [(cx + a, cy + b) for a in range(lo, lo + w) for b in range(lo, lo + w)]


# ------------------------------------------------------------------------------------------------ build
def build(ctx):
    T = Town(ctx)
    m = T.m
    ctx["highrest"] = T
    _roads(T)
    _ground(T)
    _rock(T)
    _knoll(T)
    _wall(T)
    _buildings(T)
    _houses(T)
    _streets(T)
    _square(T)
    _door_paths(T)
    _temple(T)
    _interiors(T)
    _outside(T)
    _lights(T)
    box = (T.ox, T.oy, T.ox + P.W, T.oy + P.H)
    T.furnished = FU.furnish(m, box)
    FU.carpets(m, box)
    temple = T.p(*P.TEMPLE_SPOT)
    return dict(rect=(T.ox, T.oy, P.W, P.H), temple=temple)


def _roads(T):
    """The floor's three main roads, laid exactly as the placeholder laid them (outside the walls nothing moves); the
    stretch inside the town is then given back to the town."""
    m, ctx = T.m, T.ctx
    X0, Y0, path = ctx["X0"], ctx["Y0"], ctx["path"]
    from floors import SIZE
    cx, cy = T.ox + P.W // 2, T.oy + P.H // 2
    m.road((X0 + 20, cy), (cx, cy), Z, key=path)
    m.road((cx, cy), (X0 + SIZE - 20, cy), Z, key=path)
    m.road((cx, Y0 + 90), (cx, T.oy), Z, key=path)
    m.road_tiles = {t for t in m.road_tiles if not (t[2] == Z and T.inside(t[0] - T.ox, t[1] - T.oy))}
    # where the roads really meet the town's edges (the gates must stand there)
    T.road_ends = {}
    for side, (dx, dy) in (("west", (-1, None)), ("east", (P.W, None)), ("north", (None, -1))):
        if dy is None:
            ys = sorted(y - T.oy for (x, y, z) in m.road_tiles if z == Z and x == T.ox + dx and -3 <= y - T.oy < P.H)
            T.road_ends[side] = ys
        else:
            xs = sorted(x - T.ox for (x, y, z) in m.road_tiles if z == Z and y == T.oy + dy and 0 <= x - T.ox < P.W)
            T.road_ends[side] = xs
    want = {"west": [g[1] for g in P.GATES["west"]], "east": [g[1] for g in P.GATES["east"]],
            "north": [g[0] for g in P.GATES["north"]]}
    for side in want:
        if T.road_ends[side] != want[side]:
            print(f"Highrest: the {side} road meets the town at {T.road_ends[side]}, the gate is at {want[side]}")


def _ground(T):
    """The terrace: rock soil and tough grass in patches (no lawn, no paving between the buildings)."""
    m = T.m
    for y in range(P.H):
        for x in range(P.W):
            v, u = _noise(x, y, 31, 7.0), _noise(x, y, 37, 3.0)
            g = ROCKSOIL if v > 0.68 and u > 0.55 else DRIED if v < 0.12 else GRASS_T
            m.ground[T.p(x, y)] = T.rng.choice(g)
            m.clear_items(*T.p(x, y))


def _raise(T, cells, top):
    """Rock a player never walks on: mountain at level 7, rock soil and grass on top (Map.hill; the faces and rims
    come from Map.edge_grounds)."""
    m = T.m
    cells = sorted(cells)
    m.hill([T.w(x, y) for x, y in cells], UP, ground="grass")
    for x, y in cells:
        m.ground[T.p(x, y, UP)] = T.rng.choice(top(x, y))


def _rock(T):
    """The Switchback's shoulders and the crags along the cliff edges (and the two tiles beyond the edge, so the town's
    crags meet the land's cliff without a trench between them)."""
    cells = set()
    for x0, y0, w, h in P.ROCK_RECTS:
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                cells.add((x, y))
    # ragged faces: along each shoulder the face steps in by a tile now and then (the legs only ever get wider), and
    # the shoulder's free end is rounded off
    rng = random.Random(2302)
    for x0, y0, w, h in P.ROCK_RECTS:
        horiz = w >= h
        length, k = (w if horiz else h), 0
        while k < length:
            run, side = rng.randint(3, 6), rng.choice((None, 0, 1))
            for i in range(k, min(length, k + run)):
                if side is None or i in (0, length - 1):
                    continue
                if horiz:
                    cells.discard((x0 + i, y0 if side == 0 else y0 + h - 1))
                else:
                    cells.discard((x0 if side == 0 else x0 + w - 1, y0 + i))
            k += run
    edge = set()
    lo, hi = P.CLIFF_DEPTH
    for y in range(P.CLIFF_FROM["west"], P.H + 2):
        d = lo + int(round((hi - lo) * _noise(0, y, 41, 4.0)))
        edge |= {(x, y) for x in range(-2, d - 1)}
    for y in range(P.CLIFF_FROM["east"], P.H + 2):
        d = lo + int(round((hi - lo) * _noise(P.W, y, 43, 4.0)))
        edge |= {(x, y) for x in range(P.W - d + 1, P.W + 2)}
    for x in range(-2, P.W + 2):
        d = lo + int(round((hi - lo) * _noise(x, P.H, 47, 4.0)))
        edge |= {(x, y) for y in range(P.H - d + 1, P.H + 2)}
    T.edge = edge
    T.rock = cells | edge             # trimmed against buildings and streets in _buildings / _streets, raised there
    T.rock_planned = set(T.rock)


def _commit_rock(T):
    """Raise the rock that is left once buildings, houses, streets and the winch have taken their tiles (each keeps
    one tile of its own ground round it). Slivers with fewer than three raised neighbours are dropped."""
    busy = set()
    for (x, y) in T.solid | T.streets | T.platform:
        busy |= {(x + a, y + b) for a in (-1, 0, 1) for b in (-1, 0, 1)}
    # the crags keep a tile off everything; the Switchback's shoulders are laid out to fit and only give way to a
    # street or a building itself
    cells = {c for c in T.rock if c not in busy or (c not in T.edge and c not in T.solid and c not in T.streets)}
    for _ in range(2):
        cells = {c for c in cells if sum((c[0] + a, c[1] + b) in cells for a in (-1, 0, 1) for b in (-1, 0, 1)
                                         if (a, b) != (0, 0)) >= 3}
    T.rock = cells

    def top(x, y):
        return ROCKSOIL if _noise(x, y, 53, 3.0) > 0.6 else GRASS_T
    _raise(T, cells, top)
    # the tops seen from the street: tough grass, loose stones, ferns and a few wind-bent firs (nobody walks there)
    rng = random.Random(2303)
    for (x, y) in sorted(cells):
        r = rng.random()
        if r < 0.07 and all((x + a, y + b) in cells for a in (-1, 0, 1) for b in (-1, 0, 1)):
            T.m.put(*T.w(x, y), UP, rng.choice(LARCH))
        elif r < 0.22:
            T.m.put(*T.w(x, y), UP, rng.choice(S.STONES + S.FERNS + S.FLOWERS))


def _knoll(T):
    """The Crown: a rock outcrop north of the market, the highest ground in town. The temple stands in its lap at street
    level, the rock rising behind it and on both sides, its forecourt opening south onto the market. (The temple stays
    on the street level: the walk test and the seal check walk Floor 2 from f2_temple on one level.)"""
    cx, cy = P.KNOLL_C
    rx, ry = P.KNOLL_R
    tx, ty, tw, th = P.TEMPLE
    fx, fy, fw, fh = P.FORECOURT
    lap = {(x, y) for x in range(tx - 1, tx + tw + 1) for y in range(ty - 1, ty + th + 1)}       # a walk round the temple
    lap |= {(x, y) for x in range(fx, fx + fw) for y in range(fy, fy + fh)}
    cells = set()
    for y in range(P.KNOLL_Y[0], P.KNOLL_Y[1] + 1):
        for x in range(P.KNOLL_X[0], P.KNOLL_X[1] + 1):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 1.0 - 0.18 * _noise(x, y, 61, 3.0) and (x, y) not in lap:
                cells.add((x, y))
    for _ in range(2):                                        # no slivers of rock
        cells = {c for c in cells if sum((c[0] + a, c[1] + b) in cells for a in (-1, 0, 1) for b in (-1, 0, 1)
                                         if (a, b) != (0, 0)) >= 3}
    T.knoll = cells
    T.lap = lap
    m = T.m

    def top(x, y):
        return GRASS_T if _noise(x, y, 67, 4.0) > 0.3 else ROCKSOIL
    _raise(T, cells, top)
    rng = random.Random(2304)
    for (x, y) in sorted(cells):                              # the Crown's top: wind-bent firs, stones, heather
        r = rng.random()
        if r < 0.12 and all((x + a, y + b) in cells for a in (-1, 0, 1) for b in (-1, 0, 1)):
            m.put(*T.w(x, y), UP, rng.choice(LARCH))
        elif r < 0.3:
            m.put(*T.w(x, y), UP, rng.choice(S.STONES + S.FERNS + S.FLOWERS))
    for y in range(fy, fy + fh):                              # the forecourt: slabs, one kind (benches need one ground)
        for x in range(fx, fx + fw):
            m.ground[T.p(x, y)] = SLAB
            T.streets.add((x, y))
            m.road_tiles.add(T.p(x, y))
    for (x, y) in lap - {(x, y) for x in range(fx, fx + fw) for y in range(fy, fy + fh)}:
        if T.inside(x, y):
            m.ground[T.p(x, y)] = T.rng.choice(GRASS_T)


def _wall(T):
    """The town wall on the landward side, with its three gates."""
    gates = {g for gs in P.GATES.values() for g in gs}
    tiles = [t for t in P.WALL_N + P.WALL_W + P.WALL_E if t not in gates]
    T.m.autowall([T.w(*t) for t in tiles], Z, "stone")
    T.solid |= set(tiles)
    for side, gs in P.GATES.items():
        for g in gs:
            T.streets.add(g)
            T.keep.add(g)


# ------------------------------------------------------------------------------------------------ buildings
def _door_step(at, side):
    return {"s": (at[0], at[1] + 1), "n": (at[0], at[1] - 1), "e": (at[0] + 1, at[1]), "w": (at[0] - 1, at[1])}[side]


def _buildings(T):
    m = T.m
    m.claimed = getattr(m, "claimed", [])
    T.platform = set()
    for b in P.BUILDINGS:
        x0, y0, w, h = b["rect"]
        wx, wy = T.w(x0, y0)
        gaps = [T.w(*g) for g in b.get("gaps", [])]
        door = m.building(wx, wy, w, h, Z, floor="wood", door_side=b["door"], style=b["style"],
                          doors=not b.get("shut"), door=T.w(*b["at"]), extra_gaps=gaps)
        m.buildings[-1]["roof"] = b["roof"]
        m.claimed.append((b["name"], wx, wy, w, h))
        T.solid |= {(x, y) for x in range(x0, x0 + w) for y in range(y0, y0 + h)}
        for g in [b["at"]] + list(b.get("gaps", [])):
            side = b["door"]
            T.doors.append((g[0], g[1], side))
            T.keep |= {g, _door_step(g, side)}
        if b.get("shut"):
            m.put(*T.w(*b["at"]), Z, TIMBER_DOOR_SHUT)
        for k in range(1, b.get("storeys", 1)):
            m.storey(wx, wy, w, h, Z - k, floor="wood", style=b["style"])
        if b.get("storeys", 1) > 1:
            sx, sy = b["stairs"]
            m.stairs(*T.w(sx, sy), Z, floor="wood", name=f"highrest_{b['key']}")
            T.keep |= {(sx, sy), (sx, sy + 1), (sx, sy - 1)}
        for xx in b.get("inner", []):                     # inner walls: the forge's three rooms
            m.autowall([T.w(xx, y) for y in range(y0 + 1, y0 + h - 1)], Z, b["style"])
        if b.get("npc"):
            name, (nx, ny) = b["npc"]
            m.npcs.append((name, T.p(nx, ny)))
            T.keep.add((nx, ny))
        for nm, (sx, sy) in ([b["spot"]] if b.get("spot") else []) + b.get("spots", []):
            m.points[nm] = T.p(sx, sy)
            T.keep.add((sx, sy))
    T.sign_at = {}
    # the temple in the Crown's lap
    tx, ty, tw, th = P.TEMPLE
    m.building(*T.w(tx, ty), tw, th, Z, floor="stonetile", door_side="s", style="stone", doors=True)
    m.buildings[-1]["roof"] = "shingle"
    m.claimed.append(("Highrest Temple", *T.w(tx, ty), tw, th))
    T.solid |= {(x, y) for x in range(tx, tx + tw) for y in range(ty, ty + th)}
    T.temple_door = (tx + tw // 2, ty + th - 1)
    T.doors.append((*T.temple_door, "s"))
    T.keep |= {T.temple_door, (T.temple_door[0], T.temple_door[1] + 1)}
    # the goods winch's platform: planks out to the cliff edge
    wx, wy, ww, wh = P.WINCH
    T.platform = {(x, y) for x in range(wx, wx + ww) for y in range(wy, wy + wh)}


def _houses(T):
    m = T.m
    MV.DOORS = MV._doors()
    town_id = T.ctx["town_id"]
    for H in P.HOUSES:
        hid = H["hid"]
        x0, y0, w, h = H["A"]
        wx, wy = T.w(x0, y0)
        plan = HP.pick(hid)
        storeys = H.get("storeys", 1)
        rent = HP.rent_for(4000 + 500 * (hid - 200), w, h, plan, storeys=storeys)
        m.house_building(hid, H["name"], wx, wy, w, h, Z, town=town_id, rent=rent, door_side=H["door"],
                         style=H["style"], storeys=storeys)
        m.buildings[-1]["roof"] = H["roof"]
        HP.fit(m, hid, wx, wy, w, h, Z, H["door"], H["style"], plan, storeys=storeys)
        T.solid |= {(x, y) for x in range(x0, x0 + w) for y in range(y0, y0 + h)}
        if H.get("wing"):
            ax, ay, aw, ah = H["wing"]
            m.building(*T.w(ax, ay), aw, ah, Z, floor="wood", door_side=None, style=H["style"], windows=False)
            m.buildings[-1]["roof"] = H["roof"]
            added = MV.join(m, (wx, wy, w, h), (*T.w(ax, ay), aw, ah), Z, H["style"], hid=hid)
            m.houses[hid]["size"] += added
            inner = (w - 2) * (h - 2) * storeys
            m.houses[hid]["rent"] = max(100, int(round(m.houses[hid]["rent"] * (inner + added) / inner / 50.0)) * 50)
            cx, cy = ax + aw // 2, ay + ah // 2
            SF._place(m, *T.w(cx, cy), Z, BENCH)
            SF._place(m, *T.w(cx, cy + 1), Z, CHAIR_N)
            SF._place(m, *T.w(ax + aw - 2, ay + 1), Z, HP.DRESSER)
            T.solid |= {(x, y) for x in range(ax, ax + aw) for y in range(ay, ay + ah)}
        if H.get("leanto"):
            lx, ly, lw, lh = H["leanto"]
            gx, gy = H["gap"]
            m.building(*T.w(lx, ly), lw, lh, Z, floor="wood", door_side=None, style=H["style"], pz=False, windows=False)
            m.buildings[-1]["roof"] = H["roof"]
            MV.join(m, (wx, wy, w, h), (*T.w(lx, ly), lw, lh), Z, H["style"], merge=False, gaps=[T.w(gx, gy)])
            for xx in range(lx + 1, lx + lw - 2):          # firewood and tools in the shed
                SF._place(m, *T.w(xx, ly + 1), Z, T.rng.choice([2742, 2264, 2290]))
            SF._place(m, *T.w(lx + lw - 2, ly + 2), Z, 2743)
            T.solid |= {(x, y) for x in range(lx, lx + lw) for y in range(ly, ly + lh)}
            T.keep |= {(gx, gy), (gx, gy + 1)}
            T.doors.append((gx, gy, "s"))
        ex, ey, _ = m.houses[hid]["entry"]
        T.keep.add((ex - T.ox, ey - T.oy))
        dx, dy, _ = m.houses[hid]["door"]
        T.doors.append((dx - T.ox, dy - T.oy, H["door"]))
    m.autowall([T.w(x, y) for (x, y) in P.GARDEN_WALL], Z, "stone")     # one run, so its pieces join
    T.solid |= set(P.GARDEN_WALL)


# ------------------------------------------------------------------------------------------------ streets
def _lay(T, x, y, gid):
    m = T.m
    if not T.inside(x, y) or (x, y) in T.solid or (x, y) in T.knoll:
        return False
    p = T.p(x, y)
    if any(i in SF._wall_pieces() for i, _a in m.items.get(p, [])):
        return False
    m.ground[p] = gid
    m.clear_items(*p)
    m.road_tiles.add(p)
    T.streets.add((x, y))
    return True


def _street(T, pts, widths, gid, nudge=True):
    for (a, wa), (b, wb) in zip(zip(pts, widths), zip(pts[1:], widths[1:])):
        n = max(abs(b[0] - a[0]), abs(b[1] - a[1]), 1)
        off, left = 0, T.rng.randint(4, 7)
        for i in range(n + 1):
            t = i / n
            x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            left -= 1
            if nudge and left <= 0 and 2 < i < n - 2 and n >= 8:
                off, left = T.rng.choice((-1, 0, 0, 1)), T.rng.randint(4, 7)
            if i >= n - 2 or i <= 1:
                off = 0
            horiz = abs(b[0] - a[0]) >= abs(b[1] - a[1])
            cx, cy = int(round(x)) + (0 if horiz else off), int(round(y)) + (off if horiz else 0)
            w = wa if t < 0.5 else wb
            for tx, ty in _brush(cx, cy, w):
                _lay(T, tx, ty, gid)


def _lane(T, pts):
    """An earth lane: one tile wide with a second tile beside it now and then, wandering a tile either way, and fading
    into the grass at an end that meets no street (a few patchy tiles, then nothing)."""
    m = T.m
    core = []
    for a, b in zip(pts, pts[1:]):
        n = max(abs(b[0] - a[0]), abs(b[1] - a[1]), 1)
        horiz = abs(b[0] - a[0]) >= abs(b[1] - a[1])
        for i in range(n + (1 if b == pts[-1] else 0)):
            t = i / n
            x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            off = int(round(1.1 * math.sin((x + y) / 4.3 + pts[0][0])))
            if i <= 1 or i >= n - 1:
                off = 0
            cx, cy = int(round(x)) + (0 if horiz else off), int(round(y)) + (off if horiz else 0)
            if core and abs(cx - core[-1][0]) + abs(cy - core[-1][1]) == 2 and cx != core[-1][0] and cy != core[-1][1]:
                core.append((cx, core[-1][1]))            # no diagonal step: keep the lane joined edge to edge
            if not core or core[-1] != (cx, cy):
                core.append((cx, cy))

    def meets_street(pt):
        return any((pt[0] + a, pt[1] + b) in T.streets for a in range(-2, 3) for b in range(-2, 3))
    fade_a, fade_b = not meets_street(core[0]), not meets_street(core[-1])
    L = len(core)
    for i, (cx, cy) in enumerate(core):
        k = min(i if fade_a else 99, (L - 1 - i) if fade_b else 99)
        if k < 4 and T.rng.random() > (k + 1) / 5.0:
            continue                                         # the fading end: patchy, then gone
        _lay(T, cx, cy, P.LANE)
        if k >= 4 and _noise(cx, cy, 111, 2.5) > 0.55:      # widened here and there to two
            nx = core[min(i + 1, L - 1)][0] - core[max(i - 1, 0)][0]
            side = (0, 1) if abs(nx) >= 1 else (1, 0)
            _lay(T, cx + side[0], cy + side[1], P.LANE)


def _streets(T):
    for name, gid, pts, widths in P.STREETS:               # the streets first, then the lanes that leave them
        if gid != P.LANE:
            _street(T, pts, widths, gid, nudge=name not in ("the Switchback", "Crown Steps"))
    for name, gid, pts, widths in P.STREETS:
        if gid == P.LANE:
            _lane(T, pts)
    for g in [g for gs in P.GATES.values() for g in gs]:  # the gateways show the street
        T.m.ground[T.p(*g)] = P.SETTS
        T.m.road_tiles.add(T.p(*g))
    # the winch platform: planks to the edge
    for (x, y) in T.platform:
        T.m.ground[T.p(x, y)] = WOOD
        T.m.clear_items(*T.p(x, y))
    _commit_rock(T)


def _square(T):
    """Shearing Square: setts in an irregular round, a ring of slabs round the climbers' cairn."""
    m = T.m
    cx, cy = P.SQUARE_C
    rx, ry = P.SQUARE_R
    T.square = set()
    for y in range(int(cy - ry - 2), int(cy + ry + 3)):
        for x in range(int(cx - rx - 2), int(cx + rx + 3)):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 1.0 - 0.22 * _noise(x, y, 71, 3.0) and _lay(T, x, y, P.SQUARE_GROUND):
                T.square.add((x, y))
    ax, ay = P.CAIRN
    for y in range(ay - 3, ay + 5):
        for x in range(ax - 4, ax + 6):
            if (x, y) in T.square and ((x - ax - 0.5) / 4.2) ** 2 + ((y - ay - 0.8) / 3.6) ** 2 <= 1.0:
                m.ground[T.p(x, y)] = SLAB if (x * 7 + y * 3) % 4 else SLAB2
    m.ground[T.p(*P.CRACKED)] = SLAB
    m.put(*T.w(*P.CRACKED), Z, CRACK)
    m.points["f2_cracked_flagstone"] = T.p(*P.CRACKED)
    T.keep.add(P.CRACKED)


def _door_paths(T):
    """A gravel path from every door's step to the nearest street (as Millcross's cottages have)."""
    m = T.m
    for (x, y, side) in T.doors:
        sx, sy = _door_step((x, y), side)
        if (sx, sy) in T.streets or not T.inside(sx, sy):
            continue
        prev, todo, found = {(sx, sy): None}, deque([(sx, sy)]), None
        while todo:
            q = todo.popleft()
            if q in T.streets and q != (sx, sy):
                found = q
                break
            if abs(q[0] - sx) + abs(q[1] - sy) > 30:
                continue
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                r = (q[0] + a, q[1] + b)
                if r in prev or not T.inside(*r) or r in T.solid or r in T.knoll or r in T.rock:
                    continue
                if T.p(*r) not in m.ground or m.ground[T.p(*r)] == MOUNTAIN:
                    continue
                prev[r] = q
                todo.append(r)
        t = prev.get(found) if found else None
        _lay(T, sx, sy, P.LANE)
        while t is not None:
            _lay(T, t[0], t[1], P.LANE)
            t = prev[t]
        if not found:
            print(f"Highrest: no street reached from the door at {x},{y}")


# ------------------------------------------------------------------------------------------------ the temple
def _temple(T):
    m, ctx = T.m, T.ctx
    n, spec, Pn = ctx["n"], ctx["spec"], ctx["P"]
    tx, ty, tw, th = P.TEMPLE
    temple = T.p(*P.TEMPLE_SPOT, Z)
    m.towns.append((ctx["town_id"], spec["town"], temple))
    m.points[Pn + "temple"] = temple
    m.points[f"floor{n}_landing"] = T.p(P.TEMPLE_SPOT[0], P.TEMPLE_SPOT[1] + 2, Z)
    m.points[Pn + "down_src"] = T.p(*P.PORTAL_DOWN, Z)          # the portal back down (linked in tools/mapgen.py)
    T.sign(P.PORTAL_DOWN[0] - 1, P.PORTAL_DOWN[1], f"Portal down to Floor {n - 1}, Hearthgate.", Z)
    put = lambda x, y, iid: T.put(x, y, iid, Z, force=True)
    put(*P.ALTAR, ALTAR)
    m.npcs.append((f"Priest of {spec['town']}", T.p(P.ALTAR[0], P.ALTAR[1] + 1, Z)))
    for x in (P.ALTAR[0] - 2, P.ALTAR[0] + 2):
        put(x, P.ALTAR[1], COAL)
    for x in (tx + 2, tx + tw - 3):                             # green hangings on the north wall
        m.put(*T.w(x, ty), Z, GREEN_TAPESTRY[0])
    for x in range(tx + 4, tx + tw - 4, 3):
        if abs(x - P.ALTAR[0]) > 2:
            m.put(*T.w(x, ty), Z, 2910)
    for y in (ty + 4, ty + 8):                                 # lamps on the west wall, a hanging on the east
        m.put(*T.w(tx, y), Z, 2908)
    # pews either side of the aisle, a red runner from the door to the altar
    for y in range(ty + 5, ty + th - 3, 2):                  # a bench is two tiles: pairs either side of the aisle
        for x in (tx + 2, tx + 4, tx + tw - 7, tx + tw - 5):
            put(x, y, BENCH)
    for y in range(ty + 2, ty + th - 1):
        if (P.ALTAR[0], y) != P.ALTAR and y > P.ALTAR[1] + 1:
            put(P.ALTAR[0], y, 2576)
    T.sign(tx + tw - 3, ty + th - 2, f"Highrest Temple, on the Crown. Floor {n}: {spec['name']}. Climbers who fall on "
                                     "this floor wake here.", Z)
    # the Floor Beacon on the forecourt
    for i, (bx, by) in enumerate(P.BEACONS):
        m.clear_items(*T.p(bx, by, Z))
        m.put(*T.w(bx, by), Z, FIRE_BOWL)
        m.points[f"beacon_{n}_{i + 1}"] = T.p(bx, by, Z)
    T.sign(P.BEACONS[1][0] + 1, P.BEACONS[1][1] + 2, f"The Floor {n} Beacon. Light a fire bowl with a Beacon Ember: "
                                                    "+5% experience and loot on this floor for an hour.", Z)
    T.sign(P.FORECOURT[0] + 8, P.FORECOURT[1] + P.FORECOURT[3] - 1,
           "The Crown, the highest rock in Highrest. The temple stands in its lap; the Floor Beacon burns before it.")
    # the forecourt's edge: benches looking over the town, pots of heather, a cairn of climbers' stones
    fx, fy, fw, fh = P.FORECOURT
    for (x, y) in ((fx + 1, fy + 4), (fx + fw - 4, fy + 4), (fx + 5, fy + 5), (fx + fw - 8, fy + 5)):
        put(x, y, BENCH)
    dx, dy = T.temple_door                                 # coal basins either side of the temple door
    for x in (dx - 2, dx + 2):
        put(x, dy + 1, COAL)
    for (x, y) in ((fx + 2, fy), (fx + fw - 3, fy), (fx + 1, fy + 2), (fx + fw - 2, fy + 2)):
        put(x, y, T.rng.choice(S.FLOWERS))
    put(fx + 3, fy + 4, TELESCOPE)


# ------------------------------------------------------------------------------------------------ interiors
def _row(T, x0, x1, y, kinds, z=Z, step=1):
    k = 0
    for x in range(x0, x1 + 1, step):
        if T.put(x, y, kinds[k % len(kinds)], z, force=True):
            k += 1


def _col(T, x, y0, y1, kinds, z=Z, step=1):
    k = 0
    for y in range(y0, y1 + 1, step):
        if T.put(x, y, kinds[k % len(kinds)], z, force=True):
            k += 1


def _keep_clear_inside(T, b):
    """Tiles inside a building that must stay open: next to its doors and stairs, its NPC's spot."""
    out = set()
    for g in [b["at"]] + list(b.get("gaps", [])):
        out |= {(g[0] + a, g[1] + c) for a in (-1, 0, 1) for c in (-2, -1, 0, 1, 2)}
    if b.get("stairs"):
        sx, sy = b["stairs"]
        out |= {(sx + a, sy + c) for a in (-1, 0, 1) for c in (-1, 0, 1)}
    if b.get("npc"):
        nx, ny = b["npc"][1]
        out |= {(nx + a, ny + c) for a in (-1, 0, 1) for c in (-1, 0, 1)}
    return out


def _interiors(T):
    B = {b["key"]: b for b in P.BUILDINGS}
    for key, fn in (("ropewalk", _ropewalk), ("inn", _inn), ("depot", _wool_hall), ("moot", _moot), ("watch", _watch), ("tally", _tally),
                    ("stable", _stable), ("forge", _forge), ("qm", _qm), ("merchant", _merchant),
                    ("outfitter", _outfitter), ("rune", _rune)):
        b = B[key]
        saved = set(T.keep)
        T.keep |= _keep_clear_inside(T, b)
        fn(T, b)
        T.keep = saved
        x0, y0, w, h = b["rect"]
        sx, sy = _door_step(b["at"], b["door"])
        T.sign(*_beside(T, sx, sy, b["door"]), b["name"].split(",")[0] if b["key"] != "forge" else
               "The Forge. Bank, smith and armourer.")


def _beside(T, sx, sy, side):
    """A free tile for a door's sign: on the step's row, two or three tiles to the side (never in front of the door)."""
    cands = [(sx - 2, sy), (sx + 2, sy), (sx - 3, sy), (sx + 3, sy)] if side in ("n", "s") else         [(sx, sy - 2), (sx, sy + 2), (sx, sy - 3), (sx, sy + 3)]
    for c in cands:
        if T.inside(*c) and c not in T.streets and c not in T.solid and T.free(*c):
            return c
    return cands[0]


def _inn(T, b):
    """The Tethered Ram: a bar along the east wall, kegs, a hearth with the soup kettle, tables; guest rooms upstairs."""
    m = T.m
    x0, y0, w, h = b["rect"]
    # the hearth in the north-west corner: fire, the soup kettle, a fur before it, the woodpile beside
    T.put(x0 + 1, y0 + 1, FIRE_PIT, force=True)
    T.put(x0 + 2, y0 + 1, KETTLE, force=True)
    T.put(x0 + 1, y0 + 3, FURS[0], force=True)
    T.put(x0 + 3, y0 + 1, 2742, force=True)
    # a round table by the fire
    T.put(x0 + 5, y0 + 2, TABLE, force=True)
    T.put(x0 + 4, y0 + 2, CHAIR_E, force=True); T.put(x0 + 6, y0 + 2, CHAIR_W, force=True)
    T.put(x0 + 5, y0 + 3, CHAIR_N, force=True)
    # the bar: a counter down the east side, kegs stacked behind it, the climbers' board by the stairs
    S.counter(m, *T.w(x0 + 9, y0 + 6), 5, Z, vertical=True)
    _col(T, x0 + 11, y0 + 6, y0 + 10, [BARRELS[0], BARRELS[1], BARRELS[0], BARRELS[0], BARRELS[1]])
    _col(T, x0 + 12, y0 + 7, y0 + 10, [BARRELS[0], CRATES[0], BARRELS[1], BASKET])
    T.put(x0 + 10, y0 + 10, 2873, force=True)
    # the long table down the middle of the common room, benches either side
    for x in range(x0 + 2, x0 + 7):
        T.put(x, y0 + 7, TABLE, force=True)
    for x in (x0 + 2, x0 + 4, x0 + 6):
        T.put(x, y0 + 6, CHAIR_S, force=True)
        T.put(x, y0 + 8, CHAIR_N, force=True)
    for (x, y, iid) in ((x0 + 3, y0 + 7, 2905), (x0 + 5, y0 + 7, 3582)):  # a plate, a ham
        m.put(*T.w(x, y), Z, iid)
    # a corner table by the door, a rug under it
    T.put(x0 + 1, y0 + 10, FURS[2], force=True)
    T.put(x0 + 4, y0 + 10, TABLE, force=True)
    T.put(x0 + 3, y0 + 10, CHAIR_E, force=True)
    T.put(x0 + 4, y0 + 9, CHAIR_S, force=True)
    # the walls: lamps, a green hanging, pictures, a trophy stand by the bar
    for x, iid in ((x0 + 4, 2910), (x0 + 7, GREEN_TAPESTRY[0]), (x0 + 9, 2910), (x0 + 11, 2642)):
        m.put(*T.w(x, y0), Z, iid)
    for y, iid in ((y0 + 5, 2908), (y0 + 8, 2601)):
        m.put(*T.w(x0, y), Z, iid)
    T.put(x0 + 8, y0 + 1, TROPHY, force=True)
    # upstairs: three guest rooms off a landing
    z = UP
    m.autowall([T.w(x, y0 + 6) for x in range(x0 + 1, x0 + w - 4) if x != x0 + 4], z, b["style"])
    m.autowall([T.w(x0 + 6, y) for y in range(y0 + 1, y0 + 6)], z, b["style"])
    m.autowall([T.w(x0 + 6, y) for y in range(y0 + 7, y0 + h - 1) if y != y0 + 9], z, b["style"])
    for (bx, by) in ((x0 + 1, y0 + 1), (x0 + 3, y0 + 1), (x0 + 8, y0 + 1), (x0 + 1, y0 + 8), (x0 + 3, y0 + 8)):
        T.put(bx, by, BED, z, force=True)
    for (cx, cy, iid) in ((x0 + 5, y0 + 1, CHEST), (x0 + 10, y0 + 1, CHEST), (x0 + 5, y0 + 10, CHEST),
                          (x0 + 9, y0 + 4, TABLE), (x0 + 10, y0 + 4, CHAIR_W), (x0 + 2, y0 + 4, HP.DRESSER),
                          (x0 + 2, y0 + 11, HP.DRESSER)):
        T.put(cx, cy, iid, z, force=True)
    T.sign(x0 + w - 3, y0 + h - 2, "The Tethered Ram. Food and drink below, beds above. The climbers' board is by the "
                                   "door: who went up, who came down.")


def _wool_hall(T, b):
    """The Old Wool Hall, now the depot: the lockers stand in booths where the fleeces were weighed; the old wool loft
    upstairs still holds bales, spools and the great loom."""
    m = T.m
    x0, y0, w, h = b["rect"]
    town = T.ctx["town_id"]
    m.depot_booths(*T.w(x0 + 2, y0 + 1), 7, Z, town, face="s")
    for k in range(2, 2 * 7 + 1, 2):                        # keep the booths' standing tiles open
        T.keep.add((x0 + 1 + k, y0 + 2))
    T.put(x0 + w - 2, y0 + 1, 3501, force=True)             # the mailbox
    # fleeces stacked two deep along the west wall
    for y in range(y0 + 5, y0 + h - 1):
        T.put(x0 + 1, y, BALE_WHITE if y % 3 else BALE_YELLOW, force=True)
        if y % 2:
            T.put(x0 + 2, y, BALE_WHITE, force=True)
    # two sorting tables with fleece on them, a basket at each end
    for ty in (y0 + 6, y0 + 8):
        for x in range(x0 + 5, x0 + 8):
            T.put(x, ty, TABLE, force=True)
            m.put(*T.w(x, ty), Z, 10319)
        T.put(x0 + 4, ty, BASKET, force=True)
        T.put(x0 + 8, ty, SPOOL, force=True)
    # the weighing beam: a big table with weights (lumps of iron) and a bucket, a sign naming it
    T.put(x0 + 11, y0 + 6, SF.BIG_TABLE, force=True)
    m.put(*T.w(x0 + 11, y0 + 6), Z, ORE)
    m.put(*T.w(x0 + 12, y0 + 6), Z, ORE)
    T.put(x0 + 11, y0 + 8, 2873, force=True)
    T.sign(x0 + 10, y0 + 5, "The weighing beam. Every fleece that went down the winch was weighed here and written in "
                            "the clerk's book.")
    # sacks and baskets along the south wall, either side of the door
    _row(T, x0 + 3, x0 + 7, y0 + h - 2, [BACK_BASKET, BALE_YELLOW, BASKET, 12671, BALE_WHITE])
    _row(T, x0 + 11, x0 + 13, y0 + h - 2, [12671, BASKET, BALE_WHITE])
    # the clerk's corner: a desk with the wool book and a candle, a chair, shelves and the strongbox
    T.put(x0 + 14, y0 + 5, TABLE, force=True)
    m.put(*T.w(x0 + 14, y0 + 5), Z, 2816)
    T.put(x0 + 15, y0 + 5, TABLE, force=True)
    m.put(*T.w(x0 + 15, y0 + 5), Z, 2932)
    T.put(x0 + 14, y0 + 6, CHAIR_N, force=True)
    _col(T, x0 + w - 2, y0 + 4, y0 + 6, [BOOKCASE_W, CHEST, BOOKCASE_W])
    T.put(x0 + 13, y0 + 9, FURS[1], force=True)               # an old fleece rug before the clerk's desk
    for x in range(x0 + 3, x0 + w - 2, 4):
        m.put(*T.w(x, y0), Z, 2910)
    T.sign(x0 + 9, y0 + h - 2, "The Old Wool Hall. Fleeces were weighed here before the climbers came; now your depot "
                               "lockers stand in the booths (shared by every depot in the tower).")
    # the loft
    z = UP
    sx, sy = b["stairs"]
    for y in (y0 + 4, y0 + 5, y0 + 8, y0 + 9):            # two blocks of bales stacked in the middle, aisles round them
        for x in range(x0 + 3, x0 + w - 5):
            if (x - x0) % 6 not in (0, 5) and abs(x - sx) > 1:
                T.put(x, y, BALE_WHITE if (x + y) % 4 else BALE_YELLOW, z)
    _col(T, x0 + 1, y0 + 3, y0 + h - 4, [BASKET, BALE_YELLOW, SPOOL, BALE_WHITE], z)
    T.put(x0 + 4, y0 + 2, LOOM_A, z, force=True)
    T.put(x0 + 8, y0 + 2, YARN_WINCH, z, force=True)
    T.put(x0 + 12, y0 + 2, LOOM_B, z, force=True)
    T.put(x0 + 2, y0 + h - 2, BED, z, force=True)
    T.sign(x0 + w - 4, y0 + h - 3, "The wool loft. The last of Highrest's fleeces wait here for a buyer who never comes "
                                   "up the winch.", z)


def _moot(T, b):
    x0, y0, w, h = b["rect"]
    for x in range(x0 + 3, x0 + w - 3):
        T.put(x, y0 + 2, TABLE, force=True)
        if x % 2:
            T.put(x, y0 + 1, CHAIR_S, force=True)
            T.put(x, y0 + 3, CHAIR_N, force=True)
    T.put(x0 + 1, y0 + 1, BOOKCASE_N, force=True)
    T.put(x0 + w - 2, y0 + 1, BOOKCASE_N, force=True)
    T.m.put(*T.w(x0 + 4, y0), Z, SF.BANNER)
    T.m.put(*T.w(x0 + w - 5, y0), Z, SF.BANNER)
    T.put(x0 + 1, y0 + 4, T.rng.choice(STRAW), force=True)


def _watch(T, b):
    x0, y0, w, h = b["rect"]
    T.put(x0 + 1, y0 + 1, WEAPON_RACK2, force=True)
    T.put(x0 + 1, y0 + 4, ARMOUR_RACK, force=True)
    T.put(x0 + 4, y0 + 1, BARRELS[0], force=True)
    z = UP
    T.put(x0 + 1, y0 + 1, BED, z, force=True)
    T.put(x0 + 3, y0 + 1, CHEST, z, force=True)
    T.put(x0 + 5, y0 + 1, TELESCOPE, z, force=True)
    T.put(x0 + 5, y0 + 4, TABLE, z, force=True)
    T.put(x0 + 4, y0 + 4, CHAIR_E, z, force=True)
    T.sign(x0 + 3, y0 + 4, "The watch room. From here the Gate Watch sees the Pass road to the cliff.", z)


def _tally(T, b):
    x0, y0, w, h = b["rect"]
    T.m.put(*T.w(x0 + 3, y0), Z, SF.BANNER)
    _row(T, x0 + 6, x0 + w - 2, y0 + 1, [TROPHY, WEAPON_RACK, TROPHY])
    _col(T, x0 + w - 2, y0 + 3, y0 + h - 2, [BOOKCASE_W, CHEST, BOOKCASE_W])
    T.put(x0 + 3, y0 + 3, TABLE, force=True)
    T.put(x0 + 3, y0 + 4, TABLE, force=True)
    T.m.put(*T.w(x0 + 3, y0 + 3), Z, 2816)
    T.put(x0 + 2, y0 + 3, CHAIR_E, force=True)
    T.put(x0 + 2, y0 + h - 2, T.rng.choice(SF.CRATES), force=True)
    T.put(x0 + 1, y0 + 1, WEAPON_RACK2, force=True)
    T.put(x0 + 4, y0 + h - 2, BENCH, force=True)              # hunters wait their turn to be paid
    T.put(x0 + 6, y0 + h - 2, BENCH, force=True)
    T.put(x0 + 2, y0 + 6, FURS[2], force=True)
    T.put(x0 + 7, y0 + 7, SF.BIG_TABLE, force=True)           # the map of the Highlands' grounds
    m = T.m
    m.put(*T.w(x0 + 7, y0 + 7), Z, 2816)
    m.put(*T.w(x0 + 5, y0), Z, 2910)
    m.put(*T.w(x0, y0 + 3), Z, 2908)
    T.sign(x0 + 4, y0 + h - 3, "The Tally House. Every beast brought down on the Highlands is counted here. Taskmaster "
                               "Doral pays for the count.")


def _stable(T, b):
    """Stalls with straw and troughs; shut until mounts come (HL10)."""
    x0, y0, w, h = b["rect"]
    m = T.m
    for sx in (x0 + 3, x0 + 6):                              # stall boards
        for y in range(y0 + 1, y0 + 4):
            T.put(sx, y, FENCE_V, force=True)
    for x in range(x0 + 1, x0 + w - 1):
        if (x - x0) % 3 != 0:
            T.put(x, y0 + 1, TROUGH if (x - x0) % 3 == 1 else T.rng.choice(STRAW), force=True)
    for x in range(x0 + 1, x0 + w - 1, 2):
        T.put(x, y0 + 3, T.rng.choice(STRAW), force=True)
    T.put(x0 + 1, y0 + h - 2, BARRELS[0], force=True)
    T.put(x0 + w - 2, y0 + h - 2, T.rng.choice(SF.CRATES), force=True)
    # the south half (floor-2 audit, 2026-12-21: it was bare floor): an aisle along the stalls and a clear way to the
    # door; the tack wall west (harness racks, a saddle bench), hay and the feed bin east, water by the door
    door_x = x0 + w // 2
    for y in range(y0 + 5, y0 + h - 1):
        T.put(x0 + 1, y, (ARMOUR_RACK, WEAPON_RACK, ARMOUR_RACK)[(y - y0) % 3], force=True)
    T.put(x0 + 2, y0 + 6, SF.TABLE, force=True)
    for (x, y) in ((x0 + 2, y0 + h - 2), (x0 + w - 3, y0 + 5), (x0 + w - 2, y0 + 5), (x0 + w - 3, y0 + 6)):
        if abs(x - door_x) > 1:
            T.put(x, y, T.rng.choice(STRAW), force=True)
    T.put(x0 + w - 2, y0 + 6, T.rng.choice(STRAW), force=True)     # (the hay item reads as a yellow slab)
    for spot in ((x0 + w - 4, y0 + h - 2), (x0 + w - 4, y0 + h - 3), (x0 + w - 5, y0 + 5)):   # the trough is two tiles
        if T.put(*spot, TROUGH, force=True):
            break
    for spot in ((door_x + 1, y0 + h - 3), (x0 + w - 3, y0 + 7), (door_x - 1, y0 + 5)):
        if T.put(*spot, BUCKET, force=True):
            break
    T.put(door_x - 2, y0 + h - 2, SHOVEL, force=True)
    # the yard: fenced, the gate shut, hay and a trough
    yx0, yy0, yx1, yy1 = x0, y0 + h, x0 + w - 1, y0 + h + 7
    _paint_yard(T, yx0 + 1, yy0, yx1, yy1 - 1, 81, 0.3)
    gate = (x0 + w // 2 - 1, yy1)
    for x in range(yx0, yx1 + 1):
        if (x, yy1) != gate:
            T.put(x, yy1, FENCE_H, force=True)
    T.put(*gate, FENCE_GATE, force=True)
    for y in range(yy0, yy1):
        T.put(yx0, y, FENCE_V, force=True)
    for (x, y) in ((yx0 + 2, yy0 + 2), (yx0 + 6, yy0 + 3), (yx0 + 3, yy0 + 5)):
        T.put(x, y, T.rng.choice(STRAW), force=True)
    T.put(yx0 + 7, yy0 + 5, TROUGH, force=True)
    T.put(yx0 + 1, yy0 + 5, BUCKET, force=True)
    # the muck heap in the yard's far corner (trodden mud, straw, a shovel) and the hay cart by the stable wall
    for (x, y) in ((yx1 - 2, yy1 - 2), (yx1 - 1, yy1 - 2), (yx1 - 2, yy1 - 1), (yx1 - 1, yy1 - 1)):
        q = T.p(x, y)
        if q in m.ground and not m.items.get(q):
            m.ground[q] = 17238
    T.put(yx1 - 2, yy1 - 2, T.rng.choice(STRAW), force=True)
    T.put(yx1 - 1, yy1 - 1, T.rng.choice(STRAW), force=True)
    T.put(yx1 - 1, yy1 - 2, PICK, force=True)
    T.put(yx0 + 2, yy0, CART, force=True)
    T.sign(gate[0] - 1, yy1 + 1, "Highrest Stable. Shut for now: the stalls stand empty.")
    T.keep |= {(gate[0], yy1 + 1)}


def _forge(T, b):
    """Bank (west room), smithy (middle, the forge fire and anvil) and armoury (east), under one roof."""
    x0, y0, w, h = b["rect"]
    a, c = b["inner"]
    # the bank: a counter across the room, the strongboxes behind it
    for x in range(x0 + 1, a):
        if x != x0 + 3:
            T.put(x, y0 + 5, 2321 if x != x0 + 1 else 2321, force=True)
    _row(T, x0 + 1, a - 1, y0 + h - 2, [CHEST, BOOKCASE_N, CHEST])
    T.m.put(*T.w(x0 + 2, y0), Z, 2910)
    # the smithy
    T.put(a + 2, y0 + h - 3, FORGE_FIRE, force=True)
    T.put(a + 4, y0 + h - 3, BELLOWS, force=True)
    T.put(a + 3, y0 + 6, ANVIL, force=True)
    T.put(a + 5, y0 + 6, TROUGH, force=True)
    T.put(a + 1, y0 + 2, COAL, force=True)
    _col(T, c - 1, y0 + 2, y0 + 4, [ORE, ORE, BARRELS[0]])
    T.put(c - 1, y0 + h - 2, PICK, force=True)
    # the armoury
    _row(T, a + 8, x0 + w - 2, y0 + h - 2, [ARMOUR_RACK, WEAPON_RACK, ARMOUR_RACK])
    _col(T, x0 + w - 2, y0 + 2, y0 + 6, [WEAPON_RACK2, ARMOUR_RACK])
    T.put(c + 2, y0 + 5, TABLE, force=True)
    T.put(c + 3, y0 + 5, TABLE, force=True)


def _ropewalk(T, b):
    """The rope-makers' long shed on Rimside: a rope laid out along the floor, spools and the twisting winch at one
    end, coils and ladders ready for the climbers at the other."""
    x0, y0, w, h = b["rect"]
    mid = y0 + h // 2
    for x in range(x0 + 4, x0 + w - 4):
        T.put(x, mid, ROPES[(x - x0) % 3], force=True)
    T.put(x0 + 2, mid, YARN_WINCH, force=True)
    T.put(x0 + w - 3, mid, LOOM_A, force=True)
    # FB5: the sales corner at the west end: the ropemaker works the twisting winch behind a counter across the shed
    S.counter(T.m, *T.w(x0 + 3, y0 + 1), h - 2, Z, vertical=True)
    T.put(x0 + 1, y0 + h - 2, SPOOL, force=True)
    T.put(x0 + 1, y0 + 1, BALE_WHITE, force=True)
    _row(T, x0 + w - 8, x0 + w - 2, y0 + h - 2, [HEMP_ROPE, ROPE_LADDER, HEMP_ROPE, BASKET], step=2)
    for x in range(x0 + 4, x0 + w - 3, 3):                  # coils and spools along both walls, clear of the doors
        if all(abs(x - (d[0])) > 1 for d in [b["at"]] + b.get("gaps", [])):
            T.put(x, y0 + 1, (HEMP_ROPE, SPOOL, BARRELS[0], 3003)[(x // 3) % 4], force=True)
        T.put(x + 1, y0 + h - 2, (CRATES[0], HEMP_ROPE, BASKET, BALE_WHITE)[(x // 3) % 4], force=True)
    for x in range(x0 + 3, x0 + w - 3, 5):
        T.m.put(*T.w(x, y0), Z, 2910)
    T.sign(x0 + 10, y0 + h - 2, "The Ropewalk. A climber's rope is laid here, forty paces of it at a time. Ask anyone "
                                "in Highrest: buy the rope before the boots.")


def _qm(T, b):
    x0, y0, w, h = b["rect"]
    S.counter(T.m, *T.w(x0 + 2, y0 + h - 3), w - 4, Z)
    _row(T, x0 + 1, x0 + w - 2, y0 + h - 2, [BARRELS[0], CRATES[0], BACK_BASKET, CRATES[1], HEMP_ROPE, BARRELS[1]])
    _col(T, x0 + 1, y0 + 2, y0 + 3, [CRATES[0], BARRELS[0]])
    _col(T, x0 + w - 2, y0 + 2, y0 + 3, [ROPE_LADDER, CRATES[2]])


def _merchant(T, b):
    x0, y0, w, h = b["rect"]
    S.counter(T.m, *T.w(x0 + 2, y0 + h - 3), w - 4, Z)
    _row(T, x0 + 1, x0 + w - 2, y0 + h - 2, [CHEST, CRATES[0], HIDE_RACKS[0], CRATES[1], BALE_YELLOW])
    _col(T, x0 + 1, y0 + 2, y0 + 4, [BOOKCASE_W, CRATES[2]])
    _col(T, x0 + w - 2, y0 + 2, y0 + 4, [BALE_WHITE, BARRELS[1]])


def _outfitter(T, b):
    x0, y0, w, h = b["rect"]
    S.counter(T.m, *T.w(x0 + 4, y0 + 2), 4, Z, vertical=True)
    _col(T, x0 + w - 2, y0 + 1, y0 + h - 4, [FURS[1], BALE_WHITE, FURS[2]])
    _row(T, x0 + 1, x0 + 3, y0 + h - 2, [BALE_YELLOW, SPOOL, BALE_WHITE])
    z = UP                                                  # the tailor's loft
    T.put(x0 + 2, y0 + 2, LOOM_A, z, force=True)
    T.put(x0 + 5, y0 + 2, YARN_WINCH, z, force=True)
    _row(T, x0 + 1, x0 + 4, y0 + h - 2, [BALE_WHITE, SPOOL, BALE_YELLOW, BASKET], z)
    T.put(x0 + 3, y0 + 4, TABLE, z, force=True)
    T.put(x0 + 3, y0 + 5, CHAIR_N, z, force=True)
    T.sign(x0 + 1, y0 + 4, "The tailor's loft. Hides from the Downs become climbers' coats here.", z)


def _rune(T, b):
    x0, y0, w, h = b["rect"]
    _row(T, x0 + 1, x0 + w - 3, y0 + 1, [BOOKCASE_N, BOOKCASE_N, 2932])
    _row(T, x0 + 1, x0 + w - 3, y0 + h - 2, [BOOKCASE_N, CHEST, BOOKCASE_N])
    S.counter(T.m, *T.w(x0 + 2, y0 + 3), 3, Z)
    T.put(x0 + 1, y0 + 4, COAL, force=True)


# ------------------------------------------------------------------------------------------------ outside
def _outside(T):
    _gates(T)
    _square_dress(T)
    _wool_yard(T)
    _pens(T)
    _drying_green(T)
    _forge_yard(T)
    _winch(T)
    _fallens_rest(T)
    _lookouts(T)
    _yards(T)
    _scree(T)
    _door_fronts(T)
    _verges(T)


def _gates(T):
    for name, gs, inward, text in (
            ("north", P.GATES["north"], (0, 1), "Highrest, North Gate. The Pass road climbs from here to the Horn "
                                                "Brute's arena and the labyrinth."),
            ("west", P.GATES["west"], (1, 0), "Highrest, West Gate. The Downs road: the Grazing Downs, the barn and "
                                              "the herders' country. Up the Switchback to the Tethered Ram."),
            ("east", P.GATES["east"], (-1, 0), "Highrest, East Gate. The Flats road: Strider Flats and Blighthive "
                                               "Gully.")):
        xs, ys = [g[0] for g in gs], [g[1] for g in gs]
        if inward[1]:
            spot = (min(xs) - 2, ys[0] + 2)
        else:
            spot = (xs[0] + 2 * inward[0], min(ys) - 2)
        if T.free(*spot) and spot not in T.streets:
            T.sign(*spot, text)
    nx, ny = P.SCOUT
    T.m.npcs.append(("Scout of Highrest", T.p(nx, ny)))
    T.keep |= {(nx + a, ny + b) for a in (-1, 0, 1) for b in (-1, 0, 1)}


def _square_dress(T):
    m = T.m
    wx, wy = P.WELL
    for y in range(wy - 1, wy + 2):                       # the well stands on one ground (its two pieces need it)
        for x in range(wx - 1, wx + 3):
            if (x, y) in T.square:
                m.ground[T.p(x, y)] = SLAB2
    m.clear_items(*T.p(wx, wy)); m.clear_items(*T.p(wx + 1, wy))
    m.put(*T.w(wx, wy), Z, WELL)
    T.put(wx - 1, wy + 1, BUCKET, force=True)
    ax, ay = P.CAIRN
    T.put(ax, ay, CAIRN, force=True)
    T.sign(ax, ay - 1, "The Climbers' Cairn. Every climber who reached Highrest carried one stone up from Floor 1. "
                       "Some carried two, for those who did not make it.")
    T.keep |= {(ax, ay - 2)}
    # stalls round the edge: wool, hides, ropes; benches facing the cairn; a cart
    stalls = [((40, 26), [BALE_WHITE, BALE_YELLOW, BALE_WHITE]), ((41, 34), [HIDE_RACKS[0], HIDE_RACKS[2]]),
              ((58, 33), [HEMP_ROPE, CRATES[0], BACK_BASKET]), ((56, 36), [BALE_WHITE, SPOOL, BASKET])]
    for (sx, sy), kinds in stalls:
        for i, iid in enumerate(kinds):
            if (sx + i, sy) in T.square:
                T.put(sx + i, sy, iid, force=True)
    for (x, y) in ((44, 31), (48, 26), (52, 32)):
        T.put(x, y, BENCH, force=True)
    T.put(60, 27, CART, force=True)
    T.put(38, 31, LARCH[0], force=True)
    for (x, y) in ((37, 30), (39, 32), (39, 30)):
        T.put(x, y, T.rng.choice(S.FLOWERS), force=True)
    T.sign(54, 23, "Shearing Square. Herders sell their wool and hides here when the herds come in. The notices: "
                   "HIRING climbers for the labyrinth road, ask at the Tally House.")


def _paint_yard(T, x0, y0, x1, y1, seed, thr, scale=2.0, round_=False):
    """Trodden earth in a yard (inclusive box), painted before anything stands in it, never on a street or a wall.
    round_: worn into a rough oval with a ragged edge instead of filling the box."""
    cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 + 0.5, (y1 - y0) / 2 + 0.5
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            p = T.p(x, y)
            if (x, y) in T.streets or (x, y) in T.solid or (x, y) in T.rock or p not in T.m.ground:
                continue
            if T.m.ground[p] == MOUNTAIN:
                continue
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 if round_ else 0.0
            if d + 0.45 * _noise(x, y, seed + 1, 2.0) < 0.95 and _noise(x, y, seed, scale) > thr:
                T.m.ground[p] = 103
            elif T.m.ground[p] in ROCKSOIL:                   # no grey rock showing through a yard
                T.m.ground[p] = T.rng.choice(GRASS_T)


def _wool_yard(T):
    """Between the wool hall and Gate Street: carts, bales waiting to go down the winch, a hide rack."""
    _paint_yard(T, 36, 9, 41, 20, 91, 0.3, round_=True)
    for (x, y, iid) in ((37, 11, CART), (38, 14, BALE_WHITE), (39, 14, BALE_WHITE), (38, 15, BALE_YELLOW),
                        (37, 18, HIDE_RACKS[1]), (40, 18, HIDE_RACKS[3]), (40, 10, BARRELS[0]), (37, 16, BASKET)):
        T.put(x, y, iid)


def _pens(T):
    """The sheep pens between the Switchback's shoulder and the market: fenced folds, hay, troughs, a shearing bench."""
    x0, y0, x1, y1 = 25, 26, 34, 36
    _paint_yard(T, x0, y0, x1, y1, 93, 0.3)
    for x in range(x0, x1 + 1):
        for y in (y0, y1):
            if (x, y) not in T.streets:
                T.put(x, y, FENCE_H)
    for y in range(y0 + 1, y1):
        for x in (x0, x1):
            if (x, y) not in T.streets and y != y0 + 5:
                T.put(x, y, FENCE_V)
    for x in range(x0 + 1, x1):                           # two folds
        if x != x0 + 4:
            T.put(x, y0 + 5, FENCE_H)
    T.put(x1, y0 + 5, FENCE_GATE)
    for (x, y, iid) in ((x0 + 2, y0 + 2, TROUGH), (x0 + 6, y0 + 2, STRAW[0]), (x0 + 3, y0 + 3, STRAW[2]),
                        (x0 + 7, y0 + 8, TROUGH), (x0 + 2, y0 + 8, STRAW[4]), (x0 + 5, y0 + 7, BENCH),
                        (x0 + 6, y0 + 9, BALE_WHITE), (x0 + 3, y0 + 9, BUCKET)):
        T.put(x, y, iid)
    T.sign(x1 + 1, y0 + 2, "The Folds. When the herds come up from the Downs they are penned and shorn here, two "
                           "seasons a year.")


def _drying_green(T):
    """Inside the north wall, west of the Moot House: hides and fleeces drying on racks, a fire with a kettle."""
    for (x, y, iid) in ((3, 2, HIDE_RACKS[0]), (5, 2, HIDE_RACKS[2]), (7, 2, HIDE_RACKS[0]), (9, 2, HIDE_RACKS[2]),
                        (11, 2, HIDE_RACKS[1]), (13, 3, HIDE_RACKS[3]), (4, 5, FIRE_PIT), (5, 5, KETTLE),
                        (8, 5, BALE_WHITE), (9, 5, BALE_YELLOW), (14, 6, BACK_BASKET), (2, 4, STRAW[1])):
        T.put(x, y, iid)
    T.sign(12, 5, "The drying green. Hides from the Downs are stretched here; mind the kettle.")


def _forge_yard(T):
    _paint_yard(T, 67, 46, 87, 55, 97, 0.3, 2.5, round_=True)
    for (x, y, iid) in ((69, 48, ORE_WAGON), (72, 47, ORE), (73, 48, ORE), (76, 47, COAL), (79, 48, TROUGH),
                        (82, 47, 2742), (83, 47, 2742), (84, 48, 2743), (71, 51, CART), (78, 51, BARRELS[0]),
                        (80, 52, CRATES[0]), (81, 52, CRATES[1]), (86, 47, WEAPON_RACK2)):
        T.put(x, y, iid)
    T.sign(75, 50, "The forge yard. Ore comes up the winch from the Downs' old diggings; blades go out by the gates.")


def _winch(T):
    """The goods winch at the cliff edge: a plank platform, the crane with its net, the winding drum, ropes, crates
    waiting to go up or down. Scenery (nobody rides it)."""
    wx, wy, ww, wh = P.WINCH
    m = T.m
    ex = wx + ww // 2
    # railings along the platform's three cliff sides
    for x in range(wx, wx + ww):
        T.put(x, wy + wh - 1, FENCE_H, force=True)
    for y in range(wy + 1, wy + wh - 1):
        T.put(wx, y, FENCE_V, force=True)
        T.put(wx + ww - 1, y, FENCE_V, force=True)
    m.clear_items(*T.p(ex, wy + wh - 1))
    T.put(ex, wy + wh - 2, CRANE, force=True)
    T.put(ex - 2, wy + wh - 3, WINCH_DRUM, force=True)
    T.put(ex + 1, wy + wh - 3, NETS[0], force=True)
    T.put(wx + 1, wy + 1, BALE_WHITE, force=True)
    T.put(wx + 1, wy + 2, CRATES[0], force=True)
    T.put(wx + ww - 2, wy + 1, BARRELS[0], force=True)
    T.put(wx + ww - 2, wy + 2, HEMP_ROPE, force=True)
    T.sign(wx + ww - 2, wy - 1, "The goods winch. Wool, hides and ore go down to the Downs on the rope, salt and iron "
                                "come up. Climbers are not cargo; the winch master has said so twice.")
    m.points["f2_winch"] = T.p(ex, wy + 1)
    T.keep.add((wx + ww - 2, wy - 2))


def _fallens_rest(T):
    """A small walled garden of grave slabs between Rimside and the crags: the climbers the Highlands kept."""
    gx, gy = 38, 62
    for k, (x, y) in enumerate(((gx + 1, gy + 1), (gx + 3, gy + 1), (gx + 5, gy + 1), (gx + 2, gy + 3), (gx + 4, gy + 3))):
        if T.put(x, y, 1980 + k % 3):
            T.put(x, y + 1, 3661)
    T.put(gx, gy + 3, BENCH)
    T.sign(gx + 6, gy + 3, "The Fallen's Rest. The climbers the Highlands kept. The herders leave a flower here when a "
                           "herd comes home whole.")


def _lookouts(T):
    for name, (x, y) in P.LOOKOUTS.items():
        placed = False
        for a, b in ((0, 0), (1, 0), (0, 1), (-1, 0), (0, -1), (1, 1), (-1, 1)):
            if T.put(x + a, y + b, TELESCOPE):
                placed = True
                T.sign(*_free_near(T, x + a, y + b), f"The {name}. On a clear day the Spire's next floor shows "
                                                       "through the cloud above the Pass.")
                break
        if placed:
            for a, b in ((1, 1), (-1, 1), (1, -1), (2, 0)):
                if T.put(x + a, y + b, BENCH):
                    break


def _free_near(T, x, y):
    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
        c = (x + a, y + b)
        if T.inside(*c) and T.free(*c) and c not in T.streets and c not in T.keep:
            return c
    return (x + 1, y)


def _yards(T):
    """Each house's outside thing, on its own ground and never on a street or step."""
    for H in P.HOUSES:
        x0, y0, w, h = H["A"]
        kind = H["yard"]
        rng = T.rng
        if kind == "drying":                               # a hide rack and a bench by the door
            T.put(x0 + 1, y0 + h, HIDE_RACKS[2]); T.put(x0 + w - 2, y0 + h, BENCH)
        elif kind == "woodpile":
            for y in range(y0 + 2, y0 + h - 1):
                T.put(x0 + w, y, rng.choice([2742, 2264, 2290]))
            T.put(x0 + w + 1, y0 + h - 1, 2743)
        elif kind == "hens":
            hx, hy = x0 + w + 1, y0
            for x in range(hx, hx + 3):
                T.put(x, hy - 1, FENCE_H)
            T.put(hx, hy, SF.NEST[0]); T.put(hx + 1, hy, SF.NEST[1]); T.put(hx + 1, hy + 1, rng.choice(STRAW))
            T.put(hx, hy + 2, TROUGH)
        elif kind == "vegbed":                             # melons in rows behind the house
            for x in range(x0 + 1, x0 + w - 1):
                for y in range(y0 + h, y0 + h + 3):
                    if T.free(x, y) and (x, y) not in T.streets and (x, y) not in T.keep:
                        T.m.ground[T.p(x, y)] = 103 if x % 2 == 0 else rng.choice(GRASS_T)
                        if x % 2 == 0 and y % 2 == 1:
                            T.put(x, y, 3593)
            T.put(x0 + w, y0 + h + 1, 3452)
        elif kind == "ropes":                              # a climber's house: ropes and a rope ladder drying
            T.put(x0 - 1, y0 + 1, HEMP_ROPE); T.put(x0 - 1, y0 + 3, ROPE_LADDER); T.put(x0 - 1, y0 + 5, PICK)
        elif kind == "trough":
            T.put(x0 + w, y0 + 1, TROUGH); T.put(x0 + w, y0 + 3, BUCKET)


def _scree(T):
    """Below the crags: ledges of rock soil and gravel, loose stones, a boulder where it can never close a way, a few
    hardy firs. Rimside is the path along the south ledge."""
    m = T.m
    rock = T.rock
    near_rock = {}
    for (x, y) in rock:
        for a in range(-4, 5):
            for b in range(-4, 5):
                q = (x + a, y + b)
                d = max(abs(a), abs(b))
                if d and (q not in near_rock or near_rock[q] > d):
                    near_rock[q] = d
    busy = set()
    for (x, y) in T.streets | T.solid | T.keep | T.platform:
        busy |= {(x + a, y + b) for a in (-1, 0, 1) for b in (-1, 0, 1)}
    cells = sorted(q for q, d in near_rock.items() if T.inside(*q) and q not in rock and q not in T.knoll
                   and q not in T.solid and q not in T.streets and q not in T.platform and q[1] >= 34
                   and T.p(*q) in m.ground and m.ground[T.p(*q)] != MOUNTAIN)
    track = set()                                         # Rimside itself is the path along the ledge
    for q in cells:
        if q in track:
            continue
        d = near_rock[q]
        v = _noise(q[0], q[1], 131, 2.5)
        if d <= 2:                                            # the ledge under the crag: rock soil and gravel
            m.ground[T.p(*q)] = T.rng.choice(ROCKSOIL + [4584]) if v > 0.58 else T.rng.choice(GRASS_T)
        elif d == 3 and v > 0.75:
            m.ground[T.p(*q)] = T.rng.choice(ROCKSOIL)
        if not T.free(*q) or q in busy or any((q[0] + a, q[1] + b) in track for a in (-1, 0, 1) for b in (-1, 0, 1)):
            continue
        r = T.rng.random()
        if d <= 2 and r < 0.28:
            T.put(*q, T.rng.choice(S.STONES + [3737]))
        elif d <= 3 and r < 0.33 and all(T.free(q[0] + a, q[1] + b) and (q[0] + a, q[1] + b) not in busy
                                          for a in (-1, 0, 1, 2) for b in (-1, 0, 1, 2)):
            T.put(*q, T.rng.choice(S.BOULDERS))
        elif d <= 4 and r < 0.37 and all(T.free(q[0] + a, q[1] + b) for a in (-1, 0, 1) for b in (-1, 0, 1)):
            T.put(*q, T.rng.choice(LARCH))


def _door_fronts(T):
    """Nothing stands within two tiles in front of a door (three wide): a sign goes beside, never in front."""
    walls = SF._wall_pieces() | MV._doors()
    T.fronts = set()
    for (x, y, side) in T.doors:
        dx, dy = {"s": (0, 1), "n": (0, -1), "e": (1, 0), "w": (-1, 0)}[side]
        for k in (1, 2):
            for d in (-1, 0, 1):
                q = (x + dx * k + dy * d, y + dy * k + dx * d)
                T.fronts.add(q)
                p = T.p(*q)
                its = T.m.items.get(p)
                if its and not any(i in walls or i in (FENCE_H, FENCE_V, FENCE_GATE) for i, _a in its):
                    T.m.clear_items(*p)


def _verges(T):
    """What is still bare between the buildings and streets: tufts, stones and heather (walkable), the odd larch
    where it stands clear of every street, door and wall."""
    m = T.m
    near = set()
    for (x, y) in T.streets | T.solid | T.keep:
        near |= {(x + a, y + b) for a in (-2, -1, 0, 1, 2) for b in (-2, -1, 0, 1, 2)}
    near |= T.fronts
    walk = S.FLOWERS + S.STONES + [3737]
    for y in range(P.H):
        for x in range(P.W):
            if (x, y) in T.streets or (x, y) in T.solid or (x, y) in T.keep or (x, y) in T.knoll or (x, y) in T.rock \
                    or (x, y) in T.fronts:
                continue
            if not T.free(x, y):
                continue
            v = _noise(x * 1.7, y * 1.7, 101, 3.0)
            if (x, y) not in near and v > 0.72 and T.rng.random() < 0.25:
                T.put(x, y, T.rng.choice(LARCH))
            elif v > 0.5 and T.rng.random() < 0.18:
                T.put(x, y, T.rng.choice(walk))
            elif T.rng.random() < 0.03:
                T.put(x, y, T.rng.choice(walk))


def _lights(T):
    """Every street bright (a light within 3 tiles), the forecourt too (lighting.light_paths)."""
    m = T.m
    banned = {T.w(x, y) for (x, y) in T.solid | T.rock | T.knoll | T.platform | T.fronts}
    doors = LI._door_ids()
    T.lamps = LI.light_paths(m, {T.w(x, y) for (x, y) in T.streets}, Z, LI.REACH_TOWN, banned=banned, doors=doors)
