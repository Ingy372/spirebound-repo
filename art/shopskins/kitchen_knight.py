#!/usr/bin/env python3
"""Silly skin 4: the Kitchen Knight (Spire Shop). East, standing, in its live motion.

A knight armed from the kitchen: a cooking pot for a helm (its handle sticking out behind), a frying pan for a
shield, a ladle for a sword, an apron for a tabard. He bangs the pan with the ladle: the ladle comes down, the pan
shakes, and the pot hops on his head. He wears the noble head (art/heads/face.py), stamped, not drawn: the pot sits
on the hair and leaves the whole face.

  python art/shopskins/kitchen_knight.py      # -> art/shopskins/out/kitchen_knight/
"""
import sys
from pathlib import Path

from kit import Fig, write

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "heads"))
import face as F  # noqa: E402

IRON = [(40, 42, 50), (68, 72, 82), (104, 110, 120), (146, 152, 160), (190, 194, 200)]
APRON = [(150, 150, 162), (196, 196, 206), (230, 230, 236), (250, 250, 250)]
TUNIC = [(74, 44, 30), (108, 66, 42), (142, 92, 58), (170, 118, 78)]
BOOT = [(40, 28, 22), (66, 46, 34), (96, 68, 48)]
WOODH = [(96, 62, 30), (140, 96, 50), (178, 130, 76)]
SKIN = [(150, 96, 58), (196, 140, 92), (228, 180, 128)]
HEAD_AT = (25, 24)                          # where the head's 16x16 square sits
TIP = ((10.5, 6.5), (10.5, 6.5), (12, 10.5), (12.5, 15.5), (12, 13), (11.5, 10), (10.5, 7.5), (10.5, 6.5))   # the ladle's bowl
SHAKE = (0, 0, 0, 1, -1, 0, 0, 0)          # the pan, struck
HOP = (0, 0, 0, 0, 1, 1, 0, 0)             # the pot hops a beat after


def frame(i):
    tip, sh, hop = TIP[i], SHAKE[i], HOP[i]
    f = Fig()
    for side in (-2.6, 2.6):                                       # legs and boots
        f.box(side - 2.2, 29, side + 2.2, 35.5, TUNIC, group="leg")
        f.ell(side + 1.0, 36, 3.3, 1.8, BOOT, group="boot")
    f.ell(0, 22.5, 7.6, 8.8, TUNIC, group="tunic")
    f.ell(0.9, 23.5, 5.2, 7.6, APRON, group="apron")               # the apron, his tabard
    f.box(-3.6, 17.2, 5.4, 18.2, [APRON[0], APRON[1]], group="apron")
    f.ell(11.5 + sh, 22.5, 5.4, 5.4, IRON[:3], group="pan")        # the frying pan, held out as a shield
    f.ell(11.5 + sh, 22.5, 3.8, 3.8, IRON[1:4], group="pan2")
    f.box(10.6 + sh, 27, 12.4 + sh, 32.5, WOODH, group="panhandle")
    hand = (7.0, 18.5)
    du, dv = tip[0] - hand[0], tip[1] - hand[1]
    n = max(1e-6, (du * du + dv * dv) ** 0.5)
    pu, pv = -dv / n * 0.75, du / n * 0.75                         # the ladle: a handle from the hand to the bowl
    f.poly([(hand[0] + pu, hand[1] + pv), (tip[0] + pu, tip[1] + pv), (tip[0] - pu, tip[1] - pv), (hand[0] - pu, hand[1] - pv)], WOODH, group="ladle")
    f.ell(tip[0], tip[1], 2.4, 2.4, IRON[1:], group="bowl")
    f.ell(hand[0], hand[1], 1.8, 1.8, SKIN, group="hand")
    pal = F.palette()
    ox, oy = HEAD_AT
    for y, row in enumerate(F.HEADS["noble"]["E"]):                # the noble head, stamped
        for x, c in enumerate(row):
            if c != ".":
                f.px(ox + x, oy + y, pal[c])
    for r in range(-3, 5):                                         # the pot: on the hair, the whole face left
        cols = range(3, 11) if r == -3 else range(0, 14) if r == 4 else range(1, 13)
        for c in cols:
            tone = 4 if r == -3 else 3 if c < 4 else 2 if c < 8 else 1 if c < 11 else 0
            if r == 4:
                tone = max(0, tone - 1)
            f.px(ox + c, oy + r - hop, IRON[tone])
    for c in range(-5, 1):                                         # its handle, out behind
        f.px(ox + c, oy - hop, IRON[2])
        f.px(ox + c, oy + 1 - hop, IRON[0])
    return f.render()


if __name__ == "__main__":
    write("kitchen_knight", [frame(i) for i in range(8)], 120, "The Kitchen Knight: he bangs the pan. Grey ground, dark ground; game size, then 3x.")
