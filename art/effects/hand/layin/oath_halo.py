"""Laying-in for oath_halo (403): a low gold wall closing round the fighter, shields on its face. Writes .local/review/fx_hand/base/.
Round 2 (the lead, 2026-12-23: the hoop was thin and faint at game size): a band with a dark line, a rising rim, shield studs."""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from lay import Lay, write

CX = 44


def wall(c, cy, rx, ry, h, dashes=0, shields=0, glint=None):
    """A ring standing h pixels high: the far half first (darker), then the near half with a pale top rim."""
    for near in (False, True):
        cols = {}
        for a10 in range(0, 3600, 4):
            a = a10 / 10
            if (math.sin(math.radians(a)) < 0) != near:      # screen y grows downward: sin<0 is the near side
                continue
            if dashes and int(a // dashes) % 2:
                continue
            x = int(round(CX + rx * math.cos(math.radians(a))))
            y = cy - ry * math.sin(math.radians(a))
            cols.setdefault(x, []).append(y)
        for x, ys in cols.items():
            y0, y1 = int(round(min(ys))) - h, int(round(max(ys)))
            for y in range(y0, y1 + 1):
                if near:
                    ch = "o" if y in (y0, y1) else ("l" if y == y0 + 1 else ("d" if y == y1 - 1 and h >= 4 else "g"))
                else:
                    ch = "o" if y in (y0, y1) else "d"
                c.dot(x, y, ch)
        if cols:                                             # close the ends of each half with the dark line
            for x in (min(cols), max(cols)):
                for y in range(int(round(min(cols[x]))) - h, int(round(max(cols[x]))) + 1):
                    if c.g[y, x] in "gld" and (near or dashes):
                        c.dot(x, y, "o" if dashes else c.g[y, x])
    for k in range(shields):                                 # shields set on the near face
        a = math.radians(270 + (k - (shields - 1) / 2) * 38)
        x, y = CX + rx * math.cos(a), cy - ry * math.sin(a) - h / 2 + 1
        m = c.poly([(x - 4, y - 5), (x + 4, y - 5), (x + 4, y + 1), (x, y + 6), (x - 4, y + 1)], "l")
        c.g[m & (__import__("numpy").mgrid[0:64, 0:64][1] > x)] = "g"
        c.edge(m, "o")
        c.line((x, y - 3), (x, y + 2), "w")
        c.line((x - 2, y - 1), (x + 2, y - 1), "w")
    if glint:
        gx, gy = glint
        for i in range(-4, 5):
            c.dot(gx + i, gy, "w")
            c.dot(gx, gy + i, "w")
        for i in (-1, 1):
            for j in (-1, 1):
                c.dot(gx + i, gy + j, "l")


def motes(c, pts):
    for x, y, ch in pts:
        c.dot(x, y, ch); c.dot(x + 1, y, ch); c.dot(x, y + 1, "g")


F = []
c = Lay(64); wall(c, 50, 19, 10, 1, dashes=30); F.append(c)
c = Lay(64); wall(c, 50, 18.5, 10, 3); motes(c, [(22, 36, "l")]); F.append(c)
c = Lay(64); wall(c, 50, 17.5, 9.5, 5); motes(c, [(24, 30, "w"), (60, 32, "l")]); F.append(c)
c = Lay(64); wall(c, 50, 16.5, 9, 7, shields=3); motes(c, [(26, 26, "l"), (60, 28, "w")]); F.append(c)
c = Lay(64); wall(c, 50, 16.5, 9, 7, shields=3, glint=(30, 46)); motes(c, [(28, 22, "w"), (58, 24, "l"), (44, 20, "l")]); F.append(c)
c = Lay(64); wall(c, 46, 16.5, 9, 8, glint=(59, 40)); motes(c, [(30, 18, "l"), (56, 18, "w")]); F.append(c)
c = Lay(64); wall(c, 40, 16, 8.5, 4, dashes=36); motes(c, [(32, 14, "w"), (54, 12, "l"), (44, 50, "g")]); F.append(c)
c = Lay(64); motes(c, [(30, 30, "l"), (58, 28, "l"), (44, 20, "w"), (38, 38, "g"), (52, 38, "g"), (44, 10, "l")]); F.append(c)
write("oath_halo", ["# oath_halo (effect 403, 8 frames): a low gold wall closing round the fighter, shields on its face: a guard taken up.",
                    "# o the dark line, d dark gold (the far side), g gold, l pale gold (the rim), w white."],
      {"o": "4e2e08", "d": "a86a10", "g": "e8a81c", "l": "ffe070", "w": "fffbe0"}, F)
