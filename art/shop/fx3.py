#!/usr/bin/env python3
"""The Spire Shop's effects, third round, after Jay's answers of 2026-12-26, 18:05 (art/JAY_SAID.md).

  python art/shop/fx3.py [name ...]    builds art/shop/out/fx3_<name>/ : f_NN.png (the effect alone), film.png (the
                                        loop staged on our Vanguard: game size, twice, large) and sheet.png (frames)

New ideas where he said the old one would not sell (storm footprints, a slow golden pillar, a sunwheel under the
feet, a phoenix feather circling), and his changes to the rest (petals lower and fewer, ice that closes over the
footprint and melts, spirit wisps with a head and a tail, snow drawn in to one tile).

Rule for all of them (Jay): an aura sheds nothing over the ground, which belongs to a trail or footprints.
Drawn from nothing: no Tibia picture is read. The films are STAGED on plain grey, not filmed in the game.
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

pal = F.pal
LIGHT, COOL, EMB, SNOW, VOLT, PETAL = X.LIGHT, X.COOL, X.EMB, X.SNOW, X.VOLT, X.PETAL
SPIRIT = pal("1e5a6e 46b4c0 9cecea e2fff8 ffffff")
SCORCH = pal("16141e 2a2638 443c58 6a5cf0 d8f6ff")
WET = pal("3c4c6a 566a8c 7a94b8 a8c4ee e0f6ff")


def hsh(x, y, s=0):
    return ((int(x) * 73856093) ^ (int(y) * 19349663) ^ (s * 83492791)) % 1000 / 1000.0


def ellipse(lay, cx, cy, rx, ry, c, a0=0.0, a1=2 * math.pi, skip=None):
    steps = max(24, int(rx * 7))
    for i in range(steps + 1):
        t = a0 + (a1 - a0) * i / steps
        if skip and skip(t):
            continue
        lay.px(cx + rx * math.cos(t), cy + ry * math.sin(t), c)


# ---------------------------------------------------------------- trails: footprints, laid where each foot comes down
def steps(st, f, ages=3):
    """Every footprint in sight this frame: (x, y, age in frames, which foot). The walker stays put and the ground
    runs left 4 px a frame; a foot comes down every fourth frame, near foot and far foot in turn."""
    fx_, fy = st.feet
    out = []
    for born, foot in ((0, 0), (4, 1)):
        for j in range(ages):
            age = (f - born) % 8 + 8 * j
            out.append((fx_ - 6 - 4.0 * age, fy + (1 if foot == 0 else -4), age, foot))
    return sorted(out, key=lambda s: -s[2])


def trail_storm(n=8):
    """A storm underfoot: a short bright fork jumps from the last footprint to the new one, and each print is left
    as a scorch whose glowing cracks cool and fade."""
    st = X.trail_stage()
    frames, alone = [], []
    for f in range(n):
        back, front = st.layer(), st.layer()
        for (x, y, age, foot) in steps(st, f):
            if age > 15:
                continue
            thin = age >= 11                                       # the scorch itself: dark, then breaking up
            for dy in range(-2, 3):
                for dx in range(-5, 6):
                    e = (dx / 5.0) ** 2 + (dy / 2.2) ** 2
                    if e <= 1 and not (thin and (dx + dy + age) % 2) and not (age >= 14 and hsh(dx, dy) < 0.5):
                        back.px(x + dx, y + dy, SCORCH[0] if e < 0.45 else SCORCH[1] if (dx + dy) % 2 or e < 0.8 else SCORCH[2])
            cracks = ((-3, 0), (-2, -1), (-1, 0), (0, 0), (1, 1), (2, 0), (3, -1), (0, -1), (-1, 1))
            if age < 9:                                            # cracks of light in it, white-hot, then blue, then gone
                for i, (dx, dy) in enumerate(cracks):
                    if age < 3 or (age < 6 and i % 2 == 0) or (i % 3 == 0):
                        back.px(x + dx, y + dy, VOLT[4] if age < 2 else VOLT[2] if age < 4 else VOLT[1] if age < 7 else VOLT[0])
            if age < 6:                                            # a ring of light round the young scorch
                ellipse(back, x, y, 6.5, 3.2, VOLT[2] if age < 3 else VOLT[0], skip=lambda a_, age=age: age >= 3 and int(a_ * 5) % 2 == 0)
            if age <= 2:                                           # the fork, from the print before to this one
                px_, py_ = x - 16, y + (5 if foot == 1 else -5)
                rnd = random.Random(foot * 7 + 3)
                pts = [(px_, py_)]
                for k in range(1, 5):
                    u = k / 5
                    pts.append((px_ + (x - px_) * u + rnd.uniform(-1, 1), py_ + (y - py_) * u + (3 if k % 2 else -3) * (1 if foot else -1)))
                pts.append((x, y))
                if age <= 1:
                    front.line(pts, VOLT[1], 5)
                    front.line(pts, VOLT[2], 3)
                    front.line(pts, VOLT[4], 1)
                    bx, by = pts[2]                                # one side branch
                    front.line([(bx, by), (bx - 3, by - 5), (bx - 7, by - 6)], VOLT[3], 1)
                    X.star(front, x, y - 1, 3, VOLT)
                    bx, by = pts[4]
                    front.line([(bx, by), (bx + 2, by - 6), (bx + 6, by - 9)], VOLT[3], 1)
                    for k in (3, 4, 5, 6):
                        front.px(x + k, y - 1, VOLT[3]); front.px(x - k, y - 1, VOLT[3]); front.px(x, y - 1 - k, VOLT[3])
                else:
                    front.line(pts, VOLT[1], 1)
                    X.star(front, x, y - 1, 2, VOLT)
        man = st.man(f)
        frames.append(F.over(back.a, man, front.a))
        alone.append(F.over(back.a, front.a))
    return frames, alone, 100


SHARDS = [(-4, 4, -1), (-2, 7, 0), (0, 9, 1), (2, 6, 1), (4, 4, 2), (-1, 4, -1), (3, 3, 1)]


def trail_ice(n=8):
    """Ice closes over each footprint as the foot leaves it, stands a while, then sinks to a wet mark and is gone."""
    st = X.trail_stage()
    frames, alone = [], []
    for f in range(n):
        back, front = st.layer(), st.layer()
        for (x, y, age, foot) in steps(st, f):
            if age > 19:
                continue
            lay = front if (foot == 0 or age < 2) else back
            if age >= 14:                                          # the wet mark it leaves
                for dy in range(-1, 2):
                    for dx in range(-4, 5):
                        if (dx / 4.5) ** 2 + (dy / 1.6) ** 2 <= 1 and not (age >= 17 and (dx + dy) % 2) and not (age >= 19 and hsh(dx, dy) < 0.5):
                            back.px(x + dx, y + dy, WET[0] if (dx + dy) % 3 else WET[1])
                if age < 16:
                    back.px(x - 1, y - 1, WET[4])
                continue
            grow = (0.35, 0.7, 1.0)[age] if age < 3 else 1.0 if age < 9 else max(0.0, 1.0 - (age - 8) / 6.0)
            for dy in range(-2, 3):                                # the plate of ice on the ground
                for dx in range(-6, 7):
                    e = (dx / (6.0 * max(grow, 0.5))) ** 2 + (dy / 2.4) ** 2
                    if e <= 1:
                        lay.px(x + dx, y + dy, COOL[3] if e < 0.3 else COOL[2] if (dx - dy) % 3 else COOL[1])
            for (sx, h, lean) in SHARDS:                           # the crystals that close over the foot
                hh = round(h * grow)
                for k in range(hh):
                    u = k / max(hh, 1)
                    wdt = 1 if u > 0.55 else 2
                    for w in range(wdt):
                        cx_ = x + sx + round(lean * u * 2) + w
                        lay.px(cx_, y - k, COOL[4] if w == 0 and u < 0.8 else COOL[3] if w == 0 else COOL[1])
                if hh >= 3:
                    lay.px(x + sx + round(lean * 2), y - hh, COOL[4])
            if age in (2, 3, 5) and grow == 1.0:
                X.star(lay, x + (0, 2, -3)[age % 3], y - 8 + age % 3, 2, COOL)
            if 9 <= age < 14:                                      # melt: drops run off it
                lay.px(x - 5 + age % 3, y + 2, WET[3]); lay.px(x + 4, y + 1 + age % 2, WET[2])
        man = st.man(f)
        frames.append(F.over(back.rim(COOL[0]).a, man, front.rim(COOL[0]).a))
        alone.append(F.over(back.a, front.a))
    return frames, alone, 110


def trail_petals(n=8):
    """Petals let go between waist and knee, about half as many as before, and settle behind the walker."""
    st = X.trail_stage()
    cx, cy = st.chest
    fy = st.feet[1]
    rnd = random.Random(9)
    parts = [(e, rnd.uniform(-8, 6), rnd.uniform(3, 10), rnd.uniform(0.7, 1.2), fy - 5 + rnd.uniform(0, 8), rnd.randint(0, 3), rnd.uniform(0, 6.3)) for e in range(0, 8)]
    parts = [p for i, p in enumerate(parts) if i != 3]             # seven let go in each stride
    frames, alone = [], []
    for f in range(n):
        back, front = st.layer(), st.layer()
        for (e, dx, dy, vy, ground, turn, ph) in parts:
            for age in ((f - e) % 8, (f - e) % 8 + 8):
                x = cx - 12 + dx - 4.0 * age + 2 * math.sin(ph + age * 0.9)
                y = cy + dy + vy * age
                lay = front if ground >= fy else back
                if y < ground:
                    X.petal(lay, x, y, turn + age, PETAL)
                elif age < 15 and not (age >= 13 and e % 2):
                    X.petal(lay, cx - 12 + dx - 4.0 * age, ground, 1, PETAL)
        man = st.man(f)
        frames.append(F.over(back.rim(PETAL[0]).a, man, front.rim(PETAL[0]).a))
        alone.append(F.over(back.a, front.a))
    return frames, alone, 110


# ---------------------------------------------------------------- level-up: a slow golden rise
def feather(lay, x, y, lean, p, size=1.0):
    """A small feather of light, standing, its tip curling to one side."""
    L = round(6 * size)
    for k in range(L):
        u = k / max(L - 1, 1)
        cx_ = x + lean * (u ** 2) * 3
        w = 0 if u > 0.8 or u < 0.15 else 1
        lay.px(cx_, y - k, p[4] if u < 0.7 else p[3])
        if w:
            lay.px(cx_ - 1, y - k, p[3] if k % 2 else p[2])
            lay.px(cx_ + 1, y - k, p[2] if k % 2 else p[3])


def lvl_rise(n=26):
    """Soft light rises from the feet, a ring opens on the ground, feathers of light drift up, a bloom opens overhead."""
    st = X.Stage(96, 116, 22, 50)
    fx_, fy = st.feet
    bx, gy = fx_ - 9, fy - 1                                       # the middle of the figure, on the ground
    top = 14
    rnd = random.Random(12)
    fe = [(rnd.uniform(-13, 13), rnd.randint(4, 12), rnd.uniform(2.6, 3.6), rnd.choice([-1, 1]), rnd.random() < 0.5) for _ in range(6)]
    frames, alone = [], []
    for f in range(n):
        back, front = st.layer(), st.layer()
        fade = max(0.0, (f - (n - 6)) / 6.0)                       # everything thins out over the last frames
        # the ring on the ground: opens slowly, a second one inside it
        for lag, col in ((0, LIGHT[3]), (4, LIGHT[2])):
            t = f - 1 - lag
            if 0 <= t and fade < 0.9:
                r = min(30.0, 3 + 27 * (1 - math.exp(-t / 6.0)))
                ellipse(back, bx, gy, r, r * 0.42, col, skip=(lambda a, t=t: fade > 0 and int(a * 9 + t) % 2 == 0))
                if t < 12:
                    for k in range(8):                              # points of light ride the ring as it opens
                        a = k * math.pi / 4 + t * 0.12
                        back.px(bx + r * math.cos(a), gy + r * 0.42 * math.sin(a), LIGHT[4])
        # the light itself: a soft column, densest low and in the middle, climbing
        h = min(1.0, f / 11.0)
        ytop = gy - (gy - top) * h
        for y in range(int(ytop), gy + 1):
            v = (gy - y) / (gy - top)                               # 0 at the ground, 1 at the top
            half = 15 - 5 * v
            for x in range(int(bx - half), int(bx + half) + 1):
                u = abs(x - bx) / half
                dens = (1 - u ** 1.5) * (0.62 - 0.42 * v) * (1 - fade)
                if y - ytop < 5:
                    dens *= (y - ytop + 1) / 6.0
                if hsh(x, 0, 7) < dens * 1.5 and hsh(x, y + f, 1) < 0.9 or hsh(x, y + f // 2, 1) < dens * 0.35:
                    back.px(x, y, LIGHT[3] if hsh(x, y, 2) < 0.25 * (1 - v) else LIGHT[2] if u < 0.5 else LIGHT[1])
        for i, sx in enumerate((-12, -6, 5, 11)):                  # a few slow threads of brighter light in it
            y0 = gy - ((f * 2.2 + i * 17) % (gy - top))
            if f > 3 and fade < 0.7:
                for k in range(7):
                    if y0 + k >= ytop:
                        (front if i % 2 else back).px(bx + sx, y0 + k, LIGHT[4] if k < 2 else LIGHT[3] if k < 5 else LIGHT[2])
        # feathers of light, drifting up
        for (dx, start, sp, lean, infront) in fe:
            t = f - start
            if t < 0:
                continue
            y = gy - 14 - sp * t
            if y < top + 4 or fade > 0.8:
                continue
            x = bx + dx + 3 * math.sin(t * 0.5 + dx)
            feather(front if infront else back, x, y, lean, LIGHT)
        # the bloom overhead
        t = f - 11
        if t >= 0:
            cx_, cy_ = bx - 6, top + 4
            r = min(9.0, 1.5 + t * 0.9)
            for dy in range(-12, 13):
                for dx in range(-12, 13):
                    d = math.hypot(dx, dy)
                    if d <= r * 0.35:
                        front.px(cx_ + dx, cy_ + dy, LIGHT[4])
                    elif d <= r * 0.7 and hsh(dx, dy, 3) < 0.8 * (1 - fade):
                        front.px(cx_ + dx, cy_ + dy, LIGHT[3])
                    elif d <= r and hsh(dx, dy, 4) < 0.4 * (1 - fade):
                        front.px(cx_ + dx, cy_ + dy, LIGHT[2])
            for k in range(8):                                     # its rays, long and thin
                a = k * math.pi / 4
                L = (r + 5) * (1.0 if k % 2 == 0 else 0.6) * (1 - fade)
                for s in range(int(r * 0.4), int(L)):
                    front.px(cx_ + s * math.cos(a), cy_ + s * math.sin(a), LIGHT[4] if s < L * 0.5 else LIGHT[3] if s < L * 0.8 else LIGHT[2])
        man = st.man()
        frames.append(F.over(back.a, man, front.a))
        alone.append(F.over(back.a, front.a))
    return frames, alone, [110] * (n - 1) + [700]


# ---------------------------------------------------------------- auras
def aura_sunwheel(n=16):
    """A sunwheel on the ground under the feet, turning slowly: thin rims, eight spokes, flame points beyond the rim.
    It is ON the ground and stays under the wearer; it lays nothing down behind them."""
    st = X.aura_stage()
    fx_, fy = st.feet
    cx, cy = fx_ - 9, fy - 2
    RX, RY = 27.0, 11.5
    frames, alone = [], []
    for f in range(n):
        back = st.layer()
        rot = (math.pi / 4) * f / n                                # one spoke's width in a loop: it never jumps
        glow = 0.5 + 0.5 * math.sin(2 * math.pi * f / n)

        def P(r, a):
            return (cx + RX * r * math.cos(a), cy + RY * r * math.sin(a))

        ellipse(back, cx, cy, RX, RY, LIGHT[2])
        ellipse(back, cx, cy, RX * 0.9, RY * 0.9, LIGHT[1], skip=lambda a: int((a - rot) * 16 / math.pi) % 2 == 0)   # a beaded inner line
        ellipse(back, cx, cy, RX * 0.5, RY * 0.5, LIGHT[2])
        ellipse(back, cx, cy, RX * 0.16, RY * 0.16, LIGHT[3])
        for k in range(8):
            a = rot + k * math.pi / 4
            back.line([P(0.16, a), P(0.9, a)], LIGHT[1] if k % 2 else LIGHT[2], 1)
            x, y = P(1.0, a)
            back.px(x, y, LIGHT[4]); back.px(x + 1, y, LIGHT[3]); back.px(x - 1, y, LIGHT[3])
            if k % 2 == 0:                                         # the long points of the sun, each a thin flame
                tip = 1.34 + 0.06 * glow
                back.line([P(1.0, a - 0.07), P(tip, a), P(1.0, a + 0.07)], LIGHT[3], 1)
                back.line([P(1.02, a), P(tip - 0.06, a)], LIGHT[4], 1)
            else:
                back.line([P(1.0, a - 0.04), P(1.16, a), P(1.0, a + 0.04)], LIGHT[2], 1)
            xm, ym = P(0.7, a + math.pi / 8)                        # a small light between each pair of spokes
            back.px(xm, ym, LIGHT[4] if (k + f // 2) % 4 == 0 else LIGHT[2])
            x5, y5 = P(0.5, a)
            back.px(x5, y5, LIGHT[4])
        if glow > 0.6:                                             # the hub brightens and dims
            X.star(back, cx, cy, 2, LIGHT)
        man = st.man()
        frames.append(F.over(back.rim(LIGHT[0]).a, man))
        alone.append(back.a.copy())
    return frames, alone, 120


def phoenix_feather(lay, x, y, tx, ty, f):
    """A feather of fire about 15 px long, its quill leading and its vane streaming behind and a little up."""
    n = math.hypot(tx, ty) or 1.0
    tx, ty = tx / n, ty / n
    nx, ny = -ty, tx
    L = 21
    for s in range(L):
        u = s / (L - 1)
        px_ = x - tx * s
        py_ = y - ty * s - 5.0 * u * u + 0.8 * math.sin(u * 5 + f * 0.8)   # it streams back and lifts, and ripples
        half = 0.4 + 4.6 * math.sin(math.pi * min(1.0, u * 1.15)) ** 0.9 if u < 0.87 else 0.6
        for w in range(-int(round(half)), int(round(half)) + 1):
            if w and (s + abs(w)) % 3 == 0 and abs(w) >= 2:
                continue                                           # gaps between the barbs
            a = abs(w) / max(half, 1.0)
            c = EMB[4] if w == 0 and u < 0.8 else EMB[3] if a < 0.45 else EMB[2] if a < 0.8 else EMB[1]
            lay.px(px_ + nx * w, py_ + ny * w, c)
    ex, ey = x - tx * 14, y - ty * 14 - 5.0 * (14 / 20) ** 2            # the eye of the feather, near its end
    for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
        lay.px(ex + dx, ey + dy, (130, 230, 255, 255))
    lay.px(ex, ey, (255, 255, 255, 255))
    lay.px(x + tx, y + ty, EMB[4]); lay.px(x + 2 * tx, y + 2 * ty, EMB[3])   # the quill's point


def aura_phoenix(n=16):
    """One phoenix feather of fire circles the wearer at waist height, behind them and in front in turn, with its own
    glow and a few sparks that die in the air: none reaches the ground."""
    st = X.Stage(132, 96, 36, 26)
    cx, cy = st.chest[0] - 1, st.chest[1] + 3
    RX, RY = 28.0, 11.0
    frames, alone = [], []
    for f in range(n):
        back, front = st.layer(), st.layer()
        th = 2 * math.pi * f / n
        x, y = cx + RX * math.cos(th), cy + RY * math.sin(th)
        tx, ty = -RX * math.sin(th), RY * math.cos(th)
        lay = front if math.sin(th) > -0.15 else back
        fl = st.layer()
        phoenix_feather(fl, x, y, tx, ty, f)
        fl.rim(EMB[1])
        solid = fl.a[..., 3] > 0                                   # its glow: a broken halo one step further out
        e = np.zeros_like(solid)
        e[1:, :] |= solid[:-1, :]; e[:-1, :] |= solid[1:, :]; e[:, 1:] |= solid[:, :-1]; e[:, :-1] |= solid[:, 1:]
        for yy, xx in zip(*np.nonzero(e & ~solid)):
            if (xx + yy + f) % 2 == 0:
                fl.a[yy, xx] = EMB[0]
        lay.a = F.over(lay.a, fl.a)
        for k, back_by in enumerate((1.25, 1.6, 2.0, 2.45)):       # sparks left in the air behind it
            a = th - back_by * 0.42
            sx, sy = cx + RX * math.cos(a), cy + RY * math.sin(a) - 2 - k * 1.5
            l2 = front if math.sin(a) > -0.15 else back
            if k < 2:
                X.star(l2, sx, sy, 2, EMB)
            else:
                l2.px(sx, sy, EMB[3 - (k - 2)])
        man = st.man()
        frames.append(F.over(back.a, man, front.a))
        alone.append(F.over(back.a, front.a))
    return frames, alone, 100


def spirit(lay, pts, p, f):
    """A small spirit: a round head with two eyes, and a tail that follows the path it has just flown."""
    for i in range(len(pts) - 1, 0, -1):                           # the tail, thinnest at its end
        x, y = pts[i]
        w = 3 if i <= 5 else 2 if i <= 12 else 1
        c = p[3] if i <= 6 else p[2] if i <= 14 else p[1]
        if i >= len(pts) - 2 and (i + f) % 2:
            continue
        for dx in range(w):
            for dy in range(w):
                lay.px(x + dx, y + dy, c)
    x, y = (int(round(v)) for v in pts[0])
    for dy in range(-2, 3):                                        # the head
        for dx in range(-2, 3):
            d = dx * dx + dy * dy
            if d <= 5:
                lay.px(x + dx, y + dy, p[4] if d <= 1 else p[3])
    hx = pts[0][0] - pts[1][0]
    ex = 1 if hx >= 0 else -1                                      # the eyes look the way it flies
    lay.px(x + ex, y - 1, p[0]); lay.px(x + ex, y + 1, p[0])


def aura_spirits(n=24):
    """Spirit wisps (Jay's name): three small spirits, each with a head, a trailing tail and a soft glow, wandering
    round the wearer at different heights. They stay in the air."""
    st = X.aura_stage()
    cx, cy = st.chest[0] - 2, st.chest[1]
    orbits = [(22.0, 7.0, -14, 0.0, 1), (17.0, 6.0, 2, 2.1, 1), (25.0, 8.0, -4, 4.2, -1)]
    frames, alone = [], []
    for f in range(n):
        back, front = st.layer(), st.layer()
        for (rx, ry, dy, ph, way) in orbits:
            def at(th):
                return (cx + rx * math.cos(th), cy + dy + ry * math.sin(th) + 2.5 * math.sin(2 * th + ph))
            th = way * 2 * math.pi * f / n + ph
            pts = [at(th - way * 0.075 * k) for k in range(22)]
            sp = st.layer()
            spirit(sp, pts, SPIRIT, f)
            sp.rim(SPIRIT[1])
            solid = sp.a[..., 3] > 0
            e = np.zeros_like(solid)
            e[1:, :] |= solid[:-1, :]; e[:-1, :] |= solid[1:, :]; e[:, 1:] |= solid[:, :-1]; e[:, :-1] |= solid[:, 1:]
            hx, hy = pts[0]
            for yy, xx in zip(*np.nonzero(e & ~solid)):            # a soft glow, only round the head
                if (xx + yy) % 2 == 0 and math.hypot(xx - hx, yy - hy) < 6:
                    sp.a[yy, xx] = SPIRIT[0]
            lay = front if math.sin(th) > -0.1 else back
            lay.a = F.over(lay.a, sp.a)
        man = st.man()
        frames.append(F.over(back.a, man, front.a))
        alone.append(F.over(back.a, front.a))
    return frames, alone, 100


def aura_snow(n=16):
    """Snow drawn in to one tile round the wearer: it falls from just over the head and is gone by the knees, so
    nothing lies on the ground."""
    st = X.aura_stage()
    fx_, fy = st.feet
    hx, hy = st.head
    mid = (hx + fx_) / 2 - 2
    rnd = random.Random(5)
    fl = [(rnd.uniform(-15, 15), rnd.uniform(0, 1), rnd.choice([1, 1, 2]), rnd.choice([0, 1, 1, 1, 2]), rnd.uniform(0, 6.3), rnd.random() < 0.5) for _ in range(15)]
    top, bottom = hy - 13, fy - 7
    frames, alone = [], []
    for f in range(n):
        back, front = st.layer(), st.layer()
        for (dx, u0, sp, kind, ph, infront) in fl:
            u = (u0 + sp * f / n) % 1.0
            y = top + u * (bottom - top)
            x = mid + dx + 1.5 * math.sin(ph + 2 * math.pi * f / n * sp) + (u - 0.5) * 6      # slanting with the figure
            if abs(x - hx) < 5 and abs(y - hy) < 6:
                continue                                          # never across the face
            lay = front if infront else back
            if u > 0.86:
                lay.px(x, y, SNOW[2])                              # it thins to nothing before the ground
            elif u > 0.72 or u < 0.06:
                X.flake(lay, x, y, 1, SNOW)
            else:
                X.flake(lay, x, y, kind, SNOW)
        if f % 8 < 3:                                              # a glint of frost on the shoulders now and then
            X.star(front, st.chest[0] - 6 + (f // 8) * 9, st.chest[1] - 9, 2, SNOW)
        man = st.man()
        frames.append(F.over(back.rim(SNOW[0]).a, man, front.rim(SNOW[0]).a))
        alone.append(F.over(back.a, front.a))
    return frames, alone, 110


FX = {
    "trail_storm": ("Trail: storm footprints", trail_storm),
    "trail_ice": ("Trail: ice footprints", trail_ice),
    "trail_petals": ("Trail: petals, lower and fewer", trail_petals),
    "lvl_rise": ("Level-up: the golden rise", lvl_rise),
    "aura_sunwheel": ("Aura: the sunwheel", aura_sunwheel),
    "aura_phoenix": ("Aura: the phoenix feather", aura_phoenix),
    "aura_spirits": ("Aura: spirit wisps", aura_spirits),
    "aura_snow": ("Aura: snowfall, drawn in to one tile", aura_snow),
}


def build(key):
    title, fn = FX[key]
    frames, alone, ms = fn()
    d = M.OUT / f"fx3_{key}"
    d.mkdir(parents=True, exist_ok=True)
    for old in d.glob("f_*.png"):
        old.unlink()
    for i, a in enumerate(alone):
        Image.fromarray(a).save(d / f"f_{i:02d}.png")
    big = frames[0].shape[1] > 100
    M.film(frames, d / "film.png", ms, z=3 if big else 4, title=title + " (staged on grey)")
    M.strip(frames, d / "sheet.png", z=1 if big else 2, title=title)
    return d


if __name__ == "__main__":
    for key in (sys.argv[1:] or list(FX)):
        print(build(key))
