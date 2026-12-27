#!/usr/bin/env python3
"""Shop furniture, first set (Hearthside), ONE sample piece: the deep armchair (roadmap SH5). Every pixel is ours.

  python art/shop/furniture.py     -> art/shop/out/furn_hearthside/armchair.png (32 x 32, one tile) and armchair_sheet.png

Second drawing (the lead, 2026-12-26 night: "well painted, wrong view. It is seen straight from the front; Tibia's
furniture is seen from above and set on the diagonal (the seat shows as a surface, the back is short)"). Measured
beside three of Tibia's chairs facing the same way (magnificent, ferocious, rustic: 23 to 30 px wide, 31 px tall, 414 to
688 px, the seat a surface about 14 x 12, the back a band about 10 px, legs out to the lower right), for angle and size
only. Ours is built as boxes seen from above with height running up and to the left, as the game draws everything:
a wing-backed chair in oxblood leather on walnut legs, five clear buttons on the back, brass studs on the arm fronts,
a cream throw with a teal band over the right arm. Lit from the upper left: tops lightest, fronts mid, right sides dark.
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent / "out" / "furn_hearthside"
OX = [(46, 10, 14), (74, 16, 22), (106, 26, 32), (140, 40, 44), (172, 60, 58), (200, 90, 80), (226, 128, 110)]   # oxblood, dark to light
WD = [(40, 24, 14), (70, 42, 22), (106, 68, 34), (146, 100, 54)]                                                   # walnut
BR = [(150, 108, 30), (214, 170, 60), (252, 226, 130)]                                                             # brass
CR = [(150, 136, 106), (190, 176, 142), (222, 210, 178), (244, 236, 212)]                                          # cream wool
TE = [(30, 96, 104), (56, 142, 146)]                                                                               # the teal band
K = (28, 14, 12, 255)
S = 0.68                                                           # how far a pixel of height moves a point up and left
X0, Y0 = 15, 16


def pr(x, y, h):
    return (X0 + x - S * h, Y0 + y - S * h)


def main():
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    def box(x0, y0, x1, y1, h0, h1, top, front, side):
        d.polygon([pr(x1, y0, h0), pr(x1, y1, h0), pr(x1, y1, h1), pr(x1, y0, h1)], fill=side + (255,))       # the east face
        d.polygon([pr(x0, y1, h0), pr(x1, y1, h0), pr(x1, y1, h1), pr(x0, y1, h1)], fill=front + (255,))      # the south face
        d.polygon([pr(x0, y0, h1), pr(x1, y0, h1), pr(x1, y1, h1), pr(x0, y1, h1)], fill=top + (255,))        # the top

    for x, y in ((0, 1), (12, 1), (0, 11), (12, 11)):                                       # four walnut legs
        box(x, y, x + 2, y + 2, 0, 5, WD[3], WD[2], WD[0])
    box(0, 2, 14, 3, 5, 21, OX[6], OX[3], OX[1])                                            # the back
    box(0, 3, 14, 13, 5, 8, OX[6], OX[2], OX[1])                                            # the seat
    box(0, 3, 3, 13, 8, 11, OX[5], OX[4], OX[2])                                            # the left arm
    box(11, 3, 14, 13, 8, 11, OX[4], OX[3], OX[1])                                          # the right arm
    a = np.array(im)
    for q in (pr(0, 2, 21), pr(14, 2.6, 21), pr(0, 13, 11), pr(0, 3, 11)):                 # corners taken off: stuffed leather, not planks
        x, y = int(round(q[0])), int(round(q[1]))
        if 0 <= x < 32 and 0 <= y < 32:
            a[y, x] = (0, 0, 0, 0)

    def put(p, c):
        x, y = int(round(p[0])), int(round(p[1]))
        if 0 <= x < 32 and 0 <= y < 32 and a[y, x, 3]:
            a[y, x] = tuple(c) + (255,)

    for x in range(0, 15):                                                                  # the back's lit top edge and the fold under it
        put(pr(x, 3, 21), OX[6])
        put(pr(x, 3, 9), OX[1])
        for h in (19, 20):
            put(pr(x, 3, h), OX[4])                                                          # the roll at the top of the back                                                              # the crease where back meets seat
    for (x, h) in ((3.5, 18), (7, 18), (10.5, 18), (5.2, 14), (8.8, 14)):               # five buttons, each with a lit swell above it
        put(pr(x, 3, h), OX[0])
        put(pr(x, 3, h + 1.5), OX[5])
    for x in range(4, 11):                                                                  # the seat: a lit front half and a piped front edge
        put(pr(x, 4, 8), OX[3])                                                              # the back's shadow on the seat
        put(pr(x, 5, 8), OX[4])
        put(pr(x, 6, 8), OX[5])
    for x in range(3, 12):
        put(pr(x, 13, 7), OX[4])
    for x0 in (1.5, 12.5):                                                                  # a brass stud on each arm front
        put(pr(x0, 13, 10), BR[2]); put(pr(x0 + 1, 13, 10), BR[1])
        put(pr(x0, 13, 9), BR[0])
    for y in range(4, 12):                                                                  # the throw over the right arm: top, then down its side
        for x in (11, 12, 13, 14):
            c = TE[1] if y in (7, 8) else CR[3] if (x + y) % 3 else CR[2]
            put(pr(x, y, 11), c)
        for h in (10, 9, 8, 7, 6):
            c = TE[0] if y in (7, 8) else CR[1] if (y + h) % 2 else CR[2]
            put(pr(14.4, y, h), c)
    solid = a[..., 3] > 0                                                                   # one dark line round the whole chair
    p = np.pad(solid, 1)
    near = p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
    a[~solid & near] = K
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.png"):
        old.unlink()
    chair = Image.fromarray(a)
    chair.save(OUT / "armchair.png")
    z = 8
    man = Image.open(Path(__file__).resolve().parents[1] / "output" / "vanguard" / "frames" / "S_0.png").convert("RGBA")
    sheet = Image.new("RGBA", (110 + 32 * z + 8, 32 * z), (128, 128, 128, 255))
    sheet.alpha_composite(chair, (70, 32 * z - 40))                                         # game size, beside a player
    if man:
        sheet.alpha_composite(man, (2, 32 * z - 72))
    sheet.alpha_composite(chair.resize((32 * z, 32 * z), Image.NEAREST), (110, 0))
    sheet.save(OUT / "armchair_sheet.png")
    m = a[..., 3] > 0
    print(OUT, "| size", chair.getbbox(), "px", int(m.sum()), "tones", len({tuple(q) for q in a[m]}))


if __name__ == "__main__":
    main()
