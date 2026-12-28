#!/usr/bin/env python3
"""The horse's Parade tack (the third of his skins): east, standing, on Jay's approved horse (local only).

A pennant on a pole at the back of the saddle, our red with a gold edge and a gold diamond, waving; a red plume
between the ears that sways; gold tassels along the saddle cloth's lower edge that swing; gold studs on the breast
strap. The horse under it is his approved pixels: keepcheck's line is printed by the caller.

  python art/sketches/hl23_horse_parade.py     # -> .local/review/hl21/parade/
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "art" / "sketches"))
import hl21_horse_skins as H  # noqa: E402

RED = [(96, 18, 20), (140, 28, 28), (186, 44, 38), (222, 76, 60)]
GOLD = [(140, 100, 36), (204, 160, 60), (250, 216, 110)]
POLE = [(58, 40, 24), (104, 74, 42)]
PX, PTOP, PBASE = 21, 9, 33                 # the pole: its column, its top and where it stands behind the saddle
FLAG_W, FLAG_H = 12, 7


def parade(base, f):
    a = base.copy()
    put = lambda x, y, c: H.put(a, x, y, c)
    for y in range(PTOP + 1, PBASE + 1):                               # the pole
        put(PX, y, POLE[1] if y % 4 else POLE[0])
    put(PX, PTOP, GOLD[2])                                             # its gold tip
    put(PX, PTOP - 1, GOLD[1])
    for j in range(FLAG_W):                                            # the pennant, flying back from the pole
        ph = 2 * math.pi * (j / 8.0 - f / 8.0)
        amp = 0.4 + 1.5 * j / FLAG_W
        dy = round(amp * math.sin(ph))
        lit = math.cos(ph)                                             # the folds: lit where the cloth turns to the light
        h = FLAG_H - (1 if j > FLAG_W - 4 else 0) - (1 if j > FLAG_W - 2 else 0)       # it narrows to its end
        for r in range(h):
            x, y = PX - 1 - j, PTOP + 2 + r + dy + (FLAG_H - h) // 2
            c = RED[1 + (lit > -0.3) + (lit > 0.6)]
            if r in (0, h - 1) or j == FLAG_W - 1:
                c = GOLD[1 + (lit > 0.3)]                              # the gold edge
            elif abs(j - 5) + abs(r - h // 2) <= 1:
                c = GOLD[2]                                            # the gold diamond
            put(x, y, c)
    sway = (0, 0, 1, 1, 0, 0, -1, -1)[f]
    for n, (x, y) in enumerate(((52, 17), (52, 16), (51, 15), (51, 14), (50, 13), (50, 12), (49, 11))):   # the plume between the ears
        sx = x - (sway if n > 2 else 0) - (sway if n > 4 else 0)
        put(sx, y, RED[3 if n % 2 else 2])
        put(sx - 1, y, RED[2] if 0 < n < 6 else RED[1])
        if 0 < n < 6:
            put(sx - 2, y, RED[1])                                     # a full feather, not a stick
    cloth = [(x, y) for y in range(40, 50) for x in range(22, 40)                      # the saddle cloth's lower edge: red with coat below it
             if H.is_red(base[y, x, :3]) and base[y + 1, x, 3] and not H.is_red(base[y + 1, x, :3]) and int(base[y + 1, x, :3].astype(int).sum()) > 60]
    for n, (x, y) in enumerate(sorted(cloth)):
        if n % 2 == 0:
            put(x, y, GOLD[2])                                         # a gold bead, and a tassel swinging under it
            put(x + ((sway if (n // 2) % 2 else -sway) if True else 0), y + 1, GOLD[1])
    studs = [(x, y) for y in range(38, 44) for x in range(40, 56) if H.is_red(base[y, x, :3])]
    for n, (x, y) in enumerate(sorted(studs)):
        if n % 4 == 1:
            put(x, y, GOLD[2])                                         # gold studs on the breast strap
    H.outline(a, base)
    return a


def main():
    base = np.array(Image.open(H.BASE).convert("RGBA"))
    frames = [parade(base, f) for f in range(8)]
    skin = np.zeros((64, 64), bool)
    for fr in frames:
        skin |= (fr != base).any(-1)
    H.save("parade", base, frames, 110, "Left: the approved horse. Right: Parade tack, the pennant waving. Game size, then 3x.", skin)
    op = [fr[..., 3] > 0 for fr in frames]
    ch = [round(100 * ((frames[i] != frames[i - 1]).any(-1)).sum() / max(1, skin.sum())) for i in range(8)]
    box = np.nonzero(skin)
    print("share of the skin's pixels that change into each frame, the loop's own join first:", ch, "; pixels on the picture's edge, worst frame:",
          max(int(o[0].sum() + o[-1].sum() + o[:, 0].sum() + o[:, -1].sum()) for o in op))
    print("keepcheck box:", box[1].min(), box[0].min(), box[1].max() + 1, box[0].max() + 1)


if __name__ == "__main__":
    main()
