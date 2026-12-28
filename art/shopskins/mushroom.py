#!/usr/bin/env python3
"""Silly skin 7: the Mushroom (Spire Shop). East, standing, in its live motion.

The joke covers the face: a toadstool on two legs. A wide red cap with white spots, a pale stalk with two small eyes
under the brim, little boots. It bounces: the stalk squashes, the cap dips and springs, and at the top of the bounce
the cap puffs a small cloud of spores that rises and thins.

  python art/shopskins/mushroom.py      # -> art/shopskins/out/mushroom/
"""
from kit import Fig, to_xy, write

CAP = [(112, 18, 22), (166, 30, 30), (210, 52, 44), (238, 96, 76), (252, 150, 128)]
SPOT = [(214, 208, 200), (244, 240, 232), (255, 255, 252)]
STALK = [(168, 150, 122), (208, 192, 160), (236, 224, 196), (250, 244, 226)]
GILL = [(120, 96, 76), (160, 134, 108)]
BOOT = [(52, 34, 22), (84, 56, 34), (120, 84, 50)]
SQUASH = (0, 1, 2, 1, 0, -1, -1, 0)         # the stalk: down, down, up through rest, a little stretch
PUFF = (0, 0, 0, 0, 1, 2, 3, 4)             # the spores: none, then rising and thinning
SPOTS = ((-6.5, 9.5, 2.3), (0.5, 6.2, 2.6), (7.0, 9.0, 2.0), (-1.5, 12.5, 1.5), (10.5, 13.0, 1.4), (-10.5, 13.5, 1.3))
CLOUD = (((0, 0), (1, 0), (0, -1), (1, -1), (3, 0), (-2, 0), (2, -2), (-1, -2), (4, 1), (-3, 1)),
         ((0, -2), (1, -2), (0, -3), (3, -3), (-2, -3), (5, -1), (-4, -1), (2, -5), (-1, -5), (4, -4)),
         ((0, -5), (1, -5), (4, -6), (-3, -6), (6, -3), (-5, -3), (2, -8)),
         ((1, -8), (-3, -9), (5, -8), (7, -5)))


def frame(i):
    s, pf = SQUASH[i], PUFF[i]
    f = Fig()
    for side in (-3.0, 3.0):                                           # legs and boots
        f.box(side - 1.7, 30, side + 1.7, 35.5, STALK[:3], group="leg")
        f.ell(side + 1.0, 36, 3.1, 1.7, BOOT, group="boot")
    f.ell(0.5, 25 + s * 0.5, 6.0 + s * 0.5, 8.0 - s * 0.5, STALK, group="stalk")          # the stalk
    f.ell(0.5, 16.5 + s, 9.5, 2.6, GILL, group="gill", flat=True)                          # the gills under the cap
    f.ell(0.5, 12.0 + s, 13.5 + (s > 0) * 0.6, 8.2 - (s > 0) * 0.6, CAP, group="cap")      # the cap
    for u, v, r in SPOTS:
        f.ell(u, v + s, r, r * 0.85, SPOT, group="cap")
    for du in (2.0, 5.5):                                              # two small eyes under the brim
        f.dot(du, 23.4 + s * 0.5, (24, 18, 22))
        f.dot(du, 24.6 + s * 0.5, (24, 18, 22))
        f.dot(du + 1.2, 23.4 + s * 0.5, (24, 18, 22))
        f.dot(du + 1.2, 24.6 + s * 0.5, (24, 18, 22))
        f.dot(du, 23.2 + s * 0.5, (250, 250, 250))
    r = f.render()
    if pf:                                                             # the spores, off the top of the cap
        x0, y0 = to_xy(0.5, 3.0)
        tone = ((250, 244, 214), (236, 226, 190), (206, 196, 164), (170, 162, 138))[pf - 1]
        for dx, dy in CLOUD[pf - 1]:
            x, y = int(x0 + dx), int(y0 + dy)
            if 0 <= x < 64 and 0 <= y < 64 and not r[y, x, 3]:
                r[y, x] = (*tone, 255)
    return r


if __name__ == "__main__":
    write("mushroom", [frame(i) for i in range(8)], 120, "The Mushroom: it bounces and puffs spores. Grey, dark; game size, 3x.")
