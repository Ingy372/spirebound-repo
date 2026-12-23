"""Laying-in for meteor (409): the rock's path, its trail, the ring of fire and the rubble. Writes .local/review/fx_hand/base/."""
import math
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from lay import Lay, write

HIT = np.array([40.0, 47.0])
D = np.array([0.62, 0.785])                                 # the way it falls
V = np.array([0.785, -0.62])


def rock(c, at, r=12.0, buried=False, cracked=False):
    x, y = at
    pts = [(x - r, y - r * 0.2), (x - r * 0.6, y - r * 0.9), (x + r * 0.2, y - r), (x + r * 0.9, y - r * 0.5), (x + r, y + r * 0.3),
           (x + r * 0.5, y + r * 0.9), (x - r * 0.4, y + r), (x - r * 0.95, y + r * 0.5)]
    tmp = Lay(64)
    m = tmp.mask(pts)
    tmp.g[m] = "k"
    tmp.g[tmp.mask([pts[0], pts[1], pts[2], (x + r * 0.1, y - r * 0.2), (x - r * 0.4, y + r * 0.3), pts[7]]) & m] = "n"
    tmp.g[tmp.mask([pts[1], pts[2], (x - r * 0.1, y - r * 0.45), (x - r * 0.55, y - r * 0.3)]) & m] = "h"   # the lit top
    tmp.path([(x - r * 0.5, y - r * 0.5), (x, y), (x + r * 0.5, y + r * 0.1)], "a", 2 if r > 8 else 1)   # the glowing cracks
    tmp.path([(x, y), (x - r * 0.1, y + r * 0.6)], "a", 2 if r > 8 else 1)
    tmp.path([(x - r * 0.3, y - r * 0.3), (x, y), (x - r * 0.05, y + r * 0.3)], "y")
    for px, py in ((x + r * 0.45, y - r * 0.45), (x - r * 0.55, y + r * 0.45), (x + r * 0.4, y + r * 0.5)):   # pits
        tmp.dot(round(px), round(py), "o"); tmp.dot(round(px) + 1, round(py), "o")
    if cracked:
        tmp.path([(x - r * 0.8, y), (x + r * 0.8, y - r * 0.2)], "y")
    tmp.g[Lay.rim(m)] = "o"
    for yy, xx in zip(*np.nonzero(m)):
        if buried and yy > HIT[1] + 3:
            continue
        c.dot(xx, yy, tmp.g[yy, xx])


def trail(c, at, length):
    """The flame behind the rock: a wedge up the way it came, dark red line, red, orange, a yellow heart."""
    at = np.array(at, float)
    for ch, w, ln in (("o", 13.0, 1.0), ("r", 12.0, 0.95), ("a", 9.0, 0.82), ("y", 5.6, 0.62), ("w", 2.6, 0.36)):
        back = at - D * length * ln
        wob = V * (1.5 if ch in "oa" else -1)
        c.poly([at + V * w, at - V * w, at - D * length * ln * 0.55 - V * w * 0.55 + wob, back, at - D * length * ln * 0.5 + V * w * 0.6 - wob], ch)
    for k, off in enumerate((-12, 11, -8)):                    # sparks thrown off the trail
        p = at - D * (length * (0.5 + 0.2 * k)) + V * off
        c.dot(round(p[0]), round(p[1]), "a" if k % 2 else "y")


def burst(c, r):
    cx, cy = HIT
    for ch, k in (("r", 1.0), ("a", 0.8), ("y", 0.58), ("w", 0.34)):
        pts = []
        for i in range(16):
            a = math.pi * i / 8 + 0.2
            rr = r * k if i % 2 == 0 else r * k * 0.5
            pts.append((cx + rr * math.cos(a), cy - rr * 0.7 * math.sin(a)))
        c.poly(pts, ch)


def fire_ring(c, rx, flames, tall, dashes=False):
    """A ring of flame on the ground: tongues standing on an ellipse, far side first."""
    cx, cy = HIT[0], HIT[1] + 2
    for k in sorted(range(flames), key=lambda k: math.sin(2 * math.pi * k / flames), reverse=True):
        if dashes and k % 2:
            continue
        a = 2 * math.pi * k / flames
        x, y = cx + rx * math.cos(a), cy - rx * 0.42 * math.sin(a)
        h = tall * (0.8 + 0.3 * ((k * 7) % 3) / 2)
        lean = 1.5 * math.cos(a)
        m = c.poly([(x - 3.6, y), (x - 2.2, y - h * 0.5), (x + lean, y - h), (x + 2.4, y - h * 0.45), (x + 3.6, y), (x, y + 1.6)], "r")
        c.edge(m, "o")
        if h > 4:
            c.poly([(x - 2.2, y - 0.5), (x + lean * 0.6, y - h * 0.7), (x + 2.2, y - 0.5)], "a")
            c.line((x, y - 1), (x + lean * 0.3, y - h * 0.35), "y")


def rubble(c, r, lift, n=7, size=2.6):
    for k in range(n):
        a = math.radians(360 * k / n + 25)
        x, y = HIT[0] + r * math.cos(a), HIT[1] - 3 - lift * (0.6 + 0.4 * ((k * 5) % 3) / 2) - r * 0.3 * math.sin(a)
        s = size * (0.8 + 0.2 * (k % 3))
        m = c.poly([(x - s, y), (x - s * 0.3, y - s), (x + s, y - s * 0.4), (x + s * 0.6, y + s * 0.8), (x - s * 0.5, y + s)], "k" if k % 2 else "n")
        if s >= 2:
            c.edge(m, "o")


def dots(c, pts):
    for x, y, ch in pts:
        c.dot(x, y, ch)


F = []
for step, back in ((1.62, 20), (1.12, 30), (0.56, 32)):                                   # 0-2: coming in
    c = Lay(64)
    at = HIT - D * 21 * step - np.array([0, 4])
    trail(c, at, back)
    rock(c, at)
    F.append(c)
c = Lay(64); burst(c, 27); rock(c, HIT - np.array([0, 4]), 9.0, buried=True); rubble(c, 19, 8, size=3.2)   # 3: it hits
F.append(c)
c = Lay(64); fire_ring(c, 15, 10, 16); rock(c, HIT - np.array([0, 3]), 9.0, buried=True, cracked=True); rubble(c, 20, 16, size=3.0)
dots(c, [(30, 30, "a"), (62, 28, "y"), (46, 20, "a")]); F.append(c)
c = Lay(64); fire_ring(c, 19, 12, 14); rock(c, HIT - np.array([0, 3]), 8.5, buried=True, cracked=True); rubble(c, 23, 22, size=3.0)
dots(c, [(26, 24, "a"), (60, 18, "y"), (44, 12, "r")]); F.append(c)
c = Lay(64); fire_ring(c, 21, 12, 10, dashes=True); rock(c, HIT - np.array([0, 2]), 7.0, buried=True); rubble(c, 23, 10, size=2.4)
dots(c, [(24, 34, "r"), (62, 30, "a")]); F.append(c)
c = Lay(64); fire_ring(c, 11, 6, 7); rock(c, HIT, 5.5, buried=True); rubble(c, 22, 0, n=5, size=2.2)                           # 7: embers in the pit
F.append(c)
c = Lay(64); rubble(c, 16, 0, n=4, size=2.2); fire_ring(c, 5, 3, 4)
dots(c, [(40, 44, "a"), (54, 42, "r"), (47, 38, "y")]); F.append(c)
c = Lay(64); dots(c, [(44, 52, "r"), (50, 54, "a"), (47, 50, "y"), (38, 56, "k"), (56, 55, "n"), (42, 46, "r"), (52, 46, "a"), (47, 42, "r"),
                      (34, 54, "o"), (60, 52, "k")]); F.append(c)
write("meteor", ["# meteor (effect 409, 10 frames, two tiles): a burning rock coming in at a slant, hitting, a ring of fire and rubble.",
                 "# o the dark line, k dark rock, n lit rock, h its pale top, r red, a orange, y yellow, w the white of the hit."],
      {"o": "24100c", "k": "5a4034", "n": "907058", "h": "c0a080", "r": "c62e0c", "a": "f67a16", "y": "ffc62a", "w": "fff2b4"}, F)
