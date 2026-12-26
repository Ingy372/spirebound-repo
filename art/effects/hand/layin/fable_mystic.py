"""The Mystic's first batch drawn by Fable (2026-12-25; Jay: "a session of fable needs to do all artwork. spells
included"): Bloomburst, Rejuvenate, Winter's Breath and Worldroot, each with a shape nothing else in the class has.

  python art/effects/hand/layin/fable_mystic.py [name ...]      writes art/effects/hand/<name>.txt

Jay on the Mystic's films: Bloomburst "sounds like flowers should appear and then burst"; Rejuvenate "shared the same
flower"; "winters breath should look much better visually as one of the last unlocks. same for world root."
Frames are 64x64; the struck tile is the bottom-right quarter; a figure on it has its middle near (42, 40) and its
feet near (42, 54). The tall tree is drawn 64x96 and cut into two effects (the tile and the tile above it).
"""
import math
import random
import sys

from kit import C, save

TAU = math.tau


def ell(c, x, y, a, b, deg):
    """an oval turned by deg (0 = long side pointing east, 90 = up)"""
    t = math.radians(deg)
    return c.poly([(x + a * math.cos(u) * math.cos(t) + b * math.sin(u) * math.sin(t),
                    y - a * math.cos(u) * math.sin(t) + b * math.sin(u) * math.cos(t))
                   for u in [TAU * i / 20 for i in range(20)]])


def tear(c, x, y, L, W, deg):
    """a petal or leaf: round at its far end, pointed at (x, y), pointing deg"""
    t = math.radians(deg)
    pts = [(0, 0)] + [(L * (.62 + .38 * math.cos(u)), W * .5 * math.sin(u)) for u in [math.pi * (-.8 + 1.6 * i / 12) for i in range(13)]]
    return c.poly([(x + px * math.cos(t) + py * math.sin(t), y - px * math.sin(t) + py * math.cos(t)) for px, py in pts])


# ------------------------------------------------------------------------------------------------ Bloomburst
ROSE = {"k": "5e1038", "d": "a82060", "r": "e8508a", "p": "ff9cc0", "w": "fff0f4", "y": "ffe45c", "o": "c9781a", "g": "3f9a38"}


def flower(c, x, y, R, n, turn, open_):
    """a blossom: n petals round a yellow heart; open_ 0 (bud) to 1 (wide)"""
    if open_ < .25:                                         # a bud on a green cup
        c.lit(tear(c, x, y + R * .6, R * 1.5, R * 1.1, 90), ["p", "r", "d"], "k")
        c.lit(c.oval(x, y + R * .55, R * .6, R * .4), ["g"], "k")
        return
    back = None
    for i in range(n):                                      # the back row, darker, between the front petals
        m = tear(c, x, y, R * (.55 + .4 * open_), R * .62, turn + (i + .5) * 360 / n)
        back = m if back is None else back | m
    c.line(back, "k"); c.flat(back, "d")
    for i in range(n):
        a = turn + i * 360 / n
        m = tear(c, x, y, R * (.6 + .4 * open_), R * .7, a)
        c.lit(m, ["w", "p", "p", "r"], "k", light=(-.7, -1))
    h = max(1.6, R * .26)
    c.lit(c.oval(x, y, h, h), ["y", "y", "o"], "k")


def petals(c, x, y, n, dist, size, turn, spin, rng, keep=1.0):
    """loose petals flying outward from (x, y)"""
    for i in range(n):
        if rng.random() > keep:
            continue
        a = turn + i * 360 / n + rng.uniform(-9, 9)
        d = dist * rng.uniform(.82, 1.12)
        px, py = x + d * math.cos(math.radians(a)), y - d * .9 * math.sin(math.radians(a))
        if size < 2.6:
            c.bit(px, py, "p", "r", 2)
        else:
            c.lit(tear(c, px, py, size, size * .62, a + spin + i * 40), ["w", "p", "r"], "k")


def blossom_burst():
    """Bloomburst, on the healed friend: three blossoms open round them, then burst into flying petals."""
    F, spots = [], [(27, 47, 0), (56, 44, 30), (42, 25, 15)]
    for i in range(10):
        c, rng = C(), random.Random(7)
        if i <= 4:
            R = [3.2, 5, 7.5, 9.5, 10.5][i]
            for k, (x, y, t) in enumerate(spots):
                r = R * (.92 if k == 2 else 1)
                flower(c, x, y, r, 5, t + i * 6, [0, .3, .6, .9, 1][i])
            if i == 4:                                      # the swell before the burst: the hearts flare
                for x, y, t in spots:
                    c.lit(c.star(x, y, 5.2, 2.2, 4, 45), ["w", "y"], "o")
        else:
            j = i - 5
            for k, (x, y, t) in enumerate(spots):
                if j == 0:
                    c.lit(c.star(x, y, 7.5, 3, 6, t), ["w", "y", "y"], "o")
                elif j == 1:
                    c.lit(c.star(x, y, 4, 1.8, 4, t), ["y"], "o")
                petals(c, x, y, 7, [8, 12.5, 16, 19, 21][j], [5.5, 5, 4.2, 3.2, 2][j], t, j * 50, rng, [1, 1, .8, .55, .4][j])
                if j >= 1:                                  # pollen
                    for q in range(4 - min(3, j)):
                        a = rng.uniform(0, TAU)
                        c.bit(x + 5 * j * math.cos(a), y + 4 * j * math.sin(a), "y", "o", 2)
        F.append(c)
    save("blossom_burst", "Bloomburst on the healed friend, three blossoms open round them and burst into petals (Fable)", ROSE, F)


def petal_pop():
    """Bloomburst, on each tile next to the friend: one smaller blossom opens and bursts with the others."""
    F = []
    for i in range(10):
        c, rng = C(), random.Random(3)
        x, y = 46, 47
        if i <= 4:
            flower(c, x, y, [2.8, 4.2, 6, 7.6, 8.4][i], 6, 10 + i * 8, [0, .3, .6, .9, 1][i])
            if i == 4:
                c.lit(c.star(x, y, 4.6, 2, 4, 45), ["w", "y"], "o")
        else:
            j = i - 5
            if j == 0:
                c.lit(c.star(x, y, 6.5, 2.6, 6, 20), ["w", "y", "y"], "o")
            petals(c, x, y, 8, [7, 11, 14, 16.5, 18][j], [5, 4.6, 3.8, 3, 2][j], 22, j * 55, rng, [1, 1, .75, .5, .35][j])
            if 1 <= j <= 3:
                for q in range(3):
                    a = rng.uniform(0, TAU)
                    c.bit(x + 4.5 * j * math.cos(a), y + 3.5 * j * math.sin(a), "y", "o", 2)
        F.append(c)
    save("petal_pop", "Bloomburst on the tiles round the friend, one blossom opens and bursts (Fable)", ROSE, F)


# ------------------------------------------------------------------------------------------------ Rejuvenate
WING = {"d": "1f5a24", "g": "4fb848", "l": "b4ee7a", "w": "fbffd8", "k": "4a2c12", "y": "ffe45c", "o": "c9881a"}
OPEN = ["..dddd...", ".dwwlld..", "dwwllllgd", "dwllllggd", "dlllllggd", ".dllgggd.", "..dllggd.", ".dlllggd.", ".dllggd..",
        "..dggd...", "...dd....", "........."]
HALF = [".ddd.", "dwwld", "dwlld", "dllgd", "dllgd", ".dlgd", ".dggd", "dllgd", "dlgd.", "dggd.", ".dd..", "....."]
SHUT = [".d.", "dld", "dld", "dgd", "dgd", "dgd", ".d.", "dgd", "dgd", ".d.", "...", "..."]
BODY = "..kkkkkkk..."


def moth(c, x, y, pose, flip=False):
    half = {0: OPEN, 1: HALF, 2: SHUT}[pose]
    w = len(half[0])
    x0, y0 = int(round(x)) - w, int(round(y)) - 6
    for r in range(12):
        row = half[r] + BODY[r] + half[r][::-1]
        for q, ch in enumerate(row):
            if ch != "." and 0 <= x0 + q < 64 and 0 <= y0 + r < 64:
                c.g[y0 + r, x0 + q] = ch


def leafwings():
    """Rejuvenate: three leaf-winged moths rise off the ground and wind up round the friend, beating their wings."""
    F = []
    for i in range(11):
        c, rng = C(), random.Random(i)
        t = i / 10
        for k in range(3):
            if i == 0 and k:
                continue
            ph = k * TAU / 3
            th = ph + t * 5.2
            rad = 16 - 3 * math.sin(t * math.pi) + (10 * (t - .75) / .25 if t > .75 else 0)
            x = 42 + rad * math.cos(th)
            y = 54 - 40 * min(1, t * 1.15 + k * .04) + 2.2 * math.sin(th * 2)
            x = min(53, max(11, x))
            if i == 10 and k != 1:
                c.bit(x, y, "y", "o", 2)
                continue
            moth(c, x, y, (i + k) % 3 if i < 10 else 2)
            for q in range(2 if i < 8 else 1):              # gold dust shed below each
                c.bit(x + rng.uniform(-5, 4), y + 6 + q * 4 + rng.uniform(0, 3), "y", "o", 2)
        if 2 <= i <= 6:                                     # a little dust still rising off the ground
            for q in range(3):
                c.bit(34 + q * 8 + rng.uniform(-2, 2), 56 - i - rng.uniform(0, 3), "l", "g", 2)
        F.append(c)
    save("leafwings", "Rejuvenate, three leaf-winged moths wind up round the friend shedding gold dust (Fable)", WING, F)


# ------------------------------------------------------------------------------------------------ Winter's Breath
ICE = {"o": "16305e", "k": "2f6fae", "m": "62aee0", "l": "aadef6", "w": "ffffff"}


def arm(c, x, y, deg, r0, r1, barbs, wide=5.0):
    """one arm of the great flake from r0 to r1 with barbs along it; returns its mask"""
    u = (math.cos(math.radians(deg)), -math.sin(math.radians(deg)))
    P = lambda r: (x + u[0] * r, y + u[1] * r)
    m = c.stroke([P(r0), P(r1)], wide, 2)
    for at, ln in barbs:
        if r0 < at < r1:
            for s in (-1, 1):
                a = math.radians(deg + s * 58)
                bx, by = P(at)
                m = m | c.stroke([(bx, by), (bx + ln * math.cos(a), by - ln * math.sin(a))], 3.2, 2)
    tip = P(r1)
    m = m | c.poly([(tip[0] - u[1] * 2.6, tip[1] + u[0] * 2.6), (tip[0] + u[0] * 4, tip[1] + u[1] * 4), (tip[0] + u[1] * 2.6, tip[1] - u[0] * 2.6)])
    return m


def winter_flake():
    """Winter's Breath, over the caster: a great six-armed ice flake forms in a breath and shatters outward."""
    F, cx, cy = [], 38, 36
    barbs = [(8, 5), (14, 6.5), (19, 4.5)]
    for i in range(9):
        c, rng = C(), random.Random(11)
        if i <= 2:
            R = [10, 17, 22][i]
            full = None
            for a in range(6):
                m = arm(c, cx, cy, 30 + a * 60, 0, R, barbs[:i + 1])
                full = m if full is None else full | m
            c.lit(full, ["w", "l", "l", "m", "m", "k"], "o", light=(-.7, -1))
            c.lit(c.star(cx, cy, 5 + i, 2.6 + i * .4, 6, 0), ["w", "w", "l"], None)
            if i == 2:                                      # the glint of the finished flake
                c.flat(c.star(cx - 1, cy - 1, 9, 2, 4, 0), "w")
        elif i == 3:                                        # it cracks: each arm jumps away from the heart
            for a in range(6):
                d = 30 + a * 60
                ox, oy = 4 * math.cos(math.radians(d)), -4 * math.sin(math.radians(d))
                m = arm(c, cx + ox, cy + oy, d, 5, 21, barbs)
                c.lit(m, ["w", "l", "l", "m", "m", "k"], "o", light=(-.7, -1))
            c.lit(c.star(cx, cy, 8, 3, 6, 30), ["w", "w", "l"], "m")
        else:
            j = i - 4                                       # shards fly outward and get smaller
            for a in range(6):
                d = 30 + a * 60 + j * 4
                for q, (r, s) in enumerate(((9 + j * 4.5, 6.5 - j), (17 + j * 4.5, 5.5 - j), (24 + j * 4, 4.2 - j * .8))):
                    if rng.random() < j * .16:
                        continue
                    px, py = cx + r * math.cos(math.radians(d + q * 9)), cy - r * math.sin(math.radians(d + q * 9))
                    if not (2 < px < 61 and 2 < py < 61):
                        continue
                    if s < 2.4:
                        c.bit(px, py, "w", "l", 2)
                    else:
                        m = c.poly([(px - s * .5, py), (px, py - s), (px + s * .55, py - .2 * s), (px + .1 * s, py + s * .8)])
                        c.lit(m, ["w", "l", "m", "k"], "o", light=(-.7, -1))
        F.append(c)
    save("winter_flake", "Winter's Breath over the caster, a great ice flake forms and shatters outward (Fable)", ICE, F)


def snow(c, x, y, big=True):
    """a snow cross: chunky, white with a pale lower right"""
    x, y = int(round(x)), int(round(y))
    if not big:
        c.bit(x, y, "w", "l", 2)
        return
    for dx, dy in ((0, 0), (-2, 0), (2, 0), (0, -2), (0, 2)):
        c.bit(x + dx, y + dy, "w", "l" if dx > 0 or dy > 0 else "w", 2)


def winter_gale(name, flip):
    """Winter's Breath, on each tile: two great curls of white wind full of snow roll over it and leave it frozen."""
    F, x, y = [], 46, 46
    sg = -1 if flip else 1
    for i in range(10):
        c, rng = C(), random.Random(5 if flip else 9)
        wind = [.5, .8, 1, 1, .85, .55, 0, 0, 0, 0][i]
        rime = [0, 0, 0, .45, .8, 1, 1, 1, 0, 0][i]
        if rime:                                            # the ground itself frozen: a crust with ice teeth round it
            pts = [(x + sg * (13.5 + 2.2 * math.sin(q * 2.3)) * rime * math.cos(TAU * q / 14), y + 6 + (7 + math.sin(q * 1.7)) * rime * math.sin(TAU * q / 14)) for q in range(14)]
            m = c.poly(pts)
            c.lit(m, ["l", "l", "m", "m", "k"], "o", light=(-.5, -1))
            c.flat(c.oval(x - sg * 3, y + 4, 6 * rime, 2.2 * rime) & m, "w")
            for q, (dx, h) in enumerate(((-11, 6), (-5, 9), (2, 7), (8, 10), (12, 5))):
                hh = h * rime * (1 if i < 7 else .7)
                bx, by = x + sg * dx, y + 7 + (q % 2) * 2
                c.lit(c.poly([(bx - 2.6, by), (bx - sg * .6, by - hh), (bx + 2.6, by)]), ["w", "l", "m", "k"], "o", light=(-1, -.3))
        if i >= 8:                                          # it breaks up: plates and chips
            k = i - 8
            for q in range(7 - k * 3):
                a = TAU * q / 7 + .4
                r = 8 + k * 3
                px, py = x + sg * r * math.cos(a), y + 6 + r * .55 * math.sin(a)
                if k:
                    c.bit(px, py, "l", "m", 2)
                else:
                    c.lit(c.poly([(px - 3.4, py), (px - 1, py - 2.6), (px + 3.4, py - .4), (px + .6, py + 2.6)]), ["w", "l", "m"], "o")
        if wind:                                            # two curls chasing each other, and a small one inside
            for q, (r, w_, span) in enumerate(((13.5, 6.2, 165), (13.5, 6.2, 165), (6.5, 3.6, 200))):
                a0 = sg * (q * 180 + i * 55) + (0 if q < 2 else 90)
                a1 = a0 + sg * span * wind
                m = c.crescent(x, y - 2, r * (.75 + .25 * wind), min(a0, a1), max(a0, a1), w_ * wind + 1, squash=.82)
                c.lit(m, ["w", "w", "l", "l", "m"], "k", light=(-.6, -1))
        for q in range([3, 5, 6, 6, 5, 4, 3, 2, 0, 0][i]):   # snow carried in it, then settling on the crust
            a = rng.uniform(0, TAU) + sg * i * .8
            r = rng.uniform(5, 15)
            snow(c, x + r * math.cos(a), y - 3 + r * .8 * math.sin(a) + max(0, i - 5) * 2, big=q % 2 == 0 and i < 7)
        F.append(c)
    save(name, "Winter's Breath on each tile, curls of snowy wind that leave the ground frozen (Fable)", ICE, F)


# ------------------------------------------------------------------------------------------------ Worldroot
TREE = {"B": "3a2410", "b": "7a4e24", "t": "b88448", "D": "1b5222", "g": "3f9a38", "l": "8fd45a", "y": "ffe45c", "o": "c9881a", "w": "fff8c8"}
LUMPS = [(41, 17, 17, 13), (22, 25, 12, 9), (55, 24, 8.5, 9), (30, 11, 10, 7.5), (50, 10, 9, 7), (40, 28, 13, 7)]


def leaf_chip(c, x, y, a, gold=True, s=3.6):
    m = tear(c, x, y, s, s * .62, a)
    c.lit(m, ["w", "y", "o"] if gold else ["l", "g", "D"], "o" if gold else "D")


def tree_frame(i):
    """The tree, 64 wide and 96 tall: ground at y 90, the caster's feet near (42, 86), their head near y 54."""
    c, rng = C(96), random.Random(21)
    grow = [.12, .3, .55, .8, 1, 1, 1, 1, 1, .9, 0, 0][i]             # roots and trunk
    leaf = [0, 0, 0, .25, .6, .9, 1, 1, .8, .45, 0, 0][i]             # the crown
    if grow:
        full = None
        for s, bx, topx in ((-1, 25, 37), (1, 59, 47)):               # the two great roots arching over the caster
            top = 90 - 40 * min(1, grow / .55)
            pts = [(bx, 92), (bx + s * -1.5, 90 - (90 - top) * .45), (bx + (topx - bx) * .45, 90 - (90 - top) * .8), (topx, top)]
            if grow < .55:
                pts = pts[:2] + [(pts[1][0] + (pts[2][0] - pts[1][0]) * grow / .55, pts[1][1] + (pts[2][1] - pts[1][1]) * grow / .55)]
            m = c.stroke(pts, 8, 6)
            full = m if full is None else full | m
            for q, (dx, ln) in enumerate(((-9, 1), (-15, .7))):       # feeders running out along the ground
                if grow > .3 + q * .2:
                    ex = bx + s * -dx * .4 * ln
                    full = full | c.stroke([(bx, 90), (bx + s * 6 * ln, 92), (bx + s * 11 * ln if 0 < bx + s * 11 * ln < 63 else 62, 91 + q)], 4, 2)
        if grow > .55:                                                # the trunk above their head
            h = (grow - .55) / .45
            full = full | c.poly([(35, 52), (36.5, 52 - 18 * h), (47.5, 52 - 18 * h), (49, 52)])
            if h > .5:
                for pts in ([(38, 38), (30, 31), (22, 28)], [(46, 38), (52, 31), (56, 27)], [(42, 36), (41, 26), (40, 18)]):
                    full = full | c.stroke(pts, 5, 2.5)
        c.line(full, "B"); c.flat(full, "b")
        left = full & C.grow(C.grow(~full))                           # a lit rim on the upper left of every piece
        import numpy as np
        sh = np.zeros_like(full); sh[1:, 1:] = full[:-1, :-1]
        c.flat(full & ~sh, "t")
        sh2 = np.zeros_like(full); sh2[:-2, :-2] = full[2:, 2:]
        c.flat(full & ~sh2, "B")
        ys, xs = full.nonzero()
        for x_, y_ in zip(xs, ys):                                    # bark: a few long grooves, never dots
            if c.g[y_, x_] == "b" and x_ % 5 == 2 and (y_ + x_ * 3) % 11 < 5 and full[y_, x_ - 1] and full[y_, x_ + 1]:
                c.g[y_, x_] = "B"
    if leaf:
        full = None
        for k, (x, y, rx, ry) in enumerate(LUMPS):
            f = min(1, leaf * (1.25 if k == 0 else 1))
            m = c.oval(x, y + (1 - f) * 8, rx * f, ry * f)
            for q in range(7):                                        # a leafy edge: small rounds along the rim
                a = TAU * q / 7 + k
                m = m | c.oval(x + rx * f * .92 * math.cos(a), y + (1 - f) * 8 + ry * f * .92 * math.sin(a), 2.6 * f + .6)
            full = m if full is None else full | m
        c.line(full, "D"); c.flat(full, "g")
        for k, (x, y, rx, ry) in enumerate(LUMPS):
            f = min(1, leaf * (1.25 if k == 0 else 1))
            yy = y + (1 - f) * 8
            c.flat(c.oval(x + rx * .2, yy + ry * .45, rx * f * .8, ry * f * .5) & full & ~c.oval(x - rx * .1, yy - ry * .05, rx * f * .95, ry * f * .7), "D")
            c.flat(c.oval(x - rx * .28, yy - ry * .34, rx * f * .52, ry * f * .4) & full, "l")
            for q in range(4):                                        # leaf marks so it is foliage, not a cloud
                a = rng.uniform(0, TAU)
                px, py = int(x + rx * f * .6 * math.cos(a)), int(yy + ry * f * .6 * math.sin(a))
                if 1 < px < 62 and 1 < py < 94 and full[py, px] and full[py + 1, px + 1]:
                    c.g[py, px] = c.g[py, px + 1] = "D" if c.g[py, px] != "D" else "g"
                    c.g[py + 1, px + 1] = c.g[py, px]
        if i in (6, 7, 8):                                            # it comes into gold blossom
            for q, (x, y) in enumerate(((18, 23), (27, 10), (38, 6), (50, 7), (57, 21), (44, 17), (32, 20), (24, 29), (47, 27), (36, 30))):
                if (i == 6 and q % 2) or (i == 8 and q % 3 == 0):
                    continue
                if full[min(95, y), min(63, x)]:
                    c.lit(c.star(x, y, 3.4 if i == 7 else 2.8, 1.6, 4, 45 * (q % 2)) & full, ["w", "y"], None)
                    c.bit(x - 1, y - 1, "w", "y", 2)
    if i >= 7:                                                        # the leaves are given away: gold, falling
        j = i - 7
        for q in range([8, 14, 16, 12, 6][j]):
            x = rng.uniform(5, 60)
            y = rng.uniform(8, 34) + j * rng.uniform(9, 15)
            if y < 92:
                if j >= 3 and q % 2:
                    c.bit(x, y, "y", "o", 2)
                else:
                    leaf_chip(c, x, y, rng.uniform(200, 340), gold=q % 4 != 3)
    if i == 10:                                                       # bark breaking up where the roots stood
        for q in range(9):
            x, y = rng.choice((25, 28, 56, 58, 42)) + rng.uniform(-3, 3), rng.uniform(52, 90)
            c.lit(c.poly([(x - 2, y), (x, y - 2.4), (x + 2.4, y - .5), (x + .5, y + 2)]), ["t", "b"], "B")
    if i == 11:
        for q in range(4):
            c.bit(rng.choice((25, 57)) + rng.uniform(-3, 3), rng.uniform(78, 90), "b", "B", 2)
    return c


def elder_tree():
    lower, upper = [], []
    for i in range(12):
        t = tree_frame(i)
        a, b = C(), C()
        a.g[8:, :] = t.g[40:, :64]                                      # the tile's effect: rows 40 to 95
        b.g[:40, :] = t.g[:40, :64]                                     # the effect on the tile above: rows 0 to 39
        if not (b.g != ".").any():                                    # no frame may be empty: a first leaf bud waits there
            b.bit(41, 38, "g", "D", 2)
        lower.append(a); upper.append(b)
    save("elder_tree", "Worldroot on the caster, two great roots arch over them and a trunk rises (Fable; its crown is elder_crown)", TREE, lower, mark="part")
    save("elder_crown", "Worldroot on the tile above the caster, the crown of the tree in leaf and gold blossom (Fable)", TREE, upper, mark="part")


def gold_leaves():
    """Worldroot, on every friend healed: gold leaves come down round them and light where they land."""
    F = []
    for i in range(9):
        c, rng = C(), random.Random(4)
        for q in range(9):
            x0, ph = rng.uniform(24, 60), rng.uniform(0, TAU)
            start = rng.uniform(-.25, .35)
            t = i / 8 - start
            if not 0 <= t <= .78:
                continue
            y = 8 + t * 62
            x = x0 + 5 * math.sin(ph + t * 9)
            if y >= 52:                                               # landed: a short flare, then a mote
                if t < .7:
                    c.lit(c.star(x, 54, 4.2, 1.8, 4, 0), ["w", "y"], "o")
                else:
                    c.bit(x, 54, "y", "o", 2)
            else:
                leaf_chip(c, x, y, 250 + 50 * math.sin(ph + t * 9), s=4.4)
        F.append(c)
    save("gold_leaves", "Worldroot on each friend healed, gold leaves come down round them and flare where they land (Fable)", {k: TREE[k] for k in "yow"}, F)


def root_surge():
    """Worldroot, on the tiles round the caster: a root heaves out of the ground, arches and sinks back."""
    F = []
    for i in range(8):
        c, rng = C(), random.Random(2)
        h = [.25, .6, .9, 1, 1, .75, .4, .0][i]
        x0, x1, y = 36, 58, 56
        pts = [(x0, y + 2), (x0 + 3, y - 12 * h), (47, y - 19 * h), (x1 - 3, y - 11 * h), (x1, y + 2)]
        if not h:
            pts = [(x0, y + 2), (x0 + 1, y + 1)]
        m = c.stroke(pts, 5 * (.6 + .4 * h), 3.6 * (.6 + .4 * h))
        if h > .5:                                                    # two rootlets off the arch
            m = m | c.stroke([(42, y - 16 * h), (37, y - 22 * h), (34, y - 20 * h)], 3, 2) | c.stroke([(52, y - 15 * h), (57, y - 20 * h), (60, y - 17 * h)], 3, 2)
        m[58:, :] = False
        import numpy as np
        c.line(m, "B"); c.flat(m, "b")
        sh = np.zeros_like(m); sh[1:, :] = m[:-1, :]
        c.flat(m & ~sh, "t")
        for sx in (x0, x1):                                           # the ground it broke: clods thrown up, then lying
            for q in range(3):
                dx = rng.uniform(-6, 6)
                up = (8 * math.sin(min(1, i / 4) * math.pi)) if i < 5 else 0
                c.bit(sx + dx, 57 - up * rng.uniform(.3, 1) - (0 if i < 6 else -1), "b", "B", 3 if q == 0 and i < 6 else 2)
        if 2 <= i <= 5:                                               # one small leaf it carries up
            leaf_chip(c, 47, 56 - 19 * h - 3, 70, gold=False, s=5)
        F.append(c)
    save("root_surge", "Worldroot on the tiles round the caster, a root heaves out of the ground and sinks back (Fable)", {k: TREE[k] for k in "Bbtgl" + "D"}, F)


ALL = {"blossom_burst": blossom_burst, "petal_pop": petal_pop, "leafwings": leafwings, "winter_flake": winter_flake,
       "winter_gale": lambda: winter_gale("winter_gale", False), "winter_gale_b": lambda: winter_gale("winter_gale_b", True),
       "elder_tree": elder_tree, "gold_leaves": gold_leaves, "root_surge": root_surge}

if __name__ == "__main__":
    for n in sys.argv[1:] or ALL:
        ALL[n]()
        print("drawn:", n)
