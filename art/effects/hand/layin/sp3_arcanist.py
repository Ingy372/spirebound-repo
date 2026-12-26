"""SP3: the Arcanist's fixes and Elemental Chaos (Jay, 2026-12-25)."""
import math
from kit import C, ring, rot, save

VIO = {"o": "1e0a48", "d": "4c1e9c", "v": "8a48ec", "l": "c8a8ff", "w": "ffffff"}
FIRE = {"o": "3c0a04", "d": "8c1808", "r": "d63a0c", "a": "f8821c", "y": "ffcc3c", "w": "fff6cc"}
ROCK = {"o": "1c120c", "k": "46352a", "n": "6e5846", "h": "9c8468", "r": "c2300a", "a": "f67c18", "y": "ffcc3a", "w": "fff4c4"}
X, Y = 42, 40


def cinder_heart():
    """Heart of Cinders, the two seconds before it goes: a lump of coal over the target, beating, hotter at each beat."""
    F = []
    for i in range(10):
        c = C()
        beat = [0, 1.6, 0, 2.2, .4, 2.8, .6, 3.4, 1, 4.4][i]
        r = [6, 8, 9, 9.6, 10, 10.4, 11, 11.4, 12, 12.6][i] + beat * .7
        x, y = X, 30
        heart = []
        for u in range(26):
            t = u / 26 * 2 * math.pi
            hx = 16 * math.sin(t) ** 3
            hy = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
            heart.append((x + hx * r / 16, y - hy * r / 16))
        m = c.poly(heart)
        hot = i >= 6
        c.lit(m, ["h", "n", "k", "k"], "o")
        cr = ["r", "r", "r", "a", "r", "a", "a", "y", "a", "w"][i]
        for pts in ([(-.55, -.5), (-.2, -.1), (-.45, .25), (-.1, .7)], [(.5, -.6), (.2, -.25), (.55, .1), (.15, .35)], [(-.2, -.1), (.2, -.25)], [(-.75, 0), (-.45, .25)]):
            c.flat(c.stroke([(x + a * r, y + b * r) for a, b in pts], 2.2 + beat * .5) & m, cr)
        if beat > 1.5:
            c.flat(c.oval(x - r * .15, y - r * .05, 1.5 + beat * .9) & m, "w" if hot else "y")
            for q, (px, py) in enumerate(ring(6, r + 6, i * 25, .9, x, y)):   # the beat throws sparks
                a = math.atan2(py - y, px - x)
                s = c.stroke([(px, py), (px + 3.5 * math.cos(a), py + 3.5 * math.sin(a))], 2.8, 1.6)
                c.line(s, "o"); c.flat(s, "y" if hot else "a")
        for q in range(3):                                  # ash falling from it to the ground
            yy = 44 + ((i * 5 + q * 7) % 17)
            c.bit(x - 7 + q * 7, yy, "a" if (i + q) % 2 else "k", "r" if (i + q) % 2 else "o", 2)
        F.append(c)
    save("cinder_heart", "Heart of Cinders gathering, a heart of coal beating over the target, hotter at every beat", ROCK, F, "part")


def flame(c, x, base, h, w, lean, ramp, o):
    """a tongue of fire with a bent tip and a notch, brightest low in its middle"""
    pts = [(x - w * .5, base), (x - w * .62, base - h * .22), (x - w * .4, base - h * .45), (x - w * .28 + lean * .4, base - h * .7), (x + lean, base - h),
           (x + w * .2 + lean * .4, base - h * .68), (x + w * .3, base - h * .52), (x + w * .5, base - h * .58), (x + w * .6, base - h * .25), (x + w * .5, base)]
    c.core(c.poly(pts), ramp, o, at=(x, base - h * .16), power=.85)


def cinder_burst():
    """Heart of Cinders goes off: a ball of fire that opens, tears into flames, leaves black smoke and cinders."""
    F = []
    P = {"o": "2c0804", "d": "7c1408", "r": "ce3009", "a": "f67c18", "y": "ffcc3a", "w": "fff8d8", "k": "2e2622", "n": "5a4e48"}
    wob = (1, .74, .92, .68, 1, .8, .9)
    for i in range(9):
        c = C()
        R = [8, 17, 23, 23, 21, 17, 12, 0, 0][i]
        if i >= 4:
            for q, (px, py) in enumerate(ring(6, [0, 0, 0, 0, 12, 15, 17, 18, 0][i] if i < 8 else 19, 30 + i * 6, .85, X, Y - 2 - (i - 4) * 3)):
                r = [0, 0, 0, 0, 7, 7.6, 7, 4.6, 0][i]
                if r and not (i == 7 and q % 2):
                    c.lit(c.oval(px, py, r, r * .86), ["n", "n", "k", "k"], "o")
        if R:
            m = c.star(X, Y, R, R * (.66 if i < 4 else .45), 9, i * 9, wob)
            ramp = [["w", "w", "y"], ["w", "w", "y", "a"], ["w", "y", "a", "r", "d"], ["y", "y", "a", "r", "d"], ["y", "a", "r", "d"], ["a", "r", "d"], ["r", "d"]][i]
            c.core(m, ramp, "o", at=(X - 1, Y + 1), power=.9)
            if i in (3, 4, 5):
                for q, (px, py) in enumerate(ring(5, R * .55, i * 31)):
                    flame(c, px, py + 5, 13 - i, 7, 2 if q % 2 else -2, ["w", "y", "a", "r"] if i < 5 else ["y", "a", "r"], "d")
        if i >= 2:
            for q, (px, py) in enumerate(ring(9, 14 + i * 2.6, 10 + q0 * 0 if False else 10 + i * 5, .92)):
                if i >= 7 and q % 2:
                    continue
                c.bit(px, py + max(0, i - 5) * 2, "y" if i < 5 else "a", "r" if i < 6 else "d", 3 if i < 7 else 2)
        F.append(c)
    save("cinder_burst", "Heart of Cinders goes off: a ball of fire tears open and leaves smoke and cinders", P, F)


def sunder_rift():
    """Sundering Bolt: the air over the target tears open, black inside, shards of violet glass flying from the rent."""
    F = []
    P = {"o": "14062e", "d": "4c1e9c", "v": "9a50f4", "l": "d6b8ff", "w": "ffffff", "m": "e83cb4", "k": "05020c"}
    line = [(-13, -20), (-4, -11), (-9, -3), (3, 3), (-2, 10), (9, 20)]
    for i in range(9):
        c = C()
        w = [2.6, 5, 9, 12, 11, 8, 4.4, 0, 0][i]
        n = [3, 6, 6, 6, 6, 6, 6, 0, 0][i]
        if n:
            pts = [(X + a, Y + b) for a, b in line[:n]]
            if i < 2:
                m = c.stroke(pts, w, w * .6)
                c.line(m, "v"); c.flat(m, "w")
            else:
                def side(s, ww):
                    return [(px + s * ww * .5 * math.sin(math.pi * u / (n - 1)) * (1.25 if u % 2 else .8), py) for u, (px, py) in enumerate(pts)]
                out = c.poly(side(-1, w + 6) + side(1, w + 6)[::-1])
                mid = c.poly(side(-1, w + 2.6) + side(1, w + 2.6)[::-1])
                inn = c.poly(side(-1, w - 1) + side(1, w - 1)[::-1])
                c.line(out, "o"); c.flat(out, "v"); c.flat(mid, "l" if i < 5 else "m"); c.flat(inn, "k")
                for q in range(3):                          # what shows inside
                    t = (q * .3 + i * .17) % 1
                    x, y = X - 9 + t * 14, Y - 13 + t * 27
                    if inn[int(y), int(min(63, x))]:
                        c.bit(x, y, "m", "v", 2)
        if i >= 2:
            for q, (dx, dy) in enumerate([(1, -.7), (-1, .3), (.9, .15), (-.75, -.45), (.35, -1), (-.45, .9), (-1, -.1)]):
                r = 9 + (i - 2) * 3.1
                x, y = X + dx * r, Y + dy * r
                L = [0, 0, 5, 6, 5.6, 4.6, 3.8, 0, 0][i]
                if L:
                    m = c.poly(rot([(0, -L), (L * .5, 0), (0, L * .8), (-L * .45, .5)], q * 51 + i * 24, x, y))
                    c.lit(m, ["w", "l", "v", "d"], "o")
                elif not (i == 8 and q % 2):
                    c.bit(x, y, "l", "v", 3 if i == 7 else 2)
        F.append(c)
    save("sunder_rift", "Sundering Bolt, the air tears open black over the target and throws violet shards", P, F)


def rock(c, x, y, r, turn, seed=0):
    """a real lump: uneven outline, three big faces, glowing seams"""
    wob = [(1, .86, .97, .8, .94, 1, .82, .95), (.9, 1, .8, .96, .86, 1, .92, .82)][seed % 2]
    p = [(x + r * w * math.cos(math.radians(turn + 45 * k)), y + r * w * math.sin(math.radians(turn + 45 * k))) for k, w in enumerate(wob)]
    m = c.poly(p)
    c.line(m, "o"); c.flat(m, "n")
    a = (x + r * .1, y - r * .05)
    top = sorted(range(8), key=lambda k: p[k][1] + p[k][0] * .5)
    ang = lambda k: math.degrees(math.atan2(p[k][1] - y, p[k][0] - x)) % 360
    for k in range(8):
        q = (k + 1) % 8
        mid = math.degrees(math.atan2((p[k][1] + p[q][1]) / 2 - y, (p[k][0] + p[q][0]) / 2 - x)) % 360
        ch = "h" if 195 < mid < 300 else ("k" if 0 <= mid < 130 or mid > 335 else "n")
        c.flat(c.poly([a, p[k], p[q]]) & m, ch)
    for k in (top[3], top[6]):
        c.flat(c.stroke([a, ((a[0] + p[k][0]) / 2 + 1, (a[1] + p[k][1]) / 2 - 1), p[k]], 1.8) & m, "a")
    return m


def tail(c, x, y, r, L, sway):
    """fire streaming back up the way it came, in three licks, hot at the rock"""
    for k, (off, ll) in enumerate(((-.75, .72), (.75, .66), (0, 1))):
        bx, by = x + off * r * .74, y - off * r * .74
        tip = (bx - L * ll * .62 + sway * (1 if k % 2 else -1), by - L * ll)
        w = r * (.5 if k < 2 else .72)
        m = c.poly([(bx - w * .8, by + w * .8), ((bx - w + tip[0]) / 2 - 1, (by + tip[1]) / 2 + 2), tip, ((bx + w + tip[0]) / 2 + 1, (by + tip[1]) / 2 - 2), (bx + w * .8, by - w * .8)])
        c.core(m, ["w", "y", "a", "r"], "o" if k < 2 else "r", at=(bx, by), power=.8)


def impact(c, i, cx, cy, s):
    """six frames of a rock breaking on the ground: white flash, a crown of fire and earth, rubble, embers cooling"""
    if i == 0:
        c.core(c.star(cx, cy - 1 * s, 15 * s, 8 * s, 9, 10, (1, .75, .9)), ["w", "w", "y", "a"], "r")
    if 1 <= i <= 4:
        for q in range(7):                                  # the crown leans outward
            t = (q - 3) / 3
            h = [0, 15, 19, 14, 7][i] * s * (1 - abs(t) * .42) * (1 if q % 2 else .8)
            flame(c, cx + t * (9 + i * 1.6) * s, cy + 3 * s - abs(t) * 2, h, 6.4 * s, t * 5 * s, [["w", "y", "a", "r"], ["y", "a", "r"], ["a", "a", "r"], ["r", "r"]][i - 1], "o")
    if i >= 1:                                              # the bed it broke on, and its pieces
        m = c.oval(cx, cy + 3 * s, [0, 9, 12, 13, 13, 11][i] * s, [0, 3.4, 4, 4, 3.6, 2.8][i] * s)
        c.line(m, "o"); c.flat(m, "k")
        for q in range(4):
            c.bit(cx - 9 * s + q * 5.6 * s, cy + (2 + q % 2) * s, ["w", "y", "a", "a", "r", "r"][i], "r", 3 if i < 5 and s > .8 else 2)
        for q in range(7):
            if i == 5 and q % 2:
                continue
            t = (q - 3) / 3
            up = [0, 14, 21, 22, 15, 5][i] * (1 - t * t * .5) * s
            x, y = cx + t * (9 + i * 3) * s, cy - up
            r = (3.3 if q % 2 else 2.4) * s
            if i < 5 and r > 2:
                p = c.poly(rot([(-r, 0), (-r * .2, -r), (r, -r * .3), (r * .5, r)], q * 40 + i * 35, x, y))
                c.lit(p, ["h", "n", "k"], "o")
            else:
                c.bit(x, y, "n", "o", 2)


def cinder_rock():
    """Meteor Rain: a small dark rock on a streaming tail; a short hard landing. Many fall, so each is small and quick."""
    F = []
    for i in range(10):
        c = C()
        if i < 4:
            x, y = [27, 34, 41, 45][i], [8, 23, 38, 49][i]
            tail(c, x, y, 7, [9, 19, 23, 21][i], 1.5)
            rock(c, x, y, 7.4, 20 + i * 35)
        else:
            impact(c, i - 4, 47, 54, .86)
        F.append(c)
    save("cinder_rock", "Meteor Rain, a small dark rock on a streaming tail and a short hard landing", ROCK, F)


def sky_rock():
    """Skybrand: the one great rock, half as big as a man again, that all of Skybrand is about."""
    F = []
    for i in range(10):
        c = C()
        if i < 4:
            x, y = [20, 28, 36, 42][i], [6, 18, 30, 41][i]
            tail(c, x, y, 14, [10, 26, 34, 30][i], 2.5)
            rock(c, x, y, 15, 10 + i * 16)
        else:
            impact(c, i - 4, 42, 52, 1.42)
        F.append(c)
    save("sky_rock", "Skybrand, the one great rock comes down and breaks", ROCK, F)


def fire_wash():
    """Skybrand's outer tiles: the ground round the great rock thrown up in fire a moment after it lands."""
    F = []
    for i in range(7):
        c = C()
        impact(c, min(5, i), 47, 55, [.6, .95, 1, 1, .95, .9, 0][i] or .01) if i < 6 else None
        if i == 6:
            for q in range(4):
                c.bit(38 + q * 6, 54 + q % 2 * 3, "r", "k", 2)
        F.append(c)
    save("fire_wash", "Skybrand's outer tiles, the ground thrown up in fire round the great rock", ROCK, F)


ICE = {"o": "0e2a56", "k": "2a68ae", "m": "5cb0ea", "l": "b4e6fc", "w": "ffffff"}
CHAOS = {"o": "140a30", "r": "e0480e", "y": "ffc83a", "b": "3a94e4", "l": "bcecff", "v": "8c40ee", "p": "dcb8ff", "w": "ffffff"}


def chaos_fire():
    """Elemental Chaos, a tile of fire: a tall twisted flame that corkscrews up and lets go."""
    F = []
    for i in range(8):
        c = C()
        H = [12, 28, 44, 50, 46, 34, 0, 0][i]
        if H:
            pts = []
            for u in range(11):
                t = u / 10
                pts.append((47 + math.sin(t * 5.4 + i * 1.1) * (2 + 5 * t) - 4 * t, 61 - H * t))
            L, R = [], []
            for u, (x, y) in enumerate(pts):
                w = 9.5 * (1 - (u / 10) ** 1.5) + .4
                L.append((x - w, y)); R.append((x + w, y))
            m = c.poly(L + R[::-1])
            c.core(m, ["w", "y", "a", "r", "d"] if i < 5 else ["y", "a", "r", "d"], "o", at=(47, 58), power=.85)
            for sx in (-1, 1):
                flame(c, 47 + sx * 10, 61, H * .42, 7, sx * 4, ["y", "a", "r"], "o")
        for q in range([0, 1, 3, 5, 6, 7, 7, 4][i]):
            c.bit(47 + math.sin(q * 2.2 + i) * 14, 56 - ((q * 9 + i * 8) % 50), "y", "r", 3 if i < 6 else 2)
        F.append(c)
    save("chaos_fire", "Elemental Chaos, a tile of fire: a twisted flame corkscrews up and lets go", FIRE, F)


def chaos_ice():
    """Elemental Chaos, a tile of ice: one great blade of ice stabs up through the ground, then flies to pieces."""
    F = []
    for i in range(8):
        c = C()
        k = [.3, .75, 1, 1.03, 1, 0, 0, 0][i]
        if k:
            for bx, h, w, lean in ((36, 24, 7, -9), (58, 22, 6, 5), (47, 52, 11, -4)):
                tip = (bx + lean * k, 60 - h * k)
                L, R = (bx - w * .7, 60), (bx + w * .7, 60)
                s1, s2 = (bx - w + lean * .3, 60 - h * k * .34), (bx + w * .9 + lean * .3, 60 - h * k * .4)
                m = c.poly([L, s1, tip, s2, R])
                c.line(m, "o"); c.flat(m, "m")
                c.flat(c.poly([L, s1, tip, (bx + lean * .3 - w * .1, 60)]) & m, "l")
                c.flat(c.poly([(bx + w * .35, 60), tip, s2, R]) & m, "k")
                c.flat(c.stroke([(s1[0] + 1.6, s1[1]), (tip[0], tip[1] + 3)], 1.8) & m, "w")
            c.lit(c.oval(47, 60, 13 * k, 2.8), ["w", "l", "m"], "o")
        else:
            j = i - 5
            for q in range(10):
                if j == 2 and q % 2:
                    continue
                a = math.radians(q * 36 + 10)
                r = 8 + j * 6 + (q % 3) * 3
                x, y = 46 + r * math.cos(a), 36 - r * 1.25 * math.sin(a) + j * j * 3
                L = [7, 5, 0][j] * (1 if q % 2 else .72)
                if L:
                    c.lit(c.poly(rot([(0, -L), (L * .45, 0), (0, L * .7), (-L * .4, 0)], q * 47 + j * 30, x, y)), ["w", "l", "m", "k"], "o")
                else:
                    c.bit(x, y, "l", "m", 2)
        F.append(c)
    save("chaos_ice", "Elemental Chaos, a tile of ice: one great blade of ice stabs up and flies to pieces", ICE, F)


def chaos_bolt():
    """Elemental Chaos, a tile of lightning: a thick forked strike that lands twice, the ground cracked violet."""
    F = []
    runs = [[(26, 0), (34, 13), (28, 20), (41, 33), (36, 41), (47, 56)], [(44, 0), (37, 11), (47, 22), (40, 33), (50, 44), (47, 56)]]
    for i in range(8):
        c = C()
        r = runs[0] if i < 4 else runs[1]
        part = [3, 6, 6, 6, 6, 6, 0, 0][i]
        if part:
            w = [3, 7, 5, 2.6, 7, 3.4, 0, 0][i]
            m = c.stroke(r[:part], w, w * .8)
            side = c.stroke([r[2], (r[2][0] + (-13 if i < 4 else 12), r[2][1] + 9), (r[2][0] + (-9 if i < 4 else 8), r[2][1] + 18)], w * .7, 1.8) if part == 6 and i not in (3, 5) else None
            if side is not None:
                c.line(side, "d"); c.flat(side, "l")
            c.line(c.grow(m, True), "d"); c.flat(c.grow(m), "v"); c.flat(m, "w" if i in (1, 2, 4) else "l")
        if i in (1, 2, 4, 5):
            R = [0, 13, 10, 0, 15, 10][i]
            c.core(c.star(47, 56, R, R * .4, 7, i * 17, (1, .7, .85)), ["w", "w", "l", "v"], "d")
        if i >= 2:
            for q in range(6):
                if i == 7 and q % 2:
                    continue
                a = math.radians(q * 60 + 15)
                rr = 8 + i * 2
                x, y = 47 + rr * math.cos(a), 55 - rr * .5 * math.sin(a) - (i - 2) * 1.5
                if i < 6:
                    s = c.stroke([(x, y), (x + 3, y - 3), (x + 1, y - 6)], 2)
                    c.line(s, "d"); c.flat(s, "l" if q % 2 else "v")
                else:
                    c.bit(x, y, "l", "v", 3 if i == 6 else 2)
        F.append(c)
    save("chaos_bolt", "Elemental Chaos, a tile of lightning: a thick forked strike that lands twice", VIO, F)


def three(c, kind, x, y, L, a=0.0):
    """one piece of an element: a lick of fire, a splinter of ice, a spark of lightning"""
    if kind == 0:
        flame(c, x, y + L * .8, L * 1.9, L * 1.15, math.cos(a) * -L * .4, ["w", "y", "r"], "o")
    elif kind == 1:
        m = c.poly([(x, y - L * 1.15), (x + L * .5, y - L * .1), (x + L * .1, y + L * .9), (x - L * .5, y)])
        c.lit(m, ["w", "l", "b"], "o", light=(-1, -.3))
    else:
        m = c.stroke([(x + L * .45, y - L), (x - L * .35, y - L * .1), (x + L * .4, y + L * .1), (x - L * .4, y + L)], max(2, L * .42), 1.6)
        c.line(m, "o"); c.flat(m, "p"); c.flat(c.stroke([(x + L * .3, y - L * .7), (x - L * .2, y - L * .1)], 1.4) & m, "w")


def chaos_cast():
    """Elemental Chaos, the cast: a flame, a splinter of ice and a spark run round the caster, faster and closer, and up."""
    F = []
    for i in range(9):
        c = C()
        r = [21, 21, 20, 19, 17, 14, 9, 0, 0][i]
        y = [48, 46, 43, 39, 34, 28, 21, 15, 15][i]
        turn = [0, 26, 58, 96, 142, 196, 260, 0, 0][i]
        L = [4, 6, 7.5, 8.5, 9, 9, 8, 0, 0][i]
        if L:
            for back in (2, 1, 0):                          # each drags two smaller ones behind it
                for k in range(3):
                    a = math.radians(turn - back * 24 + k * 120)
                    if back and i < 2:
                        continue
                    x, yy = X + r * math.cos(a), y - r * .55 * math.sin(a) + back * 2
                    if back:
                        c.bit(x - 1, yy - 1, "ylp"[k], "rbv"[k], 4 - back)
                    else:
                        three(c, k, x, yy, L, a)
        elif i == 7:
            m = c.star(X, 17, 18, 5, 6, 30, (1, .7))
            c.core(m, ["w", "w", "l"], "o")
            for k, (px, py) in enumerate(ring(6, 16, 0, .9, X, 17)):
                three(c, k % 3, px, py, 4)
        else:
            for k, (px, py) in enumerate(ring(6, 17, 10, .8, X, 16)):
                c.bit(px, py, "ylp"[k % 3], "rbv"[k % 3], 2)
        F.append(c)
    save("chaos_cast", "Elemental Chaos, the cast: flame, ice and spark run round the caster, closer and closer, and up", CHAOS, F)


def chaos_core():
    """Elemental Chaos, the end: all three strike one spot, a white burst with points of fire, ice and lightning."""
    F = []
    for i in range(9):
        c = C()
        R = [9, 17, 24, 25, 0, 0, 0, 0, 0][i]
        if R:
            for k in range(9):                              # the points, each of its own element
                a = math.radians(k * 40 + i * 7 + 10)
                rr = R * (1 if k % 2 == 0 else .82)
                hi, lo = (("y", "r"), ("l", "b"), ("p", "v"))[k % 3]
                bx, by = math.cos(a + 1.57), -math.sin(a + 1.57)
                w = R * .2
                m = c.poly([(X + bx * w, Y + by * w), (X + rr * math.cos(a), Y - rr * math.sin(a)), (X - bx * w, Y - by * w)])
                c.core(m, ["w", hi, hi, lo], "o", at=(X, Y))
            c.core(c.star(X, Y, R * .5, R * .36, 9, i * 7 + 30), ["w", "w", "w", "l"], None)
        else:
            j = i - 4
            for k, (px, py) in enumerate(ring(9, 17 + j * 2.6, 10 + j * 9, .95)):
                if j == 4:
                    if k % 2 == 0:
                        c.bit(px, py, "ylp"[k % 3], "rbv"[k % 3], 2)
                else:
                    three(c, k % 3, px, py, [6.5, 5.6, 4.6, 3.2][j], math.radians(k * 40))
        F.append(c)
    save("chaos_core", "Elemental Chaos, the end: a white burst with points of fire, ice and lightning", CHAOS, F)


ALL = [cinder_heart, cinder_burst, sunder_rift, cinder_rock, sky_rock, fire_wash, chaos_fire, chaos_ice, chaos_bolt, chaos_cast, chaos_core]
if __name__ == "__main__":
    import sys
    for f in ALL:
        if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]:
            f()
