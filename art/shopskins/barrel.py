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
    for side, lift, far in ((-3.0, st > 0, 1), (2.5, st < 0, 0)):  # boots, toes east, soles flat; the far one a pixel higher
        base = 36.4 - far - (1.0 if lift else 0)
        f.box(side - 2, 31, side + 2, base, BOOT[:2] if far else BOOT, group="boot")
        f.box(side - 2, base - 1.4, side + 4.4, base + 1.2, BOOT[:2] if far else BOOT, group="boot")
    v = 17 + bob + ar                                              # the far arm: out of the far side, reaching east past the barrel
    f.poly([(7, v - 1.5), (12.5, v - 0.5), (12.5, v + 2.5), (7, v + 1.5)], [WOOD[0], WOOD[1], WOOD[2]], group="arm")
    f.ell(13.5, v + 1, 1.8, 1.8, SKIN[:2], group="hand")
    f._add(lambda u, v: 6 + bob <= v <= 32 + bob and abs(u) <= 7.6 + 2.4 * math.sin(math.pi * (v - 6 - bob) / 26),
           (0, 19 + bob, 10, 13), WOOD, "barrel", lambda u, v, t: staves(u, v - bob, t), False)
    f.ell(0, 6.5 + bob, 7.4, 2.6, [WOOD[2], WOOD[3], WOOD[4]], group="lid")
    f.ell(0, 6.5 + bob, 5.6, 1.7, [WOOD[3], WOOD[4], WOOD[4]], group="lid2")
    v = 24 + bob - ar                                              # the near arm: out of the near side, swinging east
    f.poly([(-3, v - 1.6), (2.5, v - 0.6), (2.5, v + 2.4), (-3, v + 1.6)], [WOOD[2], WOOD[3], WOOD[4]], group="arm2")
    f.ell(3.6, v + 0.9, 2.0, 2.0, SKIN, group="hand2")
    hv = 16.5 + bob                                                # the knothole, on the east side of the staves, and the eye in it
    f.ell(4.2, hv, 3.6, 3.1, [(20, 12, 10), (30, 18, 14)], group="hole", flat=True)
    if look is None:
        for du in (-1.6, -0.6, 0.4, 1.4):
            f.dot(4.2 + du, hv + 0.4, (120, 78, 52))               # the eyelid, shut
    else:
        f.ell(4.2 + look * 0.5, hv, 2.4, 1.9, [(206, 206, 214), (244, 244, 246), (255, 255, 255)], group="eye")
        for du, dv in ((0, -0.5), (1, -0.5), (0, 0.6), (1, 0.6)):
            f.dot(4.4 + look * 1.2 + du, hv + dv, (22, 18, 24))
    return f.render()


if __name__ == "__main__":
    write("barrel", [frame(i) for i in range(8)], 190, "The Barrel: an eye at the knothole. Grey ground, dark ground; game size, then 3x.")
