#!/usr/bin/env python3
"""Silly skin 3: the Walking Chest (Spire Shop). East, standing, in its live motion. Drawn new on 2026-12-28
(Jay: "it needs more detail. i dont think anyone will pay for it looking like that. look at tibias treasure chests
and then draw something silly based off that").

What was learned from looking at Tibia's treasure chests (study only, no pixel taken): a low box under a vaulted lid,
planks running its length with a seam between each, metal straps over the planks with rivets, a metal lip where lid
meets box, corner irons, a lock plate, and gold showing when it stands open. Ours: green lacquered planks, brass
straps and lip, a keyhole plate, and the silly part: two frog eyes standing off the lid under a heavy brow, a row of
teeth on each rim, a heap of gold and two gems in its mouth, a long grooved tongue lolling out of the east end, and
two short legs in cuffed, buckled boots. It pants: the lid flaps, the tongue swings, the eyes look about and blink.

  python art/shopskins/chest.py      # -> art/shopskins/out/walking_chest/
"""
from kit import Fig, write

GREEN = [(12, 44, 40), (20, 66, 58), (30, 92, 78), (44, 120, 100), (66, 150, 124), (104, 184, 154)]
BRASS = [(96, 64, 18), (150, 108, 30), (200, 156, 52), (238, 204, 96), (255, 240, 170)]
GOLD = [(150, 100, 20), (214, 160, 40), (250, 210, 80), (255, 244, 170)]
PINK = [(150, 40, 66), (200, 70, 94), (232, 108, 126), (250, 156, 166)]
BOOT = [(34, 22, 16), (58, 38, 26), (86, 58, 38), (118, 84, 56)]
IVORY = [(190, 180, 150), (236, 230, 206), (255, 252, 240)]
LID = (0, 2, 5, 7, 5, 2, 0, 0)             # how far the lid is open
TONGUE = (0, 1, 2, 1, 0, -1, -2, -1)       # the tongue's swing
STEP = (0, 0, 1, 1, 0, 0, -1, -1)
LOOK = (1, 1, 1, 1, 0, 0, 1, None)         # where the eyes look; None is the blink
TOP, RIM, FLOOR = 6.5, 17.0, 29.0          # the lid's crown, where lid meets box, the box's underside
BANDS = (-10.5, 4.5)                        # the two brass straps round the chest


def strap(u):
    return any(abs(u - b) < 1.3 for b in BANDS)


def wood(h_of):
    """lacquered planks running the chest's length: a dark seam between planks, a short lighter streak of grain on
    each, brass straps over them with a rivet on every plank. h_of gives the height up the piece (0 at its top)."""
    def col(u, v, t):
        h = h_of(u, v)
        plank = int(h // 4)
        if strap(u):
            b = min(BANDS, key=lambda q: abs(u - q))
            i = 3 if u - b < -0.4 else 2 if u - b < 0.5 else 1               # a rounded strap: light edge, dark edge
            if h % 4 >= 1.5 and h % 4 < 2.5 and abs(u - b) < 0.6:
                return BRASS[4]                                               # the rivet's light
            if h % 4 >= 2.5 and h % 4 < 3.4 and abs(u - b) < 0.6:
                return BRASS[0]                                               # and its shadow
            return BRASS[max(0, i - (1 if t < 0.3 else 0))]
        i = 1 + min(3, int(t * 4.2))
        if h % 4 < 0.9:
            return GREEN[max(0, i - 2)]                                       # the seam between two planks
        if h % 4 < 1.8:
            i += 1                                                            # the plank's lit upper edge
        if int(u * 1.0 + plank * 5) % 7 == 0 and 1.8 <= h % 4 < 2.8:
            i += 1                                                            # a streak of grain
        if int(u + plank * 3) % 11 == 0 and h % 4 >= 2.8:
            i -= 1                                                            # and a darker one
        return GREEN[max(0, min(5, i))]
    return col


def boot(f, side, base, far):
    ramp = BOOT[:3] if far else BOOT[1:]
    f.box(side - 1.9, FLOOR - 1, side + 1.9, base, ramp, group="boot")                    # the shaft
    f.box(side - 1.9, base - 2.2, side + 4.6, base + 0.4, ramp, group="boot")             # the foot, toe east
    f.box(side - 2.3, base + 0.4, side + 4.9, base + 1.3, [BOOT[0], BOOT[0]], group="sole", flat=True)
    f.box(side - 2.4, FLOOR + 0.2, side + 2.4, FLOOR + 1.6, [ramp[-1], BOOT[3]], group="cuff", flat=True)   # a folded cuff
    f.dot(side + 0.6, base - 2.6, BRASS[4] if not far else BRASS[2])                      # a brass buckle on the strap
    f.dot(side + 1.6, base - 2.6, BRASS[2] if not far else BRASS[1])
    f.dot(side - 0.6, base - 2.6, BOOT[0])


def frame(i):
    """Facing east, upright: the near long side of the chest and its vaulted lid; the mouth is the east end, where
    the lid lifts on its hinge, teeth line both rims, gold and gems lie heaped inside and the tongue lolls out."""
    lid, tg, st, look = LID[i], TONGUE[i], STEP[i], LOOK[i]
    f = Fig()
    rise = lambda u: lid * max(0.0, (u + 15) / 25.0)                 # hinged at the west end, lifting at the east
    for side, lift, far in ((-8.0, st > 0, 1), (2.5, st < 0, 0)):    # two short legs in buckled boots, the far one a pixel higher
        boot(f, side, 35.4 - far - (1.0 if lift else 0), far)
    if lid:                                                          # the dark inside, a wedge opening east
        f.poly([(-12, RIM), (10, RIM), (10, RIM - rise(10)), (-12, RIM - rise(-12))], [(16, 8, 12), (34, 14, 20)], group="mouth", flat=True)
    if lid >= 2:                                                     # the hoard: a heap of gold with two gems on it
        f.ell(1.5, RIM + 0.3, 7.5, 0.6 + lid * 0.5, GOLD, group="hoard",
              col=lambda u, v, t: GOLD[3] if (int(u * 2) + int(v * 3)) % 5 == 0 and t > 0.4 else GOLD[min(2, int(t * 3))])
    f.box(-15, RIM, 10, FLOOR, GREEN, group="box", col=wood(lambda u, v: v - RIM + 1))
    f.box(-15, RIM, 10, RIM + 1.3, BRASS, group="rim", col=lambda u, v, t: BRASS[4] if int(u) % 6 == 0 else BRASS[3])   # the box's brass lip
    f.box(-15, FLOOR - 1.2, 10, FLOOR, BRASS, group="foot", col=lambda u, v, t: BRASS[1] if int(u) % 6 else BRASS[2])    # and its brass skirt
    for cu in (-14.2, 9.2):                                          # corner irons
        f.poly([(cu - 0.8, RIM + 1.3), (cu + 0.8, RIM + 1.3), (cu + 0.8, FLOOR - 1.2), (cu - 0.8, FLOOR - 1.2)], BRASS[1:4], group="corner")
    f.ell(-3.2, 23.2, 2.6, 3.0, BRASS, group="plate", col=lambda u, v, t: BRASS[4] if t > 0.8 else BRASS[3] if t > 0.45 else BRASS[2])   # the lock plate
    for du, dv in ((0, -0.6), (0, 0.4), (0, 1.4), (-0.9, -0.6)):
        f.dot(-3.0 + du, 23.2 + dv, (20, 12, 8))                                          # its keyhole
    lidpts = [(-15, RIM), (-15, RIM - 5.5), (-13.4, TOP + 1.6), (-10.5, TOP), (6, TOP - rise(6)), (8.8, TOP + 1.6 - rise(8.8)),
              (10, RIM - 5.5 - rise(10)), (10, RIM - rise(10))]
    f.poly(lidpts, GREEN, group="lid", col=wood(lambda u, v: v + rise(u) - TOP + 0.6))
    f.poly([(-15, RIM - 1.3), (10, RIM - 1.3 - rise(10)), (10, RIM - rise(10)), (-15, RIM)], BRASS, group="lidrim",
           col=lambda u, v, t: BRASS[4] if int(u) % 6 == 3 else BRASS[3])
    f.poly([(-10.5, TOP), (6, TOP - rise(6)), (6, TOP + 1.2 - rise(6)), (-10.5, TOP + 1.2)], GREEN[3:], group="crown")   # the light along the lid's crown
    for k, u in enumerate((0.5, 3.6, 6.7, 9.4)):                     # teeth: the upper row hangs from the lid, the lower stands on the box
        e = RIM - rise(u)
        if lid >= 2:
            f.poly([(u - 1.1, e), (u + 1.1, e), (u, e + 2.6)], IVORY, group=f"fang{k}")
            f.poly([(u - 2.2, RIM), (u - 0.2, RIM), (u - 1.2, RIM - 1.9)], IVORY, group=f"tooth{k}")
        else:
            f.dot(u, RIM - 0.6 - rise(u), IVORY[2])                  # shut: the tips show along the lip
            f.dot(u - 1.2, RIM + 0.5, IVORY[1])
    if lid >= 2:                                                     # the gems on the heap
        for gu, gc in ((-2.0, [(150, 16, 30), (230, 50, 60), (255, 170, 170)]), (5.6, [(20, 100, 150), (60, 190, 230), (200, 244, 255)])):
            gv = RIM - 0.4 - lid * 0.3
            f.dot(gu, gv, gc[1])
            f.dot(gu + 1, gv, gc[0])
            f.dot(gu, gv - 1, gc[2])
            f.dot(gu + 1, gv - 1, gc[1])
    for du, r in ((1.6, 2.4), (7.6, 2.0)):                           # two frog eyes standing off the lid, the far one east and smaller
        ev = TOP - 0.6 - rise(du)
        f.ell(du, ev, r, r, [(190, 190, 204), (236, 236, 242), (255, 255, 255)], group="eye")
        if look is None:
            f.ell(du, ev, r, r, GREEN[2:5], group="eyelid")          # the blink: the lid's own lacquer
            for q in (-1, 0, 1):
                f.dot(du + q, ev + 0.6, GREEN[0])
        else:
            for qu, qv in ((0, -0.5), (1, -0.5), (0, 0.5), (1, 0.5)):
                f.dot(du + 0.3 + look * 0.8 + qu - 0.5, ev + qv, (22, 18, 24))
            f.dot(du - 1.0, ev - 1.2, (255, 255, 255))
        f.poly([(du - r, ev - r + 0.2), (du + r, ev - r - 0.6), (du + r, ev - r + 0.5), (du - r, ev - r + 1.2)], GREEN[1:4], group="brow")   # a heavy brow
    if lid:                                                          # the tongue, out of the east end and swinging
        e = RIM - rise(10) * 0.45
        f.poly([(7.5, e - 0.4), (11, e - 0.8), (14.5 + tg * 0.5, e + 3.5), (15 + tg, e + 8.5), (13.6 + tg, e + 10.4), (11.6 + tg, e + 9.6), (11 + tg * 0.5, e + 5), (8.5, e + 1.6)],
               PINK, group="tongue")
        for q in range(5):                                           # the groove down its middle
            f.dot(11.6 + q * 0.5 + tg * (q / 5.0), e + 1.4 + q * 1.6, PINK[0])
        f.dot(13.2 + tg, e + 8.4, PINK[3])
    else:
        f.poly([(9.6, RIM - 0.2), (13, RIM + 0.4), (13 + tg * 0.3, RIM + 3.2), (10.4, RIM + 2.6)], PINK, group="tongue")   # just the tip, lid shut
    return f.render()


if __name__ == "__main__":
    write("walking_chest", [frame(i) for i in range(8)], 130, "The Walking Chest: the lid flaps, the tongue lolls. Grey ground, dark ground; game size, then 3x.")
