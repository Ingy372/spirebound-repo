#!/usr/bin/env python3
"""SH5: the Spire Shop's two launch mounts, the Emberstag and the Moonpelt Wolf, ONE standing picture each facing
east. They are SOLD, so every pixel is ours: this file reads no Tibia file and imports nothing that does (Q165,
SpireShop.NEVER_IN_SHOP). Each animal is built here as a small model of our own (round masses: balls and tapering
limbs), looked at from above and a little in front the way our Fell Pony is, lit from the upper left and cut into
clean tone steps; fur is laid on as overlapping locks, cloth follows the back, and the eye, flames and trim are
set by hand on top.

  python art/sketches/sh5_mounts.py      # -> .local/review/sh5_mounts/<name>/{E_0.png,sheet.png}, beside_pony.png
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE.parent / "shop"))
import shopkit  # noqa: E402

OUT = ROOT / ".local" / "review" / "sh5_mounts"
LINE = (16, 12, 18)
N = 64


class Model:
    def __init__(self, yaw=-12, tilt=30, ox=32, oy=58, light=(-0.4, 0.66, 0.64), k=1.0, lift=0.0, mirror=False):
        self.k = k
        self.mirror = mirror                                         # the west view: the same animal facing left, still lit from the upper left (not a flipped picture)
        self.lift = lift                                             # longer upper legs: everything above the knee is raised
        self.cy, self.sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        self.ct, self.st = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
        self.ox, self.oy = ox, oy
        L = np.array(light, float)
        self.L = L / np.linalg.norm(L)
        self.Z = np.full((N, N), -1e9)
        self.NRM = np.zeros((N, N, 3))
        self.M = np.zeros((N, N), int)
        self.T = np.zeros((N, N))

    def cam(self, p):
        X, Y, Z = p
        Y = Y + self.lift * min(1.0, max(0.0, (Y - 10) / 8))
        X, Y, Z = X * self.k, Y * self.k, Z * self.k
        x1, z1 = X * self.cy + Z * self.sy, -X * self.sy + Z * self.cy
        if self.mirror:
            x1 = -x1
        return x1, Y * self.ct - z1 * self.st, Y * self.st + z1 * self.ct

    def px(self, p):
        x, y, _ = self.cam(p)
        return int(round(self.ox + x - .5)), int(round(self.oy - y - .5))

    def world(self):
        """World X, Y, Z of what shows at every pixel."""
        ys, xs = np.mgrid[0:N, 0:N]
        x1, y2, z2 = xs + .5 - self.ox, self.oy - (ys + .5), self.Z
        if self.mirror:
            x1 = -x1
        Y = y2 * self.ct + z2 * self.st
        z1 = -y2 * self.st + z2 * self.ct
        Y = Y / self.k
        Y = np.where(Y >= 18 + self.lift, Y - self.lift, Y)
        return (x1 * self.cy - z1 * self.sy) / self.k, Y, (x1 * self.sy + z1 * self.cy) / self.k

    def ball(self, p, r, mat, t=0.0):
        x, y, z = self.cam(p)
        r = r * self.k
        sx, sy = self.ox + x, self.oy - y
        x0, x1, y0, y1 = max(0, int(sx - r - 1)), min(N, int(sx + r + 2)), max(0, int(sy - r - 1)), min(N, int(sy + r + 2))
        if x0 >= x1 or y0 >= y1:
            return
        ys, xs = np.mgrid[y0:y1, x0:x1]
        dx, dy = xs + .5 - sx, ys + .5 - sy
        d2 = r * r - dx * dx - dy * dy
        dz = np.sqrt(np.maximum(d2, 0))
        m = (d2 >= 0) & (z + dz > self.Z[y0:y1, x0:x1])
        self.Z[y0:y1, x0:x1][m] = (z + dz)[m]
        self.NRM[y0:y1, x0:x1][m] = (np.stack([dx, -dy, dz], -1) / r)[m]
        self.M[y0:y1, x0:x1][m] = mat
        self.T[y0:y1, x0:x1][m] = t

    def limb(self, pts, radii, mat, t0=0.0, t1=0.0):
        """Balls strung along a bent line, the radius running from one given value to the next."""
        n = len(pts) - 1
        for i in range(n):
            a, b = np.array(pts[i], float), np.array(pts[i + 1], float)
            steps = max(2, int(np.linalg.norm(b - a) * 2))
            for k in range(steps + 1):
                u = k / steps
                tt = (i + u) / n
                self.ball(a + (b - a) * u, radii[i] + (radii[i + 1] - radii[i]) * u, mat, t0 + (t1 - t0) * tt)


def shade(mo, ramps, special=None, floor=0.12, gamma=0.85):
    """Clean tone steps per material, a dark line where one mass passes in front of another, a dark outline."""
    a = np.zeros((N, N, 4), np.uint8)
    lit = np.clip((mo.NRM * mo.L).sum(-1), 0, 1) ** gamma
    for y in range(N):
        for x in range(N):
            m = mo.M[y, x]
            if not m:
                continue
            if special and m in special:
                a[y, x] = (*special[m](mo.T[y, x], lit[y, x]), 255)
                continue
            ramp = ramps[m]
            a[y, x] = (*ramp[min(len(ramp) - 1, int((floor + (1 - floor) * lit[y, x]) * len(ramp)))], 255)
    return a


def contours(a, mo, jump=3.2, dark=LINE, keep=()):
    op = mo.M > 0
    for y in range(N):
        for x in range(N):
            if not op[y, x] or mo.M[y, x] in keep:
                continue
            for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                yy, xx = y + dy, x + dx
                if 0 <= yy < N and 0 <= xx < N and op[yy, xx] and mo.Z[yy, xx] - mo.Z[y, x] > jump:
                    a[y, x, :3] = dark
                    break
    return a


def edge(a, c=LINE):
    op = a[..., 3] > 0
    pd = np.pad(op, 1)
    near = pd[:-2, 1:-1] | pd[2:, 1:-1] | pd[1:-1, :-2] | pd[1:-1, 2:]
    a[near & ~op] = (*c, 255)
    return a


def gait(k, n=8, swing=15.0, bend=38.0):
    """Walk frame k of n as a pose for legs(): a four-beat walk (near hind, near fore, far hind, far fore), each leg on
    the ground for three fifths of the stride, then lifted and carried forward with its lower joints folded."""
    out = {}
    for (s, which), ph in (((1, "hind"), 0.0), ((1, "fore"), 0.25), ((-1, "hind"), 0.5), ((-1, "fore"), 0.75)):
        u = (k / n + ph) % 1.0
        if u < 0.6:
            out[(s, which)] = (swing * (1 - 2 * u / 0.6), 0.0)
        else:
            v = (u - 0.6) / 0.4
            out[(s, which)] = (swing * (2 * v - 1), bend * math.sin(math.pi * v))
    return out


# Jay, 2026-12-26, on the Emberstag's walk: "the upper body is way to stiff. and leg motion is almost to shallow. its
# taking really little steps." The first walk swung each leg 15 degrees about the belly line (a hoof travelled 7 px) and
# cut the picture there, so nothing above it moved. Now each leg swings from its own shoulder or hip, twice as far (a
# hoof travels about 14 px, the reach measured on Tibia's mounts), the shoulder and haunch turn with it under the same
# coat, and the whole body sinks and rises through three levels a step (BOB, in whole pixels).
BOB = (0, 1, 2, 1, 0, 1, 2, 1)


def gait2(k, n=8, swing=23.0, bend=46.0, px=0.8):
    """As gait(), but each pose is (swing, bend, rise): the leg turns about its top joint, and a leg on the ground is
    stretched so its hoof stays on the ground while the body sinks BOB[k] pixels."""
    return {key: (a, b, BOB[k] / px) for key, (a, b) in gait(k, n, swing, bend).items()}


def _posed(pts, a, b, rise=None, line=19.0):
    if rise is not None:
        return _posed_hip(pts, a, b, rise)
    return _posed_line(pts, a, b, line)


def _posed_hip(pts, a, b, rise):
    def rot(q, c, g):
        g = math.radians(g)
        dx, dy = q[0] - c[0], q[1] - c[1]
        return (c[0] + dx * math.cos(g) - dy * math.sin(g), c[1] + dx * math.sin(g) + dy * math.cos(g))

    c = pts[0]
    out = [c] + [rot(q, c, a) for q in pts[1:]]
    if b:
        out = out[:2] + [rot(q, out[1], -b) for q in out[2:]]
        return out
    f = (c[1] - (pts[-1][1] + rise)) / (c[1] - out[-1][1])           # on the ground: the hoof stays down as the body sinks
    return [c] + [(c[0] + (x - c[0]) * f, c[1] + (y - c[1]) * f) for x, y in out[1:]]


def _posed_line(pts, a, b, line=19.0):
    """Swing a leg forward by a degrees about the point where it crosses the belly line (so nothing above that line
    moves), and fold its two lowest joints back by b degrees."""
    (x0, y0), (x1, y1) = pts[0], pts[1]
    t = (y0 - line) / (y0 - y1)
    px, py = x0 + (x1 - x0) * t, line

    def rot(q, c, g):
        g = math.radians(g)
        dx, dy = q[0] - c[0], q[1] - c[1]
        return (c[0] + dx * math.cos(g) - dy * math.sin(g), c[1] + dx * math.sin(g) + dy * math.cos(g))

    out = [pts[0]] + [rot(q, (px, py), a) for q in pts[1:]]
    if b:
        out = out[:2] + [rot(q, out[1], -b) for q in out[2:]]
    return out


def legs(mo, mat, hoof, fore, hind, z, hoof_r, stagger=3.0, pose=None):
    for s in (-1, 1):                                               # far side first, then near
        zz = s * z
        for (pts, radii), d in ((fore, stagger), (hind, -stagger)):          # the far pair stands a step apart, so all four show
            off = [(x + (d * (1 - i / (len(pts) - 1) * 0.0) if s < 0 else 0), y) for i, (x, y) in enumerate(pts)]
            off = [(x if i == 0 or s > 0 else x, y) for i, (x, y) in enumerate(off)]
            if pose:
                off = _posed(off, *pose[(s, "fore" if d > 0 else "hind")])
            mo.limb([(x, y, zz) for x, y in off], radii, mat)
            mo.ball((off[-1][0] + 0.8, off[-1][1] - 2.5 + hoof_r - 0.4, zz), hoof_r, hoof)


# ---------------------------------------------------------------------------------------------- the Emberstag
COAT = [(10, 9, 14), (20, 18, 27), (33, 30, 44), (50, 46, 66), (72, 67, 92), (98, 92, 122), (128, 122, 152)]   # seven steps (Jay: "can be detailed more")
HORN = [(34, 22, 18), (62, 42, 30), (96, 68, 48), (134, 100, 70)]
CRIM = [(60, 10, 14), (104, 18, 20), (150, 32, 26), (196, 58, 36)]
GOLD = [(140, 96, 26), (214, 164, 56), (250, 222, 120)]
HOOF = [(10, 8, 10), (28, 22, 24), (52, 44, 46)]
FIRE = [(120, 24, 10), (214, 70, 14), (250, 150, 30), (255, 226, 110), (255, 250, 214)]
C_COAT, C_HORN, C_HOOF, C_TINE, C_FLAME, C_TAIL = 1, 2, 3, 4, 5, 6
TAIL = [(40, 38, 50), (70, 66, 82), (110, 104, 120), (160, 152, 160), (206, 198, 196)]


def emberstag(west=False, pose=None):
    mo = Model(oy=61, ox=31 if west else 33, k=0.8, mirror=west)
    legs(mo, C_COAT, C_HOOF,
         ([(10, 25), (10.8, 15), (10.4, 13.5), (11, 2.5)], [4.4, 2.5, 2.7, 1.8]),
         ([(-13, 25), (-10.5, 16), (-13.8, 10), (-12.5, 2.5)], [5.6, 3.0, 2.4, 1.8]), 5.0, 2.2, stagger=4.0, pose=pose)
    emberstag.cut = mo.px((0, 19.0, 0))[1]                                                          # the belly line: the walk is locked above it
    mo.limb([(-13, 27.5, 0), (-2, 26.5, 0), (10, 28.5, 0)], [8.2, 7.4, 9.8], C_COAT)             # barrel and deep chest
    mo.ball((12, 30, 0), 8.2, C_COAT)                                                               # shoulder
    mo.limb([(-19.5, 31, 0), (-24.5, 35, 0)], [3.0, 1.5], C_TAIL)                                   # tail, carried up, pale beneath
    mo.limb([(12, 33, 0), (15, 41, 0), (17.5, 48, 0), (21, 52.5, 0)], [7.0, 5.0, 4.0, 3.8], C_COAT)     # the arched neck
    mo.limb([(21, 53, 0), (25, 52, 0), (31.5, 49.2, 0)], [4.8, 3.9, 2.4], C_COAT)                   # head and muzzle
    for s in (-1, 1):
        mo.limb([(19.5, 55.5, s * 3), (15.5, 58.5, s * 6.5)], [1.8, 0.7], C_COAT)                   # ears
    tips = []
    for s in (-1, 1):                                                                              # the rack: a beam and four tines a side
        z = s * 3.0
        beam = [(21, 56, z), (16.5, 62, z * 2.2), (15.5, 68, z * 3.2), (18.5, 72, z * 3.6)]
        mo.ball((21, 55.2, z * 0.9), 2.1, C_HORN)                                                   # the burr where it grows from the skull
        mo.limb(beam[:3], [1.7, 1.4, 1.1], C_HORN)
        mo.limb(beam[2:], [1.1, 0.75], C_TINE, 0.0, 1.0)
        tines = ([(20, 58, z * 1.5), (26, 62.5, z * 2.0)], [(16.5, 63, z * 2.3), (21.5, 67.5, z * 2.7)],
                 [(15.7, 66, z * 3.0), (11, 70.5, z * 3.7)])
        for tn in tines:
            mo.limb(tn, [1.25, 0.7], C_TINE, 0.0, 1.0)
        tips += [beam[-1]] + [tn[-1] for tn in tines]
    for (x, y, z) in tips:                                                                          # a low flame on every tip
        mo.limb([(x, y + 0.4, z), (x + 0.2, y + 2.4, z)], [1.0, 0.4], C_FLAME, 0.0, 1.0)

    def tine(t, l):
        return HORN[min(3, int((0.15 + 0.85 * l) * 4))] if t < 0.6 else FIRE[0 if t < 0.74 else 1 if t < 0.88 else 2]

    def flame(t, l):
        return FIRE[4 if t < 0.3 else 3 if t < 0.6 else 2 if t < 0.85 else 1]

    a = shade(mo, {C_COAT: COAT, C_HORN: HORN, C_HOOF: HOOF, C_TAIL: TAIL}, {C_TINE: tine, C_FLAME: flame}, floor=0.14, gamma=0.8)
    X, Y, Z = mo.world()
    coat = mo.M == C_COAT
    hem = 23.6 + 1.6 * np.abs(np.sin((X + 9.5) * math.pi / 4.3))                                    # a scalloped hem
    cloth = coat & (X > -9.5) & (X < 3.5) & (Y > hem) & (Z > -6)                                    # the saddle cloth, following the back
    lit = np.clip((mo.NRM * mo.L).sum(-1), 0, 1)
    for y, x in zip(*np.nonzero(cloth)):
        a[y, x, :3] = CRIM[min(3, int((0.1 + 0.9 * lit[y, x]) * 4))]
        if Y[y, x] < hem[y, x] + 1.3 or X[y, x] < -8.3 or X[y, x] > 2.3:
            a[y, x, :3] = GOLD[1 if lit[y, x] < 0.6 else 2]                                         # its gold border
        elif Y[y, x] > 33.2 and -6.5 < X[y, x] < 0.5:
            a[y, x, :3] = HORN[1 if lit[y, x] < 0.7 else 2]                                         # a leather seat on top
    cx, cy = mo.px((-3, 31.5, 8.2))
    for dx, dy in ((0, -2), (0, -1), (-1, 0), (0, 0), (1, 0), (-1, 1), (0, 1), (1, 1)):             # a stitched gold flame
        if cloth[cy + dy, cx + dx]:
            a[cy + dy, cx + dx, :3] = GOLD[2 if dy < 1 else 1]
    # Coat detail in tone steps (Jay, 2026-12-26: "the deer looks cool but can be detailed more"): a dark stripe down the
    # spine, a paler throat, belly and inner haunch as a deer has, the round of the haunch and shoulder picked out, a
    # short mane of darker locks down the back of the neck, and cinders smouldering in the flank.
    def step(y, x, d):
        c = tuple(int(v) for v in a[y, x, :3])
        if c in COAT:
            a[y, x, :3] = COAT[max(0, min(len(COAT) - 1, COAT.index(c) + d))]
    body = coat & ~cloth
    for y, x in zip(*np.nonzero(body)):
        up = mo.NRM[y, x, 1]
        if up > 0.8 and Y[y, x] > 30 and X[y, x] < 12:
            step(y, x, -1)                                                                          # the spine
        elif up < -0.05 and Y[y, x] > 17:
            step(y, x, 1)                                                                           # belly, throat and under the tail
        if X[y, x] > 19 and Y[y, x] < 51.5 and Y[y, x] > 44 and Z[y, x] > 0:
            step(y, x, 1)                                                                           # a pale throat patch
        hx, hy = X[y, x] + 13, Y[y, x] - 26                                                         # the round of the haunch
        if 5.2 < math.hypot(hx, hy * 1.1) < 6.4 and hx < 3 and Z[y, x] > 3:
            step(y, x, -1)
        elif math.hypot(hx + 1.2, hy - 1.5) < 3.2 and Z[y, x] > 3:
            step(y, x, 1)
        sx, sy = X[y, x] - 11.5, Y[y, x] - 28                                                       # and of the shoulder
        if 5.6 < math.hypot(sx, sy) < 6.6 and sx < 2 and sy < 3 and Z[y, x] > 3:
            step(y, x, -1)
        if 11 < X[y, x] < 19 and Y[y, x] > 36 and mo.NRM[y, x, 0] < -0.35 and (int(Y[y, x] * 1.0) % 3 == 0):
            step(y, x, -2)                                                                          # the mane's locks down the back of the neck
    for (wx, wy) in ((-15.5, 29.5), (-11.5, 24.5), (-16.5, 24), (-13.5, 20.5), (5.5, 24.5), (8.5, 21.5), (13.5, 25.5), (15, 36.5), (-12.5, 30.5)):
        cxx, cyy = mo.px((wx, wy, 7.5))
        if 0 <= cyy < N and body[cyy, cxx] and tuple(a[cyy, cxx, :3]) != LINE:
            a[cyy, cxx, :3] = FIRE[1] if (int(wx * 2) % 3 == 0) else FIRE[0]                         # cinders in the coat
    a = contours(a, mo, keep=(C_TINE, C_FLAME))
    fl = np.argwhere(np.isin(mo.M, (C_TINE, C_FLAME)) & (mo.T > 0.5))                               # ember light falling on head and shoulders
    for y, x in zip(*np.nonzero(coat & ~cloth)):
        d = np.sqrt(((fl - (y, x)) ** 2).sum(1)).min()
        if d < 11 and mo.NRM[y, x, 1] > 0.25 and tuple(a[y, x, :3]) != LINE:
            k = (1 - d / 11) * min(1.0, mo.NRM[y, x, 1] + 0.3)
            step = 1 if k > 0.55 else 0
            base = np.array(COAT[min(len(COAT) - 1, COAT.index(tuple(int(v) for v in a[y, x, :3])) + step)]) if tuple(int(v) for v in a[y, x, :3]) in COAT else a[y, x, :3].astype(int)
            a[y, x, :3] = np.clip(base + np.array((70, 14, -26)) * (0.45 if k < 0.3 else 0.75 if k < 0.6 else 1.0), 0, 255)
    ex, ey = mo.px((25.5, 53.8, 3.8))
    sg = -1 if west else 1
    a[ey, ex, :3] = FIRE[3]                                                                         # an ember eye
    a[ey, ex + sg, :3] = FIRE[2]
    nx, ny = mo.px((33.1, 49.4, 0.6))
    a[ny:ny + 2, (nx if west else nx - 1):(nx + 2 if west else nx + 1), :3] = HOOF[0]              # nose
    emberstag.tips = [mo.px((x, y + 2.4, z)) for (x, y, z) in tips]                                 # where each flame stands, for the fire loop
    return edge(a)


# ------------------------------------------------------------------------------------------- the Moonpelt Wolf
PELT = [(44, 54, 84), (72, 88, 122), (106, 124, 156), (146, 162, 190), (188, 200, 220), (222, 230, 242), (246, 250, 255)]
BLUE = [(18, 28, 84), (30, 52, 128), (48, 82, 172), (84, 124, 212)]
PAW = [(72, 88, 122), (146, 162, 190), (222, 230, 242)]
SILVER = [(150, 162, 186), (214, 222, 236), (250, 252, 255)]
W_PELT, W_PAW, W_NOSE, W_EAR, W_TAIL = 1, 2, 3, 4, 5
CLOTH = (-11.5, 5.5, 17.0)                                           # world X from, X to, Y above: where the cloth lies


def locks(mo, centre, R, n_lat, n_lon, length, r0, rng, lat=(15, 165), lon=(-80, 80), mat=W_PELT, bare=None, lay=(-1.0, -0.55, 0.0), out=0.35):
    """Overlapping locks of fur on a round mass: each a little cone lying back and down along the pelt."""
    cx, cy, cz = centre
    for i in range(n_lat):
        la = math.radians(lat[0] + (lat[1] - lat[0]) * (i + 0.5) / n_lat)
        for j in range(n_lon):
            lo = math.radians(lon[0] + (lon[1] - lon[0]) * (j + (0.5 if i % 2 else 0.0) + 0.25) / n_lon + rng.uniform(-4, 4))
            n = np.array((math.sin(la) * math.sin(lo) * -1.0, math.cos(la), math.sin(la) * math.cos(lo)))   # outward
            p = np.array((cx, cy, cz)) + n * (R - 0.6)
            if bare and bare[0] < p[0] < bare[1] and p[1] > bare[2]:
                continue                                             # no locks where the cloth lies
            back = np.array(lay) + n * out
            back /= np.linalg.norm(back)
            L = length * rng.uniform(0.8, 1.25)
            mo.limb([p, p + back * L], [r0 * rng.uniform(0.85, 1.15), 0.45], mat)


def moonpelt(west=False, pose=None, life=None):
    """Drawn again from a wolf's stance (the lead, 2026-12-26: forelegs were two posts longer than the hind legs, the
    coat was noise, the ear a spike): a long low body, the head carried forward level with the back, four feet on one
    level, forelegs with a wrist, hind legs with a high hock, small ears, and the coat laid in a few large clumps that
    follow the body. Tibia's wolves were looked at for stance and proportion only."""
    rng = np.random.default_rng(7)
    mo = Model(oy=59, ox=(35 if west else 27) + int((life or {}).get("ox", 0)), k=0.95, mirror=west)   # life["ox"]: moved whole in its square
    # life (Jay, 2026-12-27: "this needs to have more life to it. the tail can move, head can sway"): in a walk frame
    # the head and neck turn about the shoulder by life["head"] degrees (up is positive), the ruff's clumps lean by
    # life["ruff"], and the brush swings from its root by life["tail"] (forward is positive) with its tip bent a
    # further life["curl"], so it hangs in a curve. With no life given every number below is the standing one.
    life = life or {}

    def turn(q, c, deg):
        g = math.radians(deg)
        dx, dy = q[0] - c[0], q[1] - c[1]
        return (c[0] + dx * math.cos(g) - dy * math.sin(g), c[1] + dx * math.sin(g) + dy * math.cos(g)) + tuple(q[2:])

    h_dx, h_dy = life.get("reach", 0.0), life.get("head_up", 0.0)   # the head carried level: moved whole, forward and up, by these
                                                                    # (the neck's far end goes with it, so the neck fur takes up the difference)

    def hd(q):
        q = turn(q, (12.0, 26.5), life.get("head", 0.0))
        return (q[0] + h_dx, q[1] + h_dy) + tuple(q[2:])
    t_root = (-19, 24.5, 0)
    t_mid = turn((-22.5, 18, 0), t_root, life.get("tail", 0.0) * 0.55)
    t_tip = turn(turn((-25, 9, 0), t_root, life.get("tail", 0.0)), t_mid, life.get("curl", 0.0))
    t_rad, t_lock = [2.6, 4.2, 1.6], 4.2
    t_pts, t_lay = [t_root, t_mid, t_tip], (-0.3, -1.0, 0.0)
    if life.get("chain"):                                           # a walking brush: three joints from the root, each given as the
        seg, t_pts = life.get("seg", 4.6), [t_root]                 # angle it points at (0 straight back, up positive), so it can
        for g in life["chain"]:                                     # lift into the air above the back and bend as a wave
            x_, y_ = t_pts[-1][0] - seg * math.cos(math.radians(g)), t_pts[-1][1] + seg * math.sin(math.radians(g))
            t_pts.append((x_, y_, 0))
        t_rad, t_lock, t_mid, t_tip = [2.4, 3.0, 2.5, 0.6], 3.0, t_pts[1], t_pts[-1]
        g = math.radians(life["chain"][1])
        t_lay = (-math.cos(g), math.sin(g), 0.0)                    # its fur lies along it
    moonpelt.tail_tip = mo.px(t_tip)
    moonpelt.skull = mo.px(hd((22.5, 26.5, 0)))
    fore = ([(10.5, 20), (10.0, 12.0), (11.2, 10.0), (10.6, 3)], [3.6, 2.0, 2.1, 1.6])            # elbow, forearm, a wrist that kinks forward, the foot
    hind = ([(-13, 21), (-8.5, 14.5), (-16.5, 10.0), (-14.0, 3)], [5.8, 3.8, 2.5, 2.0])           # thigh, stifle, a high hock well back, the foot
    for sd in (-1, 1):                                                                             # far pair first, a short step apart
        for which, (pts, radii), d in (("fore", fore, 4.0), ("hind", hind, 5.0)):
            if west:                                                                               # facing west Tibia's wolf shows two legs (measured beside look 27,
                d = -1.0                                                                           # never drawn over): the far pair stands behind the near pair
            off = [(x + (d if sd < 0 else 0), y) for x, y in pts]
            if pose:                                                                               # a walk frame: the leg turns from its top joint
                a_, b_, r_ = pose[(sd, which)]
                if which == "hind":                                                                      # a wolf's hind leg already kinks back at the hock:
                    a_, b_ = a_ * 0.8, b_ * 0.3                                                    # folded as far as a foreleg it swung up over the tail
                off = _posed(off, a_, b_, r_)
            mo.limb([(x, y, sd * 5.2) for x, y in off], radii, W_PELT)
            py_ = off[-1][1] - 0.8
            if west:                                                                               # a paw whose toes lift: no flat sole ending in a wall
                mo.limb([(off[-1][0] - 0.5, py_, sd * 5.2), (off[-1][0] + 1.6, py_ - 0.2, sd * 5.2), (off[-1][0] + 3.2, py_ + 0.7, sd * 5.2)], [2.1, 1.8, 1.2], W_PAW)
            else:
                mo.limb([(off[-1][0] - 0.5, py_, sd * 5.2), (off[-1][0] + 3.0, py_ - 0.4, sd * 5.2)], [2.1, 1.7], W_PAW)   # a paw, toes forward
    mo.limb([(-14, 23, 0), (-3, 23.5, 0), (9, 24, 0)], [6.6, 5.6, 7.8], W_PELT)                    # a long body: lean waist, deep chest
    mo.limb(t_pts, t_rad, W_TAIL, 0.0, 1.0)                             # the brush, hanging
    mo.ball((10.5, 26, 0), 7.8, W_PELT)                                                            # the ruff's mass over the shoulders
    mo.limb([(12, 26.5, 0), hd((19, 26.5, 0))], [6.6, 5.6], W_PELT)                                # the neck, carried forward and level
    mo.ball(hd((22.5, 26.5, 0)), 5.6, W_PELT)                                                      # the skull
    for sd in (-1, 1):
        mo.ball(hd((22, 25, sd * 3.6)), 3.6, W_PELT)                                               # cheeks
    mo.limb([hd((25.5, 25.5, 0)), hd((31.5, 23.6, 0))], [3.9, 2.6], W_PELT)                        # the muzzle, long and tapering
    mo.ball(hd((33.0, 24.2, 0)), 1.7, W_NOSE)
    mo.limb([hd((21.5, 30.5, -3.6)), hd((21.0, 35.5, -4.6))], [2.5, 0.7], W_PELT)                  # two small pricked ears: the far one
    mo.limb([hd((19.5, 30.5, 3.6)), hd((18.5 - life.get("ear", 0.0), 35.5 - life.get("ear", 0.0) * 0.3, 4.6))], [2.7, 0.7], W_EAR)                     # and the near one
    clump = dict(lay=(-1.0, -0.3, 0.0), out=0.1)
    ruff = dict(clump, lay=turn((-1.0, -0.3, 0.0), (0.0, 0.0), life.get("ruff", 0.0))) if life.get("ruff") else clump
    locks(mo, (10.5, 26, 0), 7.8, 3, 3, 8.0, 2.6, rng, lat=(20, 130), bare=CLOTH, **ruff)           # the ruff: a few big clumps lying back
    locks(mo, (-12, 23, 0), 6.6, 2, 3, 6.5, 2.4, rng, lat=(30, 120), lon=(-60, 80), bare=CLOTH, **clump)   # and over the haunch
    locks(mo, (8.5, 23, 0), 7.8, 1, 4, 4.5, 1.9, rng, lat=(120, 160), lay=(-0.6, -0.8, 0.0), out=0.1)  # the chest's fringe
    locks(mo, t_mid, t_lock, 2, 3, 5.0, 1.9, rng, lat=(40, 160), mat=W_TAIL, lay=t_lay, out=0.12)   # the brush
    a = shade(mo, {W_PELT: PELT, W_PAW: PAW, W_NOSE: HOOF, W_EAR: PELT, W_TAIL: PELT[:5]}, floor=0.1, gamma=0.8)
    moonpelt.tail_mask = mo.M == W_TAIL
    tip = (mo.M == W_TAIL) & (mo.T > 0.72)
    for y, x in zip(*np.nonzero(tip)):
        c = tuple(int(v) for v in a[y, x, :3])
        a[y, x, :3] = PELT[max(0, PELT.index(c) - 2)]                                               # the brush's dark tip
    X, Y, Z = mo.world()
    lit = np.clip((mo.NRM * mo.L).sum(-1), 0, 1)
    pelt = mo.M == W_PELT
    cloth = pelt & (X > -9.5) & (X < 3.5) & (Y > 19.5) & (Z > -7)                                   # the blue cloth, following the back
    back = pelt & ~cloth & ((X < 17) | (Y > 31))                                                                 # a blue-grey back over a cold white underside
    for y, x in zip(*np.nonzero(back)):
        up = mo.NRM[y, x, 1]
        c = tuple(int(v) for v in a[y, x, :3])
        if up > 0.25 and c in PELT:
            a[y, x, :3] = PELT[max(1, PELT.index(c) - (2 if up > 0.5 else 1))]
    for y, x in zip(*np.nonzero(cloth)):
        a[y, x, :3] = BLUE[min(3, int((0.08 + 0.92 * lit[y, x]) * 4))]
        if Y[y, x] < 21.0 or X[y, x] < -8.3 or X[y, x] > 2.3:
            a[y, x, :3] = SILVER[1 if lit[y, x] < 0.6 else 2]                                       # its silver border
    # Jay, 2026-12-26: "the moon needs to be centered on the blue thing in all frames". It was placed from a point on
    # the body, which sat left of the cloth's middle; it is now placed on the middle of the cloth as it is seen, in
    # every view and every walk frame, and it faces the way the wolf faces.
    ys_, xs_ = np.nonzero(cloth)
    sgn = -1 if west else 1
    cx, cy = int(round(xs_.mean() - sgn * 1.0)), int(round(ys_.mean() + 0.5))
    for dx, dy in ((sgn * q, r) for q, r in ((1, -3), (0, -2), (1, -2), (-1, -1), (0, -1), (-1, 0), (0, 0), (-1, 1), (0, 1), (1, 1), (0, 2), (1, 2), (2, 2), (3, 2), (4, 1))):
        if 0 <= cy + dy < N and cloth[cy + dy, cx + dx]:                                            # a moon, not a letter: thick in the
            a[cy + dy, cx + dx, :3] = SILVER[2]                                                     # middle, pointed ends, tilted back
    a = contours(a, mo, jump=5.0, dark=PELT[1])
    tl = mo.M == W_TAIL
    pd = np.pad(tl, 1)
    rim = (pd[:-2, 1:-1] | pd[2:, 1:-1] | pd[1:-1, :-2] | pd[1:-1, 2:]) & ~tl & (mo.M > 0)
    a[rim, :3] = PELT[0]                                                                            # a dark line parts the brush from the rump
    ex, ey = mo.px(hd((25.0, 28.6, 4.4)))
    a[ey - 1:ey + 2, ex - 1:ex + 3, :3] = PELT[1]                                                   # a dark socket
    a[ey, ex:ex + 2, :3] = (110, 214, 255)                                                          # a moon-blue eye
    a[ey, ex + 1, :3] = (210, 244, 255)
    ix, iy = mo.px(hd((19.0, 33.0, 4.4)))
    a[iy - 1:iy + 2, ix, :3] = PELT[1]                                                              # the ear's dark inside
    mx, my = mo.px(hd((31, 22.6, 2.2)))
    a[my, mx - 4:mx + 1, :3] = PELT[1]                                                              # the line of the mouth
    return edge(a)


FIGS = (("emberstag", "The Emberstag (shop mount), facing east", emberstag, FIRE),
        ("moonpelt_wolf", "The Moonpelt Wolf (shop mount), facing east", moonpelt, [(110, 214, 255), (210, 244, 255)]))


def main():
    names = sys.argv[1:] or [f[0] for f in FIGS]
    pony = np.array(Image.open(ROOT / "art" / "output" / "fell_pony_c" / "frames" / "E_0.png").convert("RGBA"))   # our own drawing
    row = [pony]
    for name, title, fn, glow in FIGS:
        if name not in names:
            continue
        f = fn()
        (OUT / name).mkdir(parents=True, exist_ok=True)
        Image.fromarray(f).save(OUT / name / "E_0.png")
        if name == "moonpelt_wolf":                                  # Jay approved the east view (2026-12-26): west is the same animal
            w = fn(west=True)                                         # facing left, lit from the upper left; south and north are east
            for v, im in (("W", w), ("S", f.transpose(1, 0, 2)), ("N", w.transpose(1, 0, 2))):     # and west turned about the diagonal
                Image.fromarray(np.ascontiguousarray(im)).save(OUT / name / f"{v}_0.png")
            (OUT / name / "walk").mkdir(exist_ok=True)                 # the walk, built as the Emberstag's (art/CLAUDE.md, the walk rule)
            for k in range(8):
                for v, west in (("E", False), ("W", True)):
                    step = fn(west=west, pose=gait2(k, swing=21.0, bend=40.0, px=0.95))
                    o = np.zeros_like(step)
                    o[BOB[k]:] = step[:64 - BOB[k]]
                    Image.fromarray(o).save(OUT / name / "walk" / f"{v}_{k + 1}.png")
                    Image.fromarray(np.ascontiguousarray(o.transpose(1, 0, 2))).save(OUT / name / "walk" / f"{'S' if v == 'E' else 'N'}_{k + 1}.png")
        if name == "emberstag":                                      # its other three views: west is the same animal facing left, lit from the
            import json                                               # upper left; south and north are east and west turned about the diagonal
            tips = {"E": [list(map(int, t)) for t in emberstag.tips]}
            w = fn(west=True)
            tips["W"] = [list(map(int, t)) for t in emberstag.tips]
            tips["S"], tips["N"] = [[y, x] for x, y in tips["E"]], [[y, x] for x, y in tips["W"]]
            for v, im in (("W", w), ("S", f.transpose(1, 0, 2)), ("N", w.transpose(1, 0, 2))):
                Image.fromarray(np.ascontiguousarray(im)).save(OUT / name / f"{v}_0.png")
            (OUT / name / "tips.json").write_text(json.dumps(tips))
            # The walk: the body is ONE picture moved by whole pixels (BOB); each leg is drawn per step with its own
            # shoulder or haunch, under the same coat, so no line shows where it joins (art/CLAUDE.md).
            cut = emberstag.cut
            (OUT / name / "bob.json").write_text(json.dumps(list(BOB)))
            (OUT / name / "walk").mkdir(exist_ok=True)
            (OUT / name / "cut.txt").write_text(str(cut))
            for k in range(8):
                for v, st, west in (("E", f, False), ("W", w, True)):
                    step = fn(west=west, pose=gait2(k))
                    o = np.zeros_like(step)
                    o[BOB[k]:] = step[:64 - BOB[k]]
                    Image.fromarray(o).save(OUT / name / "walk" / f"{v}_{k + 1}.png")
                    Image.fromarray(np.ascontiguousarray(o.transpose(1, 0, 2))).save(OUT / name / "walk" / f"{'S' if v == 'E' else 'N'}_{k + 1}.png")
        shopkit.sheet(f, title, OUT / name / "sheet.png")
        row.append(f)
        ys, xs = np.nonzero(f[..., 3])
        print(name, "box", xs.min(), ys.min(), xs.max(), ys.max(), "lint:", len(shopkit.lint(f, glow=glow)))
    al = Image.new("RGB", (len(row) * 70 + 6 + len(row) * 390, 396), (128, 128, 128))
    for i, f in enumerate(row):
        im = Image.fromarray(f)
        al.paste(im, (6 + i * 70, 6), im)
        big = im.resize((384, 384), Image.NEAREST)
        al.paste(big, (len(row) * 70 + 6 + i * 390, 6), big)
    al.save(OUT / "beside_pony.png")


if __name__ == "__main__":
    main()
