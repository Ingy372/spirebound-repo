#!/usr/bin/env python3
"""Silly skin 4: the Kitchen Knight (Spire Shop). East, standing, in its live motion.

A knight armed from the kitchen: a copper cooking pot for a helm (its handle sticking out behind), a black iron
frying pan with a fried egg in it for a shield, a wooden ladle for a sword, an apron for a tabard and a checked
cloth for a cape. He bangs the pan with the ladle: the blow jolts his whole body, the pan shakes, and the pot
rattles on his head. He wears the noble head (art/heads/face.py), stamped, not drawn: the pot sits
on the hair and leaves the whole face.

  python art/shopskins/kitchen_knight.py      # -> art/shopskins/out/kitchen_knight/
"""
import sys
from pathlib import Path

from kit import Fig, write

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "heads"))
import face as F  # noqa: E402

COPPER = [(104, 42, 20), (156, 70, 30), (202, 104, 46), (236, 146, 76), (255, 204, 140)]
IRON = [(18, 18, 22), (34, 34, 40), (54, 54, 62), (80, 80, 90)]
APRON = [(150, 150, 162), (196, 196, 206), (230, 230, 236), (250, 250, 250)]
TUNIC = [(74, 44, 30), (108, 66, 42), (142, 92, 58), (170, 118, 78)]
BOOT = [(40, 28, 22), (66, 46, 34), (96, 68, 48)]
WOODH = [(110, 70, 34), (160, 110, 58), (204, 156, 94), (232, 196, 136)]
SKIN = [(150, 96, 58), (196, 140, 92), (228, 180, 128)]
CHECK = [(150, 30, 30), (198, 52, 46), (236, 232, 224), (250, 248, 244)]
HEAD_AT = (25, 24)                          # where the head's 16x16 square sits
TIP = ((9.5, 4.5), (9.5, 4.5), (11.5, 9), (12.5, 16.5), (12, 13), (11, 9.5), (10, 6), (9.5, 4.5))   # the ladle's bowl: up, down on the pan, back
SHAKE = (0, 0, 0, 2, -1, 1, 0, 0)          # the pan, struck
JOLT = ((0, 0), (0, 0), (0, 0), (1, 1), (-1, 0), (0, 0), (0, 0), (0, 0))   # the blow goes through his whole body
POT = ((0, 0), (0, 0), (0, 0), (0, 0), (1, 2), (-1, 1), (0, 1), (0, 0))  # the pot rattles on his head: (sideways, up)


def cape(u, v, t):
    red = (int((u + 40) // 2) + int((v + 40) // 2)) % 2 == 0
    return CHECK[(0 if t < 0.5 else 1) if red else (2 if t < 0.5 else 3)]


def frame(i):
    tip, sh, (jx, jy), (px, py) = TIP[i], SHAKE[i], JOLT[i], POT[i]
    f = Fig()
    f.o = (f.o[0] + jx, f.o[1] + jy, f.o[2], f.o[3])
    fl = (0, 0, 0, 2, 3, 2, 1, 0)[i]                               # the cape flies out behind when the blow lands
    f.poly([(-5, 16), (0, 16.5), (-3, 27), (-6 - fl * 0.5, 33.5), (-14.5 - fl, 31 - fl * 0.6), (-10, 22)], CHECK, group="cape", col=cape)   # a checked cloth for a cape
    for side in (-2.6, 2.6):                                       # legs and boots
        f.box(side - 2.2, 29, side + 2.2, 35.5, TUNIC, group="leg")
        f.ell(side + 1.0, 36, 3.3, 1.8, BOOT, group="boot")
    f.ell(0.5, 22.5, 7.2, 8.8, TUNIC, group="tunic")
    f.ell(1.4, 23.5, 4.8, 7.4, APRON, group="apron")               # the apron, his tabard
    f.box(-3.0, 17.2, 5.6, 18.2, [APRON[0], APRON[1]], group="apron")
    f.ell(12.0 + sh, 22.5, 6.8, 6.8, IRON[:3], group="pan")        # the black iron pan, held out as a shield
    f.ell(12.0 + sh, 22.5, 5.4, 5.4, IRON[1:], group="pan2")
    f.ell(11.6 + sh, 22.8, 4.1, 3.6, [(206, 206, 198), (244, 244, 236), (255, 255, 250)], group="egg")   # a fried egg in it
    f.ell(12.6 + sh, 22.2, 1.9, 1.9, [(236, 150, 20), (255, 196, 40), (255, 226, 96)], group="yolk")
    f.box(11.0 + sh, 28.5, 13.0 + sh, 34, IRON[:3], group="panhandle")
    hand = (7.0, 18.5)
    du, dv = tip[0] - hand[0], tip[1] - hand[1]
    n = max(1e-6, (du * du + dv * dv) ** 0.5)
    pu, pv = -dv / n * 0.8, du / n * 0.8                           # the wooden ladle: a handle from the hand to the bowl
    f.poly([(hand[0] + pu, hand[1] + pv), (tip[0] + pu, tip[1] + pv), (tip[0] - pu, tip[1] - pv), (hand[0] - pu, hand[1] - pv)], WOODH[:3], group="ladle")
    f.ell(tip[0], tip[1], 2.7, 2.7, WOODH[1:], group="bowl")
    f.ell(hand[0], hand[1], 1.8, 1.8, SKIN, group="hand")
    if i == 3:                                                     # the clang: three white pixels where the ladle lands
        for du, dv in ((2.6, -2.6), (3.8, -0.4), (0.4, -3.6)):
            f.dot(tip[0] + du, tip[1] + dv, (255, 255, 240))
    pal = F.palette()
    ox, oy = HEAD_AT[0] + jx, HEAD_AT[1] + jy
    for y, row in enumerate(F.HEADS["noble"]["E"]):                # the noble head, stamped
        for x, c in enumerate(row):
            if c != ".":
                f.px(ox + x, oy + y, pal[c])
    for r in range(-4, 5):                                         # the copper pot: on the hair, the whole face left
        cols = range(3, 11) if r == -4 else range(0, 14) if r == 4 else range(1, 13)
        for c in cols:
            tone = 4 if r == -4 else 3 if c < 4 else 2 if c < 8 else 1 if c < 11 else 0
            if r == 4:
                tone = max(0, tone - 1)                            # the rolled rim
            if c in (3, 4) and r in (-2, -1, 0):
                tone = 4                                           # the warm shine down its side
            f.px(ox + c + px, oy + r - py, COPPER[tone])
    for c in range(-5, 1):                                         # its handle, out behind
        f.px(ox + c + px, oy - 1 - py, COPPER[3])
        f.px(ox + c + px, oy - py, COPPER[0])
    return f.render()


if __name__ == "__main__":
    write("kitchen_knight", [frame(i) for i in range(8)], 120, "The Kitchen Knight: he bangs the pan. Grey ground, dark ground; game size, then 3x.")
