#!/usr/bin/env python3
"""HL9: Sunscale's body drawn again, dead (Jay, 2026-12-26: "compar this body to similar dead tibia bodys. is it
right? ... it kinda looks like it still standing, just compressed. not dead."). He was right: the first one was the
living figure pressed flat with its legs still under it, which CORPSE_RULES C1 forbids.

Compared with Tibia's dead dragon, dragon lord and wyvern: each lies over on its side with the belly toward us, the
neck and head stretched out on the ground, the legs loose in the air or across the belly, and the wings flat on the
ground beneath. So this one is a new drawing, by hand, of our own Sunscale in that state: over on its side, the pale
belly toward us, the neck and head on the ground with the jaw open and the eye shut, four slack legs, one wing spread
flat on the ground behind its back and the other crushed under it, the tail limp, a dark pool under the head.
Nothing is taken from Tibia's bodies and nothing from the living frames but the colours. ONE picture.

  python art/sketches/hl9_sunscale_dead.py      # -> .local/review/hl9/sunscale_corpse/{corpse.png, sheet.png}
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / ".local" / "review" / "hl9" / "sunscale_corpse"
LINE = (30, 16, 6)
GOLD = [(74, 40, 8), (118, 74, 16), (156, 110, 26), (190, 146, 40), (212, 176, 66), (228, 200, 108)]
CREAM = [(120, 96, 52), (168, 148, 100), (204, 188, 140), (228, 216, 172)]
WING = [(76, 34, 6), (124, 62, 12), (164, 92, 20), (192, 120, 34), (214, 148, 60)]
HORN = [(126, 116, 92), (192, 184, 156), (236, 232, 208)]
Y, X = np.mgrid[0:64, 0:64]
XC, YC = X + 0.5, Y + 0.5


def caps(pts):
    """a bent limb: [(point, half-width)...] -> how far inside each pixel is (below 1 = inside)"""
    d = np.full((64, 64), 9.0)
    for ((x0, y0), r0), ((x1, y1), r1) in zip(pts, pts[1:]):
        L = max(1e-6, (x1 - x0) ** 2 + (y1 - y0) ** 2)
        t = np.clip(((XC - x0) * (x1 - x0) + (YC - y0) * (y1 - y0)) / L, 0, 1)
        d = np.minimum(d, np.hypot(XC - (x0 + (x1 - x0) * t), YC - (y0 + (y1 - y0) * t)) / (r0 + (r1 - r0) * t))
    return d


def poly(points):
    m = Image.new("L", (64, 64), 0)
    ImageDraw.Draw(m).polygon(points, fill=1)
    return np.array(m) > 0


def put(a, mask, colour):
    """paint one part over what is there, with a dark line where it meets the parts already drawn"""
    had = a[..., 3] > 0
    for y, x in zip(*np.nonzero(mask)):
        a[y, x] = (*colour(x, y), 255)
    pd = np.pad(mask, 1)
    ring = (pd[:-2, 1:-1] | pd[2:, 1:-1] | pd[1:-1, :-2] | pd[1:-1, 2:]) & ~mask & had
    a[ring, :3] = LINE


def ramp(r, t):
    return r[int(round(max(0.0, min(1.0, t)) * (len(r) - 1)))]


def limb(a, pts, r=GOLD, claws=True):
    d = caps(pts)
    (ex, ey), _ = pts[1]
    put(a, d <= 1.0, lambda x, y: ramp(r, 0.78 - d[y, x] * 0.3 - (x - ex) * 0.03 - (y - ey) * 0.02))
    if claws:
        (px, py), pr = pts[-1]
        (qx, qy), _ = pts[-2]
        n = math.hypot(px - qx, py - qy) or 1
        ux, uy = (px - qx) / n, (py - qy) / n
        for s in (-1.4, 0.0, 1.4):
            for o in (0.4, 1.4):
                cx, cy = px + ux * (pr + o) - uy * s, py + uy * (pr + o) + ux * s
                if 0 <= int(cx) < 64 and 0 <= int(cy) < 64:
                    a[int(cy), int(cx)] = (*HORN[2], 255)


def corpse():
    """The body lies on its back on the slant: rump upper right, chest in the middle, head lower left on the ground.
    The pale belly faces up and the four legs stick up into the air, bent and limp; one wing is spread flat on the
    ground beneath it, toward us, and the other is crumpled under the rump. (A first try with the legs hanging down
    was read by a fresh helper as "reclining or mid-stride", not dead.)"""
    a = np.zeros((64, 64, 4), np.uint8)
    pool = ((XC - 21) / 13.0) ** 2 + ((YC - 57.5) / 5.0) ** 2 <= 1         # the pool under the head
    a[pool] = (92, 20, 18, 255)
    a[pool & (((XC - 21) / 8.0) ** 2 + ((YC - 58) / 2.8) ** 2 <= 1)] = (124, 30, 24, 255)

    # the spread wing, flat on the ground beyond the back: a fan of ribs from the shoulder
    root = (37, 34)
    tips = [(25, 50), (31, 58), (41, 62), (51, 59), (58, 51), (62, 42)]
    edge = [(27, 42)]
    for i, tp in enumerate(tips):
        edge.append(tp)
        if i + 1 < len(tips):
            nx, ny = tips[i + 1]
            mx, my = (tp[0] + nx) / 2, (tp[1] + ny) / 2
            edge.append((mx + (root[0] - mx) * 0.24, my + (root[1] - my) * 0.24))      # the scallop between two ribs
    edge.append((53, 30))
    wing = poly(edge)

    def membrane(x, y):
        k = int((math.atan2(y - root[1], x - root[0]) + math.pi) / 0.33)
        far = math.hypot(x - root[0], y - root[1]) / 26.0
        return ramp(WING, 0.78 - far * 0.3 - (k % 2) * 0.24)
    put(a, wing, membrane)
    for tp in tips:                                                    # the ribs
        n = int(max(abs(tp[0] - root[0]), abs(tp[1] - root[1])))
        for k in range(n + 1):
            x, y = round(root[0] + (tp[0] - root[0]) * k / n), round(root[1] + (tp[1] - root[1]) * k / n)
            if wing[y, x]:
                a[y, x, :3] = WING[0] if k % 5 else WING[4]

    # the crushed wing: crumpled membrane and snapped ribs sticking out from under the belly
    crush = poly([(45, 19), (51, 12), (55, 15), (53, 18), (59, 18), (55, 23), (49, 22)])
    put(a, crush, lambda x, y: ramp(WING, 0.34 + ((x + 2 * y) % 5 == 0) * 0.35 - ((x * 2 + y) % 4 == 0) * 0.2))
    for k in range(8):
        a[20 - k, 47 + k, :3] = WING[0]

    # the tail, limp on the ground
    tail = [((49, 24), 4.2), ((56, 25), 3.2), ((60, 31), 2.5), ((59, 38), 1.9), ((61, 45), 1.1)]
    d = caps(tail)
    put(a, d <= 1.0, lambda x, y: ramp(GOLD, 0.62 - d[y, x] * 0.25 - (y - 16) * 0.02))

    # the two legs that lie underneath
    limb(a, [((43, 22), 3.2), ((40, 13), 2.6), ((34, 14), 2.1)])
    limb(a, [((25, 33), 3.0), ((20, 25), 2.5), ((14, 27), 2.0)])

    # the body, over on its side
    R, C = (46.0, 25.0), (24.0, 40.0)
    n = math.hypot(C[0] - R[0], C[1] - R[1])
    ux, uy = (C[0] - R[0]) / n, (C[1] - R[1]) / n
    vx, vy = -uy, ux                                                   # toward the belly (lower right)
    if vy > 0:
        vx, vy = -vx, -vy                                              # the belly is the upper side
    d = caps([(R, 8.4), (((R[0] + C[0]) / 2, (R[1] + C[1]) / 2), 9.4), (C, 9.0)])

    def hide(x, y):
        along = (x + .5 - R[0]) * ux + (y + .5 - R[1]) * uy
        v = ((x + .5 - R[0]) * vx + (y + .5 - R[1]) * vy) / 9.0        # -1 at the back, +1 at the belly
        if v > 0.3:
            c = ramp(CREAM, 1.0 - (v - 0.3) * 0.8)
            return CREAM[0] if (int(along) % 4 == 1 and v > 0.4) else c   # the belly plates
        if v < -0.55:
            return ramp(GOLD, 0.2 + ((int(along) + (int(v * 9) % 2) * 2) % 4 < 2) * 0.24)   # the back's scales
        return ramp(GOLD, 0.9 - abs(v + 0.15) * 0.55)
    put(a, d <= 1.0, hide)

    # the neck and the head, down on the ground, facing left, the jaw open
    neck = [((20, 43), 6.2), ((14, 48), 4.9), ((11, 51), 4.2)]
    d = caps(neck)
    put(a, d <= 1.0, lambda x, y: ramp(CREAM, 0.85 - d[y, x] * 0.2) if (8 * x + 9 * y < 541) else ramp(GOLD, 0.8 - d[y, x] * 0.35))
    skull = [((10.5, 51.5), 5.4), ((5.5, 55.2), 3.4), ((2.8, 57.2), 1.9)]
    d2 = caps(skull)
    put(a, d2 <= 1.0, lambda x, y: ramp(GOLD, 0.86 - d2[y, x] * 0.3 - (y - 52) * 0.03))
    jaw = [((10.5, 57.8), 2.0), ((6.5, 60.2), 1.4), ((4.5, 61.2), 0.9)]
    d3 = caps(jaw)
    put(a, d3 <= 1.0, lambda x, y: ramp(GOLD, 0.5 - d3[y, x] * 0.2))
    for x, y in ((6, 58), (7, 58), (8, 57), (7, 59), (9, 57)):          # the open mouth
        a[y, x] = (96, 22, 20, 255)
    a[59, 5] = a[60, 4] = (186, 70, 70, 255)                            # the tongue out
    for x, y in ((7, 52), (9, 52), (8, 53), (7, 54), (9, 54)):          # the eye: a dead cross
        a[y, x] = (*LINE, 255)
    for pts, w0 in (([(12, 48), (17, 44), (23, 45)], 3.4), ([(14, 53), (19, 54), (24, 57)], 3.0)):   # the horns
        hd = caps([(q, w0 / 2 * (1 - i * 0.3)) for i, q in enumerate(pts)])
        put(a, hd <= 1.0, lambda x, y: ramp(HORN, 0.95 - hd[y, x] * 0.5))
    a[57, 4] = a[58, 3] = (*HORN[2], 255)                               # a tusk

    # the two legs on top: slack, bent, their paws in the air
    limb(a, [((30, 34), 3.4), ((29, 23), 2.7), ((36, 22), 2.1)])
    limb(a, [((48, 25), 3.9), ((50, 13), 2.9), ((57, 13), 2.2)])

    op = a[..., 3] > 0
    pd = np.pad(op, 1)
    near = pd[:-2, 1:-1] | pd[2:, 1:-1] | pd[1:-1, :-2] | pd[1:-1, 2:]
    a[near & ~op] = (*LINE, 255)
    return a


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    f = corpse()
    Image.fromarray(f).save(OUT / "corpse.png")
    live = Image.open(ROOT / "art" / "output" / "sunscale" / "frames" / "E_0.png").convert("RGBA")
    sheet = Image.new("RGBA", (64 * 9 + 250, 64 * 9 + 60), (128, 128, 128, 255))
    d = ImageDraw.Draw(sheet)
    d.text((10, 6), "Sunscale's body, dead: game size (alive beside it), then enlarged", fill="white")
    sheet.alpha_composite(live, (10, 30))
    sheet.alpha_composite(Image.fromarray(f), (10, 110))
    d.text((84, 54), "alive", fill="white")
    d.text((84, 134), "dead", fill="white")
    sheet.alpha_composite(Image.fromarray(f).resize((576, 576), Image.NEAREST), (240, 40))
    sheet.convert("RGB").save(OUT / "sheet.png")
    print(OUT / "sheet.png")


if __name__ == "__main__":
    main()
