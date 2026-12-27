#!/usr/bin/env python3
"""The second pair of shop wings, one east sample (roadmap SH5; night of 2026-12-26). Drawn from nothing: every pixel
is ours. Jay's standard for wings: "i dont think i would pay for this" (the raven, ember and glass pairs, 7/10); the
Aurora pair he approved ("NICE", "this color is what i was going for").

  python art/shop/wings3.py      art/shop/out/wings_night/{f_NN.png, film.png, sheet.png}

Night-sky wings: not blades of light like the Aurora pair but feathered wings in three layers (long primaries, a
shorter row over them, small coverts along the arm), the colour of the sky at night. A band of nebula light (teal,
violet, rose) drifts through the feathers from root to tip, stars inside them light in turn, and a glint runs along
the leading edge. They open and close slowly on the same root pixel of the wearer's back as the Aurora pair, behind
him, and nothing falls from them.
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
import fx as F  # noqa: E402
import fx2 as X  # noqa: E402
import motion as M  # noqa: E402
import wings2 as A  # noqa: E402  (the stage and the root pixels only)

N = 12
NIGHT = (22, 26, 84)
NEB = [(40, 200, 214), (96, 120, 255), (168, 92, 255), (255, 110, 206), (96, 120, 255), (40, 200, 214)]
RIM = (12, 10, 40, 255)
STARS = [None, None, (150, 176, 255, 255), (206, 222, 255, 255), (255, 255, 255, 255)]


def neb(u):
    u = (u % 1.0) * (len(NEB) - 1)
    i = int(u)
    t = u - i
    return tuple(NEB[i][k] + (NEB[i + 1][k] - NEB[i][k]) * t for k in range(3))


def mix(a, b, k):
    return tuple(int(max(0, min(255, a[i] + (b[i] - a[i]) * k))) for i in range(3)) + (255,)


def feather(lay, b0, a, L, w, col, flip, vein):
    dx, dy = -math.cos(a) * flip, -math.sin(a)
    px, py = -dy, dx
    P = lambda s, o: (b0[0] + dx * L * s + px * w * o, b0[1] + dy * L * s + py * w * o)   # noqa: E731
    lay.poly([P(0, 0), P(0.35, 1), P(0.8, 0.85), P(1.0, 0.0), P(0.8, -0.85), P(0.35, -1)], col)          # a rounded vane
    lay.poly([P(0, 0), P(0.35, -flip), P(0.8, -0.85 * flip), P(1.0, 0.0)], A.shade(col, 0.66))          # its shaded half
    lay.line([P(0.08, 0), P(0.86, 0)], vein, 1)                                                          # the shaft
    return P


def wing(lay, root, f, far=False, flip=1, base=24.0, hang=80.0):
    beat = math.sin(2 * math.pi * f / N)
    arm_a = math.radians(base + 7 * beat)
    reach = 11 if not far else 9
    ax, ay = -math.cos(arm_a) * flip, -math.sin(arm_a)
    rnd = random.Random(3 if far else 8)
    dim = 0.6 if far else 1.0
    spots = []
    rows = ((9, 15, 24, 3.6, 0.0), (7, 9, 13, 3.2, 0.5), (6, 4, 6, 2.6, 0.9))      # feathers, shortest, extra length, width, how light
    for r, (n, l0, l1, w, light) in enumerate(rows):
        for i in range(n):
            t = i / (n - 1)
            b0 = (root[0] + ax * reach * t, root[1] + ay * reach * t)
            a = arm_a - math.radians((hang - (hang - 12) * t) * (0.88 + 0.12 * beat))
            L = (l0 + l1 * t ** 0.8) * (0.85 if far else 1.0)
            glow = 0.5 + 0.5 * math.sin(2 * math.pi * (t * 0.8 + r * 0.12 - f / N))       # the nebula band passing this feather
            col = mix(NIGHT, neb(t * 0.7 + r * 0.15 - f / N), (0.22 + 0.5 * glow + 0.12 * light))
            col = A.shade(col, dim * (1.0 + 0.25 * light))
            P = feather(lay, b0, a, L, w * (0.85 if far else 1.0), col, flip, A.shade(col, 1.55))
            if not far and r < 2:
                for _ in range(2 if r == 0 else 1):
                    spots.append((P(rnd.uniform(0.3, 0.85), rnd.uniform(-0.45, 0.45)), rnd.randrange(6)))
    for (x, y), ph in spots:                                      # stars inside the feathers light in turn
        s = (0, 1, 2, 3, 2, 1)[(f + ph) % 6]
        if s == 1:
            lay.px(x, y, STARS[3])
        elif s:
            X.star(lay, x, y, s, STARS)
    arm = [root, (root[0] + ax * reach, root[1] + ay * reach)]
    lay.line(arm, (196, 206, 255, 255) if not far else (96, 108, 190, 255), 2)                 # the leading edge
    if not far:
        g = (f / N) % 1.0                                         # a glint runs along it once a beat
        gx, gy = root[0] + ax * reach * g, root[1] + ay * reach * g
        lay.px(gx, gy, (255, 255, 255, 255)); lay.px(gx + ax, gy + ay, (255, 255, 255, 255))


def night():
    d = M.OUT / "wings_night"
    d.mkdir(parents=True, exist_ok=True)
    for old in d.glob("f_*.png"):
        old.unlink()
    r = A.ROOTS["E"]
    man = np.zeros((A.H_, A.W_, 4), np.uint8)
    man[A.OY:A.OY + 64, A.OX:A.OX + 64] = np.array(Image.open(X.VAN / "E_0.png").convert("RGBA"))
    frames = []
    for f in range(N):
        a, b = F.Layer(A.W_, A.H_), F.Layer(A.W_, A.H_)
        (xy, flip, base) = r["far"]
        wing(a, (A.OX + xy[0], A.OY + xy[1]), f, far=True, flip=flip, base=base)
        (xy, flip, base) = r["near"]
        wing(b, (A.OX + xy[0], A.OY + xy[1]), f, flip=flip, base=base)
        wings = F.over(a.rim(RIM).a, b.rim(RIM).a)
        Image.fromarray(wings[:, :118]).save(d / f"f_{f:02d}.png")
        frames.append(np.ascontiguousarray(F.over(wings, man)[:, :118]))
    M.film(frames, d / "film.png", 110, z=3, title="Night-sky wings, facing east (staged on grey)")
    M.strip(frames, d / "sheet.png", z=1, title="Night-sky wings, facing east")
    Image.fromarray(frames[3]).save(d / "E_still.png")
    return d


if __name__ == "__main__":
    print(night())
