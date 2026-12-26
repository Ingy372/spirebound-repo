#!/usr/bin/env python3
"""A bolder pair of shop wings (roadmap SH5), after Jay's answer of 2026-12-26 on the first three ("7/10 ... it just
doesnt feel premium or special enough"): a big silhouette and live light. One pair only, until he answers.

  python art/shop/wings2.py      art/shop/out/wings_aurora/{f_NN.png, film.png, sheet.png}

Aurora wings: seven long blades of light a side, taller than the wearer, that open and close slowly while colour
runs through them from root to tip (ice blue, violet, rose), tips that flare, and motes of light that fall away.
Drawn from nothing; staged on grey behind our Vanguard, not filmed in the game.
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
import fx as F  # noqa: E402
import fx2 as X  # noqa: E402
import motion as M  # noqa: E402

N = 12
BAND = [(120, 236, 255), (110, 160, 255), (176, 120, 255), (255, 130, 214), (255, 200, 236), (120, 236, 255)]
RIM = (30, 22, 86, 255)


def hue(u):
    u = (u % 1.0) * (len(BAND) - 1)
    i = int(u)
    t = u - i
    a, b = BAND[i], BAND[i + 1]
    return tuple(int(a[k] + (b[k] - a[k]) * t) for k in range(3)) + (255,)


def shade(c, k):
    return tuple(int(max(0, min(255, v * k))) for v in c[:3]) + (255,)


def wing(lay, root, f, far=False):
    """A raised wing: an arm of light standing up from the shoulder, long blades at its end and shorter ones hanging
    back from it toward the body; the whole wing lifts and settles and its blades spread and close."""
    beat = math.sin(2 * math.pi * f / N)
    arm_a = math.radians((66 if not far else 88) + 9 * beat)
    reach = 21 if not far else 18
    ax, ay = -math.cos(arm_a), -math.sin(arm_a)
    n = 8
    order = list(range(n))
    for i in order:                                              # i = 0 by the body, n - 1 at the wing's end
        t = i / (n - 1)
        base = (root[0] + ax * reach * t, root[1] + ay * reach * t)
        a = arm_a - math.radians((104 - 92 * t) * (0.86 + 0.14 * beat))     # inner blades hang back and down, outer ones stand
        L = (15 + 21 * t ** 0.8) * (0.85 if far else 1.0)
        dx, dy = -math.cos(a), -math.sin(a)
        px, py = -dy, dx
        tip = (base[0] + dx * L, base[1] + dy * L)
        mid = (base[0] + dx * L * 0.4, base[1] + dy * L * 0.4)
        w = 3.2 if not far else 2.6
        col = hue(i / 10.0 - f / N + (0.35 if far else 0))
        if far:
            col = shade(col, 0.6)
        lay.poly([base, (mid[0] + px * w, mid[1] + py * w), tip, (mid[0] - px * w, mid[1] - py * w)], col)
        lay.poly([base, (mid[0] - px * w, mid[1] - py * w), tip], shade(col, 0.72))                # the shaded half of each blade
        lay.line([(base[0] + dx * 2, base[1] + dy * 2), (base[0] + dx * L * 0.8, base[1] + dy * L * 0.8)], shade(col, 1.5) if far else (255, 255, 255, 255), 1)
        if not far and (i + f) % 4 == 0 and i > 2:
            X.star(lay, tip[0], tip[1], 3, [None, None, col, shade(col, 1.3), (255, 255, 255, 255)])
    lay.line([root, (root[0] + ax * reach, root[1] + ay * reach)], (236, 250, 255, 255) if not far else (150, 170, 220, 255), 3)   # the arm


def aurora():
    st = X.Stage(116, 108, 48, 44)
    root = (st.ox + 37, st.oy + 43)
    rnd = random.Random(14)
    motes = [(rnd.uniform(-40, 4), rnd.uniform(-44, 0), rnd.uniform(0, 1), rnd.random()) for _ in range(12)]
    frames, alone = [], []
    for f in range(N):
        farl, near, front = st.layer(), st.layer(), st.layer()
        wing(farl, (root[0] + 9, root[1] - 4), f, far=True)
        wing(near, root, f)
        for (dx, dy, u0, hv) in motes:                            # motes of light fall away from the blades
            u = (u0 + f / N) % 1.0
            x, y = root[0] + dx - 3 * u, root[1] + dy + u * 30
            c = hue(hv + f / N)
            near.px(x, y, (255, 255, 255, 255) if u < 0.3 else c)
            if u < 0.5:
                near.px(x, y - 1, c)
        back = F.over(farl.rim(RIM).a, near.rim(RIM).a)
        frames.append(F.over(back, st.man()))
        alone.append(back)
    d = M.OUT / "wings_aurora"
    d.mkdir(parents=True, exist_ok=True)
    for i, a in enumerate(alone):
        Image.fromarray(a).save(d / f"f_{i:02d}.png")
    M.film(frames, d / "film.png", 110, z=3, title="Aurora wings (staged on grey)")
    M.strip(frames, d / "sheet.png", z=1, title="Aurora wings")
    return d


if __name__ == "__main__":
    print(aurora())
