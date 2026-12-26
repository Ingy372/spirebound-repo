"""Floor 1's remaining spell art as samples (Fable, 2026-12-25). Jay: "knock out all of the remaining artwork for
floor 1. remember, samples. once the sample is approved then we will draw all facing and everything else needed."

A. What each weapon family shoots (PL19), one idea each, EAST only (the north-east picture is the east one turned by
   the script so the tool has it; no other direction is drawn until his yes). On the first roughs: "all of this looks
   like its from a totall different game". So these are the size and shading of Tibia's own missiles: a few pixels
   thick, one dark line round them, two or three tones.
B. One attack each for the Vanguard (Rending Blow), the Ranger (Double Nock) and the Arcanist (Sundering Bolt).

  python art/effects/hand/layin/fable_f1.py [name ...]
"""
import math
import random
import sys

import numpy as np

from kit import C, save
from fable_mystic import tear

TAU = math.tau


# ------------------------------------------------------------------------------------------------ missiles
def outline(g, ch="o"):
    f = g != "."
    n = np.zeros_like(f)
    n[1:] |= f[:-1]; n[:-1] |= f[1:]; n[:, 1:] |= f[:, :-1]; n[:, :-1] |= f[:, 1:]
    g[n & ~f] = ch
    return g


def turned(g):
    """the east drawing turned to north-east (fill only, nearest pixel, then outlined again)"""
    out = np.full((32, 32), ".", dtype="<U1")
    c, s = math.cos(math.radians(45)), math.sin(math.radians(45))
    for y in range(32):
        for x in range(32):
            dx, dy = x - 15.5, y - 15.5
            sx, sy = dx * c - dy * s + 15.5, dx * s + dy * c + 15.5        # where this pixel was before the turn
            ix, iy = int(round(sx)), int(round(sy))
            if 0 <= ix < 32 and 0 <= iy < 32:
                out[y, x] = g[iy, ix]
    return out


def missile(name, about, pal, pix, ne_pix=None):
    """pix: {(x, y): letter} for the east drawing, 32 x 32, no outline (it is added: 'o'). ne_pix: the north-east
    drawing by hand; without it the east one is turned (fine for round things). The tool makes the other seven
    directions from these two by quarter turns and mirrors, as Tibia's own are."""
    e = np.full((32, 32), ".", dtype="<U1")
    for (x, y), ch in pix.items():
        e[y, x] = ch
    ne = turned(e)
    if ne_pix:
        ne = np.full((32, 32), ".", dtype="<U1")
        for (x, y), ch in ne_pix.items():
            ne[y, x] = ch
    frames = []
    for g in (outline(e), outline(ne)):
        c = C()
        c.g[32:, 32:] = g
        frames.append(c)
    save(name, about, pal, frames, mark="missile e ne")


def run(pix, y, x0, s):
    for i, ch in enumerate(s):
        if ch != ".":
            pix[(x0 + i, y)] = ch
    return pix


def hearth_sparks():
    p = {}
    run(p, 14, 18, "raaar")
    run(p, 15, 16, "raayyyyaar")
    run(p, 16, 15, "raayywwwyyaa")
    run(p, 17, 16, "raayyyyaar")
    run(p, 18, 18, "raaar")
    run(p, 10, 8, "ya"); run(p, 11, 8, "ar")                 # three sparks tumbling behind it
    run(p, 20, 10, "ya"); run(p, 21, 10, "ar")
    run(p, 15, 4, "ar"); run(p, 16, 4, "rr")
    missile("hearth_sparks", "what the Wand of Hearth Sparks shoots: a hearth ember with three sparks behind it (Fable)",
            {"o": "3a1206", "r": "c8421a", "a": "f08a1c", "y": "ffd24a", "w": "fff6c8"}, p)


def moss_clod():
    """Jay on the reed: "the reed is almost seen as an arrow. it needs to be something else." Nothing long or
    straight: a round clod of wet moss and root, two drops shaken off behind it."""
    p = {}
    run(p, 11, 17, "llg")
    run(p, 12, 15, "lpllggD")
    run(p, 13, 14, "lppllgggD")
    run(p, 14, 13, "llplgbggDD")
    run(p, 15, 13, "lllggsbgDD")
    run(p, 16, 13, "glggggDgDD")
    run(p, 17, 13, "ggbsgDgDDD")
    run(p, 18, 14, "gDgbDDDD")
    run(p, 19, 15, "DDDDDD")
    run(p, 20, 17, "DD")
    run(p, 9, 20, "s"); run(p, 10, 19, "sb")                    # root threads sticking out of it
    run(p, 21, 14, "bs"); run(p, 22, 13, "s")
    run(p, 12, 24, "s"); run(p, 13, 23, "b")
    run(p, 14, 8, "lg"); run(p, 15, 8, "gD")                    # two drops thrown off behind
    run(p, 19, 5, "lg"); run(p, 20, 5, "gD")
    missile("moss_clod", "what the Reedroot Rod shoots: a round clod of wet moss and root, two drops shaken off behind it (Fable)",
            {"o": "101a0a", "D": "2a5a1e", "g": "5a9a3a", "l": "a4d86a", "p": "e4f4b0", "b": "6a4420", "s": "a8804a"}, p)


def warden_arrow():
    p = {}
    run(p, 16, 5, "nnttttttttttttttt")                         # the shaft
    run(p, 14, 20, "h"); run(p, 18, 20, "h")                   # a broad steel head
    run(p, 15, 20, "www"); run(p, 16, 22, "www"); run(p, 17, 20, "hhh")
    run(p, 13, 5, "gl"); run(p, 14, 6, "glg"); run(p, 15, 8, "gl")      # green fletching, two vanes
    run(p, 19, 5, "gg"); run(p, 18, 6, "ggg"); run(p, 17, 8, "gg")
    q = {}
    for k in range(15):
        q[(7 + k, 24 - k)] = "n" if k < 2 else "t"
    for xy in ((22, 7), (23, 7), (24, 7), (21, 8), (22, 8), (22, 9), (24, 6), (25, 6), (23, 6)):
        q[xy] = "w"
    for xy in ((23, 8), (24, 8), (23, 9), (24, 9), (23, 10), (25, 7)):
        q[xy] = "h"
    for xy in ((6, 23), (6, 22), (7, 22), (7, 21), (8, 21)):
        q[xy] = "l"
    for xy in ((8, 25), (9, 25), (9, 24), (10, 24), (10, 23)):
        q[xy] = "g"
    missile("warden_arrow", "what the Trailwarden Bow shoots: a pale arrow with a broad steel head and green fletching (Fable)",
            {"o": "14140c", "n": "5a3c1c", "t": "e8d8a8", "h": "8a94a8", "w": "f4f8ff", "g": "2e7a2a", "l": "7cc850"}, p, q)


def warden_bolt():
    p = {}
    run(p, 15, 10, "nttgtttttt"); run(p, 16, 10, "nbbDbbbbbb")       # short and thick, a green band
    run(p, 14, 20, "h"); run(p, 15, 20, "www"); run(p, 16, 20, "hhhh"); run(p, 17, 20, "k")   # a square iron head
    run(p, 13, 10, "kk"); run(p, 18, 10, "kk")                       # two stiff leather vanes
    q = {}
    for k in range(8):
        q[(11 + k, 21 - k)] = "n" if k == 0 else "g" if k == 3 else "t"
        q[(12 + k, 21 - k)] = "n" if k == 0 else "D" if k == 3 else "b"
    for k in range(8, 11):
        q[(11 + k, 21 - k)] = "w"; q[(12 + k, 21 - k)] = "h"
    q[(19, 12)] = "w"; q[(22, 12)] = "h"; q[(22, 10)] = "w"
    for xy in ((10, 20), (10, 19), (13, 22), (13, 23)):
        q[xy] = "k"
    missile("warden_bolt", "what the Trailwarden Crossbow shoots: a short thick bolt with a square iron head (Fable)",
            {"o": "14140c", "n": "3a2610", "t": "b88a50", "b": "7a5228", "g": "7cc850", "D": "2e7a2a", "h": "8a94a8", "w": "f4f8ff", "k": "4a4034"}, p, q)


def warden_spear():
    p = {}
    run(p, 15, 2, "ntttttttgltttttttttttt"); run(p, 16, 2, "nbbbbbbbDgbbbbbbbbbbbb")   # a long shaft, a green wrap
    run(p, 13, 24, "ww"); run(p, 14, 23, "wwww"); run(p, 15, 23, "wwwwww.")                # a leaf blade
    run(p, 16, 23, "hhhhhhh"); run(p, 17, 23, "hhhh"); run(p, 18, 24, "hh")
    q = {}
    for k in range(18):
        wrap = k in (7, 8)
        q[(3 + k, 28 - k)] = "n" if k == 0 else ("l" if k == 8 else "g") if wrap else "t"
        q[(4 + k, 28 - k)] = "n" if k == 0 else "D" if wrap else "b"
    for xy in ((21, 10), (22, 9), (21, 8), (23, 8), (22, 7), (24, 7), (23, 6), (25, 6), (26, 5), (22, 8), (23, 7), (24, 6), (20, 9), (21, 9)):
        q[xy] = "w"
    for xy in ((22, 10), (23, 10), (24, 9), (25, 8), (26, 7), (23, 9), (24, 8), (25, 7), (22, 11), (26, 6)):
        q[xy] = "h"
    missile("warden_spear", "what a thrown Trailwarden Spear looks like: a long shaft with a green wrap and a leaf blade (Fable)",
            {"o": "14140c", "n": "3a2610", "t": "b88a50", "b": "7a5228", "g": "7cc850", "l": "c0f090", "D": "2e7a2a", "h": "8a94a8", "w": "f4f8ff"}, p, q)


# ------------------------------------------------------------------------------------------------ their small hits
X, Y = 48, 46                                                  # the middle of the struck tile


def chips(c, rng, n, d, a, b, size=2, squash=.8, up=0):
    for q in range(n):
        ang = TAU * q / n + rng.uniform(-.3, .3)
        c.bit(X + d * rng.uniform(.8, 1.15) * math.cos(ang), Y - up + d * squash * rng.uniform(.8, 1.15) * math.sin(ang), a, b, size)


def hearth_pop():
    F, pal = [], {"o": "3a1206", "r": "c8421a", "a": "f08a1c", "y": "ffd24a", "w": "fff6c8"}
    for i in range(5):
        c, rng = C(), random.Random(2)
        if i == 0:
            c.lit(c.star(X, Y, 7, 2.8, 4, 0), ["w", "y", "a"], "o")
        elif i == 1:
            c.lit(c.star(X, Y, 11, 4.4, 6, 20, wob=(.2, 0, .3, .1, .25, 0)), ["y", "a", "a", "r"], "o")
            c.lit(c.star(X, Y, 5.5, 2.6, 4, 0), ["w", "y"], None)
            chips(c, rng, 5, 11, "y", "a")
        elif i == 2:
            c.lit(c.star(X, Y, 6.5, 2.8, 5, 50), ["a", "r"], "o")
            chips(c, rng, 6, 12.5, "y", "a", 3)
        elif i == 3:
            chips(c, rng, 6, 14.5, "a", "r")
        else:
            chips(c, rng, 3, 15, "r", None)
        F.append(c)
    save("hearth_pop", "where the Wand of Hearth Sparks hits: a small pop of orange with gold sparks (Fable)", pal, F)


def reed_splash():
    F, pal = [], {"o": "16200c", "D": "2a5a1e", "g": "5a9a3a", "l": "a4d86a", "p": "e4f4b0", "b": "6a4420", "s": "a8804a"}
    for i in range(6):
        c, rng = C(), random.Random(8)
        h = [3, 8, 12, 13, 11, 8][i]
        if i <= 1:
            c.lit(c.oval(X, Y + 3 - i, 5 + i * 2, 3), ["p", "l", "g"], "o")
        for q in range(6):                                  # drops thrown up and out, then falling
            if i >= 4 and q % 2:
                continue
            ang = math.radians(25 + q * 26 + rng.uniform(-8, 8))
            d = h * rng.uniform(.8, 1.2)
            x, y = X + d * math.cos(ang) * 1.1, Y + 2 - d * math.sin(ang) + (max(0, i - 3) ** 2) * 2
            if i == 0:
                continue
            if i >= 5:
                c.bit(x, y, "l", "g", 2)
            else:
                c.lit(tear(c, x, y, 5.4 - i * .4, 3.6 - i * .2, 270 if i >= 3 else math.degrees(ang) + 180), ["p", "l", "g"], "o")
        if 1 <= i <= 3:                                     # brown root threads flung with them
            for s, lift in ((-1, 1.0), (1, .7)):
                x0, y0 = X + s * (4 + i * 3), Y - (2 + i * 3) * lift
                m = c.stroke([(x0, y0), (x0 + s * 4, y0 - 3)], 2, 1.4)
                c.line(m, "o"); c.flat(m, "s" if s < 0 else "b")
        F.append(c)
    save("reed_splash", "where the Reedroot Rod hits: green drops and root threads thrown up (Fable)", pal, F)


def bolt_punch():
    F, pal = [], {"o": "14140c", "k": "5a6070", "h": "a0a8b8", "w": "f4f8ff", "t": "b88a50"}
    for i in range(5):
        c, rng = C(), random.Random(5)
        if i == 0:
            c.lit(c.star(X, Y, 5.5, 2.2, 4, 0), ["w", "w", "h"], "o")
        elif i == 1:
            c.lit(c.star(X, Y, 10, 2.8, 4, 0), ["w", "w", "h", "k"], "o")
            c.lit(c.star(X, Y, 6, 2.4, 4, 45), ["w", "h"], "o")
            chips(c, rng, 4, 9, "w", "h", 2)
        elif i == 2:
            chips(c, rng, 7, 9, "w", "h", 3); chips(c, rng, 3, 5, "t", "o", 2)   # steel chips and two splinters of the bolt
        elif i == 3:
            chips(c, rng, 7, 12.5, "h", "k")
        else:
            chips(c, rng, 3, 14, "k", None)
        F.append(c)
    save("bolt_punch", "where a crossbow bolt hits: a hard white punch mark and steel chips (Fable)", pal, F)


def spear_dust():
    F, pal = [], {"o": "4a3a22", "d": "8a7448", "t": "c0aa78", "p": "ece0bc"}
    for i in range(6):
        c, rng = C(), random.Random(9)
        for q in range(4):                                  # low puffs of dust kicked out along the ground, thinning
            s = (-1, 1, -1, 1)[q] * (1 + q // 2 * .7)
            x = X + s * (3 + i * 2.6)
            y = Y + 6 - (q // 2) * 3 - [0, 2, 3, 3.5, 3.5, 3][i]
            r = [2.2, 3.8, 4.6, 4.2, 3, 0][i] * (1 - q * .12)
            if r < 2.2:
                if i >= 4:
                    c.bit(x, y, "t", "d", 2)
                continue
            m = c.oval(x, y, r * 1.25, r) | c.oval(x + s * r * .7, y - r * .4, r * .7, r * .6)
            c.lit(m, ["p", "t", "t", "d"], "o", light=(-.4, -1))
        if i <= 1:
            c.lit(c.star(X, Y + 2, 4.5 + i, 1.8, 4, 0), ["p", "t"], "o")
        F.append(c)
    save("spear_dust", "where a thrown spear lands: a kick of dust along the ground (Fable)", pal, F)


# ------------------------------------------------------------------------------------------------ Rending Blow
def rending_tear():
    """Vanguard, Rending Blow (second drawing, 2026-12-26; Jay on the first: "it almost looks like a crown is being
    dropped on the target"). Nothing shaped like an object comes down: one ragged tear opens across the target the way
    the blow travels (from the Vanguard's side, through the body), thin where it starts and widest in the middle; a
    short burst is thrown out on the far side; the wound hangs open a moment and drips."""
    F, pal = [], {"o": "2a0408", "d": "5a0a10", "r": "c41e24", "p": "ff6a50", "f": "ffc8a8", "y": "ffe9a0"}
    A, B = (22, 28), (52, 47)
    L = math.hypot(B[0] - A[0], B[1] - A[1])
    ux, uy = (B[0] - A[0]) / L, (B[1] - A[1]) / L
    nx, ny = -uy, ux                                            # towards the lower lip
    N, r0 = 16, random.Random(31)
    up = [r0.uniform(.4, 1.45) for _ in range(N + 1)]           # torn, uneven lips: no two steps alike
    lo = [r0.uniform(.4, 1.45) for _ in range(N + 1)]

    def lips(p, ws, W=4.4):
        U, D = [], []
        for k in range(N + 1):
            s = k / N * p
            prof = math.sin(math.pi * (k / N) ** 1.25) ** .75   # thin at the start, widest a little past the middle
            x, y = A[0] + ux * L * s, A[1] + uy * L * s
            U.append((x - nx * W * ws * prof * up[k], y - ny * W * ws * prof * up[k]))
            D.append((x + nx * W * ws * prof * lo[k], y + ny * W * ws * prof * lo[k]))
        return U, D

    for i in range(11):
        c, rng = C(), random.Random(12)
        p = [.34, .68, 1, 1, 1, 1, 1, 1, 1, 0, 0][i]
        ws = [.4, .75, 1.05, 1.15, 1.1, 1.05, 1, .8, .45, 0, 0][i]
        if p:
            U, D = lips(p, ws)
            m = c.poly(U + D[::-1])
            c.line(m, "o"); c.flat(m, "r")
            if ws >= .7:                                        # the depth of it, and the lit upper lip
                U2, D2 = lips(p, ws * .66)
                c.flat(c.poly(U2 + D2[::-1]) & m, "d")
                U3, D3 = lips(p, ws * .3)
                c.flat(c.poly(U3 + D3[::-1]) & m, "o")
                c.flat(c.stroke(U[2:-2], 1.1, 1.1) & m, "p")
            if 2 <= i <= 4:                                     # two strands still holding across the gap, then gone
                for k in ((5, 11) if i < 4 else (11,)):
                    c.flat(c.stroke([U[k], D[k + 1]], 1, 1) & m, "p" if i == 2 else "r")
            if i <= 1:                                          # the point of the blow, leading the tear
                tx, ty = A[0] + ux * L * p, A[1] + uy * L * p
                c.lit(c.star(tx + 1, ty + 1, 5 - i, 1.8, 4, 30), ["y", "f", "p"], "o")
        if 2 <= i <= 5:                                         # the burst thrown out past the far end
            t = i - 2
            if t == 0:
                c.lit(c.poly([(B[0] - 2, B[1] - 4), (B[0] + 9, B[1] + 1), (B[0] + 4, B[1] + 3), (B[0] + 8, B[1] + 8), (B[0] + 1, B[1] + 5), (B[0] - 4, B[1] + 3)]), ["p", "r", "r", "d"], "o")
            for q in range([6, 8, 7, 4][t]):
                ang = math.atan2(uy, ux) + (q / [6, 8, 7, 4][t] - .5) * 1.7 + rng.uniform(-.12, .12)
                d = (5 + 2.6 * t) * rng.uniform(.75, 1.15)
                x, y = B[0] + d * math.cos(ang), B[1] + d * math.sin(ang) + t * t * .5
                if x < 62 and y < 61:
                    if t <= 2 and q % 2 == 0:
                        c.lit(tear(c, x, y, 4.5, 2.6, math.degrees(-ang) + 180), ["p", "r", "d"], "o")
                    else:
                        c.bit(x, y, "r" if t < 3 else "d", "d" if t < 2 else None, 2)
        if i >= 4:                                              # it drips off the lower lip
            for q, k in enumerate((4, 7, 10, 13)):
                start = 4 + q % 2 + (q == 3)
                if i < start:
                    continue
                s = k / N
                x = A[0] + ux * L * s + nx * 3
                y = A[1] + uy * L * s + ny * 3 + 2 + (i - start) * (2.6 + .5 * q)
                if y < 61:
                    if i - start <= 3 and i <= 8:
                        c.lit(tear(c, x, y, 4, 2.4, 270), ["p", "r", "d"], "o")
                    else:
                        c.bit(x, y, "r", "d" if i <= 9 else None, 2)
        F.append(c)
    save("rending_tear", "Rending Blow: one ragged tear opens across the target the way the blow travels, a burst is thrown out the far side, and the wound hangs open and drips (Fable)", pal, F)


# ------------------------------------------------------------------------------------------------ Double Nock
def twin_thunk():
    """Ranger, Double Nock, where it lands: two arrows stand in the target, crossed, quivering, feathers knocked loose."""
    F, pal = [], {"o": "14140c", "n": "5a3c1c", "t": "e8d8a8", "g": "2e7a2a", "l": "7cc850", "w": "f4f8ff", "h": "8a94a8"}
    for i in range(7):
        c, rng = C(), random.Random(4)
        shake = [0, 2, -2, 1, -1, 0, 0][i]
        if i <= 4:
            for k, (ex, ey) in enumerate(((27, 25), (24, 35))):       # each shaft from its tail to where it bit in
                if i == 0 and k:
                    continue
                tx, ty = 45 - k * 2, 39 + k * 7
                ex2, ey2 = ex + shake * (1 if k else -1), ey + shake
                m = c.stroke([(ex2, ey2), (tx, ty)], 1.3, 1.3)
                c.line(m, "o"); c.flat(m, "t")
                for s in (-1, 1):                                    # fletching at the tail
                    px, py = ex2 + (tx - ex2) * .12, ey2 + (ty - ey2) * .12
                    ang = math.degrees(math.atan2(-(ty - ey2), tx - ex2))
                    c.lit(tear(c, px, py, 4.6, 2.2, ang + 180 + s * 30), ["l", "g"], "o")
                if i <= 1:                                           # the bite: a white knock where it went in
                    c.lit(c.star(tx, ty, 5 - i, 1.8, 4, 20 + k * 30), ["w", "w", "h"], "o")
        if 1 <= i <= 5:                                              # feathers and splinters knocked loose
            for q in range(5):
                ang = TAU * q / 5 + .4
                d = 6 + i * 3
                x, y = 46 + d * math.cos(ang), 42 + d * .8 * math.sin(ang) + i
                if q % 2 and i <= 4:
                    c.lit(tear(c, x, y, 4.5, 2.4, math.degrees(ang) + i * 40), ["l", "g"], "o")
                else:
                    c.bit(x, y, "t", "n", 2)
        if i == 5:
            for k in range(2):
                c.bit(45 - k * 2, 39 + k * 7, "t", "n", 3)
        if i == 6:
            c.bit(46, 43, "t", "n", 2); c.bit(52, 49, "g", None, 2)
        F.append(c)
    save("twin_thunk", "Double Nock where it lands: two arrows stand side by side in the target and shiver, feathers knocked loose (Fable)", pal, F)


# ------------------------------------------------------------------------------------------------ Sundering Bolt
VIO = {"o": "1c0a38", "k": "4a1e8a", "m": "8a4ae0", "l": "c69cff", "w": "f8eeff", "y": "ffe890"}


def sunder_bolt():
    p = {}
    zig = [(4, 18), (9, 13), (12, 17), (17, 12), (20, 16), (27, 15)]             # a forked wedge of lightning
    for k in range(len(zig) - 1):
        (x0, y0), (x1, y1) = zig[k], zig[k + 1]
        n = max(abs(x1 - x0), abs(y1 - y0))
        for s in range(n + 1):
            x, y = round(x0 + (x1 - x0) * s / n), round(y0 + (y1 - y0) * s / n)
            for dy, ch in ((-1, "l"), (0, "w"), (1, "m")):
                if (x, y + dy) not in p or ch == "w":
                    p[(x, y + dy)] = ch
    run(p, 14, 24, "ww"); run(p, 16, 24, "ll")                                    # a heavier head
    for x, y in ((13, 20), (14, 21), (15, 22), (21, 19), (22, 20)):                # two small forks off the back
        p[(x, y)] = "l"
    missile("sunder_bolt", "Sundering Bolt in flight: a jagged wedge of violet lightning (Fable, east only)", {k: VIO[k] for k in "omlw"}, p)


def sunder_break():
    """Arcanist, Sundering Bolt, where it lands: the bolt splits a shell of violet glass round the target down the
    middle, and the two halves fall apart and shatter. The spell strips protection; this is that, shown."""
    F = []
    cx, cy = 43, 40
    for i in range(10):
        c, rng = C(), random.Random(15)
        if i <= 1:                                              # the strike: a white crack from above to the ground
            pts = [(cx + 1, 14), (cx - 3, 22), (cx + 2, 30), (cx - 2, 38), (cx + 3, 46), (cx, 56)]
            n = 4 if i == 0 else 6
            m = c.stroke(pts[:n], 3.4, 2.4)
            c.line(m, "m"); c.flat(m, "w")
            c.lit(c.star(pts[n - 1][0], pts[n - 1][1], 6, 2.4, 5, 10), ["w", "y", "l"], "k")
        if 1 <= i <= 6:                                         # the shell: two half-domes, lit, cracked, parting and tipping
            part = [0, 0, 1.5, 4, 7.5, 11, 14][i]
            tip = [0, 0, 4, 10, 18, 28, 40][i]
            drop = [0, 0, 0, 1, 3, 6, 10][i]
            for s in (-1, 1):
                pts = []
                for q in range(9):                               # a quarter and more of an oval, from the top round to the foot
                    a = math.radians(90 + s * (q * 11.5))
                    pts.append((14 * math.cos(a), -19 * math.sin(a)))
                pts += [(s * 9, 8), (s * 2, 6), (s * 3.5, -6), (s * 1, -12)]         # a jagged inner edge where it split
                ang = math.radians(s * tip)
                P = [(cx + s * part + x * math.cos(ang) - (y - 10) * math.sin(ang), cy + 2 + drop + 10 + x * math.sin(ang) + (y - 10) * math.cos(ang)) for x, y in pts]
                m = c.poly(P)
                if i <= 5:
                    c.lit(m, ["w", "l", "l", "m", "m", "k"], "o", light=(-.7, -1))
                    inner = c.poly([(cx + s * part + (x * .45) * math.cos(ang) - (y * .45 - 10) * math.sin(ang) + s * 2, cy + 2 + drop + 10 + (x * .45) * math.sin(ang) + (y * .45 - 10) * math.cos(ang)) for x, y in pts])
                    c.g[inner & m] = "."                        # glass: you see through the middle of each half
                    edge = m & C.grow(inner & m)
                    c.flat(edge & m & ~inner, "k")
                else:                                           # the halves have hit the ground: big shards
                    for q in range(5):
                        x, y = cx + s * (10 + q * 3.2), 50 + rng.uniform(-3, 5)
                        sz = rng.uniform(3, 5)
                        c.lit(c.poly([(x - sz, y), (x - .2 * sz, y - sz), (x + sz, y - .3 * sz), (x + .2 * sz, y + sz * .7)]), ["w", "l", "m"], "o")
            if i <= 3:
                c.flat(c.stroke([(cx, cy - 16), (cx, cy + 14)], 1.6, 1.6), "w")      # the split itself, white hot
        if i >= 7:                                              # shards skitter and wink out
            k = i - 7
            for q in range(8 - k * 3):
                x = cx + (q - 3.5) * (6 + k * 1.5) + rng.uniform(-2, 2)
                y = 52 + rng.uniform(-3, 5)
                if 4 < x < 60:
                    c.bit(x, y, "l" if q % 2 else "w", "m", 2 if k else 3)
        if 2 <= i <= 5:                                         # sparks off the break
            for q in range(4):
                c.bit(cx + rng.uniform(-6, 6), cy - 14 + rng.uniform(0, 26) + i, "y", None, 2)
        F.append(c)
    save("sunder_break", "Sundering Bolt where it lands: a shell of violet glass round the target is split down the middle and falls apart (Fable)", VIO, F)


def sunder_gather():
    """Sundering Bolt on the caster: violet sparks snap inward to a point at the chest and are gone. Small."""
    F = []
    for i in range(5):
        c, rng = C(), random.Random(6)
        d = [15, 10, 5, 0, 0][i]
        if i <= 2:
            for q in range(6):
                a = TAU * q / 6 + i * .5
                x, y = 42 + d * math.cos(a), 38 + d * .9 * math.sin(a)
                m = c.stroke([(x, y), (x + 4 * math.cos(a + .6), y + 4 * math.sin(a + .6)), (x + 7 * math.cos(a), y + 7 * math.sin(a))], 2, 1.4)
                c.line(m, "k"); c.flat(m, "l")
        if i == 3:
            c.lit(c.star(42, 38, 8, 2.6, 4, 0), ["w", "w", "l", "m"], "k")
        if i == 4:
            for q in range(4):
                c.bit(42 + rng.uniform(-6, 6), 38 + rng.uniform(-6, 6), "l", "m", 2)
        if i == 2:
            c.lit(c.star(42, 38, 4, 1.8, 4, 45), ["w", "l"], "k")
        F.append(c)
    save("sunder_gather", "Sundering Bolt on the caster: violet sparks snap in to a point at the chest (Fable)", {k: VIO[k] for k in "kmlw"}, F)


ALL = {f.__name__: f for f in (hearth_sparks, warden_arrow, warden_bolt, warden_spear, hearth_pop, bolt_punch,  # the rod: fable_redo.py (spore_puff)
                               spear_dust, rending_tear, twin_thunk, sunder_bolt, sunder_break, sunder_gather)}

if __name__ == "__main__":
    for n in sys.argv[1:] or ALL:
        ALL[n]()
        print("drawn:", n)
