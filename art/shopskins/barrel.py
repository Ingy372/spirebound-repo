#!/usr/bin/env python3
"""Silly skin 2: the Barrel (Spire Shop). East, standing, in its live motion.

The joke covers the face: somebody is hiding in a barrel. Two arms out of the sides, two boots under it, and one eye
at a knothole that looks one way, then the other, and blinks. The barrel shuffles from boot to boot.

  python art/shopskins/barrel.py      # -> art/shopskins/out/barrel/
"""
import math

from kit import Fig, write

WOOD = [(78, 46, 22), (112, 70, 32), (148, 98, 48), (182, 128, 68), (210, 160, 96)]
IRON = [(44, 46, 54), (72, 76, 86), (108, 114, 124), (146, 152, 160)]
SKIN = [(150, 96, 58), (196, 140, 92), (228, 180, 128)]
BOOT = [(40, 28, 22), (66, 46, 34), (96, 68, 48)]
LOOK = (1, 1, 1, 0, -1, -1, 0, None)       # where the eye looks; None is the blink
STEP = (0, 0, 1, 1, 0, 0, -1, -1)          # which boot is lifted
ARMS = (0, 0, 1, 1, 0, 0, 1, 1)


def staves(u, v, t):
    if 9.5 <= v <= 12 or 25.5 <= v <= 28:                          # the iron hoops
        return IRON[min(3, int(t * 4))]
    c = WOOD[min(4, int(t * 5))]
    if (u + 30.4) % 3.2 < 0.75:                                    # the gaps between staves
        c = WOOD[max(0, min(4, int(t * 5)) - 2)]
    return c


def frame(i):
    look, st, ar = LOOK[i], STEP[i], ARMS[i]
    bob = 1 if st else 0
    f = Fig()
    for side, lift in ((-3.5, st > 0), (3.5, st < 0)):             # boots
        f.box(side - 2, 31, side + 2, 36.5 - (1.5 if lift else 0), BOOT, group="boot")
        f.ell(side + 1.2, 36.5 - (1.5 if lift else 0), 3.2, 1.7, BOOT, group="boot")
    for side in (-1, 1):                                           # arms, out of the sides
        v = 18 + bob - (ar if side > 0 else -ar + 1)
        f.poly([(side * 8, v - 1.6), (side * 12.5, v + 1 - 1.6), (side * 12.5, v + 1 + 1.6), (side * 8, v + 1.6)], [WOOD[1], WOOD[2], WOOD[3]], group="arm")
        f.ell(side * 13.5, v + 1, 1.9, 1.9, SKIN, group="hand")
    f._add(lambda u, v: 6 + bob <= v <= 32 + bob and abs(u) <= 7.6 + 2.4 * math.sin(math.pi * (v - 6 - bob) / 26),
           (0, 19 + bob, 10, 13), WOOD, "barrel", lambda u, v, t: staves(u, v - bob, t), False)
    f.ell(0, 6.5 + bob, 7.4, 2.6, [WOOD[2], WOOD[3], WOOD[4]], group="lid")
    f.ell(0, 6.5 + bob, 5.6, 1.7, [WOOD[3], WOOD[4], WOOD[4]], group="lid2")
    hv = 18.5 + bob                                                # the knothole and the eye in it
    f.ell(3.2, hv, 3.9, 3.3, [(20, 12, 10), (30, 18, 14)], group="hole", flat=True)
    if look is None:
        for du in (-1.6, -0.6, 0.4, 1.4):
            f.dot(3.2 + du, hv + 0.4, (120, 78, 52))               # the eyelid, shut
    else:
        f.ell(3.2 + look * 0.6, hv, 2.5, 1.9, [(206, 206, 214), (244, 244, 246), (255, 255, 255)], group="eye")
        for du, dv in ((0, -0.5), (1, -0.5), (0, 0.6), (1, 0.6)):
            f.dot(3.0 + look * 1.5 + du, hv + dv, (22, 18, 24))
    return f.render()


if __name__ == "__main__":
    write("barrel", [frame(i) for i in range(8)], 190, "The Barrel: an eye at the knothole. Grey ground, dark ground; game size, then 3x.")
