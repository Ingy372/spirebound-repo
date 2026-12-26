#!/usr/bin/env python3
"""The Spire Shop's effects, second round, after Jay's answers of 2026-12-26 (art/JAY_SAID.md, "Premium shop").

  python art/shop/fx2.py [name ...]    builds art/shop/out/fx2_<name>/ : f_NN.png (the effect alone), film.png (the
                                        loop staged on our Vanguard: game size, twice, large) and sheet.png (frames)

Drawn from nothing: no Tibia picture is read. The films are STAGED on plain grey, not filmed in the game.
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
import fx as F  # noqa: E402
import motion as M  # noqa: E402

VAN = ROOT / "art" / "output" / "vanguard" / "frames"
pal = F.pal
GOLD = pal("4a2800 b87408 f4b818 ffe468 fffbd0")
PLAT = pal("46506a 96a2b8 ced6e6 f0f4fa ffffff")
CRYS = pal("145082 3caadc 82dcfa d2f8ff ffffff")
LIGHT = pal("a87a20 f0c850 ffe894 fff8d8 ffffff")
COOL = pal("3a6aa8 7ab4f0 b8e0ff eaf8ff ffffff")


class Stage:
    """A picture bigger than one sprite with the Vanguard standing in it; (ox, oy) is where his 64 x 64 frame sits."""

    def __init__(self, w=64, h=64, ox=0, oy=0, walk=False):
        self.w, self.h, self.ox, self.oy, self.walk = w, h, ox, oy, walk
        self.feet = (52 + ox, 58 + oy)
        self.head = (33 + ox, 35 + oy)
        self.chest = (44 + ox, 46 + oy)

    def layer(self):
        return F.Layer(self.w, self.h)

    def man(self, f=0):
        a = np.zeros((self.h, self.w, 4), np.uint8)
        fr = np.array(Image.open(VAN / (f"E_{1 + f % 8}.png" if self.walk else "E_0.png")).convert("RGBA"))
        a[self.oy:self.oy + 64, self.ox:self.ox + 64] = fr
        return a


def star(lay, x, y, size, p):
    """A twinkle: 1 = one bright pixel, 2 = a small plus, 3 = a four-pointed star."""
    x, y = int(round(x)), int(round(y))
    lay.px(x, y, p[4])
    if size >= 2:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            lay.px(x + dx, y + dy, p[3])
    if size >= 3:
        for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2)):
            lay.px(x + dx, y + dy, p[2])
        for dx, dy in ((1, 1), (-1, -1), (1, -1), (-1, 1)):
            lay.px(x + dx, y + dy, p[2])


def coin(lay, x, y, turn, p):
    """One coin, drawn to read as the game's own money beside it (Jay, 2026-12-26: "make the drawn coins look as close
    to the in game currency as possible") yet ours pixel for pixel: a round coin seen from above and a little from the
    front, so its face is a wide oval with the thick edge showing below it, a dark line round it, lit from the upper
    left, a ring struck in its face. turn 0 = lying, 1 = tumbling three-quarters on, 2 = edge on."""
    x, y = int(round(x)), int(round(y))
    rx, ry = ((3.4, 2.6), (2.3, 2.9), (1.0, 3.0))[turn]
    face, body = set(), set()
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            if (dx / (rx + 0.35)) ** 2 + (dy / (ry + 0.35)) ** 2 <= 1.0:
                face.add((dx, dy))
    edge = {(dx, dy + 1) for (dx, dy) in face} - face if turn == 0 else set()
    body = face | edge
    for (dx, dy) in body:
        for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (dx + ox, dy + oy) not in body:
                lay.px(x + dx + ox, y + dy + oy, p[0])
    for (dx, dy) in edge:
        lay.px(x + dx, y + dy, p[1])
    for (dx, dy) in face:
        d = dx * 0.7 + dy
        ring = turn == 0 and abs((dx / 2.0) ** 2 + (dy / 1.4) ** 2 - 1.0) < 0.38
        c = p[4] if d < -2.2 and dx < 1 else p[3] if d < -0.4 else p[2] if d < 1.6 else p[1]
        if ring:
            c = p[1] if d < 0.6 else p[3]
        lay.px(x + dx, y + dy, c)


# ---------------------------------------------------------------- level-up: coins raining
def rain(kinds, n=22):
    st = Stage(132, 112, 38, 36)
    fx_, fy = st.feet
    rnd = random.Random(31)
    coins = []
    for i in range(140):
        gx = 30 + rnd.random() * 96
        gy = fy - 14 + rnd.random() * 30
        if abs(gx - fx_) < 9 and gy < fy - 2:
            gy = fy + 2 + rnd.random() * 10                       # none comes to rest on the player's body
        coins.append((gx, gy, rnd.randint(0, n - 9), rnd.choice(kinds), rnd.randint(0, 2), rnd.random()))
    frames, alone = [], []
    for f in range(n):
        back, front = st.layer(), st.layer()
        for i, (gx, gy, start, p, ph, r) in enumerate(sorted(coins, key=lambda c: c[1])):
            t = f - start
            if t < 0:
                continue
            fall = 5                                              # frames in the air
            lay = front if gy >= fy - 1 else back
            if t < fall:
                y = gy - (fall - t) * (13 + 3 * r) - (fall - t) ** 1.2
                x = gx - (fall - t) * 1.2                          # they fall a little aslant, like the light
                coin(front if gy >= fy - 6 else back, x, y, (t + ph) % 3, p)
                if t >= 1:                                         # a short streak of light behind a falling coin
                    for k in (1, 2):
                        lay.px(x + 0.6 * k, y - 4 - 3 * k, p[3]); lay.px(x + 0.6 * k, y - 5 - 3 * k, p[2])
            elif f < n - 3 or (i + f) % 2:
                hop = (3, 1)[t - fall] if t - fall < 2 else 0     # one little bounce, then it lies in the heap
                coin(lay, gx, gy - hop, 0 if t - fall >= 2 else 1, p)
                if (i * 7 + f * 3) % 23 == 0 and t - fall >= 2:
                    star(lay, gx - 1, gy - 2, 3 if (i + f) % 2 else 2, p)
            if f >= n - 3 and t >= fall and (i + f) % 2 == 0:
                star(lay, gx, gy, 2, p)                           # the heap goes in twinkles
        man = st.man()
        frames.append(F.over(back.a, man, front.a))
        alone.append(F.over(back.a, front.a))
    return frames, alone, [80] * (n - 1) + [800]


def lvl_rain_gold():
    return rain([GOLD])


def lvl_rain_mix():
    return rain([GOLD, GOLD, GOLD, PLAT, PLAT, CRYS])


# ---------------------------------------------------------------- level-up: the pillar
def lvl_pillar(n=14):
    st = Stage(80, 96, 16, 30)
    fx_, fy = st.feet
    hx, hy = st.head
    ax, ay = hx - fx_, hy - fy                                    # the player's own lean, feet to head
    L = math.hypot(ax, ay)
    ax, ay = ax / L, ay / L
    nx, ny = -ay, ax
    reach = (0.25, 0.9, 1.7, 2.3, 2.3, 2.3, 0, 0, 0, 0, 0, 0, 0, 0)       # how far up the lean the light has climbed (x body length)
    width = (5, 9, 12, 13, 13, 11, 0, 0, 0, 0, 0, 0, 0, 0)
    rnd = random.Random(5)
    bits = [(rnd.uniform(-0.1, 2.2), rnd.uniform(-13, 13), rnd.uniform(0.05, 0.16), rnd.randint(0, 3), rnd.choice([LIGHT, LIGHT, COOL])) for _ in range(46)]
    frames, alone, = [], []
    for f in range(n):
        back, front = st.layer(), st.layer()
        if width[f]:
            R, Wd = reach[f] * L, width[f]
            for y in range(st.h):
                for x in range(st.w):
                    s = (x - fx_) * ax + (y - fy) * ay            # along the lean
                    d = (x - fx_) * nx + (y - fy) * ny            # across it
                    if s < -3 or s > R:
                        continue
                    w = Wd * (1 - max(0, (s - R + 7)) / 7 * 0.75) * (0.9 + 0.1 * math.sin(s * 0.5 - f * 1.9))
                    if s < 0:
                        w *= 1 + s / 4
                    k = abs(d) / max(w, 0.1)
                    if k <= 1:
                        fade = f == 5 and (x * 3 + y * 5 + int(s)) % 3 == 0          # frame 5: it starts to come apart
                        if not fade:
                            front.px(x, y, LIGHT[4] if k < 0.35 else LIGHT[3] if k < 0.62 else LIGHT[2] if k < 0.86 else LIGHT[1])
            back.poly([(fx_ - Wd - 6, fy + 1), (fx_, fy - 4), (fx_ + Wd + 6, fy + 1), (fx_, fy + 6)], LIGHT[2])   # its pool at the feet
            back.poly([(fx_ - Wd, fy + 1), (fx_, fy - 2), (fx_ + Wd, fy + 1), (fx_, fy + 4)], LIGHT[4])
        if f >= 4:                                                # the light breaks into sparks that climb on and go out
            t = f - 4
            for (s0, d0, v, ph, p) in bits:
                s = (s0 + v * t) * L
                d = d0 * (1 + 0.07 * t)
                x, y = fx_ + ax * s + nx * d, fy + ay * s + ny * d
                life = n - 4 - ph
                if t > life:
                    continue
                left = life - t
                size = 3 if left > 5 and (ph + f) % 2 == 0 else 2 if left > 2 else 1
                star(front, x, y, size, p)
        man = st.man()
        frames.append(F.over(back.rim(LIGHT[0]).a, man, front.rim(LIGHT[0]).a if f < 6 else front.a))
        alone.append(F.over(back.a, front.a))
    return frames, alone, [90] * (n - 1) + [800]


# ---------------------------------------------------------------- auras (16 frames, looping round the wearer)
SNOW = pal("6e8cbe a8c4ee d6e6fc f4faff ffffff")
EMB = pal("5a1206 c03c10 f47c20 ffc850 fff4c0")


def aura_stage():
    return Stage(100, 92, 18, 24)


def flake(lay, x, y, kind, p):
    """Snow three ways: 0 a six-armed crystal, 1 a small cross flake, 2 a soft clump."""
    x, y = int(round(x)), int(round(y))
    if kind == 0:
        lay.px(x, y, p[4])
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (-2, 0), (0, 2), (0, -2)):
            lay.px(x + dx, y + dy, p[4] if abs(dx) + abs(dy) == 1 else p[2])
        for dx, dy in ((1, 1), (-1, -1), (1, -1), (-1, 1)):
            lay.px(x + dx, y + dy, p[3])
        for dx, dy in ((2, 2), (-2, -2), (2, -2), (-2, 2), (3, 0), (-3, 0), (0, 3), (0, -3)):
            lay.px(x + dx, y + dy, p[1])
    elif kind == 1:
        lay.px(x, y, p[4])
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            lay.px(x + dx, y + dy, p[3])
    else:
        for dx, dy, t in ((0, 0, 4), (1, 0, 4), (2, 0, 3), (-1, 1, 3), (0, 1, 4), (1, 1, 3), (2, 1, 2), (3, 1, 1), (0, 2, 2), (1, 2, 1), (2, 2, 1)):
            lay.px(x + dx, y + dy, p[t])


def aura_snow(n=16):
    st = aura_stage()
    fx_, fy = st.feet
    rnd = random.Random(3)
    fl = [(rnd.uniform(22, 98), rnd.uniform(0, 1), rnd.choice([1, 1, 2]), rnd.choice([0, 0, 1, 1, 2]), rnd.uniform(0, 6.3), rnd.random() < 0.5) for _ in range(24)]
    heap = [(fx_ - 16, fy + 1), (fx_ - 9, fy + 4), (fx_ - 1, fy + 5), (fx_ + 7, fy + 3), (fx_ + 12, fy - 1), (fx_ - 13, fy - 4), (fx_ + 3, fy - 7)]
    frames, alone = [], []
    top, span = 6, fy + 2 - 6
    for f in range(n):
        back, front = st.layer(), st.layer()
        for i, (hx, hy) in enumerate(heap):                       # snow lying round the feet
            flake(back if hy < fy else front, hx, hy, 2, SNOW)
            if (i * 5 + f) % n < 2:
                star(back if hy < fy else front, hx + 1, hy, 2, SNOW)
        for (x0, u0, sp, kind, ph, infront) in fl:
            u = (u0 + sp * f / n) % 1.0
            y = top + u * span
            x = x0 + 2.5 * math.sin(ph + 2 * math.pi * f / n * sp) - u * 6     # they sway and slant a little
            if abs(x - st.head[0]) < 6 and abs(y - st.head[1]) < 7:
                continue                                          # never across the face
            lay = front if infront else back
            flake(lay, x, y, kind, SNOW)
        man = st.man()
        frames.append(F.over(back.rim(SNOW[0]).a, man, front.rim(SNOW[0]).a))
        alone.append(F.over(back.a, front.a))
    return frames, alone, 110


def aura_embers(n=16):
    st = aura_stage()
    fx_, fy = st.feet
    rnd = random.Random(8)
    ring = [(-17, -3, 0), (-11, -8, 1), (-2, -10, 0), (8, -8, 1), (14, -3, 0), (-13, 4, 1), (-4, 7, 0), (6, 6, 1), (13, 2, 0)]
    sparks = [(rnd.uniform(-16, 16), rnd.uniform(0, 1), rnd.choice([1, 1, 2]), rnd.uniform(0, 6.3), rnd.random() < 0.5) for _ in range(26)]
    frames, alone = [], []
    for f in range(n):
        back, front = st.layer(), st.layer()
        for i, (dx, dy, big) in enumerate(ring):                  # a ring of small live flames on the ground
            lay = back if dy < 0 else front
            M.flame(lay.a, fx_ + dx, fy + dy, f, i, big=big + (3 if dy > 0 else 2))
            M.flame(lay.a, fx_ + dx + 2, fy + dy + 1, f, i + 3, big=big)
            lay.px(fx_ + dx - 1, fy + dy + 1, EMB[1]); lay.px(fx_ + dx, fy + dy + 1, EMB[2]); lay.px(fx_ + dx + 1, fy + dy + 1, EMB[1])
        for (dx, u0, sp, ph, infront) in sparks:                  # embers that climb well over the head, cooling as they go
            u = (u0 + sp * f / n) % 1.0
            y = fy - 4 - u * 62
            x = fx_ + dx + 4 * math.sin(ph + u * 7) - u * 14
            if abs(x - st.head[0]) < 5 and abs(y - st.head[1]) < 6:
                continue
            lay = front if infront else back
            if u < 0.3:
                lay.px(x, y, EMB[4]); lay.px(x + 1, y, EMB[3]); lay.px(x, y + 1, EMB[3]); lay.px(x + 1, y + 1, EMB[2]); lay.px(x, y - 1, EMB[2])
            elif u < 0.65:
                lay.px(x, y, EMB[3]); lay.px(x + 1, y, EMB[2]); lay.px(x, y + 1, EMB[2])
            elif u < 0.9:
                lay.px(x, y, EMB[2]); lay.px(x, y + 1, EMB[1])
            else:
                lay.px(x, y, EMB[1])
        man = st.man()
        frames.append(F.over(back.a, man, front.a))
        alone.append(F.over(back.a, front.a))
    return frames, alone, 100


def aura_gold(n=16):
    st = aura_stage()
    fx_, fy = st.feet
    spots = [(-20, -30, 0), (10, -34, 5), (-27, -8, 9), (16, -14, 2), (-12, 6, 12), (12, 4, 7), (-4, -44, 14), (-24, -22, 4),
             (20, -26, 10), (-32, -34, 6), (4, -20, 13), (-16, -46, 3), (22, -4, 15), (-30, 2, 1)]
    rnd = random.Random(12)
    dust = [(rnd.uniform(-18, 16), rnd.uniform(0, 1), rnd.uniform(0, 6.3)) for _ in range(10)]
    frames, alone = [], []
    for f in range(n):
        back, front = st.layer(), st.layer()
        swell = 0.5 + 0.5 * math.sin(2 * math.pi * f / n)         # the light at the feet rises and falls
        rx, ry = 13 + 6 * swell, 5 + 2.5 * swell
        for y in range(int(fy - ry) - 1, int(fy + ry) + 2):
            for x in range(int(fx_ - rx) - 1, int(fx_ + rx) + 2):
                e = ((x - fx_) / rx) ** 2 + ((y - fy) / ry) ** 2
                if e <= 1:
                    if e < 0.25 * swell:
                        back.px(x, y, GOLD[4])
                    elif e < 0.5:
                        back.px(x, y, GOLD[3])
                    elif e < 0.8 or (x + y) % 2 == 0:
                        back.px(x, y, GOLD[2])
        for i, (dx, dy, beat) in enumerate(spots):                # glints that bloom and close, each on its own beat
            t = (f - beat) % n
            size = (1, 2, 3, 3, 2, 1)[t] if t < 6 else 0
            if size:
                star(front if i % 2 else back, fx_ + dx, fy + dy, size, GOLD)
        for (dx, u0, ph) in dust:                                 # fine gold dust lifting
            u = (u0 + f / n) % 1.0
            x, y = fx_ + dx + 2 * math.sin(ph + u * 6) - u * 10, fy - u * 50
            if abs(x - st.head[0]) < 5 and abs(y - st.head[1]) < 6:
                continue
            (front if u < 0.5 else back).px(x, y, GOLD[3] if u < 0.7 else GOLD[2])
        man = st.man()
        frames.append(F.over(back.a, man, front.a))
        alone.append(F.over(back.a, front.a))
    return frames, alone, 110


def orb(lay, x, y, r, p):
    """A soft light: a white heart, a pale body, and a thin halo broken like mist."""
    x, y = int(round(x)), int(round(y))
    for dy in range(-r - 2, r + 3):
        for dx in range(-r - 2, r + 3):
            d = math.hypot(dx, dy)
            if d <= r * 0.45:
                lay.px(x + dx, y + dy, p[4])
            elif d <= r * 0.8:
                lay.px(x + dx, y + dy, p[3])
            elif d <= r + 0.2:
                lay.px(x + dx, y + dy, p[2])
            elif d <= r + 1.6 and (x + dx + y + dy) % 2 == 0:
                lay.px(x + dx, y + dy, p[1])


def aura_wisps(n=24):
    st = aura_stage()
    fx_, fy = st.feet
    cx, cy = st.chest
    paths = [(0.0, 22, 9, -6, COOL), (0.33, 19, 7, -22, LIGHT), (0.62, 24, 10, 6, COOL), (0.85, 15, 6, -36, LIGHT)]
    frames, alone = [], []
    for f in range(n):
        back, front = st.layer(), st.layer()
        for i, (u0, rx, ry, lift, p) in enumerate(paths):         # four slow lights, each on its own wide lazy round
            g = 2 * math.pi * (u0 + f / n)
            x = cx + rx * math.cos(g)
            y = cy + lift + 12 + ry * math.sin(g) + 2.5 * math.sin(2 * g + i)
            lay = front if math.sin(g) > 0 else back
            for k in (3, 2, 1):                                   # a short fading tail
                gg = g - 0.16 * k
                tx, ty = cx + rx * math.cos(gg), cy + lift + 12 + ry * math.sin(gg) + 2.5 * math.sin(2 * gg + i)
                lay.px(tx, ty, p[3 - k if k < 3 else 1]); lay.px(tx + 1, ty, p[1])
            breathe = 0.5 + 0.5 * math.sin(2 * math.pi * (f / n * 2 + u0))   # each light swells and dims
            orb(lay, x, y, 2 if breathe < 0.45 else 3, p)
            if breathe > 0.85:
                star(lay, x, y, 3, p)
        man = st.man()
        frames.append(F.over(back.a, man, front.a))
        alone.append(F.over(back.a, front.a))
    return frames, alone, 110


# ---------------------------------------------------------------- trails (fall through the air behind a walking player)
VOLT = pal("3a2a9a 6a5cf0 7ad0ff d8f6ff ffffff")
PETAL = pal("8a2450 d2508c ff8cba ffc4dc ffffff")
SHAPES = [
    [".44.3", "44333", "43332", ".3322", "..221", "...1."],   # a petal seen flat: round and notched at the top, pointed at the stem
    ["..33.", ".4332", "43321", ".221."],                   # lying over
    [".4.", "433", ".32", ".22", "..1"],                    # nearly edge on
    ["...3.", ".3332", "44321", ".4321", "..21."],          # the other way up
]


def petal(lay, x, y, turn, p):
    x, y = int(round(x)), int(round(y))
    for j, row in enumerate(SHAPES[turn % 4]):
        for i, ch in enumerate(row):
            if ch != ".":
                lay.px(x + i, y + j, p[int(ch)])


def trail_stage():
    return Stage(132, 96, 68, 22, walk=True)


def trail_sparks(n=8):
    st = trail_stage()
    cx, cy = st.chest
    fy = st.feet[1]
    rnd = random.Random(21)
    parts = [(e, rnd.uniform(-6, 6), rnd.uniform(-16, 12), rnd.uniform(-1.2, 0.6), rnd.randint(8, 15), rnd.randint(0, 1)) for e in range(8) for _ in range(3)]
    frames, alone = [], []
    for f in range(n):
        back, front = st.layer(), st.layer()
        for (e, dx, dy, vy, life, infront) in parts:
            for age in ((f - e) % 8, (f - e) % 8 + 8):
                if age >= life:
                    continue
                x = cx - 20 + dx - 4.0 * age                       # left behind as the player walks on
                y = cy + dy + vy * age + 0.06 * age * age
                lay = front if infront else back
                u = age / life
                if u < 0.25:
                    star(lay, x, y, 3, VOLT)
                    for k in (3, 4):                               # a white flash with long points when it is born
                        lay.px(x + k, y, VOLT[3]); lay.px(x - k, y, VOLT[3]); lay.px(x, y - k, VOLT[3]); lay.px(x, y + k, VOLT[3])
                elif u < 0.55:
                    star(lay, x, y, 3 if (age + e) % 2 else 2, VOLT)
                elif u < 0.8:
                    star(lay, x, y, 2, [VOLT[0], VOLT[0], VOLT[1], VOLT[2], VOLT[3]])
                else:
                    lay.px(x, y, VOLT[1])
                if age in (1, 2) and e % 2 == 0:                    # a crackle of lightning between young sparks
                    zx, zy = x, y
                    for k in range(4):
                        nx_, ny_ = zx - 3, zy + (3 if k % 2 else -3)
                        lay.line([(zx, zy), (nx_, ny_)], VOLT[3], 1)
                        zx, zy = nx_, ny_
        man = st.man(f)
        frames.append(F.over(back.a, man, front.a))
        alone.append(F.over(back.a, front.a))
    return frames, alone, 100


def trail_petals(n=8):
    st = trail_stage()
    cx, cy = st.chest
    fy = st.feet[1]
    rnd = random.Random(4)
    parts = [(e, rnd.uniform(-10, 8), rnd.uniform(-42, 4), rnd.uniform(1.6, 2.8), fy - 6 + rnd.uniform(0, 12), rnd.randint(0, 3), rnd.uniform(0, 6.3)) for e in range(8) for _ in range(2)]
    frames, alone = [], []
    for f in range(n):
        back, front = st.layer(), st.layer()
        for (e, dx, dy, vy, ground, turn, ph) in parts:
            for age in ((f - e) % 8, (f - e) % 8 + 8, (f - e) % 8 + 16):
                x = cx - 14 + dx - 4.0 * age + 3 * math.sin(ph + age * 0.9)      # it rocks from side to side as it falls
                y = cy + dy + vy * age
                lay = front if ground >= fy else back
                if y < ground:
                    petal(lay, x, y, turn + age, PETAL)
                elif age < 18:
                    petal(lay, cx - 14 + dx - 4.0 * age, ground, 1, PETAL)          # come to rest on the ground, lying flat
        man = st.man(f)
        frames.append(F.over(back.rim(PETAL[0]).a, man, front.rim(PETAL[0]).a))
        alone.append(F.over(back.a, front.a))
    return frames, alone, 110


# ---------------------------------------------------------------- finishers, shown on a monster dying
BOAR = ROOT / "art" / "output" / "boar" / "frames" / "E_0.png"        # our own boar (built here on our own model)


def finisher(key, n=8):
    """Two beats of the boar standing, the killing blow, then the finisher over the place it stood while it goes."""
    W, H = 96, 96
    boar = np.array(Image.open(BOAR).convert("RGBA"))
    ys, xs = np.nonzero(boar[..., 3])
    bx, by = (xs.min() + xs.max()) // 2, (ys.min() + ys.max()) // 2
    ox, oy = 48 - bx, 54 - by                                     # the boar's middle sits at (48, 54)
    ex, ey = 48 - F.C[0], 54 - F.C[1]                             # and the effect's own middle on it

    def place(a, x, y):
        out = np.zeros((H, W, 4), np.uint8)
        im = Image.fromarray(out)
        im.alpha_composite(Image.fromarray(a), (x, y))
        return np.array(im)

    stand = place(boar, ox, oy)
    white = stand.copy()
    white[stand[..., 3] > 0] = (255, 255, 255, 255)
    frames, alone = [stand, stand, stand], []
    hit = F.Layer(W, H)
    star(hit, 48, 50, 3, LIGHT)
    frames.append(F.over(white, hit.a))                            # the killing blow
    for f in range(n):
        fx_ = place(getattr(F, key)(f, n), ex, ey)
        body = stand.copy()
        if f == 0:
            body[stand[..., 3] > 0] = (255, 255, 255, 255)
        elif f in (1, 2):                                          # the body breaks up and is gone
            yy, xx = np.indices(body.shape[:2])
            body[(xx + yy * (2 if f == 2 else 1)) % (2 if f == 1 else 3) != 0] = (0, 0, 0, 0)
        else:
            body[:] = 0
        frames.append(F.over(body, fx_))
        alone.append(fx_)
    frames += [np.zeros((H, W, 4), np.uint8)] * 2
    return frames, alone, [260, 260, 260, 90] + [110] * n + [300, 700]


FX = {
    "lvl_rain_mix": ("Level-up: it rains gold, platinum and crystal", lvl_rain_mix),
    "lvl_pillar": ("Level-up: a pillar of light", lvl_pillar),
    "aura_snow": ("Aura: falling snow", aura_snow),
    "aura_embers": ("Aura: a ring of fire", aura_embers),
    "aura_gold": ("Aura: gold light", aura_gold),
    "aura_wisps": ("Aura: wandering lights", aura_wisps),
    "trail_sparks": ("Trail: a wake of lightning sparks", trail_sparks),
    "trail_petals": ("Trail: falling petals", trail_petals),
    "fin_glass": ("Finisher: shattering glass, on a boar dying", lambda: finisher("fin_glass")),
    "fin_bolt": ("Finisher: a lightning fork, on a boar dying", lambda: finisher("fin_bolt")),
    "fin_petals": ("Finisher: a bloom of petals, on a boar dying", lambda: finisher("fin_petals")),
}


def build(key):
    title, fn = FX[key]
    frames, alone, ms = fn()
    d = M.OUT / f"fx2_{key}"
    d.mkdir(parents=True, exist_ok=True)
    for old in d.glob("f_*.png"):
        old.unlink()
    for i, a in enumerate(alone):
        Image.fromarray(a).save(d / f"f_{i:02d}.png")
    M.film(frames, d / "film.png", ms, z=3 if frames[0].shape[1] > 100 else 4, title=title + " (staged on grey)")
    M.strip(frames, d / "sheet.png", z=1 if frames[0].shape[1] > 100 else 2, title=title)
    return d


if __name__ == "__main__":
    for key in (sys.argv[1:] or list(FX)):
        print(build(key))
