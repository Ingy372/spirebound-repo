#!/usr/bin/env python3
"""Silly skin 3: the Walking Chest (Spire Shop). East, standing, in its live motion.

The joke covers the face: a treasure chest on two short legs, panting like a happy dog. Its lid flaps open and shut
and a long pink tongue lolls out of the front and swings. Our own chest: green lacquer with brass bands and a round
brass lock, two round eyes on the lid; no teeth, nothing of Tibia's mimic. It faces east:
its mouth is the chest's east end.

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
    """Facing east: we see the chest's near long side and the top of its lid; its mouth is the east end, where the lid
    lifts, the lock hangs and the tongue lolls out. It stands upright on two flat soles."""
    lid, tg, st = LID[i], TONGUE[i], STEP[i]
    f = Fig()
    for side, lift, far in ((-4.5, st > 0, 1), (3.5, st < 0, 0)):   # two short legs, toes east; the far one a pixel higher
        base = 36.4 - far - (1.0 if lift else 0)
        f.box(side - 1.8, 30, side + 1.8, base, BOOT[:2] if far else BOOT, group="boot")
        f.box(side - 1.8, base - 1.4, side + 4.2, base + 1.2, BOOT[:2] if far else BOOT, group="boot")
    f.box(-11, 19, 10, 31, GREEN, group="box", col=banded(GREEN))   # the box: its near side
    f.box(-11, 19, 10, 20.2, BRASS, group="rim")
    top = 19.0
    rise = lambda u: lid * max(0.0, (u + 11) / 21.0)                # the lid is hinged at the west end and lifts at the east
    if lid:                                                         # the dark inside, a wedge opening east
        f.poly([(-9, 19), (10, 19), (10, 19 - rise(10))], [(22, 12, 16), (40, 18, 24)], group="mouth", flat=True)
    f.poly([(-11, top), (-11, top - 5), (-8, top - 8.5), (7, top - 8.5 - rise(7)), (10, top - 5 - rise(10)), (10, top - rise(10))],
           GREEN, group="lid", col=banded(GREEN))
    f.poly([(-11, top - 1.2), (10, top - 1.2 - rise(10)), (10, top - rise(10)), (-11, top)], BRASS, group="lidrim")
    f.ell(10.2, 22.5, 1.6, 2.2, BRASS, group="lock")                # the lock, hanging on the east end
    for du, dv, r in ((7.5, -6.6, 1.7), (4.0, -5.0, 2.1)):          # two round eyes on the lid, the far one behind and higher, looking east
        ev = top + dv - rise(du)
        f.ell(du, ev, r, r, [(214, 214, 222), (246, 246, 248), (255, 255, 255)], group="eye")
        f.dot(du + 0.7, ev - 0.4, (22, 18, 24))
        f.dot(du + 0.7, ev + 0.6, (22, 18, 24))
    if lid:                                                         # the tongue, out of the east end and swinging
        f.poly([(8.5, 18.6 - rise(10) * 0.5), (11, 18.2 - rise(10) * 0.3), (14.5 + tg * 0.5, 22), (14.5 + tg, 27), (12 + tg, 28.5), (10.8 + tg * 0.5, 24), (9.5, 20)],
               PINK, group="tongue")
    else:
        f.poly([(10, 19.2), (13, 19.6), (13 + tg * 0.3, 22.5), (10.6, 22)], PINK, group="tongue")   # just the tip, lid shut
    return f.render()


if __name__ == "__main__":
    write("walking_chest", [frame(i) for i in range(8)], 130, "The Walking Chest: the lid flaps, the tongue lolls. Grey ground, dark ground; game size, then 3x.")
