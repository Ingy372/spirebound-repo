#!/usr/bin/env python3
"""Silly skin 5: the Bedsheet Ghost (Spire Shop). East, standing, in its live motion.

The joke covers the face: plainly somebody under a bedsheet. Two eye holes cut by hand, one much bigger than the
other, brown boots showing under the hem, and both arms held up under the sheet going "ooo": the arms rise and fall
turn about, the hem ripples, and he sways.

  python art/shopskins/ghost.py      # -> art/shopskins/out/bedsheet_ghost/
"""
import math

from kit import Fig, write

SHEET = [(150, 156, 178), (190, 196, 214), (222, 226, 238), (244, 246, 250), (255, 255, 255)]
BOOT = [(52, 34, 22), (84, 56, 34), (120, 84, 50)]
HOLE = [(16, 14, 22), (30, 26, 38)]
ARM = (0, 1, 2, 3, 2, 1, 0, -1)             # the near arm's rise; the far one runs half a wave behind
HEM = (0, 1, 2, 3, 0, 1, 2, 3)
SWAY = (0, 0, 1, 1, 0, 0, -1, -1)


def folds(u, v, t):
    i = min(4, 1 + int(t * 4))
    if v > 15 and (u * 1.0 + 0.25 * v + 40) % 4.6 < 0.9:               # the folds hanging down the sheet
        i -= 1
    return SHEET[max(0, i)]


def frame(i):
    arm, hem, sw = ARM[i], HEM[i], SWAY[i] * 0.5
    far = ARM[(i + 4) % 8]
    f = Fig()
    for side, far in ((-3.0, 1), (2.0, 0)):                            # the boots under the hem: toes east, soles flat, the far one a pixel higher
        base = 36.6 - far
        f.box(side - 2.0, 31, side + 2.0, base, BOOT[:2] if far else BOOT, group="boot")
        f.box(side - 2.0, base - 1.4, side + 4.4, base + 1.2, BOOT[:2] if far else BOOT, group="boot")
    f.ell(-9.5 + sw, 15.5 - far, 3.6, 4.2, SHEET, group="sheet", col=folds)        # the far arm, up under the sheet
    pts = [(-7.5 + sw, 9), (8.5 + sw, 9), (10.5, 30)]
    for k in range(6):                                                 # the hem, scalloped and rippling
        x = 10.5 - k * 3.8
        pts.append((x - 1.9, 33.2 if (k + hem) % 2 else 31.4))
        pts.append((x - 3.8, 30.6 if (k + hem) % 2 else 32.2))
    pts.append((-9.5, 22))
    f.poly(pts, SHEET, group="sheet", col=folds)
    f.ell(0.8 + sw, 8.5, 7.8, 7.6, SHEET, group="sheet", col=folds)                # the head under it
    f.ell(11.0 + sw, 15.0 - arm, 4.0, 4.4, SHEET, group="sheet", col=folds)        # the near arm, up under the sheet
    f.ell(6.0 + sw, 8.2, 2.3, 2.9, HOLE, group="hole", flat=True)                  # one eye hole far too big, on the side he faces
    f.ell(1.4 + sw, 9.6, 1.2, 1.3, HOLE, group="hole2", flat=True)                 # and one too small
    f.dot(6.6 + sw, 8.6, (236, 236, 244))                                          # an eye, looking east out of the big one
    f.dot(6.6 + sw, 9.6, (60, 44, 34))
    return f.render()


if __name__ == "__main__":
    write("bedsheet_ghost", [frame(i) for i in range(8)], 150, "The Bedsheet Ghost: somebody under a sheet, going ooo. Grey, dark; game size, 3x.")
