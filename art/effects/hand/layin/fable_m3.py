"""The Mystic's next four samples (Fable, 2026-12-26): the lowest four up to level 55 that still share a look.
Sapdrain 11 and Bramble Patch 25 wore the thorn burst; Springtide 17 wore the one flower; Barkskin 32 the thorn burst.
Buffs (Springtide, Barkskin) are small and on the person: Jay, "lets keep buffs visable much smaller scale".

  python art/effects/hand/layin/fable_m3.py [name ...]
"""
import math
import random
import sys

import numpy as np

from kit import C, save
from fable_mystic import tear

TAU = math.tau
SAP = {"o": "2a1404", "d": "8a4a08", "a": "d88a18", "y": "ffc840", "w": "fff4c0", "g": "3c6a24", "l": "86c050"}


def drop(c, x, y, s, up=True):
    """a bead of sap: round belly, a pulled tail, one white glint"""
    m = c.oval(x, y, s, s) | c.poly([(x - s * .7, y - s * .2 * (1 if up else -1)), (x + s * .7, y - s * .2 * (1 if up else -1)), (x, y + (s * 2.4 if up else -s * 2.4))])
    c.lit(m, ["w", "y", "a", "a", "d"], "o", light=(-.6, -1))
    return m


def sap_draw():
    """Sapdrain: amber sap wells out of the target in fat beads and is pulled up and away in a string toward the
    caster's side, leaving the body drained pale for a beat."""
    F, x, y = [], 42, 42
    rng0 = random.Random(4)
    beads = [(rng0.uniform(-8, 8), rng0.uniform(-9, 10), rng0.uniform(2.2, 3.4), k * .7) for k in range(6)]
    for i in range(10):
        c, rng = C(), random.Random(11)
        for bx, by, s, late in beads:
            a = i - late
            if a < 0:
                continue
            if a < 2:                                         # it wells out
                drop(c, x + bx, y + by, s * (.5 + .25 * a), up=False)
            elif a < 5.5 and i < 9:                                     # and is drawn up and off, thinning
                t = (a - 2) / 3.5
                px, py = x + bx * (1 - t) - 10 * t * t, y + by * (1 - t) - 26 * t
                drop(c, px, py, s * (1 - .45 * t))
                if t > .25:
                    m = c.stroke([(px + 1, py + s * 2), (px + 3 + bx * .2, py + s * 2 + 6)], 1.2, 1)
                    c.flat(m, "a")
        if i in (2, 3):                                       # the green going out of it: two small wilted leaves fall
            for q in (-1, 1):
                c.lit(tear(c, x + q * 11, y + 6 + i * 2, 5, 2.6, 250 + q * 30), ["l", "g"], "o")
        if i >= 7:
            for q in range(max(2, 4 - (i - 7))):
                c.bit(x - 12 + rng.uniform(-3, 3) + q * 2, y - 24 - q * 2, "y", "a", 2)
        F.append(c)
    save("sap_draw", "Sapdrain: amber sap wells out of the target in beads and is drawn up and away (Fable)", SAP, F)


WATER = {"o": "0c2c3c", "d": "1c6a80", "m": "38a8b8", "l": "8ce0e0", "w": "f0ffff", "g": "5cae58"}


def spring_lap():
    """Springtide, on each person healed (a buff, so small): clear spring water wells up round the feet, one ripple
    runs out a little way, three drops lift and fall back."""
    F, x, y = [], 42, 54
    for i in range(8):
        c = C()
        r = [3, 6, 9, 11, 12, 12, 11, 8][i]
        if i <= 6:
            ring = c.oval(x, y, r, r * .42) & ~c.oval(x, y, max(.5, r - 2.2), max(.3, (r - 2.2) * .42))
            c.line(ring, "d"); c.flat(ring, "m")
            up = np.zeros_like(ring); up[1:] = ring[:-1]
            c.flat(ring & ~up, "l" if i < 5 else "m")
        if i <= 4:                                            # the well itself, bright in the middle
            c.lit(c.oval(x, y, 4.5 - i * .6, 2.2 - i * .3), ["w", "l", "m"], "d", light=(0, -1))
        for q, (dx, late) in enumerate(((-6, 1), (1, 2), (7, 1.5))):
            a = i - late
            if 0 <= a < 5:
                h = [7, 12, 14, 11, 4][int(a)]
                m = c.oval(x + dx, y - 2 - h, 1.6, 2.1) | c.poly([(x + dx - 1.2, y - 3 - h), (x + dx + 1.2, y - 3 - h), (x + dx, y - 7 - h if a < 2.5 else y + 1 - h)])
                c.lit(m, ["w", "l", "m"], "d", light=(-.6, -1))
        if i == 7:
            for dx in (-7, 0, 7):
                c.bit(x + dx, y, "l", "m", 2)
        F.append(c)
    save("spring_lap", "Springtide on each person healed: spring water wells round the feet, a ripple, three drops (Fable)", WATER, F)


BRIAR = {"o": "140c08", "k": "3c2414", "b": "6a4424", "t": "a07840", "D": "7a1018", "r": "d42c30", "p": "ff8a70", "g": "3c6e2a", "l": "7cb84c"}


def briar(name, seed):
    """Bramble Patch, on each tile: a low briar cane whips up out of the ground, arches over and roots again; hooked
    thorns along it, three red hips. It stays low: the feet tangle, the body stays in view."""
    rng0 = random.Random(seed)
    x0, x1 = 34 + rng0.uniform(0, 4), 60 - rng0.uniform(0, 4)
    if seed % 2:
        x0, x1 = x1, x0
    top = 40 + rng0.uniform(-2, 3)
    F = []
    for i in range(9):
        c = C()
        g = [.2, .5, .8, 1, 1, 1, 1, .7, .3][i]
        n = max(2, int(12 * g))
        pts = []
        for k in range(n + 1):
            t = k / 12
            pts.append((x0 + (x1 - x0) * t + 2 * math.sin(t * 7 + seed), 58 - (58 - top) * math.sin(t * math.pi) ** .8))
        if i >= 7:
            pts = pts[:: -1][: n + 1][::-1] if False else pts
        m = c.stroke(pts, 2.6, 2.0 if g == 1 else 1.2)
        c.lit(m, ["t", "b", "b", "k"], "o", light=(-.4, -1))
        for k in range(1, len(pts) - 1, 2):                   # hooked thorns, alternate sides
            px, py = pts[k]
            s = 1 if (k // 2) % 2 else -1
            th = c.poly([(px - 1.2, py), (px + 1.2, py), (px + s * 2.2, py - 4.2 * (1 if s > 0 or py < 50 else -.6))])
            c.lit(th, ["t", "k"], "o")
        if 3 <= i <= 7:
            for q, t in enumerate((.3, .55, .75)):
                k = min(len(pts) - 1, int(t * 12))
                px, py = pts[k]
                s = [1.2, 2.2, 2.6, 2.6, 2.0][i - 3]
                c.lit(c.oval(px + (q - 1) * 1.5, py + 3.2, s, s), ["p", "r", "r", "D"], "o", light=(-.6, -1))
            lf = tear(c, pts[len(pts) // 2][0] + 2, pts[len(pts) // 2][1] - 3, 5, 2.6, 60)
            c.lit(lf, ["l", "g"], "o")
        if i in (0, 1, 2):                                    # earth thrown where it breaks out
            for q in range(3):
                c.bit(x0 - 3 + q * 3, 57 - i * 2 - q % 2 * 2, "t", "k", 2)
        F.append(c)
    save(name, "Bramble Patch on each tile: a low briar cane arches over and roots again, hooked thorns, red hips (Fable)", BRIAR, F)


BARK = {"o": "1c1008", "k": "4a2e16", "b": "7a5228", "t": "a87c44", "p": "d0aa6c", "g": "4c7a2c", "l": "8cc050"}


def bark_plates():
    """Barkskin, on each person shielded (a buff, so small): three plates of bark clap on, shin, thigh and chest, one
    after the other from the ground up, hold for a beat with one green bud, and flake away. The head stays clear."""
    F, x = [], 42
    plates = [(53, 4, 0), (46, 4.4, 1), (38, 4.8, 2)]                    # where each sits (y), half width, when
    for i in range(9):
        c, rng = C(), random.Random(6)
        for py, w, late in plates:
            a = i - late
            if a < 0 or a > 6:
                continue
            gap = [9, 6, 4, 5, 5, 6, 8][int(a)]                           # the two halves come in from the sides
            for s in (-1, 1):
                if a >= 6:
                    for q in range(2):
                        c.bit(x + s * (w + 3 + q * 3), py + q * 3 + 2, "b", "k", 2)
                    continue
                cx = x + s * (w * .5 + gap)
                m = c.poly([(cx - w * .5, py - 3), (cx + w * .5, py - 3.4), (cx + w * .55, py + 3), (cx - w * .5, py + 3.4)])
                c.lit(m, ["p", "t", "b", "b", "k"], "o", light=(-.5, -1))
                c.flat(c.stroke([(cx - s * 1, py - 2.5), (cx + s * .5, py + 2.5)], 1, 1) & m, "k")      # the grain
            if a == 2:
                c.bit(x - 9, py - 4, "p", "t", 2); c.bit(x + 9, py - 4, "p", "t", 2)   # the clap
        if 4 <= i <= 6:
            c.lit(tear(c, x + 11, 33, 4.4, 2.4, 50), ["l", "g"], "o")      # one green bud on the chest plate
        F.append(c)
    save("bark_plates", "Barkskin on each person shielded: three plates of bark clap on from the ground up, hold, flake away (Fable)", BARK, F)


ALL = {"sap_draw": sap_draw, "spring_lap": spring_lap, "briar_a": lambda: briar("briar_a", 1), "briar_b": lambda: briar("briar_b", 2), "bark_plates": bark_plates}

if __name__ == "__main__":
    for n in sys.argv[1:] or ALL:
        ALL[n]()
        print("drawn:", n)
