"""The Mystic's second batch of samples (Fable, 2026-12-26): Thornfield 54 (Jay: "thornfield looks almost the same as
a few others ive seen now"), Vinewall 34, Mass Mend 36 and Verdant Surge (the Lifebinder's first spell), which wore the
thorn burst or the one flower. Buffs (Mass Mend, Verdant Surge) are small and on the person.

  python art/effects/hand/layin/fable_m4.py [name ...]
"""
import math
import random
import sys

import numpy as np

from kit import C, save
from fable_mystic import tear

TAU = math.tau
TUSK = {"o": "140c08", "k": "3a2414", "b": "6e4a26", "t": "a8824a", "p": "e0c890", "w": "fff4d8", "d": "5a4630", "e": "8a7450"}


def tusk(c, x, y, h, lean, w=3.2):
    """one great thorn: a curved horn out of the ground, pale edge on the light side, a white point"""
    pts = [(x + lean * h * (k / 6) ** 1.8, y - h * k / 6) for k in range(7)]
    m = c.stroke(pts, w, .8)
    c.lit(m, ["p", "t", "t", "b", "k"], "o", light=(-.7, -.6))
    c.flat(c.oval(pts[-1][0], pts[-1][1] + 1, 1, 1.4) & m, "w")
    return m


def thorn_tusks(name, seed):
    """Thornfield, on each tile: the ground breaks and great hooked thorns drive up like tusks, all leaning the same
    way, stand, then sink back. Nothing like the small thorn burst: few, tall, pale, hard."""
    rng0 = random.Random(seed)
    lean = .34 if seed % 2 else -.34
    spikes = [(40 + rng0.uniform(-2, 2), 57, 27 + rng0.uniform(-2, 3), 0), (50 + rng0.uniform(-2, 2), 54, 19 + rng0.uniform(-2, 2), 1),
              (57 + rng0.uniform(-1, 2), 58, 14 + rng0.uniform(-1, 2), 1.6)]
    F = []
    for i in range(9):
        c, rng = C(), random.Random(seed * 3)
        for x, y, h, late in sorted(spikes, key=lambda s: s[1]):
            a = i - late
            if a < 0 or i == 8:
                continue
            g = [.45, 1.08, 1, 1, 1, .75, .4, .12, .1][min(8, int(a))] if i < 7 else [.4, .12][i - 7] * (1 if late == 0 else .5)
            if g > .15:
                tusk(c, x, y, h * g, lean)
            if a < 3:                                                     # broken ground thrown up round the root
                for q in range(3):
                    c.bit(x - 4 + q * 4 + rng.uniform(-1, 1), y - 1 - (2 - a) * rng.uniform(1, 3.5), "e", "d", 2 if q != 1 else 3)
            c.lit(c.oval(x, y + 1, 4.2, 1.6), ["d", "k"], "o") if .15 < g and a >= 1 else None
        if i == 8:
            for x, y, h, late in spikes:
                c.bit(x, y, "e", "d", 2)
        F.append(c)
    save(name, "Thornfield on each tile: great hooked thorns drive up out of the ground like tusks, stand and sink (Fable)", TUSK, F)


WATTLE = {"o": "160e06", "k": "3c2812", "b": "6a4a22", "t": "9c7438", "p": "ccaa60", "g": "3c6e2a", "l": "84c050"}


def vine_shoots():
    """Vinewall, on each tile of the wall (second drawing, 2026-12-26). The game's own dark brown vine wall lands on the
    same tiles at once and hid the first drawing (stakes and a woven hurdle), so this is made to be seen OVER it:
    bright green shoots burst out of the top and front edges of the tangle, lighter than anything in it, unfurl
    leaves, throw a few clear, and are gone in a second; the standing wall is left clean. Most of it sits in the top
    and left of the picture, which no later wall piece covers."""
    F = []
    pal = {"o": "14501c", "g": "4cc83c", "l": "a4f060", "w": "f0ffb0"}
    # (root x, root y, angle in degrees, length, curl): out of the top edge, the front (left) edge, a few lower down
    S = [(14, 16, 115, 15, .5), (26, 10, 80, 13, -.4), (38, 12, 100, 16, .3), (50, 10, 62, 14, -.5), (58, 20, 40, 11, .4),
         (8, 30, 165, 12, -.5), (10, 46, 195, 12, .4), (22, 58, 215, 10, -.3), (40, 36, 95, 9, .5), (52, 46, 30, 10, -.4)]
    for i in range(10):
        c, rng = C(), random.Random(5)
        grow = [.25, .55, .85, 1, 1, 1, .9, .6, .3, 0][i]
        for k, (x, y, deg, L, curl) in enumerate(S):
            gk = max(0, min(1, grow * (1.15 - .04 * k)))
            if gk <= 0:
                continue
            pts, a = [(x, y)], math.radians(deg)
            for s in range(1, 7):
                a += curl * .22
                pts.append((pts[-1][0] + math.cos(a) * L * gk / 6, pts[-1][1] - math.sin(a) * L * gk / 6))
            m = c.stroke(pts, 2.2, 1.2)
            c.lit(m, ["l", "g", "g"], "o", light=(-.4, -1))
            if i <= 1:                                              # the bud: a hard bright point
                c.bit(pts[-1][0], pts[-1][1], "w", "l", 2)
            if 2 <= i <= 7:                                         # leaves unfurl off the stem, a pair near the tip
                size = [0, 0, 3.4, 5, 5.6, 5.6, 5, 3.6][i]
                tx, ty = pts[-1]; mx, my = pts[3]
                d = math.degrees(a)
                c.lit(tear(c, tx, ty, size, size * .55, d + 35), ["w", "l", "g"], "o")
                c.lit(tear(c, mx, my, size * .85, size * .5, d - 70 if k % 2 else d + 80), ["l", "l", "g"], "o")
        if i >= 4:                                                  # a few leaves thrown clear, tumbling outward and down
            t = i - 4
            for q in range(6 if i < 8 else 3):
                x0, y0, deg = [(12, 8, 130), (30, 4, 95), (50, 6, 60), (4, 34, 175), (60, 28, 20), (34, 30, 250)][q]
                r = 3 + 2.6 * t
                x = x0 + r * math.cos(math.radians(deg)); y = y0 - r * math.sin(math.radians(deg)) + .35 * t * t
                if 2 < x < 61 and 2 < y < 61:
                    if i <= 7:
                        c.lit(tear(c, x, y, 4, 2.4, deg + 60 * t), ["w", "l", "g"], "o")
                    else:
                        c.bit(x, y, "l", "g" if i == 8 else None, 2)
        F.append(c)
    save("vine_shoots", "Vinewall on each tile: bright green shoots and leaves burst out of the top and front of the vine wall, throw a few leaves clear and are gone (Fable)", pal, F, mark="part")


STITCH = {"o": "3a2804", "d": "a8780c", "y": "f0c838", "w": "fff8c8", "g": "4c8a34", "l": "9cd868"}


def mend_stitch():
    """Mass Mend, on each person healed (a buff, small): a bright needle of light draws three gold stitches across
    the chest, pulls them tight with a glint, and they sink in."""
    F, y = [], 39
    xs = [35, 40, 45, 50]
    for i in range(8):
        c = C()
        n = [1, 2, 3, 3, 3, 3, 2, 0][i]
        tight = 1 if i >= 3 else 0
        for k in range(n if i < 6 else 3 if i == 6 else 0):
            if i == 6 and k == 0:
                continue
            x0, x1 = xs[k], xs[k + 1]
            hgt = 3.5 - 2 * tight
            m = c.stroke([(x0, y + 2), ((x0 + x1) / 2, y - hgt), (x1, y + 2)], 1.6, 1.6)
            c.line(m, "o"); c.flat(m, "y" if i < 6 else "d")
            c.flat(c.stroke([(x0 + 1, y + 1), ((x0 + x1) / 2, y - hgt)], 1, 1) & m, "w" if i < 5 else "y")
        if i <= 2:                                                        # the needle, leading the thread
            nx = xs[i + 1]
            m = c.stroke([(nx, y + 2), (nx + 6, y - 5)], 1.4, 1)
            c.line(m, "o"); c.flat(m, "w")
        if i == 3:                                                        # pulled tight: a glint at each end
            c.lit(c.star(xs[0], y + 2, 4, 1.4, 4, 0), ["w", "y"], "o")
            c.lit(c.star(xs[3], y + 2, 4, 1.4, 4, 0), ["w", "y"], "o")
        if i in (4, 5):
            c.lit(tear(c, 53, y - 5 - (i - 4) * 3, 4, 2.2, 70), ["l", "g"], "o")
        if i == 7:
            for x in xs[:3]:
                c.bit(x + 2, y + 1, "y", "d", 2)
        F.append(c)
    save("mend_stitch", "Mass Mend on each person healed: a needle of light draws three gold stitches across the chest (Fable)", STITCH, F)


FERN = {"o": "0c200c", "k": "24521c", "g": "3e8a2c", "l": "84cc4c", "p": "d0f490", "y": "f4e060"}


def fern_curl():
    """Verdant Surge, on each person healed (a buff, small): a fiddlehead pushes up beside the feet, uncurls into one
    fern frond with its leaflets opening pair by pair, tips gold, and bows away."""
    F, x0, y0 = [], 54, 58
    for i in range(9):
        c = C()
        g = [.25, .5, .75, 1, 1, 1, 1, .8, .4][i]
        curl = [1, .8, .5, .25, .1, .1, .1, .3, .6][i]
        n = max(3, int(10 * g))
        pts, ang, px, py = [], 100.0, x0, y0
        for k in range(n):
            pts.append((px, py))
            ang += 3 + curl * 46 * (k / n) ** 1.5 * (2.2 if k > n * .5 else .4)
            px += 2.4 * math.cos(math.radians(ang)); py -= 2.4 * math.sin(math.radians(ang))
        if i < 8:
            m = c.stroke(pts, 2.0, 1.0)
            c.lit(m, ["l", "g", "k"], "o", light=(-1, -.4))
        if 2 <= i < 8:
            for k in range(2, len(pts) - 1):
                if curl > .45 and k > len(pts) * .55:
                    continue
                (ax, ay), (bx, by) = pts[k - 1], pts[k]
                d = math.degrees(math.atan2(-(by - ay), bx - ax))
                L = (5.5 - 3.5 * k / len(pts)) * min(1, (i - 1) / 3)
                for s in (-1, 1):
                    lf = tear(c, bx, by, L, 1.9, d + s * 62)
                    c.lit(lf, ["p" if i in (4, 5) and k % 2 else "l", "g"], "o")
        if 3 <= i <= 6:
            c.bit(pts[-1][0], pts[-1][1], "y", "l", 2)
        if i == 8:
            c.bit(x0 - 3, y0 - 8, "l", "g", 2)
        F.append(c)
    save("fern_curl", "Verdant Surge on each person healed: a fiddlehead uncurls into one fern frond beside the feet (Fable)", FERN, F)


ALL = {"thorn_tusks_a": lambda: thorn_tusks("thorn_tusks_a", 1), "thorn_tusks_b": lambda: thorn_tusks("thorn_tusks_b", 2),
       "vine_shoots": vine_shoots, "mend_stitch": mend_stitch, "fern_curl": fern_curl}

if __name__ == "__main__":
    for n in sys.argv[1:] or ALL:
        ALL[n]()
        print("drawn:", n)
