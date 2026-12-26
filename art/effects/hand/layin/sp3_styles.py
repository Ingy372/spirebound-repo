"""SP3: the Vanguard's style abilities, which all wore the gold ring or the steel slash."""
import math
from kit import C, ring, rot, save

STEEL = {"o": "20283a", "d": "56647e", "m": "93a2ba", "l": "ccd6e4", "w": "ffffff", "r": "c41c20", "e": "7e0c14", "g": "e8a01c", "y": "ffd84a"}
RED = {"o": "3a0408", "d": "7e0c14", "r": "c41c20", "l": "f0583c", "p": "ffb09a", "w": "ffffff"}
STONE = {"o": "1e1812", "k": "4c4034", "n": "7c6c58", "h": "ac9a80", "p": "d8c8ac", "w": "ffffff", "r": "c41c20", "y": "ffd84a"}
X, Y = 42, 40


def tower(c, x, y, k=1.0, lit=False):
    """a tall shield, red with a steel rim and a gold boss"""
    P = [(-8, -13), (0, -16), (8, -13), (8, 5), (0, 14), (-8, 5)]
    c.lit(c.poly([(x + a * k, y + b * k) for a, b in P]), ["w", "l", "m"] if lit else ["l", "m", "d"], "o")
    c.lit(c.poly([(x + a * k * .72, y + b * k * .76) for a, b in P]), ["r", "r", "e"], None)
    c.flat(c.stroke([(x, y - 11 * k), (x, y + 9 * k)], 2), "g")
    c.lit(c.oval(x, y - 1, 3.2 * k), ["w", "y", "g"], "o")


def shield_wall():
    """Shieldwall Vow: three tower shields slam down side by side, the middle one last, and hold."""
    F = []
    for i in range(9):
        c = C()
        for k, (dx, at) in enumerate(((-15, 0), (15, 1), (0, 2))):
            t = i - at
            if t < 0 or i == 8:
                continue
            up = [17, 5, 0][min(t, 2)]
            if i == 7 and k < 2:
                continue
            tower(c, X + dx, Y + 5 - up + (2 if k == 2 else 0), 1.12 if k == 2 else 1, lit=(i - 4) == (0, 2, 1)[k])
            if t == 2:
                for sx in (-1, 1):
                    c.bit(X + dx + sx * 8, 59, "l", "d", 3)
        if i == 4:
            c.core(c.star(X, Y - 11, 9, 2.6, 4, 0), ["w", "y"], "o")
        if i >= 7:
            for px, py in ring(6, 21, 10):
                c.bit(px, py, "l", "d", 3 if i == 7 else 2)
        F.append(c)
    save("shield_wall", "Shieldwall Vow, three tower shields slam down side by side and hold", STEEL, F)


def stone_keep():
    """Iron Bastion: a round of castle wall rises about the caster, course by course, then crumbles."""
    F = []
    for i in range(10):
        c = C()
        h = [5, 13, 20, 24, 24, 24, 24, 22, 10, 0][i]
        if h:
            for x0 in range(18, 62, 8):                     # merlons
                if h > 18 and not (i == 7 and (x0 // 8) % 2):
                    c.lit(c.poly([(x0, 59 - h - 6), (x0 + 5, 59 - h - 6), (x0 + 5, 60 - h), (x0, 60 - h)]), ["p", "h", "n"], "o")
            m = c.poly([(17, 60 - h), (63, 60 - h), (63, 61), (17, 61)])
            c.lit(m, ["h", "n", "n", "k"], "o", light=(-1, -.4))
            for q in range(1, 5):
                y = 61 - q * 6
                if y > 61 - h:
                    c.flat(c.poly([(17, y), (63, y), (63, y + 1), (17, y + 1)]) & m, "k")
                    for x in range(17 + (q % 2) * 5, 63, 10):
                        c.flat(c.poly([(x, y + 1), (x + 1, y + 1), (x + 1, y + 6), (x, y + 6)]) & m, "k")
            if 3 <= i <= 7:
                c.lit(c.poly([(35, 61 - h + 3), (49, 61 - h + 3), (49, 53), (42, 58), (35, 53)]), ["r"], "o")
                c.lit(c.oval(42, 48, 3), ["w", "y"], "o")
            if i == 4:
                k = c.poly([(24, 36), (29, 36), (23, 61), (18, 61)]) & m
                c.g[k] = "p"
        if i < 3 or i >= 7:
            for q in range(8 if i < 9 else 4):
                x = 19 + q * 6
                y = 57 - h - (q * 5) % 9 if i < 3 else 40 + (i - 7) * 8 + (q * 7) % 12
                c.bit(x, min(61, y), "h", "k", 3 if i < 9 else 2)
        F.append(c)
    save("stone_keep", "Iron Bastion, a castle wall rises round the caster course by course, then crumbles", STONE, F)


def crossed_swords():
    """Riposte Guard: two swords swing up and lock crosswise before the body, a spark where they meet."""
    F = []
    for i in range(9):
        c = C()
        a = [84, 58, 36, 38, 38, 38, 38, 42, 0][i]
        for s in (-1, 1) if i < 8 else ():
            L = 30 if i < 7 else 17
            P = lambda pts: [(X + s * px, py) for px, py in rot(pts, -90 + a, -13, 58)]
            blade = c.poly(P([(5, -2.6), (L + 10, -2.2), (L + 17, 0), (L + 10, 2.2), (5, 2.6)]))
            c.lit(blade, ["w", "l", "m"], "o", light=(-s, -.4))
            c.lit(c.stroke(P([(5, -6), (5, 6)]), 3), ["y", "g"], "o")
            c.lit(c.stroke(P([(-3, 0), (4, 0)]), 3), ["r", "e"], "o")
        if i in (2, 3, 4):
            c.core(c.star(X, 37, [0, 0, 14, 11, 7][i], 3.4, 5, i * 20), ["w", "w", "y"], "o")
        if i >= 3:
            for k, (px, py) in enumerate(ring(6, 7 + (i - 2) * 3, i * 12, 1, X, 37)):
                if i < 6 or k % 2 == 0:
                    c.bit(px, py, "y" if i < 6 else "l", "g" if i < 6 else "d", 3 if i < 8 else 2)
        F.append(c)
    save("crossed_swords", "Riposte Guard, two swords swing up and lock crosswise, a spark where they meet", STEEL, F)


def red_axe():
    """Red Reckoning: a red war axe swings round over the target and bites, its blade buried."""
    F = []
    P = dict(RED, k="4a2c14", n="8a5a2c", m="c8b0a8")
    for i in range(8):
        c = C()
        a = [-120, -62, 0, 8, 5, 6, 6, 0][i]
        if i < 7:
            Q = lambda pts: rot(pts, a, 28, 52)
            if i < 6:
                c.lit(c.stroke(Q([(-4, 10), (4, -26)]), 3.4), ["n", "k"], "o")
            m = c.poly(Q([(1, -28), (12, -33), (23, -24), (25, -13), (20, -4), (11, -12), (4, -16)]))
            c.lit(m, ["w", "p", "l", "r", "d"] if i < 5 else ["l", "r", "d", "d"], "o", light=(1, -.6))
            c.lit(c.poly(Q([(-1, -29), (-9, -26), (-1, -19)])), ["l", "r", "d"], "o")
        if i in (1, 2):
            c.core(c.crescent(30, 48, 33, 95 - i * 28, 150 - i * 45, 6), ["p", "l", "r"], "o")
        if i in (2, 3):
            c.core(c.star(49, 42, 14 if i == 2 else 10, 4, 6, 10), ["w", "w", "p"], "o")
        if i >= 3:
            for k in range(8):
                t = math.radians(-50 + k * 26)
                r = 6 + (i - 2) * 4.4
                if i == 7 and k % 2:
                    continue
                c.bit(49 + r * math.cos(t), 44 - r * math.sin(t) + (i - 3) ** 2 * .8, "l" if k % 2 else "r", "d", 3 if i < 6 else 2)
        F.append(c)
    save("red_axe", "Red Reckoning, a red war axe swings round over the target and bites", P, F)


def red_verdict():
    """Crimson Verdict: one huge blood-red half moon falls from above through the target; the ground splits red after it."""
    F = []
    for i in range(9):
        c = C()
        if i < 5:
            a0, a1 = [(60, 100), (20, 105), (-35, 100), (-75, 60), (-88, 5)][i]
            w = [6, 13, 17, 13, 7][i]
            c.core(c.crescent(28, 34, 33, a0, a1, w), ["w", "p", "l", "r", "d"], "o", at=(28 + 33 * math.cos(math.radians(a0)), 34 - 33 * math.sin(math.radians(a0))), power=.8)
        if i >= 3:
            w = [0, 0, 0, 4, 6, 5, 4, 2.4, 0][i]
            if w:
                pts = [(20, 60), (29, 55), (36, 58), (45, 51), (52, 54), (62, 46)]
                m = c.stroke(pts, w + 1.6, w * .7)
                c.line(m, "o"); c.flat(m, "r" if i < 6 else "d")
                c.flat(c.stroke(pts, w * .5, 1), ["w", "w", "p", "l", "r"][i - 3])
            for k in range(8):
                if i == 8 and k % 2:
                    continue
                x = 20 + k * 6
                c.bit(x, 55 - (k % 3) * 3 - (i - 3) * 5 * (1 - abs(k - 3.5) / 7) , "l" if k % 2 else "r", "d", 3 if i < 7 else 2)
        F.append(c)
    save("red_verdict", "Crimson Verdict, one huge blood-red half moon falls and the ground splits red after it", RED, F)


def thunder_maul():
    """Thunder Cleave: a blade of lightning cut downward, and forks running out along the ground from where it lands."""
    F = []
    P = {"o": "1e0a48", "d": "4c1e9c", "v": "8a48ec", "l": "c8a8ff", "w": "ffffff", "y": "ffe45c"}
    for i in range(8):
        c = C()
        if i < 4:
            a0, a1 = [(70, 130), (15, 125), (-40, 90), (-62, 10)][i]
            c.core(c.crescent(30, 38, 30, a0, a1, [6, 11, 12, 7][i]), ["w", "y", "l", "v"], "o", at=(50, 20 + i * 8), power=.8)
        if 2 <= i < 7:
            for k, (dx, dy) in enumerate(((-24, -3), (-13, 6), (16, 5), (17, -10), (3, -20))):
                r = [0, 0, .5, 1, 1, 1, 1][i]
                s = [0, 0, 0, 0, .3, .55, .8][i]
                if (i + k) % 5 == 4:
                    continue
                q = [(45 + dx * t * r + (3 if n % 2 else -3) * (abs(dy) / 20 + .3), 54 + dy * t * r + (2.6 if n % 2 else -2.6)) for n, t in enumerate((s, s + (1 - s) * .33, s + (1 - s) * .66, 1))]
                m = c.stroke(q, 3.6, 1.8)
                c.line(m, "o"); c.flat(m, "w" if i < 4 else "l" if i < 6 else "v")
        if i in (2, 3):
            c.core(c.star(45, 54, 14 if i == 3 else 10, 5, 7, i * 15), ["w", "w", "y"], "o")
        if i >= 4:
            for k, (px, py) in enumerate(ring(6, 9 + (i - 4) * 5, i * 21, .6, 45, 50)):
                if i < 7 or k % 2:
                    c.bit(px, py - (i - 4) * 2, "y", "v", 3 if i < 6 else 2)
        F.append(c)
    save("thunder_maul", "Thunder Cleave, a blade of lightning cut downward and forks running out along the ground", P, F)


ALL = [shield_wall, stone_keep, crossed_swords, red_axe, red_verdict, thunder_maul]
if __name__ == "__main__":
    import sys
    for f in ALL:
        if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]:
            f()
