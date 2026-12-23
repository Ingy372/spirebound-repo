"""Laying-in for clash (415): the starburst's points, frame by frame. One tile. Writes .local/review/fx_hand/base/."""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from lay import Lay, write

C = 15.5


def star(c, r, ch, n=8, turn=0.0, inner=0.3, long_every=2, short=0.62):
    pts = []
    for i in range(n * 2):
        a = turn + math.pi * i / n
        if i % 2:
            rr = r * inner
        else:
            rr = r if (i // 2) % long_every == 0 else r * short
        pts.append((C + rr * math.cos(a), C - rr * math.sin(a)))
    return c.poly(pts, ch)


def shards(c, r, n, turn, size, ch="l"):
    for k in range(n):
        a = math.radians(360 * k / n + turn)
        x, y = C + r * math.cos(a), C - r * math.sin(a)
        u = (math.cos(a), -math.sin(a))
        m = c.poly([(x + u[0] * size, y + u[1] * size), (x - u[1] * size * 0.4, y + u[0] * size * 0.4),
                    (x - u[0] * size * 0.6, y - u[1] * size * 0.6), (x + u[1] * size * 0.4, y - u[0] * size * 0.4)], ch)
        if size >= 2.5:
            c.edge(m, "s")
            c.dot(round(x), round(y), "w")


def dots(c, n, r, ch, turn=0):
    for k in range(n):
        a = math.radians(360 * k / n + turn)
        c.dot(round(C + r * math.cos(a)), round(C - r * math.sin(a)), ch)


F = []
c = Lay(32); star(c, 5, "l", n=4, long_every=1); star(c, 3, "w", n=4, long_every=1); F.append(c)
c = Lay(32); star(c, 11, "s", turn=0.39); star(c, 9.5, "l", turn=0.39); star(c, 6.5, "w", turn=0.39); dots(c, 4, 13, "y", 20); F.append(c)
c = Lay(32); star(c, 15.4, "s"); star(c, 13.8, "l"); star(c, 10, "w"); dots(c, 8, 14.5, "y", 22); F.append(c)
c = Lay(32); m = star(c, 15.4, "l"); c.edge(m, "s"); star(c, 8, "."); star(c, 4, "w", n=4, long_every=1); dots(c, 8, 12, "y", 40); F.append(c)
c = Lay(32); shards(c, 12.5, 8, 0, 3.2); dots(c, 8, 8, "y", 22); c.dot(15, 15, "w"); c.dot(16, 16, "l"); F.append(c)
c = Lay(32); dots(c, 8, 14.5, "s", 5); dots(c, 4, 10, "l", 50); dots(c, 3, 5, "y", 10); F.append(c)
write("clash", ["# clash (effect 415, 6 frames, one tile): a hard white starburst where two forces meet.",
                "# w white, l pale steel, s steel (the edge), y a gold spark."],
      {"w": "ffffff", "l": "dfe6f2", "s": "8a98b8", "y": "ffd040"}, F)
