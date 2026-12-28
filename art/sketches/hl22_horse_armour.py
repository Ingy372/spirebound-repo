#!/usr/bin/env python3
"""The horse's war armour, second drawing (lead, 2026-12-28: "the neck is a grey checkerboard laid over the horse and
the rump plate is only a rim. Draw real plates").

On Tibia's horse in our dun (Jay's approved pixels, local only): east, standing. Four plates, each drawn as a plate:
  crinet     five curved lames down the back of the neck, following its bend, each with a light upper edge and a
             dark lower one
  chanfron   a face plate from brow to nose, the eye clear
  peytral    a breastplate rounded over the chest
  crupper    a rump plate over the top of the haunch, ending in a scalloped edge
Dark steel, a thin gold edge, red lining showing under the lower edges. One quiet glint in 16 seconds.
The horse outside the plates is his approved pixels: keepcheck's line is printed by the caller.

  python art/sketches/hl22_horse_armour.py     # -> .local/review/hl21/war_armour/
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "art" / "sketches"))
import hl21_horse_skins as H  # noqa: E402

STEEL = [(34, 36, 44), (52, 55, 66), (74, 78, 92), (102, 108, 124), (138, 146, 162), (184, 192, 206)]
GOLD = [(150, 110, 40), (214, 172, 70)]
RED = [(110, 20, 22), (164, 34, 32)]
SEAM = (16, 16, 22)
POLY = {
    "crinet": [(33, 27), (36, 22), (41, 19), (46, 18), (48, 20), (48, 25), (45, 29), (41, 32), (36, 33), (33, 31)],
    "chanfron": [(50, 21), (54, 20), (58, 23), (61, 27), (62, 31), (60, 31), (57, 27), (54, 25), (51, 25)],
    # the breastplate wraps: from the base of the neck, round the front of the chest, to the top of the foreleg
    "peytral": [(40, 34), (48, 33), (53, 35), (56, 40), (56, 45), (53, 49), (46, 50), (43, 46), (46, 43), (46, 40), (44, 39), (40, 39)],
    "crupper": [(10, 38), (14, 32), (21, 31), (22, 36), (22, 49), (10, 49)],
}
AXIS = ((33.0, 31.0), (48.0, 20.0))          # the neck's line, withers to poll
LAMES = 5


def masks(base):
    out = {}
    op = base[..., 3] > 0
    pd = np.pad(op, 1)
    rim = op & ~(pd[:-2, 1:-1] & pd[2:, 1:-1] & pd[1:-1, :-2] & pd[1:-1, 2:])          # the horse's own outline stays
    for name, poly in POLY.items():
        im = Image.new("L", (64, 64), 0)
        ImageDraw.Draw(im).polygon(poly, fill=255)
        m = (np.array(im) > 0) & op & ~rim
        for y, x in zip(*np.nonzero(m)):
            c = base[y, x, :3]
            s = int(c[0]) + int(c[1]) + int(c[2])
            if s > 560 and name == "chanfron":                         # his eye's light pixel
                m[y, x] = False
            if H.is_red(c) and name in ("crupper", "crinet"):          # the saddle cloth and the reins lie over the plates
                m[y, x] = False
            if name == "crupper" and y >= 47 - (1 if x % 4 in (0, 3) else 0):          # the scalloped lower edge
                m[y, x] = False
        out[name] = m
    return out


def ring(m):
    pd = np.pad(m, 1)
    return m & ~(pd[:-2, 1:-1] & pd[2:, 1:-1] & pd[1:-1, :-2] & pd[1:-1, 2:])


def armour(base, glint=None):
    a = base.copy()
    ms = masks(base)
    every = np.zeros((64, 64), bool)
    (ax, ay), (bx, by) = AXIS
    ln = math.hypot(bx - ax, by - ay)
    ux, uy = (bx - ax) / ln, (by - ay) / ln
    tone = lambda t: STEEL[max(0, min(5, int(round(t))))]
    for name, m in ms.items():
        every |= m
        edge = ring(m)
        ys, xs = np.nonzero(m)
        top, bot, lef, rig = ys.min(), ys.max(), xs.min(), xs.max()
        for y, x in zip(ys, xs):
            if name == "crinet":
                s = ((x - ax) * ux + (y - ay) * uy) / ln * LAMES          # which lame, and how far up it
                q = s - math.floor(s)
                bend = -(x - ax) * uy + (y - ay) * ux                    # across the neck: the crest is lit, the throat side dark
                t = 2.6 - bend * 0.22
                if q > 0.72:
                    t = 5 if bend < 1 else 4 if bend < 5 else 3                             # the lame's light upper edge
                elif q < 0.22:
                    t = 0                                                # its dark lower edge, under the next lame
                c = tone(t)
            elif name == "chanfron":
                t = 4.2 - (y - top) * 0.25 + (1.0 if not m[y - 1, x] else 0)   # lit along the brow and the bridge of the nose
                c = tone(t)
            elif name == "peytral":
                ang = math.degrees(math.atan2(y - 42.5, x - 44.5))       # round the chest, from the neck's base (about -120) to the foreleg (about 80)
                s3 = (ang + 125) / 205 * 3                               # three plates, each lapping over the next one down
                q = s3 - math.floor(s3)
                out = math.hypot(x - 44.5, y - 42.5)                     # the front of the chest is lit, the side toward the belly dark
                t = 2.8 - s3 * 0.45 + (out - 8) * 0.22
                if q < 0.16:
                    t = 5 if out > 8.5 else 4                            # each plate's light upper edge
                elif q > 0.84:
                    t = 0                                                # its dark lower edge, over the next plate
                c = tone(t)
            else:
                t = 3.8 - (y - top) * 0.24 - max(0, lef + 2 - x) * 0.6   # lit across the top of the haunch
                if x == 17:
                    t += 1                                               # the ridge down the middle
                c = tone(t)
            if edge[y, x] and name != "crinet":
                c = GOLD[1] if (x + y) % 3 else GOLD[0]                  # the thin gold edge
            if name == "crinet" and edge[y, x] and (not m[y + 1, x] or not m[y, x + 1]):
                c = GOLD[1] if (x + y) % 3 else GOLD[0]                  # gold along the crinet's lower edge only
            a[y, x, :3] = c
        for y, x in zip(ys, xs):                                         # the red lining, showing under the lower edge
            if name in ("peytral", "crupper", "chanfron") and y + 1 < 64 and not m[y + 1, x] and base[y + 1, x, 3] \
                    and int(base[y + 1, x, :3].astype(int).sum()) >= 60 and not every[y + 1, x]:
                a[y + 1, x, :3] = RED[1] if x % 2 else RED[0]
                every[y + 1, x] = True
    for x, y in ((46, 35), (53, 41), (50, 47)):                          # a gold rivet on each plate
        if ms["peytral"][y, x]:
            a[y, x, :3] = GOLD[1]
    if glint is not None:                                                # one quiet glint across the breastplate
        m = ms["peytral"] & ~ring(ms["peytral"])
        for y, x in zip(*np.nonzero(m)):
            if x + y == 86 + glint * 3:
                c = tuple(int(v) for v in a[y, x, :3])
                if c in STEEL:
                    a[y, x, :3] = STEEL[min(5, STEEL.index(c) + 1)]
    return a, every


def main():
    base = np.array(Image.open(H.BASE).convert("RGBA"))
    still, every = armour(base)
    frames = [still] + [armour(base, g)[0] for g in range(4)]
    H.save("war_armour", base, frames, [16000, 110, 110, 110, 110],
           "Left: the approved horse. Right: war armour (one glint in 16 s). Game size, then 3x.", every)
    ms = masks(base)
    print("the plates, in pixels:", {k: int(m.sum()) for k, m in ms.items()}, "; the eye's light pixel kept:",
          bool((still[..., :3].astype(int).sum(-1) > 560).sum() >= (base[..., :3].astype(int).sum(-1) > 560).sum() - 0))
    box = np.nonzero(every)
    print("keepcheck box:", box[1].min(), box[0].min(), box[1].max() + 1, box[0].max() + 1)


if __name__ == "__main__":
    main()
