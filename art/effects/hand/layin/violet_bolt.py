"""Laying-in for violet_bolt (408): the fork's path and the flash at its foot. Writes .local/review/fx_hand/base/."""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from lay import Lay, write

A = [(30, 0), (34, 9), (29, 15), (38, 24), (33, 30), (43, 40), (40, 44), (48, 52)]
A_FORK = [(38, 24), (46, 27), (44, 33), (53, 38)]
B = [(34, 0), (30, 8), (37, 14), (33, 22), (42, 30), (38, 37), (46, 43), (48, 52)]
B_FORK = [(33, 22), (26, 27), (28, 34), (21, 40)]
FOOT = (48, 53)


def bolt(c, pts, thick):
    """thick 3: violet, pale, white heart; 2: pale and white; 1: white only; 0: a broken violet trace."""
    if thick >= 3:
        c.path(pts, "v", 5)
    if thick >= 2:
        c.path(pts, "l", 3)
    if thick >= 1:
        c.path(pts, "w", 1)
    if thick == 0:
        c.path(pts, "v", 1)


def star(c, cx, cy, r, ch, n=8, turn=0.0, inner=0.38, squash=0.8):
    pts = []
    for i in range(n * 2):
        a = turn + math.pi * i / n
        rr = r if i % 2 == 0 else r * inner
        pts.append((cx + rr * math.cos(a), cy - rr * math.sin(a) * squash))
    return c.poly(pts, ch)


def flash(c, r, turn=0.0):
    star(c, *FOOT, r, "v", turn=turn)
    if r > 4:
        star(c, *FOOT, r - 2.5, "l", turn=turn)
    if r > 6:
        star(c, *FOOT, r - 5, "w", turn=turn)


def sparks(c, pts):
    for x, y, ch in pts:
        c.dot(x, y, ch)


def cut(c, boxes):
    """Break a stroke: rub out small boxes along it."""
    for x0, y0, x1, y1 in boxes:
        c.g[y0:y1 + 1, x0:x1 + 1] = "."


F = []
c = Lay(64)                                                 # 0: the leader feels its way down
bolt(c, A[:5], 1)
sparks(c, [(34, 32, "l"), (36, 35, "v"), (31, 6, "l"), (28, 13, "v")])
F.append(c)
c = Lay(64)                                                 # 1: the strike
bolt(c, A_FORK, 2)
bolt(c, A, 3)
flash(c, 9)
sparks(c, [(36, 50, "l"), (60, 49, "l"), (56, 60, "v"), (40, 60, "v")])
F.append(c)
c = Lay(64)                                                 # 2: the second stroke down a new path, the flash at its widest
bolt(c, B_FORK, 2)
bolt(c, B, 3)
flash(c, 12, 0.39)
c.path([(36, 56), (31, 58), (28, 56)], "l")
c.path([(59, 55), (62, 58), (63, 56)], "l")
sparks(c, [(33, 48, "w"), (62, 46, "l"), (44, 63, "v"), (54, 63, "l")])
F.append(c)
c = Lay(64)                                                 # 3: the stroke thins, the flash is a ring of sparks
bolt(c, B, 2)
cut(c, [(30, 6, 34, 8), (38, 28, 42, 30)])
flash(c, 7, 0.2)
for a in range(0, 360, 45):
    x, y = FOOT[0] + 12 * math.cos(math.radians(a + 10)), FOOT[1] - 9 * math.sin(math.radians(a + 10))
    c.line((x, y), (x + 2 * math.cos(math.radians(a)), y - 2 * math.sin(math.radians(a))), "l")
F.append(c)
c = Lay(64)                                                 # 4: only pieces of the path are left
bolt(c, B, 0)
cut(c, [(28, 3, 36, 7), (32, 15, 38, 20), (36, 31, 42, 35), (40, 44, 47, 47)])
star(c, *FOOT, 4, "v")
c.dot(*FOOT, "w")
for a in range(0, 360, 60):
    c.dot(FOOT[0] + 14 * math.cos(math.radians(a + 25)), FOOT[1] - 10 * math.sin(math.radians(a + 25)), "l" if a % 120 else "v")
F.append(c)
c = Lay(64)                                                 # 5: the last traces
sparks(c, [(33, 11, "d"), (34, 12, "v"), (40, 28, "d"), (41, 29, "v"), (46, 44, "v"), (48, 53, "l"), (47, 53, "v"),
           (49, 54, "v"), (36, 58, "d"), (60, 50, "d"), (55, 61, "v"), (42, 47, "d")])
F.append(c)
write("violet_bolt", ["# violet_bolt (effect 408, 6 frames, two tiles tall): one violet-white fork striking down, a flash at its foot.",
                      "# w the white heart, l pale violet, v violet, d deep violet (the last traces)."],
      {"w": "ffffff", "l": "dcc8ff", "v": "9858f0", "d": "5a2aa8"}, F)
