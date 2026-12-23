"""Laying-in for void_pull (416): violet streaks drawn into a dark point. One tile. Writes .local/review/fx_hand/base/."""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from lay import Lay, write

C = 15.5


def streak(c, ang, r_out, r_in):
    """From r_out (tail, deep violet) curling in to r_in (head, pale): the head is nearer the point."""
    n = 14
    pts = []
    for i in range(n + 1):
        s = i / n
        r = r_out - s * (r_out - r_in)
        a = math.radians(ang) + s * 0.8 + (15 - r) * 0.07
        pts.append((C + r * math.cos(a), C - r * math.sin(a)))
    for i, (p, q) in enumerate(zip(pts, pts[1:])):          # a deep violet edge under the whole stroke, so it reads on grass
        if i / n > 0.2:
            c.line(p, q, "d", width=3)
    for i, (p, q) in enumerate(zip(pts, pts[1:])):
        s = i / n
        c.line(p, q, "d" if s < 0.3 else ("v" if s < 0.75 else "l"), width=2 if s > 0.3 else 1)
    c.dot(round(pts[-1][0]), round(pts[-1][1]), "w")
    c.dot(round(pts[-2][0]), round(pts[-2][1]), "w")


def core(c, r):
    for y in range(32):
        for x in range(32):
            d = math.hypot(x - C, y - C)
            if d <= r:
                c.dot(x, y, "k" if d <= r - 1 else "d")


def wave(c, r_out, r_in, n=5, turn=0):
    for k in range(n):
        if r_out > 1 and r_in < r_out:
            streak(c, 360 * k / n + turn, r_out, max(1.5, r_in))


def dots(c, n, r, ch, turn=0):
    for k in range(n):
        a = math.radians(360 * k / n + turn)
        c.dot(round(C + r * math.cos(a)), round(C - r * math.sin(a)), ch)


F = []
c = Lay(32); wave(c, 15.5, 11); core(c, 1.2); F.append(c)
c = Lay(32); wave(c, 14, 8); core(c, 2.2); F.append(c)
c = Lay(32); wave(c, 11.5, 5); core(c, 3.2); dots(c, 6, 15, "d", 30); F.append(c)
c = Lay(32); wave(c, 15.5, 11, turn=36); wave(c, 8, 3.5); core(c, 4.2); F.append(c)
c = Lay(32); wave(c, 13, 6.5, turn=36); core(c, 4.4); F.append(c)
c = Lay(32); wave(c, 9, 3.5, turn=36); core(c, 3.4); dots(c, 6, 13, "d", 0); F.append(c)
c = Lay(32); core(c, 1.6); dots(c, 8, 5, "v", 10)                                     # the point closes with a blink
for i in range(-3, 4):
    c.dot(15 + i, 15, "l" if abs(i) > 1 else "w"); c.dot(15, 15 + i, "l" if abs(i) > 1 else "w")
F.append(c)
c = Lay(32); dots(c, 4, 3, "d", 20); c.dot(15, 15, "v"); c.dot(16, 16, "d"); F.append(c)
write("void_pull", ["# void_pull (effect 416, 8 frames, one tile): violet streaks drawn INTO a dark point (inward, never out).",
                    "# k the dark point, d deep violet, v violet, l pale violet, w white."],
      {"k": "180828", "d": "5a2aa8", "v": "9858f0", "l": "dcc8ff", "w": "ffffff"}, F)
