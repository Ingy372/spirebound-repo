#!/usr/bin/env python3
"""Silly skin 3: the Walking Chest (Spire Shop). East, standing, in its live motion.

The joke covers the face: a treasure chest on two short legs, panting like a happy dog. Its lid flaps open and shut
and a long pink tongue lolls out of the front and swings. Our own chest: green lacquer with brass bands and a round
brass lock, two round eyes on the lid; no teeth, nothing of Tibia's mimic.

  python art/shopskins/chest.py      # -> art/shopskins/out/walking_chest/
"""
from kit import Fig, write

GREEN = [(18, 62, 52), (28, 92, 76), (40, 124, 100), (62, 156, 126), (96, 186, 154)]
BRASS = [(120, 84, 24), (176, 132, 40), (224, 184, 72), (250, 226, 130)]
PINK = [(168, 52, 76), (214, 84, 104), (240, 124, 140), (252, 168, 176)]
BOOT = [(40, 28, 22), (66, 46, 34), (96, 68, 48)]
LID = (0, 1, 3, 4, 3, 1, 0, 0)             # how far the lid is open
TONGUE = (0, 1, 2, 1, 0, -1, -2, -1)       # the tongue's swing
STEP = (0, 0, 1, 1, 0, 0, -1, -1)


def banded(ramp):
    def col(u, v, t):
        if abs(u + 6.5) < 1.1 or abs(u - 6.5) < 1.1:               # the brass bands
            return BRASS[min(3, int(t * 4))]
        return ramp[min(len(ramp) - 1, int(t * len(ramp)))]
    return col


def frame(i):
    lid, tg, st = LID[i], TONGUE[i], STEP[i]
    f = Fig()
    for side, lift in ((-5, st > 0), (5, st < 0)):                 # two short legs
        f.box(side - 1.8, 30, side + 1.8, 36 - (1.5 if lift else 0), BOOT, group="boot")
        f.ell(side + 1.3, 36 - (1.5 if lift else 0), 3.0, 1.6, BOOT, group="boot")
    f.box(-11, 19, 11, 31, GREEN, group="box", col=banded(GREEN))  # the box
    f.box(-11, 19, 11, 20.2, BRASS, group="rim")
    if lid:                                                        # the dark inside, and the tongue's root
        f.box(-10, 19 - lid, 10, 19, [(22, 12, 16), (40, 18, 24)], group="mouth", flat=True)
    top = 19 - lid
    f.poly([(-11, top), (-11, top - 5), (-8, top - 8.5), (8, top - 8.5), (11, top - 5), (11, top)], GREEN, group="lid", col=banded(GREEN))
    f.box(-11, top - 1.2, 11, top, BRASS, group="lidrim")
    f.ell(0, 21.5, 2.2, 2.2, BRASS, group="lock")                  # the round lock
    f.dot(-0.5, 21.5, (40, 26, 10))
    for du in (3.5, 8.0):                                          # two round eyes on the lid, looking east
        f.ell(du, top - 5.2, 2.0, 2.0, [(214, 214, 222), (246, 246, 248), (255, 255, 255)], group="eye")
        f.dot(du + 0.6, top - 5.4, (22, 18, 24))
        f.dot(du + 0.6, top - 4.4, (22, 18, 24))
    if lid:                                                        # the tongue, out over the front and swinging
        f.poly([(3, 18.2), (8, 18.2), (9.5 + tg, 24), (8.5 + tg * 1.5, 28.5), (5 + tg * 1.5, 29.5), (3 + tg, 25)], PINK, group="tongue")
    else:
        f.poly([(4, 19), (7.5, 19), (8 + tg * 0.5, 22.5), (4.5 + tg * 0.5, 22.5)], PINK, group="tongue")   # just the tip, lid shut
    return f.render()


if __name__ == "__main__":
    write("walking_chest", [frame(i) for i in range(8)], 130, "The Walking Chest: the lid flaps, the tongue lolls. Grey ground, dark ground; game size, then 3x.")
