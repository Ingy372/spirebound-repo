#!/usr/bin/env python3
"""Silly skin 6: the Bee Costume (Spire Shop). East, standing, in its live motion.

A fat striped bee suit with the wearer's own face looking out (the noble head, stamped), two antennae on springs,
wings far too small that buzz as hard as they can, and a stinger that droops and wobbles.

  python art/shopskins/bee.py      # -> art/shopskins/out/bee_costume/
"""
import sys
from pathlib import Path

from kit import Fig, write

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "heads"))
import face as F  # noqa: E402

YEL = [(184, 122, 14), (230, 170, 24), (252, 208, 44), (255, 232, 104)]
BLK = [(18, 16, 22), (36, 32, 42), (58, 54, 68)]
WING = [(150, 196, 232), (200, 230, 248), (240, 250, 255)]
BOOT = [(18, 16, 22), (36, 32, 42), (58, 54, 68)]
HEAD_AT = (25, 24)
BUZZ = (0, 1, 0, 1, 0, 1, 0, 1)
DROOP = (0, 1, 2, 3, 3, 3, -1, 0)           # it sags, hangs, then springs back up past level once a loop
SPRING = (0, 1, 0, -1, 0, 1, 0, -1)
BOB = (0, 0, 0, 1, 1, 1, 0, 0)


def stripes(u, v, t):
    band = int((v - 14.5) // 3.2) % 2
    ramp = BLK if band else YEL
    return ramp[min(len(ramp) - 1, int(t * len(ramp)))]


def frame(i):
    bz, dr, sp, bob = BUZZ[i], DROOP[i], SPRING[i], BOB[i]
    f = Fig()
    for k in (0, 1):                                                   # the wings: far too small, buzzing
        if bz:
            f.ell(-8.5 - k * 2.5, 14.5 + bob + k * 1.5, 2.2, 4.4, WING, group=f"wing{k}")
        else:
            f.ell(-10.0 - k * 1.5, 16.5 + bob + k * 2.5, 4.6, 2.0, WING, group=f"wing{k}")
    tip = 26.5 + bob + dr * 1.3                                        # the stinger: short, black, pointed, off the lower back above the legs
    f.poly([(-7.5, 24.5 + bob), (-7.5, 28.5 + bob), (-11.5, 27.6 + bob + dr * 0.7), (-14.5, tip + 0.6), (-14.5, tip - 0.4), (-11.5, 25.6 + bob + dr * 0.5)],
           BLK, group="sting")
    for side in (-2.6, 2.6):                                           # legs in black hose, boots
        f.box(side - 1.6, 31, side + 1.6, 35.5, BLK, group="leg")
        f.ell(side + 1.0, 36, 3.0, 1.7, BOOT, group="boot")
    f.ell(0.5, 24 + bob, 9.6, 10.2, YEL, group="body", col=stripes)    # the fat striped body
    f.poly([(7, 19 + bob), (12.5, 21.5 + bob - bz), (12, 23.5 + bob - bz), (7, 22.5 + bob)], BLK, group="arm")   # a little arm
    pal = F.palette()
    ox, oy = HEAD_AT
    for y, row in enumerate(F.HEADS["noble"]["E"]):                    # the noble head, stamped
        for x, c in enumerate(row):
            if c != ".":
                f.px(ox + x, oy + y, pal[c])
    for (bx, lean) in ((4, -1), (9, 1)):                               # antennae on springs
        for n in range(5):
            f.px(ox + bx + (lean * n) // 2 + (sp if n > 2 else 0), oy - n, BLK[1])
        tx, ty = ox + bx + lean * 2 + sp, oy - 5
        for dx, dy in ((0, 0), (1, 0), (0, -1), (1, -1)):
            f.px(tx + dx, ty + dy, YEL[2 + (dx == 0 and dy == -1)])
    return f.render()


if __name__ == "__main__":
    write("bee_costume", [frame(i) for i in range(8)], 90, "The Bee Costume: tiny wings buzzing, a stinger that droops. Grey, dark; game size, 3x.")
