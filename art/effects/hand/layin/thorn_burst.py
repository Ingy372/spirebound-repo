"""Laying-in for thorn_burst (411): the curve of each thorn and the thrown soil. Writes .local/review/fx_hand/base/."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from lay import Lay, write

# foot, bend, point, half width at the foot: back to front
THORNS = [((45, 61), (39, 36), (48, 9), 5.0), ((38, 61), (28, 48), (22, 25), 4.5), ((52, 61), (61, 46), (58, 21), 4.2),
          ((33, 62), (22, 59), (13, 44), 3.6), ((42, 63), (41, 52), (33, 41), 3.2), ((49, 63), (52, 54), (57, 43), 3.0)]


def thorn(c, B, C, T, hw, grow=1.0, sway=0):
    B, C, T = (np.array(p, float) for p in (B, C, T))
    C, T = B + (C - B) * grow, B + (T - B) * grow
    T = T + np.array([sway, 0.0])
    hw = hw * (0.5 + 0.5 * grow)
    n = 24
    mid, L, R = [], [], []
    for i in range(n + 1):
        t = i / n
        P = (1 - t) ** 2 * B + 2 * t * (1 - t) * C + t * t * T
        D = 2 * (1 - t) * (C - B) + 2 * t * (T - C)
        D = D / (np.hypot(*D) or 1)
        N = np.array([-D[1], D[0]])
        if N[0] > 0:
            N = -N                                          # N points to the left: the lit side
        w = hw * (1 - t) ** 0.75
        mid.append(P)
        L.append(P + N * w)
        R.append(P - N * w)
    tmp = Lay(c.n)
    full = tmp.mask(L + R[::-1])
    tmp.g[full] = "d"
    tmp.g[tmp.mask(L + mid[::-1]) & full] = "g"
    for i in range(2, n - 3):
        a, b = L[i] + (mid[i] - L[i]) * 0.35, L[i + 1] + (mid[i + 1] - L[i + 1]) * 0.35
        tmp.line(a, b, "l", full)
    tip = tmp.mask(L[int(n * 0.82):] + R[int(n * 0.82):][::-1]) & full
    tmp.g[tip] = "t"
    for k, t in enumerate((0.30, 0.52, 0.70)):              # barbs, alternate sides
        i = int(n * t)
        side = L if k % 2 == 0 else R
        out = side[i] - mid[i]
        ln = np.hypot(*out) or 1
        if ln < 1.2 or grow < 0.5:
            continue
        up = mid[i + 2] - mid[i]
        b = tmp.mask([side[i - 1], side[i + 1], side[i] + out / ln * 3.2 + up * 0.6])
        tmp.g[b] = "g" if k % 2 == 0 else "d"
        full = full | b
    tmp.g[Lay.rim(full)] = "o"
    for y, x in zip(*np.nonzero(full)):
        c.dot(x, y, tmp.g[y, x])


def soil(c, h, spread=1.0):
    """The broken earth the thorns come out of: a low heap, lit on the left."""
    cx, by = 44, 63
    w = 17 * spread
    pts = [(cx - w, by), (cx - w * 0.8, by - h * 0.5), (cx - w * 0.45, by - h), (cx - w * 0.1, by - h * 0.7), (cx + w * 0.3, by - h),
           (cx + w * 0.7, by - h * 0.55), (cx + w, by)]
    m = c.poly(pts, "n")
    c.g[m & (np.mgrid[0:64, 0:64][1] > cx + 2)] = "b"
    c.edge(m, "o")
    c.g[63, :][m[63, :]] = "b"


def clod(c, x, y, s, lit="n"):
    m = c.poly([(x - s, y), (x - s * 0.3, y - s), (x + s, y - s * 0.4), (x + s * 0.6, y + s * 0.8), (x - s * 0.5, y + s)], lit)
    if s >= 2:
        c.edge(m, "o")
        c.dot(x, y, lit)


def scene(grows, soil_h, clods=(), dust=(), sway=0, spread=1.0):
    c = Lay(64)
    for (B, C, T, hw), g in zip(THORNS, grows):
        if g > 0.05:
            thorn(c, B, C, T, hw, g, sway)
    if soil_h:
        soil(c, soil_h, spread)
    for a in clods:
        clod(c, *a)
    for x, y, ch in dust:
        c.dot(x, y, ch)
    return c


F = [
    scene([.14, .1, .1, 0, 0, 0], 4, dust=[(36, 55, "n"), (52, 56, "b")], spread=0.7),
    scene([.5, .42, .4, .3, .3, .3], 5, clods=[(30, 52, 2, "n"), (58, 54, 2, "b")], dust=[(26, 56, "n"), (62, 58, "b"), (44, 50, "n")]),
    scene([.88, .8, .8, .7, .75, .75], 6, clods=[(24, 40, 3, "n"), (62, 38, 2, "b"), (34, 30, 2, "n"), (54, 30, 2, "n")],
          dust=[(18, 50, "n"), (60, 30, "b"), (40, 24, "n"), (28, 34, "b")]),
    scene([1] * 6, 6, clods=[(18, 30, 3, "n"), (62, 26, 2, "b"), (32, 16, 2, "n"), (56, 14, 2, "n"), (10, 56, 2, "b")],
          dust=[(12, 38, "n"), (60, 12, "b"), (38, 8, "n"), (24, 18, "b"), (6, 50, "n")]),
    scene([1] * 6, 6, sway=2, clods=[(14, 28, 2, "n"), (62, 34, 2, "b"), (28, 10, 2, "n"), (60, 10, 2, "n"), (6, 60, 2, "b")],
          dust=[(9, 40, "n"), (62, 20, "b"), (36, 4, "n"), (20, 14, "b"), (4, 54, "n"), (52, 6, "n")]),
    scene([.72, .68, .66, .6, .6, .6], 5, clods=[(10, 44, 2, "n"), (62, 50, 2, "b"), (24, 30, 2, "n")],
          dust=[(6, 52, "n"), (60, 40, "b"), (30, 22, "n"), (16, 36, "b")]),
    scene([.38, .34, .32, .25, .3, .3], 5, clods=[(12, 58, 2, "n"), (60, 60, 2, "b"), (22, 50, 2, "n")], dust=[(8, 60, "n"), (56, 54, "b")]),
    scene([.12, 0, .1, 0, 0, 0], 3, clods=[(22, 61, 2, "n"), (60, 62, 2, "b")], dust=[(14, 62, "n"), (34, 58, "b"), (54, 59, "n")],
          spread=0.8),
]
write("thorn_burst", ["# thorn_burst (effect 411, 8 frames, two tiles): dark green thorns stabbing up out of the earth, soil thrown.",
                      "# o the dark line, d dark green, g green, l the lit edge, t the pale point, b dark earth, n earth."],
      {"o": "0e200e", "d": "1c531c", "g": "3c8a28", "l": "8ccf45", "t": "ece8b4", "b": "5a4230", "n": "8a6a48"}, F)
