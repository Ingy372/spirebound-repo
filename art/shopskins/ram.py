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
HC = (45.5, 31.0)                          # the middle of the near horn's curl, on the side of the head
FC = (50.5, 23.5)                          # the far horn, showing over the top of the head: the ram is seen from above
LEAN, MOVE = 24, (2.0, -3.0)                # Tibia's lean for a mount, measured by eye beside its horse with a rider up
SWAY = (0, 0, 1, 1, 0, 0, -1, -1)           # the fringe
BREATH = (0, 0, 0, 1, 2, 3, 4, 0)           # the puff of frost: 0 none, then growing and thinning


def spiral(c, r0, w0):
    """a horn: from the crown back, down and round under the eye, the tip flicking forward; thick at the root"""
    out = []
    for n in range(61):
        q = n / 60.0
        th = math.radians(-65 - 300 * q)
        r = r0 - 1.6 * q + (2.2 * max(0.0, q - 0.86) / 0.14)
        out.append((c[0] + r * math.cos(th), c[1] + r * math.sin(th), w0 - (w0 - 1.0) * q, q))
    return out


PATH, FARPATH = spiral(HC, 6.4, 3.3), spiral(FC, 5.0, 2.6)


def on_horn(u, v, path=None):
    best = None
    for x, y, w, q in (path or PATH):
        d = math.hypot(u - x, v - y)
        if d <= w and (best is None or d / w < best[0]):
            best = (d / w, q)
    return best


def wool(u, v, t):
    i = min(4, int(t * 5))
    if (int(u) + 2 * (int(v) // 3)) % 5 == 0 and int(v) % 3 != 0:      # locks of wool, hanging
        i = max(0, i - 1)
    return WOOL[i]


def horn(f, path=None, dim=0):
    def col(u, v, t):
        d, q = on_horn(u, v, path)
        i = 3 if d < 0.45 else 2 if d < 0.8 else 1
        if int(q * 16) % 2:                                            # the ridges across the horn
            i -= 1
        g = ((f / 8.0) * 1.3) % 1.3 - 0.15                             # the cold light, running from root to tip
        if abs(q - g) < 0.07:
            i = 4
        elif abs(q - g) < 0.15:
            i += 1
        return ICE[max(0, min(4, i - dim))]
    return col


def leg(f, x, top, foot, ramp, hoof, hind, group):
    k = -1.4 if hind else 0.5                                          # the hock bends back, the knee a little forward
    mid = (top + foot) / 2
    f.poly([(x - 0.8, top), (x + 4.8, top), (x + 3.9 + k, mid), (x + 3.5, foot - 2.4), (x + 0.3, foot - 2.4), (x + 0.1 + k, mid)], ramp, group=group)
    f.poly([(x - 0.3, foot - 2.4), (x + 4.4, foot - 2.4), (x + 5.0, foot), (x - 0.5, foot)], hoof, group=group + "hoof")


def frame(i):
    """Through the horse camera's block (camera.py block fell_wether --camera horse, 55 degrees down): the back and
    the top of the head show, the body is deep on the picture, the free leg is short, the far legs are all but
    hidden behind the body, and the far horn shows over the head."""
    sw, br = SWAY[i], BREATH[i]
    f = Fig(level=True).lean(LEAN, move=MOVE)
    leg(f, 17, 43, 51.5, FAR, [ICE[0], ICE[1]], True, "far")           # the far legs: only their ends show under the wool
    leg(f, 42, 43, 52, FAR, [ICE[0], ICE[1]], False, "far")
    f.poly([(7, 29), (3 - sw * 0.5, 33), (4 - sw * 0.5, 38), (8, 36)], WOOL, group="wool", col=wool)     # the tail tuft
    f._add(lambda u, v: on_horn(u, v, FARPATH) is not None, (FC[0], FC[1], 7, 7), ICE, "farhorn", horn(i, FARPATH, 1), False)
    for cx, cy, rx, ry in ((16, 35.5, 10.5, 10.5), (26, 35, 12, 11), (36, 34.5, 10, 11.5), (42, 36, 6.5, 10)):   # rump, barrel, shoulders, chest ruff
        f.ell(cx, cy, rx, ry, WOOL, group="wool", col=wool)
    for k, x in enumerate(range(8, 46, 4)):                            # the fringe under him, swaying
        tip = x + 2 + (sw if k % 2 else -sw) * 0.8
        f.poly([(x, 44.5), (x + 4.4, 44.5), (tip, 50.5 if k % 2 else 49)], [WOOL[0], WOOL[1], WOOL[2]], group="wool")
    leg(f, 9.5, 45, 60.6, LEG, [ICE[1], ICE[2], ICE[3]], True, "near")
    leg(f, 36.5, 46, 60.6, LEG, [ICE[1], ICE[2], ICE[3]], False, "near")
    f.poly([(17, 24.6), (31, 24.2), (33.5, 34), (32, 40), (24, 42), (16, 39.5), (15, 33)], CLOTH, group="cloth")   # the saddle cloth, lying over the back
    f.poly([(15.4, 38), (24, 40.4), (32.4, 38.4), (32, 40), (24, 42), (16, 39.5)], SILVER, group="trim")
    f.poly([(19, 26), (29, 25.6), (30, 31), (19.5, 31.6)], [(96, 60, 30), (140, 92, 48), (178, 128, 72)], group="seat")   # the seat
    for u, v in ((24, 35.5), (25, 34.5), (25, 36.5), (26, 35.5), (25, 35.5)):                            # a snow crystal on it
        f.dot(u, v, SILVER[2])
    # the head, carried at the body's height: the brow and the top of the muzzle show, lit from above
    f.poly([(43, 25.5), (50, 23.5), (55.5, 26), (61.5, 32), (61.2, 36.2), (57, 38.4), (51, 37.4), (45, 34.5)], FACE, group="face")
    f.poly([(46, 25.6), (50.5, 24.4), (55, 26.6), (60, 32), (57.5, 32.4), (53, 29), (47.5, 28)], [FACE[2], FACE[3]], group="face")
    f.dot(60.6, 34.4, (30, 28, 40))                                    # nostril
    f.dot(59.6, 36.6, (40, 38, 52))                                    # mouth line
    f.dot(54.5, 31.6, (22, 20, 30))                                    # eye, one dark pixel with a light one over it
    f.dot(54.5, 30.6, (214, 222, 236))
    f._add(lambda u, v: on_horn(u, v) is not None, (HC[0], HC[1], 9, 9), ICE, "horn", horn(i), False)    # the near horn
    f.poly([(45, 30), (47.5, 29), (47.5, 33), (45.5, 33.5)], [FACE[1], FACE[2]], group="ear")            # the ear, inside the curl
    if br:                                                             # frost on the breath, rising off the nose
        tone = (236, 248, 255) if br < 3 else (182, 210, 236)
        for du, dv in ([(0, 0)], [(0, 0), (0, -1)], [(0, -1), (1, -2)], [(0, -2), (1, -3)])[br - 1]:
            f.dot(62.6, 33.5 - dv * 0.0, tone) if False else f.dot(62.2 + (-dv) * 0.6, 33.0 + dv * 0.4, tone)
    return f.render()


if __name__ == "__main__":
    write("glacier_ram", [frame(i) for i in range(8)], 130, "The Glacier Ram: light round the horn, frost on the breath. Grey, dark; game size, 3x.")
