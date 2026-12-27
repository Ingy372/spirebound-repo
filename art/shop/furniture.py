#!/usr/bin/env python3
"""Shop furniture, first set (Hearthside), ONE sample piece: the deep armchair (roadmap SH5; night of 2026-12-26).
Drawn pixel by pixel from nothing: every pixel is ours. It is sold for real money, so it is not Tibia's armchair and
not built on it: a wing-backed, button-tufted chair in oxblood leather on a walnut frame with brass studs, and a cream
throw with a teal band over one arm. Seen as the game sees furniture: from above and in front, lit from the upper left.

  python art/shop/furniture.py     -> art/shop/out/furn_hearthside/armchair.png (64 x 64, on its tile's bottom right)
"""
from pathlib import Path

import numpy as np
from PIL import Image

OUT = Path(__file__).resolve().parent / "out" / "furn_hearthside"
OX = [(46, 10, 14), (74, 16, 22), (106, 26, 32), (140, 40, 44), (172, 60, 58), (200, 90, 80), (226, 128, 110)]   # oxblood, dark to light
WD = [(40, 24, 14), (70, 42, 22), (106, 68, 34), (146, 100, 54), (182, 136, 80)]                                   # walnut
BR = [(150, 108, 30), (214, 170, 60), (252, 226, 130)]                                                             # brass
CR = [(150, 136, 106), (190, 176, 142), (222, 210, 178), (244, 236, 212)]                                          # cream wool
TE = [(30, 96, 104), (56, 142, 146)]                                                                               # the teal band
K = (28, 14, 12, 255)
W, H = 34, 42


def main():
    a = np.zeros((H, W, 4), np.uint8)

    def put(x, y, c):
        if 0 <= x < W and 0 <= y < H:
            a[y, x] = tuple(c) + (255,)

    def ox(x, y, i):
        put(x, y, OX[max(0, min(6, i))])

    # the back: a tall panel with a rounded top, lit from the left, button-tufted in a diamond pattern
    for y in range(2, 25):
        for x in range(6, 28):
            r = 5
            cxl, cxr = 6 + r, 27 - r
            if y < 2 + r and ((x < cxl and (x - cxl) ** 2 + (y - 2 - r) ** 2 > r * r + 2) or (x > cxr and (x - cxr) ** 2 + (y - 2 - r) ** 2 > r * r + 2)):
                continue
            i = 2 + (1 if x < 13 else 0) - (1 if x > 21 else 0) + (2 if y < 4 else 0) - (1 if y > 21 else 0)
            u, v = (x - 8) % 6, (y - 5) % 6
            row = (y - 5) // 6
            if row % 2:
                u = (x - 11) % 6
            if (u, v) == (0, 0):
                i = 0                                              # a button
            elif (u, v) == (5, 5) or (u, v) == (1, 1):
                i -= 1                                             # the crease running into it
            elif (u, v) in ((5, 0), (0, 5)):
                i += 1                                             # the swell beside it catches the light
            ox(x, y, i)
    # the wings: the back's sides coming forward, the left one lit, the right one in shadow
    for y in range(7, 26):
        for x in range(3, 6):
            ox(x, y, 5 if x == 3 else 4)
        for x in range(28, 31):
            ox(x, y, 2 if x == 28 else 1)
    for x, y in ((4, 6), (5, 5), (5, 6), (28, 5), (28, 6), (29, 6)):
        ox(x, y, 5 if x < 10 else 2)
    # the seat: its top seen from above, a piped front edge, the front face below it
    for y in range(23, 30):
        for x in range(8, 26):
            ox(x, y, 0 if y == 23 else 5 + (1 if y in (24, 25) and x < 19 else 0) - (1 if x > 21 else 0) - (1 if y == 29 else 0))
    for x in range(8, 26):
        ox(x, 30, 6 if x < 20 else 5)
        for y in range(31, 35):
            ox(x, y, 1 - (1 if y == 34 else 0) + (1 if x < 12 else 0))
    # the arms: rolled, each ending in a round front with a brass stud in its middle
    for side, x0, lit in (("l", 2, 1), ("r", 25, 0)):
        for y in range(18, 35):
            for x in range(x0, x0 + 7):
                d = x - x0
                if y == 18 and d in (0, 6):
                    continue
                i = (5 if y < 20 else 3) + lit - (1 if d > 4 else 0) + (1 if d == 1 and y > 19 else 0) - (1 if y > 31 else 0)
                ox(x, y, i)
        cx, cy = x0 + 3, 29
        for y in range(cy - 3, cy + 4):
            for x in range(cx - 3, cx + 4):
                d2 = (x - cx) ** 2 + (y - cy) ** 2
                if d2 <= 10:
                    ox(x, y, (5 if d2 >= 5 else 3) + lit - (1 if x > cx and y > cy else 0))
        put(cx, cy, BR[2]); put(cx + 1, cy, BR[1]); put(cx, cy + 1, BR[1]); put(cx + 1, cy + 1, BR[0])
    # the walnut rail under the seat with a row of brass studs, and four turned feet
    for x in range(3, 31):
        put(x, 35, WD[3] if x < 14 else WD[2])
        put(x, 36, WD[2] if x < 14 else WD[1])
        if x % 3 == 1:
            put(x, 35, BR[2] if x < 14 else BR[1])
    for x0 in (3, 27):
        for y in range(37, 41):
            for x in range(x0, x0 + 4):
                if y == 40 and x in (x0, x0 + 3):
                    continue
                put(x, y, WD[3] if x == x0 + 1 else WD[2] if x < x0 + 3 else WD[1])
    for x0 in (9, 22):                                             # the back feet, seen between the front ones
        for y in range(37, 39):
            for x in range(x0, x0 + 3):
                put(x, y, WD[1] if x > x0 else WD[2])
    # the throw over the right arm: cream wool in soft folds, a teal band, a fringe
    for y in range(15, 30):
        for x in range(24, 33):
            if (y < 17 and x in (24, 32)) or (y == 15 and x in (25, 31)):
                continue
            fold = (x - 24) % 3
            c = CR[3] if fold == 0 else CR[2] if fold == 1 else CR[1]
            if x > 30:
                c = CR[1] if fold else CR[0]
            if y in (24, 25):
                c = TE[1] if fold < 2 else TE[0]
            put(x, y, c)
    for x in range(24, 33):
        if x % 2 == 0:
            put(x, 30, CR[2]); put(x, 31, CR[1])
    # one dark line round the whole chair
    solid = a[..., 3] > 0
    p = np.pad(solid, 1)
    near = p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
    a[~solid & near] = K
    # a soft shadow on the floor to the right and below, as furniture stands in the game
    full = np.zeros((64, 64, 4), np.uint8)
    full[64 - H:, 64 - W - 1:63] = a
    OUT.mkdir(parents=True, exist_ok=True)
    Image.fromarray(full).save(OUT / "armchair.png")
    z = 6
    sheet = Image.new("RGBA", (64 + 12 + 64 * z, 64 * z), (128, 128, 128, 255))
    im = Image.fromarray(full)
    sheet.alpha_composite(im, (4, 64 * z - 68))
    sheet.alpha_composite(im.resize((64 * z, 64 * z), Image.NEAREST), (76, 0))
    sheet.save(OUT / "armchair_sheet.png")
    print(OUT)


if __name__ == "__main__":
    main()
