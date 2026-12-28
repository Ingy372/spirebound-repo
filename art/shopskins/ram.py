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
TILT, PIVOT, GROUND = 10.0, (28.0, 40.0), 60.6   # the back rises 10 degrees toward the head; every hoof stands on one line
CT, ST = math.cos(math.radians(TILT)), math.sin(math.radians(TILT))
SWAY = (0, 0, 1, 1, 0, 0, -1, -1)           # the fringe
BREATH = (0, 0, 0, 1, 2, 3, 4, 0)           # the puff of frost: 0 none, then growing and thinning


def R(u, v):
    """a point of the level drawing, on the tilted body"""
    du, dv = u - PIVOT[0], v - PIVOT[1]
    return PIVOT[0] + du * CT + dv * ST, PIVOT[1] - du * ST + dv * CT


def spiral(c, r0, w0):
    """a horn: from the crown back, down and round under the eye, the tip flicking forward; thick at the root"""
    out = []
    for n in range(61):
        q = n / 60.0
        th = math.radians(-65 - TILT - 300 * q)
        r = r0 - 1.6 * q + (2.2 * max(0.0, q - 0.86) / 0.14)
        out.append((c[0] + r * math.cos(th), c[1] + r * math.sin(th), w0 - (w0 - 1.0) * q, q))
    return out


HC, FC = R(44.5, 30.0), R(50.5, 22.0)       # the near horn on the side of the head; the far one showing over it
PATH, FARPATH = spiral(HC, 5.6, 3.0), spiral(FC, 4.4, 2.4)


def on_horn(u, v, path=None):
    best = None
    for x, y, w, q in (path or PATH):
        d = math.hypot(u - x, v - y)
        if d <= w and (best is None or d / w < best[0]):
            best = (d / w, q)
    return best


def wool(u, v, t):
    """shaggy locks: each a little hanging tongue, lit at its top, dark at its tip, a dark nick between tips"""
    row = int(v // 5)
    cx = int(u + (2 if row % 2 else 0) + (1 if row % 3 == 0 else 0)) % 4
    cy = int(v) % 5
    vl = v + (u - PIVOT[0]) * ST                                       # how far down the body, the tilt taken out
    tt = 1 - (vl - 25) / 24.0
    i = 3 if tt > 0.56 else 2 if tt > 0.28 else 1                      # the back is a lit top plane, with a clear step down to the flank
    if cy == 0 and cx in (1, 2):
        i += 1                                                         # the top of a lock catches the light
    elif cy == 4 and cx in (0, 3):
        i -= 2                                                         # the nick between two tips
    elif cx == 0 and cy in (2, 3):
        i -= 1                                                         # the parting between two locks
    return WOOL[max(0, min(4, i))]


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


def leg(f, hip, hoof_x, ramp, hoof, hind, group, ground=GROUND):
    """from the hip, under the wool, straight down to a hoof on the ground line: thigh, hock or knee, cannon, cloven hoof"""
    hx, hy = hip
    k = -1.6 if hind else 0.6                                          # the hock stands back, the knee a little forward
    mid = (hy + ground) / 2 + 1
    f.poly([(hx - 2.8, hy), (hx + 2.8, hy), ((hx + hoof_x) / 2 + 2.0 + k, mid), (hoof_x + 1.6, ground - 2.6), (hoof_x - 1.4, ground - 2.6),
            ((hx + hoof_x) / 2 - 1.8 + k, mid)], ramp, group=group)
    f.poly([(hoof_x - 2.0, ground - 2.6), (hoof_x + 2.2, ground - 2.6), (hoof_x + 3.0, ground), (hoof_x - 2.4, ground)], hoof, group=group + "hoof")
    f.dot(hoof_x + 0.6, ground - 0.9, hoof[0])                         # the cleft of the hoof


def frame(i):
    """Seen from above and in front, as Tibia's mounts are (the camera's block for a sheep's build through the horse
    camera was the underlay): the back and the top of the head show, the far horn shows over the head. The back rises
    gently to the head; all four hooves stand on one line inside the picture."""
    sw, br = SWAY[i], BREATH[i]
    f = Fig(level=True)
    P = lambda pts: [R(u, v) for u, v in pts]
    leg(f, R(19, 44), 18.5, FAR, [ICE[0], ICE[1]], True, "far", GROUND - 1.6)       # the far legs, behind
    leg(f, R(43, 45), 45.5, FAR, [ICE[0], ICE[1]], False, "far", GROUND - 1.6)
    f.poly(P([(7, 30), (3 - sw * 0.5, 33.5), (4 - sw * 0.5, 38.5), (8, 37)]), WOOL, group="wool", col=wool)   # the tail tuft
    f._add(lambda u, v: on_horn(u, v, FARPATH) is not None, (FC[0], FC[1], 7, 7), ICE, "farhorn", horn(i, FARPATH, 1), False)
    for cx, cy, rx, ry in ((15, 37, 9.5, 10), (26, 37, 12, 10.5), (36, 35.5, 9.5, 11), (41, 38, 6, 9.5)):   # rump, barrel, shoulders, chest ruff
        f.ell(*R(cx, cy), rx, ry, WOOL, group="wool", col=wool)
    for n, (bx, by) in enumerate(((10, 28.5), (15, 26.6), (20.5, 26.2), (33, 24.6), (37.5, 24.4), (41.5, 26.5), (44.5, 31))):   # locks standing off the back
        f.ell(*R(bx, by), 2.6, 2.2, WOOL, group="wool", col=wool)
    for k, x in enumerate(range(7, 46, 3)):                            # the coat's hanging ends, uneven, swaying
        ln = (5.5, 3.5, 6.5, 4.5)[k % 4]
        tip = x + 1.5 + (sw if k % 2 else -sw) * 0.7
        f.poly([R(x - 0.3, 45.0), R(x + 3.3, 45.0), R(tip, 45.0 + ln)], [WOOL[0], WOOL[1], WOOL[2]], group="wool")
    leg(f, R(12.5, 45), 11.0, LEG, [ICE[1], ICE[2], ICE[3]], True, "near")
    leg(f, R(37, 46), 39.0, LEG, [ICE[1], ICE[2], ICE[3]], False, "near")
    f.poly(P([(17, 26.5), (31, 26), (33, 35), (31.5, 40.5), (24, 42.5), (16, 40), (15, 34)]), CLOTH, group="cloth")   # the saddle cloth, lying over the back
    f.poly(P([(15.4, 38.4), (24, 40.9), (32, 38.9), (31.5, 40.5), (24, 42.5), (16, 40)]), SILVER, group="trim")
    f.poly(P([(19, 27.6), (29, 27.2), (30, 32.4), (19.5, 33)]), [(96, 60, 30), (140, 92, 48), (178, 128, 72)], group="seat")
    for u, v in ((24, 36.5), (25, 35.5), (25, 37.5), (26, 36.5), (25, 36.5)):                            # a snow crystal on it
        f.dot(*R(u, v), SILVER[2])
    f.poly(P([(44, 24.5), (40, 21.5), (39.4, 23.6), (42.4, 27)]), [FACE[1], FACE[2], FACE[3]], group="ear")   # the ear, laid back behind the horn
    # a ram's head: a deep brow, the nose arched, a narrow muzzle; lit from above
    f.poly(P([(42, 27), (46, 23.5), (51, 23), (55, 25.5), (58, 29.5), (61.5, 34), (61.8, 36.5), (60, 38), (56.5, 37.6), (52, 36.5), (47, 36), (43, 33)]),
           FACE, group="face")
    f.poly(P([(46.5, 24.5), (51, 24), (54.5, 26.5), (57.5, 30.5), (55.5, 31), (52, 28), (47, 27.5)]), [FACE[2], FACE[3], WOOL[2]], group="face")   # brow and bridge
    f.poly(P([(58.6, 32.6), (61.5, 34), (61.8, 36.5), (60, 38), (57.6, 37.3)]), [(40, 42, 56), (62, 66, 84), (90, 96, 116)], group="face")       # the dark muzzle
    f.dot(*R(60.8, 35.2), (16, 16, 24))                                # nostril
    for u in (58.2, 59.2):
        f.dot(*R(u, 37.4), (26, 26, 36))                               # the mouth's line
    for u, v, c in ((55.2, 29.4, (14, 12, 20)), (56.2, 29.4, (14, 12, 20)), (55.2, 30.4, (14, 12, 20)), (56.2, 30.4, (60, 110, 170)),
                    (55.2, 28.4, (226, 234, 246)), (56.2, 28.4, (226, 234, 246)), (54.2, 29.4, FACE[0]), (54.2, 30.4, FACE[0])):
        f.dot(*R(u, v), c)                                             # the eye: dark, a blue glint, a light lid over it
    for n, (bx, by) in enumerate(((44.5, 34.5), (47, 36.2), (50, 37))):                                  # wool under the jaw
        f.ell(*R(bx, by), 2.2, 1.9, WOOL, group="wool", col=wool)
    f._add(lambda u, v: on_horn(u, v) is not None, (HC[0], HC[1], 9, 9), ICE, "horn", horn(i), False)    # the near horn
    if br:                                                             # frost on the breath, off the nose
        tone = (236, 248, 255) if br < 3 else (182, 210, 236)
        nx, ny = R(62.6, 34.6)
        for du, dv in ([(0, 0)], [(0, 0), (0, -1)], [(0, -1), (1, -2)], [(0, -2), (1, -3)])[br - 1]:
            if nx + du < 63.5:
                f.dot(nx + du * 0.5, ny + dv, tone)
    return f.render()


if __name__ == "__main__":
    write("glacier_ram", [frame(i) for i in range(8)], 130, "The Glacier Ram: light round the horn, frost on the breath. Grey, dark; game size, 3x.")
