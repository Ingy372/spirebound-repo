"""Floor 2's twelve secrets as real places (roadmap HL6). GM notes: never copy what is below into anything a player
reads (the wiki, the website, a sign): the riddles are the only way in (Jay, 2026-11-27: "the only hints i want for the
secrets need to be coded in thick riddles").

Each secret is a thing a player does at a real spot of Floor 2's land or Highrest. This file builds what the map needs
(the hidden rooms, the props, the named points); the doing is in scripts/spirebound/floor2_secrets.lua and the riddles,
names and rewards in lib/spirebound/floor2_secrets.lua.

   1 Dry Cistern      Highrest's square: dig the cracked flagstone with a shovel; a dry cistern lies under it (z 8).
   2 Strider Nest     the tor beside the barn's fold: a rope on the old iron pegs in its south face; a nest on top.
   3 Kneeling Stones  the standing stones: touch the five worn stones in the order of their worn hollows (1 to 5).
   4 Lost Lamb        the shepherds' fold: walk beside the lost lamb, at its pace, to its herd's bones in a dell.
   5 Rotten Lip       the Falls Mesa: walk out past the painted warning onto the jutting rock over the pool.
   6 Bone Chime       the Chime Mesa: strike the chime three times; something comes to listen.
   7 Hollow Bull      the scorched hollow: crawl in through the great bone pile into the carcass; wasps live there.
   8 Barn Pedlar      behind the barn: buy anything from the pedlar who pays no rent.
   9 Blazed Firs      the Shelf south of the river, west of the barn: five blazed firs lead to the last; wait there.
  10 Herd Pictures    the waterfall pool: a dark grotto under the falls; hold fire to the pictures on its wall.
  11 Fallen Colours   west of the herders' camp: lift the fallen tent of an old army.
  12 Creaking Plank   the rope bridge: the third plank from the west creaks; pry it up.

Hooked in by maps/layout_floor.py (HOOKS[2]["secrets"]) after the land, the town, the grounds and the tower part stand:
build(ctx) sets f2_secret_1..12 (each secret's spot, which layout_floor checks) and the helper points the script reads.
Nothing here is placed in a hunting ground's rectangle (the grounds are being reshaped inside theirs), on a road or a
named point; whole objects only; the two hidden rooms follow maps/hidden_places.py (floor + a one-tile shell walled in
ONE Map.autowall call; the grotto is a natural cave, dungeon.cave). Its own random numbers.
"""
import math
import random

import dungeon as DG
import scenery as S

Z, UP, DOWN = 7, 6, 8
STRAW = [5484, 5485, 5486]
SKULLS = [6970, 6974, 6975, 6976, 6977]
BONES_LONG = [6407, 6408, 6409, 6411, 6412, 6413, 6414]
BONES_BIG = [6394, 6395, 6397, 6398, 6402, 6419, 6420]
BONE_PILE = 10336          # a large pile of bones (blocks): the carcass's mouth, used to crawl in
HIVE = 13051               # a piece of insectoid hive, its cells showing: the wasps' nest inside the carcass
                           # (2026-12-23: 12961, the round hive, is a hole to the game and dropped a player to nothing)
HIDE_HEAP = 22470          # a heap of hides on poles (blocks): the old army's fallen tent
FIR = 3614
CRATE, BARREL, CHEST = 2519, 2523, 2472
STONE_PILE = 1822
RUBBLE = [6475, 6482]
ROCKSOIL = [4394, 4395]
D8 = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]


class Place:
    """What the secrets share: the map, the ground rectangles to keep out of, and a random source of their own."""

    def __init__(self, ctx):
        self.ctx, self.m = ctx, ctx["m"]
        self.X0, self.Y0 = ctx["X0"], ctx["Y0"]
        self.L = ctx.get("land")
        self.grounds = ctx.get("grounds") or []
        self.rng = random.Random(2606)

    def in_ground(self, x, y, margin=2):
        return any(gx - margin <= x < gx + gw + margin and gy - margin <= y < gy + gh + margin
                   for gx, gy, gw, gh in self.grounds)

    def need_open(self, name, x, y, z=Z):
        """A spot a secret stands on: outside every ground, off the roads, on ground."""
        if self.in_ground(x, y):
            raise ValueError(f"HL6 {name}: {(x, y, z)} is inside a hunting ground's rectangle")
        if (x, y, z) not in self.m.ground:
            raise ValueError(f"HL6 {name}: {(x, y, z)} has no ground")
        if (x, y, z) in self.m.road_tiles:
            raise ValueError(f"HL6 {name}: {(x, y, z)} is on a road")

    def point(self, name, p):
        self.m.points["f2_" + name] = p
        return p


def build(ctx):
    pl = Place(ctx)
    _cistern(pl)
    _nest(pl)
    _kneeling_stones(pl)
    _lamb(pl)
    _rotten_lip(pl)
    _chime(pl)
    _hollow_bull(pl)
    _pedlar(pl)
    _blazes(pl)
    _grotto(pl)
    _fallen_colours(pl)
    _plank(pl)
    missing = [k for k in range(1, 13) if f"f2_secret_{k}" not in pl.m.points]
    if missing:
        raise ValueError(f"HL6: secrets without a place: {missing}")


# ------------------------------------------------------------------------------------------- 1 the Dry Cistern
def _cistern(pl):
    """Under Shearing Square: a dry cistern, stone-walled, cobwebbed, with a rope to the street. The way down is
    the cracked flagstone (dug with a shovel, scripted); the way up a light at the rope's foot."""
    m = pl.m
    fx, fy, _ = m.points["f2_cracked_flagstone"]
    fl = set()
    for y in range(fy - 2, fy + 4):
        for x in range(fx - 4, fx + 5):
            if ((x - fx) / 4.6) ** 2 + ((y - fy - 0.5) / 3.1) ** 2 <= 1.0:
                fl.add((x, y))
    fl |= {(fx + 5, fy), (fx + 5, fy + 1), (fx + 6, fy), (fx + 6, fy + 1)}     # the inflow channel, dry
    if any((x, y, DOWN) in m.ground for x in range(fx - 6, fx + 8) for y in range(fy - 4, fy + 6)):
        raise ValueError("HL6 Dry Cistern: something already stands under Shearing Square on level 8")
    shell = {(x + a, y + b) for x, y in fl for a, b in D8} - fl
    for x, y in fl | shell:
        m.ground[(x, y, DOWN)] = m.pick("stonetile")
        m.clear_items(x, y, DOWN)
    m.autowall(sorted(shell), DOWN, "stone")
    entry = pl.point("cistern_entry", (fx, fy + 1, DOWN))                 # under the hole: where the rope lets you down
    back = (fx - 3, fy, DOWN)
    m.teleport(back, (fx, fy + 1, Z), "f2_cistern_exit")
    m.sign(fx - 4, fy + 1, DOWN, "A knotted rope hangs from the hole in the street above. Step on the light to climb up.")
    pl.point("secret_1", (fx, fy, Z))                                      # the flagstone itself (dug, not stepped on)
    keep = {entry[:2], back[:2], (fx - 4, fy + 1), (fx, fy)}
    # what a cistern that dried up keeps: silt heaps, a broken bucket chain's barrels, rubble, cobwebs
    for (x, y, iid) in ((fx + 3, fy - 1, BARREL), (fx + 3, fy + 2, CRATE), (fx + 6, fy + 1, STONE_PILE),
                        (fx - 2, fy - 1, RUBBLE[0]), (fx + 1, fy + 3, RUBBLE[1])):
        if (x, y) in fl and (x, y) not in keep:
            S.prop(m, x, y, DOWN, iid)
    out = DG.keep_clear(m, DOWN) | keep
    DG.scatter(m, fx - 5, fy - 3, 13, 8, DOWN, DG.COBWEBS, 4, avoid=out)
    DG.hang(m, fx - 5, fy - 3, 13, 8, DOWN, every=6)


# ------------------------------------------------------------------------------------------- 2 the Strider Nest
def _nest(pl):
    """The tor beside the barn's fold (the land's tor at local (112, 196)): its top is out of reach without a rope.
    The rope goes on the old iron pegs in its south face (the rock tile just south of the tor, scripted); the top has
    a nest of straw and bones and the rope back down."""
    m, L = pl.m, pl.L
    tor = {c for c in L.tors if abs(c[0] - 112) <= 12 and abs(c[1] - 196) <= 10}
    if not tor:
        raise ValueError("HL6 Strider Nest: the tor beside the barn is gone")
    cx = sum(c[0] for c in tor) / len(tor)
    best = None
    for x in sorted({c[0] for c in tor}):
        yT = max(y for (xx, y) in tor if xx == x)
        if not all((x + a, yT - b) in tor for a in (-1, 0, 1) for b in (0, 1, 2)):
            continue                                     # a broad stretch of the south face, not a corner
        foot = L.w(x, yT + 2)
        if (*foot, Z) not in m.ground or (*foot, Z) in m.road_tiles or pl.in_ground(*foot):
            continue
        score = abs(x - cx)
        if best is None or score < best[0]:
            best = (score, x, yT)
    if not best:
        raise ValueError("HL6 Strider Nest: no stretch of the tor's south face to climb")
    _s, x, yT = best
    pegs, foot = L.w(x, yT + 1), L.w(x, yT + 2)
    top, edge = L.w(x, yT - 1), L.w(x, yT)
    m.clear_items(*foot, Z)
    for p in (top, edge):
        m.clear_items(*p, UP)
    pl.point("secret_2", (*pegs, Z))                    # the pegs (a rope used on them)
    pl.point("nest_foot", (*foot, Z))
    pl.point("nest_top", (*top, UP))
    pl.point("nest_rope", (*edge, UP))                  # the rope tied off at the top, to climb down
    inner = [c for c in tor if all((c[0] + a, c[1] + b) in tor for a, b in D8)]
    nx, ny = min(inner, key=lambda c: (c[0] - cx) ** 2 + (c[1] - (yT - 3)) ** 2)
    nest = L.w(nx, ny)
    pl.point("nest", (*nest, UP))
    keep = {top, edge, nest}
    for i, (a, b) in enumerate(((0, 0), (1, 0), (0, 1), (-1, 0), (1, -1), (-1, 1))):
        p = (nest[0] + a, nest[1] + b, UP)
        if (nx + a, ny + b) in tor and p[:2] not in (top, edge):
            m.clear_items(*p)
            m.put(*p, STRAW[i % 3])
    rng = pl.rng
    for (x2, y2) in sorted(inner):
        p = (*L.w(x2, y2), UP)
        if p[:2] in keep or m.items.get(p) or rng.random() > 0.12:
            continue
        m.put(*p, rng.choice(BONES_LONG + SKULLS))


# ------------------------------------------------------------------------------------------- 3 the Kneeling Stones
KNEEL_ORDER = [4, 9, 1, 6, 3]     # the ring's stone numbers with 1, 2, 3, 4 and 5 worn hollows


def _kneeling_stones(pl):
    """The ring of standing stones on the Downs (floor2_country._standing_stones, centre local (31, 276)): five of
    them carry worn hollows (their look says how many, scripted); touched from one hollow to five, the ring answers."""
    m, L = pl.m, pl.L
    cx, cy = 31, 276
    stones = {}
    for i in range(10):
        if i == 7:
            continue
        a = 2 * math.pi * i / 10 + 0.2
        x, y = cx + int(round(6 * math.cos(a))), cy + int(round(4.5 * math.sin(a)))
        p = (*L.w(x, y), Z)
        if not any(it in (2152, 2263) for it, _a in m.items.get(p, [])):
            raise ValueError(f"HL6 Kneeling Stones: no standing stone at {p}")
        stones[i] = p
    for k, i in enumerate(KNEEL_ORDER, 1):
        pl.point(f"kneel_{k}", stones[i])
    pl.point("secret_3", (*L.w(cx, cy), Z))             # the cairn in the middle (it answers)


# ------------------------------------------------------------------------------------------- 4 the Lost Lamb
def _lamb(pl):
    """The shepherds' fold on the eastern Downs (floor2_country._downs_fold): a lost lamb bleats in it. Walked with at
    its own pace, it goes to a dell by the cliff where its herd's bones lie (the walk itself is scripted, its way
    found on the real map at start-up)."""
    m = pl.m
    fx, fy, _ = m.points["f2_downs_fold"]               # (x + 5, y + 5) of the fold
    home = (fx - 1, fy - 2, Z)
    pl.need_open("Lost Lamb home", *home[:2])
    m.clear_items(*home)
    pl.point("lamb_home", home)
    # the dell: a hollow by the cliff south-east of the fold, the herd's bones in it
    dx, dy = fx + 21, fy + 12
    cells = []
    for y in range(dy - 2, dy + 3):
        for x in range(dx - 3, dx + 4):
            if ((x - dx) / 3.4) ** 2 + ((y - dy) / 2.4) ** 2 <= 1.0 and (x, y, Z) in m.ground and \
                    (x, y, UP) not in m.ground and not pl.in_ground(x, y):
                cells.append((x, y))
    if len(cells) < 12 or (dx, dy) not in cells:
        raise ValueError(f"HL6 Lost Lamb: no room for the dell at {(dx, dy)}")
    for x, y in cells:
        m.clear_items(x, y, Z)
        m.ground[(x, y, Z)] = pl.rng.choice([4526, 4526, 4515, 4518])
    pl.point("secret_4", (dx, dy, Z))
    pl.point("lamb_dell", (dx, dy, Z))
    rng = pl.rng
    for i, (x, y) in enumerate(sorted(cells, key=lambda c: rng.random())):
        if (x, y) == (dx, dy) or i % 3:
            continue
        m.put(x, y, Z, rng.choice(SKULLS[1:] + BONES_LONG))      # all walkable: skulls and long bones


# ------------------------------------------------------------------------------------------- 5 the Rotten Lip
def _rotten_lip(pl):
    """On the Falls Mesa beside the falls: a jutting rock over the pool, a painted warning at its root. Stepping out
    onto its end drops you into the pool (scripted)."""
    m = pl.m
    lx, ly, _ = m.points["f2_falls_lip"]                # on the mesa, beside the falls
    # the jut: the first two missing top tiles west of the mesa's rim, three rows below the lip, over the pool
    for y in range(ly + 3, ly + 8):                     # (from the third row down: nearer, the river's shore takes the jut)
        row = [x for x in range(lx - 4, lx + 6) if (x, y, UP) in m.ground]
        if not row:
            continue
        rim = min(row)
        if (rim - 1, y, Z) in m.ground and (rim - 2, y, Z) in m.ground and m.ground[(rim - 2, y, Z)] in WATERS \
                and (rim, y - 1, UP) in m.ground:
            root, tip = (rim - 1, y), (rim - 2, y)
            break
    else:
        raise ValueError("HL6 Rotten Lip: no rim over the pool beside the falls")
    for p in (root, tip):
        m.ground[(*p, UP)] = pl.rng.choice(ROCKSOIL)
        m.clear_items(*p, UP)
    m.clear_items(rim, root[1], UP)
    sign = (rim, root[1] - 1)
    m.clear_items(*sign, UP)
    m.sign(*sign, UP, "Painted on the rock in big red letters: KEEP BACK. THE LIP IS ROTTEN.")
    m.put(*tip, UP, RUBBLE[0])                          # loose stones at the very end
    pl.point("secret_5", (*tip, UP))
    pl.point("lip_root", (*root, UP))
    # where the fall leaves you: the pool's west shore, by the path
    wx, wy, _ = m.points["f2_waterfall_pool"]
    pl.point("lip_landing", (wx, wy, Z))


WATERS = {4597, 4609, 4610} | set(range(4597, 4645))


# ------------------------------------------------------------------------------------------- 6 the Bone Chime
def _chime(pl):
    """The bone chime on the Chime Mesa (floor2_country._bone_chime): struck three times it rings out, and a wyrmling
    off the Roost comes to listen (scripted). The listener lands two tiles off; keep that tile clear."""
    m = pl.m
    tx, ty, tz = m.points["f2_bone_chime"]
    pl.point("secret_6", (tx, ty, tz))
    for p in ((tx + 3, ty - 2, tz), (tx - 3, ty - 2, tz)):
        if p in m.ground:
            m.clear_items(*p)
            pl.point("chime_listener", p)
            break


# ------------------------------------------------------------------------------------------- 7 the Hollow Bull
def _hollow_bull(pl):
    """In the scorched hollow under the Roost: the ribcage of a great beast lying on its side, its mouth a heap of
    bones. Use the heap to crawl in (scripted); inside, a wasps' nest (they wake), and the way back out the same way."""
    m = pl.m
    hx, hy, _ = m.points["f2_scorched_hollow"]
    ox, oy = hx + 1, hy - 2                              # the carcass: 7 x 5 beside the point, its mouth facing it
    inside = {(ox + a, oy + b) for a in (2, 3, 4) for b in (1, 2, 3)}
    ring = {(x + a, y + b) for x, y in inside for a, b in D8} - inside
    mouth = (ox + 1, oy + 2)
    for x in range(ox, ox + 7):
        for y in range(oy - 1, oy + 6):
            m.clear_items(x, y, Z)
            pl.need_open("Hollow Bull", x, y)
    for i, (x, y) in enumerate(sorted(ring)):
        if (x, y) == mouth:
            m.put(x, y, Z, BONE_PILE)
        else:
            m.put(x, y, Z, BONES_BIG[i % len(BONES_BIG)])
    m.put(ox + 4, oy + 2, Z, HIVE)
    pl.point("secret_7", (*mouth, Z))
    pl.point("bull_inside", (ox + 2, oy + 2, Z))
    pl.point("bull_outside", (ox, oy + 2, Z))
    pl.point("bull_nest", (ox + 4, oy + 2, Z))


# ------------------------------------------------------------------------------------------- 8 the Barn Pedlar
def _pedlar(pl):
    """Behind the barn (floor2_country._barn, the barn at local (78, 200), 13 x 9), out of sight of the path: a
    pedlar's pitch with no roof, her goods on crates. The pedlar herself is placed at start-up (scripted)."""
    m, L = pl.m, pl.L
    bx, by = L.w(78, 200)
    sx, sy = bx + 4, by - 4                              # four tiles north of the barn's north wall
    spots = [(sx + a, sy + b) for a in range(0, 5) for b in (0, 1)]
    for x, y in spots:
        pl.need_open("Barn Pedlar", x, y)
        m.clear_items(x, y, Z)
    for x, y, iid in ((sx, sy, CRATE), (sx + 1, sy, CRATE), (sx + 3, sy, BARREL), (sx + 4, sy, STRAW[0]),
                      (sx + 4, sy + 1, STRAW[1])):
        m.put(x, y, Z, iid)
    pl.point("pedlar", (sx + 2, sy + 1, Z))
    pl.point("secret_8", (sx + 2, sy + 1, Z))


# ------------------------------------------------------------------------------------------- 9 the Blazed Firs
BLAZES = [(2070, 1180), (2063, 1176), (2057, 1180), (2050, 1175), (2046, 1168)]


def _blazes(pl):
    """On the Shelf south of the river, west of the barn: five firs in a wandering line, each with a blaze cut in
    its bark that points at the next (their looks, scripted); the last stands near the river bank. Beside it the
    patient find what the blazer hid."""
    m = pl.m
    for k, (x, y) in enumerate(BLAZES, 1):
        pl.need_open("Blazed Firs", x, y)
        if (x, y, UP) in m.ground:
            raise ValueError(f"HL6 Blazed Firs: {(x, y)} lies under raised rock")
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                if (a or b) and (x + a, y + b, Z) in m.ground and (x + a, y + b, UP) not in m.ground:
                    m.items[(x + a, y + b, Z)] = [it for it in m.items.get((x + a, y + b, Z), [])
                                                  if it[0] not in _blockers()]
        m.clear_items(x, y, Z)
        m.put(x, y, Z, FIR)
        pl.point(f"blaze_{k}", (x, y, Z))
    x, y = BLAZES[-1]
    pl.point("secret_9", (x, y, Z))


_BLOCK = None


def _blockers():
    global _BLOCK
    if _BLOCK is None:
        import wilds
        _BLOCK = wilds.blockers()
    return _BLOCK


# ------------------------------------------------------------------------------------------- 10 the Herd Pictures
def _grotto(pl):
    """At the waterfall pool: a stair down in the rocks beside the falls into a dark grotto under the pool (z 8, a
    natural cave, no lamps). On its far wall, pictures of the herd; fire held to them wakes them (scripted)."""
    m = pl.m
    hole = None
    lx, ly, _ = m.points["f2_falls_lip"]
    y = ly
    for x in range(lx - 11, lx - 3):                    # the shore just west of the falling water
        near = [(x + a, yy + b) for yy in (y, y - 1) for a in (-1, 0, 1) for b in (-1, 0, 1)]
        if all((q[0], q[1], Z) in m.ground and m.ground[(q[0], q[1], Z)] not in WATERS | {1128}
               and (q[0], q[1], UP) not in m.ground for q in near) \
                and (x, y, Z) not in m.road_tiles and (x, y - 1, Z) not in m.road_tiles:
            hole = (x, y)                                # the last one: nearest the falls, clear of rock and water
    if not hole:
        raise ValueError("HL6 Herd Pictures: no shore beside the falls for the way down")
    hx, hy = hole
    must = [(hx, hy), (hx, hy + 1), (hx + 4, hy + 4), (hx + 7, hy + 5)]
    cells = DG.blob(hx - 4, hy - 1, 14, 10, must, random.Random(1010), fill=0.6, seed=4)
    if any((x, y, DOWN) in m.ground for x in range(hx - 6, hx + 12) for y in range(hy - 3, hy + 11)):
        raise ValueError("HL6 Herd Pictures: something already stands under the pool on level 8")
    DG.cave(m, cells, DOWN)
    m.stairs(hx, hy, DOWN, floor="cavefloor")
    pl.point("grotto_stair", (hx, hy, Z))
    # the pictures: the wall piece north of the grotto's easternmost floor
    east = max(cells, key=lambda c: (c[0], -c[1]))
    wall = next(((east[0], y) for y in range(east[1] - 1, east[1] - 4, -1) if (east[0], y) not in cells), None)
    if not wall or (*wall, DOWN) not in m.ground:
        raise ValueError("HL6 Herd Pictures: no wall for the pictures")
    pl.point("secret_10", (*wall, DOWN))
    pl.point("grotto_pictures_floor", (*east, DOWN))
    keep = {(hx, hy), (hx, hy + 1), (hx, hy - 1), east, wall}
    for (x, y, iid) in ((hx + 3, hy + 3, SKULLS[1]), (hx + 5, hy + 2, BONES_LONG[2]), (hx + 1, hy + 4, STONE_PILE),
                        (east[0] - 2, east[1] + 1, BONES_LONG[5])):
        if (x, y) in cells and (x, y) not in keep and not m.items.get((x, y, DOWN)):
            m.put(x, y, DOWN, iid)


# ------------------------------------------------------------------------------------------- 11 the Fallen Colours
def _fallen_colours(pl):
    """West of the herders' camp, on the open Shelf: what is left of an old army's camp. A fallen tent of hide and
    canvas on its poles (lifted, scripted), broken stones of a fire ring, a skull."""
    m, L = pl.m, pl.L
    cx, cy = L.w(188, 202)
    for x in range(cx - 3, cx + 4):
        for y in range(cy - 2, cy + 3):
            pl.need_open("Fallen Colours", x, y)
            m.clear_items(x, y, Z)
    m.put(cx, cy, Z, HIDE_HEAP)
    for x, y, iid in ((cx - 2, cy + 1, STONE_PILE), (cx + 2, cy - 1, STONE_PILE), (cx + 2, cy + 1, SKULLS[0]),
                      (cx - 2, cy - 1, RUBBLE[1])):
        m.put(x, y, Z, iid)
    pl.point("secret_11", (cx, cy, Z))


# ------------------------------------------------------------------------------------------- 12 the Creaking Plank
def _plank(pl):
    """The rope bridge over the Hornwater's gorge (floor2_country._rope_bridge, one level up): the third plank from
    the west end creaks underfoot and comes up (scripted). Nothing to build; its place is named."""
    m, L = pl.m, pl.L
    xw, xe, y = L.bridge
    if xe - xw < 5:
        raise ValueError("HL6 Creaking Plank: the bridge is too short")
    p = (*L.w(xw + 3, y), UP)
    if m.ground.get(p) not in (2259, 2260):
        raise ValueError(f"HL6 Creaking Plank: no plank at {p}")
    pl.point("secret_12", p)
