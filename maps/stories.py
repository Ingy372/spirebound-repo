"""Small stories in the open country (the second look, 2026-12-06: "would a Tibia veteran believe a person made this,
and is there anything here I have not seen in three other places?").

Each story is a handful of things that only make sense together, built from random choices so no two come out alike:
  cart      a cart off the track, its load spilled (crates split open, a barrel rolled away), the wheel ruts it left
            curving back toward the road
  meal      a camp left in the middle of a meal: the fire still going, a plate and bread on a stool, a bedroll, a pack
  grave     a mound with a stone, fresh flowers, and a line cut into the stone
  poacher   a poacher's cache at the edge of a wood: hides pegged out to dry, bones, a crate, a snare stake
  fallen    a tree come down in a storm, its crown lying in the grass, a woodsman's first cuts in it
Function first: never on a road, within two tiles of one, near a building, door, point, spawn, another story or
inside a ground, the town or a village (maps/country.py's rules). Its own random numbers.
"""
import math
import random

import dungeon as DG
import scenery as S
import spire_foot as SF
from country import _busy, _excluded, _free_area

MUD = 17238
EPITAPHS = [
    "Here lies Oswin Hale, who climbed to the fourth step of the Pass and came down to plant beans. He was right.",
    "For Brannagh, who carried water to the Watchtower every day of the long siege.",
    "Tomas, aged nine. He wanted to see the top.",
    "A climber with no name. We found him by the road with his sword still sheathed.",
]


def _cart(m, x, y, z, rng):
    angle = rng.random() * 2 * math.pi
    cx, cy = x + 5, y + 4
    m.put(cx, cy, z, 5543)
    for _ in range(rng.randint(3, 5)):                      # the spilled load, scattered on the downhill side
        a = angle + rng.uniform(-0.8, 0.8)
        d = rng.uniform(1.5, 3.5)
        tx, ty = int(round(cx + d * math.cos(a))), int(round(cy + d * math.sin(a)))
        if not m.items.get((tx, ty, z)):
            SF._place(m, tx, ty, z, rng.choice(SF.CRATES + [SF.BARREL, 3605, 3605]))
    back = angle + math.pi                                  # the ruts it left, two lines curving away
    for side in (-1, 1):
        for k in range(2, 9):
            bend = 0.12 * k * (1 if rng.random() < 0.5 else 1)
            a = back + bend
            tx = int(round(cx + k * math.cos(a) + side * math.sin(a)))
            ty = int(round(cy + k * math.sin(a) - side * math.cos(a)))
            if (tx, ty, z) in m.ground and m.ground[(tx, ty, z)] in S.GRASS_IDS and not m.items.get((tx, ty, z)):
                m.ground[(tx, ty, z)] = MUD
    return None


def _meal(m, x, y, z, rng):
    cx, cy = x + 4, y + 3
    S.patch(m, cx, cy, 2, 2, z, "dirt", wobble=0.7)
    m.put(cx, cy, z, 2003)                                  # the fire, still going, the pot on it (1998-2000 burn whoever steps in)
    sx, sy = cx + rng.choice((-2, 2)), cy + rng.choice((-1, 1))
    SF._place(m, sx, sy, z, SF.TABLE)
    SF._place(m, sx + (1 if sx < cx else -1) * 0, sy + 1, z, SF.CHAIR_N)
    for i in (2905, rng.choice([3600, 3582, 3607])):
        m.put(sx, sy, z, i)                                 # a plate and the food on the table
    SF._place(m, cx + rng.choice((-3, 3)), cy, z, rng.choice(SF.STRAW))
    SF._place(m, cx, cy + 2, z, SF.BENCH)
    SF._place(m, cx + 1, cy - 2, z, SF.BARREL)
    return (cx + 2, cy + 2) if rng.random() < 0.5 else None


def _grave(m, x, y, z, rng, epitaph):
    cx, cy = x + 4, y + 3
    for t in ((cx, cy), (cx, cy + 1)):
        m.ground[(t[0], t[1], z)] = 103
    m.put(cx, cy - 1, z, SF.STONE_BLOCK)
    for t in rng.sample([(cx - 1, cy), (cx + 1, cy), (cx - 1, cy + 1), (cx + 1, cy + 1), (cx, cy + 2)], 3):
        SF._place(m, t[0], t[1], z, rng.choice(S.FLOWERS))
    if rng.random() < 0.6:
        SF._place(m, cx + 2, cy - 1, z, rng.choice(S.TREES_BROAD))
    m.sign(cx + 1, cy + 2, z, epitaph) if not m.items.get((cx + 1, cy + 2, z)) else None
    return None


def _poacher(m, x, y, z, rng):
    cx, cy = x + 4, y + 3
    S.patch(m, cx, cy, 3, 2, z, "dirt", wobble=0.6)
    for t in ((cx - 2, cy - 1), (cx + 1, cy - 1)):
        SF._place(m, t[0], t[1], z, 24427)                  # hides pegged out to dry
    SF._place(m, cx + 2, cy + 1, z, rng.choice(SF.CRATES))
    for _ in range(4):
        SF._place(m, cx + rng.randint(-3, 3), cy + rng.randint(-2, 2), z, rng.choice(DG.BONES))
    SF._place(m, cx - 3, cy + 1, z, rng.choice(S.BUSHES))
    return (cx, cy + 2) if rng.random() < 0.4 else None


def _fallen(m, x, y, z, rng):
    cx, cy = x + 4, y + 3
    dx = rng.choice((-1, 1))
    m.put(cx, cy, z, rng.choice(S.TREES_DEAD))              # the stump
    for k in range(1, 4):                                   # the crown lying in the grass
        SF._place(m, cx + dx * k, cy + (k // 2), z, rng.choice([3737, 3751, 3754] if k > 1 else S.TREES_DEAD))
    SF._place(m, cx - dx, cy + 1, z, rng.choice([2264, 2290]))   # a first log cut and stacked
    return None


KINDS = ["cart", "meal", "grave", "poacher", "fallen"]
WORDS = {
    "meal": "Someone left in a hurry: the fire is still burning, the bread half eaten. Their tracks go toward the woods.",
    "poacher": "Hides pegged out to dry, well away from the road. Whoever set these snares does not want the Hunters' Hall to know.",
}


def build(m, box=(1000, 1000, 1400, 1400), z=7, spacing=20):
    rng = random.Random(6262)
    busy = _busy(m, z)
    rects = _excluded(m, box)
    x1, y1, x2, y2 = box
    spots = [(x, y) for y in range(y1 + 6, y2 - 14, 5) for x in range(x1 + 6, x2 - 14, 5)]
    rng.shuffle(spots)
    placed, k = [], 0
    epitaphs = list(EPITAPHS)
    for x, y in spots:
        if any(abs(x - a) < spacing and abs(y - b) < spacing for a, b, _k in placed):
            continue
        if not _free_area(m, x - 2, y - 2, 13, 11, z, busy, rects):
            continue
        kind = KINDS[k % len(KINDS)]
        if kind == "grave" and not epitaphs:
            kind = "fallen"
        k += 1
        sign = None
        if kind == "cart":
            sign = _cart(m, x, y, z, rng)
        elif kind == "meal":
            sign = _meal(m, x, y, z, rng)
        elif kind == "grave":
            sign = _grave(m, x, y, z, rng, epitaphs.pop(0))
        elif kind == "poacher":
            sign = _poacher(m, x, y, z, rng)
        else:
            sign = _fallen(m, x, y, z, rng)
        if sign and kind in WORDS and (sign[0], sign[1], z) in m.ground and not m.items.get((sign[0], sign[1], z)):
            m.sign(sign[0], sign[1], z, WORDS[kind])
        placed.append((x, y, kind))
        busy |= {(x + a, y + b) for a in range(-4, 14) for b in range(-4, 12)}
    return placed
