#!/usr/bin/env python3
"""Shop mount: the Brass Strider (Spire Shop). East, standing, in its live motion. Every pixel ours.

A long-legged clockwork bird: a riveted brass body with a great gear turning on its flank, a jointed neck, a long
beak, an amber lamp for an eye, three tail blades that fan open and shut, and a little pipe that puffs steam.

  python art/shopskins/strider.py      # -> art/shopskins/out/brass_strider/
"""
import math

from kit import Fig, write

BRASS = [(96, 62, 20), (150, 104, 30), (200, 150, 48), (236, 196, 84), (255, 232, 150)]
DARK = [(48, 34, 22), (78, 56, 30), (112, 82, 40)]
STEEL = [(52, 56, 66), (86, 92, 104), (128, 136, 148), (176, 182, 192)]
RED = [(96, 20, 22), (150, 34, 32), (196, 58, 46)]
GOLD = [(176, 132, 40), (232, 190, 80), (255, 236, 150)]
GEAR = (39.5, 32.0)                         # on the chest, in front of the rider's knee
FAN = (0, 1, 2, 2, 1, 0, 0, 0)              # the tail blades, opening and shutting
STEAM = (0, 1, 2, 3, 4, 0, 0, 0)
LAMP = (2, 2, 3, 4, 3, 2, 2, 2)


def gear(f):
    rot = f * (2 * math.pi / 8) / 8.0 * 2                              # a quarter tooth a frame: the loop closes on a tooth
    def col(u, v, t):
        a = math.atan2(v - GEAR[1], u - GEAR[0]) + rot
        r = math.hypot(u - GEAR[0], v - GEAR[1])
        tooth = int((a + 4 * math.pi) * 8 / (2 * math.pi)) % 2 == 0
        if r > 4.6:
            return STEEL[3 if t > 0.5 else 2] if tooth else BRASS[1]
        if r < 1.4:
            return STEEL[0]
        if int((a + 4 * math.pi) * 8 / (2 * math.pi) + 0.5) % 2 == 0 and r < 3.8:
            return DARK[0]                                             # the gaps between the spokes
        return STEEL[1 + int(t * 2.99)]
    return col


def plates(u, v, t):
    i = min(4, int(t * 5))
    if int(u) % 6 == 0:                                                # the seams between plates
        i = max(0, i - 2)
    return BRASS[i]


def leg(f, hip, knee, foot, ramp, group):
    for (a, b), w in (((hip, knee), 1.5), ((knee, foot), 1.1)):
        f.poly([(a[0] - w, a[1]), (a[0] + w, a[1]), (b[0] + w, b[1]), (b[0] - w, b[1])], ramp, group=group)
    f.ell(knee[0], knee[1], 2.0, 2.0, STEEL[:3] if group == "far" else STEEL[1:], group=group + "joint")
    f.poly([(foot[0] - 2.5, foot[1]), (foot[0] + 1.2, foot[1] - 1.4), (foot[0] + 5.5, foot[1]), (foot[0] + 5.5, foot[1] + 1.6), (foot[0] - 2.5, foot[1] + 1.6)],
           ramp, group=group + "foot")


def frame(i):
    fan, st, lamp = FAN[i], STEAM[i], LAMP[i]
    f = Fig(level=True).lean(22, about=(30.0, 34.0), move=(8.0, 4.0), scale=0.84)   # Tibia's lean for a mount; a little smaller so the head stays in the square
    leg(f, (34, 37), (30.5, 48), (34, 59), DARK, "far")
    for k in (-1, 0, 1):                                               # the tail blades
        dy = k * (2.0 + fan * 1.3)
        f.poly([(13, 28 + k), (2, 25 + dy - 1.3), (0.5, 26.5 + dy), (2, 28 + dy + 1.3), (13, 30.5 + k)], STEEL[1:] if k else STEEL, group=f"blade{k}")
    f.ell(26.5, 30, 15.5, 8.8, BRASS, group="body", col=plates)
    f.ell(39, 31.5, 8.0, 9.0, BRASS, group="body", col=plates)                                                  # the chest, deeper at the front
    f.poly([(22, 20.8), (34, 20.4), (35.5, 23.6), (21, 24)], RED, group="seat")                          # the saddle
    f.box(21, 23.6, 35.5, 24.6, GOLD, group="seattrim")
    f.poly([(12.5, 26), (14.8, 24.5), (14.8, 16), (12.5, 16)], STEEL[:3], group="pipe")                     # the steam pipe
    for n in range(5):                                                 # the neck: five brass rings rising forward
        q = n / 4.0
        f.ell(40 + 7.5 * q + 1.5 * math.sin(q * math.pi), 25 - 13.5 * q, 3.0 - 0.6 * q, 2.6 - 0.4 * q, BRASS, group=f"neck{n}")
    f.ell(50.5, 9.5, 4.3, 3.7, BRASS, group="head")
    f.poly([(53.5, 8), (63.5, 10.6), (63.5, 11.6), (53.5, 12.4)], STEEL[1:], group="beak")               # the long beak
    f.ell(51.5, 9.0, 1.5, 1.5, [(120, 60, 10), (220, 130, 20), (255, 200, 60), (255, 240, 170), (255, 255, 230)][lamp - 2:lamp + 1], group="lamp")
    f.poly([(47.5, 5.8), (50, 2.5), (51, 3.2), (50.5, 6)], RED, group="crest")                           # a little red crest
    f.ell(GEAR[0], GEAR[1], 6.0, 6.0, STEEL, group="gear", col=gear(i))                                  # the great gear on the flank
    for u, v in ((14.5, 28), (14.5, 33), (19.5, 26), (19.5, 35), (25.5, 37), (31.5, 37.6)):                # rivets
        f.dot(u, v, BRASS[4])
    leg(f, (27, 38.5), (23.5, 48.5), (27, 59), BRASS[1:4], "near")
    if st:                                                             # a puff of steam off the pipe
        tone = (244, 244, 248) if st < 3 else (188, 192, 204)
        for du, dv in ([(0, 0)], [(0, -1), (1, -1)], [(-1, -2), (0, -3), (1, -2)], [(-1, -4), (1, -5)])[st - 1]:
            f.dot(13.6 + du, 14.4 + dv, tone)
    return f.render()


if __name__ == "__main__":
    write("brass_strider", [frame(i) for i in range(8)], 120, "The Brass Strider: the gear turns, the tail fans, it puffs. Grey, dark; game size, 3x.")
