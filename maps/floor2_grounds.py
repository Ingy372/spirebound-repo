"""Floor 2's eight hunting grounds and four party caves, each with a plan of its own (roadmap HL2; the plan
docs/superpowers/specs/2026-12-07-floor2-plan.md; the "grounds" hook of maps/layout_floor.py).

Until HL2 every Floor 2 ground was wilds.py's walled box with four pens and a cross of paths, and every cave the same
ring of eight chambers. Here each ground is drawn by hand from where it stands on the land:
  the Downs (south):  Grazing Downs, hedged fields round a drove road; Strider Flats, dust scrapes in thorn brakes
  the Shelf (middle): Ridgecat Crags, a web of rock trails; Blighthive Gully, a ravine with side bays; Hornpath Ridge,
                      a rock spine with a path on each flank; Dustwind Steppe, long grass lanes between low dunes
  the Mesas (north):  Cutthroat Mesa, a pale mesa top (a raised level) over a bone field; Bullrun Canyon, a broad
                      canyon looping round a rock island
Each ground has one thing a player remembers (FEATURE in its plan function).

How a ground is drawn (Ground below): the plan lays the open places (clearings, paths, fields) and any solid features
inside them in the ground's own frame (0, 0 = the rectangle's corner in maps/floor2_plan.py). Everything else in the
rectangle starts solid. The ground's edge then follows its open places: solid tiles further than 2 to 4 tiles (a
wandering width) from any open place, and joined to the rectangle's edge, go back to the open land. So the outline is
the shape of what is inside, never the rectangle. What stays solid is the ground's boundary (hedge, thorn, rock, a
brook) and its inner masses. The rectangle stays the ground's box for the tests and the land (which keeps off it).

Rules kept from wilds.py and designed.py: one 3-wide gate where the road ends (the same tile as before, so the roads
still end at it), a quiet hub inside it (no group within 8 tiles of a gate), the groups and their habits from
maps/floor2_plan.py, the walk test (wilds.check for the gate and the outline, designed.check for every level, route
and spot: each ground here is a "designed" ground with design=True), named points loop_<id>_<nw|ne|sw|se>,
crowd_<id>_<route>_<n>, camp_<id>, gate_<id>, centre_<id>, ground_<id>_nw/se, den_<id>.
FW1 (a lone climber swarmed in Strider Flats and Dustwind Steppe) and FW2 (Blight Wasps walling off a lane in
Blighthive Gully) are answered by the layout: flocks in separate pockets behind thorn and dunes, about a screen apart
along the trail; the Gully's lane is 6 wide and its wasps live in side bays off it, never in the lane.
"""
import math
import random

import dungeon as DG
import wilds as WI
import floor2_plan as P
from floor1_plan import CAVE_RESPAWN, den_level

Z = 7
TRAINING_SCREEN = 5          # a training ground: at most this many monsters in any one screen of its open floor
# the most monsters in any one screen of a ground's open floor, outside its nest (Floor 2 second walk, 2026-12-08: the
# Flats, the Gully, the Mesa and the Steppe held 13 to 24 and killed their own class alone; Floor 1's class and mixed
# grounds hold 4 to 12, and Floor 2's two grounds that walked fairly, the Crags and the Ridge, 6 and 9)
SCREEN_CAP = {"training": TRAINING_SCREEN, "class": 9, "mixed": 10}
# the first part of a class or mixed ground (its calm band, next to the hub) holds what Floor 1's do there: at most 4 on
# a screen (round 4, 2026-12-08: a lone Ranger died on Cutthroat Mesa's first screen with 5 Cutthroats on it; Floor 1's
# class and mixed grounds hold 1 to 4 in their calm parts). Class grounds only: the mixed ones walked fairly.
CALM_CAP = 4
CALM_REACH = 18               # ...within this many tiles of the hub: the first screens a climber walks into
QUIET_X, QUIET_Y = 16, 13     # no group this near a ground's hub or gate (place(): the gate stays quiet)
D4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
D8 = D4 + ((1, 1), (1, -1), (-1, 1), (-1, -1))
HOLE = 385

# things (ids learned from Canary's map; the same ones maps/floor2_country.py uses)
ROCKS = [1772, 1843, 1851, 1853, 1859, 1860, 1822]
BONES_BIG = [6394, 6395, 6397, 6398, 6402, 6419, 6420]      # giant ribs (block)
BONES_TIPS = [6415, 6416, 6417, 6418, 6421]                   # rib tips sticking out of the ground (block)
SKULLS = [6970, 6974, 6975, 6976, 6977]                       # horned skulls (walk over)
BONE_TOTEM = 6972
TENTS = [22462, 22463, 22470]
FENCE_H, FENCE_V = 17233, 17232
CAMPFIRE, BENCH, CART, TROUGH, STRAW = 1996, 2370, 5543, 2524, 5484
HUB_FIRE = 2003                # a kettle over a burning campfire: gives light, burns no one (1996 is a cold stone ring)
DEAD_TREE = 3623
STUMPS = [7957, 7960]
LONG_GRASS = 106
FLOWERS = [102, 6225, 6226, 6227, 6228, 6229, 6230, 3656]
PEBBLES = [1780, 1781, 1782]
THORNS = [3703, 3704, 3705, 3706]
REEDS = [3688, 3690, 3685]
# theme dressing (HL2 pass 2): picked from the client's own sprites; none of them decays or can be picked up
HIVE_MOUNDS = [5750, 5751, 5752, 5753, 5754]                  # red earth heaps: the wasps' mounds (block)
HIVE_PORES = [14064, 14171]                                   # dark holes in the ground round a mound (walk over)
BLIGHT_TREES = [9584, 9588, 9589]                             # red, withered: the blight (block)
DEAD_TREES = [3623, 3624, 3631, 3632, 3633, 3634, 7753, 8036]
ROT_STUMPS = [25362, 25363, 25364, 25365]                     # stumps grown over with yellow rot (walk over)
ROT_LOGS = [25366, 25367]                                     # (block)
WEBS = [182, 183, 184, 185, 186, 187, 190, 191]               # webbing (block)
COBWEBS = [2699, 2700, 2701]                                  # (walk over)
BLIGHT_SPOTS = [15393, 15394, 15395, 15396, 15397]            # dark resin and blight on the ground (walk over)
LICHEN = [4569, 4570, 4571, 4572, 4573, 4574, 4575]           # grey lichen on stony ground (walk over)
MUD_MOUNDS = [17226, 17227]                                   # (block)
BONE_HEAPS = [20179, 20180, 10434, 10435, 10436, 10437]       # a carcass picked clean (block)
BONES_FLAT = [6407, 6408, 6409, 6410, 6411]                   # long bones lying flat (walk over)
CAIRNS = [1822, 8503, 8504, 8505, 8506]                       # herders' cairns and big stone piles (block)
WIND_STONES = [18621, 18622, 18624, 18625]                    # pale stones the wind has carved (block)
TRACKS = [2753, 2754, 2755, 2756, 2757, 2758]                 # hoof and paw prints (walk over)
DRY_TUFTS = [9820, 9821, 9822, 9823]                          # (walk over)
GRASS_TUFTS = [6215, 6216, 6217, 6218]                        # (walk over)
CRACKS = [6284, 6285, 6290, 6291, 6292, 6293, 6294, 6295, 6296, 6297, 6298]   # (walk over)
TALL_GRASS = [3696, 9817]                                     # (block)
NESTS = [12676, 12677, 22885]                                 # strider nests (block)
BRANCHES = [3627, 3628, 3629, 3630]                           # fallen dead branches (block)
CACTI = [3642, 3643, 3644, 3645, 3646]                        # (block)

# solid masses: (ground under it, things on its rim, things inside it, edge kind) as in wilds.SOLID
MASS = {
    "hedge": WI.SOLID["hedge"],
    "copse": WI.SOLID["oaks"],
    "thorn": ("dried", THORNS + [3698, DEAD_TREE], THORNS + [3698], None),
    "rock": ("gravel", ROCKS, [], "mountain"),
    "dryrock": ("dried", ROCKS, [], "mountain"),
    "dune": ("dried", [3681, 3699, 1772, 1843, 3700], [3681, 3699, 3700], None),
    "bones": ("dried", BONES_BIG + BONES_TIPS, BONES_BIG, None),
    "water": ("grass", REEDS + [3681], [], "water"),
    "brake": ("grass", THORNS + [3698, 3681, DEAD_TREE], THORNS + [3698, 3681], None),
    "scrub": ("grass", [3681, 3699, 3700, 1772] + WI.TREES_ALL_BROAD[:10], WI.TREES_ALL_BROAD + [3681, 3699], None),
}


# ---------------------------------------------------------------------------------------------------- shapes
def _hash(ix, iy, seed):
    h = (ix * 374761393 + iy * 668265263 + seed * 2246822519) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return (h ^ (h >> 16)) / 4294967295.0


def noise(x, y, seed, scale):
    """Smooth value noise, 0..1."""
    fx, fy = x / scale, y / scale
    ix, iy = math.floor(fx), math.floor(fy)
    tx, ty = fx - ix, fy - iy
    tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
    a, b = _hash(ix, iy, seed), _hash(ix + 1, iy, seed)
    c, d = _hash(ix, iy + 1, seed), _hash(ix + 1, iy + 1, seed)
    return (a + (b - a) * tx) * (1 - ty) + (c + (d - c) * tx) * ty


def blob(cx, cy, rx, ry, seed, rough=0.28):
    """An ellipse whose edge wanders in and out (lobes and bays, no straight side)."""
    out = set()
    for y in range(int(cy - ry * 1.6) - 1, int(cy + ry * 1.6) + 2):
        for x in range(int(cx - rx * 1.6) - 1, int(cx + rx * 1.6) + 2):
            d = math.sqrt(((x - cx) / max(rx, 0.5)) ** 2 + ((y - cy) / max(ry, 0.5)) ** 2)
            if d <= 1 + rough * (noise(x, y, seed, max(3.0, min(rx, ry))) - 0.5) * 2:
                out.add((x, y))
    return out


def disc(cx, cy, r):
    return {(x, y) for x in range(int(cx - r) - 1, int(cx + r) + 2) for y in range(int(cy - r) - 1, int(cy + r) + 2)
            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r + 0.3}


def trail(points, width, seed, sway=1.4):
    """A trail through the points, `width` tiles wide, swaying gently from side to side (never a ruled line)."""
    out = set()
    r = width / 2.0
    for k, ((x1, y1), (x2, y2)) in enumerate(zip(points, points[1:])):
        n = max(1, int(max(abs(x2 - x1), abs(y2 - y1)) * 2))
        dx, dy = x2 - x1, y2 - y1
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln
        for i in range(n + 1):
            t = i / n
            s = math.sin(math.pi * t) * sway * (noise(k * 13 + t * 4, 0.5, seed, 1.0) - 0.5) * 2
            out |= disc(x1 + dx * t + nx * s, y1 + dy * t + ny * s, r)
    return out


def dist_map(src, area):
    """Steps (8 ways) from the nearest `src` tile, for every tile of `area`."""
    dist = {t: 0 for t in src if t in area}
    todo = list(dist)
    while todo:
        nxt = []
        for (x, y) in todo:
            d = dist[(x, y)] + 1
            for a, b in D8:
                q = (x + a, y + b)
                if q in area and q not in dist:
                    dist[q] = d
                    nxt.append(q)
        todo = nxt
    return dist


# ---------------------------------------------------------------------------------------------------- a ground
class Ground:
    """One hunting ground in its own frame (u, v from the plan rectangle's corner). The plan functions below call
    clear / path / mass / patch / thing; build() turns it into the map."""

    def __init__(self, ctx, c, edge, inner, trail_key, band=(2, 4)):
        self.ctx, self.m, self.c = ctx, ctx["m"], c
        self.gid = c["id"]
        self.ox, self.oy = c["org"][0] + c["x"], c["org"][1] + c["y"]
        self.w, self.h = c["w"], c["h"]
        self.seed = sum(map(ord, self.gid)) * 7349
        self.rng = random.Random(self.seed)
        self.edge, self.inner, self.trail_key, self.band = edge, inner, trail_key, band
        self.rect = {(u, v) for u in range(self.w) for v in range(self.h)}
        self.open = set()
        self.forced = {}             # local cell -> MASS key: solid features inside the open places
        self.keep = set()            # open cells nothing may be put on (gate, ramps, stairs)
        self.named = {}
        self.clearings = []          # (name, u, v, r, band, route, content) like designed.py, local
        self.spots = {}              # clearing name -> [local spots] for its groups
        self.thinned = 0             # monsters a training ground let go (_thin_training)
        self.moved = []              # (clearing, from, to): groups moved out of the quiet round the hub and gate
        self.routes = {}             # route -> name of its first clearing
        self.patches = []            # (cells, ground key or id)
        self.things = []             # (u, v, item, z) put after painting
        self.hill = None             # dict(cells, ramps=[(u, v, facing)], ground)
        self.den = None              # dict(stairs=(u, v), cells=set (z 8, local), groups=[spots], name)
        self.signs = []
        self.feature = ""
        self._groups = 0
        self.problems = []
        self.lanes = []              # (points, seed, sway) of every path: its 3-wide middle is never blocked
        self.theme = {}              # the place's dressing (set by the plan; see _dress_theme)
        self.gate = self._gate()
        self.open |= self.gate

    # -- the gate: 3 wide, 2 deep, where the road ends (the same tiles wilds.py used)
    def _gate(self):
        w, h, side = self.w, self.h, self.c["gate"]
        if side == "n":
            g = w // 2
            return {(g + a, b) for a in (-1, 0, 1) for b in (0, 1)}
        if side == "s":
            g = w - 1 - w // 2
            return {(g + a, h - 1 - b) for a in (-1, 0, 1) for b in (0, 1)}
        if side == "w":
            g = h - 1 - h // 2
            return {(b, g + a) for a in (-1, 0, 1) for b in (0, 1)}
        g = h // 2
        return {(w - 1 - b, g + a) for a in (-1, 0, 1) for b in (0, 1)}

    def W(self, u, v):
        return self.ox + u, self.oy + v

    # -- drawing calls used by the plans
    def clear(self, name, u, v, rx, ry=None, band="calm", route=None, groups=None, spots=None, rough=0.28, shape=None):
        """An open place. groups: indexes into the plan's group list (maps/floor2_plan.py), or "crowd", "rest", "hub"."""
        ry = rx if ry is None else ry
        cells = shape if shape is not None else blob(u, v, rx, ry, self.seed + len(self.named) * 31, rough)
        self.open |= cells
        self.named[name] = (u, v)
        self.clearings.append((name, u, v, int(min(rx, ry)), band, route, groups if groups is not None else "rest"))
        if spots:
            self.spots[name] = spots
        if route and route not in self.routes:
            self.routes[route] = name
        return cells

    def path(self, pts, width=3, sway=1.4):
        pts = [self.named[p] if isinstance(p, str) else p for p in pts]
        seed = self.seed + len(self.open) % 97
        cells = trail(pts, width, seed, sway)
        self.lanes.append((pts, seed, sway))
        self.open |= cells
        return cells

    def crowd(self, name, u, v, route, to, width=2):
        """A crowd spot (Part 7: extra groups come out here when the ground is busy), joined to `to` by a short trail."""
        self.clear(name, u, v, 1.3, rough=0.1, route=route, groups="crowd")
        self.path([to, (u, v)], width, sway=0.4)

    def mass(self, cells, kind):
        for t in cells:
            self.forced[t] = kind

    def patch(self, cells, key):
        self.patches.append((set(cells), key))

    def thing(self, u, v, item, z=Z):
        self.things.append((u, v, item, z))

    # -- turning the plan into the map
    def build(self):
        m, c = self.m, self.c
        lo_u, hi_u, lo_v, hi_v = 3, self.w - 4, 3, self.h - 4
        gate_zone = {(u + a, v + b) for (u, v) in self.gate for a in range(-4, 5) for b in range(-4, 5)}
        edge2 = {t for t in self.rect if min(t[0], t[1], self.w - 1 - t[0], self.h - 1 - t[1]) < 2}
        opn = {t for t in self.open if t not in self.forced and (
            (lo_u <= t[0] <= hi_u and lo_v <= t[1] <= hi_v) or (t in gate_zone and t not in edge2))}
        opn |= self.gate                                      # the gate's way in stays open whatever the plan says
        if self.hill:
            opn -= self.hill["base"]
            opn |= self.hill["ways"]
        self.opn = opn
        # the outline: solid further than a wandering 2-4 tiles from the open places, joined to the edge, is land
        dist = dist_map(opn, self.rect)
        b0, b1 = self.band
        hill_zone = self.hill["base"] if self.hill else set()

        def far(t):
            if t in self.forced or t in gate_zone or t in hill_zone:
                return False
            lim = b0 + (b1 - b0) * noise(t[0], t[1], self.seed + 5, 5.0)
            # pass 2: the wall is never a band of even thickness: thin in places (a fallen gap of boulders), broad
            # shoulders in others
            n2 = noise(t[0], t[1], self.seed + 9, 8.0)
            if n2 < 0.2:
                lim = 1.5                                    # a thin place: a fallen gap, boulders across it
            elif n2 > 0.62:
                lim += (n2 - 0.62) * 9                       # a broad shoulder of rock (or thicket)
            return dist.get(t, 99) > lim
        edge = [t for t in self.rect if (t[0] in (0, self.w - 1) or t[1] in (0, self.h - 1)) and far(t)]
        outside, todo = set(edge), list(edge)
        while todo:
            x, y = todo.pop()
            for a, b in D4:
                q = (x + a, y + b)
                if q in self.rect and q not in outside and far(q):
                    outside.add(q)
                    todo.append(q)
        # round it off (no one-tile notches), then make sure two solid tiles always part the inside from the land
        for _ in range(2):
            flip_in = {t for t in outside if sum((t[0] + a, t[1] + b) not in outside and (t[0] + a, t[1] + b) in self.rect
                                                 for a, b in D8) >= 5}
            flip_out = {t for t in self.rect - outside - opn - set(self.forced) - gate_zone - hill_zone
                        if sum((t[0] + a, t[1] + b) in outside for a, b in D8) >= 6}
            outside = (outside - flip_in) | flip_out
        near_open = {(x + a, y + b) for (x, y) in opn for a in (-2, -1, 0, 1, 2) for b in (-2, -1, 0, 1, 2)}
        outside -= near_open
        outside -= self.gate
        self.outside = outside
        solid = self.rect - outside - opn
        rim = {t for t in solid if any((t[0] + a, t[1] + b) in outside for a in (-2, -1, 0, 1, 2) for b in (-2, -1, 0, 1, 2))}
        kind_of = {t: self.forced.get(t) or (self.edge if t in rim else self.inner) for t in solid}
        # rock too thin to stand as a cliff (no rock all round it, nor beside such rock) would be a row of loose
        # stones: it becomes floor, unless it is part of the boundary (2 tiles from the land) or a forced feature
        for _ in range(2):
            rocky = {t for t in solid if MASS[kind_of[t]][3] == "mountain"}
            core = {t for t in rocky if all((t[0] + a, t[1] + b) in rocky or (t[0] + a, t[1] + b) not in self.rect for a, b in D8)}
            covered = core | {(t[0] + a, t[1] + b) for t in core for a, b in D8}
            thin = {t for t in rocky - covered if t not in rim and t not in self.forced}
            if not thin:
                break
            opn |= thin
            solid -= thin
        if self.den:
            opn, solid = self._den_alcove(opn, solid)
        self.solid = solid
        # pass 2: sight breaks (solid things standing in the open, never on a lane's middle or by a spot) and the
        # ground's own mix of grounds under it
        self.breaks = self._sight_breaks(opn)
        opn -= set(self.breaks)
        self.opn = opn
        mix = self._ground_mix(opn | set(self.breaks))
        # ---- paint: outside (the land's own ground, dressed lightly), the masses, the open places
        W = self.W
        for t in self.rect:
            m.clear_items(*W(*t), Z)
        groups_of = {}
        for t in solid:
            groups_of.setdefault(kind_of[t], set()).add(W(*t))
        rect_w = {W(*t) for t in self.rect}
        for kind, cells in sorted(groups_of.items()):
            WI._mass(m, cells, rect_w, MASS[kind], self.rng)
        for t, key in mix.items():
            m.ground[(*W(*t), Z)] = m.pick(key)
        for cells, key in self.patches:
            for t in cells & opn:
                m.ground[(*W(*t), Z)] = key if isinstance(key, int) else m.pick(key)
        self._dress_walls(solid)
        for t, item in sorted(self.breaks.items()):
            m.put(*W(*t), Z, item)
        # ---- the raised level (a mesa top), its ramps
        self.levels = {Z: {W(*t) for t in opn}}
        self.landings = []
        if self.hill:
            top = self.hill["cells"]
            m.hill(sorted(W(*t) for t in top), 6, ground=self.hill["ground"])
            self.levels[6] = {W(*t) for t in top}
            for (u, v, facing) in self.hill["ramps"]:
                wx, wy = W(u, v)
                from mapgen import RAMPS
                fdy = RAMPS[facing][2]
                m.ramp(wx, wy, Z, facing=facing, width=2, name=f"{self.gid}_{u}_{v}_{facing}")
                for i in (0, 1):
                    self.landings.append(((wx + i, wy - fdy, 6), (wx + i, wy + fdy, Z)))
        for (u, v, item, z) in self.things:
            p = (*W(u, v), z)
            if p in m.ground:
                m.clear_items(*p)
                m.put(*p, item)
        return self

    # -- pass 2: the dressing (the lead's look, 2026-12-07: "the insides are bare")
    def _never_block(self):
        """Open cells no sight break may stand on: each lane's 3-wide middle, 3 round every group and crowd spot, the
        hub, the gate, the plan's own things, the way down, the mesa's ramps."""
        keep = set()
        for pts, seed, sway in self.lanes:
            keep |= trail(pts, 3, seed, sway)
        for (name, u, v, r, band, route, content) in self.clearings:
            sp = []
            if isinstance(content, list):
                sp = (self.spots.get(name) or _ring_spots(u, v, r, len(content)))[:len(content)]
            elif content in ("crowd", "hub"):
                sp = [(u, v)]
            for (a, b) in sp:
                keep |= {(a + i, b + j) for i in range(-2, 3) for j in range(-2, 3)}
        hx, hy = self.named["hub"]
        keep |= {(hx + a, hy + b) for a in range(-5, 6) for b in range(-5, 6)}
        keep |= {(u + a, v + b) for (u, v) in self.gate for a in range(-5, 6) for b in range(-5, 6)}
        keep |= {(t[0] + a, t[1] + b) for t in self.keep for a in (-1, 0, 1) for b in (-1, 0, 1)}
        keep |= {(u + a, v + b) for (u, v, _i, _z) in self.things for a in (-1, 0, 1) for b in (-1, 0, 1)}
        if self.den:
            su, sv = self.den["stairs"]
            keep |= {(su + a, sv + b) for a in range(-3, 4) for b in range(-3, 4)}
        if self.hill:
            keep |= {(t[0] + a, t[1] + b) for t in self.hill["ways"] for a in range(-2, 3) for b in range(-2, 3)}
        return keep

    def _thin_training(self, m, routes, mine, cap):
        """A ground plays like Floor 1's of its type (Floor 2 walks, 2026-12-08: a level 38 met 18 Horned Grazers in sight on
        Grazing Downs, and the class grounds killed their own class alone; see SCREEN_CAP). While some screen (15 x 11)
        on the ground's open floor holds more than `cap` monsters outside its nest, the group with most monsters in the
        busiest such screen goes, never leaving a route with no group. The habits stay; only the count drops."""
        opn = [self.W(*t) for t in self.opn]
        mine[:] = [q for q in mine if q[3] != "nest"]                  # a nest stays thick: a place a party chooses

        def homes():
            return [(x + k[1], y + k[2], e) for e, _r, _g, _b in mine for kids, (x, y, z), *_ in [e] for k in kids if z == Z]

        removed = 0
        calm = [(self.W(u, v), band) for _n, u, v, _r, band, _rt, _g in self.clearings if band not in ("approach",)]
        lid = {}

        def cap_at(x, y):                                               # the band of the nearest clearing sets the cap
            if (x, y) not in lid:
                band = min(calm, key=lambda q: (q[0][0] - x) ** 2 + (q[0][1] - y) ** 2)[1] if calm else None
                hub = self.named.get("hub")
                first = hub is not None and max(abs(x - self.W(*hub)[0]), abs(y - self.W(*hub)[1])) <= CALM_REACH
                # round 5: every band near the hub, not just the calm one (a Mystic died beside the Gully's west bay,
                # a middle-band bay 16 tiles from the hub, with 12 wasps in sight; Floor 1's Mystic ground holds 1)
                lid[(x, y)] = min(cap, CALM_CAP) if band in ("calm", "middle") and first and self.c["type"] == "class" else cap
            return lid[(x, y)]

        while True:
            hs = homes()
            best, at = 0, None
            for (x, y) in opn:
                n = sum(1 for a, b, _e in hs if abs(a - x) <= 7 and abs(b - y) <= 5) - cap_at(x, y)
                if n > best:
                    best, at = n, (x, y)
            if best <= 0:
                break
            inside = {}
            for a, b, e in hs:
                if abs(a - at[0]) <= 7 and abs(b - at[1]) <= 5:
                    inside[id(e)] = inside.get(id(e), 0) + 1
            cand = [(inside.get(id(e), 0), -k, k) for k, (e, r, g, _b) in enumerate(mine)
                    if inside.get(id(e)) and len(routes[r]["groups"]) > 1]
            if not cand:
                break
            k = max(cand)[2]
            e, r, g, _b = mine.pop(k)
            m.monsters.remove(e)
            routes[r]["groups"].remove(g)
            self._groups -= 1
            removed += len(e[0])
        self.thinned = removed

    def _den_alcove(self, opn, solid):
        """The way down to the party cave in a dead end of its own (Floor 2 first walk, 2026-12-08: a Vanguard backing up
        in a fight on Hornpath Ridge's spine path stepped onto the cave's stairs in the middle of the path and died below
        among the party's monsters). The stairs move to the end of a one-wide passage, three deep, cut south into the rock
        beside a lane: rock on both sides and behind, the lane at its mouth, the nearest such spot to the plan's own. The
        cave below grows a gallery to the new foot of the stairs."""
        d = self.den
        su, sv = d["stairs"]

        def fits(u, v):
            if not (3 <= u <= self.w - 4 and 4 <= v <= self.h - 4):
                return False
            if (u, v - 3) not in opn or any((u + a, v - 3) in self.gate for a in (-1, 0, 1)):
                return False
            need = {(u + a, v + b) for a in (-1, 0, 1) for b in (-2, -1, 0, 1)}
            return need <= solid and not (need & set(self.forced))

        cand = sorted(((u, v) for u in range(su - 12, su + 13) for v in range(sv - 12, sv + 13) if fits(u, v)),
                      key=lambda q: (max(abs(q[0] - su), abs(q[1] - sv)), q))
        if not cand:
            raise ValueError(f"{self.gid}: no rock beside a lane near the cave's stairs to cut their alcove into")
        u, v = cand[0]
        cut = {(u, v - 2), (u, v - 1), (u, v)}
        opn = opn | cut
        solid = solid - cut
        cave = set(d["cells"]) | {(u, v), (u, v + 1)}
        cave |= trail([(su, sv + 1), (u, sv + 1), (u, v + 1)], 3, self.seed + 77, sway=0)
        d["cells"] = {q for q in cave if 2 <= q[0] <= self.w - 3 and 2 <= q[1] <= self.h - 3}
        d["old_stairs"], d["stairs"], d["mouth"] = (su, sv), (u, v), (u, v - 3)
        return opn, solid

    @staticmethod
    def _reach(cells, start):
        seen, todo = {start}, [start]
        while todo:
            x, y = todo.pop()
            for a, b in D4:
                q = (x + a, y + b)
                if q in cells and q not in seen:
                    seen.add(q)
                    todo.append(q)
        return seen

    def _sight_breaks(self, opn):
        """Small solid clumps (a mound, a thicket, a spur of rock, a carcass) standing in the open places and on the
        broad lanes' sides: a lane is never one straight open corridor (FW2) and a flock is never in plain sight of the
        next across open ground (FW1). Each stays clear of the lane's middle and of every spot, and is only kept if
        everything open is still joined to the gate. Returns {cell: item}."""
        kinds = self.theme.get("breaks")
        if not kinds:
            return {}
        keep = self._never_block() | self.extra_keep
        rng = random.Random(self.seed + 77)
        gap = self.theme.get("break_gap", 5)
        n = int(len(opn) * self.theme.get("break_rate", 1 / 100))
        start = min(self.gate)
        base = self._reach(opn, start)
        cand = sorted(t for t in opn - keep if t in base)
        rng.shuffle(cand)
        placed, centres, around = {}, [], []
        for t in cand:
            if len(centres) >= n:
                break
            if any(max(abs(t[0] - c[0]), abs(t[1] - c[1])) < gap for c in centres):
                continue
            k = kinds[len(centres) % len(kinds)]
            items, size = k[0], k[1]
            cells = [t]
            for _ in range(size - 1):
                nb = sorted({(c[0] + a, c[1] + b) for c in cells for a, b in D4} & opn - keep - set(cells) - set(placed))
                if nb:
                    cells.append(rng.choice(nb))
            rest = base - set(placed) - set(cells)
            if len(self._reach(rest, start)) != len(rest):
                continue
            for c in cells:
                placed[c] = rng.choice(items)
            if len(k) > 2:
                around.append((t, k[2]))
            centres.append(t)
        self.break_around = around
        self.break_count = (len(centres), n)
        return placed
    extra_keep = set()
    break_around = ()

    def _ground_mix(self, opn):
        """Two or three grounds over the trail ground (theme "mix": key, share, patch size, pull to the wall's foot):
        each kind is laid as small rough-edged blobs (never squares) at scattered places until it covers its share;
        grass spills its edges over the others (Map.edge_grounds)."""
        kind = {t: self.trail_key for t in opn}
        mix = self.theme.get("mix")
        if not mix:
            return kind
        rng = random.Random(self.seed + 303)
        dist = dist_map(self.rect - opn, self.rect)
        cells = sorted(opn)
        for k, (key, share, size, bias) in enumerate(mix):
            want, got, tries = int(len(opn) * share), 0, 0
            while got < want and tries < 4000:
                tries += 1
                u, v = rng.choice(cells)
                if bias and dist.get((u, v), 9) > 2 and rng.random() < bias * 2:
                    continue                                 # pulled to the wall's foot: most patches start there
                rx, ry = size * rng.uniform(0.6, 1.4), size * rng.uniform(0.5, 1.1)
                for t in blob(u + rng.random(), v + rng.random(), rx, ry, self.seed + 400 + tries, 0.4):
                    if kind.get(t) == self.trail_key:
                        kind[t] = key
                        got += 1
        seen = set()
        for t in cells:                                      # specks under five tiles go back to the trail ground
            if t in seen or kind[t] == self.trail_key:
                continue
            comp, todo = {t}, [t]
            while todo:
                x, y = todo.pop()
                for a, b in D4:
                    q = (x + a, y + b)
                    if q in kind and q not in comp and kind[q] == kind[t]:
                        comp.add(q)
                        todo.append(q)
            seen |= comp
            if len(comp) < 5:
                for q in comp:
                    kind[q] = self.trail_key
        return kind

    def _dress_walls(self, solid):
        """The walls are not all one stuff: at their foot the theme's own blocking things among the rocks (rim), and
        on the broad rock tops a tree, a bush or a bone here and there (ledge)."""
        m, W, rng = self.m, self.W, random.Random(self.seed + 91)
        # where the wall thins to a line of loose boulders (a fallen gap), they lie on the ground round them, not on a
        # strip of gravel
        for t in sorted(solid):
            p = (*W(*t), Z)
            if m.ground.get(p) in mapgen_ids("gravel") and m.items.get(p) and                     not any(m.ground.get((p[0] + a, p[1] + b, Z)) == WI.MOUNTAIN for a, b in D8):
                m.ground[p] = m.pick(self.trail_key)
                if rng.random() < 0.6:
                    m.clear_items(*p)
                    m.put(*p, rng.choice(self.theme.get("gap", BIG_STONES + [1822, 3698, DEAD_TREE])))
        rim = self.theme.get("rim")
        if rim:
            items, share = rim
            for t in sorted(solid):
                p = (*W(*t), Z)
                if m.ground.get(p) == WI.MOUNTAIN or t in self.forced:
                    continue
                if not any((t[0] + a, t[1] + b) in self.opn for a, b in D4) or rng.random() > share:
                    continue
                m.clear_items(*p)
                m.put(*p, rng.choice(items))
        inner = self.theme.get("inner")
        if inner:                                            # inside a thicket: a bigger tree, a bare patch, a stump
            items, share = inner
            for t in sorted(solid):
                p = (*W(*t), Z)
                if m.ground.get(p) == WI.MOUNTAIN or not m.items.get(p) or t in self.forced:
                    continue
                if not all((t[0] + a, t[1] + b) in solid for a, b in D8):
                    continue
                r = rng.random()
                if r < share:
                    m.clear_items(*p)
                    m.put(*p, rng.choice(items))
                elif r < share * 2.2:
                    m.clear_items(*p)
                    if r < share * 1.6:
                        m.put(*p, rng.choice(GRASS_TUFTS + DRY_TUFTS + PEBBLES))
        ledge = self.theme.get("ledge")
        if ledge:
            items, share = ledge
            for t in sorted(solid):
                p = (*W(*t), Z)
                if m.ground.get(p) != WI.MOUNTAIN or m.items.get(p) or rng.random() > share:
                    continue
                if all((t[0] + a, t[1] + b) in solid for a, b in D8):
                    m.put(*p, rng.choice(items))

    def place(self):
        """Groups, signs, the party cave and the named points (after build)."""
        m, c, W, gid = self.m, self.c, self.W, self.gid
        lo, hi = c["levels"]
        hx, hy = self.named["hub"]
        L = dict(id=gid, c=c, rect={W(*t) for t in self.rect}, loops=[], routes={}, levels=self.levels, boxes={},
                 clearings={}, landings=self.landings, design=True, gate={W(*t) for t in self.gate},
                 hub={W(hx + a, hy + b) for a in range(-4, 5) for b in range(-4, 5)} & self.levels[Z],
                 open=self.levels[Z], feature=self.feature)
        xs = [p[0] for p in L["rect"]]; ys = [p[1] for p in L["rect"]]
        for z in self.levels:
            L["boxes"][z] = {(x, y) for x in range(min(xs), max(xs) + 1) for y in range(min(ys), max(ys) + 1)}
        # ---- the party cave below
        party_z = None
        if self.den:
            party_z = 8
            self._cave(L)
        L["party_z"] = party_z
        # ---- groups
        routes = {r: dict(name=r, groups=[], crowd=[]) for r in self.routes}
        gates = self.all_gates
        # the gate stays quiet (Floor 2 first walk, 2026-12-08: a Dust Strider pack 6 tiles past the Flats hub killed a
        # lone Arcanist on its first steps out). A monster notices a player anywhere on its screen (8 tiles across, 6 up or
        # down) and a group stands within 2 of its spot, so no group may stand within QUIET_X tiles across or QUIET_Y up or
        # down of the hub or this ground's own gate: one that would is moved to the nearest open spot beyond that, on its
        # own level, 5 from the other groups (the count, the habits and the routes stay as the plan has them).
        hub_w0 = W(hx, hy)
        quiet_from = [hub_w0] + [W(*t) for t in self.gate]
        placed = []

        def too_near(x, y):                                     # a group's members stand up to 2 from its spot
            return any(abs(x - a) < QUIET_X + 2 and abs(y - b) < QUIET_Y + 2 for a, b in quiet_from)

        planned = []                                            # every group's own spot, before any is moved
        for (name_, u_, v_, r_, band_, route_, content_) in self.clearings:
            if isinstance(content_, list):
                z_ = self.hill_z(name_)
                for su_, sv_ in (self.spots.get(name_) or _ring_spots(u_, v_, r_, len(content_)))[:len(content_)]:
                    q_ = (*W(su_, sv_), z_)
                    if not (z_ == Z and too_near(q_[0], q_[1])):
                        planned.append(q_)

        def room(x, y, z, n):
            return sum(1 for a in range(-2, 3) for b in range(-2, 3) if (x + a, y + b) in self.levels[z]
                       and not m.items.get((x + a, y + b, z))) >= n
        mine = []                                               # (the spawn entry, its route, its spot) of this ground
        for (name, u, v, r, band, route, content) in self.clearings:
            z = self.hill_z(name)
            wx, wy = W(u, v)
            L["clearings"][(wx, wy, z)] = (name, band, r)
            if isinstance(content, list):
                spots = self.spots.get(name) or _ring_spots(u, v, r, len(content))
                for k, gi in enumerate(content):
                    su, sv = spots[k]
                    g = (*W(su, sv), z)
                    size = sum(n for _mon, n in c["groups"][gi])
                    if z == Z and too_near(g[0], g[1]):
                        starts = [W(*self.named[s]) for s in self.routes.values()]
                        cand = []
                        if not hasattr(self, "_lane_band"):            # round 5: a moved group keeps off the lanes
                            self._lane_band = {W(*t) for pts, seed, sway in self.lanes for t in trail(pts, 5, seed, sway)}
                        # best: off the lanes (round 5, 2026-12-08: the Gully's mouth-bay groups, moved out of the quiet,
                        # landed on the gully floor itself and stood on the climbers' way in), and clear of the route starts
                        for clear_start, gap, off in ((11, 5, True), (8, 5, True), (0, 5, True), (11, 5, False), (8, 5, False),
                                                      (0, 5, False), (0, 4, False)):
                            cand = sorted(((x, y) for (x, y) in self.levels[z] if not too_near(x, y)
                                           and not (off and (x, y) in self._lane_band)
                                           and all(max(abs(x - a), abs(y - b)) >= clear_start for a, b in starts)
                                           and all(max(abs(x - p[0]), abs(y - p[1])) >= gap for p in placed + planned if p[2] == z)
                                           and not any(max(abs(x - a), abs(y - b)) < 9 for a, b in gates)
                                           and room(x, y, z, size)),
                                          key=lambda q: (max(abs(q[0] - g[0]), abs(q[1] - g[1])), q))
                            if cand:
                                break
                        if not cand:
                            raise ValueError(f"{gid}: group {name} #{k} is too near the hub and has nowhere quieter to go")
                        self.moved.append((name, (su, sv), (cand[0][0] - self.ox, cand[0][1] - self.oy)))
                        g = (*cand[0], z)
                    placed.append(g)
                    if any(max(abs(g[0] - a), abs(g[1] - b)) < 9 for a, b in gates):
                        raise ValueError(f"{gid}: group {name} #{k} at {(su, sv)} is within 8 tiles of a gate")
                    WI.group(m, g, list(c["groups"][gi]), c["respawn"], z=z, open_=self.levels[z])
                    mine.append((m.monsters[-1], route, g, band))
                    routes[route]["groups"].append(g)
                    self._groups += 1
            elif content == "crowd":
                routes[route]["crowd"].append((wx, wy, z))
                m.points[f"crowd_{gid}_{route}_{len(routes[route]['crowd'])}"] = (wx, wy, z)
        if c["type"] in SCREEN_CAP:
            self._thin_training(m, routes, mine, SCREEN_CAP[c["type"]])
        # every route gets three crowd spots (Part 7, the in-game test): the plan's own first, then open spots near the
        # route's groups, never within 10 of the hub or 8 of a gate, 5 apart, with open ground all round
        hub_w = W(hx, hy)
        taken = [g for r in routes.values() for g in r["groups"]] + [c_ for r in routes.values() for c_ in r["crowd"]]
        for route in sorted(routes):
            r = routes[route]
            for z in sorted({g[2] for g in r["groups"]}, reverse=True):
                cells = self.levels[z]
                cand = sorted({(g[0] + a, g[1] + b) for g in r["groups"] if g[2] == z for a in range(-8, 9) for b in range(-8, 9)} & cells)
                for (x, y) in cand:
                    if len(r["crowd"]) >= 3:
                        break
                    if max(abs(x - hub_w[0]), abs(y - hub_w[1])) < 11 or any(max(abs(x - a), abs(y - b)) < 9 for a, b in gates):
                        continue
                    if any(max(abs(x - t[0]), abs(y - t[1])) < 3 and t[2] == z for t in taken):
                        continue
                    if m.items.get((x, y, z)) or not all((x + a, y + b) in cells for a, b in D8):
                        continue
                    r["crowd"].append((x, y, z))
                    taken.append((x, y, z))
                    m.points[f"crowd_{gid}_{route}_{len(r['crowd'])}"] = (x, y, z)
            if len(r["crowd"]) < 3:
                raise ValueError(f"{gid}: route {route} has room for only {len(r['crowd'])} crowd spots")
        for kids, (x, y, z), *_r in m.monsters:               # the gate stays quiet: no monster's home within 10 of the hub
            if z != Z or isinstance(kids, str):
                continue
            for k in kids:
                hx_, hy_ = x + k[1], y + k[2]
                if max(abs(hx_ - hub_w[0]), abs(hy_ - hub_w[1])) < 11:
                    raise ValueError(f"{gid}: a monster's home at {(hx_ - self.ox, hy_ - self.oy)} is within 10 tiles of the hub")
        # the ground's chest (chests.lua puts it there at start-up): beside the deepest quiet-enough clearing
        best = None
        for (name, u, v, r_, band, route, content) in self.clearings:
            if band not in ("middle", "deep", "nest") or not route:
                continue
            z = self.hill_z(name)
            far = max(abs(u - hx), abs(v - hy)) + (20 if z != Z else 0)
            for a, b in ((2, 2), (-2, 2), (2, -2), (-2, -2), (3, 0), (-3, 0), (0, 3), (0, -3)):
                q = (*W(u + a, v + b), z)
                if (q[0], q[1]) in self.levels[z] and not m.items.get(q) and q not in taken and                         all((q[0] + c_, q[1] + d_) in self.levels[z] for c_, d_ in D8):
                    if best is None or far > best[0]:
                        best = (far, q)
                    break
        if best:
            m.points[f"chest_{gid}"] = best[1]
            self.keep.add((best[1][0] - self.ox, best[1][1] - self.oy))
        for z in self.levels:                                 # a raised level's box (the in-game monster count reads it)
            if z not in (Z, party_z):
                bx = [t[0] for t in self.levels[z]]; by = [t[1] for t in self.levels[z]]
                m.points[f"level_{gid}_{z}_nw"] = (min(bx), min(by), z)
                m.points[f"level_{gid}_{z}_se"] = (max(bx), max(by), z)
        for route, start in self.routes.items():
            u, v = self.named[start]
            z = self.hill_z(start)
            routes[route]["start"] = (*W(u, v), z)
            m.points[f"loop_{gid}_{route}"] = (*W(u, v), z)
        L["routes"] = routes
        # each route starts within its ground type's danger budget (DESIGN.md 9.4; the in-game spawn-rule test): the summed
        # weight of the monsters whose home is within 10 tiles on the same level
        from balance import HABITS, budget
        homes = [(x + k[1], y + k[2], z, k[0]) for kids, (x, y, z), *_r in m.monsters if not isinstance(kids, str) for k in kids]
        def danger(sp):
            return round(sum(HABITS[n][1] for x, y, z, n in homes if z == sp[2] and max(abs(x - sp[0]), abs(y - sp[1])) <= 10), 1)
        busy = {t for r in routes.values() for t in r["crowd"]} | {(*m.points[k][:2], m.points[k][2]) for k in m.points if k == f"chest_{gid}"}
        for route, start in self.routes.items():
            sp = routes[route]["start"]
            band = next(cl[4] for cl in self.clearings if cl[0] == start)
            lim = budget(c["type"], band)
            if danger(sp) > lim:
                # the route starts where a player steps in: the nearest open tile at the edge of its first stop whose
                # danger fits the budget (never in the hub, never on a crowd spot or the chest)
                cells = self.levels[sp[2]]
                cand = sorted(((x, y) for (x, y) in cells if max(abs(x - sp[0]), abs(y - sp[1])) <= 18
                               and max(abs(x - hub_w[0]), abs(y - hub_w[1])) >= 7
                               and all((x + a_, y + b_) in cells for a_, b_ in D8) and not m.items.get((x, y, sp[2]))
                               and (x, y, sp[2]) not in busy),
                              key=lambda t: (max(abs(t[0] - sp[0]), abs(t[1] - sp[1])), t))
                for (x, y) in cand:
                    if danger((x, y, sp[2])) <= lim:
                        sp = (x, y, sp[2])
                        routes[route]["start"] = sp
                        m.points[f"loop_{gid}_{route}"] = sp
                        break
            d = danger(sp)
            if d > lim:
                self.problems.append(f"{gid} route {route}: danger {d} at its start {start} (budget {lim}, {band})")
        # ---- the hub: a sign, a fire and a bench; signs the plan asked for
        names = ", ".join(sorted(self.routes))
        m.clear_items(*W(hx + 2, hy - 2), Z)
        m.sign(*W(hx + 2, hy - 2), Z, f"{c['title']}. Levels {lo} to {hi}. Calm near the gate; the deeper you go, the more of "
               f"them there are. Hunting routes: {names}." + (f" {self.feature_hint}" if getattr(self, "feature_hint", "") else ""))
        # the hub's fire burns (a kettle over the flames, a real light): the gate is a safe place you can see at night,
        # while the ground beyond stays dark (Floor 2 first walk, 2026-12-08: the hubs' stone rings were cold and unlit)
        for (u, v, item) in ((hx - 2, hy - 1, HUB_FIRE), (hx + 2, hy + 1, BENCH)):
            if (u, v) in self.opn:
                m.clear_items(*W(u, v), Z)
                m.put(*W(u, v), Z, item)
        for (u, v, z, text) in self.signs:
            m.clear_items(*W(u, v), z)
            m.sign(*W(u, v), z, text)
        # ---- named points
        mid = self.named[self.feature] if self.feature in self.named and self.hill_z(self.feature) == Z else (hx, hy)
        L["camp"], L["centre"] = W(hx, hy), W(*mid)
        m.points["camp_" + gid] = (*W(hx, hy), Z)
        m.points[f"ground_{gid}_nw"] = (min(xs), min(ys), Z)
        m.points[f"ground_{gid}_se"] = (max(xs), max(ys), Z)
        gt = L["gate"]
        m.points[f"gate_{gid}"] = (sum(p[0] for p in gt) // len(gt), sum(p[1] for p in gt) // len(gt), Z)
        m.points[f"centre_{gid}"] = (*L["centre"], Z)
        # the plan's table for wilds.lua_data (crowd spots and each route's band), as designed.py's DESIGNS give it
        L["plan"] = dict(levels={z: dict(clearings=[cl for cl in self.clearings if self.hill_z(cl[0]) == z]) for z in self.levels},
                         routes=dict(self.routes), crowd_group=c["groups"][0])
        self.L = L
        return L

    def hill_z(self, name):
        return 6 if self.hill and name in self.hill.get("names", ()) else Z

    def dress(self):
        """Last: walk-over things on the open places and the land inside the rectangle, never on a spot or a way."""
        m, W, rng = self.m, self.W, self.rng
        busy = DG.keep_clear(m, Z) | {W(*t) for t in self.keep}
        for (a, b) in self.landings:
            busy |= {(p[0] + i, p[1] + j) for p in (a, b) for i in (-1, 0, 1) for j in (-1, 0, 1)}
        walk = {"grass": FLOWERS + PEBBLES, "dried": PEBBLES + SKULLS[:1], "dirt": PEBBLES + WI.WALKOVER["dirt"],
                "gravel": PEBBLES + [6475], "sand": PEBBLES + SKULLS[:2]}
        hub = {(self.named["hub"][0] + a, self.named["hub"][1] + b) for a in range(-3, 4) for b in range(-3, 4)}
        if self.hill and self.theme.get("top"):           # the raised level's own things (the mesa top's camp)
            solid_items, walk_items = self.theme["top"]
            top = self.levels[6]
            busy6 = {(p[0] + i, p[1] + j) for (a, b) in self.landings for p in (a, b) for i in range(-2, 3) for j in range(-2, 3)}
            busy6 |= {(x + i, y + j) for (x, y, z) in m.points.values() if z == 6 for i in (-1, 0, 1) for j in (-1, 0, 1)}
            busy6 |= {(x + k[1] + i, y + k[2] + j) for kids, (x, y, z), *_r in m.monsters if z == 6 and not isinstance(kids, str)
                      for k in kids for i in (-1, 0, 1) for j in (-1, 0, 1)}
            for (x, y) in sorted(top):
                if (x, y) in busy6 or m.items.get((x, y, 6)):
                    continue
                r = rng.random()
                if r < 0.035 and all((x + a, y + b) in top and (x + a, y + b) not in busy6 and not m.items.get((x + a, y + b, 6))
                                     for a in range(-2, 3) for b in range(-2, 3)):
                    m.put(x, y, 6, rng.choice(solid_items))
                elif r < 0.16:
                    m.put(x, y, 6, rng.choice(walk_items))
        # now and then a bush or a stone out in the open (only where 5 x 5 round it is open: it can never close a way)
        spr = getattr(self, "sprinkle", None) or {"grass": [3681, 3699, 1772], "dried": [1772, 1843, 3698],
                                                   "dirt": [1772, 1843, 1851]}.get(self.trail_key, [1772])
        for t in sorted(self.opn):
            p = W(*t)
            if rng.random() > 0.018 or p in busy or t in hub or t in self.gate or m.items.get((*p, Z)):
                continue
            if all((t[0] + a, t[1] + b) in self.opn for a in range(-2, 3) for b in range(-2, 3)):
                m.put(*p, Z, rng.choice(spr))
        for (t, pool) in self.break_around:                # round a mound its pores, round a carcass its bones...
            for (a, b) in rng.sample(D8, 3):
                q = (t[0] + a, t[1] + b)
                p = W(*q)
                if q in self.opn and p not in busy and not m.items.get((*p, Z)):
                    m.put(*p, Z, rng.choice(pool))
        # the theme's walk-over things: each ground ground under them gets its own (theme "walk": {ground key: items})
        own = self.theme.get("walk", {})
        rate = self.theme.get("walk_rate", self.dress_rate)
        for t in sorted(self.opn):
            p = W(*t)
            if p in busy or t in hub or t in self.gate or m.items.get((*p, Z)) or rng.random() > rate:
                continue
            g = m.ground.get((*p, Z))
            key = next((k for k in own if k != "*" and g in mapgen_ids(k)), "*")
            pool = own.get(key) or own.get("*") or walk.get(self.trail_key, PEBBLES)
            m.put(*p, Z, rng.choice(pool))
        for t in sorted(self.outside):                       # the land inside the box: a little of everything
            p = W(*t)
            if m.items.get((*p, Z)):
                continue
            r = rng.random()
            if r < 0.035:
                m.put(*p, Z, rng.choice(FLOWERS + PEBBLES))
            elif r < 0.05 and not any((t[0] + a, t[1] + b) in self.gate for a in range(-3, 4) for b in range(-3, 4)):
                m.put(*p, Z, rng.choice(self.outside_things))
    dress_rate = 0.035
    outside_things = [3681, 3699, 3700, 1772, 1843]

    def _cave(self, L):
        """The party cave (z 8) from self.den: dirt walls by dungeon.cave, stairs from the surface, eight chambers of
        groups, torches on the north and west walls, stalagmites in open space only, bones; nothing on a spot or a way."""
        m, c, W, gid = self.m, self.c, self.W, self.gid
        d = self.den
        z = 8
        cells = {W(*t) for t in d["cells"]}
        xs = [p[0] for p in cells]; ys = [p[1] for p in cells]
        x0, y0, x1, y1 = min(xs) - 1, min(ys) - 1, max(xs) + 1, max(ys) + 1
        for (x, y, zz) in m.ground:
            if zz == z and x0 - 6 <= x <= x1 + 6 and y0 - 6 <= y <= y1 + 6:
                raise ValueError(f"{c['den']}: the cave under {gid} would touch something already dug at {(x, y, z)}")
        DG.cave(m, cells, z)
        su, sv = d["stairs"]
        sx, sy = W(su, sv)
        for t in ((sx, sy), (sx, sy + 1)):
            if t not in cells:
                raise ValueError(f"{gid}: the cave stairs need floor at {t}")
        if (su, sv - 1) not in self.opn or (su, sv) not in self.opn:
            raise ValueError(f"{gid}: the way down needs open ground at {(su, sv - 1)} and {(su, sv)}")
        m.stairs(sx, sy, z, floor="cavefloor", name=f"den_{gid}")
        m.clear_items(sx, sy + 1, z)
        m.clear_items(sx, sy - 1, Z)
        m.ground[(sx, sy, Z)] = HOLE
        self.keep |= {(su + a, sv + b) for a in (-1, 0, 1) for b in (-2, -1, 0, 1)}
        L["den"] = ((sx, sy, Z), (sx, sy + 1, z))
        L["landings"].append(((sx, sy - 1, Z), (sx, sy + 1, z)))
        m.points[f"den_{gid}"] = (sx, sy, Z)
        m.points[f"den_{gid}_nw"] = (x0, y0, z)
        m.points[f"den_{gid}_se"] = (x1, y1, z)
        L["levels"][z] = cells
        L["boxes"][z] = {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}
        sign = next(((sx + a, sy + b) for a, b in ((1, -3), (-1, -3), (1, -4), (-1, -4), (1, -1), (-1, -1), (2, -1), (-2, -1))
                     if (sx + a - self.ox, sy + b - self.oy) in self.opn), None)
        if sign:
            m.clear_items(*sign, Z)
            m.sign(*sign, Z, f"{c['den']}. For a party. Levels {den_level(c)} and up. Bots are refused below.")
            self.keep.add((sign[0] - self.ox, sign[1] - self.oy))
        groups = []
        foot = (sx, sy + 1)
        for k, (u, v) in enumerate(d["groups"]):
            g = (*W(u, v), z)
            # nothing within a screen of the foot of the stairs, so a wrong step down can be climbed back
            if abs(g[0] - foot[0]) < 11 and abs(g[1] - foot[1]) < 9:      # members stand up to 2 from the spot
                others = [W(*q) for q in d["groups"]]
                cand = sorted((q for q in cells if not (abs(q[0] - foot[0]) < 11 and abs(q[1] - foot[1]) < 9)
                               and all(max(abs(q[0] - o[0]), abs(q[1] - o[1])) >= 5 for o in others + [p[:2] for p in groups])
                               and sum((q[0] + a, q[1] + b) in cells for a in range(-2, 3) for b in range(-2, 3)) >= 12),
                              key=lambda q: (max(abs(q[0] - g[0]), abs(q[1] - g[1])), q))
                if not cand:
                    raise ValueError(f"{gid}: a party-cave group stands within a screen of the stairs and has nowhere to go")
                self.moved.append(("cave chamber", (u, v), (cand[0][0] - self.ox, cand[0][1] - self.oy)))
                g = (*cand[0], z)
            WI.group(m, g, list(c["den_groups"][k % len(c["den_groups"])]) * c.get("den_repeat", 1), CAVE_RESPAWN, z=z, open_=cells)
            groups.append(g)
        L["party_groups"] = groups
        L["clearings"].update({g: ("chamber", "party", 3) for g in groups})
        avoid = DG.keep_clear(m, z) | {(sx + a, sy + b) for a in (-2, -1, 0, 1, 2) for b in (-1, 0, 1, 2, 3)}
        avoid |= {W(*t) for t in d.get("entry", ())}
        w_, h_ = x1 - x0 + 1, y1 - y0 + 1
        # pass 2: the cave's own floor in patches (dirt and earth among the cave dirt) and its own things, more of them
        free = sorted(c_ for c_ in cells - avoid if not m.items.get((*c_, z)))
        rng = random.Random(self.seed + 500)
        for k, (key, share) in enumerate(d.get("floors", [("dirt", 0.14)])):
            got, tries = 0, 0
            while got < len(free) * share and tries < 2000:
                tries += 1
                u, v = rng.choice(free)
                for t in blob(u + rng.random(), v + rng.random(), rng.uniform(1.2, 2.6), rng.uniform(1.0, 2.0), self.seed + 600 + tries, 0.4):
                    if t in cells and t not in avoid and not m.items.get((*t, z)) and m.ground.get((*t, z)) in DG.DIRT_FLOOR:
                        m.ground[(*t, z)] = m.pick(key)
                        got += 1
        DG.scatter(m, x0, y0, w_, h_, z, d.get("solid", DG.STALAGMITES), len(cells) // 50, solid=True, avoid=avoid)
        DG.scatter(m, x0, y0, w_, h_, z, d.get("loose", DG.BONES + DG.DEBRIS), len(cells) // 18, avoid=avoid)
        DG.hang_cave(m, x0, y0, w_, h_, z, spacing=6)
        if not hasattr(m, "caves"):
            m.caves = []
        m.caves.append(dict(id=gid, landing=(sx, sy + 1, z), groups=groups, box=(x0, y0, w_, h_)))


def mapgen_ids(key):
    from mapgen import ID
    v = ID[key]
    return set(v) if isinstance(v, list) else {v}


def _ring_spots(u, v, r, n):
    """n group spots round a clearing's middle (the middle first for one group)."""
    if n == 1:
        return [(u, v)]
    d = max(2, int(r * 0.55))
    return [(int(round(u + d * math.cos(2 * math.pi * k / n + 0.4))), int(round(v + d * math.sin(2 * math.pi * k / n + 0.4))))
            for k in range(n)]


def _cave_cells(pieces):
    out = set()
    for p in pieces:
        out |= p
    return out


def _joined(cells, start):
    """Only what is joined (4 ways) to start: a cave never has a pocket no one can reach."""
    seen, todo = {start}, [start]
    while todo:
        x, y = todo.pop()
        for a, b in D4:
            q = (x + a, y + b)
            if q in cells and q not in seen:
                seen.add(q)
                todo.append(q)
    return seen


# ---------------------------------------------------------------------------------------------------- the eight plans
def downs(g):
    """Grazing Downs (training, 35-41): open pasture in hedged fields either side of a drove road, a brook on its east
    side. FEATURE: the Shearing Fold, an old fenced fold in the west field where the grazers bed down."""
    g.feature = "the Shearing Fold"
    g.clear("hub", 22, 5, 3, 3, band="approach", groups="hub", shape=disc(22, 5, 3.2))
    g.path([(22, 1), (22, 5)], 3, sway=0)
    g.path([(22, 5), (21, 12), (23, 19), (20, 26), (22, 31)], 4)            # the drove road
    g.clear("north-west field", 12, 14, 6, 5, band="calm", route="nw", groups=[0, 1, 2], spots=[(8, 13), (9, 17), (13, 19)])
    g.clear("north-east field", 31, 13, 5, 5, band="calm", route="ne", groups=[3, 0, 1], spots=[(35, 11), (35, 15), (31, 18)])
    g.path([(21, 12), (16, 14)], 3)
    g.path([(22, 13), (27, 13)], 3)
    fold = g.clear("the Shearing Fold", 12, 27, 5.5, 6, band="middle", route="sw", groups=[2, 3, 0], spots=[(10, 27), (14, 31), (7, 31)])
    g.path([(20, 26), (16, 27)], 3)
    g.clear("south-east field", 31, 26, 5, 6, band="middle", route="se", groups=[1, 2, 3], spots=[(31, 24), (33, 29), (29, 29)])
    g.path([(21, 24), (27, 25)], 3)
    g.clear("brook meadow", 22, 34, 10, 3, band="deep", route="se", groups=[0, 1, 2, 3], spots=[(14, 34), (18, 35), (27, 35), (31, 33)])
    g.crowd("north-west crowd", 7, 18, "nw", to="north-west field")
    g.crowd("north-east crowd", 35, 10, "ne", to="north-east field")
    g.crowd("south-west crowd", 16, 23, "sw", to=(17, 27))
    g.crowd("south-east crowd", 35, 30, "se", to="south-east field")
    g.mass(blob(22, 35, 2.2, 1.2, 7, 0.1), "copse")                         # a hawthorn clump splits the meadow
    g.mass(trail([(40, 4), (38, 13), (40, 22), (38, 31), (33, 39)], 5, 11, sway=1.0) - g.open, "water")   # the brook
    # the fold: a fenced square with its gate to the drove (east), straw inside
    x0, y0, x1, y1 = 8, 24, 14, 29
    for u in range(x0, x1 + 1):
        for v in (y0, y1):
            g.thing(u, v, FENCE_H)
    for v in range(y0 + 1, y1):
        g.thing(x0, v, FENCE_V)
        if v not in (26, 27):
            g.thing(x1, v, FENCE_V)
    g.things = [t for t in g.things if not (t[0] == x1 and t[1] in (26, 27))]
    g.thing(10, 25, STRAW)
    g.thing(9, 28, TROUGH)
    g.spots["the Shearing Fold"] = [(11, 27), (17, 24), (16, 31)]
    g.patch(trail([(22, 5), (21, 12), (23, 19), (20, 26), (22, 31)], 2, 9, sway=1.0), "dirt")
    g.feature_hint = "The Shearing Fold is in the south-west field."
    g.outside_things = [3681, 3699, 3700, 3615, 3617]


def flats(g):
    """Strider Flats (Arcanist, 37-44): dusty scrapes in thorn brakes, one flock to a scrape, joined by a trail that
    goes round them in a ring (FW1: about a screen between flocks). FEATURE: the Dust Bowl, a sandy pan at the heart
    with a dead tree in the middle, where the trail's two arms meet and three flocks circle."""
    g.feature = "the Dust Bowl"
    g.clear("hub", 22, 5, 3, 3, band="approach", groups="hub", shape=disc(22, 5, 3.2))
    g.path([(22, 1), (22, 5)], 3, sway=0)
    g.path([(22, 5), (15, 7), (10, 11)], 3)
    g.path([(22, 5), (29, 7), (34, 11)], 3)
    g.clear("north-west scrape", 9, 13, 4, 3.5, band="calm", route="nw", groups=[0], spots=[(8, 13)])
    # (round 5 moved the far scrapes' second flocks into the middle scrapes; on live the Arcanist then died in the
    # south-west scrape after 19 kills, where round 4's layout had let it walk the whole route with 130 kills and no
    # death, so round 6 put round 4's flocks back)
    g.clear("west scrape", 7, 25, 4, 4, band="middle", route="nw", groups=[1], spots=[(6, 25)])
    g.clear("south-west scrape", 12, 34, 4.5, 3.5, band="deep", route="sw", groups=[3, 2], spots=[(14, 35), (8, 34)])
    g.clear("north-east scrape", 35, 13, 4, 3.5, band="calm", route="ne", groups=[1], spots=[(36, 13)])
    g.clear("east scrape", 36, 25, 4, 4, band="middle", route="ne", groups=[2], spots=[(37, 25)])
    g.clear("south-east scrape", 31, 34, 4.5, 3.5, band="deep", route="se", groups=[0, 3], spots=[(29, 35), (35, 34)])
    # the bowl's three flocks keep to its north half (round 4, 2026-12-08: an Arcanist died in the south-east scrape with
    # the bowl's south flock on the same screen as the scrape's two): the far scrapes see none of the bowl from inside
    bowl = g.clear("the Dust Bowl", 22, 24, 6.5, 5, band="nest", route="sw", groups=[2, 3, 0], spots=[(18, 22), (26, 22), (22, 20)])
    g.path([(9, 13), (7, 19), (7, 25)], 3)
    g.path([(7, 25), (9, 30), (12, 34)], 3)
    g.path([(35, 13), (36, 19), (36, 25)], 3)
    g.path([(36, 25), (35, 30), (31, 34)], 3)
    g.path([(12, 34), (17, 30), (19, 27)], 3)
    g.path([(31, 34), (27, 30), (25, 28)], 3)
    g.crowd("west crowd", 4, 19, "nw", to=(7, 19))
    g.crowd("south-west crowd", 15, 38, "sw", to="south-west scrape")
    g.crowd("east crowd", 39, 19, "ne", to=(36, 19))
    g.crowd("south-east crowd", 34, 38, "se", to="south-east scrape")
    g.thing(22, 25, DEAD_TREE)                                              # the dead tree in the bowl
    for (u, v) in ((19, 26), (25, 21), (24, 27), (17, 24)):
        g.thing(u, v, SKULLS[(u + v) % len(SKULLS)])
    g.feature_hint = "The Dust Bowl lies at the heart, where the two trails meet."
    g.outside_things = [3681, 3699, 1772, 3703, 3704]


def crags(g):
    """Ridgecat Crags (Vanguard, 42-50): a web of narrow rock trails between small hollows, cats alone in each; stand
    and trade blows. FEATURE: the Cat's Tor, a rock in the middle of a ring trail where the cats sun themselves, the
    bones of their kills round it."""
    g.feature = "the Cat's Tor"
    g.clear("hub", 25, 42, 3, 2.5, band="approach", groups="hub", shape=disc(25, 42, 3))
    g.path([(25, 46), (25, 42)], 3, sway=0)
    nodes = {
        "south-west hollow": (13, 36, 3, "calm", "sw", [0, 0], [(13, 35), (10, 37)]),
        "south-east hollow": (38, 36, 3, "calm", "se", [0, 0], [(37, 35), (40, 37)]),
        "west ledge": (8, 25, 3, "middle", "sw", [0, 0], [(7, 23), (9, 27)]),
        "lower crag": (19, 29, 2.5, "middle", "nw", [0, 0], [(18, 28), (21, 30)]),
        "upper crag": (33, 29, 2.5, "middle", "ne", [0, 0], [(32, 28), (35, 30)]),
        "east ledge": (44, 25, 3, "middle", "se", [0, 0], [(43, 23), (45, 27)]),
        "north-west hollow": (11, 12, 3, "deep", "sw", [0, 0], [(9, 11), (13, 13)]),
        "high hollow": (26, 8, 3.5, "deep", "ne", [0, 0, 0], [(23, 8), (29, 8), (26, 10)]),
        "north-east hollow": (41, 12, 3, "deep", "se", [0, 0], [(39, 11), (43, 13)]),
    }
    for name, (u, v, r, band, route, grp, spots) in nodes.items():
        g.clear(name, u, v, r, r * 0.85, band=band, route=route, groups=grp, spots=spots, rough=0.35)
    tor = g.clear("the Cat's Tor", 26, 19, 7, 6, band="deep", route="nw", groups=[0, 0, 0, 0, 0], spots=[(20, 19), (32, 19), (26, 14), (26, 24), (31, 24)])
    rock = blob(26, 19, 3.2, 2.4, 41, 0.2)
    g.mass(rock, "rock")
    links = [("hub", "south-west hollow", 2), ("hub", "south-east hollow", 2), ("south-west hollow", "west ledge", 2),
             ("south-west hollow", "lower crag", 2), ("south-east hollow", "upper crag", 2), ("south-east hollow", "east ledge", 3),
             ("lower crag", "the Cat's Tor", 3), ("upper crag", "the Cat's Tor", 3), ("west ledge", "lower crag", 2),
             ("east ledge", "upper crag", 2), ("north-west hollow", "high hollow", 3), ("high hollow", "north-east hollow", 2),
             ("the Cat's Tor", "high hollow", 2)]
    for a, b, wd in links:
        g.path([a, b], 2, sway=2.2)
    g.crowd("west crowd", 5, 18, "sw", to="west ledge")
    g.crowd("east crowd", 47, 18, "se", to="east ledge")
    g.crowd("north crowd", 18, 5, "nw", to="north-west hollow")
    g.crowd("north-east crowd", 34, 5, "ne", to="north-east hollow")
    g.path([(8, 25), (5, 18)], 2)
    g.path([(44, 25), (47, 18)], 2)
    g.path([(11, 12), (18, 5)], 2)
    g.path([(41, 12), (34, 5)], 2)
    for (u, v) in ((22, 16), (30, 22), (23, 23), (29, 15), (21, 21)):
        g.thing(u, v, SKULLS[(u * 3 + v) % len(SKULLS)])
    g.feature_hint = "The Cat's Tor stands in the middle; the cats hunt alone on the trails round it."
    g.outside_things = [1772, 1843, 3681, 1851, 3699]


def gully(g):
    """Blighthive Gully (Mystic, 44-52): a ravine 6 wide winding north from the gate, its wasps in side bays off it,
    thin at the mouth and thick round the hive (FW2: the lane is never walled off; nothing lives in it). FEATURE: the
    Hive Tree, a great dead tree at the head of the gully hung round with hive mounds, over the way down to the
    Blighthive."""
    g.feature = "the Hive Tree"
    g.clear("hub", 25, 42, 3, 2.5, band="approach", groups="hub", shape=disc(25, 42, 3))
    g.path([(25, 46), (25, 42)], 3, sway=0)
    g.path([(25, 41), (21, 34), (24, 26), (30, 19), (27, 12)], 6, sway=1.2)      # the gully floor
    bays = [("west mouth bay", 10, 35, 4.5, "calm", "sw", [0, 1, 5], (19, 35)),
            ("east mouth bay", 39, 33, 4.5, "calm", "se", [5, 4, 0], (24, 32)),
            ("west bay", 10, 22, 5, "middle", "sw", [1, 4, 2], (22, 25)),
            ("east bay", 41, 22, 5, "middle", "se", [4, 1, 2], (28, 22)),
            # the high bays open only onto the ways round, never onto the gully head (round 4, 2026-12-08: a lone Mystic
            # walking into the high west bay went by its mouth beside the Hive Tree and met 19 of the nest's wasps on
            # one screen); they sit far enough out that no tile of theirs has the nest on its screen
            ("high west bay", 10, 10, 4.5, "deep", "nw", [2, 1], None),
            ("high east bay", 44, 10, 4.5, "deep", "ne", [2, 4], None)]
    fixed = {"west mouth bay": [(8, 33), (11, 37), (13, 32)], "east mouth bay": [(41, 31), (38, 36), (43, 35)]}
    for name, u, v, r, band, route, grp, mouth in bays:
        g.clear(name, u, v, r, r * 0.85, band=band, route=route, groups=grp, rough=0.32,
                spots=fixed.get(name) or _ring_spots(u, v, r + 0.6, len(grp)))
        if mouth:
            # a bent neck, 3 wide, not a straight 4-wide mouth (round 5, 2026-12-08: wasps keep their distance and
            # shoot, and a straight mouth let a whole bay shoot into the gully floor): the elbow puts rock between
            # the bay and the lane, so wasps come out to the lane one at a time to see a climber
            ex = mouth[0] + (u - mouth[0]) // 2
            elbow = (ex, mouth[1] + (2 if v >= mouth[1] else -2))
            g.path([mouth, elbow, (u, v)], 3, sway=0.3)
    head = g.clear("the Hive Tree", 27, 9, 7, 4.5, band="nest", route="nw", groups=[3, 2, 3],
                   spots=[(24, 8), (30, 8), (27, 11)])
    # the ways round (Floor 2 first walk, 2026-12-08: a lone Mystic died twice at the Hive Tree, which stood across the
    # only way north): a narrower ravine up each side wall from the middle bays to the high bays, out of the nest's sight
    # for its whole length (the nest's groups sit round the tree and see 8 tiles across, the ravines keep 14 or more from
    # them), so the Hive Tree is a place a party chooses to go into
    g.path([(10, 22), (6, 18), (5, 14), (7, 11), (10, 10)], 3, sway=0.9)
    g.path([(41, 22), (46, 18), (47, 14), (46, 11), (44, 10)], 3, sway=0.9)
    g.routes["nw"] = "high west bay"
    g.thing(27, 7, DEAD_TREE)
    for k, (u, v) in enumerate(((25, 6), (29, 6), (24, 8), (30, 8), (26, 9))):   # the hive mounds round the tree
        g.thing(u, v, HIVE_MOUNDS[k % len(HIVE_MOUNDS)])
    for k, (u, v) in enumerate(((26, 6), (28, 6), (28, 8))):                     # webbing strung between them
        g.thing(u, v, WEBS[k])
    for k, (u, v) in enumerate(((23, 7), (31, 7), (25, 10), (29, 10), (22, 9), (32, 9), (27, 11))):
        g.thing(u, v, (HIVE_PORES + BLIGHT_SPOTS)[k % 4])
    g.crowd("west crowd", 6, 28, "sw", to="west bay")
    g.crowd("east crowd", 45, 28, "se", to="east bay")
    g.crowd("north-west crowd", 8, 5, "nw", to="high west bay")
    g.crowd("north-east crowd", 46, 5, "ne", to="high east bay")
    g.path([(10, 22), (6, 28)], 3)
    g.path([(41, 22), (45, 28)], 3)
    g.path([(10, 10), (8, 5)], 3)
    g.path([(44, 10), (46, 5)], 3)
    # the Blighthive (party cave): a comb of round cells joined by short necks, under the whole gully
    rng = random.Random(g.seed + 1)
    rows = [7, 14, 21, 28, 35, 41]
    cells_at = []
    for i, v in enumerate(rows):
        for u in (range(8, 46, 8) if i % 2 == 0 else range(12, 46, 8)):
            cells_at.append((u, v))
    comb = {}
    for (u, v) in cells_at:
        comb[(u, v)] = blob(u, v, 2.7, 2.0, g.seed + u * 7 + v, 0.15)
    cave = set().union(*comb.values())
    links = set()
    for a in cells_at:                                                      # each cell to its two nearest, some to a third
        near = sorted((b for b in cells_at if b != a), key=lambda b: (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2)
        for b in near[:2] + (near[2:3] if rng.random() < 0.35 else []):
            links.add(tuple(sorted((a, b))))
    for a, b in sorted(links):
        cave |= trail([a, b], 1.6, g.seed + a[0] + b[1], sway=0.4)
    entry = blob(27, 15, 2.5, 2, 7, 0.1)
    cave |= entry | trail([(27, 15), (28, 14)], 3, 3, sway=0)
    cave = {t for t in cave if 2 <= t[0] <= g.w - 3 and 2 <= t[1] <= g.h - 3}
    stairs = (27, 14)
    cave |= {stairs, (27, 15)}
    cave = _joined(cave, stairs)
    far = sorted((p for p in cells_at if p in cave), key=lambda p: -((p[0] - 27) ** 2 + (p[1] - 14) ** 2))
    pick = [p for p in far if abs(p[0] - 27) + abs(p[1] - 14) > 9][:8]
    g.den = dict(stairs=stairs, cells=cave, groups=pick, entry=entry, solid=DG.STALAGMITES + HIVE_MOUNDS + MUD_MOUNDS + WEBS,
                 loose=DG.BONES + COBWEBS + HIVE_PORES * 2 + BLIGHT_SPOTS * 2, floors=[("dirt", 0.16)])
    g.clear("way down", 27, 14, 1.5, rough=0.1, band="nest", groups="rest")
    g.path([(27, 12), (27, 15)], 3, sway=0)
    g.patch(head, "dirt")
    g.feature_hint = "The Hive Tree stands at the head of the gully; the way down to the Blighthive is under it."
    g.outside_things = [1772, 1843, 3703, 3704, 3681]


def ridge(g):
    """Hornpath Ridge (mixed, 40-48): a long spine of rock running east from the gate, a path winding along each flank,
    meadows bulging off the paths and two crooked saddles through the rock. FEATURE: the Horned Saddle at the far east
    end, where the flanks meet round a ring of horned skulls and the herd's old bone totem."""
    g.feature = "the Horned Saddle"
    g.clear("hub", 5, 19, 2.5, 3, band="approach", groups="hub", shape=disc(5, 19, 3))
    g.path([(0, 19), (5, 19)], 3, sway=0)
    north = [(5, 19), (9, 13), (17, 10), (26, 11), (35, 9), (45, 10), (51, 14), (54, 19)]
    south = [(5, 19), (9, 25), (18, 29), (27, 28), (36, 30), (45, 29), (51, 25), (54, 19)]
    g.path(north, 3, sway=2.2)
    g.path(south, 3, sway=2.2)
    for (u0, u1, s) in ((11, 21, 51), (26, 36, 52), (41, 50, 53)):                  # the spine: three lengths of rock
        g.mass(blob((u0 + u1) / 2, 19, (u1 - u0) / 2 + 0.5, 5.5, s, 0.25) - g.open, "rock")
    g.clear("north meadow", 17, 7, 5, 3, band="calm", route="nw", groups=[0, 1, 2], spots=[(14, 7), (19, 6), (18, 10)], rough=0.4)
    g.clear("high north meadow", 33, 7, 5.5, 2.5, band="middle", route="nw", groups=[3, 0, 4], spots=[(30, 7), (36, 7), (33, 9)], rough=0.4)
    g.clear("far north meadow", 46, 7, 4.5, 3, band="deep", route="ne", groups=[5, 1, 2], spots=[(46, 6), (43, 8), (49, 9)], rough=0.4)
    g.clear("south meadow", 18, 33, 5, 3.5, band="calm", route="sw", groups=[0, 3, 2], spots=[(15, 33), (21, 34), (19, 30)], rough=0.4)
    g.clear("low south meadow", 31, 34, 5.5, 3, band="middle", route="sw", groups=[4, 1, 0], spots=[(28, 34), (34, 35), (31, 31)], rough=0.4)
    g.clear("far south meadow", 45, 33, 4.5, 3.5, band="deep", route="se", groups=[5, 3, 4], spots=[(46, 35), (43, 32), (48, 31)], rough=0.4)
    g.path([(22, 11), (24, 15), (22, 20), (24, 25), (23, 28)], 3, sway=1.5)          # the crooked west saddle
    g.clear("west saddle", 23, 19, 2.5, 3, band="middle", route="sw", groups=[2, 1], spots=[(24, 15), (23, 23)])
    g.path([(38, 10), (40, 15), (38, 22), (39, 29)], 3, sway=1.5)                     # the middle saddle
    g.clear("middle saddle", 39, 19, 2.5, 3, band="deep", route="se", groups="rest")
    g.clear("the Horned Saddle", 53, 19, 4, 5, band="deep", route="ne", groups=[5, 0, 4, 3],
            spots=[(54, 15), (52, 23), (55, 21), (51, 17)])
    g.routes = {"nw": "north meadow", "ne": "far north meadow", "sw": "south meadow", "se": "far south meadow"}
    g.patch(trail(north[1:-1], 2, 61, sway=1.0) | trail(south[1:-1], 2, 62, sway=1.0), "dirt")
    g.crowd("north-west crowd", 11, 6, "nw", to="north meadow")
    g.crowd("north-east crowd", 52, 9, "ne", to=(51, 13))
    g.crowd("south-west crowd", 11, 33, "sw", to="south meadow")
    g.crowd("south-east crowd", 52, 29, "se", to=(51, 25))
    for k in range(10):                                                     # the ring of skulls
        a = 2 * math.pi * k / 10
        u, v = int(round(53 + 2.6 * math.cos(a))), int(round(19 + 3.2 * math.sin(a)))
        g.thing(u, v, SKULLS[k % len(SKULLS)])
    g.mass({(53, 19)}, "bones")
    g.thing(53, 19, BONE_TOTEM)
    # Hornpath Hollow (party cave): a long gallery under the spine with side chambers off it like a fish's bones
    spine = trail([(5, 21), (14, 19), (24, 22), (34, 19), (44, 21), (55, 20)], 4, g.seed + 3, sway=1.4)
    chambers = [(9, 12), (16, 29), (23, 11), (29, 30), (45, 11), (50, 29), (55, 12), (6, 29)]
    cave = set(spine)
    for k, (u, v) in enumerate(chambers):
        cave |= blob(u, v, 3.5, 2.8, g.seed + 40 + k, 0.2)
        stub_u = u + (2 if k % 2 else -2)
        cave |= trail([(u, v), (stub_u, 20)], 2, g.seed + k, sway=0.8)
    entry = blob(39, 22, 2.5, 2, 9, 0.1)
    stairs = (39, 19)
    cave |= entry | trail([(39, 19), (39, 22)], 3, 4, sway=0)
    cave = {t for t in cave if 2 <= t[0] <= g.w - 3 and 2 <= t[1] <= g.h - 3}
    cave = _joined(cave, stairs)
    g.den = dict(stairs=stairs, cells=cave, groups=chambers, entry=entry, solid=DG.STALAGMITES + BONE_HEAPS + [1822],
                 loose=DG.BONES + SKULLS + BONES_FLAT + LICHEN, floors=[("dirt", 0.14)])
    g.feature_hint = "The Horned Saddle is at the far east end; the way down to Hornpath Hollow is in the middle saddle."
    g.outside_things = [3615, 3617, 3619, 3681, 3699]
    g.sprinkle = [3681, 3699, 1772, 3615]


def steppe(g):
    """Dustwind Steppe (mixed, 46-54): three long grass lanes wandering west from the gate between low scrubby dunes,
    joined at the far west; strider flocks and cutthroat camps about a screen apart along them, the dunes between
    (FW1). FEATURE: the Dry Wells, three old stone well-heads in the middle lane; the great one is the way down."""
    g.feature = "the Dry Wells"
    g.clear("hub", 54, 20, 3, 3, band="approach", groups="hub", shape=disc(54, 20, 3.2))
    g.path([(59, 20), (54, 20)], 3, sway=0)
    g.path([(51, 17), (47, 10), (37, 8), (27, 9), (17, 8), (9, 10)], 6, sway=2.0)     # the north lane
    g.path([(50, 20), (40, 21), (31, 19), (22, 21), (12, 19)], 8, sway=2.0)          # the middle lane
    g.path([(51, 23), (47, 29), (37, 31), (27, 30), (17, 31), (9, 29)], 6, sway=2.0) # the south lane
    g.path([(9, 10), (11, 15), (12, 19)], 4, sway=1.2)                                 # where they meet, far west
    g.path([(12, 21), (11, 25), (9, 29)], 4, sway=1.2)
    g.clear("the Dry Wells", 31, 19, 3, 3, band="middle", route="ne", groups="rest", shape=set())
    for name, (u, v), band, route, grp, spots in (
            ("north lane camp", (10, 10), "deep", "nw", [1, 3], [(9, 9), (12, 11)]),
            ("north lane west flock", (25, 9), "middle", "nw", [0, 5], [(24, 8), (27, 9)]),
            ("north lane east flock", (40, 8), "calm", "ne", [2, 1], [(39, 8), (42, 9)]),
            ("west wells flock", (17, 20), "deep", "nw", [4, 3], [(16, 19), (18, 21)]),
            ("middle well flock", (34, 22), "middle", "ne", [0, 1], [(34, 21), (36, 23)]),
            ("east well camp", (41, 21), "middle", "se", [2, 5], [(40, 19), (42, 22)]),
            ("south lane camp", (10, 29), "deep", "sw", [3, 4], [(9, 28), (12, 29)]),
            ("south lane west flock", (25, 30), "middle", "sw", [2, 0], [(24, 30), (27, 30)]),
            ("south lane east flock", (40, 30), "calm", "se", [1, 5], [(39, 30), (42, 30)])):
        g.clear(name, u, v, 2, 2, band=band, route=route, groups=grp, spots=spots, shape=set())
    g.routes = {"nw": "north lane west flock", "ne": "north lane east flock", "sw": "south lane west flock",
                "se": "south lane east flock"}
    g.crowd("north-west crowd", 5, 9, "nw", to=(9, 10))
    g.crowd("north-east crowd", 35, 5, "ne", to=(35, 8))
    g.crowd("south-west crowd", 5, 31, "sw", to=(9, 29))
    g.crowd("south-east crowd", 35, 34, "se", to=(35, 31))
    # the cutthroats' camps: a hide tent and a fire at the lane's edge
    for (u, v) in ((13, 7), (44, 7), (13, 32), (44, 32), (47, 18)):
        g.thing(u, v, TENTS[(u + v) % len(TENTS)])
    for (u, v) in ((8, 12), (39, 10), (7, 27), (38, 28)):
        g.thing(u, v, CAMPFIRE)
    # the wells: a ring of stones round a mouth; the great well between four standing stones holds the stairs
    for (u, v) in ((21, 18), (38, 22)):
        for a, b in D8:
            g.mass({(u + a, v + b)}, "dune")
            g.thing(u + a, v + b, ROCKS[(a + 2 * b) % 4])
        g.mass({(u, v)}, "dune")
        g.thing(u, v, SKULLS[0])
    for (u, v) in ((30, 17), (32, 17), (30, 19), (32, 19)):
        g.thing(u, v, 1772)
        g.mass({(u, v)}, "dune")
    # The Dry Wells (party cave): a dry riverbed winding under the steppe, strung with round well shafts
    bed = [(u, int(round(20 + 9 * math.sin(u / 7.5)))) for u in range(4, 57, 3)]
    cave = trail(bed, 3, g.seed + 5, sway=0.5)
    wells = [(7, 12), (15, 28), (24, 10), (40, 29), (47, 12), (54, 26), (10, 31), (52, 7)]
    for k, (u, v) in enumerate(wells):
        cave |= disc(u, v, 4 if k < 6 else 3)
        near = min(bed, key=lambda p: (p[0] - u) ** 2 + (p[1] - v) ** 2)
        cave |= trail([(u, v), near], 2, g.seed + 20 + k, sway=0.6)
    stairs = (31, 18)
    entry = blob(31, 21, 2.5, 2.2, 11, 0.1)
    cave |= entry | trail([(31, 18), (31, 22)], 3, 5, sway=0)
    near = min(bed, key=lambda p: (p[0] - 31) ** 2 + (p[1] - 22) ** 2)
    cave |= trail([(31, 22), near], 3, 6, sway=0.4)
    cave = {t for t in cave if 2 <= t[0] <= g.w - 3 and 2 <= t[1] <= g.h - 3}
    cave = _joined(cave, stairs)
    g.den = dict(stairs=stairs, cells=cave, groups=wells, entry=entry, solid=DG.STALAGMITES + WIND_STONES + BRANCHES,
                 loose=DG.BONES + DG.DEBRIS + PEBBLES + CRACKS * 2, floors=[("sand", 0.12), ("dirt", 0.08)])
    g.clear("the great well", 31, 18, 1.2, rough=0.05, band="middle", groups="rest", shape=disc(31, 18, 1.5))
    g.patch(blob(30, 20, 7, 3, 71, 0.5) | blob(14, 9, 6, 2, 72, 0.5) | blob(42, 31, 7, 2, 73, 0.5), "dried")
    g.feature_hint = "The Dry Wells are in the middle lane; the great well between the four stones is the way down."
    g.outside_things = [3681, 3699, 3700, 1772]
    g.sprinkle = [3681, 3699, 1772, 3700]
    g.dress_rate = 0.05


def mesa(g):
    """Cutthroat Mesa (Ranger, 48-56): a broad ring of pale ground round a raised mesa, long sight lines everywhere,
    bone fields in its bays. FEATURE: Scarback's Lookout, the cutthroats' camp on the mesa top (a level up, a ramp
    from the south and one from the north), tents round a fire over the whole ground."""
    g.feature = "Scarback's Lookout"
    g.clear("hub", 25, 42, 3, 2.5, band="approach", groups="hub", shape=disc(25, 42, 3))
    g.path([(25, 46), (25, 42)], 3, sway=0)
    ring = [(25, 40), (14, 37), (8, 28), (9, 16), (16, 7), (26, 5), (37, 7), (43, 16), (43, 28), (36, 37), (25, 40)]
    g.path(ring, 7, sway=2.5)
    g.clear("west flat", 7, 22, 4, 6, band="calm", route="sw", groups=[0, 1, 2], spots=[(8, 30), (6, 22), (9, 14)], rough=0.45)
    g.clear("east flat", 45, 23, 4, 6, band="calm", route="se", groups=[3, 4, 5], spots=[(43, 30), (45, 22), (42, 14)], rough=0.45)
    # round 6 (2026-12-08): two posts at the flat's far ends, not three across it (a lone Ranger died in its middle with
    # 8 Cutthroats on it: all three posts and the north crowd within 10 tiles); the middle pair watches from the east rim
    g.clear("north flat", 26, 5, 7, 3, band="middle", route="nw", groups=[0, 2], spots=[(15, 6), (37, 6)], rough=0.45)
    g.clear("south flat", 25, 37, 6, 3, band="calm", route="sw", groups=[3, 4], spots=[(13, 35), (37, 35)], rough=0.45)
    # round 6 (2026-12-08): the bend keeps no post of its own. A lone Ranger died there with 7 Cutthroats on it: the west
    # flat's north post (9, 14), the bend's (12, 10) and the north flat's west post (17, 6) all stood within 8 tiles. The
    # bend's pair now keeps watch on the mesa top's north rim
    g.clear("north-west bend", 12, 10, 2, 2, band="middle", route="nw", groups=[], spots=[], shape=set())
    g.clear("north-east bend", 39, 10, 2, 2, band="middle", route="se", groups=[3], spots=[(39, 10)], shape=set())
    base = blob(25.5, 21.5, 12, 9, 91, 0.2)
    top = {t for t in base if all((t[0] + a, t[1] + b) in base for a in (-2, -1, 0, 1, 2) for b in (-2, -1, 0, 1, 2))}
    ys = min(max(v for u, v in top if u == x) for x in (25, 26))
    yn = max(min(v for u, v in top if u == x) for x in (25, 26))
    ways = {(25, ys + 1), (26, ys + 1)} | {(u, v) for u in (25, 26) for v in range(ys + 2, 38)}
    ways |= {(25, yn - 1), (26, yn - 1)} | {(u, v) for u in (25, 26) for v in range(5, yn - 1)}
    g.open |= ways
    g.hill = dict(cells=top, base=base - ways, ways=ways, ground="dried", ramps=[(25, ys + 1, "n"), (25, yn - 1, "s")],
                  names={"Scarback's Lookout", "west rim", "east rim", "north rim"})
    g.clear("Scarback's Lookout", 26, 21, 3, 2, band="deep", route="ne", groups=[3, 0], spots=[(22, 21), (30, 22)], shape=set())
    g.clear("west rim", 18, 19, 2, 2, band="deep", route="ne", groups=[1, 5], spots=[(18, 17), (17, 23)], shape=set())
    g.clear("east rim", 33, 20, 2, 2, band="deep", route="ne", groups=[2, 4, 1], spots=[(33, 17), (34, 23), (33, 20)], shape=set())
    g.clear("north rim", 25, 16, 2, 2, band="deep", route="ne", groups=[0, 5, 2], spots=[(22, 16), (29, 16), (25, 17)], shape=set())
    g.routes = {"sw": "west flat", "se": "east flat", "nw": "north flat", "ne": "Scarback's Lookout"}
    g.crowd("west crowd", 5, 9, "sw", to=(9, 14))
    g.crowd("east crowd", 46, 9, "se", to=(42, 14))
    g.crowd("north crowd", 20, 3, "nw", to=(20, 6))
    g.crowd("south crowd", 12, 38, "sw", to=(14, 36))
    for k, (u, v, rx, ry) in enumerate(((5, 19, 1.4, 2.2), (46, 26, 1.4, 2.2), (31, 3, 1.8, 1), (31, 38, 1.8, 1), (10, 33, 1, 1.5))):
        g.mass(blob(u, v, rx, ry, 100 + k, 0.2) - ways, "bones")
    for (u, v) in ((8, 26), (11, 18), (40, 18), (44, 29), (22, 6), (30, 36), (20, 37), (14, 9), (37, 9)):
        g.thing(u, v, SKULLS[(u + v) % len(SKULLS)])
    for (u, v, it) in ((24, 18, TENTS[0]), (28, 18, TENTS[1]), (20, 23, TENTS[2]), (26, 21, CAMPFIRE), (31, 24, BONE_TOTEM),
                       (23, 21, STRAW), (29, 23, STRAW), (27, 23, SKULLS[1]), (25, 19, BENCH)):
        g.thing(u, v, it, z=6)
    g.feature_hint = "Scarback's Lookout is on the mesa top: ramps up from the south and north flats."
    g.outside_things = [1772, 1843, 6415, 3681]
    g.sprinkle = [1772, 1843, 6415, 6416]
    g.dress_rate = 0.04


def canyon(g):
    """Bullrun Canyon (group, 52-60): a broad canyon floor that loops round a rock island, with alcoves off it, for a
    party of three or four. FEATURE: the Stampede Ribs, the ribs of a beast the size of a barn lying across the north
    channel, a lane through the middle of them; the way down to the Stampede Deeps is in the west bowl."""
    g.feature = "the Stampede Ribs"
    g.clear("hub", 54, 20, 3, 3, band="approach", groups="hub", shape=disc(54, 20, 3.2))
    g.path([(59, 20), (54, 20)], 3, sway=0)
    loop = [(51, 20), (44, 12), (31, 10), (18, 13), (10, 20), (16, 28), (30, 31), (43, 28), (51, 20)]
    g.path(loop, 8, sway=1.0)
    g.clear("north alcove", 30, 4, 4.5, 2.5, band="middle", route="nw", groups=[1, 4], spots=[(27, 4), (33, 4)])
    g.clear("north-west alcove", 9, 9, 3.5, 3, band="deep", route="nw", groups=[2, 5], spots=[(7, 8), (11, 10)])
    g.clear("south alcove", 24, 36, 4.5, 2.5, band="middle", route="se", groups=[3, 0], spots=[(21, 36), (27, 36)])
    g.clear("south-east alcove", 43, 35, 3.5, 2.5, band="middle", route="se", groups=[4], spots=[(43, 35)])
    bowl = g.clear("west bowl", 7, 21, 4, 5, band="nest", route="sw", groups=[5, 1], spots=[(6, 17), (6, 25)])
    for name, (u, v), band, route, grp in (
            ("north channel east", (40, 12), "middle", "ne", [0, 2]), ("the Stampede Ribs", (31, 10), "deep", "nw", [3, 1]),
            ("north channel west", (18, 13), "deep", "nw", [4, 0]), ("west turn", (11, 22), "nest", "sw", [2, 3]),
            ("south channel west", (17, 28), "deep", "sw", [5, 4]), ("south channel", (30, 31), "middle", "se", [0, 1]),
            ("south channel east", (40, 28), "middle", "se", [2, 5])):
        spots = [(u - 2, v - 1), (u + 2, v + 1)]
        g.clear(name, u, v, 3, 3, band=band, route=route, groups=grp, spots=spots, shape=set())
    g.routes = {"ne": "north channel east", "nw": "the Stampede Ribs", "sw": "west turn", "se": "south channel"}
    island = blob(30, 20, 11, 4.5, 121, 0.18) - trail(loop, 6, g.seed, sway=1.0)
    g.mass(island, "rock")
    for k, (u, v) in enumerate(((14, 18), (37, 30), (47, 15), (22, 29), (25, 12))):   # outcrops on the canyon floor
        g.mass(blob(u, v, 1.6, 1.4, 140 + k, 0.2), "rock")
    g.path([(31, 10), (30, 4)], 4)
    g.path([(18, 13), (9, 9)], 4)
    g.path([(30, 31), (24, 36)], 4)
    g.path([(43, 28), (43, 35)], 4)
    g.path([(10, 20), (7, 21)], 5)
    g.crowd("north-east crowd", 49, 9, "ne", to=(44, 12))
    g.crowd("north-west crowd", 15, 5, "nw", to=(18, 13))
    g.crowd("south-west crowd", 11, 33, "sw", to=(16, 28))
    g.crowd("south-east crowd", 50, 31, "se", to=(43, 28))
    g.path([(44, 12), (49, 9)], 3)
    g.path([(18, 13), (15, 5)], 3)
    g.path([(16, 28), (11, 33)], 3)
    g.path([(43, 28), (50, 31)], 3)
    # the ribs: curved bones standing up from both walls of the north channel, a lane left through the middle
    for k, u in enumerate((26, 28, 30, 32, 34, 36)):
        for v in (7, 13):
            g.mass({(u, v)}, "bones")
            g.thing(u, v, BONES_BIG[(k + v) % len(BONES_BIG)])
    g.mass({(24, 10)}, "bones")
    g.thing(24, 10, BONES_BIG[2])                                           # the skull end, west
    for (u, v) in ((27, 9), (33, 11), (29, 12), (35, 8)):
        g.thing(u, v, BONES_TIPS[(u + v) % len(BONES_TIPS)])
    # The Stampede Deeps (party cave): two broad galleries joined by three cross runs, a ladder for the herds
    top = trail([(6, 9), (13, 12), (20, 10), (27, 7), (34, 9), (44, 12), (54, 9)], 4, g.seed + 7, sway=2.5)
    bot = trail([(6, 31), (14, 28), (20, 30), (28, 33), (36, 31), (45, 28), (54, 31)], 4, g.seed + 8, sway=2.5)
    rungs = trail([(8, 9), (6, 20), (8, 31)], 4, 3, sway=2.0) | trail([(30, 9), (32, 20), (29, 31)], 4, 4, sway=2.0) |         trail([(53, 10), (55, 20), (53, 30)], 4, 5, sway=2.0)
    for k, (u, v) in enumerate(((18, 10), (30, 20), (42, 11), (53, 20), (18, 30), (42, 30), (53, 10), (53, 30))):
        rungs |= blob(u, v, 3.5, 2.8, g.seed + 60 + k, 0.3)                 # where the herds bed down
    entry = blob(8, 23, 2.5, 2, 13, 0.1)
    stairs = (7, 21)
    cave = top | bot | rungs | entry | trail([(7, 21), (8, 23)], 3, 6, sway=0)
    cave = {t for t in cave if 2 <= t[0] <= g.w - 3 and 2 <= t[1] <= g.h - 3}
    cave = _joined(cave, stairs)
    g.den = dict(stairs=stairs, cells=cave, groups=[(18, 10), (30, 20), (42, 11), (53, 20), (18, 30), (42, 30), (53, 10), (53, 30)],
                 entry=entry, solid=DG.STALAGMITES + DG.RUBBLE + BIG_STONES + BONE_HEAPS, loose=TRACKS * 2 + DG.BONES + DG.DEBRIS,
                 floors=[("dirt", 0.15)])
    g.clear("the way down", 7, 21, 1.3, rough=0.05, band="nest", groups="rest", shape=set())
    g.feature_hint = "The Stampede Ribs lie across the north channel; the way down to the Stampede Deeps is in the west bowl."
    g.outside_things = [1772, 1843, 1851, 6415]


BUSHES = [3681, 3699, 3700]
OAKS = [3615, 3617, 3619]
FIRS = [3614, 7024]
BOULDERS = [1772, 1843, 1851]
BIG_STONES = [8503, 8504, 8505, 8506]
# each place's dressing (pass 2): mix = grounds in patches over the trail ground (key, share, patch size, pull to the
# wall's foot); walk = walk-over things by the ground under them; breaks = (blocking things, tiles, things round it);
# rim = blocking things at the wall's foot (share); ledge = things on the broad rock tops (share)
THEMES = {
    "f2_downs": dict(   # sheep country: worn bare patches where the herds stand, hoof prints, cairns, lone oaks
        mix=[("dirt", 0.24, 2.0, 0.0)],
        walk={"grass": FLOWERS * 2 + GRASS_TUFTS + TRACKS, "dirt": TRACKS * 2 + PEBBLES + FLOWERS, "*": PEBBLES},
        walk_rate=0.15,
        breaks=[(CAIRNS[:1] + BIG_STONES, 1, GRASS_TUFTS), (OAKS, 1, FLOWERS), (BUSHES, 2), (BUSHES + [3615], 3, TRACKS)],
        break_rate=1 / 22, break_gap=3, rim=(BUSHES + OAKS, 0.25), inner=(OAKS + [3696], 0.08)),
    "f2_flats": dict(   # strider country: dust scrapes, nests in the tall grass, carcasses, cracked earth
        mix=[("grass", 0.26, 1.9, 0.15)],
        walk={"dried": DRY_TUFTS * 2 + CRACKS + TRACKS, "dirt": TRACKS + CRACKS + PEBBLES, "grass": DRY_TUFTS + GRASS_TUFTS},
        walk_rate=0.12,
        breaks=[(NESTS, 1, DRY_TUFTS), (TALL_GRASS, 2), (BONE_HEAPS, 1, BONES_FLAT + DG.BONES), (THORNS + [3698], 2)],
        break_rate=1 / 25, break_gap=3, rim=([9817, 3698, DEAD_TREE] + THORNS, 0.3), inner=([9817, DEAD_TREE, 3696] + NESTS, 0.08)),
    "f2_crags": dict(   # cat country: scree at the cliff foot, lichen, firs on the ledges, the cats' kills
        mix=[("grass", 0.28, 1.9, 0.15)],
        walk={"dirt": PEBBLES + LICHEN + TRACKS, "gravel": LICHEN * 2 + PEBBLES, "grass": GRASS_TUFTS + FLOWERS},
        walk_rate=0.105,
        breaks=[(BOULDERS, 2), (BIG_STONES, 1), (FIRS, 1), (BONE_HEAPS, 1, DG.BONES + BONES_FLAT)], break_rate=1 / 60,
        rim=(FIRS + BUSHES + BIG_STONES, 0.22), ledge=(FIRS + BUSHES + [1822], 0.09)),
    "f2_gully": dict(   # the blight: hive mounds and their pores, withered red trees, rot, webbing, resin on the ground
        mix=[("grass", 0.24, 1.9, 0.15)],
        walk={"dirt": BLIGHT_SPOTS + COBWEBS + HIVE_PORES + ROT_STUMPS + DG.BONES[:3], "grass": BLIGHT_SPOTS + ROT_STUMPS + COBWEBS},
        walk_rate=0.135,
        breaks=[(HIVE_MOUNDS, 1, HIVE_PORES + BLIGHT_SPOTS), (BLIGHT_TREES, 1, BLIGHT_SPOTS + ROT_STUMPS),
                (DEAD_TREES, 1, COBWEBS), (MUD_MOUNDS, 2, BLIGHT_SPOTS), (ROT_LOGS, 1, ROT_STUMPS)],
        break_rate=1 / 22, break_gap=3, gap=HIVE_MOUNDS + BLIGHT_TREES + MUD_MOUNDS + [1822], rim=(WEBS + BLIGHT_TREES + HIVE_MOUNDS, 0.35), ledge=(BLIGHT_TREES + DEAD_TREES + HIVE_MOUNDS, 0.1)),
    "f2_ridge": dict(   # the herd's ridge: hoof-worn paths, scree under the spine, cairns, horned skulls
        mix=[("dirt", 0.18, 2.0, 0.0), ("dried", 0.1, 1.9, 0.4)],
        walk={"grass": GRASS_TUFTS + FLOWERS + TRACKS + SKULLS + BONES_FLAT, "dirt": TRACKS * 2 + PEBBLES + SKULLS, "dried": DRY_TUFTS + SKULLS},
        walk_rate=0.15,
        breaks=[(CAIRNS, 1, GRASS_TUFTS), (FIRS + OAKS, 1), (BONE_HEAPS, 1, BONES_FLAT + SKULLS), (BUSHES, 2)], break_rate=1 / 25,
        break_gap=3, inner=(FIRS + [3696, 1822], 0.08),
        ledge=(FIRS + BUSHES + [1822], 0.09)),
    "f2_steppe": dict(  # the windy steppe: dry grass, cracked earth, tall grass and thorn, the herders' old cairns
        mix=[("dried", 0.24, 2.0, 0.0), ("dirt", 0.07, 2.0, 0.3)],
        walk={"grass": GRASS_TUFTS + DRY_TUFTS * 2 + TRACKS, "dried": DRY_TUFTS * 2 + CRACKS + TRACKS, "dirt": TRACKS + PEBBLES},
        walk_rate=0.12,
        breaks=[(TALL_GRASS, 2, DRY_TUFTS), (CAIRNS, 1, GRASS_TUFTS), ([3698] + THORNS, 2), (BUSHES + [3696], 3), (BONE_HEAPS, 1, BONES_FLAT)],
        break_rate=1 / 22, break_gap=3, rim=(TALL_GRASS + [3698], 0.3), inner=(TALL_GRASS + [DEAD_TREE, 1822], 0.1)),
    "f2_mesa": dict(    # the bone fields: wind-carved stones, cacti, cracked pale ground, bones everywhere
        mix=[("grass", 0.28, 1.9, 0.15)],
        walk={"dried": CRACKS * 2 + DRY_TUFTS + BONES_FLAT, "dirt": CRACKS + PEBBLES + BONES_FLAT, "grass": DRY_TUFTS},
        walk_rate=0.12,
        breaks=[(WIND_STONES, 1, CRACKS), (BONE_HEAPS, 1, BONES_FLAT + DG.BONES), (CACTI, 1), ([9817], 1), (BONES_BIG, 1, SKULLS)],
        break_rate=1 / 25, break_gap=3, gap=WIND_STONES + BONES_BIG + [9817],
        top=(WIND_STONES + BONE_HEAPS + BONES_BIG + [9817], CRACKS * 2 + BONES_FLAT + SKULLS + DRY_TUFTS + DG.BONES[:3]),
        rim=(WIND_STONES + [9817], 0.3), ledge=(WIND_STONES + CACTI, 0.08)),
    "f2_canyon": dict(  # the stampede's canyon: hoof prints everywhere, fallen boulders, carcasses, dead trees
        mix=[("grass", 0.28, 1.9, 0.15)],
        walk={"dried": TRACKS * 3 + CRACKS + BONES_FLAT, "dirt": TRACKS * 2 + PEBBLES, "gravel": LICHEN + PEBBLES},
        walk_rate=0.12,
        breaks=[(BIG_STONES, 1), (BOULDERS, 2), (BONE_HEAPS, 1, BONES_FLAT + DG.BONES), (DEAD_TREES, 1, BRANCHES[:0] + PEBBLES)],
        break_rate=1 / 25, break_gap=3, gap=BIG_STONES + DEAD_TREES + BONE_HEAPS, rim=(BIG_STONES + DEAD_TREES, 0.22),
        ledge=(FIRS + DEAD_TREES[:3] + [1822], 0.08)),
}


PLANS = {
    # id: (plan, boundary, inner masses, trail ground, boundary width)
    "f2_downs": (downs, "hedge", "copse", "grass", (3, 4)),
    "f2_flats": (flats, "brake", "brake", "dried", (3, 4)),
    "f2_crags": (crags, "rock", "rock", "dirt", (3, 5)),
    "f2_gully": (gully, "rock", "rock", "dirt", (3, 5)),
    "f2_ridge": (ridge, "copse", "copse", "grass", (3, 4)),
    "f2_steppe": (steppe, "hedge", "scrub", "grass", (3, 4)),
    "f2_mesa": (mesa, "dryrock", "dryrock", "dried", (3, 5)),
    "f2_canyon": (canyon, "rock", "rock", "dried", (3, 5)),
}


def build(ctx):
    """The "grounds" hook (maps/layout_floor.py): every Floor 2 ground, its party cave and the road to its gate.
    Returns the grounds' rectangles in world coordinates."""
    m = ctx["m"]
    rects, made = [], []
    for c in P.CAMPS:
        plan, edge, inner, trail_key, band = PLANS[c["id"]]
        g = Ground(ctx, c, edge, inner, trail_key, band)
        g.theme = dict(THEMES.get(c["id"], {}))
        plan(g)
        g.build()
        made.append(g)
        rects.append((g.ox, g.oy, g.w, g.h))
        pts = [(ctx["X0"] + x, ctx["Y0"] + y) for x, y in P.SPURS[c["id"]]]
        for a, b in zip(pts, pts[1:]):
            m.road(a, b, Z, key=ctx["path"], wind=False)
    all_gates = [g.W(*t) for g in made for t in g.gate]
    for g in made:
        g.all_gates = all_gates
        L = g.place()
        if not hasattr(m, "wilds"):
            m.wilds = []
        m.wilds.append(L)
    for g in made:
        g.dress()
    for g in made:
        if g.thinned:
            print(f"floor 2 grounds: {g.gid} ({g.c['type']}) let {g.thinned} monsters go to stay at {SCREEN_CAP[g.c['type']]} or fewer a screen")
    moved = [f"{g.gid} {n} {a}->{b}" for g in made for n, a, b in g.moved]
    if moved:
        print(f"floor 2 grounds: {len(moved)} groups moved out of the quiet round a hub or gate: " + "; ".join(moved))
    problems = [p for g in made for p in g.problems]
    if problems:
        raise ValueError("Floor 2 grounds: " + "; ".join(problems))
    return rects
