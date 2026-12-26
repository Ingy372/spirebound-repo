#!/usr/bin/env python3
"""Live motion on the shop outfits' standing east frames (roadmap SH5; Jay, 2026-12-26: every premium outfit has
"something moving or flashing. lights that rise in brightness and fall, or physical motion").

  python art/shop/outfit_motion.py [name ...]   art/shop/out/<name>_live/{f_NN.png, film.png, sheet.png}

The figure is the rendered east frame, untouched; the motion is drawn over it pixel by pixel, eight frames a loop.
For the sample only: on Jay's yes the same motion is carried to the other views and into the walk.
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
import motion as M  # noqa: E402

N = 8
WHITE = (255, 255, 255, 255)


def load(name):
    p = ROOT / "art" / "shop" / "out" / name / "E_0.png" if name == "starweaver" else ROOT / "art" / "output" / f"shop_{name}" / "frames" / "E_0.png"
    return np.array(Image.open(p).convert("RGBA"))


def twinkle(a, x, y, size, core=WHITE, ray=(214, 230, 255, 255), only_on=False):
    """A star that opens: 0 nothing, 1 a pixel, 2 a plus, 3 a plus with long points."""
    if size <= 0:
        return
    M.put(a, x, y, core)
    if size >= 2:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if not only_on or a[y + dy, x + dx, 3] > 0:
                M.put(a, x + dx, y + dy, ray)
    if size >= 3:
        for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2)):
            if not only_on or a[y + dy, x + dx, 3] > 0:
                M.put(a, x + dx, y + dy, ray)


def ashen_knight():
    base = load("ashen_knight")
    r, g, b = (base[..., i].astype(int) for i in range(3))
    coal = (base[..., 3] > 0) & (r > 170) & (g > 50) & (b < 100) & (r - b > 110)
    rnd = random.Random(2)
    embers = [(rnd.choice([(37, 60), (38, 55), (36, 50), (40, 30), (45, 46), (39, 62)]), rnd.randint(0, 7), rnd.uniform(-0.9, -0.2)) for _ in range(9)]
    frames = []
    for f in range(N):
        a = base.copy()
        k = 0.5 + 0.5 * math.sin(2 * math.pi * f / N)             # the coals breathe: banked, then white-hot
        for y, x in zip(*np.nonzero(coal)):
            wave = 0.5 + 0.5 * math.sin(2 * math.pi * (f / N - (x + y) / 40.0))   # and the heat runs along the seams
            t = 0.55 * k + 0.45 * wave
            c = base[y, x, :3].astype(float)
            dim, hot = c * np.array([0.72, 0.42, 0.35]), np.minimum(255, c + np.array([40, 110, 120]))
            a[y, x, :3] = (dim + (hot - dim) * t).astype(np.uint8)
        M.flame(a, 40, 28, f, 1, big=1)                           # the helm's crest burns
        for (x0, y0), start, vx in embers:                        # sparks lift off the cloak's hem and the seams
            t = (f - start) % N
            if t < 6:
                x, y = round(x0 + vx * t), y0 - 2 * t - 1
                M.put(a, x, y, M.FIRE[0] if t < 2 else M.FIRE[2] if t < 4 else M.FIRE[3])
                if t < 2:
                    M.put(a, x, y + 1, M.FIRE[2])
        frames.append(a)
    return M.write("ashen_knight_live", frames, "The Ashen Knight (tougher): coals that breathe", 120)


def frostpelt_hunter():
    base = load("frostpelt_hunter")
    rnd = random.Random(6)
    flakes = [(rnd.uniform(22, 58), rnd.uniform(0, 1), rnd.uniform(0, 6.3), rnd.randint(0, 1)) for _ in range(9)]
    MIST = [(236, 244, 252, 255), (200, 216, 236, 255), (160, 180, 208, 255)]
    frames = []
    for f in range(N):
        a = base.copy()
        t = f                                                     # his breath smokes in the cold: a puff that swells, drifts and thins
        if t < 6:
            cx, cy = 45 + t, 38 - t
            r_ = (1, 2, 2, 3, 3, 2)[t]
            for dy in range(-r_, r_ + 1):
                for dx in range(-r_ - 1, r_ + 2):
                    if (dx / (r_ + 1.0)) ** 2 + (dy / (r_ + 0.2)) ** 2 <= 1 and a[cy + dy, cx + dx, 3] == 0:
                        thin = t >= 4 and (dx + dy + t) % 2 == 0
                        if not thin:
                            M.put(a, cx + dx, cy + dy, MIST[0] if dy < 0 and t < 3 else MIST[1] if t < 5 else MIST[2])
        twinkle(a, 61, 45, (0, 1, 2, 3, 2, 1, 0, 0)[f], ray=(170, 220, 255, 255))      # frost glints on the spear head
        twinkle(a, 39, 45, (0, 0, 0, 1, 2, 1, 0, 0)[f], only_on=True)                  # and on the furs
        twinkle(a, 50, 58, (2, 1, 0, 0, 0, 0, 1, 2)[f], only_on=True)
        for (x0, u0, ph, big) in flakes:                          # snow blows off him
            u = (u0 + f / N) % 1.0
            x, y = round(x0 - 8 * u + 1.5 * math.sin(ph + u * 6)), round(16 + u * 40)
            if a[y, x, 3] == 0:
                M.put(a, x, y, WHITE)
                if big and a[y, x + 1, 3] == 0:
                    M.put(a, x + 1, y, (214, 228, 250, 255)); M.put(a, x, y + 1, (214, 228, 250, 255))
        frames.append(a)
    return M.write("frostpelt_hunter_live", frames, "The Frostpelt Hunter (tougher): breath and blown snow", 130)


def gilded_duelist():
    base = load("gilded_duelist")
    blade = [(51, 47), (52, 47), (53, 46), (54, 46), (55, 46), (56, 45), (57, 45), (58, 45), (59, 45), (60, 44), (61, 44)]
    gold = [(34, 46), (36, 45), (33, 48), (54, 51), (48, 60), (44, 58)]
    frames = []
    for f in range(N):
        a = base.copy()
        if f < 6:                                                 # light runs up the rapier and flares at its point
            i = f * 2
            for k, col in ((0, WHITE), (1, WHITE), (-1, (220, 236, 255, 255))):
                if 0 <= i + k < len(blade):
                    x, y = blade[i + k]
                    M.put(a, x, y, col); M.put(a, x, y - 1, (220, 236, 255, 255) if k >= 0 else a[y - 1, x])
        twinkle(a, 61, 44, (0, 0, 0, 0, 1, 3, 2, 1)[f])
        for i, (x, y) in enumerate(gold):                         # the gold catches the light, one piece after another
            twinkle(a, x, y, (0, 1, 2, 1, 0, 0, 0, 0)[(f + i * 3) % N], core=(255, 255, 236, 255), ray=(255, 232, 140, 255), only_on=True)
        sway = (0, 0, 1, 1, 1, 0, 0, 0)[f]                        # the ribbon on his queue lifts in the air
        if sway:
            for x, y in ((26, 37), (25, 38), (26, 39)):
                if a[y, x, 3] == 0:
                    M.put(a, x, y, (30, 110, 120, 255) if (x + y) % 2 else (60, 170, 170, 255))
        frames.append(a)
    return M.write("gilded_duelist_live", frames, "The Gilded Duelist (cooler): steel and gold that flash", 120)


def starweaver():
    base = load("starweaver")
    stars = [(35, 47), (40, 51), (35, 55), (40, 59), (47, 56), (52, 54), (55, 58)]
    rnd = random.Random(9)
    dust = [(rnd.uniform(24, 34), rnd.uniform(0, 1), rnd.uniform(0, 6.3)) for _ in range(7)]
    HALO = (255, 244, 190, 255)
    frames = []
    for f in range(N):
        a = base.copy()
        for i, (x, y) in enumerate(stars):                        # the constellations light star by star, then all together
            s = (1, 2, 3, 2)[(f - i) % 4] if f < 6 else 3
            twinkle(a, x, y, s, ray=(190, 212, 255, 255), only_on=True)
        if f in (2, 3, 4):                                        # the moon on her brow swells with light
            ys, xs = np.nonzero((base[..., 0] > 240) & (base[..., 1] > 240) & (base[..., 2] > 200) & (np.indices(base.shape[:2])[0] < 32))
            for y, x in zip(ys, xs):
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if a[y + dy, x + dx, 3] == 0 or tuple(a[y + dy, x + dx][:3]) == (16, 12, 24):
                        if a[y + dy, x + dx, 3] == 0 and (x + dx + y + dy + f) % 2 == 0:
                            M.put(a, x + dx, y + dy, HALO)
        s = (1, 2, 3, 3, 2, 1, 1, 2)[f]                           # the star in her hand turns and flares
        twinkle(a, 47, 49, s + 0, ray=(255, 255, 255, 255) if f % 2 else (200, 220, 255, 255))
        if s == 3:
            for dx, dy in ((1, 1), (-1, -1), (1, -1), (-1, 1)):
                M.put(a, 47 + dx, 49 + dy, (200, 220, 255, 255))
        for (x0, u0, ph) in dust:                                 # stardust sifts from the star-cloth
            u = (u0 + f / N) % 1.0
            x, y = round(x0 - 5 * u + math.sin(ph + u * 6)), round(42 + u * 20)
            if a[y, x, 3] == 0:
                M.put(a, x, y, WHITE if u < 0.5 else (170, 196, 255, 255))
        frames.append(a)
    return M.write("starweaver_live", frames, "The Starweaver (pretty): stars that light in turn", 140)


ALL = {"ashen_knight": ashen_knight, "frostpelt_hunter": frostpelt_hunter, "gilded_duelist": gilded_duelist, "starweaver": starweaver}

if __name__ == "__main__":
    for k in (sys.argv[1:] or list(ALL)):
        print(ALL[k]())
