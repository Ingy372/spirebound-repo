"""Laying-in for skyrend (402): the sword's planes as it falls and stands, the ring it throws. Writes .local/review/fx_hand/base/."""
import math
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from lay import Lay, write

U = np.array([-0.17, -0.985])                               # from the point up the blade
V = np.array([0.985, -0.17])                                # across the blade, to the right
GROUND = (48, 55)


def sword(c, tip, light=False, buried=0):
    tip = np.array(tip, float)

    def at(along, across):
        return tip + U * along + V * across

    tmp = Lay(64)
    blade = [at(0, 0), at(8, -3.4), at(35, -3.4), at(35, 3.4), at(8, 3.4)]
    full = tmp.mask(blade)
    tmp.g[full] = "g"
    tmp.g[tmp.mask([at(0, 0), at(8, -3.4), at(35, -3.4), at(35, -0.6), at(2, 0)]) & full] = "l"
    tmp.line(at(5, 0), at(34, 0), "w", full)                # the fuller
    tmp.line(at(9, 2.6), at(34, 2.6), "d", full)            # the shadowed edge
    guard = tmp.mask([at(35, -8), at(38, -8.5), at(38, 8.5), at(35, 8)])
    tmp.g[guard] = "g"
    tmp.line(at(36, -7), at(36, 7), "l", guard)
    grip = tmp.mask([at(38, -1.8), at(46, -1.8), at(46, 1.8), at(38, 1.8)])
    tmp.g[grip] = "e"
    for k in (40, 42.5, 45):
        tmp.line(at(k, -1.8), at(k, 1.8), "d", grip)
    pommel = tmp.mask([at(46, -2.6), at(48.5, -3), at(50, 0), at(48.5, 3), at(46, 2.6)])
    tmp.g[pommel] = "g"
    tmp.dot(*at(48, -1), "l")
    allm = full | guard | grip | pommel
    if light:                                               # turning to light: no dark line, pale all through
        tmp.g[allm & ((tmp.g == "g") | (tmp.g == "d") | (tmp.g == "e"))] = "l"
        tmp.line(at(5, 0), at(48, 0), "w", allm)
    else:
        for part in (full, guard, grip, pommel):
            tmp.g[Lay.rim(part)] = "o"
    ys, xs = np.nonzero(allm)
    for y, x in zip(ys, xs):
        if buried and y > GROUND[1] + 1:
            continue                                        # the point is in the ground
        c.dot(x, y, tmp.g[y, x])


def ring(c, r, dashes=0, ch="l"):
    cx, cy = GROUND
    for a in range(0, 360, 2):
        if dashes and (a // dashes) % 2:
            continue
        x, y = cx + r * math.cos(math.radians(a)), cy + 2 + r * 0.42 * math.sin(math.radians(a))
        if c.g[int(round(y)) % 64, int(round(x)) % 64] == "." and 0 <= x < 64 and 0 <= y < 64:
            c.dot(round(x), round(y), ch)
            if not dashes and 0 <= y + 1 < 64 and c.g[int(round(y)) + 1 if round(y) + 1 < 64 else 63, int(round(x))] == ".":
                c.dot(round(x), round(y) + 1, "g")


def burst(c, r):
    cx, cy = GROUND
    pts = []
    for i in range(14):
        a = math.pi * i / 7
        rr = r if i % 2 == 0 else r * 0.4
        pts.append((cx + rr * math.cos(a), cy + 1 - rr * 0.55 * math.sin(a)))
    c.poly(pts, "g")
    pts = [(cx + (x - cx) * 0.6, cy + 1 + (y - cy - 1) * 0.6) for x, y in pts]
    c.poly(pts, "l")
    pts = [(cx + (x - cx) * 0.5, cy + 1 + (y - cy - 1) * 0.5) for x, y in pts]
    c.poly(pts, "w")


def streaks(c, tip, n):
    for k, off in enumerate((-6, 5, -2, 8)[:n]):
        a = np.array(tip, float) + U * (40 + 6 * k) + V * off
        c.line(a, a + U * (7 + 2 * k), "l" if k % 2 else "g")


def dots(c, pts):
    for x, y, ch in pts:
        c.dot(x, y, ch)


F = []
c = Lay(64); sword(c, (41, 14)); F.append(c)                                        # 0: high, only the point in sight
c = Lay(64); sword(c, (44, 34)); streaks(c, (44, 34), 0); F.append(c)                # 1: falling
c = Lay(64); sword(c, (48.5, 59), buried=1); burst(c, 13); streaks(c, (48.5, 59), 2)  # 2: it bites
dots(c, [(30, 50, "l"), (62, 48, "l"), (36, 60, "g"), (60, 61, "g")]); F.append(c)
c = Lay(64); ring(c, 10); sword(c, (48.5, 59), buried=1); burst(c, 7)                # 3: the ring starts out
dots(c, [(28, 46, "l"), (63, 44, "l"), (32, 62, "g"), (40, 44, "w")]); F.append(c)
c = Lay(64); ring(c, 15); sword(c, (48.5, 59), buried=1)                             # 4: standing, a glint on the guard
for i in range(-3, 4):
    c.dot(42 + i, 22, "w"); c.dot(42, 22 + i, "w")
dots(c, [(26, 42, "l"), (60, 40, "l"), (52, 60, "g"), (44, 60, "g")]); F.append(c)
c = Lay(64); ring(c, 15.5, dashes=20); sword(c, (48.5, 59), buried=1)                # 5: the ring breaks
dots(c, [(30, 36, "l"), (58, 34, "w")]); F.append(c)
c = Lay(64); sword(c, (48.5, 59), light=True, buried=1)                              # 6: the sword turns to light
dots(c, [(34, 30, "l"), (56, 26, "w"), (38, 14, "l"), (52, 40, "g"), (30, 50, "g")]); F.append(c)
c = Lay(64)                                                                          # 7: only a broken line of it is left
for k in range(4, 48, 7):
    a = np.array((48.5, 59)) + U * k
    c.line(a, a + U * 3, "l" if (k // 7) % 2 else "w")
dots(c, [(32, 24, "l"), (56, 18, "w"), (36, 8, "l"), (54, 36, "g"), (28, 44, "g"), (48, 56, "g"), (50, 57, "d")]); F.append(c)
c = Lay(64)                                                                          # 8: motes
dots(c, [(44, 40, "l"), (42, 26, "w"), (40, 12, "l"), (30, 18, "g"), (56, 12, "g"), (36, 34, "l"), (52, 28, "w"), (48, 56, "d"),
         (49, 57, "g"), (46, 50, "l")]); F.append(c)
write("skyrend", ["# skyrend (effect 402, 9 frames, two tiles tall): a tall golden sword dropping point-first and biting the ground.",
                  "# o the dark line, d dark gold, g gold, l pale gold, w white, e the red grip."],
      {"o": "4e2e08", "d": "a86a10", "g": "e8a81c", "l": "ffe070", "w": "fffbe0", "e": "b02418"}, F)
