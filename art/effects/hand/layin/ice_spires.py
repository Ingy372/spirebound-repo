"""Laying-in for ice_spires (413): the planes of the crystals, frame by frame. Writes .local/review/fx_hand/base/."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from lay import Lay, write

# base, tip, half width: drawn back to front
SPIRES = [((41, 60), (35, 7), 6.5), ((51, 59), (56, 21), 5.0), ((31, 60), (18, 27), 5.0),
          ((57, 60), (60, 44), 3.0), ((36, 62), (28, 44), 3.6), ((46, 62), (48, 40), 4.2)]


def spire(c, B, T, hw, grow=1.0, cut=(0.0, 1.0), shift=(0, 0), ridge=True):
    B, T = np.array(B, float), np.array(T, float)
    T = B + (T - B) * grow
    hw = hw * (0.55 + 0.45 * grow)
    ax = T - B
    L = np.hypot(*ax)
    p = np.array([-ax[1], ax[0]]) / L
    if p[0] < 0:
        p = -p                                             # p points to the right
    S = B + ax * 0.70
    BL, BR, SL, SR = B - p * hw, B + p * hw, S - p * hw, S + p * hw
    R1, R2, S1, S2 = B - p * hw * 0.2, B + p * hw * 0.55, S - p * hw * 0.2, S + p * hw * 0.55
    tmp = Lay(c.n)
    full = tmp.mask([BL, SL, T, SR, BR])
    left, mid, right = tmp.mask([BL, SL, T, S1, R1]), tmp.mask([R1, S1, T, S2, R2]), tmp.mask([R2, S2, T, SR, BR])
    tmp.g[right & full] = "k"
    tmp.g[mid & full] = "m"
    tmp.g[left & full] = "l"
    tmp.g[tmp.mask([SL, T, S1]) & full] = "w"              # the lit face of the point is white
    if hw > 4 and ridge:
        tmp.line(B + p * hw * 0.15 + ax * 0.18, B + p * hw * 0.15 + ax * 0.50, "l", full)   # a reflection down the broad face
        tmp.line(R2 + ax * 0.30, S1 + ax * 0.02, "k", full)                                   # a plane inside the glass
    if ridge:
        tmp.line(R1 + ax * 0.12, S1, "w", full)
        tmp.line(S1, T, "w", full)
    ys, xs = np.mgrid[0:c.n, 0:c.n]
    t = ((xs - B[0]) * ax[0] + (ys - B[1]) * ax[1]) / (L * L)
    piece = full & (t >= cut[0]) & (t <= cut[1])
    tmp.g[Lay.rim(piece)] = "o"
    dx, dy = shift
    for y, x in zip(*np.nonzero(piece)):
        c.dot(x + dx, y + dy, tmp.g[y, x])


def shard(c, x, y, s, ch="l", ang=60):
    """A sliver of ice: a thin triangle at an angle, dark line round it, a white edge on big ones."""
    import math
    a = math.radians(ang)
    u, v = np.array([math.cos(a), -math.sin(a)]), np.array([math.sin(a), math.cos(a)])
    P = np.array([x, y], float)
    m = c.poly([P + u * s, P - u * s * 0.8 + v * s * 0.45, P - u * s * 0.8 - v * s * 0.45], ch)
    if s >= 3:
        c.edge(m, "o")
        c.line(P - u * s * 0.5, P + u * s * 0.6, "w", m & ~Lay.rim(m))


def glint(c, x, y, r=2):
    for i in range(-r, r + 1):
        c.dot(x + i, y, "w")
        c.dot(x, y + i, "w")


def rubble(c, n):
    """Broken ice and frost at the foot, in front of the crystals."""
    bits = [(33, 62, 3, "l", 20), (42, 62, 3, "m", 160), (52, 62, 3, "l", 10), (27, 61, 2, "l", 150), (58, 62, 2, "m", 30),
            (38, 63, 0, "w", 0), (48, 63, 0, "w", 0), (23, 62, 0, "w", 0), (61, 63, 0, "w", 0), (30, 63, 0, "l", 0)]
    for x, y, s, ch, a in bits[:n]:
        if s:
            shard(c, x, y, s, ch, a)
        else:
            c.dot(x, y, ch)


def frost(c, pts):
    for x, y, ch in pts:
        c.dot(x, y, ch)


F = []
grow = [(0.16, 0.10, 0.12, 0.0, 0.0, 0.2), (0.55, 0.42, 0.45, 0.3, 0.4, 0.6), (1.0, 0.85, 0.9, 0.8, 0.9, 1.0),
        (1.0, 1.0, 1.0, 1.0, 1.0, 1.0), (1.0, 1.0, 1.0, 1.0, 1.0, 1.0)]
for gs in grow:
    c = Lay(64)
    for (B, T, hw), g in zip(SPIRES, gs):
        if g > 0:
            spire(c, B, T, hw, g)
    rubble(c, [3, 6, 10, 10, 10][len(F)])
    F.append(c)
glint(F[3], 35, 8, 3)
glint(F[4], 56, 22, 2)
glint(F[4], 19, 29, 1)
# 5: the spires crack across and the tops shear off a little
c = Lay(64)
shifts = [(-2, 1), (2, 1), (-2, 2), (1, 1), (-1, 1), (1, 1)]
for (B, T, hw), s in zip(SPIRES, shifts):
    spire(c, B, T, hw, 1.0, (0.0, 0.52))
    spire(c, B, T, hw, 1.0, (0.56, 1.0), s)
rubble(c, 10)
for x, y in [(30, 22), (44, 26), (24, 40), (60, 36), (52, 14)]:
    c.dot(x, y, "w")
F.append(c)
# 6: in pieces, falling outwards
c = Lay(64)
fall = [((-1, 2), (-5, 6), (-9, 12)), ((1, 2), (3, 6), (4, 13)), ((-2, 2), (-5, 5), (-6, 11)),
        ((0, 2), (1, 5), (1, 9)), ((-1, 1), (-3, 4), (-5, 8)), ((0, 1), (2, 4), (4, 9))]
for (B, T, hw), (a, b, d) in zip(SPIRES, fall):
    spire(c, B, T, hw, 1.0, (0.05, 0.30), a, ridge=False)
    spire(c, B, T, hw, 1.0, (0.38, 0.60), b)
    spire(c, B, T, hw, 1.0, (0.70, 1.0), d)
F.append(c)
# 7: the points lie where they fell, big shards still in the air
c = Lay(64)
for B, T, hw in [((34, 60), (12, 54), 5.5), ((42, 61), (62, 57), 5.0), ((40, 50), (30, 36), 4.2), ((52, 50), (61, 38), 4.0)]:
    spire(c, B, T, hw, 1.0, (0.40, 1.0))
for x, y, s, ch, a in [(44, 30, 5, "l", 70), (20, 38, 5, "m", 120), (33, 24, 4, "l", 95), (56, 26, 4, "m", 40),
                       (24, 62, 4, "l", 10), (48, 63, 4, "m", 175)]:
    shard(c, x, y, s, ch, a)
frost(c, [(38, 16, "w"), (14, 30, "w"), (50, 18, "l"), (27, 46, "w"), (60, 48, "l"), (46, 42, "w"), (36, 63, "w"), (56, 63, "l")])
F.append(c)
# 8: the last few
c = Lay(64)
for x, y, s, ch, a in [(18, 58, 5, "l", 165), (54, 60, 5, "m", 15), (36, 61, 4, "l", 5), (28, 40, 4, "l", 120),
                       (48, 32, 4, "m", 60)]:
    shard(c, x, y, s, ch, a)
frost(c, [(15, 44, "w"), (42, 22, "w"), (61, 36, "l"), (24, 30, "w"), (33, 52, "l"), (52, 48, "w"), (29, 62, "w"), (45, 63, "l"), (58, 52, "w")])
F.append(c)
write("ice_spires", ["# ice_spires (effect 413, 9 frames, two tiles): pale blue crystals shooting up, white edges, breaking into shards.",
                     "# o the dark line, k deep blue (shadow face), m blue (broad face), l pale (lit face), w white (edges, glints)."],
      {"o": "16305e", "k": "2f6fae", "m": "62aee0", "l": "aadef6", "w": "ffffff"}, F)
