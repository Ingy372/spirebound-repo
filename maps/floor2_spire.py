"""Floor 2's tower part (roadmap HL4, plan docs/superpowers/specs/2026-12-07-floor2-plan.md section 6): the Pass, the
labyrinth inside the Spire's foot, the Crowned Aurochs's hall and the apex (the Mesa Wyrm's Roost). Plugged in through
the "tower" hook of maps/layout_floor.py: build(ctx) sets every point the server reads (f2_field_spawn, f2_pass_arena,
f2_gate_pass_1/2, f2_lab*, f2_boss_*, f2_gate_next, stair_floor3_src, f2_apex*), the seal and the zones.

What each place is for (function first), and how it differs from Floor 1's:
  the Pass        a cut through raised rock (not a walled box): a quiet canyon from the road, then the Horn Brute's
                  basin, with a rock spur, a broken wall stub, a dead tree and a boulder to bait its charge into (a
                  charge that ends in something solid dazes it) and room for a party to stand apart for its stamp.
                  North of it the walled lane through the rock to the tower door, sealed by two boulders.
  the labyrinth   the Spire's foot, roofed, three levels joined by real stairs (no teleports). Not a cell maze: a
                  plan of rooms and passages, each level its own idea. z 7 the Byre (drove-ways, stalls, a dipping
                  yard, a hay store, a branding room, a fallen loft), z 6 the Hornguard's quarters (a ring round
                  the mess hall: barracks, kitchen, armoury, chapel of the Horn, a collapsed wing), z 5 the Bone
                  Halls (a winding processional past burial niches, a pillared hall of horns, an ossuary, a crypt, a
                  cistern, the bone pit). A guard room at every stair for the Hornguard pair (scripts/spirebound/
                  floor2_wilds.lua puts them 2-3 steps from the f2_lab* points); dead ends hold something.
  the hall        the Crowned Aurochs's hall at z 4: six bone pillars that cut a charge short, bands of trampled
                  earth across the tiles for the stampedes, a pale dais before the sealed stair to Floor 3 (the
                  stair chamber behind the boulder exactly as before), an antechamber with the stair up from z 5.
  the Roost       the tallest mesa, two levels high: an easy outer shelf (z 6) of lone wyrmlings, the packed nest on
                  the summit (z 5), a stair down a crevice hidden behind rocks on the shelf into a big cave inside the
                  mesa (z 7, dungeon.cave + dungeon.blob, a plan of its own), and below the cave, behind a crack, the
                  Brood Cellar (z 8): a built side dungeon full of easier, denser monsters.
Uses its own random numbers. Coordinates are tiles from Floor 2's corner (X0, Y0).
"""
import math
import random

import dungeon as DG
import scenery as S
import spire_foot as SF
import wilds
from floor1_plan import G, spawn_time

Z = 7
FLOOR = 2

# ---- grounds
STONE, GREY, BORDER, DIAMOND, GOLD, WHITE, BLACK = 416, 429, 430, 417, 418, 409, 410
PLANKS, COBBLE, GRAVEL, EARTH, DIRT, MUD, SAND, DRIED = 408, 870, 4584, 280, 103, 17238, 104, 970
ROCKSOIL = [4394, 4395]
CAVE = [351, 352, 353, 354, 355]
SCORCH = 6388
VOID = 101                                   # the dark earth inside the masonry and under the mesa
WATER = 4597
MOUNTAIN = 1128

# ---- things (blocking ones are checked against the appearances file when placed)
TROUGH, CART, FENCE_H, FENCE_V = 2524, 5543, 17233, 17232
BONE_TOTEM, BONE_TOTEM_2 = 6972, 6973
BONE_TOTEM_LIT = 7059                         # the same pillar of skulls with candles burning on it (light 7, solid)
SKULLS = [6970, 6974, 6975, 6976, 6977]                         # horned skulls, walkable
BONE_HEAP, BONE_PILES = 10336, [10434, 10435, 10436, 10437]     # solid
SPINES = [11188, 11189, 11190, 11191, 11192]                    # solid
OLD_BONES = [4254, 4271, 4276, 4280, 6407, 6408, 7577]           # walkable
RIBS = [6394, 6395, 6397, 6398, 6402]                           # giant ribs, solid
RIB_TIPS = [6415, 6416, 6417, 6418, 6421]                       # solid
PLANKS_LOOSE = [2171, 2172, 2173, 2174, 2175, 2176]              # fallen beams, solid
LOGS = [25362, 25363, 25364]                                    # walkable
STUMPS = [7957, 7960]
HIDES = [22462, 22463, 22470]
SPEAR_FENCE = [2181, 2182, 2183]
COAL = 593
GRATE = 435
ALTAR = 3515
STONES = S.STONES
DEAD_TREES = S.TREES_DEAD
BOULDER_BIG = 1783
ROCKS = [1843, 1851, 1853]

D8 = [(-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1)]

# =====================================================================================================================
# the labyrinth: the Spire's foot. Footprint (local) and one plan per level: rooms carved out of solid masonry
# (letter, c0, r0, c1, r1) in tower cells; what is not carved is wall (where it faces a room) or dark masonry.
TOWER = (120, 7, 61, 40)                     # x, y, w, h (local): x 2120-2180, y 1007-1046
STAIR_A, STAIR_B, STAIR_C = (52, 2), (4, 2), (30, 32)   # z7->z6, z6->z5, z5->z4 (tower cells; the stair is south of
                                                         # its alcove, you walk onto it going north)
GATE_COL = 36                                 # the tower door (and the lane) at tower columns 36-37

Z7_ROOMS = [
    # the Muster hall (quiet: the party gathers here) and its gate
    ("e", 27, 32, 46, 38), ("e", 36, 39, 37, 39),
    # the west drove and its stalls
    ("d", 26, 35, 26, 36), ("d", 4, 35, 25, 36),
    *[("p", c, 32, c + 2, 34) for c in (6, 10, 14, 18, 22)],
    *[("p", c, 37, c + 2, 38) for c in (6, 10, 14, 18, 22)],
    ("d", 2, 12, 4, 36),
    # the fallen hay loft (north-west) and the feed store, the tack room
    ("k", 2, 1, 15, 11), ("k", 16, 5, 20, 7),
    ("s", 21, 1, 33, 11), ("s", 34, 4, 34, 5), ("t", 35, 1, 42, 8), ("t", 43, 4, 44, 5),
    # the first guard room (the stair up)
    ("g", 45, 1, 59, 9),
    # the east drove and the dipping yard
    ("d", 55, 10, 56, 10), ("d", 54, 11, 57, 28), ("d", 55, 29, 56, 29),
    ("d", 47, 35, 47, 36), ("w", 48, 30, 59, 38),
    # the sorting race through the middle, its dead ends and side rooms
    ("r", 26, 12, 27, 15), ("r", 5, 16, 27, 17), ("r", 17, 18, 18, 26), ("r", 17, 25, 40, 26), ("r", 39, 14, 40, 24),
    ("r", 41, 14, 53, 15),
    ("r", 5, 20, 14, 21),                     # dead end: a climber who did not make it
    ("p", 5, 27, 12, 29),                     # dead end: the calf pen
    ("b", 21, 19, 30, 23), ("b", 19, 21, 20, 22),   # the branding room
    ("h", 42, 17, 52, 23), ("h", 41, 20, 41, 21),   # the hay store
    ("u", 44, 25, 52, 27), ("u", 53, 26, 53, 27),   # dead end: the old drain
    ("u", 28, 27, 34, 29),                    # the sluice nook off the race
]
Z6_ROOMS = [
    ("g", 45, 1, 59, 9), ("c", 49, 10, 50, 11),
    ("c", 8, 12, 52, 13), ("c", 8, 28, 52, 29), ("c", 8, 12, 9, 29), ("c", 51, 12, 52, 29),
    ("m", 13, 16, 47, 25), ("m", 29, 14, 31, 15), ("m", 29, 26, 31, 27),
    ("B", 11, 1, 26, 10), ("B", 17, 11, 18, 11),
    ("k", 28, 1, 43, 10), ("k", 35, 11, 36, 11),
    ("g", 1, 1, 7, 10), ("c", 3, 11, 4, 11), ("c", 3, 12, 7, 13),
    ("a", 1, 15, 6, 26), ("a", 7, 19, 7, 20),
    ("l", 2, 31, 10, 38), ("l", 8, 30, 9, 30),
    ("h", 13, 31, 30, 38), ("h", 21, 30, 22, 30),
    ("x", 33, 31, 47, 38), ("x", 39, 30, 40, 30),
    ("o", 50, 31, 59, 38), ("o", 51, 30, 52, 30),
    ("f", 55, 13, 59, 27), ("f", 53, 19, 54, 20),
]
Z5_ROOMS = [
    ("g", 1, 1, 7, 10), ("q", 8, 5, 8, 6),
    ("q", 9, 4, 52, 6), ("q", 50, 4, 52, 17), ("q", 10, 15, 52, 17), ("q", 10, 15, 12, 26), ("q", 10, 24, 44, 26),
    *[("n", c, 1, c + 2, 3) for c in (12, 18, 24, 30, 36, 42)],
    ("H", 14, 8, 46, 12), ("H", 20, 7, 21, 7), ("H", 40, 13, 41, 14),
    ("o", 14, 19, 30, 22), ("o", 21, 18, 22, 18), ("o", 16, 23, 17, 23),
    ("x", 33, 19, 47, 22), ("x", 40, 18, 40, 18),
    ("R", 55, 4, 59, 20), ("R", 53, 10, 54, 11),
    ("y", 1, 12, 7, 23), ("y", 8, 18, 9, 19),
    ("w", 1, 29, 20, 38), ("w", 11, 27, 12, 28),
    ("g", 24, 29, 38, 37), ("g", 30, 27, 31, 28),
    ("p", 42, 29, 59, 38), ("p", 43, 27, 44, 28),
]
# z 4: the hall (walls at tower columns 15-44, rows 3-26), the stair chamber behind its north wall, the antechamber
HALL = (15, 3, 44, 26)
Z4_ROOMS = [
    ("F", 16, 6, 43, 25),                     # the hall floor (f2_boss_nw .. f2_boss_se round it)
    ("C", 26, 4, 34, 4), ("C", 30, 5, 30, 5),  # the stair chamber and the gate (the boulder stands on row 5)
    ("A", 21, 27, 39, 33), ("A", 30, 26, 31, 26),   # the antechamber and its way into the hall
]
GROUNDS = {
    7: dict(e=[GREY], d=[COBBLE], p=[DIRT], k=CAVE, s=[PLANKS], t=[PLANKS], g=[GREY], w=[STONE], r=[EARTH],
            b=[STONE], h=[PLANKS], u=[STONE]),
    6: dict(g=[GREY], c=[STONE], m=[PLANKS], B=[PLANKS], k=[GREY], a=[GREY], l=[STONE], h=[DIAMOND], x=CAVE,
            o=[PLANKS], f=[PLANKS]),
    5: dict(g=[GREY], q=[BLACK], n=CAVE, H=[DIAMOND], o=CAVE, x=CAVE, R=[GOLD], y=[BLACK], w=[STONE], p=ROCKSOIL),
    4: dict(F=[GREY], C=[DIAMOND], A=[GREY]),
}
WALL_STYLE = "sand"                           # sandstone, not Floor 1's grey stone

CARVINGS = [
    "Scratched into the stone: 'They kept beasts down here before they kept us. Listen at night: the stalls still stamp.'",
    "A tally of horns cut into the wall, row on row. Someone has crossed out the last row.",
    "'The Hornguard do not sleep at their posts. They do not sleep at all.'",
    "Carved low, by someone sitting: 'Count the stairs, not the turns. Three up, then the Crown.'",
    "'The bulls go round in packs. Make them come to the doorway, never go to them.'",
    "An arrow cut in the stone, pointing back down. Under it: 'Rest first.'",
]

# =====================================================================================================================
# the Pass (local): the Horn Brute's basin, the lane north to the tower door, the canyon south to the road
ARENA = (156, 66, 12.6, 10.6)                 # centre x, y and radii
GATE_Y = 54                                   # the boulders (columns 156-157)
CANYON = [(150, 91), (150, 87), (152, 84), (155, 81), (156, 77)]

# the Roost (local)
ROOST_BOX = (8, 8, 61, 63)                    # x, y, w, h: everything of the Roost stays inside (x 2008-2068)
SHELF = (38, 39, 26.0, 27.0)
SUMMIT = (35, 36, 11.0, 10.0)
CELLAR = (20, 20, 34, 24)                     # the Brood Cellar (z 8): x, y, w, h (local)
CELLAR_ROOMS = [
    ("s", 14, 17, 19, 22),                    # the stair room
    ("c", 16, 2, 17, 16),                     # the spine
    ("h", 3, 2, 14, 9), ("h", 15, 5, 15, 6),  # the hatchery
    ("n", 3, 12, 13, 20), ("n", 14, 15, 15, 16),   # the strider den
    ("v", 19, 2, 31, 9), ("v", 18, 4, 18, 5),       # the climbers' cache (dead end)
    ("t", 20, 12, 31, 21), ("t", 18, 15, 19, 16),   # the fallen tunnel
]
CELLAR_STAIR = (16, 19)


# ------------------------------------------------------------------------------------------------------ helpers
def _wob(t, seed, *parts):
    return sum(a * math.sin(t / p + seed * (i + 1) * 1.37) for i, (a, p) in enumerate(parts))


def _hash(ix, iy, seed):
    h = (ix * 374761393 + iy * 668265263 + seed * 2246822519) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return (h ^ (h >> 16)) / 4294967295.0


def _vn(x, y, seed, scale):
    fx, fy = x / scale, y / scale
    ix, iy = math.floor(fx), math.floor(fy)
    tx, ty = fx - ix, fy - iy
    tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
    a, b = _hash(ix, iy, seed), _hash(ix + 1, iy, seed)
    c, d = _hash(ix, iy + 1, seed), _hash(ix + 1, iy + 1, seed)
    return (a + (b - a) * tx) * (1 - ty) + (c + (d - c) * tx) * ty


def _fbm(x, y, seed, scale=8.0):
    """Patches with frayed edges, in every direction alike: 0..1."""
    return 0.6 * _vn(x, y, seed, scale) + 0.28 * _vn(x, y, seed + 5, scale / 2.7) + 0.12 * _vn(x, y, seed + 9, scale / 6)


def _noisy_ellipse(cx, cy, rx, ry, seed, amp=0.12):
    out = set()
    for y in range(int(cy - ry * 1.3) - 1, int(cy + ry * 1.3) + 2):
        for x in range(int(cx - rx * 1.3) - 1, int(cx + rx * 1.3) + 2):
            a = math.atan2((y - cy) / ry, (x - cx) / rx)
            r = 1 + amp * (math.sin(a * 3 + seed) * 0.6 + math.sin(a * 5 + seed * 2.3) * 0.3 + math.sin(a * 9 + seed * 0.7) * 0.25)
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= r * r:
                out.add((x, y))
    return out


def _erode(cells, k=1):
    out = set(cells)
    for _ in range(k):
        out = {(x, y) for (x, y) in out if all((x + a, y + b) in out for a, b in D8)}
    return out


def _smooth(cells, keep=()):
    """Drop rock bits that stick out one tile and fill one-tile notches (a natural outline, never ragged)."""
    cells = set(cells)
    for _ in range(2):
        add = {(x, y) for x, y in {(x + a, y + b) for x, y in cells for a, b in D8} - cells
               if sum((x + a, y + b) in cells for a, b in D8) >= 6}
        drop = {(x, y) for x, y in cells if sum((x + a, y + b) in cells for a, b in D8) <= 2}
        cells = (cells | add) - drop - set(keep)
    return cells


class Dress:
    """Places things on one level so that nothing is ever closed off: a solid thing only goes where the free tiles
    round it stay joined to each other (so every way through stays open), never on a kept tile."""

    def __init__(self, m, z, keep=(), rng=None):
        self.m, self.z = m, z
        self.keep = set(keep)
        self.rng = rng or random.Random(z)
        self.block = wilds.blockers()

    def walk(self, x, y):
        p = (x, y, self.z)
        g = self.m.ground.get(p)
        if g is None or g in self.block or g in (VOID, MOUNTAIN, WATER):
            return False
        return not any(i in self.block for i, _a in self.m.items.get(p, []))

    def free(self, x, y):
        p = (x, y, self.z)
        g = self.m.ground.get(p)
        return g is not None and g not in (VOID, MOUNTAIN, WATER, 413, 414, 469) and not self.m.items.get(p) \
            and self.walk(x, y) and (x, y) not in self.keep

    def safe(self, x, y):
        """Blocking (x, y) keeps its free neighbours joined (8 ways, inside the ring round it)."""
        ring = [(x + a, y + b) for a, b in D8 if self.walk(x + a, y + b)]
        if not ring:
            return False
        left, seen = set(ring), {ring[0]}
        todo = [ring[0]]
        while todo:
            cx, cy = todo.pop()
            for a, b in D8:
                q = (cx + a, cy + b)
                if q in left and q not in seen:
                    seen.add(q)
                    todo.append(q)
        return len(seen) == len(ring)

    def put(self, x, y, iid, force=False):
        if not force and not self.free(x, y):
            return False
        if iid in self.block and not force and not self.safe(x, y):
            return False
        SF._put(self.m, x, y, self.z, iid)
        return True

    def scatter(self, cells, kinds, n, tries=30):
        cells = sorted(cells)
        made = 0
        for _ in range(n * tries):
            if made >= n or not cells:
                break
            x, y = self.rng.choice(cells)
            if self.put(x, y, self.rng.choice(kinds)):
                made += 1
        return made

    def sprinkle(self, cells, kinds, share):
        for x, y in sorted(cells):
            if self.rng.random() < share:
                self.put(x, y, self.rng.choice(kinds))


def _hang(m, z, walls, floor, every, h_item, v_item, cells, phase=0, style=WALL_STYLE):
    """Lamps or torches on the wall pieces that face into `cells` from the north (floor south of them) or the west
    (floor east of them), every few tiles: the walls you see from inside a room."""
    from mapgen import FAMILIES
    f = FAMILIES[style]
    n = 0
    for (x, y) in sorted(cells):
        for wx, wy, piece, want in ((x, y - 1, f["h"], h_item), (x - 1, y, f["v"], v_item)):
            if (wx, wy) in walls and (wx + wy + phase) % every == 0:
                its = [i for i, _a in m.items.get((wx, wy, z), [])]
                if its == [piece] or (its and its[-1] == piece and want not in its):
                    m.put(wx, wy, z, want)
                    n += 1
    return n


# ------------------------------------------------------------------------------------------------------ the tower
class Tower:
    def __init__(self, ctx):
        self.m = ctx["m"]
        self.X0, self.Y0 = ctx["X0"], ctx["Y0"]
        tx, ty, self.W, self.H = TOWER
        self.ox, self.oy = self.X0 + tx, self.Y0 + ty
        self.levels = {}                       # z -> dict(floor={(c, r): letter}, walls=set(world), cells=set(world))

    def w(self, c, r):
        return self.ox + c, self.oy + r

    def footprint(self):
        return [(c, r) for r in range(self.H) for c in range(self.W)]

    def lay(self, z, rooms, rng, extra_walls=(), ground_for_walls=STONE, outside=None, solid=True):
        """Carve the rooms out of the masonry on level z: ground on everything, wall pieces on all the masonry left
        between them (solid: it reads as thick sandstone, never as a floor or a black seam)."""
        m = self.m
        floor = {}
        for letter, c0, r0, c1, r1 in rooms:
            for r in range(r0, r1 + 1):
                for c in range(c0, c1 + 1):
                    floor[(c, r)] = letter
        for cr in extra_walls:
            floor.pop(cr, None)
        border = {(c, r) for c, r in self.footprint() if c in (0, self.W - 1) or r in (0, self.H - 1)}
        cells = outside if outside is not None else set(self.footprint())
        walls = set()
        for (c, r) in cells:
            if (c, r) in floor:
                continue
            if solid or (c, r) in border or any((c + a, r + b) in floor for a, b in D8):
                walls.add((c, r))
        g = GROUNDS[z]
        for (c, r) in cells:
            p = (*self.w(c, r), z)
            m.items.pop(p, None)
            if (c, r) in floor:
                m.ground[p] = rng.choice(g[floor[(c, r)]])
            elif (c, r) in walls:
                m.ground[p] = ground_for_walls
            else:
                m.ground[p] = MOUNTAIN
        wworld = {self.w(c, r) for c, r in walls}
        m.autowall(sorted(wworld), z, WALL_STYLE)
        self.levels[z] = dict(floor=floor, walls=wworld, rooms=rooms)
        return floor

    def room_cells(self, z, letter, rect=None):
        """World cells of the rooms with this letter (or of one rectangle of the plan)."""
        fl = self.levels[z]["floor"]
        out = set()
        for (c, r), l in fl.items():
            if l != letter:
                continue
            if rect and not (rect[0] <= c <= rect[2] and rect[1] <= r <= rect[3]):
                continue
            out.add(self.w(c, r))
        return out

    def rim(self, z, cells):
        """The cells of a room that touch a wall (where furniture stands)."""
        walls = self.levels[z]["walls"]
        return {(x, y) for x, y in cells if any((x + a, y + b) in walls for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))}

    def doorways(self, z):
        """Tiles of every room that touch a different room (and the tiles next to them): kept clear."""
        fl = self.levels[z]["floor"]
        out = set()
        for (c, r), l in fl.items():
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                o = fl.get((c + a, r + b))
                if o is not None and o != l:
                    out |= {self.w(c + i, r + j) for i in (-1, 0, 1) for j in (-1, 0, 1)}
        return out


def _rect(t, c0, r0, c1, r1):
    return {t.w(c, r) for c in range(c0, c1 + 1) for r in range(r0, r1 + 1)}


def _tower(ctx, rng):
    m = ctx["m"]
    t = Tower(ctx)
    # nothing the land grew may stand against the tower
    for c in range(-2, t.W + 2):
        for r in range(-2, t.H + 2):
            x, y = t.w(c, r)
            its = m.items.get((x, y, Z), [])
            if its and all(i in S.SCENERY for i, _a in its):
                m.items.pop((x, y, Z), None)
    alcove = lambda s: [(s[0] - 1, s[1] - 1), (s[0] - 1, s[1]), (s[0] + 1, s[1] - 1), (s[0] + 1, s[1])]
    # on the level above, the stair's way down only: walls beside the hole, the landing north of it left open to its row
    # (Floor 2 second walk, 2026-12-08: walled on both sides too, the landing was a one-tile pocket whose only way out
    # was back down the stairs, so nobody could get past the labyrinth's first stair)
    hole = lambda s: [(s[0] - 1, s[1]), (s[0] + 1, s[1])]
    t.lay(7, Z7_ROOMS, rng, extra_walls=alcove(STAIR_A))
    t.lay(6, Z6_ROOMS, rng, extra_walls=hole(STAIR_A) + alcove(STAIR_B))
    sc = STAIR_C
    t.lay(5, Z5_ROOMS, rng, extra_walls=hole(STAIR_B) + [(sc[0] - 1, sc[1] - 1), (sc[0] - 1, sc[1]),
                                                            (sc[0] + 1, sc[1] - 1), (sc[0] + 1, sc[1]), (sc[0], sc[1] - 1)])
    # z 4: the hall and its antechamber stand inside a walled roof (the parapet runs round the tower's edge)
    hall_cells = {(c, r) for c in range(HALL[0], HALL[2] + 1) for r in range(HALL[1], HALL[3] + 1)}
    ante_cells = {(c, r) for c in range(20, 41) for r in range(26, 35)}
    inner = hall_cells | ante_cells
    t.lay(4, Z4_ROOMS, rng, outside=inner, ground_for_walls=GREY, solid=True)
    roof = [(c, r) for c, r in t.footprint() if (c, r) not in inner]
    from mapgen import ROOFS
    turrets = [(0, 0), (t.W - 6, 0), (0, t.H - 6), (t.W - 6, t.H - 6)]
    in_turret = lambda c, r: any(a <= c < a + 6 and b <= r < b + 6 for a, b in turrets)
    for c, r in roof:
        p = (*t.w(c, r), 4)
        m.items.pop(p, None)
        m.ground[p] = GREY if in_turret(c, r) else ROOFS["shingle"]["g"]
    parapet = [t.w(c, r) for c, r in roof if (c in (0, t.W - 1) or r in (0, t.H - 1)) and not in_turret(c, r)]
    m.autowall(sorted(parapet), 4, WALL_STYLE)
    for a, b in turrets:                             # four corner turrets, turf-roofed
        m.walls(*t.w(a, b), 6, 6, 4, style=WALL_STYLE, windows=True)
        m.roof(*t.w(a, b), 6, 6, 4, "moss")
    # the Spire goes on up from the middle of the hall: two more storeys and its own roof (the way to Floor 3)
    sx, sy = t.w(HALL[0] + 9, HALL[1] + 6)
    for lv in (2, 1):
        for y in range(sy, sy + 11):
            for x in range(sx, sx + 12):
                m.ground[(x, y, lv)] = GREY
                m.items.pop((x, y, lv), None)
        m.walls(sx, sy, 12, 11, lv, style=WALL_STYLE, windows=True)
    m.roof(sx, sy, 12, 11, 1, "moss")
    # the stairs: real ones, each in its alcove in a guard room
    m.stairs(*t.w(*STAIR_A), 7, floor="stonetile")
    m.stairs(*t.w(*STAIR_B), 6, floor="stonetile")
    m.stairs(*t.w(*STAIR_C), 5, floor="stonetile")
    P = ctx["P"]
    m.points[P + "lab1_up"] = (*t.w(*STAIR_A), 7)
    m.points[P + "lab2_down"] = (*t.w(*STAIR_A), 6)
    m.points[P + "lab2_up"] = (*t.w(*STAIR_B), 6)
    m.points[P + "lab3_down"] = (*t.w(*STAIR_B), 5)
    m.points[P + "lab3_up"] = (*t.w(*STAIR_C), 5)
    m.points[P + "boss_exit"] = (*t.w(*STAIR_C), 4)
    # the hall's named points (unchanged since the placeholder: the boss scripts and their tests use them)
    hx, hy = t.w(HALL[0], HALL[1])
    m.points[P + "boss_spawn"] = (hx + 15, hy + 10, 4)
    m.points[P + "boss_nw"] = (hx + 1, hy + 1, 4)
    m.points[P + "boss_se"] = (hx + 28, hy + 22, 4)
    m.put(hx + 15, hy + 2, 4, 1772)
    m.points[P + "gate_next"] = (hx + 15, hy + 2, 4)
    m.points[f"stair_floor{FLOOR + 1}_src"] = (hx + 15, hy + 1, 4)
    # the roof over the hall (moss and turf, as Highrest's)
    SF.tower_roof(m, [(hx, hy, 30, 24), (*t.w(20, 26), 21, 9)], 3, style="moss")
    return t


# -------------------------------------------------------------------------------------------- labyrinth dressing
def _spawns_labyrinth(ctx, t):
    m = ctx["m"]
    bull = ctx["spec"]["labyrinth"]
    pack = G((bull, 3))
    spots = {7: [(54, 34), (13, 35), (27, 6), (47, 20), (9, 7)],
             6: [(24, 12), (40, 28), (20, 20), (40, 21), (42, 34)],
             5: [(24, 10), (38, 10), (22, 20), (52, 33), (16, 35)]}
    for z, lst in spots.items():
        for c, r in lst:
            wilds.group(m, (*t.w(c, r), z), pack, 150)


def _dress_z7(ctx, t, rng):
    m, z = ctx["m"], 7
    keep = DG.keep_clear(m, z) | t.doorways(z) | _around(ctx, ["lab1_up"], 3)
    D = Dress(m, z, keep, rng)
    walls = t.levels[z]["walls"]
    R = lambda l, rect=None: t.room_cells(z, l, rect)
    # the Muster hall: flagstone aisle from the gate, benches, racks, the warning, lamps; nobody waits here
    mus = R("e")
    gx, gy = t.w(GATE_COL, 38)
    for x, y in mus:
        if abs(x - (gx + 0.5)) <= 1.5:
            m.ground[(x, y, z)] = BORDER
    for x, y in sorted(t.rim(z, mus)):
        if y == t.w(0, 32)[1] and (x - gx) % 3 == 0:
            D.put(x, y, rng.choice([SF.WEAPON_RACK, SF.ARMOUR_RACK] + SF.SPEAR_RACKS[:2]))
    for dx in (-7, -4, 5, 8):
        for yy in (34, 36):
            D.put(gx + dx, t.w(0, yy)[1], SF.BENCH)
    D.put(*t.w(28, 33), SF.BASIN); D.put(*t.w(45, 33), SF.BASIN)
    D.put(*t.w(28, 38), SF.BARREL); D.put(*t.w(29, 38), SF.BARREL); D.put(*t.w(45, 38), SF.CRATES[0])
    if D.free(*t.w(34, 37)):
        m.sign(*t.w(34, 37), z, "The foot of the Spire. The Hornguard still keep it: a pair at every stair, the bulls "
               "loose between. Three levels up waits the Crowned Aurochs. Gather here; go up together.")
    _hang(m, z, walls, None, 4, DG.LAMP_H, DG.LAMP_V, mus)
    # the stalls: straw, a trough or a skull in every one, broken fences in a few
    for c in (6, 10, 14, 18, 22):
        for r0, r1, back in ((32, 34, 32), (37, 38, 38)):
            st = _rect(t, c, r0, c + 2, r1)
            D.sprinkle(st, SF.STRAW, 0.45)
            kind = (c // 4 + r0) % 4
            bx, by = t.w(c + 1, back)
            if kind == 0:
                D.put(bx, by, TROUGH)
            elif kind == 1:
                D.put(bx, by, rng.choice(SKULLS)); D.put(bx + 1, by, rng.choice(OLD_BONES))
            elif kind == 2:
                D.put(bx - 1, by, rng.choice(SPEAR_FENCE))
            else:
                D.put(bx, by, SF.BARREL)
    # the droves: old straw and dung, a broken cart, a few skulls; only junctions get a torch
    droves = R("d")
    D.sprinkle(droves, SF.STRAW + OLD_BONES[:2], 0.05)
    D.scatter(droves, [CART], 1)
    _hang(m, z, walls, None, 9, DG.TORCH_H, DG.TORCH_V, droves, phase=3)
    # the fallen loft: rubble, beams, straw, a broken ladder of planks; dark
    loft = R("k")
    D.scatter(loft, PLANKS_LOOSE, 9)
    D.scatter(loft, DG.RUBBLE + [SF.STONE_BLOCK], 8)
    D.sprinkle(loft, SF.STRAW + DG.DEBRIS + DG.COBWEBS, 0.18)
    # the feed store: sacks of grain and crates along the walls, barrels, a weighing table
    store = R("s")
    for x, y in sorted(t.rim(z, store)):
        if rng.random() < 0.55:
            D.put(x, y, rng.choice(SF.CRATES + [SF.BARREL, SF.BARREL]))
    D.put(*t.w(27, 5), SF.BIG_TABLE); D.put(*t.w(27, 6), SF.CHAIR_N)
    D.sprinkle(store, SF.STRAW, 0.06)
    _hang(m, z, walls, None, 5, DG.LAMP_H, DG.LAMP_V, store)
    # the tack room: harness racks and hides on the walls, a workbench
    tack = R("t")
    for x, y in sorted(t.rim(z, tack)):
        if (x + y) % 2 == 0:
            D.put(x, y, rng.choice([SF.ARMOUR_RACK, SF.WEAPON_RACK, SF.TROPHY_STAND]))
    D.put(*t.w(38, 5), SF.TABLE); D.put(*t.w(38, 4), SF.CHAIR_S)
    # the guard room: table, roster, racks, a fire box, lamps
    gr = R("g")
    gx0, gy0 = t.w(45, 1)
    for x, y, i in ((gx0 + 4, gy0 + 5, SF.TABLE), (gx0 + 3, gy0 + 5, SF.CHAIR_E), (gx0 + 5, gy0 + 5, SF.CHAIR_W)):
        D.put(x, y, i)
    for x, y in sorted(t.rim(z, gr)):
        if y == gy0 + 8 and x % 3 == 0:
            D.put(x, y, rng.choice([SF.WEAPON_RACK, SF.ARMOUR_RACK]))
    D.put(gx0 + 14, gy0 + 6, SF.FIRE_BOX)
    _hang(m, z, walls, None, 3, DG.LAMP_H, DG.LAMP_V, gr)
    # the dipping yard: rows of troughs, a drain grate, wet straw
    dip = R("w")
    for c in range(49, 59, 2):                      # the dipping troughs: a row along each long wall
        D.put(*t.w(c, 31), TROUGH)
        D.put(*t.w(c, 38), TROUGH)
    m.ground[(*t.w(52, 37), z)] = STONE
    D.put(*t.w(52, 37), GRATE)
    D.sprinkle(dip, SF.STRAW, 0.05)
    _hang(m, z, walls, None, 6, DG.TORCH_H, DG.TORCH_V, dip)
    # the race: trampled earth, a gate of spear fencing half open, bones
    race = R("r")
    D.sprinkle(race, OLD_BONES + DG.DEBRIS, 0.04)
    # the branding room: a fire box and brands, a bloody block, chains
    br = R("b")
    bx0, by0 = t.w(21, 19)
    D.put(bx0 + 4, by0 + 2, SF.FIRE_BOX); D.put(bx0 + 5, by0 + 2, SF.BLOODY_BLOCK)
    D.put(bx0 + 1, by0, SF.SPEAR_RACKS[0]); D.put(bx0 + 8, by0 + 4, SF.BARREL)
    D.sprinkle(br, OLD_BONES[:4] + [3114], 0.06)
    _hang(m, z, walls, None, 4, DG.TORCH_H, DG.TORCH_V, br)
    # the hay store: straw everywhere, carts, a pitchfork rack
    hay = R("h")
    D.sprinkle(hay, SF.STRAW, 0.4)
    D.scatter(hay, [CART], 1)
    D.scatter(hay, SF.CRATES, 3)
    # the old drain and the sluice: a grate, wet stone, rats' bones
    for c, r in ((48, 26), (31, 28)):
        x, y = t.w(c, r)
        if D.free(x, y):
            m.items.pop((x, y, z), None)
            D.put(x, y, GRATE)
    D.sprinkle(R("u"), DG.BONES + DG.COBWEBS, 0.07)
    # dead ends hold something: the climber in D1, the calf pen's last calf, a carving in the drain
    x, y = t.w(14, 20)
    D.put(x, y, 3114); D.put(x, y + 1, rng.choice(OLD_BONES)); D.put(x - 1, y + 1, 3116)
    x, y = t.w(5, 28)
    D.put(x, y, rng.choice(SKULLS)); D.put(x + 1, y + 1, TROUGH)
    _carve_sign(m, D, t.w(52, 25), z, 0)
    _carve_sign(m, D, t.w(6, 21), z, 1)


def _dress_z6(ctx, t, rng):
    m, z = ctx["m"], 6
    keep = DG.keep_clear(m, z) | t.doorways(z) | _around(ctx, ["lab2_down", "lab2_up"], 3)
    D = Dress(m, z, keep, rng)
    walls = t.levels[z]["walls"]
    R = lambda l: t.room_cells(z, l)
    # the ring: a grey border, banners at the corners, torches
    ring = R("c")
    _hang(m, z, walls, None, 7, DG.TORCH_H, DG.TORCH_V, ring, phase=1)
    D.sprinkle(ring, DG.DEBRIS + OLD_BONES[:3], 0.03)
    # the mess hall: three long tables with benches, a hearth at the west end, barrels, lamps
    mess = R("m")
    mx0, my0 = t.w(13, 16)
    for row in (2, 5, 8):
        for k in range(4, 31):
            if k % 9 in (0, 8):
                continue
            D.put(mx0 + k, my0 + row, SF.BIG_TABLE if k % 2 else SF.TABLE)
        for k in range(5, 30, 3):
            D.put(mx0 + k, my0 + row - 1, SF.BENCH)
    D.put(mx0, my0 + 4, SF.FIRE_BOX); D.put(mx0, my0 + 5, SF.FIRE_BOX)
    for x, y in sorted(t.rim(z, mess)):
        if x == mx0 + 34 and y % 2 == 0:
            D.put(x, y, SF.BARREL)
    _hang(m, z, walls, None, 4, DG.LAMP_H, DG.LAMP_V, mess)
    # the barracks: two rows of bunks, a chest at each foot
    bar = R("B")
    bx0, by0 = t.w(11, 1)
    for k in range(1, 16, 2):
        D.put(bx0 + k, by0, SF.BED)
        D.put(bx0 + k, by0 + 2, SF.CHEST)
        D.put(bx0 + k, by0 + 9, SF.BED)
        D.put(bx0 + k, by0 + 7, SF.CHEST)
    D.put(bx0 + 8, by0 + 5, SF.TABLE); D.put(bx0 + 7, by0 + 5, SF.CHAIR_E)
    _hang(m, z, walls, None, 5, DG.LAMP_H, DG.LAMP_V, bar)
    # the kitchen: ovens and a fire on the north wall, a butcher's block, barrels and crates, hanging hides
    kit = R("k")
    kx0, ky0 = t.w(28, 1)
    for k in (1, 4, 7):
        D.put(kx0 + k, ky0, SF.FIRE_BOX)
    D.put(kx0 + 10, ky0 + 4, SF.BIG_TABLE); D.put(kx0 + 11, ky0 + 4, SF.BLOODY_BLOCK)
    for x, y in sorted(t.rim(z, kit)):
        if y > ky0 + 5 and rng.random() < 0.4:
            D.put(x, y, rng.choice([SF.BARREL] + SF.CRATES))
    D.sprinkle(kit, [3114, 7577], 0.03)
    _hang(m, z, walls, None, 5, DG.LAMP_H, DG.LAMP_V, kit, phase=2)
    # the armoury: spear racks and armour along both walls
    arm = R("a")
    for x, y in sorted(t.rim(z, arm)):
        if y % 2 == 0:
            D.put(x, y, rng.choice(SF.SPEAR_RACKS + [SF.ARMOUR_RACK, SF.WEAPON_RACK]))
    # the guard rooms: table and chairs, a fire box, racks
    for gc, gr_ in ((45, 1), (1, 1)):
        gx0, gy0 = t.w(gc, gr_)
        cells = {p for p in R("g") if gx0 <= p[0] <= gx0 + 14 and gy0 <= p[1] <= gy0 + 9}
        if gc == 45:
            D.put(gx0 + 4, gy0 + 6, SF.TABLE); D.put(gx0 + 3, gy0 + 6, SF.CHAIR_E); D.put(gx0 + 13, gy0 + 7, SF.FIRE_BOX)
        else:
            D.put(gx0 + 5, gy0 + 7, SF.TABLE); D.put(gx0 + 5, gy0 + 8, SF.CHAIR_N)
        for x, y in sorted(t.rim(z, cells)):
            if x % 4 == 0 and y > gy0 + 4:
                D.put(x, y, rng.choice([SF.WEAPON_RACK, SF.ARMOUR_RACK]))
        _hang(m, z, walls, None, 3, DG.LAMP_H, DG.LAMP_V, cells)
    # the wash room: a basin, buckets, a grate in the floor
    wash = R("l")
    wx0, wy0 = t.w(2, 31)
    m.items.pop((wx0 + 4, wy0 + 4, z), None)
    D.put(wx0 + 4, wy0 + 4, GRATE)
    for k in range(1, 8, 2):
        D.put(wx0 + k, wy0, TROUGH)
    D.sprinkle(wash, DG.COBWEBS, 0.04)
    # the chapel of the Horn: an altar under a bone totem, horned skulls on plinths, benches facing it
    ch = R("h")
    cx0, cy0 = t.w(13, 31)
    D.put(cx0 + 8, cy0, ALTAR); D.put(cx0 + 7, cy0, BONE_TOTEM); D.put(cx0 + 10, cy0, BONE_TOTEM)
    D.put(cx0 + 2, cy0, SF.BASIN); D.put(cx0 + 15, cy0, SF.BASIN)
    for y in range(cy0 + 3, cy0 + 8, 2):
        for k in (3, 4, 5, 6, 11, 12, 13, 14):
            D.put(cx0 + k, y, SF.BENCH)
    for x, y in sorted(t.rim(z, ch)):
        if x in (cx0, cx0 + 17) and y % 2:
            D.put(x, y, rng.choice(SKULLS))
    _hang(m, z, walls, None, 3, SF.TAPESTRY["white"][0], SF.TAPESTRY["white"][1], ch)
    _hang(m, z, walls, None, 3, DG.LAMP_H, DG.LAMP_V, ch, phase=1)
    # the collapsed wing: the floor above came down: rubble, beams, dust; something in the far corner
    col = R("x")
    D.scatter(col, PLANKS_LOOSE, 8)
    D.scatter(col, DG.RUBBLE + [SF.STONE_BLOCK], 10)
    D.sprinkle(col, DG.DEBRIS + DG.COBWEBS, 0.2)
    x, y = t.w(46, 37)
    D.put(x, y, 3114); D.put(x - 1, y, SF.CHEST)
    _carve_sign(m, D, t.w(45, 37), z, 2)
    # the horn store: racks of horns, horn heaps, a tally on the wall
    hs = R("o")
    for x, y in sorted(t.rim(z, hs)):
        if rng.random() < 0.5:
            D.put(x, y, rng.choice(SPINES + [SF.TROPHY_STAND]))
    D.sprinkle(hs, SKULLS + [7577], 0.12)
    # the officers' room: a red carpet runner, a desk with a map, bookcases, a bed
    off = R("f")
    ox0, oy0 = t.w(55, 13)
    for y in range(oy0 + 2, oy0 + 13):
        if D.free(ox0 + 2, y):
            m.items.setdefault((ox0 + 2, y, z), []).append((2576, b""))
    D.put(ox0 + 2, oy0, SF.BIG_TABLE); D.put(ox0 + 2, oy0 + 1, SF.CHAIR_N)
    D.put(ox0 + 4, oy0, SF.BOOKCASE_N); D.put(ox0, oy0, SF.BOOKCASE_N)
    D.put(ox0 + 4, oy0 + 14, SF.BED); D.put(ox0, oy0 + 14, SF.CHEST)
    _hang(m, z, walls, None, 4, DG.LAMP_H, DG.LAMP_V, off)


def _dress_z5(ctx, t, rng):
    m, z = ctx["m"], 5
    keep = DG.keep_clear(m, z) | t.doorways(z) | _around(ctx, ["lab3_down", "lab3_up"], 3)
    D = Dress(m, z, keep, rng)
    walls = t.levels[z]["walls"]
    R = lambda l: t.room_cells(z, l)
    # the processional: a pale border down its middle, horned skulls along the edges, torches far apart
    pro = R("q")
    for letter, c0, r0, c1, r1 in Z5_ROOMS:
        if letter == "q" and min(c1 - c0, r1 - r0) == 2:      # the 3-wide legs: a pale runner down the middle
            for c in range(c0, c1 + 1):
                for r in range(r0, r1 + 1):
                    if (c1 - c0 == 2 and c == c0 + 1) or (r1 - r0 == 2 and r == r0 + 1):
                        m.ground[(*t.w(c, r), z)] = BORDER
    D.sprinkle(t.rim(z, pro), SKULLS + OLD_BONES[:2], 0.08)
    _hang(m, z, walls, None, 8, DG.TORCH_H, DG.TORCH_V, pro, phase=2)
    # the burial niches: one body in each, laid out with its horns
    for k, c in enumerate((12, 18, 24, 30, 36, 42)):
        x, y = t.w(c + 1, 1)
        D.put(x, y, [BONE_HEAP, RIBS[0], SPINES[0], BONE_HEAP, RIBS[2], SPINES[2]][k])
        D.put(x - 1, y + 1, rng.choice(SKULLS)); D.put(x + 1, y + 1, rng.choice(OLD_BONES))
    # the hall of horns: two rows of bone pillars, horn racks between, lamps
    hh = R("H")
    hx0, hy0 = t.w(14, 8)
    for k in range(3, 32, 4):
        D.put(hx0 + k, hy0 + 1, BONE_TOTEM if k % 8 == 3 else SF.PILLAR_STONE)
        D.put(hx0 + k, hy0 + 3, SF.PILLAR_STONE if k % 8 == 3 else BONE_TOTEM)
    D.sprinkle(hh, SKULLS, 0.05)
    _hang(m, z, walls, None, 4, DG.LAMP_H, DG.LAMP_V, hh)
    # the ossuary: bone heaps and piles to the ceiling, a narrow way between
    oss = R("o")
    D.scatter(oss, [BONE_HEAP] + BONE_PILES + SPINES, 14)
    D.sprinkle(oss, OLD_BONES + SKULLS, 0.12)
    # the collapsed stretch: rubble and fallen beams; at its end the last party's camp
    col = R("x")
    D.scatter(col, DG.RUBBLE + [SF.STONE_BLOCK] + PLANKS_LOOSE, 11)
    D.sprinkle(col, DG.DEBRIS + DG.COBWEBS, 0.22)
    x, y = t.w(46, 21)
    D.put(x, y, 1997); D.put(x, y - 1, rng.choice(SF.STRAW)); D.put(x - 1, y, 3114)
    _carve_sign(m, D, t.w(46, 19), z, 3)
    # the reliquary: an altar, gold-tiled, the crown's empty cushion, braziers
    rel = R("R")
    rx0, ry0 = t.w(55, 4)
    D.put(rx0 + 2, ry0, ALTAR); D.put(rx0, ry0, SF.BASIN); D.put(rx0 + 4, ry0, SF.BASIN)
    D.put(rx0 + 2, ry0 + 16, BONE_TOTEM_2)
    for y in range(ry0 + 3, ry0 + 15, 3):
        D.put(rx0, y, rng.choice(SKULLS)); D.put(rx0 + 4, y, rng.choice(SKULLS))
    _hang(m, z, walls, None, 3, SF.TAPESTRY["green"][0], SF.TAPESTRY["green"][1], rel)
    # the crypt: stone coffins (blocks) in two rows, candles
    cr = R("y")
    cx0, cy0 = t.w(1, 12)
    for y in range(cy0 + 1, cy0 + 11, 3):
        D.put(cx0 + 1, y, SF.STONE_BLOCK); D.put(cx0 + 5, y, SF.STONE_BLOCK)
    D.sprinkle(cr, DG.COBWEBS + OLD_BONES[:2], 0.1)
    # the cistern: a pool, a drowned climber at its edge
    cis = R("w")
    wx0, wy0 = t.w(5, 31)
    pool = {(x, y) for x in range(wx0, wx0 + 9) for y in range(wy0, wy0 + 5)
            if ((x - wx0 - 4) / 4.6) ** 2 + ((y - wy0 - 2) / 2.6) ** 2 <= 1.0}
    for x, y in pool:
        if (x, y) in cis and (x, y) not in keep:
            m.ground[(x, y, z)] = WATER
    D.put(wx0 + 10, wy0 + 2, 3114); D.put(wx0 + 10, wy0 + 3, rng.choice(OLD_BONES))
    D.sprinkle(cis, DG.COBWEBS, 0.03)
    # the bone pit: heaps of the herd's dead, rib cages, a totem in the middle
    pit = R("p")
    px0, py0 = t.w(42, 29)
    D.put(px0 + 9, py0 + 5, BONE_TOTEM)
    D.scatter(pit, [BONE_HEAP] + BONE_PILES + RIB_TIPS, 12)
    D.sprinkle(pit, OLD_BONES + SKULLS, 0.1)
    # the stair guard rooms
    for gc, gr_, gw, gh in ((1, 1, 7, 10), (24, 29, 15, 9)):
        gx0, gy0 = t.w(gc, gr_)
        cells = {p for p in R("g") if gx0 <= p[0] < gx0 + gw and gy0 <= p[1] < gy0 + gh}
        D.sprinkle(t.rim(z, cells), [SF.WEAPON_RACK, SF.ARMOUR_RACK, SF.BARREL], 0.18)
        _hang(m, z, walls, None, 3, DG.LAMP_H, DG.LAMP_V, cells)
    x, y = t.w(26, 36)
    if D.free(x, y):
        m.sign(x, y, z, "The last stair. Above it the Crowned Aurochs keeps its hall: it calls bulls to shield it, and "
               "when the herd runs, it runs across the whole floor. Find the rows it leaves clear.")


GROUND_LANTERN = 15529                        # a small lit lantern on the ground (light 6): walked over, never in the way


def _light_arena(m, cells):
    """The Horn Brute's basin at night: his marks could not be read (the client walk, 2026-12-23). Lanterns standing on the
    ground, walked over like bones, so nothing new stands in the way of a charge or gives it a bait. No dice."""
    import lighting
    block = wilds.blockers()
    cells = {c for c in cells if wilds.walkable(m, (*c, Z), block)}
    clear = DG.keep_clear(m, Z)
    free = sorted(c for c in cells if c not in clear and not m.items.get((*c, Z)))
    dark = lighting.unlit(m, cells, Z)
    near = lambda c: {d for d in dark if max(abs(d[0] - c[0]), abs(d[1] - c[1])) <= 4}
    while free:
        c = max(free, key=lambda c: len(near(c)))
        if len(near(c)) < 6:
            break
        m.put(*c, Z, GROUND_LANTERN)
        dark -= near(c)
        free.remove(c)


def _light_labyrinth(m, t):
    """The three labyrinth levels, lit so a fight and its warning marks can be read at night (the lead, 2026-12-23): no
    floor tile far from a light. Wall torches first; a coal basin only where five tiles by five are open, so the
    corridors stay clear to run through. No dice: nothing else on the map moves."""
    import lighting
    from mapgen import FAMILIES
    for z in (7, 6, 5):
        cells = {t.w(c, r) for c, r in t.levels[z]["floor"]}
        cells = {c for c in cells if wilds.walkable(m, (*c, z), wilds.blockers())}
        tight = {c for c in cells if any((c[0] + a, c[1] + b) not in cells for a in range(-2, 3) for b in range(-2, 3))}
        lighting.light_cave(m, cells, z, avoid=tight | t.doorways(z))
        # what is left lies beside the thick masonry, whose east face is a corner piece: torches hang on that too
        corner = FAMILIES[WALL_STYLE]["corner"]
        faces = {(x - 1, y) for x, y in cells if [i for i, _a in m.items.get((x - 1, y, z), [])] == [corner]}
        dark = lighting.unlit(m, cells, z)
        near = lambda w: {(x, y) for x, y in dark if max(abs(x - w[0]), abs(y - w[1])) <= lighting.CAVE_REACH}
        while faces:
            w = max(sorted(faces), key=lambda f: len(near(f)))
            if len(near(w)) < 4:
                break
            m.put(*w, z, DG.TORCH_V)
            faces.discard(w)
            dark -= near(w)


def _dress_hall(ctx, t, rng):
    """The Crowned Aurochs's hall (HL7's notes in scripts/spirebound/bosses_floor2.lua): six bone pillars spread so a
    climber is never more than a few steps from the shadow of one, no pillar within three tiles of a wall (the rows
    along the walls stay clear for the stampede), bands of trampled earth across the tiles, a pale dais before the
    sealed stair. Nothing solid on the rows next to the walls except in the corners."""
    m, z = ctx["m"], 4
    walls = t.levels[z]["walls"]
    P = ctx["P"]
    hx, hy = t.w(HALL[0], HALL[1])
    x0, y0, x1, y1 = hx + 1, hy + 3, hx + 28, hy + 22                 # the fight floor
    keep = DG.keep_clear(m, z) | {(m.points[P + "boss_nw"][0] + 2, m.points[P + "boss_nw"][1] + 2),
                                  (m.points[P + "boss_se"][0] - 2, m.points[P + "boss_se"][1] - 2)}
    D = Dress(m, z, keep, rng)
    floor = {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}
    # floor: grey tiles; a border walk round the edge; bands of trampled earth (the herd's runs); the dais
    for x, y in floor:
        if x in (x0, x1) or y in (y0, y1):
            m.ground[(x, y, z)] = BORDER
        elif x0 + 2 <= x <= x1 - 2 and ((y - y0) % 5 in (2, 3) and _fbm(x, y, 12, 4.0) > 0.33 or
                                         (y - y0) % 5 in (1, 4) and _fbm(x, y, 13, 3.0) > 0.68):
            m.ground[(x, y, z)] = EARTH if _fbm(x, y, 14, 2.5) > 0.3 else DIRT
    cx = hx + 15
    for x in range(cx - 6, cx + 7):
        for y in range(y0, y0 + 3):
            if abs(x - cx) + (y - y0) <= 7:
                m.ground[(x, y, z)] = WHITE
    for x, y in ((cx, y0), (cx - 1, y0), (cx + 1, y0), (cx, y0 + 1)):
        m.ground[(x, y, z)] = GOLD
    # the pillars (bone totems: solid, so a charge stops at them)
    # two staggered rows of three: no floor tile more than five steps from one, none within three of a wall
    pillars = [(x0 + 4, y0 + 5), (x0 + 13, y0 + 6), (x0 + 23, y0 + 5), (x0 + 4, y0 + 14), (x0 + 14, y0 + 13), (x0 + 23, y0 + 14)]
    for x, y in pillars:
        m.items.pop((x, y, z), None)
        D.put(x, y, BONE_TOTEM_LIT, force=True)               # lit: the marks must be read at night, and nothing else
                                                              # solid may stand on this floor
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if m.ground.get((x + a, y + b, z)) not in (BORDER, WHITE, GOLD):
                m.ground[(x + a, y + b, z)] = STONE
    m.pillars_f2 = [(x, y) for x, y in pillars]
    # corners: braziers and bone heaps; along the north wall either side of the dais, the herd's trophies
    for x, y in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
        D.put(x, y, SF.BASIN, force=True)
    for x, y in ((x0 + 1, y0), (x1 - 1, y0), (x0, y0 + 1), (x1, y0 + 1)):
        D.put(x, y, BONE_HEAP)
    for k in range(3, 10, 3):
        D.put(cx - k - 4, y0, SF.TROPHY_STAND); D.put(cx + k + 4, y0, SF.TROPHY_STAND)
    D.put(cx - 2, y0, SF.BANNER); D.put(cx + 2, y0, SF.BANNER)
    # walkable: straw where the herd bedded, horned skulls, old bones in front of the dais
    D.sprinkle({(x, y) for x, y in floor if x in (x0, x0 + 1, x1 - 1, x1)}, SF.STRAW, 0.18)
    D.sprinkle({(x, y) for x, y in floor if y0 + 3 <= y <= y0 + 9 and abs(x - cx) <= 8}, OLD_BONES + SKULLS, 0.08)
    D.sprinkle(floor, SKULLS, 0.015)
    # on the walls: hides and torches on the north and west walls
    _hang(m, z, walls, None, 4, SF.TAPESTRY["green"][0], SF.TAPESTRY["green"][1], floor, phase=1)
    _hang(m, z, walls, None, 4, DG.TORCH_H, DG.TORCH_V, floor, phase=3)
    # the stair chamber: two braziers and a sign over the way up
    D.put(hx + 12, hy + 1, SF.BASIN, force=True); D.put(hx + 18, hy + 1, SF.BASIN, force=True)
    # the antechamber: quiet, benches, a warning, braziers by the hall door
    ante = t.room_cells(z, "A")
    ax0, ay0 = t.w(21, 27)
    for k in (2, 3, 5, 13, 15, 16):
        D.put(ax0 + k, ay0 + 3, SF.BENCH)
    D.put(ax0 + 8, ay0, SF.BASIN); D.put(ax0 + 11, ay0, SF.BASIN)
    D.put(ax0, ay0, SF.BANNER); D.put(ax0 + 18, ay0, SF.BANNER)
    for x, y in sorted(t.rim(z, ante)):
        if y == ay0 + 6 and x % 3 == 0:
            D.put(x, y, rng.choice([SF.WEAPON_RACK, SF.ARMOUR_RACK]))
    if D.free(ax0 + 7, ay0 + 1):
        m.sign(ax0 + 7, ay0 + 1, z, "Beyond this door the tower's protection ends. The Crowned Aurochs: stand behind a "
               "bone pillar when it lowers its crown, kill the bulls it calls, and when the crown cracks, step in behind "
               "the passing ring.")
    _hang(m, z, walls, None, 4, DG.LAMP_H, DG.LAMP_V, ante)
    # the parapet round the roof: fire bowls and horned totems at the corners and along the front
    for c, r in ((2, 2), (58, 2), (2, 37), (58, 37), (12, 37), (48, 37), (30, 37)):
        x, y = t.w(c, r)
        if (x, y, z) in m.ground and not m.items.get((x, y, z)):
            SF._put(m, x, y, z, SF.BASIN if c in (2, 58, 30) else BONE_TOTEM)


def _carve_sign(m, D, p, z, k):
    x, y = p
    if D.free(x, y):
        m.sign(x, y, z, CARVINGS[k % len(CARVINGS)])


def _around(ctx, names, r):
    m, P = ctx["m"], ctx["P"]
    out = set()
    for n in names:
        x, y, _z = m.points[P + n]
        out |= {(x + a, y + b) for a in range(-r, r + 1) for b in range(-r, r + 1)}
    return out


# ------------------------------------------------------------------------------------------------------ the Pass
def _pass(ctx, t, rng):
    m, X0, Y0, P = ctx["m"], ctx["X0"], ctx["Y0"], ctx["P"]
    W = lambda x, y: (X0 + x, Y0 + y)
    acx, acy, arx, ary = ARENA
    arena = _noisy_ellipse(acx, acy, arx, ary, 5, amp=0.09)
    arena |= {(x, y) for x in (156, 157) for y in (GATE_Y, GATE_Y + 1)}
    # the canyon: from the road's end, winding up to the basin's mouth
    canyon = set()
    for (ax, ay), (bx, by) in zip(CANYON, CANYON[1:]):
        n = max(abs(bx - ax), abs(by - ay))
        for i in range(n + 1):
            u = i / max(n, 1)
            x, y = ax + (bx - ax) * u, ay + (by - ay) * u
            half = 2.3 + 0.8 * math.sin((x + y) / 2.7)
            for a in range(-4, 5):
                for b in range(-2, 3):
                    if abs(a) <= half:
                        canyon.add((int(round(x + a)), int(round(y + b))))
    lane = {(x, y) for x in range(155, 159) for y in range(TOWER[1] + TOWER[3], GATE_Y + 2)}
    roads = {(x - X0, y - Y0) for (x, y, z) in m.road_tiles if z == Z}
    near_road = {(x + a, y + b) for x, y in roads for a in range(-2, 3) for b in range(-2, 3)}
    tower_edge = TOWER[1] + TOWER[3]                      # first row south of the tower
    rock = set()
    for y in range(tower_edge, 92):
        for x in range(134, 180):
            west = 137 + int(round(1.4 + _wob(y, 1, (1.2, 4.1), (0.8, 2.3))))
            east = 175 + int(round(_wob(y, 2, (1.4, 5.3), (0.7, 2.1))))
            north = tower_edge + 1 + int(round(1.2 + _wob(x, 3, (1.0, 3.7), (0.6, 1.9))))
            south = 85 + int(round(_wob(x, 4, (1.6, 4.9), (0.9, 2.2))))
            if west <= x <= east and north <= y <= south:
                rock.add((x, y))
    lane_gap = {(x, y) for x in range(154, 160) for y in range(tower_edge, GATE_Y + 2)}
    rock = _smooth(rock - arena - canyon - lane_gap - near_road)
    # the rock spur in the basin's north-west: a charge that ends against it dazes the Brute
    spur = {(145, 58), (146, 58), (147, 58), (145, 59), (146, 59), (147, 59), (146, 60), (147, 60), (147, 61),
            (148, 60), (148, 61), (148, 62), (147, 62)}
    rock |= spur
    rock -= lane_gap
    rock = {c for c in rock if c not in near_road}
    rock = _biggest(rock)
    # anything the land left on these tiles goes
    for (x, y) in rock | arena | canyon | lane:
        m.items.pop((*W(x, y), Z), None)
    m.hill([W(x, y) for x, y in sorted(rock)], 6, ground="grass")
    for (x, y) in rock:
        v = _fbm(x, y, 5, 7.0)
        m.ground[(*W(x, y), 6)] = GRAVEL if v < 0.3 else rng.choice(ROCKSOIL) if v < 0.6 else SAND if v < 0.75 else DRIED
    # the basin's floor: trampled earth and rock soil, the canyon's dirt and gravel
    for (x, y) in arena:
        v = _fbm(x, y, 6, 5.0)
        d = math.hypot((x - acx) / arx, (y - acy) / ary)
        m.ground[(*W(x, y), Z)] = EARTH if d < 0.3 + 0.4 * v else (ROCKSOIL[0] if v > 0.45 else DIRT)
    for (x, y) in canyon:
        if (x, y) not in near_road or (*W(x, y), Z) not in m.road_tiles:
            if (*W(x, y), Z) not in m.road_tiles:
                m.ground[(*W(x, y), Z)] = DIRT if _fbm(x, y, 7, 4.0) > 0.38 else GRAVEL
    # the lane: a walled stone passage through the rock to the tower door, sealed by the boulders
    for y in range(tower_edge, GATE_Y + 2):
        for x in (155, 156, 157, 158):
            m.ground[(*W(x, y), Z)] = STONE if y < GATE_Y else DIRT
    m.autowall([W(x, y) for y in range(tower_edge, GATE_Y + 2) for x in (155, 158)], Z, "stone")
    for i, x in enumerate((156, 157)):
        m.ground[(*W(x, GATE_Y), Z)] = DIRT
        m.put(*W(x, GATE_Y), Z, 1772)
        m.points[P + f"gate_pass_{i + 1}"] = (*W(x, GATE_Y), Z)
    m.points[P + "field_spawn"] = (*W(acx, acy - 1), Z)
    m.points[P + "pass_arena"] = (*W(acx, acy), Z)
    # the baits: the spur (above), a broken wall stub, a dead tree, a boulder; each at least 4 tiles from the middle
    D = Dress(m, Z, DG.keep_clear(m, Z) | {W(x, y) for x in (156, 157) for y in range(GATE_Y + 1, GATE_Y + 4)}, rng)
    stub = [W(163, 59), W(164, 59), W(165, 59)]
    for p in stub:
        m.ground[(*p, Z)] = STONE
    m.autowall(stub, Z, WALL_STYLE)
    D.put(*W(162, 60), DG.RUBBLE[0]); D.put(*W(166, 60), rng.choice(DG.DEBRIS))
    D.put(*W(147, 71), DEAD_TREES[0], force=True)
    for a, b in ((0, 0), (1, 0), (0, 1), (1, 1)):
        m.ground[(*W(163 + a, 71 + b), Z)] = ROCKSOIL[0]
        m.items.pop((*W(163 + a, 71 + b), Z), None)
    m.put(*W(163, 71), Z, BOULDER_BIG)
    # walkable: the Brute's leavings: horned skulls, bones, scattered stones; never a solid thing in the open
    D.sprinkle({W(x, y) for x, y in arena}, SKULLS + OLD_BONES + STONES, 0.05)
    D.sprinkle({W(x, y) for x, y in canyon}, STONES + [6970], 0.04)
    # the rock tops: stones and dry scrub, seen from below
    top = Dress(m, 6, (), rng)
    top.sprinkle({W(x, y) for x, y in rock}, STONES + SKULLS[:2] + [7577], 0.06)
    x, y = W(151, 88)
    if D.free(x, y) and not any((x - X0 + a, y - Y0 + b) in rock for a, b in D8):
        m.sign(x, y, Z, "The Pass. The Horn Brute keeps the way to the Floor 2 labyrinth. Come with a party: stand apart "
               "when it rears, and let it charge into the rock, not into you.")
    return dict(rock=rock, arena=arena, canyon=canyon, lane=lane)


# ------------------------------------------------------------------------------------------------------ the Roost
def _roost(ctx, rng):
    m, X0, Y0, P = ctx["m"], ctx["X0"], ctx["Y0"], ctx["P"]
    spec = ctx["spec"]
    W = lambda x, y: (X0 + x, Y0 + y)
    bx, by, bw, bh = ROOST_BOX
    inbox = lambda x, y: bx + 1 <= x < bx + bw - 1 and by + 1 <= y < by + bh - 1
    shelf = {c for c in _noisy_ellipse(*SHELF, 11, amp=0.1) if inbox(*c)}
    shelf = _smooth(shelf)
    summit = {c for c in _noisy_ellipse(*SUMMIT, 17, amp=0.14) if c in _erode(shelf, 5)}
    summit = _smooth(summit) & _erode(shelf, 5)
    # the foot of the mesa: what the land grew there goes; dry stony ground and scorch marks fade out round it
    rings = [shelf]
    for _k in range(5):
        rings.append(_grow(rings[-1], 1))
    paint = set()
    for y in range(by, by + bh):
        for x in range(bx, bx + bw):
            p = (*W(x, y), Z)
            if p in m.road_tiles:
                continue
            m.items.pop(p, None)
            d = next((k for k, r in enumerate(rings) if (x, y) in r), 9)
            if d <= 5 and _vn(x, y, 8, 5.0) > 0.18 * d - 0.05:
                paint.add((x, y))
    for x, y in _smooth(paint):
        v = _fbm(x, y, 8, 6.0)
        m.ground[(*W(x, y), Z)] = SCORCH if v > 0.74 else ROCKSOIL[0] if v > 0.42 else DRIED
    # the two levels
    m.hill([W(x, y) for x, y in sorted(shelf)], 6, ground="grass")
    m.hill([W(x, y) for x, y in sorted(summit)], 5, ground="grass")
    for x, y in summit:
        m.hilltops.discard((*W(x, y), 6))
    for x, y in shelf - summit:
        v = _fbm(x, y, 9, 7.0)
        m.ground[(*W(x, y), 6)] = SCORCH if v > 0.74 else rng.choice(ROCKSOIL) if v > 0.4 else SAND
    for x, y in summit:
        v = _fbm(x, y, 10, 5.0)
        m.ground[(*W(x, y), 5)] = SCORCH if v > 0.5 else rng.choice(ROCKSOIL)
    # the ramps: up the shelf's south face, then up the summit's south-east face
    ramp1 = _ramp_spot(shelf, 40, "n")
    m.ramp(*W(*ramp1), Z, facing="n", width=2, name="f2_roost")
    ramp2 = _ramp_spot(summit, 39, "n", avoid=set())
    m.ramp(*W(*ramp2), 6, facing="n", width=2, name="f2_roost_nest")
    # the cave inside the mesa (z 7): its own plan, under the shelf and the summit, a ring of rock left all round
    inner = _erode(shelf, 4)
    rope = _rope_spot(shelf, summit, inner, ramp1, ramp2)
    xs = [x for x, _y in inner]
    ys = [y for _x, y in inner]
    cx0, cy0, cw, ch = min(xs), min(ys), max(xs) - min(xs) + 1, max(ys) - min(ys) + 1
    must = [(rope[0], rope[1] + 1), rope, (rope[0], rope[1] + 2), (cx0 + cw // 2 + 3, cy0 + ch // 2 + 2)]
    blob = DG.blob(cx0, cy0, cw, ch, must, random.Random(2341), fill=0.62, seed=11)
    cave = {c for c in blob if c in _erode(inner, 1)} | set(must[:3])
    cave = _connected(cave, must[0])
    islands = {(x, y) for (x, y) in cave if _fbm(x, y, 21, 5.0) > 0.66 and (x, y) not in must
               and all((x + a, y + b) in cave for a, b in D8)}
    if islands:
        rest = _connected(cave - islands, must[0])
        if len(rest) >= 0.8 * (len(cave) - len(islands)):
            cave = rest
    # under the mesa: the void of the rock (no rock faces inside), the cave in it
    for x, y in _erode(shelf, 2):
        m.ground.pop((*W(x, y), Z), None)
        m.items.pop((*W(x, y), Z), None)
    # the Brood Cellar under the cave (z 8), reached by a stair down a crack at the back of the cave (it lays the
    # cave too, with its crack)
    cellar_stair, cave = _cellar(ctx, cave, rng)
    # the way down: the crevice on the shelf (hidden behind rocks), a stair into the cave
    m.stairs(*W(*rope), Z, floor="cavefloor")
    m.points[P + "apex_rope"] = (*W(*rope), 6)
    m.points[P + "apex_cave_exit"] = (*W(*rope), Z)
    # the apex point: on the shelf, a few steps in from the ramp (scripts add extra wyrmlings round it)
    ax, ay = ramp1[0] + 1, ramp1[1] - 4
    m.points[P + "apex"] = (*W(ax, ay), 6)
    # spawns: lone wyrmlings spaced round the shelf (easy), the summit packed, the cave's mixed packs
    wyrm = spec["apex"]
    shelf_open = {W(x, y) for x, y in _erode(shelf, 2) - _grow(summit, 3)}
    keep6 = {W(*ramp1), W(ramp1[0] + 1, ramp1[1]), W(*rope), W(ax, ay)}
    for p in _spread(shelf_open, 7, 9, avoid=[W(x, y - 1) for x, y in (ramp1, rope)] + [W(ax, ay)], m=m, z=6):
        wilds.group(m, (*p, 6), G((wyrm, 1)), 180)
    nest = {W(x, y) for x, y in _erode(summit, 1)}
    for p in _spread(nest, 8, 4, avoid=[W(ramp2[0], ramp2[1] - 1)], m=m, z=5):
        wilds.group(m, (*p, 5), G((wyrm, 1)), 120)
    cave_open = {W(x, y) for x, y in cave}
    for p in _spread(cave_open, 8, 7, avoid=[W(rope[0], rope[1] + 1), W(*cellar_stair)], m=m, z=Z):
        wilds.group(m, (*p, Z), G((wyrm, 2), ("Dust Strider", 2)), 150)
    # dressing
    _dress_roost(ctx, shelf, summit, cave, rope, ramp1, ramp2, cellar_stair, rng)
    # the rock round the cave: dark earth, or the client shows flat blue where a cave at ground level has no ground
    for x, y in _erode(shelf, 2):
        m.ground.setdefault((*W(x, y), Z), VOID)
    # zones: the whole Roost contested; the nest and the cellar deadzones
    sxs = [x for x, _y in summit]
    sys_ = [y for _x, y in summit]
    cx_, cy_, cw_, ch_ = CELLAR
    ctx["zones"] += [("contested", *W(bx, by), bw, bh, Z), ("contested", *W(bx, by), bw, bh, 6),
                     ("deadzone", *W(min(sxs) - 1, min(sys_) - 1), max(sxs) - min(sxs) + 3, max(sys_) - min(sys_) + 3, 5),
                     ("deadzone", *W(cx_, cy_), cw_, ch_, 8)]
    return dict(shelf=shelf, summit=summit, cave=cave, rope=rope)


def _biggest(cells, least=12):
    """The rock in pieces of at least `least` tiles (no stray boulders of raised rock)."""
    left, out = set(cells), set()
    while left:
        part = _connected(left, next(iter(left)))
        left -= part
        if len(part) >= least:
            out |= part
    return out


def _grow(cells, k):
    out = set(cells)
    for _ in range(k):
        out |= {(x + a, y + b) for x, y in out for a, b in D8}
    return out


def _connected(cells, start):
    seen, todo = {start}, [start]
    while todo:
        x, y = todo.pop()
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + a, y + b)
            if q in cells and q not in seen:
                seen.add(q)
                todo.append(q)
    return seen


def _ramp_spot(cells, near_x, facing, avoid=()):
    """Two columns side by side whose southern edge is level: the ramp stands just south of them."""
    for dx in sorted(range(-8, 9), key=abs):
        x = near_x + dx
        cols = [[y for (cx, y) in cells if cx == x + i] for i in (0, 1)]
        if not all(cols):
            continue
        edge = [max(c) for c in cols]
        if edge[0] != edge[1]:
            continue
        y = edge[0] + 1
        if any((x + i, y + j) in cells for i in (0, 1) for j in (0, 1)):
            continue
        return (x, y)
    raise ValueError("floor2_spire: no place for a ramp")


def _rope_spot(shelf, summit, inner, ramp1, ramp2):
    """The crevice: on the shelf's far side from the ramp (north-west), at least four tiles from the shelf's edge and
    three from the summit's foot, above the cave."""
    best, far = None, -1
    near_summit = _grow(summit, 3)
    for (x, y) in sorted(_erode(inner, 2)):
        if (x, y) in near_summit or (x, y - 1) in near_summit or (x, y + 1) not in inner or (x, y + 2) not in inner:
            continue
        d = math.hypot(x - ramp1[0], y - ramp1[1])
        if x < SHELF[0] - 4 and d > far:
            best, far = (x, y), d
    if not best:
        raise ValueError("floor2_spire: no place for the rope spot")
    return best


def _spread(cells, n, gap, avoid=(), m=None, z=None):
    """n spots among cells (world), at least gap apart and from avoid, with free tiles round them."""
    ok = sorted(p for p in cells if all((p[0] + a, p[1] + b, z) in m.ground and not m.items.get((p[0] + a, p[1] + b, z))
                                        and m.ground[(p[0] + a, p[1] + b, z)] not in (MOUNTAIN, VOID, WATER, 413, 469)
                                        for a in (-1, 0, 1) for b in (-1, 0, 1)))
    far = list(avoid)
    out = []
    while len(out) < n and ok:
        best = max(ok, key=lambda t: min([max(abs(t[0] - p[0]), abs(t[1] - p[1])) for p in far] or [999]))
        if far and min(max(abs(best[0] - p[0]), abs(best[1] - p[1])) for p in far) < gap:
            break
        out.append(best)
        far.append(best)
    if len(out) < n:
        raise ValueError(f"floor2_spire: only {len(out)} of {n} spawn spots fit")
    return out


def _cellar(ctx, cave, rng):
    """The Brood Cellar (z 8): the side dungeon under the Roost's cave. A crack at the back of the cave leads to a
    stair down; below, rough rooms of pale stone the wyrms' keepers once used: a hatchery of straw nests, a strider
    den, a fallen tunnel, and a dead end where the climbers who found it left their cache."""
    m, X0, Y0, P = ctx["m"], ctx["X0"], ctx["Y0"], ctx["P"]
    W = lambda x, y: (X0 + x, Y0 + y)
    ox, oy, cw, ch = CELLAR
    clash = [(x, y) for x in range(ox - 1, ox + cw + 1) for y in range(oy - 1, oy + ch + 1) if (*W(x, y), 8) in m.ground]
    if clash:
        raise ValueError(f"floor2_spire: the Brood Cellar would overlap another cave at {W(*clash[0])}, z 8")
    floor = {}
    for letter, c0, r0, c1, r1 in CELLAR_ROOMS:
        for r in range(r0, r1 + 1):
            for c in range(c0, c1 + 1):
                floor[(c, r)] = letter
    # the fallen tunnel is natural: its floor follows a blob inside its room
    tun = {(c, r) for (c, r), l in floor.items() if l == "t"}
    keep_t = {(18, 15), (19, 15), (18, 16), (19, 16), (20, 15), (20, 16)}
    blob = DG.blob(20, 12, 12, 10, [(20, 15), (25, 17)], random.Random(77), fill=0.7, seed=4)
    for c in tun - keep_t - {(x, y) for x, y in blob}:
        floor.pop(c, None)
    cells = {(c, r) for c in range(cw) for r in range(ch)}
    walls = {(c, r) for (c, r) in cells if (c, r) not in floor}
    grounds = dict(s=[STONE], c=[STONE], h=CAVE, n=CAVE, v=[STONE], t=CAVE)
    for (c, r) in cells:
        p = (*W(ox + c, oy + r), 8)
        m.ground[p] = rng.choice(grounds[floor[(c, r)]]) if (c, r) in floor else (STONE if (c, r) in walls else MOUNTAIN)
    m.autowall([W(ox + c, oy + r) for c, r in sorted(walls)], 8, "pale")
    # the stair down from the cave: a crack off the cave's edge to the stair tile
    sx, sy = ox + CELLAR_STAIR[0], oy + CELLAR_STAIR[1]
    crack = _crack(cave, (sx, sy))
    world_cave = [W(x, y) for x, y in sorted(set(cave) | crack)]
    DG.cave(m, world_cave, Z)
    m.stairs(*W(sx, sy), 8, floor="cavefloor")
    m.points[P + "brood_cellar"] = (*W(sx, sy), 8)
    # monsters: easier and denser than above (DESIGN 3.5)
    for (c, r), grp in (((8, 5), G(("Dust Strider", 4))), ((10, 7), G(("Dust Strider", 3))),
                        ((7, 15), G(("Dust Strider", 4))), ((10, 18), G(("Dust Strider", 3))),
                        ((25, 17), G(("Blight Wasp", 4)))):
        wilds.group(m, (*W(ox + c, oy + r), 8), grp, 90)
    # dressing
    D = Dress(m, 8, DG.keep_clear(m, 8) | {W(sx + a, sy + b) for a in (-1, 0, 1) for b in (-1, 0, 1, 2)}, rng)
    cellw = lambda l: {W(ox + c, oy + r) for (c, r), ll in floor.items() if ll == l}
    D.scatter(cellw("h"), SF.NEST, 9)
    D.sprinkle(cellw("h"), SF.STRAW, 0.25)
    D.scatter(cellw("n"), SF.NEST + BONE_PILES, 6)
    D.sprinkle(cellw("n"), OLD_BONES + DG.COBWEBS, 0.15)
    D.scatter(cellw("t"), DG.STALAGMITES + DG.RUBBLE, 6)
    D.sprinkle(cellw("t"), DG.DEBRIS, 0.1)
    D.sprinkle(cellw("c") | cellw("s"), DG.COBWEBS + OLD_BONES[:2], 0.06)
    vx, vy = W(ox + 19, oy + 2)
    for x, y, i in ((vx + 11, vy, SF.CHEST), (vx + 12, vy, SF.CRATES[0]), (vx + 12, vy + 1, SF.BARREL), (vx + 10, vy + 7, 1997),
                    (vx + 11, vy + 7, rng.choice(SF.STRAW)), (vx + 1, vy + 6, 3114), (vx + 2, vy + 7, rng.choice(OLD_BONES))):
        D.put(x, y, i)
    D.sprinkle(cellw("v"), DG.COBWEBS, 0.05)
    if D.free(vx + 6, vy):
        m.sign(vx + 6, vy, 8, "Scratched over the old keepers' marks: 'Four of us found this, the year the bridge "
               "burned. Whatever kept the wyrms down here kept them fed. We did not stay to learn on what.'")
    _hang(m, 8, {W(ox + c, oy + r) for c, r in walls}, None, 6, DG.TORCH_H, DG.TORCH_V, cellw("s") | cellw("c"), style="pale")
    return (sx, sy - 1), set(cave) | crack


def _crack(cave, target):
    """A one-to-two tile crack from the nearest cave tile to the tile north of target (where the stair down stands),
    and target's own tile: the only way to it, easy to miss."""
    tx, ty = target
    goal = (tx, ty - 1)
    start = min(cave, key=lambda c: abs(c[0] - tx) + abs(c[1] - goal[1]))
    out = set()
    x, y = start
    k = 0
    while (x, y) != goal:
        k += 1
        if x != goal[0] and (k % 3 or y == goal[1]):
            x += 1 if goal[0] > x else -1
        else:
            y += 1 if goal[1] > y else -1
        out.add((x, y))
        if k % 4 == 0:
            out.add((x + 1, y))
    out |= {target, goal}
    return out


def _dress_roost(ctx, shelf, summit, cave, rope, ramp1, ramp2, cellar_stair, rng):
    m, X0, Y0 = ctx["m"], ctx["X0"], ctx["Y0"]
    W = lambda x, y: (X0 + x, Y0 + y)
    keep6 = DG.keep_clear(m, 6) | {W(rope[0] + a, rope[1] + b) for a in (-1, 0, 1) for b in (-2, -1, 0)}
    keep6 |= {W(ramp1[0] + a, ramp1[1] - b) for a in (-1, 0, 1, 2) for b in (1, 2, 3)}
    keep6 |= {W(ramp2[0] + a, ramp2[1] + b) for a in (-1, 0, 1, 2) for b in (-1, 1, 2)}
    D6 = Dress(m, 6, keep6, rng)
    ring = {W(x, y) for x, y in shelf - _grow(summit, 1)}
    # the shelf: giant ribs of old kills, horned skulls, scorch, a wrecked climbers' camp; no trees on stone
    D6.scatter(ring, RIBS + RIB_TIPS, 16)
    D6.scatter(ring, BONE_PILES + SPINES + [BONE_HEAP], 12)
    D6.sprinkle(ring, SKULLS + OLD_BONES + STONES, 0.06)
    D6.scatter(ring, ROCKS + [BOULDER_BIG], 9)
    D6.scatter(ring, SF.NEST, 5)
    # the crevice: rocks close it in on three sides, a rope tied off on a stake beside it, bones round it
    rx, ry = W(*rope)
    for a, b in ((-1, 0), (1, 0), (-1, 1), (1, 1), (0, 1)):
        p = (rx + a, ry + b, 6)
        if p in m.ground and m.ground[p] not in (MOUNTAIN,) and not m.items.get(p):
            SF._put(m, rx + a, ry + b, 6, ROCKS[(a + b) % len(ROCKS)])
    if (rx - 1, ry - 1, 6) in m.ground and not m.items.get((rx - 1, ry - 1, 6)):
        m.put(rx - 1, ry - 1, 6, 3003, bytes([4]) + __import__("struct").pack("<H", 59900))   # a rope, fixed in place
    camp = W(ramp1[0] + 9, ramp1[1] - 6)
    for (a, b), i in (((0, 0), 1997), ((1, 0), HIDES[0]), ((-1, 1), rng.choice(SF.STRAW)), ((1, 2), 3114),
                      ((2, 1), SF.CRATES[0])):
        D6.put(camp[0] + a, camp[1] + b, i)
    # the nest: the summit packed with straw nests, eggshell, bones; the scorch thickest here
    D5 = Dress(m, 5, DG.keep_clear(m, 5) | {W(ramp2[0] + a, ramp2[1] - b) for a in (-1, 0, 1, 2) for b in (1, 2)}, rng)
    top = {W(x, y) for x, y in summit}
    D5.scatter(top, SF.NEST, 10)
    D5.scatter(top, BONE_PILES + [BONE_HEAP], 5)
    D5.sprinkle(top, SF.STRAW + SKULLS + OLD_BONES, 0.14)
    # the cave: stalagmites, crystals, bones, the striders' leavings; dark (no torches)
    D7 = Dress(m, Z, DG.keep_clear(m, Z) | {W(rope[0] + a, rope[1] + b) for a in (-1, 0, 1) for b in (1, 2, 3)}
               | {W(cellar_stair[0] + a, cellar_stair[1] + b) for a in (-1, 0, 1) for b in (-1, 0, 1, 2)}, rng)
    cw = {W(x, y) for x, y in cave}
    D7.scatter(cw, DG.STALAGMITES, 40)
    D7.scatter(cw, DG.CRYSTALS, 6)
    D7.scatter(cw, SF.NEST + BONE_PILES, 10)
    D7.sprinkle(cw, DG.BONES + DG.DEBRIS + OLD_BONES, 0.025)


# ------------------------------------------------------------------------------------------------------ build
def build(ctx):
    m, P, X0, Y0 = ctx["m"], ctx["P"], ctx["X0"], ctx["Y0"]
    rng = random.Random(4402)
    state = m.rng.getstate()
    t = _tower(ctx, rng)
    pas = _pass(ctx, t, rng)
    _spawns_labyrinth(ctx, t)
    _dress_z7(ctx, t, rng)
    _dress_z6(ctx, t, rng)
    _dress_z5(ctx, t, rng)
    _dress_hall(ctx, t, rng)
    _light_labyrinth(m, t)
    roost = _roost(ctx, rng)
    m.rng.setstate(state)
    # the seal: with the boulders standing, no walk from the temple may reach the labyrinth
    tx, ty, tw, th = TOWER
    m.seals = getattr(m, "seals", []) + [dict(
        name=f"Floor {FLOOR} Pass", floor=FLOOR, home=P + "temple",
        boulders=[m.points[P + "gate_pass_1"], m.points[P + "gate_pass_2"]],
        inside=(*t.w(GATE_COL, 37), Z),
        box=(X0 + tx, Y0 + ty, X0 + tx + tw, Y0 + 92))]
    acx, acy, _rx, _ry = ARENA
    hx, hy = t.w(HALL[0], HALL[1])
    ctx["zones"] += [("bossroom", X0 + acx - 13, Y0 + acy - 12, 27, 24, Z), ("bossroom", hx, hy, 30, 24, 4)]
    _light_arena(m, {(ctx["X0"] + x, ctx["Y0"] + y) for x, y in pas["arena"]})
    m.floor2_spire = dict(tower=t, pass_=pas, roost=roost)
    return m.floor2_spire
