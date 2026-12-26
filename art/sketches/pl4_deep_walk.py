#!/usr/bin/env python3
"""PL4, the Deep Sentinel: the other three views and the walk, after Jay's yes to the east picture
("approve pl4-deep-sentinel-east", 2026-12-25).

Our stone guard grown old in the dark, the same in every view: crystals through the shoulders and back, the face
worn away to one cold lamp eye, a broken drum of pillar in his fist. Eye, crystals and pillar are found again on
every step by matching the stone under them, so they ride with him. The base is read from the local Tibia files
when this runs and nothing made from it is committed (pictures go under .local/).

  python art/sketches/pl4_deep_walk.py      # -> .local/review/pl4/deep_walk/
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "workbench"))
from pl4_cousins_finish import LINE, spike  # noqa: E402
from pl4_drowned_east import inside, tone  # noqa: E402
from pl4_drowned_walk import publish, sh  # noqa: E402
from pl4_samples import SLATE, CRYS, LAMP  # noqa: E402
from pl4_vault_giant import _gray, ride  # noqa: E402

OUT = ROOT / ".local" / "review" / "pl4" / "deep_walk"
VIEWS = {
    "E": dict(head=(17, 15), face=(12, 10, 21, 20), eye=(20, 14), pillar=[(40, 20), (53, 3), (60, 8), (47, 25)],
              crys=[([(25, 12), (25, 5), (26, 2)], 4.0), ([(22, 11), (19, 6), (17, 2)], 3.0), ([(29, 12), (31, 7), (33, 3)], 3.0),
                    ([(12, 24), (7, 21), (3, 19)], 3.6), ([(13, 29), (8, 29), (4, 30)], 2.8), ([(11, 20), (8, 15)], 2.4)]),
    "S": dict(head=(16, 15), face=(11, 9, 22, 21), eye=(16, 15), pillar=[(50, 34), (55, 55), (61, 53), (56, 32)],
              crys=[([(25, 9), (26, 4), (27, 2)], 4.0), ([(30, 10), (33, 5), (35, 2)], 3.0), ([(22, 8), (20, 4), (19, 2)], 2.6),
                    ([(9, 11), (6, 7), (4, 4)], 3.2), ([(38, 12), (41, 8), (44, 5)], 2.8), ([(46, 16), (50, 13), (53, 11)], 2.4)]),
    "N": dict(head=(17, 10), face=None, eye=None, pillar=[(12, 34), (15, 55), (22, 54), (19, 33)],
              crys=[([(27, 14), (28, 7), (29, 3)], 4.0), ([(32, 18), (36, 12), (38, 8)], 3.4), ([(23, 12), (22, 6), (22, 3)], 2.6),
                    ([(38, 24), (43, 20), (46, 17)], 3.0), ([(9, 16), (5, 12), (3, 9)], 2.8), ([(34, 30), (40, 28), (44, 27)], 2.4)]),
    "W": dict(head=(11, 18), face=(5, 12, 15, 23), eye=(7, 17), pillar=[(36, 23), (49, 6), (56, 11), (43, 28)],
              crys=[([(20, 10), (19, 5), (19, 2)], 4.0), ([(24, 11), (26, 6), (28, 3)], 3.0), ([(16, 11), (13, 7), (11, 4)], 2.6)]),
}
_LOOK = {}
SPAN = {}
POS = {}


def base(view, step=0):
    if not _LOOK:
        import construct as C
        _LOOK["l"] = C.tibia_look(67)
    return np.array(_LOOK["l"].frames[view][step]).copy()


TIP = {"E": ((1.0, -1.0), lambda x, y: y < 32 and x > 26), "W": ((1.0, -0.5), lambda x, y: y < 30 and x > 24),
       "S": ((1.0, 0.3), lambda x, y: 20 < y < 48 and x > 36), "N": ((-0.3, 1.0), lambda x, y: x < 26 and y < 50)}


def tip(w, view):
    """The end of the arm that holds the pillar: the five pixels of that arm furthest along its direction."""
    (dx, dy), ok = TIP[view]
    pts = sorted(((x * dx + y * dy, x, y) for y, x in zip(*np.nonzero(w[..., 3] > 0)) if ok(x, y)), reverse=True)[:5]
    return sum(p[1] for p in pts) / len(pts), sum(p[2] for p in pts) / len(pts)


def clampc(c):
    return (min(52, max(11, c[0])), min(52, max(11, c[1])))


def sentinel(view, step=0):
    V = VIEWS[view]
    w = base(view, step)
    a = w.copy()
    op = w[..., 3] > 0
    lum = np.where(op, 0.299 * w[..., 0] + 0.587 * w[..., 1] + 0.114 * w[..., 2], 0.0)
    stone = op & (lum >= 30)
    if step == 0 or view not in SPAN:
        SPAN[view] = (np.percentile(lum[stone], 4), np.percentile(lum[stone], 96))
    p0, p1 = SPAN[view]
    for y, x in zip(*np.nonzero(stone)):
        a[y, x, :3] = tone(SLATE, (lum[y, x] - p0) / max(1.0, p1 - p0), 0, 6)
        if (a[y, x, :3] == SLATE[1]).all() and (int(w[y, x, 0]) * 7 + int(w[y, x, 1]) * 13 + int(w[y, x, 2]) * 29) % 11 == 0:
            a[y, x, :3] = (52, 78, 64)                               # lichen in the low places
    a[op & (lum < 30), :3] = LINE
    before = a.copy()
    P = V["pillar"]
    L = ((P[1][0] - P[0][0]) ** 2 + (P[1][1] - P[0][1]) ** 2) ** 0.5
    ax, ay = (P[1][0] - P[0][0]) / L, (P[1][1] - P[0][1]) / L
    Wd = ((P[3][0] - P[0][0]) ** 2 + (P[3][1] - P[0][1]) ** 2) ** 0.5
    wx, wy = (P[3][0] - P[0][0]) / Wd, (P[3][1] - P[0][1]) / Wd
    fist = (P[0][0] + ax * 6.5 + wx * Wd / 2, P[0][1] + ay * 6.5 + wy * Wd / 2)
    off = {"h": (0, 0), "s": (0, 0), "p": (0, 0)}
    if step:
        g0, g = _gray(base(view, 0)), _gray(w)
        off["h"] = off["s"] = ride(g0, g, clampc(V["head"]), 5, 8)   # head and shoulders move as one block of stone
        t0, t1 = tip(base(view, 0), view), tip(w, view)             # the fist: the far end of the arm that holds it
        off["p"] = (round(t1[0] - t0[0]), round(t1[1] - t0[1]))
    POS[view, step] = dict(off)
    if V["face"]:
        dx, dy = off["h"]
        x0, y0, x1, y1 = V["face"]
        for y in range(y0 + dy, y1 + dy):                            # the old face is worn away: blank stone
            for x in range(x0 + dx, x1 + dx):
                if stone[y, x]:
                    a[y, x, :3] = SLATE[2 + ((x + y) % 3 == 0)]
        ex, ey = V["eye"][0] + dx, V["eye"][1] + dy                  # one lamp eye
        for y in range(ey - 2, ey + 3):
            for x in range(ex - 2, ex + 3):
                if a[y, x, 3]:
                    a[y, x, :3] = LAMP[2]
        a[ey - 1:ey + 2, ex - 1:ex + 2, :3] = LAMP[1]
        a[ey, ex - 1:ex + 2, :3] = LAMP[0]
        a[ey - 1, ex, :3] = LAMP[0]
    for pts, w0 in V["crys"]:
        spike(a, sh(pts, off["s"]), w0, 1.0, CRYS)
    Pm = [(p[0] + off["p"][0], p[1] + off["p"][1]) for p in P]
    for y in range(64):
        for x in range(64):
            if not inside(Pm, x + .5, y + .5):
                continue
            rx, ry = x + .5 - Pm[0][0], y + .5 - Pm[0][1]
            along, across = rx * ax + ry * ay, rx * wx + ry * wy
            if 4 <= along <= 9 and op[y, x]:
                continue                                             # the fist closes round it
            if along > L - 2 and int(across) % 3 == 0:
                a[y, x] = 0                                          # the broken end
                continue
            lit = 0.9 - across / Wd * 0.55 - (0.22 if int(across) % 3 == 1 else 0)
            if abs(along - 2) < 0.8 or abs(along - (L - 4)) < 0.8:
                lit = 0.15                                           # the two bands
            a[y, x] = (*tone(SLATE, lit, 1, 6), 255)
    mine = (a != before).any(2) & (a[..., 3] > 0)
    pd = np.pad(mine, 1)
    near = pd[:-2, 1:-1] | pd[2:, 1:-1] | pd[1:-1, :-2] | pd[1:-1, 2:]
    a[near & (a[..., 3] == 0)] = (*LINE, 255)
    return a


def main():
    fr = publish("The Deep Sentinel", sentinel, OUT)
    for v in "NESW":
        print(v, "eye / crystals / pillar offsets over the 8 steps:", [tuple(POS[v, i][k] for k in "hsp") for i in range(1, 9)])
    old = np.array(Image.open(ROOT / ".local/review/pl4/samples/deep/E_0.png").convert("RGBA"))
    print("east standing vs the approved picture: %d of 4096 pixels differ" % int((old != fr["E", 0]).any(2).sum()))


if __name__ == "__main__":
    main()
