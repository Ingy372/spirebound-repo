"""The class basics drawn again in Tibia's manner (art/effects/hand/TIBIA_MANNER.md; Jay, 2026-12-24: "it looks like
its from another game"). Five missiles and four hits. What changed from class_basics.py: they fill the tile as Tibia's
do, the line round them is one pixel of the darkest tone of their own colour (near-black only on wood and iron), and
the inside steps through five or six tones from a hot or lit point, not two flat ones.
Writes .local/review/fx_hand/base/.
"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from lay import Lay, write

FIRE = {"o": "4a0a06", "d": "8a1408", "r": "d2300c", "a": "f6781a", "y": "ffc23a", "l": "fff08a", "w": "ffffff"}
VIOLET = {"o": "2a0c52", "d": "5622a0", "v": "8a48e0", "p": "b684ff", "l": "dcc4ff", "w": "ffffff"}
ICE = {"o": "10285a", "d": "2a5aa8", "m": "4e92d8", "c": "8cc8f0", "l": "c8ecff", "w": "ffffff"}
ARROW = {"o": "141008", "s": "a87a40", "t": "d8b070", "h": "aab0bc", "w": "f4f6fa", "n": "46a830", "e": "9ee058"}
THORN = {"o": "081c0a", "d": "18481c", "n": "2e7a2a", "e": "62b040", "p": "b4e070", "w": "f2ffd8", "b": "5a3a1a", "s": "8a6234"}
STRIKE = {"o": "103a14", "d": "1f7a2a", "g": "46c040", "l": "a6f070", "y": "ffe45a", "w": "ffffff", "b": "5a3a1a", "s": "c09050"}


def paint(c, cx, cy, deg, fn, outline, k=1.0):
    """Paint a shape given as fn(u, v) -> letter or None (u along deg, v across it), then its one-pixel line."""
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    n = c.n
    m = np.zeros((n, n), bool)
    for y in range(n):
        for x in range(n):
            dx, dy = x - cx, y - cy
            ch = fn((dx * ca - dy * sa) / k, dx * sa + dy * ca)
            if ch:
                c.g[y, x] = ch
                m[y, x] = True
    if outline:
        c.g[Lay.rim(m)] = outline
    return m


def tone(ramp, heat):
    return ramp[max(0, min(len(ramp) - 1, int(heat * len(ramp))))]


def spike(c, cx, cy, deg, r0, r1, w, ramp, outline, peak=0.3, lit=-1):
    """A tongue, shard or ray pointing out from a centre: widest a third of the way along, hottest at its root,
    one side a tone lighter."""
    L = max(r1 - r0, 0.01)

    def fn(u, v):
        t = (u - r0) / L
        if not 0 <= t <= 1:
            return None
        hw = w / 2 * (t / peak if t < peak else (1 - t) / (1 - peak))
        hw = max(hw, 0.55)
        if abs(v) > hw:
            return None
        return tone(ramp, (1 - t) * 0.7 + 0.2 * (1 - abs(v) / hw) + (0.12 if v * lit > 0 else 0))
    return paint(c, cx, cy, deg, fn, outline)


def ball(c, cx, cy, r, ramp, outline, hl=(-0.25, -0.3)):
    hx, hy = cx + hl[0] * r, cy + hl[1] * r

    def fn(u, v):
        if u * u + v * v > r * r:
            return None
        return tone(ramp, 1 - math.hypot(cx + u - hx, cy + v - hy) / (r * 1.35))
    return paint(c, cx, cy, 0, fn, outline)


def bit(c, x, y, ch, edge=None, s=2):
    x, y = round(x), round(y)
    for dy in range(-1 if edge else 0, s + (1 if edge else 0)):
        for dx in range(-1 if edge else 0, s + (1 if edge else 0)):
            if 0 <= x + dx < c.n and 0 <= y + dy < c.n:
                inner = 0 <= dx < s and 0 <= dy < s
                corner = edge and not inner and (dx in (-1, s)) and (dy in (-1, s))
                if not corner:
                    c.g[y + dy, x + dx] = ch if inner else edge


def polar(cx, cy, r, deg):
    return cx + r * math.cos(math.radians(deg)), cy - r * math.sin(math.radians(deg))


C = 15.5


# ================================================================ the missiles
def ember_bolt(deg):
    """A ball of fire with a licking tail: a white-gold heart, orange body, red rim."""
    c = Lay(32)
    k = 1.0 if deg == 0 else 1.08
    R = 6.2

    def fn(u, v):
        u -= 5
        if u >= 0:
            if u * u + v * v > R * R:
                return None
        else:
            t = -u / 17.0
            if t > 1:
                return None
            hw = R * (1 - t) ** 0.9 * (0.85 + 0.15 * math.cos(t * 11)) + 0.6      # a licking tail that thins to a point
            if abs(v - 1.2 * math.sin(t * 5)) > hw:
                return None
        heat = 1 - math.hypot((u - 1.5) * (0.5 if u < 0 else 1), v + 0.6) / (R * 1.75)
        return tone("drraayylw", max(0, heat) ** 1.3)
    paint(c, C, C, deg, fn, "o", k)
    for u, v in ((-13, -5.5), (-9, 6.5), (-15, 4)):         # embers shed behind it
        a = math.radians(deg)
        bit(c, C + (u * math.cos(a) + v * math.sin(a)) * k, C + (-u * math.sin(a) + v * math.cos(a)), "a", "d", s=1 if u == -15 else 2)
    return c


def violet_spark(deg):
    """A fork of violet lightning: a white-violet zigzag with a side branch and a bright knot at its head."""
    c = Lay(32)
    a = math.radians(deg)
    k = 1.0 if deg == 0 else 1.08

    def at(u, v):
        return (C + (u * math.cos(a) + v * math.sin(a)) * k, C + (-u * math.sin(a) + v * math.cos(a)))
    main = [at(-13, 1), at(-7, -4.5), at(-3, 3.5), at(3, -3), at(7, 1)]
    branch = [at(-3, 3.5), at(0, 8.5)]
    for pts, wd in ((main, 5), (branch, 4)):
        c.path(pts, "o", width=wd)
    for pts, wd in ((main, 3), (branch, 2)):
        c.path(pts, "v", width=wd)
    c.path(main, "l", width=1)
    c.path(main[2:], "w", width=1)
    x, y = at(8, 0.6)
    ball(c, x, y, 4.2, "vpllww", "o")
    return c


def ice_shard(deg):
    """A long cut crystal: a white upper face, blue lower faces, a navy line, two chips shed behind."""
    c = Lay(32)
    k = 1.0 if deg == 0 else 1.08

    def fn(u, v):
        if not -13 <= u <= 14:
            return None
        hw = 5.2 * ((u + 13) / 11 if u < -2 else (14 - u) / 16)
        if abs(v) > hw + 0.3:
            return None
        if v < -hw * 0.35:
            return "l" if u < 3 else "w"                    # the upper face, catching the light
        if v < hw * 0.1:
            return "w" if -6 < u < 6 else "l"
        if v < hw * 0.55:
            return "c" if u > -4 else "m"
        return "m" if u > 0 else "d"
    paint(c, C, C, deg, fn, "o", k)
    a = math.radians(deg)
    for u, v, s in ((-14, -5, 2), (-12, 6, 2), (-9, -7.5, 1)):
        bit(c, C + (u * math.cos(a) + v * math.sin(a)) * k, C + (-u * math.sin(a) + v * math.cos(a)), "l", "d", s=s)
    return c


def trail_arrow(deg):
    """A plain arrow as thin as Tibia's own: pale wood, a steel head, green fletching, a near-black line."""
    c = Lay(32)
    k = 1.0 if deg == 0 else 1.08

    def fn(u, v):
        av = abs(v)
        if 7 <= u <= 13.5:                                  # the head
            hw = 3.4 * (13.5 - u) / 6.5 + 0.5
            if av <= hw and not (u < 8.5 and av < 1.2 and False):
                return "w" if v < 0.6 else "h"
        if -12.5 <= u <= -5.5 and 0.5 < av <= 4.2:           # the fletching: two swept feathers
            back = -12.5 + (4.2 - av) * 0.9
            front = -5.5 - (av - 0.5) * 0.9
            if back <= u <= front:
                return "e" if av < 2 else "n"
        if -11 <= u <= 8 and av <= 2:                     # the shaft
            return "t" if v < 0 else "s"
        return None
    paint(c, C, C, deg, fn, "o", k)
    return c


def thorn_dart(deg):
    """A bramble thorn: a curved green spine with a pale point, a brown woody root and two small leaves."""
    c = Lay(32)
    k = 1.0 if deg == 0 else 1.08

    def fn(u, v):
        if not -12 <= u <= 14:
            return None
        bend = 0.012 * (u - 2) ** 2 - 1.2                    # the spine curves like a claw
        w = 4.6 * (1 - (u + 12) / 26) ** 0.7 + 0.5
        d = v - bend
        if -12 <= u < -8 and abs(d) <= w:
            return "s" if d < 0 else "b"                    # the root it was torn from
        if abs(d) > w:
            return None
        if u > 9:
            return "w" if d < 0 else "p"
        if d < -w * 0.3:
            return "p" if u > 2 else "e"
        if d < w * 0.35:
            return "e" if u > -2 else "n"
        return "n" if u > 3 else "d"
    paint(c, C, C, deg, fn, "o", k)
    for s in (-1, 1):                                       # two leaves at the root
        spike(c, C, C, deg + 180 - s * 38, 7, 14.5, 5.5, "dnnee", "o", peak=0.45, lit=s)
    return c


# ================================================================ the hits (one tile, centred as Tibia's are)
def ember_hit():
    cx, cy = C, 17.0
    arms = [(20, 1.0), (62, 0.85), (98, 1.12), (140, 0.9), (188, 0.85), (248, 0.62), (318, 0.72)]
    hot, warm, cool = "drraayylw", "ddrraay", "ddddrra"
    F = []
    for i in range(8):
        c = Lay(32)
        if i <= 2:
            L = [6, 10, 13.5][i]
            for a, f in arms:
                spike(c, cx, cy, a + i * 3, 1, L * f, [4.5, 6, 6.5][i], hot, "o")
            ball(c, cx, cy, [3.6, 5.2, 5.6][i], "aayyllww", "r")
        elif i == 3:
            for a, f in arms:
                spike(c, cx, cy, a + 9, 3.5, 14 * f, 6, warm, "o")
            ball(c, cx, cy, 3.6, "aayyl", "r")
        elif i == 4:
            for a, f in arms:
                spike(c, cx, cy, a + 13, 7, 15 * f, 5, warm, "o", peak=0.5)
        elif i == 5:
            for q, (a, f) in enumerate(arms):
                if q % 2 == 0:
                    spike(c, cx, cy, a + 17, 10.5, 15.5 * f, 4, cool, "o", peak=0.5)
                else:
                    x, y = polar(cx, cy, 12 * f, a + 17); bit(c, x, y, "a", "d")
        elif i == 6:
            for q, (a, f) in enumerate(arms):
                x, y = polar(cx, cy, 13.5 * f, a + 21); bit(c, x, y - 1, "a" if q % 2 else "r", "d" if q % 2 else "o")
        else:
            for q, (a, f) in enumerate(arms[::2]):
                x, y = polar(cx, cy, 14 * f, a + 25); bit(c, x, y - 2, "r", "o")
        F.append(c)
    return F


def violet_hit():
    cx, cy = C, C
    forks = [(15, 13.5, 1), (70, 12, -1), (128, 13.5, 1), (185, 12, -1), (240, 13, 1), (305, 12.5, -1)]
    F = []

    def zig(a, r0, r1, sgn):
        pts, n = [], 4
        for q in range(n + 1):
            r = r0 + (r1 - r0) * q / n
            off = (0 if q in (0,) else sgn * (5 if q % 2 else -4)) * (0.5 + 0.5 * q / n)
            x, y = polar(cx, cy, r, a)
            px, py = math.sin(math.radians(a)), math.cos(math.radians(a))
            pts.append((x + px * off * 0.6, y + py * off * 0.6))
        return pts
    for i in range(6):
        c = Lay(32)
        reach = [0.45, 0.78, 1, 1, 1, 1][i]
        r0 = [0, 0, 0, 4, 8, 11][i]
        for q, (a, r, sg) in enumerate(forks):
            if i == 4 and q % 3 == 1:
                continue
            if i == 5:
                x, y = polar(cx, cy, r * 0.95, a + 6)
                c.line((x - 1, y - 1), (x + 1, y + 1) if q % 2 else (x + 1, y - 2), "o", width=3)
                c.line((x - 1, y - 1), (x + 1, y + 1) if q % 2 else (x + 1, y - 2), "v", width=1) if False else None
                if q % 2 == 0:
                    bit(c, x, y, "p", "d", s=1)
                continue
            pts = [p for p in zig(a + (i % 2) * 5, 0, r * reach, sg)]
            if r0:
                pts = pts[{4: 1, 8: 2}[r0]:]
            if len(pts) < 2:
                continue
            c.path(pts, "o", width=4)
            c.path(pts, "v", width=2)
            if i < 4:
                c.path(pts[:3], "l", width=1)
        if i <= 2:
            ball(c, cx, cy, [3.2, 4.4, 4.8][i], "vppllwww", "o")
        elif i == 3:
            ball(c, cx, cy, 2.6, "ppllw", "o")
        F.append(c)
    return F


def frost_hit():
    cx, cy = C, 16.5
    sh = [(12, 13.5), (50, 10.5), (88, 14.5), (128, 11), (168, 13.5), (212, 9.5), (268, 11.5), (322, 10)]
    ice, pale = "dmmccllww", "ddmmccl"
    F = []
    for i in range(7):
        c = Lay(32)
        if i <= 2:
            k = [0.45, 0.8, 1][i]
            for a, r in sh:
                spike(c, cx, cy, a, 1, r * k, [4, 5.5, 6][i], ice, "o", peak=0.35)
            ball(c, cx, cy, [3, 4.2, 4.6][i], "ccllwww", "d")
        elif i == 3:                                        # it cracks: every other shard already loose
            for q, (a, r) in enumerate(sh):
                spike(c, cx, cy, a + 3, 4 if q % 2 else 2, r + (1.5 if q % 2 else 0), 5.5, ice if q % 2 == 0 else pale, "o", peak=0.4)
            ball(c, cx, cy, 2.6, "cllw", "d")
        elif i == 4:
            for q, (a, r) in enumerate(sh):
                spike(c, cx, cy, a + 6, r * 0.6, r + 2.5, 4.6, pale, "o", peak=0.5)
        elif i == 5:
            for q, (a, r) in enumerate(sh):
                if q % 2 == 0:
                    spike(c, cx, cy, a + 9, r * 0.85, r + 3, 3.6, pale, "o", peak=0.5)
                else:
                    x, y = polar(cx, cy, r + 1, a + 9); bit(c, x, y, "l", "d")
        else:
            for q, (a, r) in enumerate(sh[::2]):
                x, y = polar(cx, cy, r + 2, a + 12); bit(c, x, y, "l" if q % 2 else "c", "d")
        F.append(c)
    return F


def arrow_hit():
    cx, cy = C, 16.0
    long_ = [(38, 15), (128, 13), (218, 15), (308, 13)]
    short = [(83, 9.5), (173, 8.5), (263, 9.5), (353, 8.5)]
    ray, dim = "dgglllyyw", "dggll"
    spl = [(65, 1.0, 100), (155, 0.9, 20), (290, 0.95, 60)]
    F = []
    for i in range(6):
        c = Lay(32)
        if i <= 2:
            k = [0.5, 1, 1][i]
            for a, r in long_:
                spike(c, cx, cy, a, [1, 1, 2.5][i], r * k, [5, 7, 6][i], ray, "o", peak=0.3)
            if i >= 1:
                for a, r in short:
                    spike(c, cx, cy, a, 1, r * (1 if i == 1 else 0.8), 5.2, ray, "o", peak=0.35)
            ball(c, cx, cy, [3.4, 5, 3.6][i], "yyyww" if i < 2 else "lyy", "d")
        elif i == 3:
            for a, r in long_:
                spike(c, cx, cy, a + 4, 6.5, r + 1.5, 4.4, dim, "o", peak=0.5)
        elif i == 4:
            for a, r in long_:
                spike(c, cx, cy, a + 7, 10.5, r + 2, 3.4, dim, "o", peak=0.5)
        else:
            for q, (a, r) in enumerate(long_):
                x, y = polar(cx, cy, r + 1, a + 10); bit(c, x, y, "g", "o", s=2 if q % 2 else 1)
        if 1 <= i <= 4:                                     # splinters of the shaft thrown off
            for a, f, turn in spl:
                rr = [0, 6, 10, 13, 14.5][i] * f
                x, y = polar(cx, cy, rr, a)
                spike(c, x, y, turn + i * 35, -3.2, 3.2, 3.2, "bss", "o", peak=0.5)
        F.append(c)
    return F


MISSILES = [("ember_bolt", ember_bolt, FIRE, "a ball of orange fire with a white-gold heart and two tails, embers shed behind"),
            ("violet_spark", violet_spark, VIOLET, "a fork of violet lightning with a bright knot at its head"),
            ("ice_shard", ice_shard, ICE, "a long cut crystal of ice, white above and blue below"),
            ("trail_arrow", trail_arrow, ARROW, "a plain arrow: pale wood, steel head, green fletching"),
            ("thorn_dart", thorn_dart, THORN, "a curved bramble thorn with a pale point, torn off with two leaves")]
HITS = [("ember_hit", ember_hit, FIRE, "a burst of flame tongues round a white-gold heart that breaks into embers"),
        ("violet_hit", violet_hit, VIOLET, "a knot of violet lightning forks that lets go of its centre and breaks up"),
        ("frost_hit", frost_hit, ICE, "a burst of ice shards that cracks into chips"),
        ("arrow_hit", arrow_hit, STRIKE, "a green-gold strike star with three splinters of the shaft thrown off")]

if __name__ == "__main__":
    for name, fn, pal, what in MISSILES:
        write(name, [f"# {name} (a missile, one tile): {what}.", "# missile e ne"], pal, [fn(0), fn(45)])
    for name, fn, pal, what in HITS:
        write(name, [f"# {name} (one tile): {what}."], pal, fn())
