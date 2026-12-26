"""SP3: the Vanguard's strikes and guards, each a shape of its own (Jay, 2026-12-25: "mix it up so every strike isnt the
same as the last one")."""
import math
from kit import C, ring, rot, save

STEEL = {"o": "20283a", "d": "56647e", "m": "93a2ba", "l": "ccd6e4", "w": "ffffff"}
RED = {"o": "3a0408", "d": "7e0c14", "r": "c41c20", "l": "f0583c", "p": "ffb09a", "w": "ffffff"}
GOLD = {"o": "4e2c04", "d": "a8640c", "g": "e8a01c", "y": "ffd84a", "w": "fffbe0"}
STONE = {"o": "1e1812", "k": "4c4034", "n": "7c6c58", "h": "ac9a80", "p": "d8c8ac", "r": "c62e0c", "a": "f67a16", "y": "ffc62a"}
DUST = {"o": "5a4630", "k": "8a7050", "n": "b89a70", "h": "dcc49a", "w": "f8ecd0"}
X, Y = 42, 40


def bash_star():
    """Shield Bash: one flat hard bang, white with a steel rim, dents flying off."""
    F = []
    wob = (1, .72, .9, .66, 1, .78, .86, .7)
    for i in range(7):
        c = C()
        R = [7, 15, 21, 20, 0, 0, 0][i]
        if i < 4:
            c.core(c.star(X, Y, R, R * .5, 8, 12 + i * 4, wob), ["w", "w", "l", "m"], "o", power=1.3)
            if i == 3:
                c.flat(c.star(X, Y, 10, 4, 6, 20), ".")
            if i >= 1:
                c.lit(c.oval(X, Y, R * .28), ["w", "l"] if i < 3 else ["l", "m"], "d")
                if i == 3:
                    c.flat(c.oval(X, Y, 5), ".")
        if i >= 2:
            for k, (px, py) in enumerate(ring(7, [0, 0, 22, 24, 24, 26, 27][i], 20 + i * 3, .9)):
                if i >= 5 and k % 2:
                    continue
                s = [0, 0, 3, 3, 3, 2, 2][i]
                L = [0, 0, 4, 5, 4, 0, 0][i]
                if L:
                    a = math.atan2(py - Y, px - X)
                    m = c.stroke([(px - L * math.cos(a), py - L * math.sin(a)), (px, py)], 3.4, 1.6)
                    c.lit(m, ["w", "l", "m"], "o")
                else:
                    c.bit(px, py, "l", "d", s)
        F.append(c)
    save("bash_star", "Shield Bash, a flat hard bang with dents of steel flying off", STEEL, F)


def rend_claws():
    """Rending Blow: three ragged tears opening one after the other, then running."""
    F = []
    for i in range(8):
        c = C()
        for k in range(3):
            t = [0, 1, 2, 3, 3, 3, 3, 3][i] + 1 - k
            if t <= 0:
                continue
            x0, y0 = X - 20 + k * 11, Y - 17 + k * 2
            L = min(1, t / 2) * 30
            zig = [(0, 0), (.22, 2), (.4, -1), (.62, 2.4), (.8, -.5), (1, 0)]
            pts = [(x0 + L * u * .62 + w, y0 + L * u) for u, w in zig]
            w = [0, 5.4, 6.4, 5.2, 4][min(4, t)]
            if i >= 6:                                      # closing into beads
                for u, (px, py) in enumerate(pts):
                    if (u + k + i) % (2 if i == 6 else 3) == 0:
                        c.bit(px - 1, py + (i - 5) * 3, "r", "d", 3 if i == 6 else 2)
                continue
            n = len(pts)
            left = [(px - w / 2 * math.sin(math.pi * u / (n - 1)) - .4, py) for u, (px, py) in enumerate(pts)]
            right = [(px + w / 2 * math.sin(math.pi * u / (n - 1)) + .4, py) for u, (px, py) in enumerate(pts)]
            m = c.poly(left + right[::-1])
            c.lit(m, ["w", "p", "l", "r", "d"] if t <= 2 else ["l", "r", "r", "d"], "o", light=(-1, -.1))
            if i >= 4:                                      # it bleeds down
                c.lit(c.stroke([(pts[3][0], pts[3][1]), (pts[3][0], pts[3][1] + (i - 3) * 5)], 2.6, 3.2), ["l", "r", "d"], "o")
        F.append(c)
    save("rend_claws", "Rending Blow, three ragged tears opening one after the other and running", RED, F)


def hammer_fall():
    """Hearthbreaker: a great hammer swings over and down, the ground glows where it lands."""
    F = []
    P = dict(STONE, w="ffffff", m="9aa6b8")
    P.pop("p")

    def hammer(c, x, y, a):
        c.lit(c.poly(rot([(-1.8, 2), (1.8, 2), (1.8, 27), (-1.8, 27)], a, x, y)), ["n", "k"], "o", light=(-1, 0))
        c.lit(c.poly(rot([(-11, -8), (11, -8), (12, -5), (12, 5), (11, 7), (-11, 7), (-12, 5), (-12, -5)], a, x, y)), ["w", "m", "m", "n"], "o")
        c.flat(c.poly(rot([(-3, -8), (3, -8), (3, 7), (-3, 7)], a, x, y)), "r")
        c.flat(c.poly(rot([(-1, -8), (1, -8), (1, 7), (-1, 7)], a, x, y)), "a")
    for i in range(8):
        c = C()
        if i == 0:
            hammer(c, 20, 14, -38)
        elif i == 1:
            hammer(c, 34, 14, 12)
            c.flat(c.crescent(40, 40, 30, 95, 140, 4), "m")
        elif i in (2, 3):
            m = c.star(46, 53, [0, 0, 19, 23][i], [0, 0, 8, 9][i], 9, 8 * i, (1, .7, .9))
            c.core(m, ["w", "y", "a", "r"], "o", at=(46, 54))
            hammer(c, 43, 44, 62)
        elif i == 4:
            hammer(c, 43, 42, 60)
        if i >= 3:                                          # cracks that cool
            hot = ["", "", "", "y", "a", "a", "r", "k"][i]
            for q, (dx, dy) in enumerate([(-20, 3), (-13, 8), (13, 7), (17, -1), (2, 9)]):
                if i == 7 and q % 2:
                    continue
                c.lit(c.stroke([(45, 53), (45 + dx * .5, 53 + dy * .3), (45 + dx, min(62, 53 + dy))], 4.4, 1.6), [hot, hot, "r" if i < 6 else "k"], "o")
            for q in range(6):
                if i < 7:
                    c.bit(45 + (-22 + q * 8.5), 46 - [0, 0, 0, 8, 17, 20, 14][i] * (1 - abs(q - 2.5) / 5), "h" if q % 2 else "a", "k" if q % 2 else "r", 3 if i < 6 else 2)
        F.append(c)
    save("hammer_fall", "Hearthbreaker, a great hammer comes down and the ground cracks red", P, F)


def gold_crescent():
    """Crescent Cut: one long flat sweep at waist height, thin and white-hot in front, gold sparks thrown off its end."""
    F = []
    for i in range(6):
        c = C()
        a0, a1 = [(205, 235), (200, 285), (205, 338), (250, 372), (315, 385), (0, 0)][i]
        w = [3, 5, 6.4, 5.4, 3.6, 0][i]
        if i < 5:
            for back, (r, k, ramp) in enumerate(((25, 1, ["w", "w", "y"]), (18, .6, ["y", "g"]))):
                lag = 16 * back
                if a1 - lag - a0 > 14 and (back == 0 or i in (1, 2, 3)):
                    m = c.crescent(41, 33, r, a0 - lag * .3, a1 - lag, w * k, .72)
                    c.core(m, ramp, "d", at=(41 + 22 * math.cos(math.radians(a1)), 33 - 17 * math.sin(math.radians(a1))))
        if i >= 2:
            t0 = math.radians([0, 0, 338, 352, 340, 330][i])
            for k in range([0, 0, 2, 4, 6, 4][i]):
                r = 24 + k * 1.2
                t = t0 - k * .24
                c.bit(41 + r * math.cos(t) + (i - 2), 33 - r * .72 * math.sin(t) + 3 + (k % 3) * 3, "y", "d", 3 if i < 5 else 2)
        F.append(c)
    save("gold_crescent", "Crescent Cut, one long flat golden sweep at waist height", GOLD, F)


def dust_devil():
    """Whirlwind: a small leaning funnel of dust on each tile round the caster, bands of light running round it."""
    F = []
    for i in range(7):
        c = C()
        H = [8, 17, 25, 27, 24, 13, 0][i]
        if H:
            lean = [0, 1.5, 3, 0, -3, -2, 0][i]
            L, R = [], []
            for u in range(9):
                t = u / 8
                x = 47 + lean * math.sin(t * 3.1) + 1.2 * math.sin(t * 7 + i * 2)
                r = 2.6 + 9.5 * t ** 1.3
                L.append((x - r, 60 - H * t)); R.append((x + r, 60 - H * t))
            m = c.poly(L + R[::-1]) | c.oval(R[-1][0] / 2 + L[-1][0] / 2, 60 - H, 12, 3.2)
            c.lit(m, ["h", "n", "n", "k"], "o", light=(-1, 0))
            for q in range(4):                              # the bands climb as it turns
                t = ((q * .27 + i * .13) % 1)
                y = 60 - H * t
                r = 2.6 + 9.5 * t ** 1.3
                x = 47 + lean * math.sin(t * 3.1)
                b = c.stroke([(x - r, y - 1), (x, y + 2.2), (x + r * .8, y)], 2.6, 1.6) & m
                c.flat(b, "w" if q % 2 else "h")
            c.flat(c.oval(R[-1][0] / 2 + L[-1][0] / 2 + .5, 60 - H - .3, 8, 1.6), "o")
        for q in range([2, 4, 5, 6, 6, 7, 5][i]):
            t = math.radians(q * 63 + i * 47)
            c.bit(47 + (12 + i) * math.cos(t), 48 - 8 * math.sin(t) - i, "h", "k", 2 if q % 2 or i == 6 else 3)
        F.append(c)
    save("dust_devil", "Whirlwind, a small leaning funnel of dust on each tile", DUST, F)


def chain_yank():
    """Iron Reach: the hook bites and the chain goes tight."""
    F = []
    for i in range(7):
        c = C()
        g = [1, 1, 1, 1, .7, .4, 0][i]
        pull = [0, 0, -2, -5, -8, -12, 0][i]
        if i < 6:
            for k in range(int(6 * g) + 1):                 # links, each turned from the last
                x, y = 12 + k * 6 + pull, 14 + k * 5.4 + pull + (3 * math.sin(k * 1.4) if i < 2 else 0)
                if x < 1 or y < 1:
                    continue
                if k % 2:
                    c.lit(c.oval(x, y, 4, 3), ["w", "l", "m", "d"], "o")
                    c.flat(c.oval(x, y, 1.7, 1.1), "o")
                else:
                    c.lit(c.stroke([(x - 2.4, y - 2.2), (x + 2.4, y + 2.2)], 3), ["l", "m", "d"], "o")
            hx, hy = 48 + pull, 46 + pull
            m = c.crescent(hx, hy, 11, 60, -170, 5.5)
            c.lit(m, ["w", "l", "m", "d"], "o")
            c.lit(c.poly([(hx - 14, hy - 3), (hx - 4, hy + 1), (hx - 12, hy + 6)]), ["w", "l"], "o")
        if i in (1, 2):
            c.core(c.star(45, 45, [0, 9, 13][i], 4, 6, i * 20), ["w", "w", "l"], "o")
        if i >= 3:
            for px, py in ring(5, 9 + i * 2.5, i * 25, .8, 47, 46):
                c.bit(px, py, "l", "d", 3 if i < 5 else 2)
        F.append(c)
    save("chain_yank", "Iron Reach, a hook bites and its chain is hauled tight", STEEL, F)


def dust_rush():
    """Charge: the ground torn up by running boots: clods flung out low to both sides on streaks of dust."""
    F = []
    rays = [(-22, 2), (-19, -7), (-11, -14), (-1, -17), (9, -13), (16, -6), (18, 2)]
    for i in range(7):
        c = C()
        k = [.25, .55, .8, .95, 1.05, 1.12, 1.2][i]
        tail = [0, 0, .1, .32, .58, .85, 1][i]
        for q, (dx, dy) in enumerate(rays):
            kk = k * (1 if q % 2 == 0 else .82)
            if tail < .9:
                a = (44 + dx * kk * tail, 57 + dy * kk * tail)
                b = (44 + dx * kk, 57 + dy * kk)
                c.lit(c.stroke([a, b], 2.2, 6 if i < 4 else 4.4), ["w", "h", "n", "k"], "o")
        for q, (dx, dy) in enumerate(rays):
            kk = k * (1.12 if q % 2 == 0 else .95)
            if i >= 1 and not (i == 6 and q % 2):
                x, y = 44 + dx * kk, 56 + dy * kk + max(0, i - 3) * 1.4
                if i < 5:
                    c.lit(c.poly([(x - 3, y), (x - 1, y - 3), (x + 3, y - 1), (x + 2, y + 2.6), (x - 2, y + 2.4)]), ["n", "k", "k"], "o")
                else:
                    c.bit(x, y, "k", "o", 3 if i == 5 else 2)
        F.append(c)
    save("dust_rush", "Charge, clods and streaks of dust torn up by running boots", DUST, F)


def blood_cross():
    """Bloodoath Strike: two crossed cuts, and the blood drawn back out of them upward."""
    F = []
    for i in range(8):
        c = C()
        a = [.5, 1, 1, 1, .85, .6, 0, 0][i]
        b = [0, .5, 1, 1, .85, .6, 0, 0][i]
        w = [5, 7, 7.5, 7, 5, 3.2, 0, 0][i]
        for q, (k, sx) in enumerate(((a, 1), (b, -1))):
            if k:
                p0, p1 = (X - 19 * sx, Y - 17), (X - 19 * sx + 38 * sx * k, Y - 17 + 34 * k)
                mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
                nx, ny = (p1[1] - p0[1]), -(p1[0] - p0[0])
                n = math.hypot(nx, ny)
                m = c.poly([p0, (mx + nx / n * w / 2, my + ny / n * w / 2), p1, (mx - nx / n * w / 2, my - ny / n * w / 2)])
                c.core(m, ["w", "p", "l", "r", "d"] if i < 4 else ["l", "r", "d"], "o")
        if i >= 3:                                          # fat drops rising
            for q in range(7):
                if i == 7 and q % 2:
                    continue
                x = X - 18 + q * 6 + 2 * math.sin(q * 2 + i)
                y = Y + 10 - (i - 3) * 8 - (q * 5) % 13
                if i < 7:
                    c.lit(c.poly([(x, y - 4.5), (x + 2.6, y + 1), (x, y + 3.4), (x - 2.6, y + 1)]), ["p", "l", "r", "d"], "o")
                else:
                    c.bit(x, y, "r", "d", 2)
        F.append(c)
    save("blood_cross", "Bloodoath Strike, two crossed cuts and the blood drawn up out of them", RED, F)


def iron_plates():
    """Iron Hide: three curved bands of dark iron clap shut round the body from both sides, the face left free."""
    F = []
    P = dict(STEEL, r="c41c20")
    for i in range(8):
        c = C()
        d = [12, 6, 2, 0, 0, 0, 3, 0][i]
        n = [1, 2, 3, 3, 3, 3, 3, 0][i]
        for k in range(n):                                  # belly, chest, shoulders
            y = Y + 13 - k * 9.5
            r = [12, 15, 18][k]
            for sx in (-1, 1):
                if i == 6 and (k + (sx > 0)) % 2:
                    continue
                x, y1 = X + sx * d, y + (4 if i == 6 else 0)
                m = c.poly([(x + sx * .4, y1 - 3), (x + sx * r * .6, y1 - 6), (x + sx * r, y1 - 8), (x + sx * (r + .5), y1 - 1),
                            (x + sx * r * .7, y1 + 4), (x + sx * .4, y1 + 7)])
                hot = (i, k) in ((3, 2), (4, 1), (5, 0))
                c.lit(m, ["w", "w", "l", "m"] if hot else ["l", "m", "m", "d", "d"], "o", light=(-.7, -.9))
                c.bit(x + sx * r * .72 - 1, y1 - 3, "r", "o", 2)
        if i == 2:
            for yy in (Y + 13, Y - 6):
                c.core(c.star(X, yy, 8, 2.6, 4, 45), ["w", "l"], "o")
        if i >= 6:
            for px, py in ring(6, 21, 15):
                c.bit(px, py, "m", "d", 3 if i == 6 else 2)
        F.append(c)
    save("iron_plates", "Iron Hide, three curved bands of iron clap shut round the body from both sides", P, F)


def armour_break():
    """Sunder: a breastplate struck through, splitting down the middle, its halves falling away."""
    F = []
    P = dict(STEEL, r="c41c20", y="ffd84a")
    half = [(0, -16), (-7, -18), (-9, -13), (-15, -14), (-16, -4), (-12, 2), (-11, 12), (0, 17)]
    crack = [(0, -16), (-3, -10), (2, -5), (-3, 1), (2, 7), (0, 17)]
    for i in range(8):
        c = C()
        gap = [0, 0, 1.5, 4, 8, 12, 15, 0][i]
        fall = [0, 0, 0, 1, 3, 7, 13, 0][i]
        k = [.7, 1, 1, 1, 1, .9, .7, 0][i]
        if i < 7:
            for sx in (-1, 1):
                pts = half[:] if sx < 0 else [(-px, py) for px, py in half]
                body = pts + (crack[::-1][1:-1] if i >= 2 else [])
                body = rot([(px * k, py * k) for px, py in body], sx * gap * 2.2, X + sx * gap, Y + fall)
                c.lit(c.poly(body), ["w", "l", "m", "d"], "o")
                rib = rot([(sx * 4 * k, -3 * k), (sx * 11 * k, -5 * k)], sx * gap * 2.2, X + sx * gap, Y + fall)
                c.flat(c.stroke(rib, 2), "d")
                if i < 6:
                    rib = rot([(sx * 4 * k, 5 * k), (sx * 10 * k, 4 * k)], sx * gap * 2.2, X + sx * gap, Y + fall)
                    c.flat(c.stroke(rib, 2), "r")
        if i in (1, 2):
            c.flat(c.stroke([(X + a, Y + b) for a, b in crack], 4.4), "y")
            c.flat(c.stroke([(X + a, Y + b) for a, b in crack], 2.2), "w")
        if i >= 3:
            for q, (px, py) in enumerate(ring(6, 5 + i * 3.2, 30 + i * 9)):
                if i == 7 and q % 2:
                    continue
                c.bit(px, py + (i - 3), "y" if q % 2 and i < 6 else "l", "d", 3 if i < 6 else 2)
        F.append(c)
    save("armour_break", "Sunder, a breastplate split down the middle, its halves falling away", P, F)


def spike_guard():
    """Counterguard: a hedge of blades springs outward from the body, points to every side."""
    F = []
    P = dict(STEEL, r="c41c20", e="7e0c14")
    for i in range(7):
        c = C()
        r0 = [6, 8, 10, 10, 11, 15, 0][i]
        L = [4, 11, 16, 15, 13, 7, 0][i]
        order = sorted(range(10), key=lambda k: -math.sin(math.radians(k * 36 + 8)))
        for k in order:
            a = math.radians(k * 36 + 8)
            ux, uy = math.cos(a), -math.sin(a) * .86
            nx, ny = -uy, ux
            b = (X + ux * r0, Y + uy * r0)
            if i < 6:
                t = (b[0] + ux * L, b[1] + uy * L)
                w = 3.4 if i < 5 else 2
                m = c.poly([(b[0] + nx * w, b[1] + ny * w), t, (b[0] - nx * w, b[1] - ny * w)])
                c.lit(m, ["w", "l", "m", "d"], "o", light=(-nx or -.1, -ny - .2))
                if i in (2, 3, 4):
                    c.bit(b[0] - 1, b[1] - 1, "r", "e", 3)
            elif k % 2:
                c.bit(X + ux * 25, Y + uy * 25, "l", "d", 2)
        F.append(c)
    save("spike_guard", "Counterguard, a hedge of blades springs out to every side", P, F)


def stone_heave():
    """Tremor Stomp: a slab of the ground jumps, tips, and drops back in dust."""
    F = []
    P = dict(STONE)
    P.pop("y"); P["g"] = "5e8a34"; P["w"] = "f0e4cc"
    P.pop("a"); P.pop("r")
    for i in range(7):
        c = C()
        up = [0, 6, 11, 10, 5, 0, 0][i]
        tip = [0, -5, -13, 9, 6, 0, 0][i]
        if i < 6:
            c.lit(c.oval(47, 57, [9, 14, 15, 15, 15, 13][i], 4.4), ["k", "k"], "o")
            top = rot([(-14, -4), (-3, -8), (13, -5), (15, 1), (2, 5), (-13, 3)], tip, 47, 53 - up)
            low = [(x, y + [2, 7, 8, 8, 7, 3][i]) for x, y in top]
            hull = [top[0], top[5], low[5], low[4], low[3], top[3]] + [top[4]]
            c.lit(c.poly([top[5], top[4], top[3], low[3], low[4], low[5]]), ["n", "k", "k"], "o", light=(-1, 0))
            c.lit(c.poly(top), ["p", "h", "h", "n"], "o")
            c.flat(c.stroke([top[1], (47 + tip * .1, 53 - up), top[4]], 2), "k")
        if i >= 1:
            for q in range(7):
                if i == 6 and q % 2:
                    continue
                t = (q - 3) / 3
                h = [0, 9, 19, 23, 18, 10, 7][i] * (1 - t * t * .6)
                c.bit(46 + t * (14 + i * 1.7), 52 - h, "h", "o", 3 if i < 6 else 2)
        if i in (4, 5):
            for sx in (-1, 1):
                c.lit(c.oval(47 + sx * (12 + (i - 4) * 4), 57, 5.5 - (i - 4) * 1.5, 3.6), ["w", "p", "h"], "k")
        F.append(c)
    P.pop("g")
    save("stone_heave", "Tremor Stomp, a slab of the ground jumps, tips and drops back", P, F)


def war_horn():
    """Battle Hymn: a great horn lifted over the caster, three swells of sound leaving its mouth."""
    F = []
    P = dict(GOLD, r="c41c20", h="fff0c8", b="7a4a1c")
    for i in range(9):
        c = C()
        up = [8, 3, 0, 0, 0, 0, 0, 2, 0][i]
        if i < 8:
            pts = [(18, 34), (21, 40), (28, 43), (36, 41), (42, 34), (45, 25)]
            pts = [(x, y + up - 6) for x, y in pts]
            m = c.stroke(pts, 3, 12 if i in (3, 5) else 10.5)
            if i == 7:
                m = m & (c.oval(28, 40, 9) | c.oval(44, 20, 5))
            c.lit(m, ["h", "w", "y", "g", "d"], "o", light=(-.5, -1))
            if i < 7:
                c.lit(c.oval(46, 18 + up, 8.5 if i in (3, 5) else 7.5, 4), ["b", "d", "b"], "o")
                for u in (1.7, 3.2):
                    k = int(u); a, b = pts[k], pts[k + 1]; f = u - k
                    x, y = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
                    c.flat(c.stroke([(x - 2.5, y - 4 - u * .5), (x + 2.5, y + 4 + u * .5)], 2.4) & m, "r")
        for q in range(3):                                  # the swells
            t = i - 2 - q * 1.5
            if 0 <= t < 3.6:
                r = 8 + t * 4
                m = c.crescent(45, 18, r + 3, 20, 110, 4.6 - t * .8)
                c.lit(m, ["w", "y", "g"], "o")
        if i == 8:
            for px, py in ((24, 32), (36, 34), (50, 10), (56, 18), (44, 24)):
                c.bit(px, py, "y", "d", 3)
        F.append(c)
    save("war_horn", "Battle Hymn, a great horn sounds over the caster", P, F)


def breath_rise():
    """Second Wind: tongues of warm light climbing the body side by side, narrow at the tip, the tallest in the middle."""
    F = []
    P = {"o": "5e1a08", "d": "c04a14", "g": "f49034", "y": "ffd070", "w": "fff8dc"}
    lanes = [(-15, .72, 2), (-8, .9, 0), (0, 1.12, 1), (8, .94, 3), (14, .74, 0)]
    for i in range(8):
        c = C()
        for k, (dx, h, late) in enumerate(lanes):
            t = i - late * .45
            top = min(1, max(0, (t + 1) / 3.6)) * 44 * h
            bot = max(0, (t - 1.6) / 4.6) * 44 * h
            if top - bot > 5:
                x = X + dx
                sway = 2.2 * math.sin(i * 1.3 + k * 1.7)
                y0, y1 = 60 - bot, 60 - top
                mid = (y0 + y1) / 2 + (y0 - y1) * .16
                m = c.poly([(x + sway, y1), (x + 2 + sway * .4, (y1 + mid) / 2), (x + 3.7, mid), (x + 1.2, y0), (x - 1.2, y0), (x - 3.7, mid), (x - 2 + sway * .4, (y1 + mid) / 2)])
                c.core(m, ["w", "y", "g", "d"], "o", at=(x, mid + 2), power=.9)
            elif i > 4 and not (i == 7 and k % 2):
                c.bit(x if False else X + dx, 60 - 44 * h - (i - 5) * 3, "y", "d", 3 if i < 7 else 2)
        F.append(c)
    save("breath_rise", "Second Wind, tongues of warm light climbing the body side by side", P, F)


ALL = [bash_star, rend_claws, hammer_fall, gold_crescent, dust_devil, chain_yank, dust_rush, blood_cross, iron_plates,
       armour_break, spike_guard, stone_heave, war_horn, breath_rise]
if __name__ == "__main__":
    import sys
    for f in ALL:
        if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]:
            f()
