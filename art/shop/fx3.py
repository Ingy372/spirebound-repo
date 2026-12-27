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
# Jay, 2026-12-26, on the ice footprints: "love the effect, keep it the way it is. but match up the foot step and
# inital foot print happening a bit better maybe. something about the start of it looks off." Measured on the
# Vanguard's east walk: his near foot comes down in walk frame 5 at about (59, 62) of his picture and his far foot in
# frame 1 at about (60, 56). The prints were born twelve pixels behind those places and half a stride out of time.
# LANDED puts each print where and when its foot lands; only the ice trail uses it (the storm trail is approved as it is).
LANDED = ((4, 0, 7, 4), (0, 1, 8, -2))                              # (walk frame it is born in, foot, dx, dy from st.feet)


def steps(st, f, ages=3, landed=None):
    if landed:
        fx_, fy = st.feet
        out = []
        for born, foot, dx, dy in landed:
            for j in range(ages):
                age = (f - born) % 8 + 8 * j
                out.append((fx_ + dx - 4.0 * age, fy + dy, age, foot))
        return sorted(out, key=lambda s: -s[2])
    return _steps_old(st, f, ages)


def _steps_old(st, f, ages=3):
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
    st = X.Stage(144, 96, 68, 22, walk=True)
    frames, alone = [], []
    for f in range(n):
        back, front = st.layer(), st.layer()
        for (x, y, age, foot) in steps(st, f, landed=LANDED):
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


SAKURA = X.pal("a8506e e48cac ffc0d6 ffe2ec ffffff")                # cherry blossom: paler and softer than the rose petals


SAKURA_FAR = X.pal("b87890 c890a4 dca8ba ecc4d2 f6dce6")           # the same blossom a tone dimmer: the fainter second line


def trail_petals(n=8):
    """Jay, 2026-12-26: "make it a bit more feminine or maybe like samurai feeling. i dont like the big cluster of
    flowers, gap, then big cluster." Cherry blossom drifting off a walker in a garden: one petal let go in every second frame,
    so the flow is even and thin with no bunch and no gap; each drifts back on a slow sway, falling gently, turns as it
    goes, lies on the path a while and is gone. Pale blossom pink, not rose."""
    st = X.trail_stage()
    cx, cy = st.chest
    fy = st.feet[1]
    frames, alone = [], []
    for f in range(n):
        back, front = st.layer(), st.layer()
        for e in (0, 2, 4, 6):                                     # the petal let go in frame e of each stride (8 px apart)
            start = cy - 2 + (0, 5, 2, 7)[e // 2]                  # let go a little higher, a little lower, in turn
            ground = fy - 4 + (0, 6, 3, 8)[e // 2]                        # they come to rest spread evenly across the path
            for age in ((f - e) % 8, (f - e) % 8 + 8, (f - e) % 8 + 16):
                x = cx - 11 - 4.0 * age + 3.0 * math.sin(e * 0.8 + age * 0.55)
                y = start + 0.85 * age + 1.2 * math.sin(e * 1.7 + age * 0.4)
                lay = front if ground >= fy else back
                if y < ground:
                    X.petal(lay, x, y, e + age // 2, SAKURA)        # turning slowly as it drifts
                elif age < 22 and not (age >= 19 and (e + age) % 2):
                    X.petal(lay, cx - 11 - 4.0 * age, ground, 1, SAKURA)
        # Jay, 2026-12-26: "approve. i also want your recommendation applied." The second, fainter line: one more petal
        # between each pair of the first line, a tone dimmer and with no dark edge, drifting a little higher and
        # further back, so the flow is richer but still thin and still has no bunch and no gap.
        far = st.layer()
        for e in (1, 3, 5, 7):
            start = cy - 6 + (3, 0, 5, 2)[e // 2]
            ground = fy - 7 + (2, 5, 0, 4)[e // 2]
            for age in ((f - e) % 8, (f - e) % 8 + 8, (f - e) % 8 + 16):
                x = cx - 13 - 4.0 * age + 3.5 * math.sin(e * 1.1 + age * 0.5)
                y = start + 0.8 * age + 1.4 * math.sin(e * 0.9 + age * 0.45)
                if y < ground:
                    X.petal(far, x, y, e + age // 2, SAKURA_FAR)
                elif age < 20 and not (age >= 17 and (e + age) % 2):
                    X.petal(far, cx - 13 - 4.0 * age, ground, 1, SAKURA_FAR)
        man = st.man(f)
        frames.append(F.over(far.a, back.rim(SAKURA[0]).a, man, front.rim(SAKURA[0]).a))
        alone.append(F.over(far.a, back.a, front.a))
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


def lvl_rise(n=22):
    """The last try (Jay, 2026-12-26: "its still weak. maybe this idea might not work. try one more time to clean it
    up"). The noisy thread column is gone. Now: a round ring snaps open on his tile, ONE clean solid beam of light
    shoots up through him (bright core, soft edges, no speckle), three bright chevrons climb it one after another,
    a star bursts at its top, and the beam narrows to a line and is gone while the ring fades."""
    st = X.Stage(112, 132, 22, 56)
    tx, ty = 22 + 56, 56 + 56                                      # the centre of his tile: the ring lies round, on the floor
    bx, gy, top = tx - 4, 56 + 58, 10                              # the beam stands on him
    frames, alone = [], []
    for f in range(n):
        back, front = st.layer(), st.layer()
        out = max(0.0, (f - 15) / 6.0)                             # 0 until frame 15, then closing down to 1
        for lag, col, rmax in ((0, LIGHT[4], 17.0), (3, LIGHT[2], 12.0)):          # the rings on the floor
            t = f - lag
            if t >= 0 and out < 0.85:
                r = rmax * (1 - math.exp(-t / 2.5))
                ellipse(back, tx, ty, r, r, col, skip=(lambda a, t=t: out > 0.3 and int(a * 8 + t) % 2 == 0))
                ellipse(back, tx, ty, r - 1, r - 1, LIGHT[1], skip=(lambda a, t=t: out > 0 and int(a * 8 + t) % 2 == 0))
        h = min(1.0, (f + 1) / 5.0)                                # the beam: up in five frames
        ytop = gy - (gy - top) * h
        half = 9.0 * (1 - out) ** 1.5 if out > 0 else min(9.0, 4 + f * 1.6)
        for y in range(int(ytop), gy + 1):
            v = (gy - y) / (gy - top)
            hw = half * (1 - 0.25 * v)                             # a little narrower toward the top
            for x in range(int(bx - hw) - 1, int(bx + hw) + 2):
                u = abs(x - bx) / max(hw, 0.5)
                if u > 1:
                    continue
                c = LIGHT[4] if u < 0.28 else LIGHT[3] if u < 0.6 else LIGHT[2] if u < 0.85 else LIGHT[1]
                if u >= 0.85 and (x + y) % 2:                      # the outermost column is every other pixel: a soft edge
                    continue
                if y - ytop < 4 and u > 0.5 * (y - ytop + 1) / 4:  # a rounded head while it climbs
                    continue
                back.px(x, y, c)
        for k in range(3):                                         # three chevrons climb the beam, in front of him
            t = f - 4 - k * 3
            if 0 <= t < 9 and out < 0.6:
                y = gy - 12 - t * 10.5
                if y > top + 4:
                    for d in range(0, 7):
                        for w in (0, 1):
                            front.px(bx - d, y + d + w, LIGHT[1] if w == 0 else LIGHT[0])    # dark gold, to show on the bright core
                            front.px(bx + d, y + d + w, LIGHT[1] if w == 0 else LIGHT[0])
        t = f - 5                                                  # the star at the top
        if t >= 0 and out < 0.9:
            r = min(8.0, 2 + t * 1.5) * (1 - out)
            for dy in range(-4, 5):
                for dx in range(-4, 5):
                    if math.hypot(dx, dy) <= r * 0.4:
                        front.px(bx + dx, top + dy, LIGHT[4])
            for k in range(8):
                a = k * math.pi / 4
                L = (r + 6) * (1.0 if k % 2 == 0 else 0.55)
                for s_ in range(int(L)):
                    front.px(bx + s_ * math.cos(a), top + s_ * math.sin(a), LIGHT[4] if s_ < L * 0.55 else LIGHT[3] if s_ < L * 0.8 else LIGHT[2])
        man = st.man()
        frames.append(F.over(back.rim(LIGHT[0]).a, man, front.a))
        alone.append(F.over(back.a, front.a))
    return frames, alone, [100] * (n - 1) + [700]


# ---------------------------------------------------------------- auras
def aura_sunwheel(n=16):
    """A sunwheel on the ground under the feet, turning slowly: thin rims, eight spokes, flame points beyond the rim.
    It is ON the ground and stays under the wearer; it lays nothing down behind them."""
    # Jay, 2026-12-26: "the circle looks off underneath him." It was a flattened ellipse (27 by 11.5), drawn as if the
    # floor were seen at a slant; Tibia's floor is seen from straight above, so a circle lying on it is ROUND, and it
    # is centred on the wearer's own tile (the client draws a player 8 px up and left of his tile, so the tile's
    # centre is at 56, 56 in his 64-px picture). The figure was checked and is right (he leans 40 degrees, Tibia 42 to 45).
    st = X.Stage(112, 112, 18, 24)
    cx, cy = 18 + 56, 24 + 56
    RX = RY = 19.0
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


# ---------------------------------------------------------------- finishers: the blow that kills, the body left lying
# Jay, 2026-12-26: "the game leaves behind corpses. so the bust of flowers or breaking of glass from the creature when
# it was a live to it laying on the floor dead looks odd"; of the lightning: "this one actually works better, it looks
# like its striking it dead." So a finisher STRIKES the monster down and its body stays (art/CLAUDE.md, "A finisher
# kills"). Staged on our own Gate Hound and its own body on the floor, both built here.
HOUND = M.ROOT / "art" / "output" / "gate_hound" / "frames" / "E_0.png"
HOUND_BODY = M.ROOT / "art" / "output" / "corpse_gate_hound" / "frames" / "E_0.png"
STEEL = X.pal("34405c 7686a8 b4c2dc e4edf8 ffffff")
TGT = (48, 54)                                                     # the monster's middle in the 96 x 96 picture


def kill_stage(draw, n, kill, ms=100):
    """The monster stands three beats; draw(f) is laid over it; at frame `kill` it flashes white and from then on its
    body lies where it stood, to the end and a beat after."""
    def centred(path):
        a = np.array(Image.open(path).convert("RGBA"))
        ys, xs = np.nonzero(a[..., 3])
        out = Image.new("RGBA", (96, 96), (0, 0, 0, 0))
        out.alpha_composite(Image.fromarray(a), (TGT[0] - int(xs.min() + xs.max()) // 2, TGT[1] - int(ys.min() + ys.max()) // 2))
        return np.array(out)

    stand, body = centred(HOUND), centred(HOUND_BODY)
    white = stand.copy()
    white[stand[..., 3] > 0] = (255, 255, 255, 255)
    frames, alone = [stand, stand, stand], []
    for f in range(n):
        e = draw(f)
        frames.append(F.over(stand if f < kill else white if f == kill else body, e))
        alone.append(e)
    frames.append(body)
    return frames, alone, [260, 260, 260] + [ms] * n + [900]


VOLT2 = X.pal("5a3c0a 7e5a12 a67c1c cc9e24 ecc440 f8de6a fff2b0 ffffff")   # eight tones, as many as Tibia's energy strike (effect 12) has: was six, five of them used
ROCK = X.pal("241812 43291c 6a4228 96643a c49250 f0c878")


def _rough_line(lay, pts, core, f, seed):
    """A line of light with a broken surface: a thin white core, and beside it an uneven sheath whose width and tone
    change along its length, with small gaps; no outline."""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = int(max(abs(x1 - x0), abs(y1 - y0))) * 2 + 1
        for i in range(n + 1):
            t = i / n
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            w = 2 + int(hsh(int(x), int(y), seed) * 2.2) if core else 1 + int(hsh(int(x), int(y), seed) * 1.6)
            for d in range(-w, w + 1):
                h = hsh(int(x) + d, int(y), seed + f)
                if abs(d) == w and h < 0.45:
                    continue                                       # the sheath breaks
                if abs(d) == w:                                    # the sheath's outer edge is its darkest part
                    c = VOLT2[3] if h > 0.8 else VOLT2[2] if h > 0.62 else VOLT2[1] if h > 0.52 else VOLT2[0]
                else:
                    c = (VOLT2[7] if d in (0, 1) and core else VOLT2[6] if abs(d) <= 1 and h > 0.3 else VOLT2[5] if h > 0.6
                         else VOLT2[4] if h > 0.4 else VOLT2[3] if h > 0.2 else VOLT2[2])
                lay.px(x + d, y, c)


def fin_bolt2(f):
    """The approved lightning fork with a rougher surface (Jay, 2026-12-26: "thats a very cartoony look ... this ones
    not to bad though"): the same path, forks and timing as F.fin_bolt, but no even outline, six tones in place of
    two flat ones, a sheath that breaks along its length, a ragged burst in place of the five-pointed star, and
    sparks of uneven size."""
    lay = F.Layer()
    path = [(38, 2), (31, 11), (37, 18), (29, 27), (34, 38)]
    forks = ([(37, 18), (44, 20), (46, 25)], [(29, 27), (23, 29), (21, 34)])
    if f <= 4:
        k = (2, 3, 5, 5, 5)[f]
        _rough_line(lay, path[:k], True, f, 11)
        if f >= 2:
            for fk in forks[:2 if f < 4 else 1]:
                _rough_line(lay, fk, False, f, 23)
    if 2 <= f <= 4:                                                # where it lands: a ragged burst, no neat points
        r = (0, 0, 5, 8, 6)[f]
        for dy in range(-9, 10):
            for dx in range(-11, 12):
                a = math.atan2(dy, dx)
                reach = r * (0.45 + 0.75 * hsh(int(a * 5), 0, 31 + f))
                d = math.hypot(dx, dy * 1.35)
                if d <= reach:
                    u = d / max(reach, 1)
                    lay.px(34 + dx, 39 + dy, VOLT2[7] if u < 0.3 else VOLT2[6] if u < 0.5 else VOLT2[5] if u < 0.65 else VOLT2[4] if u < 0.8 else VOLT2[3] if hsh(dx, dy, 3) > 0.5 else VOLT2[2])
    if f >= 4:                                                     # it lets go: sparks of uneven size fly out
        d = (0, 0, 0, 0, 3, 7, 11, 14)[f]
        for i, (g, base) in enumerate(((3.5, (30, 36)), (5.9, (38, 36)), (2.7, (30, 41)), (0.5, (38, 41)), (4.4, (32, 33)), (5.1, (36, 33)))):
            if f == 7 and i % 2:
                continue
            x, y = base[0] + math.cos(g) * d, base[1] + math.sin(g) * d * 0.7
            lay.px(x, y, VOLT2[7]); lay.px(x + 1, y, VOLT2[5 + i % 2])
            if f < 6 or i % 3 == 0:
                lay.px(x, y + 1, VOLT2[3 + i % 2]); lay.px(x - 1, y - (i % 2), VOLT2[1 + i % 3])
    return lay.a


def fin_bolt_hold():
    """The lightning finisher: the approved path, forks and timing, the full bolt held two frames longer, its surface
    roughened (fin_bolt2)."""
    seq = [0, 1, 2, 3, 3, 3, 4, 4, 5, 6, 7]

    def draw(i):
        out = Image.new("RGBA", (96, 96), (0, 0, 0, 0))
        out.alpha_composite(Image.fromarray(fin_bolt2(seq[i] if seq[i] != 3 else 3 + (i % 2) * 0)), (48 - F.C[0], 54 - F.C[1]))
        return np.array(out)
    return kill_stage(draw, len(seq), 2, 110)


def fin_blade(n=13):
    """A great pale sword falls point first out of the air, runs the monster through and stands in it; a round ring
    of force leaves the spot; the sword thins to nothing and the body is left lying."""
    def sword(lay, tx, ty, thin=0):
        def put(x, y, c):
            if not thin or (x + y) % (2 if thin == 1 else 3) == 0:
                lay.px(x, y, c)
        for k in range(34):                                        # the blade, point at (tx, ty), fuller down the middle
            y = ty - k
            hw = 0 if k < 2 else 1 if k < 5 else 2
            for dx in range(-hw, hw + 1):
                put(tx + dx, y, STEEL[4] if dx == 0 and k % 9 < 7 else STEEL[3] if dx < 0 else STEEL[2] if dx < 2 else STEEL[1])
        gy_ = ty - 34
        for dx in range(-7, 8):                                    # the guard, its ends turned down
            put(tx + dx, gy_, STEEL[3] if dx < 0 else STEEL[2])
            put(tx + dx, gy_ - 1, STEEL[4] if abs(dx) < 6 else STEEL[2])
        put(tx - 7, gy_ + 1, STEEL[2]); put(tx + 7, gy_ + 1, STEEL[1])
        for k in range(2, 9):                                      # the grip and the pommel
            put(tx, gy_ - k, STEEL[2] if k % 2 else STEEL[1]); put(tx - 1, gy_ - k, STEEL[3] if k % 2 else STEEL[2])
        for dx, dy in ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1)):
            put(tx - 0 + dx, gy_ - 10 + dy, STEEL[4] if dx <= 0 and dy <= 0 else STEEL[2])

    def draw(f):
        lay = F.Layer(96, 96)
        tx, land = TGT[0], TGT[1] + 5
        if f < 3:                                                  # it falls: three frames, faster each
            ty = land - (62, 34, 12)[f]
            for k in range(1, 4):                                  # the air it cut
                for y in range(ty - 46 - k * 6, ty - 46):
                    if y % 2 == 0:
                        lay.px(tx + (k - 2) * 3, y, STEEL[1])
            sword(lay, tx, ty)
        elif f < 9:                                                # it stands in the body, shivering once
            sword(lay, tx + (1 if f == 4 else 0), land)
        elif f < 12:
            sword(lay, tx, land, thin=f - 8 if f < 11 else 2)
        t = f - 3
        if 0 <= t < 5:                                             # the ring of force, round on the floor
            r = (5, 10, 14, 17, 19)[t]
            ellipse(lay, tx, land, r, r, STEEL[4] if t < 2 else STEEL[3] if t < 4 else STEEL[1],
                    skip=(lambda a, t=t: t >= 3 and int(a * 8) % 2 == 0))
            if t < 3:
                ellipse(lay, tx, land, r - 1, r - 1, STEEL[2])
        if f == 3:
            X.star(lay, tx, land - 2, 3, STEEL)
        return lay.rim(STEEL[0]).a if f < 9 else lay.a
    return kill_stage(draw, n, 3, 100)


def fin_star(n=12):
    """A falling star, less cartoony (Jay, 2026-12-26: "i like it but thats a very cartoony look"): not a round fireball
    with a neat tail and an eight-pointed burst, but a burning lump of rock, uneven and cracked, dragging a ragged
    tail of flame that breaks into loose sparks; it strikes in a ragged burst, throws pieces of rock, and a broken
    round ring of fire runs out over the floor. The tones are the dull browns and deep oranges Tibia uses for fire and
    stone, with white only at the hottest edge.

    Night of 2026-12-26 (the lead, after it was measured beside Tibia's explosion, effect 7: 14 tones, 51 x 49, a line
    of its own darkest tone on 96% of its edge; ours 10 tones, 63 x 55, 18%): the one-pixel line of the fire's own
    darkest tone is back round everything, the fire runs through eight tones instead of five, and the ring and the
    thrown pieces stay inside 51 x 49."""
    E8 = X.pal("4a0e04 7a1c08 a83210 d05016 f07a20 ffa63a ffd060 fff4c0")
    E = [E8[1], E8[3], E8[4], E8[6], E8[7]]
    rnd = random.Random(4)
    emb = [(rnd.uniform(0, 6.283), rnd.uniform(1.6, 3.0), rnd.uniform(3, 6), rnd.random() < 0.45) for _ in range(11)]
    lump = [(a_, 3.2 + 2.6 * rnd.random()) for a_ in [k * 6.283 / 9 for k in range(9)]]      # an uneven outline, nine corners

    def rock(lay, hx, hy):
        for dy in range(-6, 7):
            for dx in range(-6, 7):
                a = math.atan2(dy, dx) % 6.283
                k = int(a / (6.283 / 9))
                t = (a - lump[k][0]) / (6.283 / 9)
                reach = lump[k][1] * (1 - t) + lump[(k + 1) % 9][1] * t
                d = math.hypot(dx, dy)
                if d > reach:
                    continue
                lead = (dx + dy) / (reach * 1.4)                   # +1 on the leading (lower right) edge, where it burns hottest
                h = hsh(dx, dy, 5)
                if lead > 0.55 and d > reach - 1.6:
                    c = LIGHT[4] if h > 0.5 else E[4]
                elif lead > 0.2 and d > reach - 2.2:
                    c = E[3] if h > 0.4 else E[2]
                elif (dx * 2 + dy) % 5 == 0 and h > 0.35:
                    c = E[2] if h > 0.7 else E[1]                  # cracks glowing through the stone
                else:
                    c = ROCK[1 if lead < -0.3 else 2 if h < 0.5 else 3]
                lay.px(hx + dx, hy + dy, c)

    def draw(f):
        lay = F.Layer(96, 96)
        tx, ty = TGT[0], TGT[1] + 2
        if f < 3:                                                  # the fall
            u = (0.2, 0.55, 0.88)[f]
            hx, hy = 8 + (tx - 8) * u, -6 + (ty + 6) * u
            for k in range(30, 0, -1):                              # the tail: ragged flame, breaking into loose sparks
                bx_, by_ = hx - k * 0.62, hy - k * 0.86
                w = 4.5 * (1 - k / 30) ** 0.7
                for d in range(-5, 6):
                    h = hsh(k, d, 9 + f)
                    if abs(d) > w + (1.5 if h > 0.8 else 0) or (k > 14 and h < 0.55) or (k > 6 and h < 0.2):
                        continue
                    heat = (1 - k / 30) * (1 - abs(d) / (w + 1.5))
                    c = E8[max(1, min(7, int(heat * 9.5)))]
                    lay.px(bx_ + d * 0.8 - 2, by_ - d * 0.6, c)
            rock(lay, hx, hy)
        t = f - 3
        if 0 <= t < 5:                                             # it strikes: a ragged ball of fire that swells for three
            R = (8, 13, 17, 19, 20)[t]                             # frames, lets go of its centre, and breaks into pieces
            hole = (0, 0, 4, 10, 15)[t]
            gone = (0.0, 0.04, 0.2, 0.45, 0.72)[t]
            for dy in range(-22, 23):
                for dx in range(-22, 23):
                    a = math.atan2(dy, dx)
                    reach = R * (0.62 + 0.42 * hsh(int(a * 5), 1, 17) + 0.1 * hsh(int(a * 11), t, 3))
                    d = math.hypot(dx, dy * 1.08)
                    if d > reach or d < hole * (0.7 + 0.5 * hsh(int(a * 4), 2, 5)):
                        continue
                    if hsh(dx // 2, dy // 2, 40 + t) < gone or (d > reach * 0.7 and hsh(dx, dy, 2) < 0.25):
                        continue
                    v = (d - hole * 0.6) / max(1.0, reach - hole * 0.6)
                    if t == 0 and v < 0.3:
                        c = LIGHT[4]
                    else:
                        c = E8[max(1, min(7, 7 - int(v * 5.5 + hsh(dx, dy, 8) * 0.9) - (t - 1 if t > 1 else 0)))]
                    lay.px(tx + dx, ty + 1 + dy, c)
        if 3 <= t < 7:                                             # a ring of fire runs out over the floor, round, broken, uneven
            r = (0, 0, 16, 19, 20, 21, 21)[t]
            for i in range(int(r * 9)):
                a = i * 6.283 / (r * 9)
                h = hsh(int(a * 7), t, 13)
                if h < (t - 2) * 0.17:
                    continue
                c = (0, 0, E8[6], E8[5], E8[4], E8[3], E8[2])[t]
                rr = r + (h - 0.5) * 1.6
                lay.px(tx + rr * math.cos(a), ty + 2 + rr * math.sin(a), c)
                if t < 6 and h > 0.3:
                    lay.px(tx + (rr - 1) * math.cos(a), ty + 2 + (rr - 1) * math.sin(a), E8[6] if t == 3 else E8[4])
        if 1 <= t < 9:                                             # pieces of rock and embers thrown up, falling back, dying
            for i, (a, sp, up, stone) in enumerate(emb):
                if (t > 6 and i % 2) or (t > 7 and stone):
                    continue
                far = min(21.0, sp * t * 1.6)                       # thrown no further than the ring runs
                x = tx + math.cos(a) * far
                y = ty + 3 + math.sin(a) * far * 0.9 - up * math.sin(min(1.0, t / 6.0) * math.pi)
                if stone:
                    lay.px(x, y, ROCK[2]); lay.px(x + 1, y, ROCK[1]); lay.px(x, y + 1, ROCK[1])
                    if t < 4:
                        lay.px(x + 1, y + 1, ROCK[0]); lay.px(x, y - 1, E[2])
                else:
                    lay.px(x, y, E[4] if t < 3 else E[3] if t < 6 else E[1])
                    if t < 5:
                        lay.px(x + 1, y, E[2]); lay.px(x, y + 1, E[1])
        lay.rim(E8[0])                                              # one pixel of the fire's own darkest tone
        return lay.a
    return kill_stage(draw, n, 3, 100)


def aura_halo(n=16):
    """The fourth aura, one sample (night of 2026-12-26): a halo. Jay turned down embers, gold motes, fireflies and a
    circling feather, and liked snow, spirit wisps and the sunwheel: "it must read at a glance and stay small" (the
    lead). One thin ring of light floating over the wearer's head, nothing circling him and nothing on the ground: it
    is in the air, so it is seen as a flat ring from the side. It rises and sinks a pixel, a glint of white travels
    round it once a loop, and now and then a spark lifts off it and goes out."""
    st = X.aura_stage()
    hx, hy = st.head
    G = X.pal("7a5a14 b88a22 e8be48 ffe488 fff6cc ffffff")
    rx, ry = 7.0, 2.4
    frames, alone = [], []
    for f in range(n):
        bob = round(0.9 * math.sin(2 * math.pi * f / n))
        cx, cy = hx - 1, hy - 9 + bob
        glint = 2 * math.pi * f / n
        back, front = st.layer(), st.layer()
        for i in range(120):
            th = 2 * math.pi * i / 120
            x, y = cx + rx * math.cos(th), cy + ry * math.sin(th)
            near = math.sin(th) > 0                                 # the half toward us
            d = abs((th - glint + math.pi) % (2 * math.pi) - math.pi)
            c = G[5] if d < 0.28 else G[4] if d < 0.7 else (G[3] if near else G[2]) if math.cos(th) < 0.4 else (G[2] if near else G[1])
            (front if near else back).px(x, y, c)
            if near and d < 0.7:                                    # the ring is two pixels thick where the glint is
                front.px(x, y + 1, G[3])
        back.rim(G[0]); front.rim(G[0])
        k = (f - 5) % n                                            # one spark off the ring, up and out, once a loop
        if k < 5:
            sx, sy = cx + 5 + k * 0.6, cy - 3 - k * 1.6
            front.px(sx, sy, G[5] if k < 3 else G[3])
            if k < 2:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    front.px(sx + dx, sy + dy, G[3])
            else:                                                  # never a lone speck (STYLE_BOOK): two pixels to the end
                front.px(sx + 1, sy, G[2])
        man = st.man()
        frames.append(F.over(back.a, man, front.a))
        alone.append(F.over(back.a, front.a))
    return frames, alone, 110


def aura_starring(n=18):
    """The fourth aura: a ring of stars on the ground round the feet. Second round (the lead, 2026-12-26 night: with
    one-pixel joining lines the first "reads as a wire drawing, not as something a player would pay for"): the lines
    are gone. Six pale blue stars of three sizes, each drawing a short soft tail behind it, go round the wearer's tile
    the way the approved sunwheel does, once round in about four seconds, one flaring at a time. It lies ON the ground,
    so the ring is round (the floor is seen from straight above) and centred on the wearer's own tile; nothing is drawn
    over the body or the name. The loop is half a turn: the sizes repeat every third star, so it never jumps."""
    st = X.Stage(112, 112, 18, 24)
    cx, cy = 18 + 56, 24 + 56
    SKY = X.pal("1e2a5e 3c54a4 6c8ce0 a4c0ff d8e6ff ffffff")
    R = 15.0
    sizes = (3, 1, 2, 3, 1, 2)
    frames, alone = [], []
    for f in range(n):
        rot = math.pi * f / n
        lay = st.layer()
        flare = (f // 6) % 3                                       # stars 0, 1, 2 in turn (3, 4, 5 are the same picture half a turn on)
        up = (1, 2, 3, 3, 2, 1)[f % 6]
        order = sorted(range(6), key=lambda k: sizes[k])           # small ones first, so a big star lies over a neighbour's tail
        for k in order:
            a = k * math.pi / 3 + rot
            size = sizes[k]
            lit = k == flare
            tail = 0.34 + 0.13 * size + (0.12 if lit else 0)       # radians of ring behind the star
            steps = int(tail * R * 1.6)
            for i in range(steps, 0, -1):
                u = i / steps                                       # 1 at the tail's end, 0 at the star
                ta = a - tail * u
                c = SKY[4] if u < 0.3 else SKY[3] if u < 0.62 else SKY[2]
                if u > 0.8 and i % 2:
                    continue                                       # the end breaks up
                x, y = cx + R * math.cos(ta), cy + R * math.sin(ta)
                lay.px(x, y, c)
                if u < 0.55 and size > 1:                          # thicker by the star
                    lay.px(cx + (R - 1) * math.cos(ta), cy + (R - 1) * math.sin(ta), SKY[3] if u < 0.3 else SKY[2])
            x, y = int(round(cx + R * math.cos(a))), int(round(cy + R * math.sin(a)))
            arm = size + (up - 1 if lit else 0)
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                for q in range(1, arm + 1):
                    lay.px(x + dx * q, y + dy * q, SKY[5] if q == 1 and (lit or size == 3) else SKY[4] if q <= max(1, arm - 1) else SKY[3])
            if arm >= 2:
                for dx, dy in ((1, 1), (-1, -1), (1, -1), (-1, 1)):
                    lay.px(x + dx, y + dy, SKY[4] if lit else SKY[3])
                    if arm >= 4:
                        lay.px(x + 2 * dx, y + 2 * dy, SKY[2])
            lay.px(x, y, SKY[5])
        lay.rim(SKY[0])                                            # one pixel of their own darkest blue, as the snow and the sunwheel have
        frames.append(F.over(lay.a, st.man()))
        alone.append(lay.a)
    return frames, alone, 110


FX = {
    "fin_bolt": ("Finisher: the lightning fork, a rougher surface", fin_bolt_hold),
    "fin_blade": ("Finisher: the falling sword", fin_blade),
    "fin_star": ("Finisher: the falling star, a burning rock", fin_star),
    "trail_storm": ("Trail: storm footprints", trail_storm),
    "trail_ice": ("Trail: ice footprints", trail_ice),
    "trail_petals": ("Trail: drifting cherry blossom, an even thin flow", trail_petals),
    "lvl_rise": ("Level-up: the golden rise", lvl_rise),
    "aura_sunwheel": ("Aura: the sunwheel", aura_sunwheel),
    "aura_phoenix": ("Aura: the phoenix feather", aura_phoenix),
    "aura_spirits": ("Aura: spirit wisps", aura_spirits),
    "aura_halo": ("Aura: a halo", aura_halo),
    "aura_starring": ("Aura: a ring of stars underfoot", aura_starring),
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
