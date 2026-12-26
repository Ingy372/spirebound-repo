"""The Mystic's first batch, second round (Fable, 2026-12-25), after Jay's notes on the first:

  Bloomburst  "give a quick area of green flowers followed by red flowers only around the caster. the red flowers are
              what burst and do damage."
  Worldroot   "worldroot doesnt match the game."  And buffs stay small: on the person helped, one tile, short.
  Winter's Breath  one storm moving out from the caster, ending in ice standing out of the ground (the lead's reading).

  python art/effects/hand/layin/fable_mystic2.py [name ...]
The storm is drawn once, 192 x 192 (six tiles square, the caster's tile fourth from the left and top), and cut into
nine 64 x 64 effects shown on the tiles (-2, 0, 2) x (-2, 0, 2) round the caster.
"""
import math
import random
import sys

import numpy as np

from kit import C, save
from fable_mystic import tear, ICE

TAU = math.tau

# ------------------------------------------------------------------------------------------------ Bloomburst
BLOOM = {"K": "4e0a12", "d": "9c1620", "r": "e02c2c", "p": "ff7a58", "y": "ffe45c", "D": "1b5222", "g": "3f9a38", "l": "9be060", "w": "f4ffd0"}


def blossom(c, x, y, R, n, turn, open_, red):
    """a flower seen from above; green ones are small and pale-hearted, red ones full with a gold heart"""
    out, ramp, heart = ("K", ["p", "r", "r", "d"], ["y"]) if red else ("D", ["w", "l", "g", "g"], ["w"])
    if open_ < .3:                                              # a closed bud
        c.lit(c.oval(x, y, max(1.6, R * .5), max(1.6, R * .6)), ramp[1:], out)
        return
    back = None
    for i in range(n):
        m = tear(c, x, y, R * (.5 + .4 * open_), R * .6, turn + (i + .5) * 360 / n)
        back = m if back is None else back | m
    c.line(back, out); c.flat(back, "d" if red else "g")
    for i in range(n):
        c.lit(tear(c, x, y, R * (.55 + .45 * open_), R * .72, turn + i * 360 / n), ramp, out, light=(-.7, -1))
    h = max(1.5, R * .28)
    c.lit(c.oval(x, y, h, h), heart, "d" if red else "g")


def green_bloom():
    """Bloomburst, the heal: small green flowers spring up round the friend's feet and are gone. Low, light, quick."""
    F, spots = [], [(31, 53, 3.6, 0), (52, 55, 3.2, 1), (38, 58, 2.8, 2), (47, 49, 2.6, 1), (56, 47, 2.4, 3), (28, 46, 2.4, 2)]
    for i in range(8):
        c, rng = C(), random.Random(6)
        for x, y, R, late in spots:
            a = i - late * .5
            if a < 0:
                continue
            if a < 4:
                blossom(c, x, y, R * [.5, .8, 1, 1][int(a)], 5, 20 * late + i * 10, [.2, .6, 1, 1][int(a)], False)
            elif a < 5.5:                                       # it lets go: two pale petals and a mote drift up
                for q in range(2):
                    c.lit(tear(c, x + rng.uniform(-3, 3), y - 3 - (a - 4) * 5, 2.6, 1.8, rng.uniform(40, 140)), ["l", "g"], "D")
            elif a < 6.5 and late % 2:
                c.bit(x + rng.uniform(-2, 2), y - 9, "l", "g", 2)
        F.append(c)
    save("green_bloom", "Bloomburst's heal, small green flowers spring up round the friend's feet (Fable, round 2)", {k: BLOOM[k] for k in "Dglw"}, F)


def red_burst(name, seed, lag):
    """Bloomburst, the hit, on each tile round the friend: green shoots, then red flowers open and BURST. Three
    arrangements (sizes, turns, a beat apart) so no two neighbours match."""
    rng0 = random.Random(seed)
    spots = []
    for q in range(3):                       # the flowers of this tile: where, how big, how turned
        for _ in range(40):
            x, y, R = rng0.uniform(37, 58), rng0.uniform(38, 57), rng0.uniform(5.2, 8.2) * (1.15 if q == 0 else .8)
            if all(math.hypot(x - a, y - b) > (R + r) * .8 for a, b, r, _ in spots):
                spots.append((x, y, R, rng0.uniform(0, 72)))
                break
    F = []
    for i in range(11):
        c, rng = C(), random.Random(seed * 7 + 1)
        t = i - lag
        for k, (x, y, R, turn) in enumerate(spots):
            a = t - k * .5
            if a < 0:                                           # nothing yet but a green shoot
                c.bit(x, y + 2, "l", "g", 2)
            elif a < 2:                                         # green: a shoot and leaves, the bud swelling red
                for s in (-1, 1):
                    c.lit(tear(c, x, y + 2, R * (.5 + .25 * a), R * .42, 90 + s * (50 + 10 * a)), ["l", "g", "g"], "D")
                blossom(c, x, y - a, R * (.45 + .2 * a), 6, turn, .2, True)
            elif a < 4.5:                                       # the red flower opens wide, and swells
                o = min(1, (a - 2) / 1.5)
                for s in (-1, 1):
                    c.lit(tear(c, x, y + 2, R * .9, R * .42, 90 + s * 65), ["l", "g", "g"], "D")
                blossom(c, x, y - 2, R * (.75 + .3 * o), 6, turn + a * 7, .4 + .6 * o, True)
                if a >= 4:
                    c.lit(c.star(x, y - 2, R * .7, R * .3, 4, 45), ["y", "y", "p"], None)
            else:                                               # BURST
                j = a - 4.5
                if j < 1:                                       # the flash: a jagged gold and red star bigger than the flower
                    c.lit(c.star(x, y - 2, R * 2.1, R * .8, 9, turn, wob=(.25, .0, .3, .1, .2, 0, .35, .1, .15)), ["y", "p", "r", "r"], "K")
                    c.lit(c.star(x, y - 2, R * 1.1, R * .5, 6, turn + 20), ["y", "y"], None)
                elif j < 2:
                    c.lit(c.star(x, y - 2, R * 1.3, R * .4, 7, turn + 25), ["p", "r"], "d")
                n = 9
                for q in range(n):                              # petals thrown hard, slowing, tumbling
                    ang = turn + q * 360 / n + rng.uniform(-10, 10)
                    d = R * (1.4 + 2.3 * (1 - math.exp(-j * .8))) * rng.uniform(.8, 1.15)
                    px, py = x + d * math.cos(math.radians(ang)), y - 2 - d * .9 * math.sin(math.radians(ang)) + j * j * .5
                    if rng.random() < j * .17 or not (3 < px < 62 and 3 < py < 62):
                        continue
                    if j > 3.4:
                        c.bit(px, py, "p", "r", 2)
                    else:
                        c.lit(tear(c, px, py, max(2.6, R * (.75 - j * .1)), max(2, R * (.5 - j * .07)), ang + j * 70 + q * 30), ["p", "r", "d"], "K")
                if j < 3:
                    for q in range(3):
                        ang = rng.uniform(0, TAU)
                        c.bit(x + R * (1 + j) * math.cos(ang), y - 2 + R * (1 + j) * .8 * math.sin(ang), "y", "p", 2)
        F.append(c)
    save(name, "Bloomburst's hit on a tile round the friend, green shoots then red flowers that burst (Fable, round 2)", BLOOM, F)


# ------------------------------------------------------------------------------------------------ Worldroot
ROOT = {"K": "24140a", "b": "55361a", "t": "8a6032", "y": "ffe45c", "w": "fff8c8", "o": "c9881a"}
ROOTS = [  # each: points from where it leaves the ground, curling up and in round the feet (feet near (42, 54))
    [(27, 58), (27, 52), (31, 47), (36, 46), (38, 49)],
    [(57, 58), (58, 51), (54, 45), (49, 44), (47, 47)],
    [(35, 61), (32, 57), (34, 52), (39, 52)],
    [(50, 61), (53, 56), (51, 51), (46, 51)],
    [(42, 62), (44, 58), (42, 55)],
]


def part(pts, f):
    """the first share f of a line of points"""
    L = [math.dist(pts[k], pts[k + 1]) for k in range(len(pts) - 1)]
    want, out = f * sum(L), [pts[0]]
    for k, l in enumerate(L):
        if want <= l:
            u = want / l
            out.append((pts[k][0] + (pts[k + 1][0] - pts[k][0]) * u, pts[k][1] + (pts[k + 1][1] - pts[k][1]) * u))
            return out
        out.append(pts[k + 1]); want -= l
    return out


def root_clasp():
    """Worldroot, on each person it heals: thin dark roots curl up round their feet, a gold glint runs up the bark,
    and they sink away. One tile, below the knee."""
    F = []
    for i in range(9):
        c, rng = C(), random.Random(3)
        grow = [.3, .65, 1, 1, 1, 1, .7, .35, 0][i]
        for k, pts in enumerate(ROOTS):
            if not grow:
                c.bit(pts[0][0], pts[0][1] - 1, "b", "K", 2)    # a crumb of earth where each went back down
                continue
            p = part(pts, grow) if i < 6 else [(x, y + (1 - grow) * 9) for x, y in part(pts, .55 + .45 * grow)]
            if len(p) < 2 or math.dist(p[0], p[-1]) < 1.5:
                continue
            m = c.stroke(p, 2.6, 1.6)
            m[62:, :] = False
            c.line(m, "K"); c.flat(m, "b")
            sh = np.zeros_like(m); sh[1:, 1:] = m[:-1, :-1]
            c.flat(m & ~sh, "t")                                 # lit along the upper left edge, the way bark is drawn
            if 3 <= i <= 5:                                      # the glint: gold climbing each root
                g = part(pts, [.3, .65, 1][i - 3])[-1]
                c.bit(g[0], g[1], "w" if i == 4 else "y", "y" if i == 4 else "o", 2)
                if i == 5:
                    c.lit(c.star(g[0], g[1] - 1, 3.6, 1.4, 4, 0), ["w", "y"], "o")
            if i <= 1:                                           # earth thrown where it breaks out
                c.bit(pts[0][0] + rng.uniform(-3, 3), pts[0][1] - 3 - i * 2, "b", "K", 2)
        F.append(c)
    save("root_clasp", "Worldroot on each person healed, thin roots curl round the feet with a gold glint (Fable, round 2)", ROOT, F)


# ------------------------------------------------------------------------------------------------ Winter's Breath
N, CX, CY = 192, 112, 110


def spike(c, x, y, h, w, lean=0.0):
    """a blade of ice standing out of the ground at (x, y): a lit left face, a dark right face, a white edge"""
    tip = (x + lean * h, y - h)
    left = c.poly([(x - w, y), tip, (x + w * .15, y + 1)])
    right = c.poly([(x + w * .15, y + 1), tip, (x + w, y)])
    c.line(left | right, "o")
    c.lit(left, ["w", "l", "l", "m"], None, light=(-1, -.6)); c.flat(right, "k")
    edge = c.stroke([(x + w * .15, y), tip], 1.6, 1.2) & (left | right)
    c.flat(edge, "w")
    foot = c.oval(x, y + 1, w * 1.25, 2.2)
    c.flat(foot & ~(left | right) & (c.g == "."), "m")


def storm_frame(i):
    c = C(N)
    rng = random.Random(41)
    T = 14
    front = [8, 22, 38, 54, 68, 80, 88, 0, 0, 0, 0, 0, 0, 0][i]           # how far the front has run (px)
    spots = []                                                           # where ice will stand: never a grid
    for _ in range(400):
        a, r = rng.uniform(0, TAU), rng.uniform(26, 84)
        x, y = CX + r * math.cos(a), CY + 4 + r * .92 * math.sin(a)
        if all(math.hypot(x - sx, (y - sy) * 1.3) > 15 for sx, sy, *_ in spots) and 22 < x < 186 and 44 < y < 188:
            spots.append((x, y, r, rng.uniform(.75, 1.25), rng.uniform(-.25, .25)))
        if len(spots) == 26:
            break
    reach = [8, 22, 38, 54, 68, 80, 88, 90, 90, 90, 90, 90, 90, 90][i]
    # the ground behind the front, rimed: pale broken patches, drawn first
    if 1 <= i <= 11:
        fade = 1 if i <= 8 else (12 - i) / 4
        for q in range(34):
            a, r = rng.uniform(0, TAU), rng.uniform(10, 86)
            if r > reach - 4:
                rng.uniform(0, 1); rng.uniform(0, 1)
                continue
            x, y = CX + r * math.cos(a), CY + 6 + r * .92 * math.sin(a)
            rx, ry = rng.uniform(5, 11) * fade, rng.uniform(2.4, 4.6) * fade
            if rx > 2.4 and math.hypot(x - CX, y - CY) > 12:
                m = c.oval(x, y, rx, ry)
                c.line(m, "k"); c.flat(m, "m"); c.flat(c.oval(x - 1, y - .8, rx * .6, ry * .5) & m, "l")
    # the ice: each blade starts when the front passes it, grows fast, stands, then cracks and falls to chips
    for x, y, r, s, lean in sorted(spots, key=lambda p: p[1]):
        born = next((k for k in range(T) if [8, 22, 38, 54, 68, 80, 88, 90, 90, 90, 90, 90, 90, 90][k] >= r), 7) + 1
        age = i - born
        if age < 0:
            continue
        H = (14 + 16 * (r / 84)) * s                                     # taller toward the rim
        if age <= 4 and i <= 10:
            g = [.4, .8, 1.05, 1, 1][age]
            spike(c, x - 5 * s, y + 1, H * g * .55, 3.2 * s, lean - .15)
            spike(c, x + 6 * s, y + 2, H * g * .45, 3 * s, lean + .2)
            spike(c, x, y + 3, H * g, 4.6 * s, lean)
            if age == 0:
                for q in range(3):
                    c.bit(x + rng.uniform(-8, 8), y - rng.uniform(2, 10), "w", "l", 2)
        else:
            k = max(age - 4, i - 10)                                     # broken: stumps and tumbling chips
            if k == 1:
                spike(c, x, y + 3, H * .45, 4.6 * s, lean)
            for q in range(max(0, 5 - k * 1)):
                px, py = x + rng.uniform(-9, 9) * (1 + k * .3), y - rng.uniform(0, H * .8) / k + k
                if k >= 3:
                    c.bit(px, py, "l", "m", 2)
                else:
                    sz = rng.uniform(2.6, 4.4)
                    c.lit(c.poly([(px - sz, py), (px - .2 * sz, py - sz), (px + sz, py - .3 * sz), (px + .2 * sz, py + sz * .7)]), ["w", "l", "m"], "o")
    # the front itself: a broken wall of wind, big tongues leaning the way it runs, snow thrown ahead
    if front:
        n = 9 + i * 2
        for q in range(n):
            a = TAU * q / n + rng.uniform(-.2, .2) + i * .12
            r = front * rng.uniform(.86, 1.08)
            x, y = CX + r * math.cos(a), CY + r * .92 * math.sin(a)
            if not (8 < x < 184 and 8 < y < 184):
                continue
            size = rng.uniform(9, 17) * (1.15 - i * .05)
            deg = -math.degrees(a) + rng.choice((-55, 55, -70, 70))      # curled off the line of travel
            m = tear(c, x, y, size, size * rng.uniform(.4, .6), deg)
            c.lit(m, ["w", "w", "l", "l", "m"], "k", light=(-.6, -1))
            if q % 2 == 0:
                m2 = tear(c, x - 6 * math.cos(a), y - 5 * math.sin(a), size * .6, size * .3, deg + 30)
                c.lit(m2, ["w", "l", "m"], "k")
        for q in range(16 + i * 3):                                      # snow driven ahead of it and whirled behind
            a, r = rng.uniform(0, TAU), front * rng.uniform(.55, 1.22)
            x, y = CX + r * math.cos(a), CY + r * .92 * math.sin(a)
            if 4 < x < 188 and 4 < y < 188:
                c.bit(x, y, "w", "l", 2 if q % 3 else 3)
    if i <= 1:                                                           # the breath leaving the caster
        for q in range(7):
            a = TAU * q / 7 + i * .5
            m = tear(c, CX + 5 * math.cos(a), CY - 4 + 4 * math.sin(a), 12 + i * 5, 6 + i, -math.degrees(a))
            c.lit(m, ["w", "w", "l", "m"], "k")
    return c


def winter_storm():
    frames = [storm_frame(i) for i in range(14)]
    for r in range(3):
        for q in range(3):
            F = []
            for f in frames:
                a = C()
                a.g[:, :] = f.g[r * 64:(r + 1) * 64, q * 64:(q + 1) * 64]
                if not (a.g != ".").any():
                    a.bit(40, 40, "w", "l", 2)
                F.append(a)
            save(f"winter_storm_{r}{q}", f"Winter's Breath, one storm cut in nine: row {r}, column {q} (Fable, round 2)", ICE, F, mark="part")


ALL = {"green_bloom": green_bloom, "red_burst_a": lambda: red_burst("red_burst_a", 1, 0), "red_burst_b": lambda: red_burst("red_burst_b", 2, .5),
       "red_burst_c": lambda: red_burst("red_burst_c", 3, 1), "root_clasp": root_clasp, "winter_storm": winter_storm}

if __name__ == "__main__":
    for n in sys.argv[1:] or ALL:
        ALL[n]()
        print("drawn:", n)
