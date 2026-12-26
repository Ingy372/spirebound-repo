#!/usr/bin/env python3
"""The Heron King's other three views and his walk, after Jay approved the east picture (2026-12-26). Drawn by hand
in the same flat tones, no Tibia figure under it.

East, standing, is the approved picture, pixel for pixel. The east walk takes that picture apart into bird and legs:
the legs stride (hip fixed, knee bending backward as a bird's does, the foot lifted on the way forward), the bird
rides a pixel lower in the middle of each stride and the head and upper neck thrust a pixel forward on each step, as
a heron's do. West is east mirrored about the feet (he carries nothing, so nothing swaps sides). South and north are
new drawings: the front (both eyes, the beak pointing down at you, the white chest plumes) and the back (grey
shoulders, the wing tips crossed over the tail, the black plume hanging down the neck).

  python art/sketches/ai2_heron_views.py      # -> .local/review/season2/heron_king/frames/<N|E|S|W>_<0..8>.png
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "workbench"))
from pl4_cousins_finish import LINE, spike  # noqa: E402
from hl9_hornguard_human import flat  # noqa: E402
from ai2_heron_king import BEAK, DARK, GREY, LEGS, OUT, REED, WHITE, heron  # noqa: E402


def outline(a):
    op = a[..., 3] > 0
    pd = np.pad(op, 1)
    near = pd[:-2, 1:-1] | pd[2:, 1:-1] | pd[1:-1, :-2] | pd[1:-1, 2:]
    a[near & ~op] = (*LINE, 255)
    return a


def leg(a, hip, phase, side=False):
    """one long thin leg. side=True: seen from the side, the foot swings fore and aft; else it only lifts."""
    swing = math.sin(phase) if phase is not None else 0.0
    lift = max(0.0, math.cos(phase)) * 2.5 if phase is not None else 0.0
    hx, hy = hip
    fx = hx + (round(3.5 * swing) if side else 0)
    fy = 61 - int(round(lift))
    kx, ky = (hx + fx) / 2.0 + (2 if side else 0), (hy + fy) / 2.0 - (1 if lift > 1 else 0)
    for (x0, y0), (x1, y1) in (((hx, hy), (kx, ky)), ((kx, ky), (fx, fy))):
        n = max(1, int(abs(y1 - y0)))
        for i in range(n + 1):
            a[int(round(y0 + (y1 - y0) * i / n)), int(round(x0 + (x1 - x0) * i / n))] = (*LEGS[2], 255)
    if side:
        a[fy + 1, fx - 2:fx + 4] = (*LEGS[1], 255)                    # spread toes
    else:
        a[fy + 1, fx - 2:fx + 3] = (*LEGS[1], 255)
        a[fy, fx - 2] = a[fy, fx + 2] = (*LEGS[1], 255)


def phases(step):
    if step == 0:
        return None, None
    p = 2 * math.pi * (step - 1) / 8.0
    return p, p + math.pi


def east(step):
    if step == 0:
        return heron()
    a = heron()
    line = np.all(a[..., :3] == LINE, -1) & (a[..., 3] > 0)
    legs = (np.all(a[..., :3] == LEGS[2], -1) | np.all(a[..., :3] == LEGS[1], -1)) & (np.mgrid[0:64, 0:64][0] >= 48)
    a[line | legs] = 0
    bob = 1 if step in (3, 7) else 0
    nod = 1 if step in (1, 2, 5, 6) else 0
    b = np.zeros_like(a)
    b[bob:, :] = a[:64 - bob, :] if bob else a
    if nod:                                                           # head and upper neck thrust forward
        top = b[:27 + bob].copy()
        b[:27 + bob] = 0
        b[:27 + bob, 1:] = top[:, :-1]
    p1, p2 = phases(step)
    out = np.zeros_like(a)
    leg(out, (37, 49 + bob), p2, side=True)                           # the far leg first
    leg(out, (43, 48 + bob), p1, side=True)
    m = b[..., 3] > 0
    out[m] = b[m]
    return outline(out)


def crown(a, cx, y):
    for dx, tip in ((-3, (-5, -8)), (0, (0, -10)), (3, (5, -8))):
        spike(a, [(cx + dx, y + 1), (cx + dx + tip[0] * 0.5, y - 4), (cx + tip[0], y + tip[1])], 1.6, 1.0, (REED[2], REED[1], REED[0]))
    a[y:y + 2, cx - 4:cx + 5] = (*BEAK[1], 255)                       # its band
    a[y + 1, cx - 4:cx + 5, :3] = BEAK[0]
    a[y - 10:y - 8, cx - 1:cx + 2] = (112, 72, 36, 255)               # a reed's brown head


def front_back(step, back):
    a = np.zeros((64, 64, 4), np.uint8)
    p1, p2 = phases(step)
    bob = 1 if step in (3, 7) else 0
    sway = {1: -1, 2: -1, 5: 1, 6: 1}.get(step, 0)
    cx = 40
    legs = np.zeros_like(a)
    leg(legs, (cx - 3, 49 + bob), p1 if p1 is not None else None)
    leg(legs, (cx + 3, 49 + bob), p2 if p2 is not None else None)
    o = bob
    c = cx + sway
    flat(a, [(c - 9, 37 + o), (c - 4, 31 + o), (c + 4, 31 + o), (c + 9, 37 + o), (c + 10, 44 + o), (c + 6, 50 + o), (c - 6, 50 + o), (c - 10, 44 + o)],
         GREY, (3, 2, 1))                                             # the body
    for s in (-1, 1):                                                 # the folded wings at his sides
        flat(a, [(c + s * 11, 37 + o), (c + s * 7, 33 + o), (c + s * 6, 48 + o), (c + s * 9, 51 + o), (c + s * 12, 45 + o)], GREY, (2, 1, 0))
    if back:
        flat(a, [(c - 5, 46 + o), (c + 5, 46 + o), (c + 2, 55 + o), (c - 2, 55 + o)], GREY, (1, 0))      # wing tips crossed over the tail
        for x, y in ((c - 4, 38), (c, 37), (c + 4, 38), (c - 2, 42), (c + 2, 42), (c, 46)):
            a[y + o, x, :3] = GREY[3]                                 # feather edges on the back
            a[y + o + 1, x, :3] = GREY[1]
        flat(a, [(c - 2, 33 + o), (c + 3, 33 + o), (c + 2, 20 + o), (c - 2, 20 + o)], WHITE, (2, 1, 0))  # the neck from behind
    else:
        flat(a, [(c - 4, 46 + o), (c - 3, 33 + o), (c + 3, 33 + o), (c + 4, 46 + o), (c, 49 + o)], WHITE, (3, 2, 1))   # the white chest
        for y in range(35, 47):                                       # chest plumes
            a[y + o, c - 1 + (y % 3), :3] = WHITE[1]
        flat(a, [(c - 2, 34 + o), (c + 3, 34 + o), (c + 2, 20 + o), (c - 2, 20 + o)], WHITE, (3, 2, 1))  # the neck
    h = o
    flat(a, [(c - 5, 13 + h), (c, 9 + h), (c + 5, 13 + h), (c + 5, 19 + h), (c, 22 + h), (c - 5, 19 + h)], WHITE, (3, 2, 1) if not back else (2, 1, 0))   # the head
    if back:
        a[11 + h:14 + h, c - 4:c + 5] = (*DARK[0], 255)               # the black cap from behind
        spike(a, [(c, 15 + h), (c + 1, 21 + h), (c, 28 + h)], 2.0, 1.0, (DARK[1], DARK[0], DARK[0]))     # the plume down the neck
    else:
        a[11 + h:13 + h, c - 4:c + 5] = (*DARK[0], 255)               # the black cap
        spike(a, [(c - 4, 12 + h), (c - 8, 14 + h), (c - 11, 18 + h)], 1.6, 1.0, (DARK[1], DARK[0], DARK[0]))   # its plume
        for ex in (c - 4, c + 3):                                     # both eyes
            a[15 + h:17 + h, ex:ex + 2] = (250, 200, 40, 255)
            a[16 + h, ex + (1 if ex < c else 0)] = (*DARK[0], 255)
        spike(a, [(c, 17 + h), (c, 22 + h), (c, 28 + h)], 3.0, 1.0, (BEAK[2], BEAK[1], BEAK[0]))         # the beak, down at you
    crown(a, c, 10 + h)
    m = a[..., 3] > 0
    legs[m] = a[m]
    return outline(legs)


def west(step):
    e = east(step)
    line = np.all(e[..., :3] == LINE, -1)
    m = e[:, ::-1].copy()
    out = np.zeros_like(m)
    xs = np.nonzero((m[..., 3] > 0).any(0))[0]
    sh = min(17, 62 - xs.max())                                       # mirrored about the feet, kept a pixel inside the frame
    out[:, sh:] = m[:, :64 - sh]
    return out


def main():
    fr = OUT / "frames"
    fr.mkdir(parents=True, exist_ok=True)
    ok = np.array_equal(east(0), np.array(Image.open(OUT / "E_0.png").convert("RGBA")))
    print("east standing is the approved picture, pixel for pixel:", ok)
    for step in range(9):
        for v, f in (("E", east(step)), ("W", west(step)), ("S", front_back(step, False)), ("N", front_back(step, True))):
            Image.fromarray(f).save(fr / f"{v}_{step}.png")
    print(fr)


if __name__ == "__main__":
    main()
