#!/usr/bin/env python3
"""Silly skin 5: the Bedsheet Ghost (Spire Shop). East, standing, in its live motion.

The joke covers the face: plainly somebody under a bedsheet. Two eye holes cut by hand, one much bigger than the
other, brown boots showing under the hem, and both arms held up under the sheet going "ooo": the arms rise and fall
turn about, the hem ripples, and he sways.

  python art/shopskins/ghost.py      # -> art/shopskins/out/bedsheet_ghost/
"""
import math

from kit import Fig, write

SHEET = [(104, 112, 146), (142, 150, 178), (180, 187, 210), (212, 217, 232), (236, 239, 246), (255, 255, 255)]
PATCH = [(92, 120, 170), (128, 158, 204), (170, 196, 230)]
PINKP = [(176, 92, 120), (222, 134, 158), (244, 178, 194)]
THREAD = (70, 74, 104)
BOOT = [(52, 34, 22), (84, 56, 34), (120, 84, 50)]
HOLE = [(16, 14, 22), (30, 26, 38)]
ARM = (0, 1, 2, 3, 2, 1, 0, -1)             # the near arm's rise; the far one runs half a wave behind
HEM = (0, 1, 2, 3, 0, 1, 2, 3)
SWAY = (0, 0, 1, 1, 0, 0, -1, -1)


def folds(u, v, t):
    """the sheet: lit from the upper left, with folds that fall from the head and fan out toward the hem (a dark
    line with a lit ridge beside it), a shadow where it drops off the head, and a darker turn-under at the hem"""
    i = min(4, 1 + int(t * 4.6))
    if v > 13:
        for k in (-7.5, -4.5, -1.5, 1.5, 4.5, 7.5):
            x = k + k * 0.05 * (v - 13)
            if abs(u - x) < 0.55:
                i -= 2                                                    # the fold's shadow
            elif 0.55 <= u - x < 1.5:
                i -= 1                                                    # the shaded side of the fold
            elif 0.55 <= x - u < 1.6:
                i += 1                                                    # the ridge beside it, toward the light
    if 14.2 < v < 16.4 and abs(u - 0.8) < 6.5:
        i -= 1                                                            # the shadow under the head
    if v > 29.5:
        i -= 1                                                            # the hem turning under
    return SHEET[max(0, min(5, i))]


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
    f.ell(6.0 + sw, 8.2, 2.9, 3.5, [SHEET[3], SHEET[3]], group="hem1", flat=True)                     # the cut edges of the holes, turned back
    f.ell(1.4 + sw, 9.6, 1.8, 1.9, [SHEET[3], SHEET[3]], group="hem2", flat=True)
    f.ell(6.0 + sw, 8.2, 2.3, 2.9, HOLE, group="hole", flat=True)                  # one eye hole far too big, on the side he faces
    f.ell(1.4 + sw, 9.6, 1.2, 1.3, HOLE, group="hole2", flat=True)                 # and one too small
    f.dot(6.6 + sw, 8.6, (236, 236, 244))                                          # an eye, looking east out of the big one
    f.dot(6.6 + sw, 9.6, (60, 44, 34))
    f.dot(1.4 + sw, 9.8, (236, 236, 244))                                          # a glint of the other eye, deep in the small hole
    f.box(-5.5, 20, -1, 24.5, PATCH, group="patch", col=lambda u, v, t: PATCH[(int(u) + int(v)) % 2 + (1 if t > 0.5 else 0)])   # a checked patch
    for q in range(5):                                                             # its stitches
        f.dot(-5.9 + q * 1.2, 19.4, THREAD)
        f.dot(-5.9 + q * 1.2, 25.0, THREAD)
        f.dot(-6.2, 20.2 + q * 1.1, THREAD)
        f.dot(-0.4, 20.2 + q * 1.1, THREAD)
    f.ell(5.6, 25.5, 1.9, 1.7, PINKP, group="patch2")                              # a small pink patch, sewn on with a cross
    f.dot(5.0, 25.0, THREAD)
    f.dot(6.2, 26.0, THREAD)
    for q in range(6):                                                             # a mended tear, stitched across
        f.dot(-2 + q * 0.9, 12.8 + q * 0.5, THREAD if q % 2 == 0 else SHEET[1])
    for k in range(6):                                                             # the frayed hem: loose threads at every scallop
        x = 10.5 - k * 3.8 - 1.9
        low = 33.2 if (k + hem) % 2 else 31.4
        f.dot(x - 0.9, low + 0.4, SHEET[2])
        if k % 2 == 0:
            f.dot(x + 0.7, low + 0.9, SHEET[1])
    return f.render()


if __name__ == "__main__":
    write("bedsheet_ghost", [frame(i) for i in range(8)], 150, "The Bedsheet Ghost: somebody under a sheet, going ooo. Grey, dark; game size, 3x.")
