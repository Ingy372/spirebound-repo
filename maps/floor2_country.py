"""Floor 2's land: the Highrest Highlands (roadmap HL1; the design is section 4 of
docs/superpowers/specs/2026-12-07-floor2-plan.md, the findings it answers are docs/reviews/floor2-state-2026-12-07.md).

A high plateau in three steps rising from south to north, shown the way Floor 1's rock grounds show height: cliff
walls of raised rock (mountain ground with a top one level up, its rim and rock faces drawn by Map.edge_grounds) and,
where a player may climb, a raised level reached by a ramp.
  The Downs (south)       grazing land and long grass below the first cliff, either side of Highrest's terrace.
  The Shelf (middle)      Highrest's terrace and the herders' country: the barn and its folds, the herders' camp.
  The Bone Mesas (north)  pale ground and the bones of old beasts behind the second cliff; three mesas a player can
                          climb: the Bone Mesa with the ruined waystation of the First Climb, the Chime Mesa with the
                          bone chime, and the Falls Mesa, reached only over the rope bridge.
  The Hornwater           a tarn on the Falls Mesa spills over its south face (the waterfall) into a pool, runs
                          through a gorge under the rope bridge into the lake in the east, and leaves the lake west
                          along the foot of the second cliff, under the Pass road's bridge, to fall off the plateau's
                          western edge.
  The edge                cliff and sky all round: a rim of raised rock, never a straight line of trees.
Every landmark stands at the end of a road or path: the rope bridge, the waterfall pool, the barn, the herders'
camp, the standing stones, the ruined waystation, the bone chime, the scorched hollow under the Roost.

Hooked in by maps/layout_floor.py (HOOKS): base(ctx) paints the ground, build(ctx) raises the land once the town,
roads, grounds and tower part stand, finish(ctx) dresses what is still bare. Only real builders are used (Map.hill,
Map.ramp, Map.road, Map.building, scenery helpers, object parts); shores, rims and rock faces come from
Map.edge_grounds. Its own random numbers. Nothing is placed on a road, a ground, the town, the tower part, a named
point or a spawn.
"""
import math
import random

import scenery as S

Z, UP = 7, 6
MOUNTAIN, RAMP_DOWN = 1128, 469
WATER = 4597
WATERS = {4597, 4609, 4610} | set(range(4597, 4645))
GRASS = [4526, 4526, 4526, 4515, 4517, 4518, 4519, 4520, 4521, 4522]
LONG_GRASS = [106]
DRIED = [970, 971, 972]
GRAVEL, ROCKSOIL, DIRT, CLAY, SAND, EARTH, SCORCH = [4584], [4394, 4395], [103], [982], [104], [280], [6388]
FALL_SHEET, FALL_CREST, FALL_SPRAY = 1716, 1718, 1720         # learned from Canary's own map: a south-facing fall
BRIDGE_END, BRIDGE = 2259, 2260                               # an east-west rope bridge, railings and posts:
RAIL_N, RAIL_S, RAIL_N0, RAIL_S0, RAIL_N1, RAIL_S1 = 2268, 2267, 2266, 2265, 2270, 2269
POST_NW, POST_NE, POST_SE, POST_SW = 2255, 2256, 2257, 2258
BLOCK_ROCKS = [1772, 1843, 1851, 1853]
BONES_BIG = [6394, 6395, 6397, 6398, 6402, 6419, 6420]       # the giant ribs of old beasts (block, 2x2 sprites)
BONES_LONG = [6407, 6408, 6409, 6411, 6412, 6413, 6414]       # single long bones
BONES_TIPS = [6415, 6416, 6417, 6418, 6421]                    # rib tips sticking out of the ground
SKULLS = [6970, 6974, 6975, 6976, 6977]                       # horned skulls (walkable)
BONE_TOTEM = 6972
TENT_HIDE = [22462, 22463, 22470]
FENCE_H, FENCE_V = 17233, 17232
CAMPFIRE, BENCH, CART, TROUGH, STRAW = 1996, 2370, 5543, 2524, 5484
STUMPS = [7957, 7960]
REEDS = [3688, 3690, 3685]
SIGN = 2012
D4 = [(1, 0), (-1, 0), (0, 1), (0, -1)]
D8 = D4 + [(1, 1), (1, -1), (-1, 1), (-1, -1)]

# where things are, in tiles from Floor 2's corner (the ground, town and tower boxes are in maps/floor2_plan.py and
# maps/layout_floor.py; everything here keeps clear of them)
RIVER = [(240, 141), (226, 140), (205, 141), (178, 139), (150, 135), (124, 131), (98, 130), (76, 133), (60, 143),
         (42, 157), (22, 170), (0, 177)]
LAKE = (266, 142, 25, 16)                    # centre and radii
TARN = (279, 58, 7, 9)
LIP_X, LIP_Y = 268, 104                      # the waterfall: 4 tiles wide, falling south from the Falls Mesa
GORGE = (268, 272, 112, 128)                 # x1, x2, y1, y2 of the water between the walls
BRIDGE_Y = 117


def W(ctx, x, y):
    return ctx["X0"] + x, ctx["Y0"] + y


def wave(t, seed, *parts):
    """A smooth wobble: the sum of sines (amplitude, period) at offsets from seed."""
    return sum(a * math.sin(t / p + seed * (i + 1) * 1.37) for i, (a, p) in enumerate(parts))


def _hash(ix, iy, seed):
    h = (ix * 374761393 + iy * 668265263 + seed * 2246822519) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return (h ^ (h >> 16)) / 4294967295.0


def vnoise(x, y, seed, scale):
    """Value noise: random heights on a grid `scale` tiles apart, smoothly blended (no repeating pattern)."""
    fx, fy = x / scale, y / scale
    ix, iy = math.floor(fx), math.floor(fy)
    tx, ty = fx - ix, fy - iy
    tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
    a, b = _hash(ix, iy, seed), _hash(ix + 1, iy, seed)
    c, d = _hash(ix, iy + 1, seed), _hash(ix + 1, iy + 1, seed)
    return (a + (b - a) * tx) * (1 - ty) + (c + (d - c) * tx) * ty


_ROT = [(math.cos(a), math.sin(a)) for a in (0.0, 0.61, 1.27, 2.03)]


def fbm(x, y, seed, scale=22.0):
    """Ragged natural patches: layers of value noise, each turned to its own angle and the whole pushed about by a
    slower noise, so outlines wander in every direction instead of running along the tile grid. 0..1."""
    wx = x + (vnoise(x, y, seed + 31, scale * 0.8) - 0.5) * scale * 0.7
    wy = y + (vnoise(x, y, seed + 37, scale * 0.8) - 0.5) * scale * 0.7
    out = 0.0
    for (c, s_), (w, k, sd) in zip(_ROT, ((0.52, 1.0, 0), (0.28, 2.6, 7), (0.14, 5.5, 13), (0.06, 9.0, 19))):
        rx, ry = wx * c - wy * s_, wx * s_ + wy * c
        out += w * vnoise(rx, ry, seed + sd, scale / k)
    return out


def soften(cells, rounds=2, keep=frozenset()):
    """Round off a shape on the tile grid: a tile joins it when most of its eight neighbours are in it and leaves it
    when most are not (no one-tile notches, spikes or square steps). `keep` tiles stay in whatever happens."""
    cells = set(cells)
    for _ in range(rounds):
        cand = {(x + a, y + b) for x, y in cells for a in (-1, 0, 1) for b in (-1, 0, 1)}
        new = set()
        for (x, y) in cand:
            n = sum((x + a, y + b) in cells for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b)
            if n >= 5 or ((x, y) in cells and n >= 4):
                new.add((x, y))
        cells = new | set(keep)
    return cells


def blob(cx, cy, rx, ry, seed, wob=0.22):
    """An ellipse whose edge wanders (no straight side anywhere): local cells."""
    out = set()
    for y in range(int(cy - ry * 1.4) - 1, int(cy + ry * 1.4) + 2):
        for x in range(int(cx - rx * 1.4) - 1, int(cx + rx * 1.4) + 2):
            a = math.atan2((y - cy) / max(ry, 1), (x - cx) / max(rx, 1))
            r = 1 + wob * (math.sin(a * 3 + seed) * 0.6 + math.sin(a * 5 + seed * 2.1) * 0.4)
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= r * r:
                out.add((x, y))
    return out


def fblob(cx, cy, rx, ry, seed, rough=0.35):
    """A natural mass: an ellipse whose edge is pushed in and out by ragged noise (lobes, bays, frayed bits)."""
    out = set()
    sc = max(4.0, min(rx, ry) * 0.9)
    for y in range(int(cy - ry * 1.5) - 1, int(cy + ry * 1.5) + 2):
        for x in range(int(cx - rx * 1.5) - 1, int(cx + rx * 1.5) + 2):
            d = math.sqrt(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2)
            if d <= 1 + rough * (fbm(x, y, seed, sc) - 0.5) * 2.4:
                out.add((x, y))
    return out


def step_of(x, y):
    """Which of the three steps a local tile belongs to (for the ground and what grows): 'mesas', 'shelf' or 'downs'."""
    if y < 120 + wave(x, 1, (4, 23), (2, 9)):
        return "mesas"
    if y > 250 + wave(x, 2, (3, 19)) and not (96 <= x <= 203):
        return "downs"
    if y > 283:
        return "downs"
    return "shelf"


# ---------------------------------------------------------------------------------------------------------- base
def base(ctx):
    """The ground of the whole floor, by step: the Downs green with long grass, the Shelf grass with dry patches and
    bare earth, the Mesas' lowland dry and stony. Patches follow smooth noise, so no edge is straight."""
    m, X0, Y0 = ctx["m"], ctx["X0"], ctx["Y0"]
    rng = random.Random(2207)
    other = set()                   # the tiles of each step's second ground (dirt, dry grass), the rest grass
    for ly in range(300):
        for lx in range(300):
            st = step_of(lx, ly)
            n = fbm(lx, ly, 21, 18.0)
            if (st == "downs" and n > 0.66) or (st == "shelf" and n > 0.6) or (st == "mesas" and n <= 0.62):
                other.add((lx, ly))
    other = soften(other, 3)
    for ly in range(300):
        for lx in range(300):
            st = step_of(lx, ly)
            g = (DIRT if st == "downs" else DRIED) if (lx, ly) in other else GRASS
            m.ground[(X0 + lx, Y0 + ly, Z)] = rng.choice(g)
    ctx["base_ground"] = {(x, y): m.ground[(X0 + x, Y0 + y, Z)] for y in range(300) for x in range(300)}


# --------------------------------------------------------------------------------------------------------- build
class Land:
    """What build() works with: the reserved tiles (never touched), the water, the raised land."""

    def __init__(self, ctx):
        self.ctx, self.m = ctx, ctx["m"]
        self.X0, self.Y0 = ctx["X0"], ctx["Y0"]
        self.rng = random.Random(2208)
        self.hard = self._reserved(roads=False)
        self.reserved = self.hard | self._reserved(roads=True)
        self.water = set()           # local cells of water at z 7
        self.walk_hills = {}         # name -> local cells raised and reached by a ramp or the bridge
        self.rock = set()            # local cells raised that nobody walks on
        self.paths = set()           # local cells of the paths laid here
        self.ramps = []              # (local x, y, facing)
        self.signs = []

    def w(self, x, y):
        return self.X0 + x, self.Y0 + y

    def _reserved(self, roads):
        """Local tiles the land keeps off, each with a margin. roads=True: roads and trails (3). Otherwise the grounds
        (3), the town (2), the tower part and the apex (3), every building, named point and spawn."""
        m, X0, Y0 = self.m, self.X0, self.Y0
        res = set()
        if roads:
            for (x, y, z) in m.road_tiles:
                if z == Z and 0 <= x - X0 < 300 and 0 <= y - Y0 < 300:
                    res |= {(x - X0 + a, y - Y0 + b) for a in range(-3, 4) for b in range(-3, 4)}
            return res
        for gx, gy, gw, gh in self.ctx.get("grounds", []):
            res |= {(x, y) for x in range(gx - X0 - 3, gx - X0 + gw + 3) for y in range(gy - Y0 - 3, gy - Y0 + gh + 3)}
        tx, ty, tw, th = self.ctx["town_rect"]
        res |= {(x, y) for x in range(tx - X0 - 2, tx - X0 + tw + 2) for y in range(ty - Y0 - 2, ty - Y0 + th + 2)}
        for tier, a, b, w, h, z in self.ctx.get("zones", []):
            if z in (None, Z):
                res |= {(x, y) for x in range(a - X0 - 3, a - X0 + w + 3) for y in range(b - Y0 - 3, b - Y0 + h + 3)}
        for sl in getattr(m, "seals", []):
            if sl.get("floor") == self.ctx["n"]:
                x0, y0, x1, y1 = sl["box"]
                # the maze and the Pass: their own walls plus three tiles (the lane between them is inside the box)
                for (x, y, z), lst in m.items.items():
                    if z == Z and x0 - 1 <= x <= x1 + 1 and y0 - 1 <= y <= y1 + 1:
                        res |= {(x - X0 + a, y - Y0 + b) for a in range(-3, 4) for b in range(-3, 4)}
        from mapgen import WALL_IDS
        for (x, y, z), lst in m.items.items():
            if z == Z and 0 <= x - X0 < 300 and 0 <= y - Y0 < 300 and any(i in WALL_IDS for i, _a in lst):
                res |= {(x - X0 + a, y - Y0 + b) for a in range(-2, 3) for b in range(-2, 3)}
        for (x, y, z) in m.points.values():
            if z == Z and 0 <= x - X0 < 300 and 0 <= y - Y0 < 300:
                res |= {(x - X0 + a, y - Y0 + b) for a in range(-3, 4) for b in range(-3, 4)}
        for _n, (x, y, z), *_r in m.monsters:
            if z == Z and 0 <= x - X0 < 300 and 0 <= y - Y0 < 300:
                res |= {(x - X0 + a, y - Y0 + b) for a in range(-4, 5) for b in range(-4, 5)}
        return res

    # ---- water
    def hornwater(self):
        """The river (a winding band along RIVER), the lake, the gorge and the pool under the falls: local cells."""
        cells = set()
        for (ax, ay), (bx, by) in zip(RIVER, RIVER[1:]):
            n = max(abs(bx - ax), abs(by - ay))
            for i in range(n + 1):
                t = i / max(n, 1)
                x, y = ax + (bx - ax) * t, ay + (by - ay) * t
                half = 2.2 + 0.9 * math.sin((x + y) / 9.0)
                for a in range(-4, 5):
                    for b in range(-4, 5):
                        if a * a + b * b <= half * half:
                            cells.add((int(round(x + a)), int(round(y + b))))
        cx, cy, rx, ry = LAKE
        cells |= fblob(cx, cy, rx, ry, 5, 0.22)
        x1, x2, y1, y2 = GORGE
        cells |= {(x, y) for x in range(x1, x2 + 1) for y in range(y1, y2 + 1)}
        cells |= fblob(268, 107, 6, 5, 9, 0.2)                    # the pool at the foot of the falls
        # the pool narrows into the gorge on a slant, never a square step
        cells |= {(x, y) for y in range(110, 116) for x in range(x1 - max(0, 115 - y) // 2, x2 + 1)}
        keep = {(x, y) for x in range(x1, x2 + 1) for y in range(BRIDGE_Y - 1, BRIDGE_Y + 2)}   # under the bridge
        keep |= {(x, y) for x in range(x1 + 1, x2) for y in range(y1, y2 + 1)}                # the gorge's channel
        keep |= {(x, y) for x in range(LIP_X, LIP_X + 4) for y in range(LIP_Y + 1, LIP_Y + 4)}
        keep |= {(x, y) for x in range(0, 3) for y in range(160, 195) if (x, y) in cells}   # where it leaves the edge
        cells = soften(cells | keep, 2, keep=keep)          # no square notches or steps in any bank
        cells = {(x, y) for (x, y) in cells if not (x >= 255 and y <= LIP_Y)}      # the falls' lip stays rock
        cells = {(x, y) for (x, y) in cells if 0 <= x < 300 and 0 <= y < 300}
        return cells

    def paint_water(self, cells):
        m = self.m
        for (x, y) in sorted(cells):
            p = (*self.w(x, y), Z)
            if p in m.road_tiles:
                m.ground[p] = 408                                   # where a road crosses: a plank bridge
                continue
            if (x, y) in self.hard:
                continue
            m.clear_items(*p)
            m.ground[p] = WATER
            self.water.add((x, y))

    # ---- raised land
    def raise_cells(self, cells, ground, walk=None):
        """Raise local cells one level (Map.hill): mountain at z 7, `ground` on top. walk = a name for land a player
        can reach (ramp or bridge); None for rock nobody walks on."""
        m = self.m
        cells = {c for c in cells if 0 <= c[0] < 300 and 0 <= c[1] < 300}
        m.hill([self.w(x, y) for x, y in sorted(cells)], UP, ground="grass")
        for (x, y) in cells:
            m.ground[(*self.w(x, y), UP)] = self.rng.choice(ground(x, y))
        if walk:
            self.walk_hills[walk] = self.walk_hills.get(walk, set()) | cells
        else:
            self.rock |= cells

    def free(self, cells, gap=0, extra=()):
        """Cells that are not reserved, not water, not a path, not already raised (with `gap` tiles round the raised
        walkable land)."""
        taken = set(self.water) | set(self.paths) | set(extra)
        walk = set().union(*self.walk_hills.values()) if self.walk_hills else set()
        if gap:
            walk = {(x + a, y + b) for x, y in walk for a in range(-gap, gap + 1) for b in range(-gap, gap + 1)}
        return {c for c in cells if c not in self.reserved and c not in taken and c not in walk and c not in self.rock}


def _rim_cells(L):
    """The edge of the plateau: 2 to 8 tiles of raised rock all round, its inner side wandering. Where something keeps
    it thinner (a ground, the labyrinth, a mesa), it still wanders below that limit instead of running flat along it."""
    out = set()
    for side in range(4):
        cell = lambda t, k: [(t, k), (299 - k, t), (t, 299 - k), (k, t)][side]
        for t in range(300):
            d = int(round(5.4 + wave(t, side + 3, (1.6, 7.3), (1.3, 3.1), (0.9, 17.0))))
            allowed = 0
            while allowed < 9 and L.free({cell(t, allowed)}, gap=2):
                allowed += 1
            jitter = int(round(1.0 + wave(t, side + 9, (0.7, 4.3), (0.5, 2.2))))
            d = min(max(2, min(8, d)), allowed - max(0, jitter) if allowed < 9 else 8)
            for k in range(max(0, d)):
                out.add(cell(t, k))
    return soften(out, 1, keep={c for c in out if min(c[0], c[1], 299 - c[0], 299 - c[1]) == 0})


def _band(x_from, x_to, top, thick, seed):
    """A cliff band across the land: for each column, rows top(x) .. top(x) + thick(x)."""
    out = set()
    for x in range(x_from, x_to + 1):
        t = top(x)
        k = thick(x)
        for y in range(int(round(t)), int(round(t + k))):
            out.add((x, y))
    # round the two ends off
    for x in (x_from, x_to):
        out -= {(x, y) for y in range(0, 300) if (x, y) in out and S.noise(x, y, seed) > 0.5}
    return out


def _wind_spurs(ctx):
    """The plan's road spurs are laid dead straight (maps/layout_floor.py, shared with Floor 3). On Floor 2 every spur
    long enough to wander is taken up again and laid with the same gentle wander as the main roads; its ends stay where
    they were (each at its ground's gate and on the road it leaves), and no tile of another road is touched."""
    import mapgen
    import floor2_plan as F
    m, X0, Y0 = ctx["m"], ctx["X0"], ctx["Y0"]
    tx, ty, tw, th = ctx["town_rect"]
    cx, cy = tx + tw // 2, ty + th // 2

    def tiles(pairs, wind):
        g = mapgen.Map()
        for y in range(Y0, Y0 + 300):
            for x in range(X0, X0 + 300):
                g.ground[(x, y, Z)] = 4526
        for a, b in pairs:
            g.road(a, b, Z, key="dirt", wind=wind)
        return g.road_tiles
    keep = tiles([((X0 + 20, cy), (cx, cy)), ((cx, cy), (X0 + 280, cy)), ((cx, Y0 + 90), (cx, ty))], True)
    long_, short = [], []
    for gid, pts in F.SPURS.items():
        segs = [((X0 + a[0], Y0 + a[1]), (X0 + b[0], Y0 + b[1])) for a, b in zip(pts, pts[1:])]
        (long_ if any(max(abs(a[0] - b[0]), abs(a[1] - b[1])) >= 16 for a, b in segs) else short).extend(segs)
    keep |= tiles(short, False)
    old = tiles(long_, False) - keep
    for p in old:
        if p in m.road_tiles and m.ground.get(p) is not None:
            m.road_tiles.discard(p)
            m.ground[p] = ctx["base_ground"].get((p[0] - X0, p[1] - Y0), m.ground[p])
    for a, b in long_:
        m.road(a, b, Z, key=ctx["path"], wind=True)


def build(ctx):
    _wind_spurs(ctx)
    L = Land(ctx)
    ctx["land"] = L
    m_ = ctx["m"]
    m_.highlands = L                      # for the checks (walk_check below, tools/finished_check.py)
    m = L.m
    # 1. the Hornwater
    L.paint_water(L.hornwater())
    # 2. the mesas a player can climb (before the paths that lead to their ramps)
    _falls_mesa(L)
    _bone_mesa(L)
    _chime_mesa(L)
    # 3. paths to every landmark, and the landmarks themselves
    _landmarks(L)
    # 4. the rock nobody walks on: the second cliff (Mesas / Shelf), the first (Shelf / Downs), the rim
    _cliffs(L)
    _seal_walkable(L)
    # 5. dress the tops and the open land
    _dress_tops(L)
    _dress_land(L)
    _shores(L)
    return L


# ------------------------------------------------------------------------------------------------- the three mesas
def _mesa_ground(kind, cells):
    """The climbable mesas: pale sand broken by thin grass, and inside the grass islands of darker cracked rock soil.
    Only grass draws an edge over another ground, so the rock soil only ever touches grass, and every outline is
    softened (no square steps)."""
    cells = set(cells)
    grass = soften({c for c in cells if fbm(c[0], c[1], 31 + len(kind), 9.0) > (0.42 if kind == "chime" else 0.47)}, 2)
    grass &= cells
    cand = soften({c for c in grass if fbm(c[0], c[1], 41 + len(kind), 7.0) > 0.53}, 2)
    stone = {c for c in cand if c in grass and all((c[0] + a, c[1] + b) in grass for a, b in D8)}
    return lambda x, y: ROCKSOIL if (x, y) in stone else GRASS if (x, y) in grass else SAND


def _falls_mesa(L):
    """The Falls Mesa (north-east, the highest): a tarn on top spills south over its face into the pool. Its east bank
    runs down beside the gorge to the bridge; no ramp, so the rope bridge is the only way up. The west wall of the
    gorge is a small hill of its own with a ramp up from the pool path."""
    m = L.m
    lip = {(x, y) for x in range(LIP_X - 2, LIP_X + 6) for y in range(LIP_Y - 6, LIP_Y + 1)}
    bank = {(x, y) for x in range(GORGE[1] + 1, GORGE[1] + 4) for y in range(BRIDGE_Y - 2, BRIDGE_Y + 3)}
    cells = fblob(277, 52, 13, 47, 13, 0.2) | fblob(277, 90, 12, 15, 14, 0.25) | lip
    cells |= fblob(281, 116, 9, 13, 15, 0.3) | {(x, y) for x in range(GORGE[1] + 1, GORGE[1] + 6)
                                                 for y in range(LIP_Y, GORGE[3] + 1)}
    cells = {(x, y) for (x, y) in cells if 262 <= x <= 289 + int(round(wave(y, 23, (1.5, 9), (1.0, 4))))
             and 6 <= y <= GORGE[3] and not (y > LIP_Y and x <= GORGE[1])}
    cells = soften(cells - L.water, 2, keep=(lip | bank) - L.water)
    cells = {(x, y) for (x, y) in cells if x <= 291 and not (y > LIP_Y and x <= GORGE[1])}
    cells = _smooth(L.free(cells), L)
    L.raise_cells(cells, _mesa_ground("falls", cells), walk="falls")
    # the tarn and the channel to the lip: water on top (z 6), not part of the walkable top
    tx, ty, rx, ry = TARN
    tarn = {c for c in blob(tx, ty, rx, ry, 4, wob=0.2) if c in cells}
    chan = set()
    pts = [(tx - 2, ty + ry - 1), (273, 74), (277, 82), (272, 90), (268, 96), (LIP_X + 1.5, LIP_Y - 2)]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        n = int(max(abs(bx - ax), abs(by - ay))) * 2
        for i in range(n + 1):
            t = i / n
            x, y = ax + (bx - ax) * t, ay + (by - ay) * t
            r = 1.3 + 0.5 * math.sin(y / 3.1)
            chan |= {(int(round(x + a)), int(round(y + b))) for a in range(-3, 4) for b in range(-3, 4)
                     if a * a + b * b <= r * r}
    chan |= {(x, y) for x in range(LIP_X, LIP_X + 4) for y in range(LIP_Y - 2, LIP_Y + 1)}
    for (x, y) in (tarn | chan) & cells:
        wx, wy = L.w(x, y)
        m.ground[(wx, wy, UP)] = WATER
        m.clear_items(wx, wy, UP)
        m.hilltops.discard((wx, wy, UP))
    L.walk_hills["falls"] -= tarn | chan
    L.tarn = (tarn | chan) & cells
    # a plank footbridge over the stream, so both halves of the top can be walked
    ford = sorted(c for c in chan & cells if c[1] == 86)
    for (x, y) in ford:
        m.ground[(*L.w(x, y), UP)] = 408
    L.tarn -= set(ford)
    L.walk_hills["falls"] |= set(ford)
    # the lip: foam on the water above, the falling sheet on the rock face, spray where it lands
    for x in range(LIP_X, LIP_X + 4):
        wx, wy = L.w(x, LIP_Y)
        m.put(wx, wy, UP, FALL_CREST)
        m.put(wx, wy, Z, FALL_SHEET)
        if m.ground.get((wx, wy + 1, Z)) in WATERS:
            m.put(wx, wy + 1, Z, FALL_SPRAY)
    # the west wall of the gorge: a hill reached by a ramp from the pool path, the bridge's west end
    keepw = {(x, y) for x in range(GORGE[0] - 3, GORGE[0]) for y in range(BRIDGE_Y - 2, BRIDGE_Y + 3)}
    keepw |= {(259, 112), (260, 112), (259, 113), (260, 113)}               # where the ramp lands
    wall = fblob(261, 121, 5, 9, 16, 0.3) | {(x, y) for x in range(263, GORGE[0]) for y in range(112, GORGE[3] + 1)}
    wall = {(x, y) for (x, y) in wall if 112 <= y and x < GORGE[0]}
    wall = soften(wall - L.water, 2, keep=keepw) - L.water
    wall = {(x, y) for (x, y) in wall if y >= 112 and x < GORGE[0]}
    wall = L.free(wall)
    L.raise_cells(wall, _mesa_ground("falls", wall), walk="gorge_wall")
    _rope_bridge(L, GORGE[0] - 1, GORGE[1] + 1, BRIDGE_Y)
    L.ramps.append((259, 111, "s", "gorge_wall"))


def _rope_bridge(L, xw, xe, y):
    """An east-west rope bridge one level up, from the hill top at xw to the one at xe, over the gorge (learned from
    Canary's own map: the first plank 2259, then 2260; railings on the open tiles either side; a post at each
    corner on the land)."""
    m = L.m
    for x in range(xw + 1, xe):
        wx, wy = L.w(x, y)
        m.ground[(wx, wy, UP)] = BRIDGE_END if x == xw + 1 else BRIDGE
        first, last = x == xw + 1, x == xe - 1
        m.put(wx, wy - 1, UP, RAIL_N0 if first else RAIL_N1 if last else RAIL_N)
        m.put(wx, wy + 1, UP, RAIL_S0 if first else RAIL_S1 if last else RAIL_S)
    for x, (pn, ps) in ((xw, (POST_NW, POST_SW)), (xe, (POST_NE, POST_SE))):
        wx, wy = L.w(x, y)
        m.put(wx, wy - 1, UP, pn)
        m.put(wx, wy + 1, UP, ps)
    L.bridge = (xw, xe, y)
    m.points["f2_rope_bridge"] = (*L.w((xw + xe) // 2, y), UP)


def _bone_mesa(L):
    """The Bone Mesa (north-west, between the Roost and the labyrinth): the ruined waystation of the First Climb and the
    biggest bone field on top. A ramp up its south face from the Mesa path."""
    cells = fblob(94, 33, 24, 21, 7, 0.3) | fblob(110, 22, 9, 8, 8, 0.3)
    cells = _smooth(L.free({(x, y) for (x, y) in cells if y <= 58}), L)
    L.raise_cells(cells, _mesa_ground("bone", cells), walk="bone")
    L.ramps.append((92, None, "n", "bone"))


def _chime_mesa(L):
    """The Chime Mesa (north, between the labyrinth and the Cutthroat Mesa): tall and narrow, the bone chime on its
    summit. A ramp up its south face from the Mesa road."""
    cells = fblob(190, 50, 10, 33, 11, 0.3) | fblob(186, 72, 9, 12, 12, 0.3)
    cells = _smooth(L.free({(x, y) for (x, y) in cells if 179 <= x <= 201 and y <= 88}), L)
    L.raise_cells(cells, _mesa_ground("chime", cells), walk="chime")
    L.ramps.append((189, None, "n", "chime"))


def _place_ramps(L):
    """Ramps up the mesas' faces (Map.ramp: 2 wide). A ramp facing north stands under the southernmost row of the
    hill at its column; facing south, above the northernmost row."""
    m = L.m
    done = []
    for x, y, facing, hill in L.ramps:
        cells = L.walk_hills[hill]
        if y is None:                                  # the nearest column pair whose face is level and clear
            for dx in (0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5):
                cols = [[cy for (cx, cy) in cells if cx == x + dx + i] for i in (0, 1)]
                if not all(cols):
                    continue
                edge = [max(c) if facing == "n" else min(c) for c in cols]
                if edge[0] != edge[1]:
                    continue
                yy = edge[0] + (1 if facing == "n" else -1)
                foot = yy + (1 if facing == "n" else -1)
                if all((x + dx + i, t) not in L.water and (x + dx + i, t) not in cells and (x + dx + i, t) not in L.hard
                       for i in (0, 1) for t in (yy, foot)):
                    x, y = x + dx, yy
                    break
            else:
                raise ValueError(f"floor2_country: no place for the ramp up the {hill} mesa near x {x}")
        wx, wy = L.w(x, y)
        m.ramp(wx, wy, Z, facing=facing, width=2, name=f"f2_{hill}")
        done.append((x, y, facing, hill))
    L.ramps = done
    return done


# ------------------------------------------------------------------------------------------------- the landmarks
def _road_y(L, x, y_from, y_to):
    """The row of the road tile nearest y_from in column x (the main roads wind, so spurs find where they really are)."""
    ys = [y for y in range(min(y_from, y_to), max(y_from, y_to) + 1) if (*L.w(x, y), Z) in L.m.road_tiles]
    return min(ys, key=lambda y: abs(y - y_from)) if ys else y_from


def _path(L, pts, width=2, key="dirt"):
    """A path through local points (Map.road between each pair, so it winds); refuses to cross raised land."""
    m = L.m
    before = set(m.road_tiles)
    raised = set().union(*L.walk_hills.values()) | L.rock
    for a, b in zip(pts, pts[1:]):
        m.road(L.w(*a), L.w(*b), Z, width=width, key=key)
    new = {(x - L.X0, y - L.Y0) for (x, y, z) in m.road_tiles - before if z == Z}
    bad = new & raised
    if bad:
        raise ValueError(f"floor2_country: a path runs onto raised land at {sorted(bad)[:4]}")
    L.paths |= new
    L.reserved |= {(x + a, y + b) for x, y in new for a in range(-2, 3) for b in range(-2, 3)}
    return new


def _sign(L, x, y, text):
    wx, wy = L.w(x, y)
    p = (wx, wy, Z)
    L.m.clear_items(*p)
    L.m.sign(wx, wy, Z, text)
    L.signs.append((x, y))


def _clear(L, x0, y0, w, h, z=Z):
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            L.m.clear_items(*L.w(x, y), z)


def _landmarks(L):
    m = L.m
    ramps = _place_ramps(L)
    rx = {hill: (x, y) for x, y, _f, hill in ramps}
    # the Mesa path: off the canyon spur, north between the canyon and the Pass, west under the Bone Mesa to the
    # scorched hollow below the Roost
    bx, by = rx["bone"]
    _path(L, [(133, 92), (133, 66), (bx + 8, 66)], width=2, key="dirt")
    _path(L, [(bx + 8, 66), (bx + 1, 66), (bx + 1, by + 1)], width=2, key="dirt")
    _path(L, [(bx + 1, 66), (66, 66), (52, 80)], width=2, key="dirt")
    # the chime: off the Cutthroat Mesa road, north to the Chime Mesa's ramp
    cx, cy = rx["chime"]
    _path(L, [(cx + 1, _road_y(L, cx, 100, 96) - 1), (cx + 1, cy + 1)], width=2, key="dirt")
    # the pool under the falls (the path runs down its west shore), and the ramp up the gorge's west wall
    gx, gy = rx["gorge_wall"]
    _path(L, [(232, _road_y(L, 231, 100, 96)), (gx + 1, 104), (gx + 1, gy - 1)], width=2, key="dirt")
    # the barn, the herders' camp, the standing stones and the Downs fold: off the east-west road
    _path(L, [(84, _road_y(L, 84, 245, 238) - 1), (84, 209)], width=2)
    _path(L, [(214, _road_y(L, 214, 245, 238) - 1), (214, 213)], width=2)
    _path(L, [(20, _road_y(L, 20, 245, 252) + 1), (20, 262), (30, 268)], width=2)
    _path(L, [(279, _road_y(L, 279, 245, 252) + 1), (279, 262), (267, 267)], width=2)
    _path(L, [(214, 213), (232, 213), (232, 180), (246, 180), (246, 156)], width=2, key="dirt")   # to the lake
    # what stands at the ends
    _waystation(L)
    _scorched_hollow(L, 44, 88)
    _bone_chime(L)
    _falls_top(L)
    _pool(L, 261, 107)
    _barn(L, 78, 200)
    _herders_camp(L, 206, 198)
    _standing_stones(L, 31, 276)
    _downs_fold(L, 258, 270)
    _lake_jetty(L)


def _waystation(L):
    """The ruined waystation of the First Climb, on the Bone Mesa: a broken stone hut, a cold hearth, the climbers'
    marks. One level up, so it is built straight onto the top."""
    m = L.m
    bx, by = 88, 22
    cells = L.walk_hills["bone"]
    x0, y0, w, h = bx, by, 10, 8
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            if (x, y) in cells:
                m.ground[(*L.w(x, y), UP)] = 416
    ring = [(x, y0) for x in range(x0, x0 + w)] + [(x0 + w - 1, y) for y in range(y0 + 1, y0 + h)]
    ring += [(x, y0 + h - 1) for x in range(x0 + w - 2, x0 - 1, -1)] + [(x0, y) for y in range(y0 + h - 2, y0, -1)]
    door = {(x0 + w // 2, y0 + h - 1), (x0 + w // 2 + 1, y0 + h - 1)}
    keep = []
    for i, t in enumerate(ring):
        if t in door:
            continue
        if L.rng.random() < 0.22 or i % 11 == 5:
            m.put(*L.w(*t), UP, 1822)                             # a fallen stretch: rubble
            continue
        keep.append(L.w(*t))
    m.autowall(keep, UP, "stone")
    for dx, dy, i in ((2, 2, 1822), (7, 2, 2264), (3, 5, 2290), (6, 3, SKULLS[1]), (2, 4, 7960)):
        m.put(*L.w(x0 + dx, y0 + dy), UP, i)
    sx, sy = x0 + w // 2 - 2, y0 + h + 1
    if (sx, sy) in cells:
        m.sign(*L.w(sx, sy), UP, "A waystation of the First Climb. Cut in the door stone: 'Four of us up the mesas. "
                                 "The bones go on further than the eye. Water at the falls, nowhere else.'")
    m.points["f2_waystation"] = (*L.w(x0 + w // 2, y0 + h // 2), UP)
    # the bone field round it
    _bone_field(L, cells, 112, 30, 9, UP, seed=3)
    _bone_field(L, cells, 78, 40, 7, UP, seed=4)


def _bone_field(L, cells, cx, cy, r, z, seed):
    """A field of bones: one great ribcage along a diagonal spine, long bones and rib tips round it, horned skulls."""
    m = L.m
    rng = random.Random(seed * 101)
    placed = 0
    # the ribcage: big rib pieces on a short diagonal, every other tile
    k = rng.choice((-1, 1))
    for i in range(-2, 3):
        x, y = cx + i * 2, cy + i * k * 2
        if (x, y) in cells and not m.items.get((*L.w(x, y), z)):
            m.put(*L.w(x, y), z, BONES_BIG[(i + seed) % len(BONES_BIG)])
            placed += 1
    for _ in range(r * 3):
        a = rng.random() * 2 * math.pi
        d = rng.uniform(2, r)
        x, y = int(round(cx + d * math.cos(a))), int(round(cy + d * math.sin(a)))
        p = (*L.w(x, y), z)
        if (x, y) not in cells or m.items.get(p) or m.ground.get(p) in WATERS:
            continue
        roll = rng.random()
        m.put(*p[:2], z, rng.choice(SKULLS) if roll < 0.3 else rng.choice(BONES_LONG) if roll < 0.6 else
              rng.choice(BONES_TIPS) if roll < 0.8 else rng.choice(S.STONES))
        placed += 1
    return placed


def _scorched_hollow(L, cx, cy):
    """Under the Roost: a hollow the wyrms burnt black. Cracked earth, dead trees, a scorched carcass, charred stones."""
    m = L.m
    hollow = L.free(fblob(cx, cy, 11, 9, 17, 0.4))
    core = fblob(cx, cy, 6, 5, 18, 0.35)
    for (x, y) in hollow:
        p = (*L.w(x, y), Z)
        m.clear_items(*p)
        m.ground[p] = L.rng.choice(SCORCH if (x, y) in core else EARTH)
    L.reserved |= hollow
    _bone_field(L, hollow, cx, cy, 6, Z, seed=7)
    rng = random.Random(77)
    for (x, y) in sorted(hollow):
        p = (*L.w(x, y), Z)
        if m.items.get(p):
            continue
        edge = any((x + a, y + b) not in hollow for a, b in D8)
        if edge and rng.random() < 0.28:
            m.put(*p[:2], Z, rng.choice(S.TREES_DEAD))
        elif rng.random() < 0.04:
            m.put(*p[:2], Z, rng.choice(S.STONES + [1822]))
    sx, sy = cx + 9, cy - 7
    _clear(L, sx, sy, 1, 1)
    if (*L.w(sx, sy), Z) in m.ground:
        _sign(L, sx, sy, "The ground is burnt black and still warm in the middle. Something very large hunts from the "
                         "tall rock to the north.")
    m.points["f2_scorched_hollow"] = (*L.w(cx, cy), Z)


def _bone_chime(L):
    """The bone chime on the Chime Mesa's summit: a totem of bones that knocks in the wind, a ring of skulls, a sign."""
    m = L.m
    cells = L.walk_hills["chime"]
    top = min(cells, key=lambda c: (c[1], abs(c[0] - 190)))
    cx, cy = 190, top[1] + 8
    m.put(*L.w(cx, cy), UP, BONE_TOTEM)
    for i in range(8):
        a = 2 * math.pi * i / 8
        x, y = cx + int(round(3 * math.cos(a))), cy + int(round(2.5 * math.sin(a)))
        if (x, y) in cells and not m.items.get((*L.w(x, y), UP)):
            m.put(*L.w(x, y), UP, SKULLS[i % len(SKULLS)])
    sy = cy + 4
    if (cx, sy) in cells:
        m.sign(*L.w(cx, sy), UP, "The bone chime. Long bones hung on sinew from an old totem; when the wind comes "
                                 "off the mesas they knock together like slow bells.")
    m.points["f2_bone_chime"] = (*L.w(cx, cy), UP)
    for k, yy in enumerate(range(cy + 14, 86, 14)):          # the long mesa: bone fields down its length
        _bone_field(L, cells, 186 + (k % 2) * 6, yy, 5, UP, seed=11 + k)


def _falls_top(L):
    """On the Falls Mesa: the tarn the falls spill from, a cairn at the lip, a bone field."""
    m = L.m
    cells = L.walk_hills["falls"]
    cx, cy = LIP_X + 7, LIP_Y - 3                            # a cairn on the east side of the lip
    if (cx, cy) in cells:
        for dx, dy in ((0, 0), (1, 0), (0, -1)):
            m.clear_items(*L.w(cx + dx, cy + dy), UP)
            m.put(*L.w(cx + dx, cy + dy), UP, S.STONES[(dx + dy) % 3])
    m.points["f2_falls_lip"] = (*L.w(LIP_X + 5, LIP_Y - 1), UP)
    _bone_field(L, cells, 287, 30, 7, UP, seed=13)
    _bone_field(L, cells, 270, 85, 5, UP, seed=14)
    x, y = TARN[0] - TARN[2] - 2, TARN[1]
    if (x, y) in cells:
        m.sign(*L.w(x, y), UP, "A tarn on the mesa top, cold and very clear. All the Hornwater starts here.")


def _pool(L, x, y):
    """The pool at the foot of the falls: the path ends at its shore, a fishing spot."""
    m = L.m
    m.points["f2_waterfall_pool"] = (*L.w(x - 1, y), Z)
    m.points.setdefault("f2_lake", m.points["f2_waterfall_pool"])      # the jetty takes it when there is one
    _sign(L, x - 4, y - 4, "The pool under the falls. The spray never stops; the fish here run big.")


def _barn(L, x, y):
    """The barn and its stone folds (the Shelf, west of Highrest): a timber barn with straw, a trough and a cart; a
    fold of fencing beside it with a gate on the path."""
    m = L.m
    w, h = 13, 9
    _clear(L, x - 2, y - 2, w + 4, h + 4)
    for yy in range(y - 1, y + h + 1):
        for xx in range(x - 1, x + w + 1):
            m.ground[(*L.w(xx, yy), Z)] = L.rng.choice(DIRT if S.noise(xx, yy, 3) > 0.5 else GRASS)
    door = m.building(*L.w(x, y), w, h, Z, floor="wood", door_side="s", pz=False, style="timber",
                      door=L.w(x + 6, y + h - 1))
    for dx, dy, i in ((1, 1, STRAW), (2, 1, STRAW), (1, 2, STRAW), (11, 1, TROUGH), (11, 4, 2523), (10, 1, 2523),
                      (1, 6, CART), (4, 1, 2519), (8, 6, 2472), (2, 6, 3451)):
        m.put(*L.w(x + dx, y + dy), Z, i)
    m.points["f2_barn"] = (*L.w(x + 6, y + 4), Z)
    # the fold: a fenced pen east of the barn, its gate on the south side
    fx, fy, fw, fh = x + w + 2, y, 11, 9
    _clear(L, fx, fy, fw, fh)
    for xx in range(fx, fx + fw):
        for yy in (fy, fy + fh - 1):
            if not (yy == fy + fh - 1 and xx in (fx + 2, fx + 3)):
                m.put(*L.w(xx, yy), Z, FENCE_H)
    for yy in range(fy + 1, fy + fh - 1):
        for xx in (fx, fx + fw - 1):
            m.put(*L.w(xx, yy), Z, FENCE_V)
    for dx, dy in ((3, 3), (7, 5), (5, 2)):
        m.put(*L.w(fx + dx, fy + dy), Z, L.rng.choice([STRAW, 5485, 5486]))
    m.put(*L.w(fx + 8, fy + 2), Z, TROUGH)
    L.reserved |= {(xx, yy) for xx in range(x - 3, fx + fw + 3) for yy in range(y - 3, y + h + 3)}
    _sign(L, x + 4, y + h + 1, "The Highrest barn. Winter fodder for the herds, and the folds where the young stock "
                               "are kept till they are steady on the cliffs.")


def _herders_camp(L, x, y):
    """The herders' camp (the Shelf, east of Highrest; the mount stable when mounts open): hide tents round a fire,
    a corral, the herders' gear."""
    m = L.m
    _clear(L, x - 2, y - 2, 22, 18)
    for (xx, yy) in fblob(x + 9, y + 7, 10, 8, 8, 0.3):
        m.ground[(*L.w(xx, yy), Z)] = L.rng.choice(DIRT)
    for (xx, yy) in fblob(x + 9, y + 7, 10, 8, 8, 0.3):          # the tents' 2 x 2 need one ground under them
        pass
    for dx, dy in ((3, 3), (9, 2), (3, 9)):                          # canvas tents (Map.finish adds their other pieces)
        for a in (0, 1):
            for b in (0, 1):
                m.ground[(*L.w(x + dx + a, y + dy + b), Z)] = DIRT[0]
        m.put(*L.w(x + dx, y + dy), Z, 253)
    m.put(*L.w(x + 8, y + 7), Z, CAMPFIRE)
    m.put(*L.w(x + 6, y + 8), Z, BENCH)
    for dx, dy, i in ((10, 9, 2519), (11, 9, 2523), (7, 5, TENT_HIDE[2]), (1, 6, STRAW), (2, 6, 5486), (12, 11, CART),
                      (6, 12, STUMPS[0])):
        m.put(*L.w(x + dx, y + dy), Z, i)
    # the corral: rails round an open yard, its gate towards the fire
    cx, cy, cw, ch = x + 13, y + 6, 6, 8
    for xx in range(cx, cx + cw):
        for yy in (cy, cy + ch - 1):
            m.put(*L.w(xx, yy), Z, FENCE_H)
    for yy in range(cy + 1, cy + ch - 1):
        for xx in (cx, cx + cw - 1):
            if not (xx == cx and yy in (cy + 3, cy + 4)):
                m.put(*L.w(xx, yy), Z, FENCE_V)
    m.put(*L.w(cx + 3, cy + 2), Z, TROUGH)
    m.points["f2_herders_camp"] = (*L.w(x + 8, y + 9), Z)
    L.reserved |= {(xx, yy) for xx in range(x - 3, x + 22) for yy in range(y - 3, y + 18)}
    _sign(L, x + 9, y + 13, "The herders' camp. The herders follow the grazers up and down the steps all summer; "
                            "ask before you touch the stock.")


def _standing_stones(L, cx, cy):
    """A ring of standing stones on the Downs, with a horned skull on a cairn in the middle (not Floor 1's fire)."""
    m = L.m
    ring = blob(cx, cy, 8, 6, 19, wob=0.1)
    for (x, y) in ring:
        p = (*L.w(x, y), Z)
        m.clear_items(*p)
        m.ground[p] = L.rng.choice(GRASS)
        if L.rng.random() < 0.12 and (x, y) != (cx, cy):
            m.put(*p[:2], Z, L.rng.choice(S.FLOWERS))
    for i in range(10):
        a = 2 * math.pi * i / 10 + 0.2
        x, y = cx + int(round(6 * math.cos(a))), cy + int(round(4.5 * math.sin(a)))
        if i != 7:                                                     # the way in, from the path
            m.put(*L.w(x, y), Z, 2152 if i % 2 == 0 else 2263)
    m.put(*L.w(cx, cy), Z, 1783)
    m.put(*L.w(cx + 2, cy + 1), Z, SKULLS[0])
    m.points["f2_standing_stones"] = (*L.w(cx, cy - 2), Z)
    L.reserved |= {(x + a, y + b) for x, y in ring for a in (-2, -1, 0, 1, 2) for b in (-2, -1, 0, 1, 2)}
    _sign(L, cx - 3, cy - 7, "Ten old stones on the Downs. The herders say they were here before the steps were "
                             "climbed, and leave the grass inside uncut.")


def _downs_fold(L, x, y):
    """A shepherds' fold on the eastern Downs: a stone-walled pen half fallen, a lean-to and a lookout cairn."""
    m = L.m
    w, h = 12, 8
    _clear(L, x, y, w, h)
    ring = [(xx, y) for xx in range(x, x + w)] + [(x + w - 1, yy) for yy in range(y + 1, y + h)]
    ring += [(xx, y + h - 1) for xx in range(x + w - 2, x - 1, -1)] + [(x, yy) for yy in range(y + h - 2, y, -1)]
    gate = {(x + 8, y), (x + 9, y)}
    for i, t in enumerate(ring):
        if t not in gate and (i % 7) != 3:
            m.put(*L.w(*t), Z, 1822)
    for dx, dy, i in ((5, 3, TROUGH), (8, 2, STRAW), (2, 2, 2523)):
        m.put(*L.w(x + dx, y + dy), Z, i)
    m.points["f2_downs_fold"] = (*L.w(x + 5, y + 5), Z)
    L.reserved |= {(xx, yy) for xx in range(x - 3, x + w + 3) for yy in range(y - 3, y + h + 3)}
    _sign(L, x + 11, y - 2, "A shepherds' fold. From here the herders watch the grazers on the Downs, and the "
                               "Downs watch the cliff.")


def _lake_jetty(L):
    """A plank jetty into the lake where the herders' track reaches its south shore."""
    m = L.m
    tip = None
    for y in range(175, 120, -1):
        if (246, y) in L.water:
            tip = y
            break
    if tip is None:
        return
    for k in range(0, 4):
        p = (*L.w(246, tip - k), Z)
        if m.ground.get(p) in WATERS:
            m.ground[p] = 408
    m.points["f2_lake_jetty"] = (*L.w(246, tip - 2), Z)
    m.points["f2_lake"] = (*L.w(246, tip + 1), Z)                     # fishing from the shore by the jetty


# ------------------------------------------------------------------------------------------------- the cliffs
def _cliffs(L):
    """The rock nobody walks on: the second cliff along the Mesas' foot, the first cliff along the Downs' edge, the
    cliff under Highrest's terrace, the rim round the whole plateau, and a few tors breaking up the open land."""
    tx, ty, tw, th = L.ctx["town_rect"]
    tl, tr, tb = tx - L.X0, tx - L.X0 + tw - 1, ty - L.Y0 + th - 1
    # the second cliff: the Mesas stand behind it
    dip = lambda x: 5 * max(0.0, min(1.0, (x - 45) / 15.0)) * max(0.0, min(1.0, (145 - x) / 15.0))
    second = _band(0, 238, lambda x: 112 + dip(x) + wave(x, 5, (3.0, 19), (1.6, 6.5)),
                   lambda x: 6 + wave(x, 6, (2.2, 13), (1.0, 4.1)), 41)
    # the first cliff: where the road's south verge drops to the Downs (west and east of the terrace) ...
    first = set()
    for x in list(range(0, 50)) + list(range(250, 300)):
        ys = [y for y in range(225, 265) if (*L.w(x, y), Z) in L.m.road_tiles]
        top = (max(ys) if ys else 246) + 4 + int(round(wave(x, 7, (1.2, 5.3))))
        first |= {(x, y) for y in range(top, top + 6 + int(round(wave(x, 8, (2.0, 9.0)))))}
    # ... and round the terrace: down both sides and under Highrest to the plateau's edge
    for x in range(tl - 9, tr + 10):
        first |= {(x, y) for y in range(tb + 3 + int(round(wave(x, 9, (1.5, 7)))), 300)}
    for y in range(240, 300):
        for side, xs in ((0, range(tl - 9, tl - 2)), (1, range(tr + 3, tr + 10))):
            off = int(round(wave(y, 10 + side, (1.4, 6.1))))
            first |= {(x + off, y) for x in xs}
    rim = _rim_cells(L)
    tors = set()
    for (cx, cy, rx, ry, sd) in ((112, 196, 6, 4, 1), (25, 105, 6, 4, 3), (40, 140, 5, 3, 4)):
        tors |= fblob(cx, cy, rx, ry, sd, 0.4)
    L.tors = set()
    for cells, name in ((second, "second"), (first, "first"), (rim, "rim"), (tors, "tors")):
        cells = L.free(cells, gap=2)
        cells = _smooth(cells, L)
        L.raise_cells(cells, _rock_ground(name, cells))
        if name == "tors":
            L.tors = cells


def _smooth(cells, L):
    """Drop slivers: tiles with fewer than three raised neighbours (a lone spike of rock looks like a mistake)."""
    for _ in range(2):
        cells = {c for c in cells if sum((c[0] + a, c[1] + b) in cells for a, b in D8) >= 3}
    return cells


def _rock_ground(name, cells):
    """Rock tops seen from below: grey rock soil with grass in the hollows (more grass on the green Downs side),
    outlines softened."""
    t = {"first": 0.5, "tors": 0.72}.get(name, 0.6)
    grass = soften({c for c in cells if fbm(c[0], c[1], 50 + len(name), 10.0) > t}, 2) & set(cells)
    return lambda x, y: GRASS if (x, y) in grass else ROCKSOIL


def _seal_walkable(L):
    """Raised land a player can reach must never step onto rock nobody should walk on: where they touch, the rock
    side carries a blocking boulder (as Floor 1's mountain tops do)."""
    m = L.m
    walk = set().union(*L.walk_hills.values())
    for (x, y) in L.rock:
        if any((x + a, y + b) in walk for a, b in D8):
            p = (*L.w(x, y), UP)
            m.clear_items(*p)
            m.put(*p[:2], UP, L.rng.choice(BLOCK_ROCKS))


# ------------------------------------------------------------------------------------------------- dressing
def _dress_tops(L):
    """The raised tops: seen from below, so never bare. Rock tops get scrub, stones and a few firs; the mesas a player
    climbs get stones and dry scrub, never in front of a ramp, sign or point."""
    m = L.m
    rng = random.Random(2209)
    ramp_land = {(x + i, y + (-1 if f == "n" else 1) + d) for x, y, f, _h in L.ramps for i in (0, 1)
                 for d in (-1, 0, 1)}
    near_pts = {(x - L.X0 + a, y - L.Y0 + b) for (x, y, z) in m.points.values() if z == UP
                for a in range(-2, 3) for b in range(-2, 3)}
    bridge_land = set()
    if getattr(L, "bridge", None):
        xw, xe, by = L.bridge
        bridge_land = {(x, by + d) for x in range(xw - 3, xe + 4) for d in (-1, 0, 1)}
    for (x, y) in L.rock:
        p = (*L.w(x, y), UP)
        if m.items.get(p):
            continue
        n = S.noise(x * 1.1, y * 1.1, 61)
        r = rng.random()
        if n > 0.6 and r < 0.18:
            m.put(*p[:2], UP, rng.choice(S.TREES_FIR + S.BUSHES))
        elif r < (0.16 if (x, y) in L.tors else 0.07):
            m.put(*p[:2], UP, rng.choice(S.STONES + S.FERNS + ([1822] if (x, y) in L.tors else [])))
    import wilds
    block = wilds.blockers()
    walk = set().union(*L.walk_hills.values())
    edge_ok = lambda x, y: all((x + a, y + b) in walk for a, b in D8)
    for (x, y) in walk:
        p = (*L.w(x, y), UP)
        if m.items.get(p) or (x, y) in ramp_land or (x, y) in near_pts or (x, y) in bridge_land:
            continue
        if m.ground.get(p) in WATERS:
            continue
        scrub = fbm(x, y, 62, 7.0)
        stony = fbm(x, y, 63, 8.0)
        r = rng.random()
        lone = edge_ok(x, y) and not any(i in block for a, b in D8 for i, _a in m.items.get((p[0] + a, p[1] + b, UP), []))
        if scrub > 0.6 and r < 0.22 and lone:
            m.put(*p[:2], UP, rng.choice(S.BUSHES * 2 + S.TREES_DEAD + S.FERNS[:1]))
        elif stony > 0.6 and r < 0.26:
            m.put(*p[:2], UP, rng.choice(S.STONES * 2 + ([1822, 1783] if lone else [])))
        elif r < 0.05:
            m.put(*p[:2], UP, rng.choice(S.STONES + SKULLS[:2] + [3674]))


def _land_busy(L):
    """Open-land tiles where nothing natural may stand: roads and paths (2 round), buildings and placed things (2),
    named points and spawns."""
    import country
    busy = {(x - L.X0, y - L.Y0) for (x, y) in country._busy(L.m, Z)}
    for x, y in L.paths:
        busy |= {(x + a, y + b) for a in (-1, 0, 1) for b in (-1, 0, 1)}
    return busy


def _open(L, x, y):
    """A tile of the open land: on the floor, not in a ground, the town or the tower part."""
    return (x, y) not in L.reserved_places


FINDS = {   # Floor 2's own small finds on the open land, each with a line worth reading
    "cairn": "A climber's cairn. Every stone was carried up from the Downs; add one if you have climbed this far.",
    "hut": "A herder's shelter, for nights the herd will not come down. Someone left the fire laid.",
    "cart": "A wool cart with a broken axle. The herders will be back for it when the weather turns.",
    "grave": "A grave on the high ground, facing the Spire. The marker says only: 'He went up first.'",
    "wall": "An old dry-stone wall, longer than any fold needs. The herders say it once kept something out.",
    "lookout": "A bench where the herders sit to count the stock. From here you can see three steps of the plateau.",
}


def _find(L, kind, x, y, rng):
    """One small find in the 9 x 7 box at local x, y. Returns the local spot for its sign."""
    import country
    m = L.m
    wx, wy = L.w(x, y)
    if kind in ("cairn", "hut", "cart"):
        sx, sy = country._find(m, kind, wx, wy, Z, rng)
        return sx - L.X0, sy - L.Y0
    if kind == "grave":
        S.patch(m, wx + 4, wy + 3, 2, 1, Z, "dirt", wobble=0.4)
        m.put(wx + 4, wy + 2, Z, 2264)
        m.put(wx + 3, wy + 3, Z, S.STONES[0])
        m.put(wx + 5, wy + 3, Z, rng.choice(S.FLOWERS))
        return x + 6, y + 4
    if kind == "wall":
        k = rng.choice((0, 1))
        for i in range(-6, 15):
            tx, ty = (x + i, y + 3 + int(round(1.4 * math.sin(i / 3.0)))) if k == 0 else \
                     (x + 4 + int(round(1.4 * math.sin(i / 3.0))), y + i)
            if i % 7 != 4 and (*L.w(tx, ty), Z) in m.ground and not m.items.get((*L.w(tx, ty), Z)):
                m.put(*L.w(tx, ty), Z, 1822)
        return (x + 1, y + 6) if k == 0 else (x + 7, y + 1)
    # lookout: a bench under a lone wind-bent tree
    m.put(wx + 4, wy + 2, Z, rng.choice(S.TREES_BROAD[:2]))
    m.put(wx + 4, wy + 4, Z, BENCH)
    m.put(wx + 6, wy + 4, Z, rng.choice(S.FLOWERS))
    return x + 2, y + 4


def _finds(L, busy):
    """Small finds spread over the open Shelf and Downs (scanned on a grid, far from each other and from every place)."""
    import country
    m = L.m
    rng = random.Random(2213)
    kinds = list(FINDS)
    order = [(x, y) for y in range(8, 290, 6) for x in range(8, 290, 6)]
    rng.shuffle(order)
    placed = []
    for x, y in order:
        if step_of(x, y) == "mesas" or any(abs(x - a) < 26 and abs(y - b) < 26 for a, b in placed):
            continue
        box = [(x + a, y + b) for a in range(-3, 12) for b in range(-3, 10)]
        if any(c in busy or c in L.reserved_places or c in L.reserved for c in box):
            continue
        if not all(m.ground.get((*L.w(*c), Z)) in S.GRASS_IDS and not m.items.get((*L.w(*c), Z)) and
                   (*L.w(*c), UP) not in m.ground for c in box):
            continue
        kind = kinds[len(placed) % len(kinds)]
        sx, sy = _find(L, kind, x, y, rng)
        sp = (*L.w(sx, sy), Z)
        if sp in m.ground and not m.items.get(sp) and m.ground[sp] not in WATERS:
            m.sign(*sp, FINDS[kind])
        placed.append((x, y))
        L.reserved |= set(box)
    L.finds = placed
    return placed


def _dress_land(L):
    """The open land between the places, by step, in natural clumps (layered noise). Shelf: fir copses with broadleaf at
    their edges, scrub, boulder fields, flowers. Downs: broad trees in twos and threes, bushes, flower meadows. Mesas:
    dead trees, scrub, boulders and bone fields. Solid things only where the eight tiles round them are open, never on
    water, rock, a road, a path or round a building; then Floor 2's small finds."""
    m = L.m
    rng = random.Random(2210)
    L.reserved_places = _places(L)
    busy = _land_busy(L)
    _finds(L, busy)
    busy = _land_busy(L)
    for ly in range(300):
        for lx in range(300):
            if (lx, ly) in busy or (lx, ly) in L.reserved_places:
                continue
            p = (*L.w(lx, ly), Z)
            g = m.ground.get(p)
            if g is None or g in WATERS or g == MOUNTAIN or g == 408 or m.items.get(p) or p in m.road_tiles:
                continue
            if (*L.w(lx, ly), UP) in m.ground:
                continue
            if g not in S.GRASS_IDS and g not in DRIED + GRAVEL + DIRT:
                continue
            st = step_of(lx, ly)
            wood = fbm(lx, ly, 71, 16.0)
            scrub = fbm(lx, ly, 72, 9.0)
            stony = fbm(lx, ly, 73, 12.0)
            bloom = fbm(lx, ly, 74, 7.0)
            r = rng.random()
            solid_ok = all((lx + a, ly + b) not in busy and not m.items.get((*L.w(lx + a, ly + b), Z))
                           for a, b in D8)
            pick = None
            if st == "shelf":
                if wood > 0.6 and r < 0.5 and solid_ok:
                    pick = S.TREES_FIR * 3 + S.TREES_BROAD if wood > 0.65 else S.TREES_BROAD + S.BUSHES
                elif scrub > 0.62 and r < 0.2 and solid_ok:
                    pick = S.BUSHES + S.FERNS[:1]
                elif stony > 0.7 and r < 0.10:
                    pick = S.STONES + ([1783] if solid_ok else [])
                elif bloom > 0.62 and r < 0.16:
                    pick = S.FLOWERS + S.FERNS[:1]
                elif r < 0.02:
                    pick = S.STONES + S.FLOWERS
            elif st == "downs":
                if wood > 0.65 and r < 0.3 and solid_ok:
                    pick = S.TREES_BROAD + S.BUSHES
                elif scrub > 0.6 and r < 0.16 and solid_ok:
                    pick = S.BUSHES
                elif bloom > 0.52 and r < 0.26:
                    pick = S.FLOWERS
                elif r < 0.02:
                    pick = S.STONES + S.FERNS[:1]
            else:
                if wood > 0.66 and r < 0.18 and solid_ok:
                    pick = S.TREES_DEAD + S.BUSHES
                elif stony > 0.66 and r < 0.12:
                    pick = S.STONES + ([1783, 1822] if solid_ok else [])
                elif scrub > 0.7 and r < 0.08 and solid_ok:
                    pick = BONES_TIPS + BONES_LONG
                elif r < 0.035:
                    pick = S.STONES + SKULLS[:2] + [3674]
            if pick:
                m.put(*p[:2], Z, rng.choice(pick))
    # bone fields in the Mesas' lowland: wherever a stretch of it is open, one every 30 tiles or so
    placed = []
    for (cx, cy) in [(x, y) for y in range(10, 125, 5) for x in range(8, 292, 5)]:
        if step_of(cx, cy) != "mesas" or any(abs(cx - a) < 30 and abs(cy - b) < 26 for a, b in placed):
            continue
        cells = {c for c in fblob(cx, cy, 6, 5, cx + cy, 0.3) if c not in busy and c not in L.reserved_places
                 and c not in L.reserved and (*L.w(*c), Z) in m.ground
                 and m.ground[(*L.w(*c), Z)] not in WATERS | {MOUNTAIN} and (*L.w(*c), UP) not in m.ground}
        if len(cells) < 80:
            continue
        _bone_field(L, cells, cx, cy, 6, Z, seed=cx * 3 + cy)
        placed.append((cx, cy))


def _places(L):
    """Local tiles that are places of their own (grounds, town, tower part, apex) with a 2-tile margin: the open-land
    dressing and the bare-land pass leave them to their own tasks."""
    X0, Y0 = L.X0, L.Y0
    res = set()
    for gx, gy, gw, gh in L.ctx.get("grounds", []):
        res |= {(x, y) for x in range(gx - X0 - 2, gx - X0 + gw + 2) for y in range(gy - Y0 - 2, gy - Y0 + gh + 2)}
    tx, ty, tw, th = L.ctx["town_rect"]
    res |= {(x, y) for x in range(tx - X0 - 1, tx - X0 + tw + 1) for y in range(ty - Y0 - 1, ty - Y0 + th + 1)}
    for tier, a, b, w, h, z in L.ctx.get("zones", []):
        if z in (None, Z) and tier in ("bossroom", "deadzone", "contested"):
            res |= {(x, y) for x in range(a - X0, a - X0 + w) for y in range(b - Y0, b - Y0 + h)}
    for sl in getattr(L.m, "seals", []):
        if sl.get("floor") == L.ctx["n"]:
            x0, y0, x1, y1 = sl["box"]
            res |= {(x - X0, y - Y0) for (x, y, z), lst in L.m.items.items()
                    if z == Z and x0 <= x <= x1 and y0 <= y <= y1}
    return res


def _shores(L):
    """Reeds along some of the river and lake banks (never on a path or in front of the jetty)."""
    m = L.m
    rng = random.Random(2211)
    busy = _land_busy(L)
    for (x, y) in sorted(L.water):
        for a, b in D4:
            q = (x + a, y + b)
            p = (*L.w(*q), Z)
            if q in L.water or q in busy or m.items.get(p) or m.ground.get(p) not in S.GRASS_IDS | set(DRIED):
                continue
            if (*L.w(*q), UP) in m.ground:
                continue
            if rng.random() < 0.12:
                m.put(*p[:2], Z, rng.choice(REEDS))


# ------------------------------------------------------------------------------------------------- after everything
def secret_spot_ok(ctx, p):
    """A secret's trigger tile must be open land a player can stand on: not rock, water, a raised top, a path's edge
    or a landmark."""
    m = ctx["m"]
    g = m.ground.get(p)
    if g is None or g == MOUNTAIN or g in WATERS or (p[0], p[1], UP) in m.ground:
        return False
    import wilds
    block = wilds.blockers()
    return not any(i in block for i, _a in m.items.get(p, []))


def finish(ctx):
    """Last of all: any stretch of the open land the finished-place checker still finds bare (wider than a screen)
    gets wild flowers, loose stones and ferns, all walkable, and a shrub where it stands clear of every path."""
    import finished_check as FC
    L = ctx["land"]
    m = L.m
    rng = random.Random(2212)
    busy = _land_busy(L)
    box = (L.X0, L.Y0, L.X0 + 300, L.Y0 + 300)
    walkable = S.FLOWERS + S.STONES + [3737, 3674]
    for z in (Z, UP):
        for f in FC.bare_stretches(m, box, levels=[z]):
            x1, y1, x2, y2 = f["box"]
            for y in range(y1, y2 + 1):
                for x in range(x1, x2 + 1):
                    lx, ly = x - L.X0, y - L.Y0
                    p = (x, y, z)
                    if z == Z and (lx, ly) in L.reserved_places:
                        continue
                    if p not in m.ground or m.items.get(p) or p in m.road_tiles or m.ground[p] in WATERS:
                        continue
                    if z == Z and (x, y, UP) in m.ground:
                        continue
                    v = S.noise(x * 1.6, y * 1.6, x1 + y1)
                    if v > 0.55 and rng.random() < 0.35:
                        m.put(x, y, z, rng.choice(walkable))
                    elif v > 0.7 and (lx, ly) not in busy and rng.random() < 0.05 and z == Z:
                        m.put(x, y, z, rng.choice(S.BUSHES))
                    elif rng.random() < 0.035:
                        m.put(x, y, z, rng.choice(walkable))
    # the Roost's stone floor (the apex box, rebuilt by HL4): the old scatter grew firs on the stone; instead it is
    # strewn with what a wyrm leaves, all walkable, clear of the spawns and the rope
    import country
    clear = {(x, y) for (x, y) in country._busy(m, Z)}
    for tier, a, b, w, h, z in ctx.get("zones", []):
        if tier != "contested" or z != Z:
            continue
        for y in range(b, b + h):
            for x in range(a, a + w):
                p = (x, y, Z)
                if m.ground.get(p) == 416 and not m.items.get(p) and (x, y) not in clear and rng.random() < 0.05:
                    m.put(x, y, Z, rng.choice(SKULLS + S.STONES))


def walk_check(m, home):
    """Every landmark can be walked to from Highrest's temple (up the ramps and over the rope bridge), and no tile of
    the rock nobody should stand on can. Returns a list of problems."""
    import wilds
    L = getattr(m, "highlands", None)
    if L is None:
        return []
    block = wilds.blockers()
    links, gone = {}, []
    for x, y, f, _h in L.ramps:
        wx, wy = L.w(x, y)
        dy = -1 if f == "n" else 1
        slope = 1956 if f == "n" else 1954                 # the ramp itself must have come through Map.finish (2026-12-23)
        lost = [q for q in ((wx, wy, Z), (wx + 1, wy, Z)) if not any(i == slope for i, _a in m.items.get(q, []))]
        if lost:
            gone.append(f"Floor 2 land: the ramp at {lost[0]} is not on the finished map")
            continue
        links[(wx, wy, Z)] = (wx, wy + dy, UP)
        links[(wx + 1, wy, Z)] = (wx + 1, wy + dy, UP)
        links[(wx, wy, UP)] = (wx, wy - dy, Z)
        links[(wx + 1, wy, UP)] = (wx + 1, wy - dy, Z)
    box = (L.X0, L.Y0, L.X0 + 300, L.Y0 + 300)
    seen, todo = {home}, [home]
    while todo:
        x, y, z = todo.pop()
        nxt = [(x + a, y + b, z) for a, b in D8]
        if (x, y, z) in links:
            nxt.append(links[(x, y, z)])
        for q in nxt:
            if q in seen or not (box[0] <= q[0] < box[2] and box[1] <= q[1] < box[3]):
                continue
            if wilds.walkable(m, q, block) or q in links:
                seen.add(q)
                todo.append(q)
    problems = list(gone)
    for name in ("f2_waystation", "f2_bone_chime", "f2_falls_lip", "f2_rope_bridge", "f2_scorched_hollow",
                 "f2_waterfall_pool", "f2_barn", "f2_herders_camp", "f2_standing_stones", "f2_downs_fold",
                 "f2_lake_jetty"):
        pt = m.points.get(name)
        if pt is None:
            problems.append(f"Floor 2 land: {name} was not built")
            continue
        near = {(pt[0] + a, pt[1] + b, pt[2]) for a in range(-2, 3) for b in range(-2, 3)}
        if not near & seen:
            problems.append(f"Floor 2 land: {name} cannot be walked to from the temple")
    up = [(x, y) for (x, y) in L.rock if (*L.w(x, y), UP) in seen]
    if up:
        problems.append(f"Floor 2 land: the rock top can be walked on at {sorted(up)[:3]} (local)")
    return problems
