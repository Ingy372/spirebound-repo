"""The third round of samples (Fable, 2026-12-26 night), one each, for spells that still wear a stock or shared look:
Vanguard Crescent Cut 12 and Rally Cry 15, Ranger Ambush Shot 22 and Keen Sight 13, Arcanist Forked Arc 12 and
Mana Ward 7, Mystic Purify 13. Attacks are big; the helping spells are small, on the person, short.

  python art/effects/hand/layin/fable_n2.py [name ...]
A figure on the struck tile has its middle near (42, 40), its feet near (42, 54); the tile itself is x and y 32 to 63.
"""
import math
import random
import sys

import numpy as np

from kit import C, save
from fable_mystic import tear

TAU = math.tau

# ------------------------------------------------------------------------------------------------ Vanguard
MOON = {"o": "141c2c", "k": "40546e", "s": "8ea4c0", "h": "d4e2f4", "w": "ffffff", "y": "ffe9a0"}


def crescent_edge():
    """Crescent Cut, on each of the three tiles in front: one pale moon-blade sweeps across the tile from the left
    shoulder to the right hip, bright at its leading edge, and leaves a thinning afterglow and a few bright filings."""
    F, x, y = [], 44, 42
    for i in range(8):
        c, rng = C(), random.Random(4)
        if i <= 4:                                            # the blade itself, sweeping round
            a0 = 170 - i * 40
            wide = [6, 10, 11, 9, 5][i]
            m = c.crescent(x, y, 19, a0, a0 - 115, wide, squash=.85)
            c.lit(m, ["w", "h", "s", "k"], "o", light=(.3, -1))
            tipa = math.radians(a0 - 115)
            c.lit(c.star(x + 19 * math.cos(tipa), y - 19 * .85 * math.sin(tipa), 5, 1.6, 4, i * 20), ["w", "y"], None)
        if 2 <= i <= 6:                                       # the afterglow where it has been
            a0 = 170 - (i - 2) * 40
            m = c.crescent(x, y, 19, min(190, a0 + 110), a0 + 5, [4.5, 4.5, 3.6, 2.6, 1.6][i - 2], squash=.85)
            c.lit(m, ["h", "s", "k"] if i < 5 else ["s", "k"], None)
        if i >= 3:
            for q in range([0, 0, 0, 5, 6, 5, 4, 3][i]):      # filings
                a = rng.uniform(-1.2, .6)
                d = 14 + (i - 3) * 2.5 + rng.uniform(-3, 3)
                c.bit(x + d * math.cos(a), y + d * .85 * math.sin(a) + (i - 3) * 1.5, "w" if q % 2 else "h", "s", 2 if q % 3 else 1)
        F.append(c)
    save("crescent_edge", "Crescent Cut on each tile: a pale moon-blade sweeps across, bright at its edge, leaving an afterglow and filings (Fable)", MOON, F)


FLAG = {"o": "1c0c0c", "D": "7a1418", "r": "c8282c", "p": "f06a5a", "y": "ffd84a", "a": "c88a1c", "t": "8a6a44"}


def rally_pennant():
    """Rally Cry (a help, small): a small red pennant with a gold edge snaps out beside each person hastened,
    whips twice in the wind of the charge, and is gone. It stands at the hip, clear of the name over the head."""
    F, px, py = [], 55, 56            # beside the hip, flying away from the body: the game draws the name over the head
    for i in range(8):
        c = C()
        up = [.4, .8, 1, 1, 1, 1, .8, .4][i]
        top = py - 22 * up
        if i == 7:                                            # gone in a few gold and red bits
            for q in range(5):
                c.bit(px - 4 + q * 3, py - 18 + (q % 2) * 5, "y" if q % 2 else "r", "a" if q % 2 else "D", 1 + q % 2)
            F.append(c)
            continue
        pole = c.stroke([(px, py), (px, top)], 1.4, 1.4)
        c.lit(pole, ["t"], "o")
        if 1 <= i <= 6:
            wave = [0, 2.5, -2, 2.5, -2, 1.5, 0][i]
            L = [0, 6, 8, 8.5, 8.5, 8, 6][i]
            pts = [(px, top + 1), (px + L * .5, top + 2 + wave), (px + L, top + 4 - wave), (px + L * .5, top + 7 + wave * .5), (px, top + 8)]
            m = c.poly(pts)
            c.lit(m, ["p", "r", "r", "D"], "o", light=(-.3, -1))
            c.flat(c.stroke([(px, top + 8), (px + L * .5, top + 7 + wave * .5), (px + L, top + 4 - wave)], 1.2, 1.2) & m, "y")
        c.flat(c.oval(px, top - 1, 1.6, 1.6), "y")
        if i in (2, 4):                                       # speed: two short gold strokes at the heels
            for k in (0, 1):
                c.flat(c.stroke([(34 + k * 4, 52 + k * 3), (40 + k * 4, 52 + k * 3)], 1.3, .5), "a")
        F.append(c)
    # Jay, 2026-12-26: "its to brief. the flag needs to present about 1 second longer." The same eight pictures; the
    # four in which it flies are played three more times before it comes down (12 more frames of 90 ms).
    F = F[:6] + F[2:6] * 3 + F[6:]
    save("rally_pennant", "Rally Cry: a small red pennant with a gold edge snaps out beside the hip and flies for about two seconds (Fable)", FLAG, F)


# ------------------------------------------------------------------------------------------------ Ranger
BUSH = {"o": "0c1a0c", "D": "1c4a1c", "g": "3a8a2c", "l": "86c84a", "k": "22262c", "s": "8e98a4", "w": "ffffff"}


def ambush_burst():
    """Ambush Shot: the shot nobody saw coming. Leaves are thrown open from the middle as if a bush had burst, and in
    the gap a black-steel broadhead flashes white where it bites; the leaves spin away and settle."""
    F, x, y = [], 42, 40
    rng0 = random.Random(9)
    leaves = [(TAU * k / 9 + rng0.uniform(-.2, .2), rng0.uniform(.8, 1.2), rng0.uniform(3.5, 5.5)) for k in range(9)]
    for i in range(9):
        c = C()
        d = [3, 9, 14, 18, 21, 23, 24, 25, 26][i]
        if i <= 2:                                            # the bite
            c.lit(c.star(x, y, [6, 11, 7][i], [2, 3.4, 2][i], 4, 45), ["w", "w", "s"], "k")
        if 1 <= i <= 4:                                       # the broadhead in the gap
            m = c.poly([(x - 9, y - 9), (x + 1, y - 3), (x + 4, y + 4), (x - 3, y + 1)])
            c.lit(m, ["s", "k", "k"], "o", light=(-.5, -1))
            c.flat(c.stroke([(x - 8, y - 8), (x + 3, y + 3)], .9, .9) & m, "w")
            c.flat(c.stroke([(x - 16, y - 16), (x - 8, y - 8)], 1.6, 1.6), "k")
        for k, (a, far, size) in enumerate(leaves):
            if i == 8 and k % 2:
                continue
            a2 = a + i * .12
            lx, ly = x + d * far * math.cos(a2), y + d * far * .85 * math.sin(a2) + max(0, i - 5) * 2.5
            s = size * (1 if i < 6 else .75)
            m = tear(c, lx, ly, s * 1.8, s, math.degrees(a2) + 90 + i * 35)
            c.lit(m, ["l", "g", "D"] if k % 3 else ["g", "D", "D"], "o", light=(-.5, -1))
        F.append(c)
    save("ambush_burst", "Ambush Shot: leaves thrown open as if a bush had burst, a black-steel broadhead flashing in the gap (Fable)", BUSH, F)


EYE = {"o": "2a1c08", "a": "b8862c", "y": "ffd84a", "p": "fff2b0", "w": "ffffff", "k": "40546e", "b": "8ad0ff"}


def keen_eye():
    """Keen Sight (a help, small): a small gold eye opens beside the shoulder, its blue iris glints once, and it
    closes. It keeps clear of the name and the spoken words over the head."""
    F, x, y = [], 51, 37              # beside the shoulder: the game draws the name and the spoken words over the head
    for i in range(8):
        c = C()
        o = [.15, .6, 1, 1, 1, 1, .6, .15][i]
        if i == 7:
            for q in range(4):
                c.bit(x - 7 + q * 4.5, y - 1 + (q % 2) * 2, "y", "a", 1 + q % 2)
            F.append(c)
            continue
        m = c.oval(x, y, 8, 4.6 * o)
        c.lit(m, ["w", "p", "y"], "o", light=(0, -1))
        if o > .5:
            iris = c.oval(x, y, 3, 3) & m
            c.lit(iris, ["b", "k"], None)
            c.flat(c.oval(x, y, 1.1, 1.1) & m, "o")
            if i == 3:
                c.flat(c.star(x - 1.5, y - 1.5, 3.4, 1, 4, 0), "w")
        for s in (-1, 1):                                     # lashes of light at the corners
            if 2 <= i <= 5:
                c.flat(c.stroke([(x + s * 8.5, y), (x + s * 12, y - 1)], 1.2, .5), "y")
        if i in (3, 4):
            for k in range(3):
                a = math.radians(60 + k * 30)
                c.flat(c.stroke([(x + 7 * math.cos(a), y - 6 * math.sin(a)), (x + 10 * math.cos(a), y - 9.5 * math.sin(a))], 1.1, .5), "a")
        F.append(c)
    save("keen_eye", "Keen Sight: a small gold eye opens above the head, its blue iris glints once, and it closes (Fable)", EYE, F)


# ------------------------------------------------------------------------------------------------ Arcanist
ARC = {"o": "1a0c3a", "V": "5a34c0", "v": "9a78f4", "l": "d4c4ff", "w": "ffffff"}


def bolt(c, pts, w, rng, jag=3.0):
    out = [pts[0]]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        n = max(2, int(math.dist((ax, ay), (bx, by)) / 5))
        for k in range(1, n + 1):
            t = k / n
            j = 0 if k == n else jag
            out.append((ax + (bx - ax) * t + rng.uniform(-j, j), ay + (by - ay) * t + rng.uniform(-j, j) * .5))
    return c.stroke(out, w, w * .6), out


def fork_arc():
    """Forked Arc: one bolt comes down the sky and forks in two above the target, both tines stabbing in, white at
    the core; it flickers twice with its tines changing, and leaves violet sparks crawling on the ground."""
    F, x, y = [], 42, 44
    for i in range(9):
        c, rng = C(), random.Random(20 + i // 2)
        if i == 0:                                            # the leader: a thin thread feeling its way down
            m, _ = bolt(c, [(x + 8, 2), (x + 2, 22), (x - 3, 34)], 1.4, rng)
            c.lit(m, ["l", "v"], None)
            F.append(c)
            continue
        i -= 1
        on = [1, 1, 0, 1, 1, 0, 0, 0][i]
        if on:
            fx_, fy = x + (2 if i < 2 else -3), 22
            trunk, _ = bolt(c, [(fx_ + 6, 2), (fx_, fy)], 3.4 if i < 2 else 2.6, rng)
            t1, _ = bolt(c, [(fx_, fy), (x - 8, y - 4), (x - 5, y + 6)], 3 if i < 2 else 2.2, rng, 2.2)
            t2, _ = bolt(c, [(fx_, fy), (x + 9, y - 6), (x + 6, y + 5)], 3 if i < 2 else 2.2, rng, 2.2)
            m = trunk | t1 | t2
            c.lit(m, ["l", "v", "V"], "o", light=(0, -1))
            thin = c.grow(~m)
            c.flat(m & ~thin, "w")                            # the white core
            for sx in (x - 5, x + 6):                         # where the tines bite
                c.lit(c.star(sx, y + 6, 6 if i < 2 else 4.5, 1.8, 6, i * 25), ["w", "l", "v"], "V")
        else:
            for sx in (x - 5, x + 6):
                c.flat(c.star(sx, y + 6, [0, 0, 4, 0, 0, 3.4, 2.4, 0][i] or 1, 1, 4, i * 30), "l")
        if i >= 2:                                            # sparks crawling on the ground
            for q in range([0, 0, 6, 6, 7, 6, 4, 3][i]):
                a = rng.uniform(0, TAU)
                d = 6 + (i - 2) * 2.2 + rng.uniform(0, 4)
                c.bit(x + d * math.cos(a), y + 8 + d * .4 * math.sin(a), "l" if q % 2 else "v", "V", 2 if q % 3 else 1)
        F.append(c)
    save("fork_arc", "Forked Arc: one bolt forks in two above the target, both tines stabbing in, and violet sparks crawl on the ground (Fable)", ARC, F)


GLASS = {"o": "0c1c4a", "B": "2a4cb0", "b": "5a8cf0", "l": "a8d0ff", "w": "ffffff"}


def ward_glass():
    """Mana Ward (a help, small): three small panes of blue glass slide in from the sides and click together into
    one shield-shaped pane in front of the chest; a white glint runs across it and it fades to an outline."""
    F, x, y = [], 42, 41
    def pane(c, cx, cy, s, ramp, o):
        m = c.poly([(cx - 6 * s, cy - 6 * s), (cx + 6 * s, cy - 6 * s), (cx + 6 * s, cy + 1 * s), (cx, cy + 8 * s), (cx - 6 * s, cy + 1 * s)])
        if ramp:
            c.lit(m, ramp, o, light=(-.6, -1))
        else:
            c.line(m, o)
        return m
    for i in range(8):
        c = C()
        if i <= 1:                                            # the panes sliding in
            off = [9, 4][i]
            for dx, dy in ((-off, -off * .3), (off, -off * .3), (0, off)):
                m = c.poly([(x + dx - 3, y + dy - 3), (x + dx + 3, y + dy - 3), (x + dx + 3, y + dy + 2), (x + dx, y + dy + 4), (x + dx - 3, y + dy + 2)])
                c.lit(m, ["l", "b", "B"], "o", light=(-.6, -1))
        elif i <= 5:
            s = [0, 0, 1.15, 1, 1, 1][i]
            m = pane(c, x, y, s, ["w", "l", "b", "b", "B"] if i == 2 else ["l", "b", "b", "B"], "o")
            c.flat(c.stroke([(x, y - 6 * s), (x, y + 7 * s)], .7, .7) & m, "B")       # the joins
            c.flat(c.stroke([(x - 6 * s, y - 1), (x + 6 * s, y - 1)], .7, .7) & m, "B")
            if i in (3, 4):                                   # the glint running across
                gx = x - 5 + (i - 3) * 7
                c.flat(c.stroke([(gx - 2, y + 4), (gx + 3, y - 6)], 1.6, 1.6) & m, "w")
        else:
            pane(c, x, y, 1, None, "b" if i == 6 else "B")
            if i == 7:
                c.g[(np.indices((64, 64)).sum(axis=0) % 2 == 0) & (c.g != ".")] = "."
        F.append(c)
    save("ward_glass", "Mana Ward: three small panes of blue glass click together into a shield at the chest, glint, and fade to an outline (Fable)", GLASS, F)


# ------------------------------------------------------------------------------------------------ Mystic
CLEAN = {"o": "123a5a", "B": "3a8ab8", "b": "8ad8f0", "w": "ffffff", "D": "2a3a1c", "m": "5a6a2c"}


def purify_wash():
    """Purify (a help, small): one clear drop falls on the head, and a thin ring of clean water washes down the body
    to the feet, pushing dark sickly motes out and away below it."""
    F, x = [], 42
    for i in range(8):
        c = C()
        if i <= 1:
            c.lit(tear(c, x, 12 + i * 9, 7, 3.6, 270), ["w", "b", "B"], "o", light=(-.6, -1))
        if i == 2:
            c.lit(c.star(x, 27, 6, 2, 6, 0), ["w", "b"], "B")
        if 2 <= i <= 6:                                       # the ring washing down
            ry = 28 + (i - 2) * 6.5
            R = 9 + (i - 2) * .6
            front = c.oval(x, ry, R, 3.4) & ~c.oval(x, ry - 1.6, R - 1.2, 2.6)
            c.lit(front, ["w", "b", "B"], "o" if i < 6 else None, light=(0, -1))
            for q in range(4):                                # the dark motes pushed out below it
                a = TAU * q / 4 + i * .5
                d = R + 3 + (i - 2)
                c.bit(x + d * math.cos(a), ry + 4 + 2 * math.sin(a), "m", "D", 2 if q % 2 else 1)
        if i == 7:
            for q in range(5):
                c.bit(x - 10 + q * 5, 56 + q % 2 * 2, "b", "B", 1 + q % 2)
        F.append(c)
    save("purify_wash", "Purify: a clear drop falls on the head and a thin ring of clean water washes down the body, pushing dark motes out (Fable)", CLEAN, F)


ALL = {f.__name__: f for f in (crescent_edge, rally_pennant, keen_eye, fork_arc, purify_wash)}

if __name__ == "__main__":
    for n in sys.argv[1:] or ALL:
        ALL[n]()
        print("drawn:", n)
