#!/usr/bin/env python3
"""Shop mount: the Glacier Ram (Spire Shop). East, standing, in its live motion. Every pixel ours.

A shaggy white ram, heavy in the shoulder, with great ice-blue horns that curl right round beside the head. A cold
light runs round the curl of the horn, his breath comes out as a puff of frost, and the wool fringe under him sways.

  python art/shopskins/ram.py      # -> art/shopskins/out/glacier_ram/
"""
import math

from kit import Fig, write

WOOL = [(132, 146, 172), (176, 190, 212), (212, 222, 238), (238, 243, 250), (255, 255, 255)]
FACE = [(70, 74, 92), (104, 110, 130), (142, 150, 170), (182, 190, 206)]
LEG = [(44, 48, 64), (70, 76, 96), (100, 108, 130)]
FAR = [(34, 38, 52), (52, 58, 76), (74, 82, 102)]
ICE = [(28, 86, 150), (48, 136, 204), (96, 190, 236), (168, 228, 250), (232, 250, 255)]
CLOTH = [(22, 52, 104), (34, 78, 146), (52, 108, 188)]
SILVER = [(150, 160, 178), (206, 214, 228), (246, 248, 252)]
HC = (46.5, 28.0)                          # the middle of the horn's curl
SWAY = (0, 0, 1, 1, 0, 0, -1, -1)           # the fringe
BREATH = (0, 0, 0, 1, 2, 3, 4, 0)           # the puff of frost: 0 none, then growing and thinning
# the horn: from the crown back, down and round under the eye, the tip flicking forward; thick at the root
PATH = []
for n in range(61):
    q = n / 60.0
    th = math.radians(-65 - 300 * q)
    r = 6.6 - 1.6 * q + (2.2 * max(0.0, q - 0.86) / 0.14)
    PATH.append((HC[0] + r * math.cos(th), HC[1] + r * math.sin(th), 3.3 - 2.3 * q, q))


def on_horn(u, v):
    best = None
    for x, y, w, q in PATH:
        d = math.hypot(u - x, v - y)
        if d <= w and (best is None or d / w < best[0]):
            best = (d / w, q)
    return best


def wool(u, v, t):
    i = min(4, int(t * 5))
    if (int(u) + 2 * (int(v) // 3)) % 5 == 0 and int(v) % 3 != 0:      # locks of wool, hanging
        i = max(0, i - 1)
    return WOOL[i]


def horn(f):
    def col(u, v, t):
        d, q = on_horn(u, v)
        i = 3 if d < 0.45 else 2 if d < 0.8 else 1
        if int(q * 16) % 2:                                            # the ridges across the horn
            i -= 1
        g = ((f / 8.0) * 1.3) % 1.3 - 0.15                             # the cold light, running from root to tip
        if abs(q - g) < 0.07:
            i = 4
        elif abs(q - g) < 0.15:
            i += 1
        return ICE[max(0, min(4, i))]
    return col


def leg(f, x, top, ramp, hoof, hind, group):
    k = -1.5 if hind else 0.5                                          # the hock bends back, the knee a little forward
    f.poly([(x - 0.6, top), (x + 4.6, top), (x + 3.8 + k, 51), (x + 3.4, 58), (x + 0.4, 58), (x + 0.2 + k, 51)], ramp, group=group)
    f.poly([(x - 0.2, 58), (x + 4.4, 58), (x + 5.0, 60.6), (x - 0.4, 60.6)], hoof, group=group + "hoof")


def frame(i):
    sw, br = SWAY[i], BREATH[i]
    f = Fig(level=True)
    leg(f, 20, 42, FAR, [ICE[0], ICE[1]], True, "far")
    leg(f, 44.5, 44, FAR, [ICE[0], ICE[1]], False, "far")
    f.poly([(10, 29), (6 - sw * 0.5, 32), (7 - sw * 0.5, 36), (11, 34)], WOOL, group="wool", col=wool)   # the tail tuft
    for cx, cy, rx, ry in ((19, 35, 9, 9), (29, 35.5, 11, 9), (39, 32, 9.5, 11.5), (44.5, 37, 6, 9.5)):  # rump, barrel, shoulder hump, chest ruff
        f.ell(cx, cy, rx, ry, WOOL, group="wool", col=wool)
    for k, x in enumerate(range(12, 48, 4)):                           # the fringe under him, swaying
        tip = x + 2 + (sw if k % 2 else -sw) * 0.8
        f.poly([(x, 42.5), (x + 4.4, 42.5), (tip, 48.5 if k % 2 else 47)], [WOOL[0], WOOL[1], WOOL[2]], group="wool")
    leg(f, 15, 42, LEG, [ICE[1], ICE[2], ICE[3]], True, "near")
    leg(f, 39.5, 44, LEG, [ICE[1], ICE[2], ICE[3]], False, "near")
    f.poly([(23, 26.2), (34, 25.6), (35, 36), (29, 38.5), (22, 36.5)], CLOTH, group="cloth")             # the saddle cloth
    f.poly([(22.2, 35), (29, 37), (34.9, 34.6), (35, 36), (29, 38.5), (22, 36.5)], SILVER, group="trim")
    for u, v in ((28, 30.5), (29, 29.5), (29, 31.5), (30, 30.5), (29, 30.5)):                            # a snow crystal on it
        f.dot(u, v, SILVER[2])
    # the head, carried low and forward: skull, long muzzle, an ear
    f.poly([(47, 23.5), (53, 23), (57.5, 27), (62, 33.5), (61.6, 36.4), (58, 37.2), (53, 34.5), (48, 31)], FACE, group="face")
    f.poly([(49, 24), (53.5, 23.4), (57, 26.6), (53, 27.5)], [FACE[2], FACE[3]], group="face")           # the lit brow
    f.dot(61, 35.2, (30, 28, 40))                                      # nostril
    f.dot(60, 36.4, (40, 38, 52))                                      # mouth line
    f.dot(55.5, 28.6, (22, 20, 30))                                    # eye, one dark pixel with a light one over it
    f.dot(55.5, 27.6, (214, 222, 236))
    f._add(lambda u, v: on_horn(u, v) is not None, (HC[0], HC[1], 9, 9), ICE, "horn", horn(i), False)    # the great curled horn
    f.poly([(46, 27), (48.5, 26), (48.5, 30), (46.5, 30.5)], [FACE[1], FACE[2]], group="ear")            # the ear, inside the curl
    if br:                                                             # frost on the breath, rising off the nose
        tone = (236, 248, 255) if br < 3 else (182, 210, 236)
        for du, dv in ([(0, 0)], [(0, 0), (0, -1)], [(0, -1), (1, -2)], [(0, -2), (1, -3)])[br - 1]:
            f.dot(62.4 + du * 0.0, 33.5 + dv - 1, tone)
    return f.render()


if __name__ == "__main__":
    write("glacier_ram", [frame(i) for i in range(8)], 130, "The Glacier Ram: light round the horn, frost on the breath. Grey, dark; game size, 3x.")
