#!/usr/bin/env python3
"""SH5: the Spire Shop's two launch mounts, the Emberstag and the Moonpelt Wolf, ONE standing picture each facing
east. They are SOLD, so every pixel is ours: this file reads no Tibia file and imports nothing that does; both are
drawn by hand below as shapes in flat tones (Q165, SpireShop.NEVER_IN_SHOP).

  python art/sketches/sh5_mounts.py      # -> .local/review/sh5_mounts/<name>/{E_0.png,sheet.png}
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "shop"))
import shopkit  # noqa: E402

OUT = HERE.parent.parent / ".local" / "review" / "sh5_mounts"
LINE = (18, 14, 20)
COAT = [(12, 11, 16), (26, 24, 32), (44, 41, 52), (68, 64, 78), (100, 94, 108)]
ANTLER = [(40, 28, 22), (84, 60, 44), (130, 98, 72)]
RED = [(70, 14, 16), (120, 26, 22), (170, 48, 30)]
GOLD = [(150, 104, 30), (222, 172, 64)]
FIRE = [(232, 92, 20), (255, 176, 40), (255, 244, 180)]
SILV = [(40, 46, 60), (74, 84, 104), (116, 128, 148), (162, 174, 190), (206, 214, 224), (240, 244, 248)]
BLUE = [(22, 36, 96), (40, 66, 150), (72, 104, 196)]


def inside(poly, x, y):
    n, c = len(poly), False
    for i in range(n):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            c = not c
    return c


def seam(a, ins, had, c=LINE):
    if c is None:
        return
    pd = np.pad(ins, 1)
    near = pd[:-2, 1:-1] | pd[2:, 1:-1] | pd[1:-1, :-2] | pd[1:-1, 2:]
    a[near & ~ins & had, :3] = c


def flat(a, poly, ramp, tones, line=LINE):
    """One part in flat tones, lit from the upper left, a dark line where it meets what is already there."""
    xs, ys = [q[0] for q in poly], [q[1] for q in poly]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    had = a[..., 3] > 0
    ins = np.zeros((64, 64), bool)
    for y in range(max(0, y0), min(64, y1 + 1)):
        for x in range(max(0, x0), min(64, x1 + 1)):
            if inside(poly, x + .5, y + .5):
                ins[y, x] = True
                t = ((x - x0) + (y - y0)) / max(1, (x1 - x0) + (y1 - y0))
                a[y, x] = (*ramp[tones[min(len(tones) - 1, int(t * len(tones)))]], 255)
    seam(a, ins, had, line)


def limb(a, pts, w0, w1, tones, line=LINE):
    """A tapering limb along a bent line: light on its upper-left side, dark on its lower-right."""
    had = a[..., 3] > 0
    ins = np.zeros((64, 64), bool)
    segs = list(zip(pts[:-1], pts[1:]))
    lens = [np.hypot(q[0] - p[0], q[1] - p[1]) for p, q in segs]
    total = sum(lens)
    for y in range(64):
        for x in range(64):
            best, run = None, 0.0
            for (p, q), L in zip(segs, lens):
                u = max(0.0, min(1.0, ((x - p[0]) * (q[0] - p[0]) + (y - p[1]) * (q[1] - p[1])) / max(1e-6, L * L)))
                nx, ny = p[0] + u * (q[0] - p[0]), p[1] + u * (q[1] - p[1])
                d = np.hypot(x - nx, y - ny)
                if best is None or d < best[0]:
                    best = (d, (run + u * L) / total, (x - nx) + (y - ny))
                run += L
            r = (w0 + (w1 - w0) * best[1]) / 2
            if best[0] <= r:
                ins[y, x] = True
                a[y, x] = (*tones[0 if best[2] < -r * 0.35 else 2 if best[2] > r * 0.35 else 1], 255)
    seam(a, ins, had, line)


def box(a, x0, y0, x1, y1, c):
    a[y0:y1 + 1, x0:x1 + 1] = (*c, 255)


def edge(a):
    op = a[..., 3] > 0
    pd = np.pad(op, 1)
    near = pd[:-2, 1:-1] | pd[2:, 1:-1] | pd[1:-1, :-2] | pd[1:-1, 2:]
    a[near & ~op] = (*LINE, 255)
    return a


def emberstag():
    """A black stag whose antlers burn low like candle wicks."""
    a = np.zeros((64, 64, 4), np.uint8)
    far = (COAT[1], COAT[0], COAT[0])
    limb(a, [(45, 46), (46, 54), (45, 61)], 2.2, 1.6, far)                         # far foreleg
    limb(a, [(26, 46), (24, 53), (27, 61)], 2.4, 1.6, far)                         # far hind leg
    limb(a, [(18, 37), (15, 35), (13, 37)], 3.2, 1.6, (COAT[4], COAT[3], COAT[1]))  # the short tail, carried up
    flat(a, [(17, 40), (20, 35), (28, 33), (38, 34), (45, 32), (50, 36), (50, 43), (46, 48), (37, 49), (27, 48), (20, 47)], COAT, (4, 3, 2, 1))
    flat(a, [(44, 34), (47, 27), (50, 21), (54, 20), (55, 25), (53, 31), (52, 38), (50, 43)], COAT, (4, 3, 2), line=COAT[1])   # the neck
    flat(a, [(50, 31), (54, 29), (55, 37), (53, 41), (51, 44)], COAT, (4, 3), line=COAT[1])    # the chest ruff
    flat(a, [(50, 18), (54, 15), (58, 17), (62, 22), (62, 25), (59, 26), (54, 25), (50, 22)], COAT, (4, 3, 2), line=COAT[1])   # the head
    box(a, 61, 22, 62, 23, COAT[0])                                                # nose
    box(a, 56, 19, 57, 19, FIRE[1])                                                # an ember eye
    limb(a, [(50, 18), (47, 16), (45, 16)], 2.6, 1.2, (COAT[4], COAT[3], COAT[1]))  # ear
    horn = (ANTLER[2], ANTLER[1], ANTLER[0])
    beams = ([(52, 15), (49, 9), (50, 4)], [(50, 10), (46, 8), (44, 5)], [(50, 7), (53, 6), (54, 4)],
             [(55, 15), (58, 10), (60, 4)], [(58, 10), (61, 9), (62, 7)])
    for pts in beams:
        limb(a, pts, 2.2, 1.2, horn, line=None)
    for pts in beams:                                                              # each tine burns low, like a candle wick
        x, y = pts[-1]
        a[y + 1, x, :3] = FIRE[0]
        a[y, x] = (*FIRE[2], 255)
        a[y - 1, x] = (*FIRE[1], 255)
        a[y - 2, x] = (*FIRE[0], 255)
        a[y - 1, x - 1] = (*FIRE[0], 255)
        a[y, x - 1] = (*FIRE[1], 255)
    warm = (COAT[4][0] + 34, COAT[4][1] - 6, COAT[4][2] - 30)
    lit = (a[..., :3] == COAT[4]).all(2)
    lit[27:, :] = False
    lit[:, :47] = False
    a[lit, :3] = warm                                                              # the fire's light on its head and neck
    flat(a, [(28, 32), (38, 32), (40, 43), (30, 44)], RED, (2, 1, 0))               # the saddle cloth
    for i in range(11):
        a[round(44 - i / 10), 30 + i, :3] = GOLD[1]                                # its gold hem
    a[33:44, 28, :3] = GOLD[0]
    box(a, 33, 36, 35, 38, GOLD[1])                                                # a gold flame stitched on it
    a[35, 34, :3] = GOLD[1]
    box(a, 34, 45, 35, 48, ANTLER[0])                                              # the girth
    limb(a, [(47, 45), (48, 53), (47, 60)], 2.8, 1.8, (COAT[4], COAT[3], COAT[1]))  # near foreleg
    limb(a, [(23, 44), (20, 51), (23, 60)], 3.4, 1.8, (COAT[4], COAT[3], COAT[1]))  # near hind leg, bent at the hock
    for x in (46, 22, 44, 26):
        box(a, x, 61, x + 2, 62, COAT[0])                                          # hooves
    return edge(a)


def moonpelt():
    """A great silver wolf with a saddle of blue cloth."""
    a = np.zeros((64, 64, 4), np.uint8)
    soft = SILV[1]
    far = (SILV[2], SILV[1], SILV[0])
    limb(a, [(46, 47), (47, 55), (46, 61)], 3.0, 2.2, far)                         # far foreleg
    limb(a, [(25, 48), (22, 54), (25, 61)], 3.0, 2.2, far)                         # far hind leg
    flat(a, [(17, 37), (11, 36), (6, 40), (3, 47), (5, 54), (9, 52), (12, 46), (17, 43)], SILV, (5, 4, 3, 2))   # the brush of a tail, hanging low
    flat(a, [(4, 52), (6, 58), (9, 52)], SILV, (3, 2), line=None)                   # its tip
    flat(a, [(14, 42), (17, 34), (26, 31), (38, 32), (46, 30), (52, 34), (53, 43), (49, 49), (38, 51), (26, 50), (17, 48)], SILV, (5, 4, 3, 2), line=soft)
    for tri in ([(18, 36), (15, 31), (22, 33)], [(40, 32), (40, 27), (45, 31)], [(22, 50), (25, 54), (28, 50)], [(36, 51), (39, 55), (42, 50)]):
        flat(a, tri, SILV, (4, 3), line=None)                                      # fur standing off its back and belly
    flat(a, [(16, 41), (24, 39), (28, 46), (24, 53), (18, 51)], SILV, (5, 4, 3), line=SILV[2])    # the haunch
    flat(a, [(43, 31), (49, 25), (55, 28), (57, 39), (54, 47), (50, 50), (46, 45)], SILV, (5, 4, 3), line=SILV[2])   # the ruff at its neck
    for tri in ([(50, 48), (52, 54), (55, 46)], [(45, 44), (46, 50), (50, 47)]):
        flat(a, tri, SILV, (4, 3), line=None)                                      # the ruff's hanging locks
    for x, y in ((47, 35), (50, 39), (52, 33), (20, 44), (22, 47), (42, 38), (44, 43), (41, 46)):
        a[y:y + 3, x, :3] = SILV[3]                                                # locks of fur, three pixels each
        a[y + 1:y + 4, x + 1, :3] = SILV[3]
    flat(a, [(50, 21), (52, 15), (55, 20)], SILV, (3, 1))                           # the far ear
    flat(a, [(47, 23), (52, 20), (57, 22), (62, 27), (62, 30), (57, 32), (51, 32), (47, 29)], SILV, (5, 4, 3), line=SILV[2])   # the head
    flat(a, [(48, 29), (46, 35), (53, 32)], SILV, (4, 3), line=None)                # the cheek's fur
    flat(a, [(46, 23), (48, 16), (52, 21)], SILV, (5, 3), line=SILV[2])             # the near ear
    box(a, 49, 19, 49, 21, SILV[1])                                                # its dark inside
    box(a, 61, 27, 62, 28, COAT[0])                                                # nose
    a[30, 57:62, :3] = SILV[1]                                                     # the line of the mouth
    box(a, 55, 25, 56, 25, (120, 210, 255))                                        # a moon-blue eye
    a[24, 54:58, :3] = SILV[2]                                                     # the brow
    flat(a, [(27, 31), (38, 31), (40, 44), (29, 45)], BLUE, (2, 1, 0))              # the saddle of blue cloth
    for i in range(12):
        a[round(45 - i / 11), 29 + i, :3] = SILV[5]                                # its silver hem
    for x, y in ((33, 35), (32, 36), (31, 37), (31, 38), (31, 39), (32, 40), (33, 41), (34, 41), (35, 40), (34, 35)):
        a[y, x, :3] = SILV[5]                                                      # a crescent moon
    box(a, 34, 46, 35, 50, BLUE[0])                                                # the girth
    limb(a, [(49, 47), (50, 55), (49, 60)], 4.2, 3.0, (SILV[5], SILV[4], SILV[2]), line=SILV[2])   # near foreleg
    limb(a, [(22, 51), (19, 56), (22, 60)], 3.6, 2.8, (SILV[5], SILV[4], SILV[2]), line=SILV[2])   # near hind leg
    for x in (48, 21):
        box(a, x, 61, x + 4, 62, SILV[3])                                          # broad paws
    for x in (45, 24):
        box(a, x, 61, x + 3, 62, SILV[1])
    return edge(a)


FIGS = (("emberstag", "The Emberstag (shop mount), facing east", emberstag, FIRE),
        ("moonpelt_wolf", "The Moonpelt Wolf (shop mount), facing east", moonpelt, [(120, 210, 255)]))


def main():
    for name, title, fn, glow in FIGS:
        f = fn()
        (OUT / name).mkdir(parents=True, exist_ok=True)
        Image.fromarray(f).save(OUT / name / "E_0.png")
        shopkit.sheet(f, title, OUT / name / "sheet.png")
        faults = shopkit.lint(f, glow=glow)
        print(name, "lint:", len(faults), faults[:6])
    al = Image.new("RGB", (1400, 560), (46, 46, 52))
    for i, (name, *_ ) in enumerate(FIGS):
        al.paste(Image.open(OUT / name / "sheet.png"), (i * 700, 0))
    al.save(OUT / "two_working.png")


if __name__ == "__main__":
    main()
