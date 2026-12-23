"""Laying-in for ground_crack (404): the crack, the stone teeth and the thrown clods. Writes .local/review/fx_hand/base/."""
import math
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from lay import Lay, write

CRACK = [(8, 59), (17, 54), (23, 57), (33, 50), (39, 53), (49, 44), (55, 46), (62, 38)]
BACK = [((17, 54), (9, 37), 4.0), ((27, 53), (25, 28), 5.0), ((37, 50), (35, 17), 6.0), ((46, 46), (51, 25), 5.0),
        ((55, 43), (61, 27), 3.6)]
FRONT = [((22, 58), (16, 47), 3.6), ((32, 55), (31, 40), 4.2), ((43, 52), (47, 39), 3.8), ((52, 48), (57, 38), 3.0)]




def _sq(x):
    """The first laying-in ran the full width of two tiles; today's effect keeps to about 40 px, so it is drawn in."""
    return round(18 + (x - 8) * 0.74)


CRACK = [(_sq(x), y) for x, y in CRACK]
BACK = [((_sq(b[0]), b[1]), (_sq(t[0]), t[1]), hw * 0.92) for b, t, hw in BACK]
FRONT = [((_sq(b[0]), b[1]), (_sq(t[0]), t[1]), hw * 0.92) for b, t, hw in FRONT]


def crack(c, r, core, part=1.0):
    """The crack as a run of dots of radius r along its zigzag; core: letters from the rim inwards."""
    pts = []
    for (x0, y0), (x1, y1) in zip(CRACK, CRACK[1:]):
        n = int(max(abs(x1 - x0), abs(y1 - y0))) * 2
        pts += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n)]
    k = int(len(pts) * (1 - part) / 2)
    pts = pts[k:len(pts) - k]
    ys, xs = np.mgrid[0:c.n, 0:c.n]
    for depth, ch in enumerate(core):
        rr = r - depth
        if rr <= 0:
            break
        for i, (x, y) in enumerate(pts):
            taper = min(1.0, i / 10, (len(pts) - i) / 10)          # the crack closes to a point at both ends
            q = rr * taper * (0.75 if (i // 7) % 2 else 1.0) * 0.5  # squashed: seen from above at a slant
            if q >= 0.35:
                c.g[((xs - x) ** 2 / (q * 2 + 0.3) ** 2 + (ys - y) ** 2 / (q + 0.3) ** 2) <= 1] = ch


def tooth(c, B, T, hw, grow=1.0, cut=(0.0, 1.0), shift=(0, 0), earthy=False):
    """A stone tooth: lit face left, dark face right, a broken top, earth clinging to its foot."""
    B, T = np.array(B, float), np.array(T, float)
    T = B + (T - B) * grow
    ax = T - B
    L = np.hypot(*ax)
    if L < 2:
        return
    p = np.array([-ax[1], ax[0]]) / L
    if p[0] < 0:
        p = -p
    S = B + ax * 0.45
    T2 = T + p * hw * 0.55 + ax / L * 2.5 * -1
    BL, BR, SL, SR = B - p * hw, B + p * hw, S - p * hw * 1.05, S + p * hw * 0.95
    R, RS = B + p * hw * 0.05, S + p * hw * 0.1
    tmp = Lay(c.n)
    full = tmp.mask([BL, SL, T, T2, SR, BR])
    tmp.g[full] = "n" if earthy else "g"
    tmp.g[tmp.mask([BL, SL, T, RS, R]) & full] = "t"
    tmp.g[tmp.mask([B + p * hw * 0.55, S + p * hw * 0.6, T2, SR, BR]) & full] = "b"
    tmp.line(SL + ax * 0.02, T, "h", full)                                 # the lit edge
    tmp.line(R + ax * 0.2, RS + ax * 0.2, "g", full)                       # the ridge between the faces
    ys, xs = np.mgrid[0:c.n, 0:c.n]
    t = ((xs - B[0]) * ax[0] + (ys - B[1]) * ax[1]) / (L * L)
    foot = min(0.30, 4.5 / L)
    tmp.g[full & (t < foot) & (tmp.g != "b")] = "n"                        # earth at the foot
    tmp.g[full & (t >= foot) & (t < foot + 1.2 / L) & (tmp.g == "t")] = "g"   # its edge on the lit face
    if not earthy:
        band = full & (abs(t - 0.52 - (xs - B[0]) * 0.02) < 1.1 / L) & (tmp.g == "t")
        tmp.g[band] = "n"                                                  # a seam of earth across the stone
    piece = full & (t >= cut[0]) & (t <= cut[1])
    tmp.g[Lay.rim(piece)] = "o"
    for y, x in zip(*np.nonzero(piece)):
        c.dot(x + shift[0], y + shift[1], tmp.g[y, x])


def clod(c, x, y, s, lit="n"):
    m = c.poly([(x - s, y), (x - s * 0.3, y - s), (x + s, y - s * 0.4), (x + s * 0.6, y + s * 0.8), (x - s * 0.5, y + s)], lit)
    if s >= 2:
        c.edge(m, "o")
        c.dot(x, y, "t" if lit == "g" else "n")
        c.dot(x + 1, y + 1, "b")


def scene(crack_r, core, part, gb, gf, clods=(), dust=(), cut=(0, 1)):
    c = Lay(64)
    crack(c, crack_r, core, part)
    for k, ((B, T, hw), g) in enumerate(zip(BACK, gb)):
        if g:
            tooth(c, B, T, hw, g, cut, earthy=k in (1, 3))
    for k, ((B, T, hw), g) in enumerate(zip(FRONT, gf)):
        if g:
            tooth(c, B, T, hw, g, cut, earthy=k in (0, 2))
    for x, y, s, lit in clods:
        clod(c, _sq(x), y, s, lit)
    for x, y, ch in dust:
        c.dot(_sq(x), y, ch)
    return c


F = [
    scene(2, "oe", 0.45, [0] * 5, [0] * 4, dust=[(30, 49, "n"), (41, 47, "b"), (36, 55, "n")]),
    scene(4, "oey", 0.85, [.2, .25, .3, .25, .2], [.2, .25, .2, .2],
          clods=[(30, 44, 2, "n"), (44, 40, 2, "g")], dust=[(20, 49, "n"), (50, 38, "b"), (26, 60, "n"), (57, 50, "b")]),
    scene(6, "ooeyy", 1.0, [.6, .7, .7, .7, .6], [.6, .7, .6, .6],
          clods=[(22, 36, 3, "n"), (44, 30, 2, "g"), (56, 30, 2, "n"), (12, 46, 2, "g"), (30, 30, 2, "n")],
          dust=[(16, 40, "n"), (50, 22, "b"), (60, 44, "n"), (8, 52, "b"), (40, 36, "n")]),
    scene(6, "ooeyy", 1.0, [1] * 5, [1] * 4,
          clods=[(18, 26, 3, "n"), (45, 14, 3, "g"), (58, 18, 2, "n"), (7, 40, 2, "g"), (27, 16, 2, "n"), (61, 50, 2, "g")],
          dust=[(12, 30, "n"), (52, 10, "b"), (40, 8, "n"), (5, 48, "b"), (22, 12, "n"), (60, 30, "b")]),
    scene(5, "ooee", 1.0, [1, 1, .97, 1, 1], [1] * 4,
          clods=[(14, 22, 3, "n"), (48, 10, 2, "g"), (61, 22, 2, "n"), (4, 44, 2, "g"), (24, 9, 2, "n"), (62, 56, 2, "g")],
          dust=[(9, 28, "n"), (55, 8, "b"), (38, 5, "n"), (3, 54, "b"), (18, 8, "n"), (60, 36, "b"), (30, 12, "n")]),
    scene(4, "oobe", 1.0, [.55, .6, .6, .6, .5], [.55, .6, .55, .5],
          clods=[(10, 34, 3, "g"), (50, 26, 3, "g"), (60, 40, 2, "n"), (3, 56, 2, "g"), (22, 24, 2, "g"), (41, 20, 3, "g"),
                 (30, 34, 2, "n")],
          dust=[(6, 44, "n"), (56, 20, "b"), (34, 24, "n"), (15, 30, "b"), (46, 34, "n")]),
    scene(3, "oob", 0.9, [.22, .28, .3, .25, .2], [.25, .3, .25, .2],
          clods=[(12, 50, 3, "g"), (48, 38, 3, "g"), (59, 50, 2, "n"), (26, 44, 2, "g"), (40, 42, 3, "g"), (6, 60, 2, "n"),
                 (34, 60, 2, "g")],
          dust=[(20, 46, "n"), (54, 34, "b"), (44, 58, "n"), (16, 62, "b")]),
    scene(2, "ob", 0.6, [0] * 5, [0] * 4,
          clods=[(22, 54, 2, "g"), (37, 48, 2, "n"), (47, 44, 2, "g"), (30, 58, 2, "n")],
          dust=[(14, 56, "n"), (54, 40, "b"), (42, 56, "n"), (26, 50, "b"), (58, 46, "n")]),
]
write("ground_crack", ["# ground_crack (effect 404, 8 frames, two tiles): the ground splits, stone teeth are thrown up, a hot seam.",
                       "# o the dark line, b dark earth, n earth, g grey stone, t lit stone, h the pale lit edge, e the hot seam, y its yellow heart."],
      {"o": "241812", "b": "5a4230", "n": "8a6a48", "g": "7c7a78", "t": "b6b0a4", "h": "e0dcd0", "e": "e85e18", "y": "ffd040"}, F)
