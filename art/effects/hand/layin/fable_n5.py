"""The fourth round, second half (Fable, 2026-12-26 late): Tailwind 40, Lance Shot 47, Battle Hymn 49, Eagle Eye 55,
Rapid Volley 58, Arcane Empower 58. The helps are small, beside the person, clear of the name, and stay up about a
second and a half (Jay on Rally Cry: "its to brief"); the two attacks are big.

  python art/effects/hand/layin/fable_n5.py [name ...]
"""
import math
import random
import sys

from kit import C, save

TAU = math.tau

GUST = {"o": "2a2050", "V": "6a58c0", "v": "a898f0", "l": "dcd4ff", "w": "ffffff"}


def tail_gust():
    """Tailwind (a help, small): the wind at your back. Three pale violet curls of air sweep past the feet from left
    to right, one after another, each ending in a little hook; the last one leaves two motes."""
    F, y0 = [], 52
    for i in range(16):
        c = C()
        for k in range(3):
            t = (i - k * 2) % 8 if i < 14 else None
            if t is None or i - k * 2 < 0 or t > 5:
                continue
            x0 = 30 + t * 4.5
            yy = y0 + (k - 1) * 4
            L = [5, 10, 14, 14, 10, 5][t]
            pts = [(x0, yy), (x0 + L * .5, yy - 1), (x0 + L, yy)]
            hook = [(x0 + L, yy), (x0 + L + 2.5, yy - 2.5), (x0 + L + .5, yy - 4)]
            m = c.stroke(pts, .7, 1.8) | c.stroke(hook, 1.6, .7)
            c.lit(m, ["w", "l", "v"], "V" if 1 <= t <= 4 else None, light=(0, -1))
        if i >= 14:
            for q in range(2 if i == 14 else 1):
                c.bit(52 + q * 6, 50 + q * 4, "l", "V", 1 + (i == 14))
        F.append(c)
    save("tail_gust", "Tailwind: three pale violet curls of air sweep past the feet from behind, one after another (Fable)", GUST, F)


LANCE = {"o": "0c2010", "G": "1e5a2c", "g": "4cae5c", "l": "b8f0c0", "w": "ffffff", "k": "56606c", "s": "b4c0cc"}


def lance_wake():
    """Lance Shot, on each tile the lance passes: the air it tears. A white slit opens across the tile, four straight
    streaks of pale green air are thrown out from it, and steel splinters hang a moment and drop."""
    F, x, y = [], 47, 46
    for i in range(8):
        c = C()
        if i <= 3:
            L = [8, 15, 15, 10][i]
            m = c.stroke([(x - L, y), (x + L, y)], .8, [2.2, 3.2, 2.2, 1.2][i])
            c.lit(m, ["w", "l"], "G" if i < 3 else None, light=(0, -1))
        if 1 <= i <= 5:
            for sy in (-1, 1):
                for sx in (-1, 1):
                    d = (i - 1) * 2.6
                    bx = x + sx * 6
                    pts = [(bx + sx * d, y + sy * (2 + d * .5)), (bx + sx * (7 + d * 1.6), y + sy * (5 + d * 1.1))]
                    m = c.stroke(pts, 1.6 if i < 4 else 1.0, .5)      # straight streaks of driven air, thrown back and out
                    c.lit(m, ["w", "l", "g"], "G" if i < 3 else None, light=(0, -1))
        if i >= 2:
            n = [0, 0, 5, 5, 5, 5, 4, 2][i]
            for q in range(n):
                sx = x - 12 + q * 6
                sy = y - 3 + (q % 2) * 5 + max(0, i - 4) * 3.2
                c.bit(sx, sy, "s" if q % 2 else "w", "k", 2 if i < 6 else 1)
        F.append(c)
    save("lance_wake", "Lance Shot: a white slit torn across the tile, streaks of pale green air thrown out from it, steel splinters dropping (Fable)", LANCE, F)


HYMN = {"o": "2a0c08", "D": "7a1418", "r": "d0302c", "p": "ff7a5a", "y": "ffd84a", "a": "c88a1c"}


def note(c, x, y, s=1.0, two=False, edge="o"):
    """A music note: a round head leaning right, a stem, a flag (or a beam to a second head)."""
    c.lit(c.oval(x, y, 2.6 * s, 2.0 * s), ["p", "r", "D"], edge, light=(-.5, -1))
    c.flat(c.stroke([(x + 2.2 * s, y - .5), (x + 2.2 * s, y - 8.5 * s)], 1.1, 1.1), "r")
    if two:
        c.lit(c.oval(x + 6.5 * s, y - 1.5 * s, 2.6 * s, 2.0 * s), ["p", "r", "D"], edge, light=(-.5, -1))
        c.flat(c.stroke([(x + 8.7 * s, y - 2), (x + 8.7 * s, y - 10 * s)], 1.1, 1.1), "r")
        c.flat(c.stroke([(x + 2.2 * s, y - 8.5 * s), (x + 8.7 * s, y - 10 * s)], 1.8, 1.8), "y")
    else:
        c.flat(c.stroke([(x + 2.2 * s, y - 8.5 * s), (x + 5.5 * s, y - 5.5 * s)], 1.6, .8), "y")


def hymn_notes():
    """Battle Hymn (a help, small): the song. Red notes with gold flags rise one after another beside the shoulder,
    swaying, a beamed pair in the middle of them, each fading at the top; about a second and a half."""
    F, x0, y0 = [], 53, 50
    for i in range(16):
        c = C()
        for k in range(4):
            t = i - k * 3
            if t < 0 or t > 6:
                continue
            nx = x0 + math.sin(t * .9 + k) * 2.6 + (k % 2) * 3 - 1
            ny = y0 - t * 3.6
            if t == 6:
                c.bit(nx, ny, "y", "a", 1); c.bit(nx + 3, ny - 2, "p", None, 1)
                continue
            note(c, nx, ny, 1.0 if t < 5 else .75, two=(k == 1), edge="o" if t < 5 else None)
        if i == 15:
            c.bit(x0, y0 - 14, "y", "a", 1)
        F.append(c)
    save("hymn_notes", "Battle Hymn: red music notes with gold flags rise beside the shoulder one after another, swaying (Fable)", HYMN, F)


EAGLE = {"o": "2a1c08", "D": "6a4a22", "t": "a8763a", "p": "e8cf9a", "w": "ffffff", "y": "ffd84a", "a": "c88a1c", "k": "181410"}


def eagle_mark():
    """Eagle Eye (a help, small): an eagle's head in profile, white-crowned with a hooked gold beak and a hard dark
    eye, turns in beside the shoulder, its eye flashes gold, and it draws back into three small feathers."""
    F, x, y = [], 53, 38
    for i in range(16):
        c = C()
        s = [.4, .7, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, .8, .5, 0, 0][i]
        if s:
            head = c.poly([(x - 6 * s, y - 2 * s), (x - 3 * s, y - 6 * s), (x + 2 * s, y - 6.5 * s), (x + 5 * s, y - 3 * s),
                           (x + 4 * s, y + 1 * s), (x + 1 * s, y + 5 * s), (x - 5 * s, y + 6 * s), (x - 7 * s, y + 2 * s)])
            c.lit(head, ["w", "p", "t"], "o", light=(-.3, -1))
            neck = c.poly([(x - 7 * s, y + 2 * s), (x - 5 * s, y + 6 * s), (x + 1 * s, y + 5 * s), (x - 1 * s, y + 9 * s), (x - 8 * s, y + 8 * s)])
            c.lit(neck, ["t", "D"], "o", light=(-.3, -1))
            beak = c.poly([(x + 4 * s, y - 3 * s), (x + 9 * s, y - 1.5 * s), (x + 8.5 * s, y + 2.5 * s), (x + 6.5 * s, y + 0 * s), (x + 4 * s, y + 1 * s)])
            c.lit(beak, ["y", "a"], "o", light=(-.3, -1))
            if s == 1:
                c.flat(c.stroke([(x - 2, y - 3.6), (x + 3.4, y - 2.6)], 1.1, .8) & head, "D")   # the brow
                c.flat(c.oval(x + 1.2, y - 1.4, 1.3, 1.3), "y" if i in (5, 6, 9) else "k")
                if i in (5, 9):                               # the eye flashes
                    c.flat(c.star(x + 1.2, y - 1.4, 4.2, 1, 4, 0), "y")
                    c.flat(c.oval(x + 1.2, y - 1.4, .8, .8), "w")
        if i >= 12:
            n = [3, 3, 3, 2][i - 12]
            for q in range(n):
                fx_, fy = x - 5 + q * 5, y + (i - 12) * 3.5 + q % 2 * 3
                c.lit(c.stroke([(fx_ - 2, fy - 2), (fx_ + 2, fy + 2)], .7, 1.7 if i < 15 else 1), ["p", "t"], "o" if i < 14 else None)
        F.append(c)
    save("eagle_mark", "Eagle Eye: an eagle's head in profile turns in beside the shoulder, its eye flashes gold, it draws back into feathers (Fable)", EAGLE, F)


PINS = {"o": "141210", "d": "5a3c22", "t": "b07c44", "k": "56606c", "s": "b4c0cc", "w": "f8fbff", "l": "8ed89c", "r": "c8282c"}


def volley_pins():
    """Rapid Volley's hit (one picture for the five arrows): five arrows thud into the target one after another from
    the upper left, each with a white knock where it lands, and stand quivering in a fan before they drop away."""
    F, x, y = [], 42, 42
    lands = [(-9, -4), (7, -8), (-3, 5), (11, 3), (1, -1)]
    for i in range(12):
        c = C()
        for q, (dx, dy) in enumerate(lands):
            t = i - q * 1.4
            if t < 0:
                continue
            tx, ty = x + dx, y + dy
            if i >= 10:                                       # they drop away
                c.bit(tx - 4, ty - 6 + (i - 10) * 5, "t", "d", 2 if i == 10 else 1)
                continue
            wob = math.sin(t * 2.4) * max(0, 2.2 - t * .5)
            ax, ay = tx - 8 + wob, ty - 13
            c.lit(c.stroke([(ax, ay), (tx, ty)], 1.0, 1.0), ["t", "d"], "o", light=(-.5, -1))
            ux, uy = (tx - ax) / 15.3, (ty - ay) / 15.3      # two thin grey vanes laid back along the shaft
            for sd in (-1, 1):
                v = c.poly([(ax, ay), (ax - uy * sd * 2.2 - ux, ay + ux * sd * 2.2 - uy), (ax - uy * sd * 2.0 + ux * 3, ay + ux * sd * 2.0 + uy * 3), (ax + ux * 4, ay + uy * 4)])
                c.flat(v, "s")
            if t < 1.4:
                c.lit(c.star(tx, ty, 5 if t < .7 else 3.4, 1.4, 4, 45), ["w", "s"], "k")
            if 1 <= t < 3:
                c.bit(tx + 2, ty + 2 + t * 1.5, "r", None, 1)
        if i == 11:
            c.bit(x + 9, y + 8, "s", None, 1)
        F.append(c)
    save("volley_pins", "Rapid Volley: five arrows thud into the target one after another and stand quivering in a fan (Fable)", PINS, F)


RUNE = {"o": "1a0c3a", "V": "5a34c0", "v": "9a78f4", "l": "d4c4ff", "w": "ffffff", "y": "ffe9a0"}


def rune_wheel():
    """Arcane Empower (a help, small): a small wheel of violet light turns once beside the shoulder: a ring, three
    spokes, a bright rune-point at each spoke's end and a white heart; it brightens, holds, and winks out."""
    F, x, y = [], 53, 39
    for i in range(16):
        c = C()
        s = [.3, .6, .9, 1, 1, 1, 1, 1, 1, 1, 1, 1, .9, .6, .3, 0][i]
        if s:
            R = 7.5 * s
            band = c.oval(x, y, R, R) & ~c.oval(x, y, R - 1.5, R - 1.5)
            c.lit(band, ["l", "v", "V"], "o", light=(-.5, -1))
            for q in range(3):
                a = TAU * q / 3 + i * .26
                ex, ey = x + R * math.cos(a), y + R * math.sin(a)
                c.flat(c.stroke([(x, y), (ex, ey)], 1.0, 1.0), "v")
                c.lit(c.star(ex, ey, 2.8 * s, 1, 4, math.degrees(a)), ["w", "l"], "V")
            c.lit(c.oval(x, y, 2.2 * s, 2.2 * s), ["w", "y"], "V")
            if i in (5, 6, 10):                               # it brightens
                c.flat(c.star(x, y, 5.5, 1.2, 4, 45), "w")
        else:
            for q in range(3):
                a = TAU * q / 3 + .4
                c.bit(x + 6 * math.cos(a), y + 6 * math.sin(a), "l", "V", 1)
        F.append(c)
    save("rune_wheel", "Arcane Empower: a small wheel of violet light turns once beside the shoulder, a bright point on each spoke (Fable)", RUNE, F)


ALL = {f.__name__: f for f in (tail_gust, lance_wake, hymn_notes, eagle_mark, volley_pins, rune_wheel)}

if __name__ == "__main__":
    for n in sys.argv[1:] or ALL:
        ALL[n]()
        print("drawn:", n)
