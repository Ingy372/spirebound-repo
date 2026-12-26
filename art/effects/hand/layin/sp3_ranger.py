"""SP3: the Ranger's shots, each with a hit of its own; the green and the gold Jay likes stay (2026-12-25)."""
import math
from kit import C, ring, rot, save

GREEN = {"o": "0c2c10", "d": "1e6a26", "g": "3cb43c", "l": "9cf06c", "w": "f6ffe4", "s": "7a5630", "t": "c89a5c", "r": "d8301c"}
LIGHT = {"o": "6a3c04", "d": "c07c10", "y": "f8c838", "l": "fff0a0", "w": "ffffff"}
X, Y = 42, 40


def arrow(c, x, y, a, L=26, fl="g", head=True, thick=2.4):
    """an arrow whose point is at x, y, flying along a degrees (0 = east, 90 = down); feathers at its tail"""
    P = lambda pts: rot(pts, a, x, y)
    c.lit(c.stroke(P([(-L, 0), (-3, 0)]), thick), ["t", "s"], "o", light=(-.3, -1))
    for s in (-1, 1):
        m = c.poly(P([(-L - 2, s * 4.4), (-L + 7, s * 4), (-L + 10, 0), (-L + 2, 0)]))
        c.line(m, "o"); c.flat(m, "l" if s < 0 else fl)
    if head:
        m = c.poly(P([(1, 0), (-6, -3.6), (-4.4, 0), (-6, 3.6)]))
        c.line(m, "o"); c.flat(m, "w")


def twin_shafts():
    """Double Nock: two arrows thud in side by side, the second a beat after the first, and quiver."""
    F = []
    for i in range(8):
        c = C()
        if i in (0, 2):
            t = 1 if i == 0 else 2
            m = c.star([0, 38, 50][t], [0, 36, 43][t], 13, 4.6, 7, 12 * i, (1, .7))
            c.core(m, ["w", "w", "l", "g"], "o")
        q = [0, 3, 0, 4, -3, 2, 0, 0][i]
        if i < 6:
            arrow(c, 39, 37, 38 + (q if i < 3 else 0), 27)
        if 2 <= i < 7:
            arrow(c, 51, 45, 33 + (q if i >= 3 else 0), 27)
        if i >= 1:
            for k, (px, py) in enumerate(ring(6, 6 + i * 2.6, i * 17, .8, 46, 42)):
                if i == 7 and k % 2:
                    continue
                c.bit(px, py, "l", "d", 3 if i < 6 else 2)
        F.append(c)
    save("twin_shafts", "Double Nock, two arrows thud in one after the other and quiver", GREEN, F)


def volley_hit():
    """Rapid Volley: five arrows hammer in one after another from the bow's side, each with its own spark."""
    F = []
    spots = [(33, 33, 30), (47, 29, 52), (37, 45, 20), (54, 41, 40), (45, 50, 34)]
    for i in range(10):
        c = C()
        for k, (x, y, a) in enumerate(spots):
            at = k * 1.4
            if i >= at and i < (9 if k > 2 else 8):
                arrow(c, x, y, a + (3 if int(i - at) == 1 else 0), 20)
            if 0 <= i - at < 1:
                c.core(c.star(x, y, 11, 3.6, 6, 20 * k), ["w", "w", "l"], "g")
        if i >= 7:
            for k, (px, py) in enumerate(ring(6, 11 + (i - 7) * 5, 20)):
                c.bit(px, py, "l", "d", 3 if i < 9 else 2)
        F.append(c)
    save("volley_hit", "Rapid Volley, five arrows hammer in one after another", GREEN, F)


def scatter_shafts():
    """Scatter Shot: a spread of short arrows rattles down into each tile and stands there."""
    F = []
    spots = [(39, 58, 74), (52, 60, 98), (46, 51, 84)]
    for i in range(7):
        c = C()
        for k, (x, y, a) in enumerate(spots):
            t = i - k * .6
            up = max(0, 2 - t) * 15
            if t >= 0 and i < 6 - (k == 1):
                arrow(c, x - up * math.cos(math.radians(a)), y - up * math.sin(math.radians(a)), a, 17, head=up > 0)
                if up == 0 and t < 3.2:
                    c.lit(c.poly([(x - 6, y + 1), (x - 3, y - 3), (x, y), (x + 4, y - 3), (x + 6, y + 1)]), ["l", "g"], "o")
        if i >= 3:
            for k in range(6 if i < 6 else 4):
                c.bit(33 + k * 5.4, 55 - (i - 2) * (3 + k % 3 * 1.5), "l" if k % 2 else "t", "d" if k % 2 else "s", 3 if i < 5 else 2)
        F.append(c)
    save("scatter_shafts", "Scatter Shot, short arrows rattle down into each tile and stand there", GREEN, F)


def recoil_blast():
    """Recoil Shot: the arrow blows up in the target's face: a green blast with the shaft in splinters."""
    F = []
    wob = (1, .7, .88, .64, .95, .76)
    for i in range(7):
        c = C()
        R = [9, 19, 24, 22, 0, 0, 0][i]
        if R:
            c.core(c.star(X, Y, R, R * .55, 10, i * 11, wob), [["w", "w", "l"], ["w", "l", "g"], ["w", "l", "g", "d"], ["l", "g", "d", "d"]][i], "o")
        if i == 3:
            c.flat(c.star(X, Y, 14, 8, 8, 30, wob), ".")
        if i >= 1:
            for k in range(7):
                a = k * 51 + 14
                r = [0, 14, 19, 22, 24, 26, 27][i]
                x, y = X + r * math.cos(math.radians(a)), Y + r * .92 * math.sin(math.radians(a)) + max(0, i - 3) * 2
                if i < 6:
                    L = [0, 6, 7, 7, 6, 4][i]
                    m = c.stroke(rot([(-L, 0), (L, 0)], a + i * 35, x, y), 2.6)
                    c.lit(m, ["t", "s"], "o") if k % 3 else c.lit(m, ["w", "l", "g"], "o")
                elif k % 2:
                    c.bit(x, y, "t", "s", 2)
        F.append(c)
    save("recoil_blast", "Recoil Shot, the arrow blows up green and its shaft flies in splinters", GREEN, F)


def hunter_mark():
    """Tracker's Mark: four green fangs close on the target and lock, a red point between them."""
    F = []
    for i in range(9):
        c = C()
        d = [24, 18, 12, 9, 11, 10, 10, 15, 21][i]
        for k in range(4):
            a = 45 + 90 * k + [40, 24, 8, 0, 0, 0, 0, 0, 0][i]
            L = 11 if i < 7 else 7
            if i == 8:
                p = rot([(d, 0)], a, X, Y)[0]; c.bit(*p, "l", "d", 3)
                continue
            m = c.poly(rot([(d, 0), (d + L * .55, -5.4), (d + L, -6.4), (d + L * .72, 0), (d + L, 6.4), (d + L * .55, 5.4)], a, X, Y))
            c.lit(m, ["w", "l", "g", "d"] if i in (3, 4) else ["l", "g", "g", "d"], "o")
        if 3 <= i < 8:
            c.lit(c.poly([(X, Y - 5), (X + 5, Y), (X, Y + 5), (X - 5, Y)]), ["w", "r"] if i % 2 else ["r", "r"], "o")
        F.append(c)
    save("hunter_mark", "Tracker's Mark, four green fangs close on the target and lock round a red point", GREEN, F)


def glance_hit():
    """Ricochet: the shot strikes, bends and leaves again upward, a crooked green streak with sparks at the bend."""
    F = []
    for i in range(7):
        c = C()
        a, b = (14, 24), (42, 44)
        e = (62, 12)
        head = [.6, 1, 1, 1, 0, 0, 0][i]
        out = [0, .35, .8, 1, 1, 1, 0][i]
        gone = [0, 0, 0, 0, .35, .75, 1][i]
        if i < 4:
            t0 = [0, .1, .4, .75][i]
            c.core(c.stroke([(a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0), (a[0] + (b[0] - a[0]) * head, a[1] + (b[1] - a[1]) * head)], 1.6, 6), ["w", "l", "g"], "o", at=b)
        if out and gone < 1:
            p, q = (b[0] + (e[0] - b[0]) * gone, b[1] + (e[1] - b[1]) * gone), (b[0] + (e[0] - b[0]) * out, b[1] + (e[1] - b[1]) * out)
            c.core(c.stroke([p, q], 2, 6 if i < 5 else 4), ["w", "l", "g"], "o", at=q)
        if i in (1, 2, 3):
            c.core(c.star(b[0], b[1], [0, 14, 17, 10][i], 4.5, 5, 90 + i * 14, (1, .75)), ["w", "w", "l"], "o")
        if i >= 2:
            for k in range(5 if i < 6 else 3):
                an = math.radians(200 + k * 35)
                r = 5 + i * 2.6
                c.bit(b[0] + r * math.cos(an), b[1] - r * math.sin(an) + (i - 2), "l", "g", 3 if i < 5 else 2)
        F.append(c)
    save("glance_hit", "Ricochet, the shot strikes, bends and leaves again, sparks at the bend", GREEN, F)


def mercy_feather():
    """Mercy Shot: one clean black arrow, a red flash, and a white feather coming down after it."""
    F = []
    P = {"o": "18141c", "d": "7e0c14", "r": "d0202a", "w": "ffffff", "l": "dde4ee", "m": "9aa6ba", "s": "3a3440", "t": "6a6472"}
    for i in range(10):
        c = C()
        if i in (0, 1, 2):
            R = [10, 20, 15][i]
            c.core(c.star(X, Y, R, R * .24, 4, 45, (1,)), ["w", "w", "r", "d"], "o")
        if i < 5:
            c.lit(c.stroke([(X - 25 + i, Y - 22 + i), (X, Y)], 2.6), ["t", "s"], "o")
            for s in (-1, 1):
                m = c.poly(rot([(-35, s * 4), (-26, s * 4), (-23, 0), (-31, 0)], 41, X, Y))
                c.line(m, "o"); c.flat(m, "r" if s < 0 else "d")
        if i >= 2:
            t = i - 2
            sw = math.sin(t * 1.1)
            x, y = X + 3 + sw * 9, 15 + t * 5
            L = 11 if i < 9 else 5
            ang = 15 + sw * 32
            spine = [(-L, 1), (-L * .3, -1.6), (L * .4, -1.4), (L, 1.5)]
            m = c.poly(rot([(-L, 0), (-L * .6, -4), (L * .3, -5), (L, 0), (L * .4, 3.6), (0, 2.4), (-L * .3, 4.4), (-L * .7, 3)], ang, x, y))
            c.lit(m, ["w", "w", "l", "m"], "o")
            c.flat(c.stroke(rot([(-L * .8, 0), (L * .7, 0)], ang, x, y), 1.2) & m, "m")
        F.append(c)
    save("mercy_feather", "Mercy Shot, one clean black arrow, a red flash and a white feather drifting down", P, F)


def pin_shaft():
    """Pinning Volley: one long arrow drives straight down into each tile, the earth jumping round it."""
    F = []
    for i in range(8):
        c = C()
        up = [34, 12, 0, 0, 0, 0, 0, 0][i]
        q = [0, 0, 0, 5, -4, 2, 0, 0][i]
        if i < 7:
            arrow(c, 47, 59 - up, 90 + q, 40 if i < 6 else 26, thick=3.4, head=up > 0)
        if 2 <= i < 7:
            h = [0, 0, 13, 17, 13, 8, 5][i]
            for k, dx in enumerate((-12, -6, 7, 13)):
                m = c.poly([(47 + dx * .55 - 3, 61), (47 + dx * 1.15, 61 - h * (1 if k in (1, 2) else .7)), (47 + dx * .55 + 3, 61)])
                c.lit(m, ["w", "l", "g", "d"] if i < 4 else ["l", "g", "d"], "o", light=(-1, -.2))
        if i >= 3:
            for k in range(6 if i < 7 else 4):
                c.bit(33 + k * 5.2, 56 - [0, 0, 0, 14, 20, 18, 12, 6][i] * (1 - abs(k - 2.5) / 4), "t", "s", 3 if i < 6 else 2)
        F.append(c)
    save("pin_shaft", "Pinning Volley, one long arrow drives straight down into each tile", GREEN, F)


def lance_wake():
    """Lance Shot: the ground splits in splinters of green light where the lance goes over, leaning the way it went."""
    F = []
    for i in range(6):
        c = C()
        for k, (dx, h, d) in enumerate(((-10, 17, 0), (-3, 27, 0), (4, 34, 1), (11, 22, 1))):
            t = i - d
            k1 = [.45, 1, 1, .55, 0, 0][t] if 0 <= t < 6 else 0
            if k1:
                x = 46 + dx
                m = c.poly([(x - 4, 60), (x - 2 + 5 * k1, 60 - h * k1 * .55), (x + 9 * k1, 60 - h * k1), (x + 4.5, 60 - h * k1 * .4), (x + 3, 60)])
                c.lit(m, ["w", "w", "l", "g"] if t < 2 else ["l", "g", "d"], "o", light=(-1, -.3))
            elif t >= 4 and not (i == 5 and k % 2):
                c.bit(46 + dx + 8, 60 - h - (t - 4) * 4, "l", "g", 3 if i == 4 else 2)
        F.append(c)
    save("lance_wake", "Lance Shot, splinters of green light torn up where the lance goes over", GREEN, F)


def true_eye():
    """Truesight Arrow: a green eye opens over the target, narrows, and the arrow goes through its middle."""
    F = []
    for i in range(9):
        c = C()
        h = [3, 9, 12, 12, 7, 12, 10, 0, 0][i]
        if h:
            top = [(X + 22 * math.cos(math.radians(a)), 36 - h * math.sin(math.radians(a)) ** 1.0) for a in range(0, 181, 15)]
            low = [(X + 22 * math.cos(math.radians(a)), 36 + h * .8 * math.sin(math.radians(a))) for a in range(180, -1, -15)]
            m = c.poly(top + low)
            c.line(c.grow(m), "o"); c.flat(c.grow(m), "g"); c.flat(m, "w" if i < 7 else "l")
            r = min(h * .9, 9)
            iris = c.oval(X, 36, r) & m
            c.core(iris, ["l", "g", "d"], None)
            c.flat(c.oval(X, 36, 1.8, r * .8) & m, "o")
        if i in (5, 6):
            arrow(c, X, 36, 40, 26)
            c.core(c.star(X, 36, 15 if i == 5 else 10, 4, 6, 12), ["w", "w", "l"], "o")
        if i >= 6:
            for k, (px, py) in enumerate(ring(8, 14 + (i - 6) * 5, 12, .8, X, 36)):
                if i < 8 or k % 2:
                    c.bit(px, py, "l", "d", 3 if i < 8 else 2)
        F.append(c)
    save("true_eye", "Truesight Arrow, a green eye opens over the target and the arrow goes through it", GREEN, F)


def far_shot():
    """Farshot: a war arrow as long as a spear goes clean through, a wide green shock standing across its path."""
    F = []
    for i in range(8):
        c = C()
        if 1 <= i < 6:
            k = [0, 14, 24, 26, 22, 12][i]
            for s in (-1, 1):                               # the shock, two wings across the path
                m = c.poly(rot([(-3, s * 3), (-8, s * k), (2, s * k * .62), (9, s * k * .86), (6, s * 3)], 40, X, Y))
                c.core(m, ["w", "l", "g", "d"] if i < 4 else ["l", "g", "d"], "o", at=(X, Y))
        if i < 7:
            push = [-16, 4, 10, 11, 11, 12, 13][i]
            arrow(c, X + push * .77, Y + push * .64, 40, 40 if i < 6 else 24, thick=4)
        if i == 1:
            c.core(c.star(X, Y, 14, 5, 7, 9), ["w", "w", "l"], "o")
        if i >= 4:
            for k, (px, py) in enumerate(ring(8, 12 + i * 2, i * 13)):
                if i < 7 or k % 2:
                    c.bit(px, py, "l" if k % 2 else "t", "d" if k % 2 else "s", 3 if i < 7 else 2)
        F.append(c)
    save("far_shot", "Farshot, a war arrow goes clean through, a wide green shock across its path", GREEN, F)


def squall_arrow():
    """Arrow Squall: arrows driving down slantwise like rain, three to a tile, and standing in the ground."""
    F = []
    spots = [(38, 57), (54, 60), (47, 50)]
    for i in range(8):
        c = C()
        for k, (x, y) in enumerate(spots):
            t = i - k * .8
            up = max(0, 2.4 - t) * 17
            if t >= 0 and i < 7 - k * .5:
                arrow(c, x - up * .55, y - up, 61, 24, head=up > 0)
                if up > 6:
                    c.flat(c.stroke([(x - up * .55 - 15, y - up - 27), (x - up * .55 - 18, y - up - 33)], 2), "l")
                if 0 <= t - 2.4 < 1.3:
                    c.core(c.star(x, y, 10, 3.6, 6, 15), ["w", "l", "g"], "o")
        if i >= 4:
            for k in range(5 if i < 7 else 4):
                c.bit(34 + k * 6, 54 - (i - 3) * (2 + k % 3), "l", "d", 3 if i < 6 else 2)
        F.append(c)
    save("squall_arrow", "Arrow Squall, arrows driving down slantwise like rain, three to a tile", GREEN, F)


def net_fall():
    """Snare Net: a weighted rope net opens in the air, drops over the target and draws tight."""
    F = []
    P = {"o": "2a1c0c", "s": "7a5630", "t": "c89a5c", "h": "f0d49a", "k": "3a3e48", "m": "8c94a4"}
    for i in range(9):
        c = C()
        w = [8, 17, 23, 24, 20, 17, 17, 17, 0][i]
        top = [8, 8, 12, 19, 21, 22, 22, 24, 0][i]
        bot = [16, 22, 34, 54, 60, 60, 60, 60, 0][i]
        if w:
            def pt(u, v):                                   # a dome: narrow above, wide below
                hw = w * (.35 + .65 * math.sin(min(1, v * 1.15) * math.pi / 2))
                return (X + (u * 2 - 1) * hw, top + (bot - top) * v + 4 * math.cos((u * 2 - 1) * 1.4) * (1 - v))
            n = 5
            lines = []
            for k in range(-n, n + 1):
                for s in (1, -1):
                    seg = [pt(min(1, max(0, (k / n + s * v / 1.0 if s > 0 else 1 - k / n - v))), v) for v in [q / 8 for q in range(9)]
                           if 0 <= (k / n + v if s > 0 else 1 - k / n - v) <= 1]
                    if len(seg) > 1:
                        lines.append(seg)
            for seg in lines:
                m = c.stroke(seg, 1.7)
                c.flat(m, "t")
            rim = c.stroke([pt(q / 8, 1) for q in range(9)], 2.6)
            c.lit(rim, ["h", "t", "s"], "o")
            for q in range(5):
                x, y = pt(q / 4, 1)
                c.lit(c.oval(x, y, 2.8), ["m", "k"], "o")
            c.lit(c.oval(*pt(.5, 0), 3), ["h", "s"], "o")
        else:
            for k in range(6):
                c.bit(X - 15 + k * 6, 56 + k % 2 * 3, "t", "s", 2)
        F.append(c)
    save("net_fall", "Snare Net, a weighted net opens, drops over the target and draws tight", P, F)


# ---- level 300: Constellation
STARS = [(12, 10), (25, 5), (38, 9), (48, 19), (53, 32), (49, 45), (40, 54)]     # the bow's back, star by star
NIGHT = {"o": "1a2460", "b": "4c78e0", "c": "a8d0ff", "y": "ffd84a", "l": "fff4b4", "w": "ffffff", "d": "b0700c"}


def spark(c, x, y, r, hot=True):
    c.core(c.star(x, y, r, r * .28 + .5, 4, 0), ["w", "w", "l", "y"] if hot else ["w", "c", "b"], "d" if hot else "o")


def star_bow():
    """Constellation, the cast: star by star a great bow is drawn in the sky over the caster, bends, and looses."""
    F = []
    for i in range(12):
        c = C()
        n = [2, 4, 6, 7, 7, 7, 7, 7, 7, 7, 0, 0][i]
        pull = [0, 0, 0, 0, 4, 9, 13, 15, 0, 0, 0, 0][i]
        pts = STARS[:n]
        if n:
            m = c.stroke(pts, 2.2) if n > 1 else None
            if m is not None:
                c.line(m, "o"); c.flat(m, "c" if i < 8 else "b")
            if n == 7:                                      # the string and the arrow of light
                mid = (26 - pull * .5, 30 + pull * .7)
                st = c.stroke([STARS[0], mid, STARS[-1]], 1.4)
                c.flat(st, "c")
                if 4 <= i < 8:
                    tip = (mid[0] + 33, mid[1] - 20)
                    m = c.stroke([mid, tip], 3)
                    c.line(m, "d"); c.flat(m, "l")
                    c.lit(c.poly([(tip[0] + 5, tip[1] - 3), (tip[0] - 5, tip[1] - 3), (tip[0] - 1, tip[1] + 6)]), ["w", "l"], "d")
            for k, (x, y) in enumerate(pts):
                new = k >= n - 2 and i < 4
                spark(c, x, y, (8 if new else 5.4) + (1.4 if (i + k) % 3 == 0 else 0) + (2 if i == 8 else 0), k % 3 != 1)
        if i == 8:                                          # loosed
            m = c.stroke([(28, 32), (62, 1)], 2, 7)
            c.core(m, ["w", "l", "y"], "d", at=(62, 1))
        if i == 9:
            c.core(c.star(58, 6, 13, 3, 4, 45), ["w", "w", "l"], "d")
        if i >= 10:
            for k, (x, y) in enumerate(STARS):
                if i == 10:
                    spark(c, x, y + 2, 3.6, k % 3 != 1)
                elif k % 2:
                    c.bit(x, y + 5, "l", "b", 2)
        F.append(c)
    save("star_bow", "Constellation, the cast: star by star a great bow is drawn over the caster, bends and looses", NIGHT, F)


def star_fall():
    """Constellation, each tile: a star comes down on a blue tail, lands, and stands there shining before it goes out."""
    F = []
    for i in range(10):
        c = C()
        if i < 3:
            x, y = [33, 40, 46][i], [6, 26, 45][i]
            L = [10, 24, 32][i]
            m = c.stroke([(x - L * .36, y - L), (x, y)], 1.4, 8)
            c.core(m, ["w", "c", "c", "b"], "o", at=(x, y))
            spark(c, x, y, 9)
        elif i < 8:
            R = [22, 17, 19, 15, 11][i - 3]
            for k in range(4):                              # long rays between the star's own points
                if i in (3, 4):
                    c.core(c.poly(rot([(0, -3), (R * .9, 0), (0, 3)], 45 + 90 * k, 47, 47)), ["c", "b"], "o", at=(47, 47))
            spark(c, 47, 47, R)
            c.core(c.oval(47, 47, R * .26), ["w"], None)
        if i >= 4:
            for k in range(6):
                if i == 9 and k % 2:
                    continue
                a = math.radians(k * 60 + i * 11)
                r = 10 + (i - 3) * 2.4
                x, y = 47 + r * math.cos(a), 49 + r * .6 * math.sin(a) - (i - 4) * 2
                c.bit(x, y, "l" if k % 2 else "c", "y" if k % 2 else "b", 3 if i < 8 else 2)
        F.append(c)
    save("star_fall", "Constellation, each tile: a star comes down on a blue tail, lands and stands there shining", NIGHT, F)


ALL = [twin_shafts, volley_hit, scatter_shafts, recoil_blast, hunter_mark, glance_hit, mercy_feather, pin_shaft, lance_wake, true_eye,
       far_shot, squall_arrow, net_fall, star_bow, star_fall]
if __name__ == "__main__":
    import sys
    for f in ALL:
        if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]:
            f()
