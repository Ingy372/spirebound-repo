#!/usr/bin/env python3
"""Silly skin 2: the Barrel (Spire Shop). East, standing, in its live motion.

The joke covers the face: somebody is hiding in a barrel. Two arms out of the sides, two boots under it, and one eye
at a knothole that looks one way, then the other, and blinks. The barrel shuffles from boot to boot.

  python art/shopskins/barrel.py      # -> art/shopskins/out/barrel/
"""
import math

from kit import Fig, write

WOOD = [(52, 28, 14), (80, 46, 22), (112, 70, 32), (146, 96, 46), (180, 126, 66), (208, 158, 94), (230, 190, 130)]
IRON = [(34, 36, 44), (60, 64, 74), (96, 102, 112), (140, 146, 156), (190, 196, 204)]
RUST = [(104, 50, 28), (150, 80, 40)]
BRASS = [(110, 76, 22), (170, 124, 36), (220, 176, 64), (252, 226, 130)]
SKIN = [(150, 96, 58), (196, 140, 92), (228, 180, 128)]
BOOT = [(30, 20, 16), (52, 36, 26), (80, 56, 38), (110, 80, 54)]
LOOK = (1, 1, 1, 0, -1, -1, 0, None)       # where the eye looks; None is the blink
STEP = (0, 0, 1, 1, 0, 0, -1, -1)          # which boot is lifted
ARMS = (0, 0, 1, 1, 0, 0, 1, 1)


def staves(u, v, t):
    """a round barrel: each stave lit toward the left of centre and falling dark toward both edges, a dark gap
    between staves, streaks of grain and a knot or two; two iron hoops with a bright upper edge, a dark lower
    edge, patches of rust and a nail on every stave"""
    k, pos = int((u + 30.4) // 3.2), (u + 30.4) % 3.2
    x = u / 9.6
    i = int(round(4.6 - 3.4 * abs(x + 0.22) ** 1.3 + (t - 0.5) * 1.2))
    for top in (9.5, 25.5):                                        # the iron hoops
        if top <= v <= top + 2.6:
            h = v - top
            j = 3 if h < 0.9 else 2 if h < 1.8 else 0
            j = max(0, j - (1 if abs(x + 0.22) > 0.6 else 0))
            if h >= 0.9 and (int(u * 1.3 + 40) + int(v)) % 5 == 0:
                return RUST[1 if h < 1.8 else 0]                   # rust eating in
            if 0.9 <= h < 1.8 and 1.3 <= pos < 2.3:
                return IRON[4]                                     # a nail head on every stave
            return IRON[j]
        if top + 2.6 < v <= top + 3.4:
            i -= 1                                                 # the hoop's shadow on the wood
    if pos < 0.75:
        return WOOD[max(0, i - 3)]                                 # the gap between two staves
    if pos < 1.4:
        i += 1                                                     # the stave's lit edge
    if int(v * 1.0 + k * 7) % 9 == 0 and 1.4 <= pos < 2.4:
        i -= 1                                                     # grain
    if int(v * 1.0 + k * 4) % 11 == 0 and pos >= 2.2:
        i += 1
    if (k, int(v)) in ((8, 21), (11, 15), (7, 30)):
        return WOOD[0]                                             # a knot
    return WOOD[max(1, min(6, i))]


def frame(i):
    look, st, ar = LOOK[i], STEP[i], ARMS[i]
    bob = 1 if st else 0
    f = Fig()
    for side, lift, far in ((-3.0, st > 0, 1), (2.5, st < 0, 0)):  # boots, toes east, soles flat; the far one a pixel higher
        base = 36.4 - far - (1.0 if lift else 0)
        f.box(side - 2, 31, side + 2, base, BOOT[:3] if far else BOOT[1:], group="boot")
        f.box(side - 2, base - 1.4, side + 4.4, base + 0.4, BOOT[:3] if far else BOOT[1:], group="boot")
        f.box(side - 2.3, base + 0.4, side + 4.7, base + 1.2, [BOOT[0], BOOT[0]], group="sole", flat=True)
        f.dot(side + 0.6, base - 1.8, BRASS[3] if not far else BRASS[1])
    v = 17 + bob + ar                                              # the far arm: out of the far side, reaching east past the barrel
    f.poly([(7, v - 1.5), (12.5, v - 0.5), (12.5, v + 2.5), (7, v + 1.5)], [WOOD[0], WOOD[1], WOOD[2]], group="arm")
    f.ell(13.5, v + 1, 1.8, 1.8, SKIN[:2], group="hand")
    f._add(lambda u, v: 6 + bob <= v <= 32 + bob and abs(u) <= 7.6 + 2.4 * math.sin(math.pi * (v - 6 - bob) / 26),
           (0, 19 + bob, 10, 13), WOOD, "barrel", lambda u, v, t: staves(u, v - bob, t), False)
    f.ell(0, 6.5 + bob, 7.4, 2.6, [IRON[1], IRON[2], IRON[3]], group="lid")                       # the top hoop's rim round the head of the barrel
    f.ell(0, 6.5 + bob, 6.0, 1.8, WOOD[3:], group="lid2", col=lambda u, v, t: WOOD[3] if int(u + 20) % 4 == 0 else WOOD[5 if t > 0.5 else 4])
    v = 24 + bob - ar                                              # the near arm: out of the near side, swinging east
    f.poly([(-3, v - 1.6), (2.5, v - 0.6), (2.5, v + 2.4), (-3, v + 1.6)], [WOOD[2], WOOD[3], WOOD[4]], group="arm2")
    f.ell(3.6, v + 0.9, 2.0, 2.0, SKIN, group="hand2")
    f.box(6.4, 29.4 + bob, 10.6, 31.0 + bob, BRASS, group="tap")      # the spigot, low on the east side under the bottom hoop
    f.box(8.0, 27.6 + bob, 9.2, 29.4 + bob, BRASS[1:], group="tapkey")
    f.box(7.0, 27.0 + bob, 10.2, 28.0 + bob, BRASS[1:], group="tapkey")
    f.box(9.6, 31.0 + bob, 10.6, 32.0 + bob, BRASS[:3], group="tap")
    f.dot(10.1, 32.8 + bob, (150, 40, 50))                           # a drop of wine hanging from it
    hv = 17.5 + bob                                                # the knothole, broken wide, and two eyes in the dark of it
    f.ell(2.2, hv, 5.0, 3.3, [(14, 8, 8), (26, 16, 12)], group="hole", flat=True)
    for q in range(4):                                             # splintered edges
        f.dot(-2.6 + q * 3.2, hv - 3.2 + (q % 2) * 0.6, WOOD[5])
        f.dot(-1.6 + q * 2.8, hv + 3.2 - (q % 2) * 0.6, WOOD[1])
    for ex in (0.4, 4.4):
        if look is None:
            f.dot(ex, hv + 0.2, (120, 78, 52))                     # the blink
            f.dot(ex + 1, hv + 0.2, (120, 78, 52))
        else:
            for du, dv in ((0, -0.5), (1, -0.5), (0, 0.5), (1, 0.5)):
                f.dot(ex + du, hv + dv, (244, 244, 246))
            f.dot(ex + (1 if look > 0 else 0), hv + (0.5 if look == 0 else -0.5), (22, 18, 24))
            f.dot(ex + (1 if look > 0 else 0), hv + 0.5, (22, 18, 24))
    return f.render()


if __name__ == "__main__":
    write("barrel", [frame(i) for i in range(8)], 190, "The Barrel: an eye at the knothole. Grey ground, dark ground; game size, then 3x.")
