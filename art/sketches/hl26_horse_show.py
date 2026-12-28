#!/usr/bin/env python3
"""Parade horse skin as a show horse (Jay, 2026-12-28: "it should look like a show horse. it should be better
decorated. and idk what the thing on top of its head is but remove it please").

The plume between the ears is gone. The dress, all laid on Jay's approved dun horse (local only: it is built on
Tibia's frames), whose own shading shows through the cloth:
  - a long show cloth in royal blue over the back and flank, embroidered with a gold lattice, a gold border and a
    gold fringe that swings;
  - the mane braided: a row of gold-tied plaits along the crest, each with a red ribbon end, and three red rosettes;
  - a wide red breast collar with gold studs, a gold medallion on the chest and three tassels that swing;
  - a gold-studded bridle with a rosette at the cheek;
  - the tail tied with a red bow and bound with two gold bands;
  - the pennant behind the saddle, still flying (hl23's own).

  python art/sketches/hl26_horse_show.py     # -> .local/review/hl21/parade/
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hl21_horse_skins as H  # noqa: E402
import hl23_horse_parade as P  # noqa: E402

BLUE = [(18, 28, 78), (28, 46, 120), (40, 68, 164), (62, 98, 204), (96, 136, 232)]
GOLD = [(140, 100, 36), (204, 160, 60), (250, 216, 110)]
RED = P.RED
CLOTH = [(17, 35), (40, 34), (44, 39), (44, 47), (40, 52), (22, 52), (16, 47)]
SADDLE = (22, 33, 31, 41)
SWAY = (0, 0, 1, 1, 0, 0, -1, -1)


def inside(poly, x, y):
    n, c = len(poly), False
    for i in range(n):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            c = not c
    return c


def lum(p):
    return (int(p[0]) * 3 + int(p[1]) * 6 + int(p[2])) / 10.0


def show(base, f):
    a = base.copy()
    put = lambda x, y, c: H.put(a, x, y, c)
    sway = SWAY[f]
    body = (base[..., 3] > 0) & (base[..., :3].astype(int).sum(-1) > 60)          # the horse, not its black line
    blueish = lambda p: int(p[2]) > int(p[0]) + 6 and int(p[2]) > int(p[1])       # the mane's and tail's blue-black
    # the pennant and its pole, as before, without the plume
    for y in range(P.PTOP + 1, P.PBASE + 1):
        put(P.PX, y, P.POLE[1] if y % 4 else P.POLE[0])
    put(P.PX, P.PTOP, GOLD[2])
    put(P.PX, P.PTOP - 1, GOLD[1])
    for j in range(P.FLAG_W):
        ph = 2 * math.pi * (j / 8.0 - f / 8.0)
        dy = round((0.4 + 1.5 * j / P.FLAG_W) * math.sin(ph))
        lit = math.cos(ph)
        h = P.FLAG_H - (1 if j > P.FLAG_W - 4 else 0) - (1 if j > P.FLAG_W - 2 else 0)
        for r in range(h):
            x, y = P.PX - 1 - j, P.PTOP + 2 + r + dy + (P.FLAG_H - h) // 2
            c = BLUE[1 + (lit > -0.3) + (lit > 0.6)]
            if r in (0, h - 1) or j == P.FLAG_W - 1:
                c = GOLD[1 + (lit > 0.3)]
            elif abs(j - 5) + abs(r - h // 2) <= 1:
                c = GOLD[2]
            put(x, y, c)
    # the show cloth: royal blue, the horse's own light and dark kept in it
    cloth = np.zeros((64, 64), bool)
    for y in range(30, 56):
        for x in range(12, 48):
            if body[y, x] and inside(CLOTH, x + .5, y + .5) and not (SADDLE[0] <= x <= SADDLE[2] and SADDLE[1] <= y <= SADDLE[3] and not H.is_red(base[y, x])):
                cloth[y, x] = True
    ls = sorted(lum(base[y, x]) for y, x in zip(*np.nonzero(cloth)) if not H.is_red(base[y, x]))
    cut = [ls[int(len(ls) * q)] for q in (0.12, 0.4, 0.72, 0.93)]
    for y, x in zip(*np.nonzero(cloth)):
        l = lum(base[y, x]) if not H.is_red(base[y, x]) else ls[len(ls) // 2] + (lum(base[y, x]) - 60) * 0.5
        i = sum(l > c for c in cut)
        edge = not (cloth[y - 1, x] and cloth[y + 1, x] and cloth[y, x - 1] and cloth[y, x + 1])
        if edge:
            a[y, x, :3] = GOLD[2 if i >= 3 else 1]                                # the gold border
        elif not (cloth[y - 2, x] and cloth[y + 2, x] and cloth[y, x - 2] and cloth[y, x + 2]):
            a[y, x, :3] = BLUE[max(0, i - 1)]                                     # a dark line inside it
        elif (x + y) % 6 == 0 or (x - y) % 6 == 0:
            a[y, x, :3] = GOLD[1 if i >= 2 else 0]                                # the embroidered lattice
        elif (x + y) % 6 == 3 and (x - y) % 6 == 3:
            a[y, x, :3] = RED[3]                                                  # a red stitch in each diamond
        else:
            a[y, x, :3] = BLUE[i]
    low = [(x, y) for y, x in zip(*np.nonzero(cloth)) if not cloth[y + 1, x] and body[y + 1, x]]
    for n, (x, y) in enumerate(sorted(low)):                                      # the fringe, swinging
        put(x, y + 1, GOLD[2] if n % 2 == 0 else GOLD[1])
        if n % 2 == 0 and body[y + 2, x + (sway if (n // 2) % 2 else -sway)]:
            put(x + (sway if (n // 2) % 2 else -sway), y + 2, GOLD[1])
    # the breast collar: the red strap made wide, studded, with a medallion and tassels
    strap = sorted({(x, y) for y in range(36, 44) for x in range(40, 57) if body[y, x] and H.is_red(base[y, x, :3])})
    top = {}
    for x, y in strap:
        top.setdefault(x, y)
    for x, y in top.items():
        for dy, c in ((-1, RED[1]), (0, RED[3]), (1, RED[2]), (2, RED[1])):
            if body[y + dy, x]:
                put(x, y + dy, c)
        if x % 3 == 0:
            put(x, y, GOLD[2])
            if body[y + 1, x]:
                put(x, y + 1, GOLD[1])
    if top:
        mx = max(top) - 2
        my = top[mx] + 1
        for dx, dy, c in ((0, 0, GOLD[2]), (-1, 0, GOLD[1]), (1, 0, GOLD[1]), (0, -1, GOLD[2]), (0, 1, GOLD[1]), (-1, 1, GOLD[0]), (1, 1, GOLD[0]), (-1, -1, GOLD[1]), (1, -1, GOLD[1])):
            if body[my + dy, mx + dx]:
                put(mx + dx, my + dy, c)                                          # the medallion
        put(mx, my, RED[3])
        for k, dx in enumerate((-1, 0, 1)):                                       # three tassels under it
            for r in (2, 3, 4):
                sx = mx + dx * 2 + (sway if r > 2 else 0)
                if 0 <= my + r < 64 and body[my + r, sx]:
                    put(sx, my + r, GOLD[2] if r == 2 else RED[2 + (k == 1)])
    # the mane, braided: gold ties along the crest with red ribbon ends, and three rosettes
    crest = {}
    for y in range(14, 30):
        for x in range(33, 55):
            if body[y, x] and blueish(base[y, x]):
                crest.setdefault(x, y)
    for n, x in enumerate(sorted(crest)):
        y = crest[x]
        if n % 4 == 1:
            put(x, y, GOLD[2])
            if body[y + 1, x] and blueish(base[y + 1, x]):
                put(x, y + 1, RED[3])                        # the ribbon end hanging down the plait
    xs = sorted(crest)
    for x in (xs[len(xs) // 6], xs[len(xs) // 2], xs[5 * len(xs) // 6]) if xs else ():
        y = crest[x] + 3
        for dx, dy, c in ((0, 0, GOLD[2]), (-1, 0, RED[3]), (1, 0, RED[2]), (0, -1, RED[3]), (0, 1, RED[1])):
            if body[y + dy, x + dx]:
                put(x + dx, y + dy, c)                                            # a rosette
    # the bridle: gold studs, and a rosette at the cheek
    bridle = sorted({(x, y) for y in range(20, 38) for x in range(45, 63) if body[y, x] and H.is_red(base[y, x, :3])})
    for n, (x, y) in enumerate(bridle):
        if n % 3 == 0:
            put(x, y, GOLD[2])
    # the tail: a red bow at the dock and two gold bands
    tail = [(x, y) for y in range(44, 63) for x in range(8, 24) if body[y, x] and blueish(base[y, x])]
    if tail:
        ty = min(y for _x, y in tail)
        tx = sorted(x for x, y in tail if y == ty)[len([1 for x, y in tail if y == ty]) // 2]
        for dx, dy, c in ((0, 0, GOLD[2]), (-1, -1, RED[3]), (-2, -1, RED[2]), (-1, 0, RED[2]), (1, -1, RED[3]), (2, -1, RED[2]), (1, 0, RED[2]), (-1, 1, RED[1]), (1, 1, RED[1])):
            put(tx + dx, ty + 1 + dy, c)
        for row in (ty + 5, ty + 10):
            for x, y in tail:
                if y == row:
                    put(x, y, GOLD[2 if x % 2 else 1])
    H.outline(a, base)
    return a


def main():
    base = np.array(Image.open(H.BASE).convert("RGBA"))
    frames = [show(base, f) for f in range(8)]
    skin = np.zeros((64, 64), bool)
    for fr in frames:
        skin |= (fr != base).any(-1)
    H.save("parade", base, frames, 110, "Left: the approved horse. Right: the show horse, pennant flying. Game size, then 3x.", skin)
    op = [fr[..., 3] > 0 for fr in frames]
    box = np.nonzero(skin)
    print("share of the skin's pixels that change into each frame:", [round(100 * ((frames[i] != frames[i - 1]).any(-1)).sum() / max(1, skin.sum())) for i in range(8)],
          "; pixels on the picture's edge, worst frame:", max(int(o[0].sum() + o[-1].sum() + o[:, 0].sum() + o[:, -1].sum()) for o in op))
    print("keepcheck box:", box[1].min(), box[0].min(), box[1].max() + 1, box[0].max() + 1)
    head = (base[9:20, 46:56] != frames[0][9:20, 46:56]).any(-1) & ~(base[9:20, 46:56, 3] > 0)
    print("pixels added above the head (the plume's place):", int(head.sum()))


if __name__ == "__main__":
    main()
