"""Second drawings after the first films in the game (Fable, 2026-12-27 night). What the films showed:
Truesight Arrow's sighting ring was a thin vector ring (Jay's rule: none); Repulse drew one ring on every tile, nine
rings in a grid; Arcane Empower was a rune wheel (thin ring again); so these three are drawn from other shapes.

  python art/effects/hand/layin/fable_n7.py [name ...]
"""
import math
import random
import sys

from kit import C, save

TAU = math.tau

SIGHT = {"o": "2a1c08", "a": "b8862c", "y": "ffd84a", "p": "fff2b0", "w": "ffffff", "k": "40546e", "s": "a8b8c8", "r": "c8282c"}


def truesight_pierce():
    """Truesight Arrow's hit, no ring: a gold glint on the exact spot, the arrow goes clean through it as a long
    white needle, two hard gold wedges snap in on the point, and the needle breaks into gold splinters along
    its own line with a drop of red."""
    F, x, y = [], 42, 40
    ux, uy = math.cos(math.radians(-19)), math.sin(math.radians(-19))
    P = lambda d, s=0: (x + ux * d - uy * s, y + uy * d + ux * s)
    for i in range(9):
        c = C()
        if i == 0:
            c.lit(c.star(x, y, 5, 1.6, 4, 0), ["w", "p", "y"], "a")
        if i in (1, 2, 3):
            L = [0, 24, 22, 18][i]
            c.lit(c.stroke([P(-L), P(L)], .8, [0, 2.6, 2.0, 1.2][i]), ["w", "s"], "k" if i < 3 else None)
            c.lit(c.star(x, y, [0, 10, 8, 5][i], 2.2, 4, 26), ["w", "p", "y"], "a")
        if 1 <= i <= 4:                                       # the chevrons close on the point
            g = [0, 15, 10, 8, 9][i]
            for s in (-1, 1):
                tip = P(0, s * g)
                c.lit(c.poly([tip, P(-2.6, s * (g + 8)), P(2.6, s * (g + 8))]),
                      ["p", "y", "a"], "o" if i < 4 else None, light=(-.5, -1))
        if i >= 3:
            c.bit(x + 2, y + 3 + (i - 3) * 3, "r", "o" if i == 3 else None, 2 if i < 6 else 1)
        if 4 <= i <= 8:                                       # the needle breaks along its own line
            for q, d in enumerate((-20, -12, -5, 6, 13, 21)):
                if i >= 7 and q % 2 or i == 8 and q % 3:
                    continue
                dd = d * (1 + (i - 4) * .12)
                a, b = P(dd - 2.5, (q % 3 - 1) * (i - 4) * .9), P(dd + 2.5, (q % 3 - 1) * (i - 4) * .9)
                c.flat(c.stroke([a, b], 1.4 if i < 6 else .9, .6), "y" if q % 2 else "w")
        F.append(c)
    save("truesight_pierce", "Truesight Arrow: a gold glint, a long white needle clean through it, two gold wedges snap in, the needle breaks into splinters (Fable)", SIGHT, F)


FORCE = {"o": "1a0c3a", "V": "5a34c0", "v": "9a78f4", "l": "d4c4ff", "w": "ffffff"}


def force_shards():
    """Repulse, on each tile round the Arcanist (the ring is drawn once, on the Arcanist): the ground is slapped. A
    few hard violet shards jump off the tile at uneven heights and drop back. Small, so nine of them never read as
    nine copies of one shape."""
    F, x, y = [], 47, 52
    rng = random.Random(5)
    sh = [(rng.uniform(-11, 11), rng.uniform(-6, 6), rng.uniform(5, 10), rng.uniform(-.5, .5)) for _ in range(5)]
    for i in range(6):
        c = C()
        h = [0, 5, 9, 10, 7, 2][i]
        for q, (dx, dy, L, lean) in enumerate(sh):
            if i == 5 and q % 2:
                continue
            Ln = L * [.3, .8, 1, 1, .7, .4][i]
            bx, by = x + dx * (1 + i * .12), y + dy - h * (.6 + q * .15)
            m = c.poly([(bx - 1.4, by), (bx + 1.4, by), (bx + lean * Ln, by - Ln)])
            c.lit(m, ["w", "l", "v", "V"], "o" if i < 4 else None, light=(-.5, -1))
        if i == 0:
            c.flat(c.oval(x, y, 5, 2), "l")
            c.flat(c.oval(x, y, 3, 1), "w")
        if i >= 3:
            for q in range(4):
                c.bit(x - 10 + q * 7, y + 5 - (5 - i) * 1.2 + (q % 2) * 3, "v", None, 1)
        F.append(c)
    save("force_shards", "Repulse, each tile round the Arcanist: hard violet shards jump off the slapped ground and drop back (Fable)", FORCE, F)


RUNE = {"o": "1a0c3a", "V": "5a34c0", "v": "9a78f4", "l": "d4c4ff", "w": "ffffff", "y": "ffe9a0"}


def empower_flare():
    """Arcane Empower (a help, small), no ring and no rune: five violet motes are drawn in to the Arcanist's hand,
    close into one hard white-violet flare that beats twice, and three sparks lift off it and go out."""
    F, x, y = [], 54, 40
    for i in range(16):
        c = C()
        if i <= 5:                                            # drawn in
            R = [13, 11, 9, 6.5, 4, 2][i]
            for q in range(5):
                a = TAU * q / 5 + i * .5
                px, py = x + R * math.cos(a), y + R * .9 * math.sin(a)
                tx, ty = x + (R + 3.5) * math.cos(a - .35), y + (R + 3.5) * .9 * math.sin(a - .35)
                c.flat(c.stroke([(tx, ty), (px, py)], .6, 1.6), "v")
                c.bit(px, py, "l" if i < 4 else "w", "V", 2)
        if 4 <= i <= 12:                                      # the flare, two beats
            s = [0, 0, 0, 0, 3, 5.5, 8, 6, 5, 7.5, 6, 4.5, 2.5][i]
            c.lit(c.star(x, y, s, max(1.2, s * .28), 4, 0), ["w", "l", "v"], "V", light=(-.4, -1))
            if i in (6, 9):
                c.flat(c.star(x, y, s * .8, 1.0, 4, 45), "l")
            c.flat(c.oval(x, y, max(1, s * .28), max(1, s * .28)), "y" if i in (6, 9) else "w")
        if i >= 10:                                           # sparks lift off
            for q in range(3):
                if i >= 14 and q == 1 or i == 15 and q == 0:
                    continue
                c.bit(x - 5 + q * 5 + math.sin(i + q) * 1.5, y - 4 - (i - 10) * 2.2 - q, "l" if q != 1 else "w", "V" if i < 13 else None, 2 if i < 13 else 1)
        F.append(c)
    save("empower_flare", "Arcane Empower: five violet motes drawn in to the hand close into a hard flare that beats twice; sparks lift off (Fable)", RUNE, F)


ALL = {f.__name__: f for f in (truesight_pierce, force_shards, empower_flare)}



MERCY = {"o": "14141c", "k": "40465a", "s": "a0a8c0", "w": "ffffff", "y": "ffe9a0", "a": "c8a040", "r": "b02830"}


def mercy_seal():
    """Mercy Shot's hit, second drawing (the first was a needle coming down from above: nothing falls onto a target).
    The finishing shot lands as one hard gold flash with a level glint each side, the flash shuts to a point, and
    three pale motes lift off the target and go out; one drop of red."""
    F, x, y = [], 42, 40
    for i in range(9):
        c = C()
        if i <= 4:
            R = [4, 11, 13, 9, 4][i]
            c.lit(c.star(x, y, R, max(1.4, R * .22), 4, 0), ["w", "y", "a"], "o" if i < 4 else None, light=(-.4, -1))
            if 1 <= i <= 3:
                c.flat(c.star(x, y, R * .55, 1.2, 4, 45), "y")
                for sd in (-1, 1):
                    c.flat(c.stroke([(x + sd * (R + 1), y), (x + sd * (R + 5 + i * 3), y)], 1.4, .5), "w" if i < 3 else "y")
            c.flat(c.oval(x, y, 1.6, 1.6), "w")
        if i >= 2:
            c.bit(x + 3, y + 4 + (i - 2) * 2.4, "r", "o" if i < 6 else None, 2 if i < 7 else 1)
        if i >= 3:                                            # the motes lift off
            for q, (dx, sp) in enumerate(((-6, 2.6), (1, 3.4), (7, 2.2))):
                if i == 8 and q != 1:
                    continue
                c.bit(x + dx + math.sin(i * .9 + q) * 1.5, y - 4 - (i - 3) * sp, "y" if q != 1 else "w", "a" if i < 7 else None, 2 if i < 6 else 1)
        F.append(c)
    save("mercy_seal", "Mercy Shot: one hard gold flash with a level glint each side shuts to a point; three pale motes lift off the target (Fable)", MERCY, F)


PINS = {"o": "141210", "k": "56606c", "s": "b4c0cc", "w": "f8fbff", "r": "c8282c", "y": "ffe9a0"}


def volley_pins():
    """Rapid Volley's hit, second drawing (the first showed arrows stuck in at one fixed slant, wrong from every side
    but one): five stings, one for each arrow, each a small hard steel glint at its own spot on the target with a
    fleck of red, one after another as the arrows land."""
    F, x, y = [], 42, 40
    spots = [(-7, -6), (6, -2), (-3, 5), (8, 7), (0, -9)]
    for i in range(12):
        c = C()
        for k, (dx, dy) in enumerate(spots):
            t = i - k * 2
            if t < 0 or t > 4:
                continue
            px, py = x + dx, y + dy
            if t <= 2:
                R = [7, 5.5, 3][t]
                c.lit(c.star(px, py, R, 1.3, 4, 45 if k % 2 else 0), ["w", "s", "k"], "o" if t < 2 else None, light=(-.4, -1))
                c.flat(c.oval(px, py, 1.2, 1.2), "y" if t == 0 else "w")
            c.bit(px + 2 + t, py + 2 + t * 1.6, "r", "o" if t < 3 else None, 2 if t < 3 else 1)
            if t >= 2:
                c.bit(px - 3 - t, py - 2 - t, "s", None, 1)
        if i == 11:
            c.bit(x - 5, y + 9, "r", None, 1); c.bit(x + 6, y + 11, "r", None, 1); c.bit(x + 1, y - 12, "s", None, 1)
        F.append(c)
    save("volley_pins", "Rapid Volley: five stings one after another, each a small hard steel glint at its own spot with a fleck of red (Fable)", PINS, F)


ALL.update({f.__name__: f for f in (mercy_seal, volley_pins)})

if __name__ == "__main__":
    for n in sys.argv[1:] or ALL:
        ALL[n]()
        print("drawn:", n)
