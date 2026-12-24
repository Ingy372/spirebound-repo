"""Laying-in for the class basics of the spell looks brief (docs/design/spell-looks-art-brief-2026-12-24.md, order 1):
five missiles (east and north-east drawn, the rest turned from them) and four short, low hits that leave room for a
rank look above them. Writes .local/review/fx_hand/base/.

  ember_bolt    a short orange bolt, pale core, a spark tail          ember_hit    a small low burst of orange, gold flecks
  violet_spark  a small violet fork                                   violet_hit   a tight knot of violet forks
  ice_shard     a slim navy-and-white shard                           frost_hit    pale-blue shards, low and fast
  trail_arrow   a plain brown arrow, green fletching                  arrow_hit    a green-gold strike mark, two splinters
  thorn_dart    a dark-green thorn with a pale tip
"""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from lay import Lay, write
from ranks_va import P, petal, dots
from redo_dec23 import chunk, lump

FIRE = {"o": "5a0c04", "r": "e03a0c", "a": "ff9a1e", "y": "ffe45a", "w": "ffffff"}
VIOLET = {"o": "2a0e5e", "d": "5a2aa8", "v": "9858f0", "l": "dcc8ff", "w": "ffffff"}
ICE = {"o": "0a1a44", "d": "2452c8", "m": "5aa0ee", "l": "d8f2ff", "w": "ffffff"}
ARROW = {"o": "2a1a08", "b": "7a4e22", "s": "b8864a", "h": "d8dce4", "d": "14441a", "n": "4cae30", "e": "b0ee5c"}
THORN = {"o": "0c2a10", "d": "1e5a22", "n": "3c8e30", "e": "a8e070", "w": "f4ffe0"}
STRIKE = {"o": "0c3a1a", "d": "1e8a3a", "g": "4ed05a", "l": "b4f59a", "w": "ffffff", "y": "ffd84a", "a": "c88a14", "b": "7a4e22"}


def frame(deg):
    c = Lay(32)
    a = math.radians(deg)
    k = 1.0 if deg == 0 else 1.1                             # the diagonal a little longer: its pixels step

    def at(u, v):                                           # u along the flight (the head at +), v across it
        return (15.5 + u * k * math.cos(a) + v * math.sin(a), 15.5 - u * k * math.sin(a) + v * math.cos(a))
    return c, at


def ember_bolt(deg):
    c, at = frame(deg)
    for u, v in ((-13, 2), (-10, -2.5)):                     # the spark tail
        x, y = at(u, v); chunk(c, x - 1, y - 1, "y", "r")
    m = c.poly([at(-8, 0), at(0, -3.6), at(7, -3), at(11, 0), at(7, 3), at(0, 3.6)], "a")
    c.poly([at(-5, 0), at(1, -2.2), at(6, -1.8), at(9, 0), at(6, 1.8), at(1, 2.2)], "y")
    c.poly([at(2, -1.1), at(8, 0), at(2, 1.1)], "w")
    c.edge(m, "o")
    c.line(at(-11, 0), at(-8, 0), "r", width=2)
    return c


def violet_spark(deg):
    c, at = frame(deg)
    m = c.poly([at(-11, -3.6), at(1.5, -5.4), at(0, -1.6), at(11, -1.2), at(11, 1), at(-2.5, 5), at(-1.2, 1.4), at(-11, -0.8)], "v")   # a fat bolt: two wedges
    c.poly([at(1, 0.2), at(10, 0.1), at(-0.5, 3)], "l")
    c.poly([at(5, -0.6), at(10.5, -0.6), at(10.5, 0.6), at(5, 1.6)], "w")
    c.poly([at(-8, -2.4), at(0, -3.8), at(-1.2, -1.8)], "l")
    c.edge(m, "o")
    return c


def ice_shard(deg):
    c, at = frame(deg)
    m = c.poly([at(-10, 0), at(1, -3.4), at(11, 0), at(1, 3.4)], "d")
    c.poly([at(-8, -0.4), at(1, -2.6), at(10, -0.2), at(1, 0.4)], "w")
    c.poly([at(-4, 0.6), at(2, 0.6), at(8, 0.4), at(1, 2.4)], "m")
    c.edge(m, "o")
    x, y = at(-13, 1.5); chunk(c, x - 1, y - 1, "l", "d")
    return c


def trail_arrow(deg):
    c, at = frame(deg)
    for s in (-1, 1):                                       # green fletching
        m = c.poly([at(-12, s * 4), at(-8.5, s * 4), at(-5, s * 0.8), at(-9.5, s * 0.8)], "n")
        c.poly([at(-10.5, s * 3), at(-8.8, s * 3), at(-6.5, s * 1.2), at(-8.5, s * 1.2)], "e")
        c.edge(m, "d")
    c.line(at(-10, 0), at(8, 0), "o", width=4)               # the shaft
    c.line(at(-9, 0), at(8, 0), "b", width=2)
    c.line(at(-6, -0.5), at(7, -0.5), "s")
    m = c.poly([at(6, -3.4), at(12.5, 0), at(6, 3.4), at(8, 0)], "h")       # a plain iron head
    c.edge(m, "o")
    return c


def thorn_dart(deg):
    c, at = frame(deg)
    m = c.poly([at(-10, -3.2), at(-4, -2.6), at(11, 0), at(-4, 2.6), at(-10, 3.2), at(-6.5, 0)], "d")
    c.poly([at(-7, -1.6), at(-3, -1.6), at(6, -0.2), at(-3, 0.4)], "n")
    c.poly([at(2.5, -1.7), at(11, 0), at(2.5, 1.7)], "e")
    c.poly([at(6, -1.1), at(10.5, 0), at(6, 1.1)], "w")
    c.edge(m, "o")
    return c


# ---------------------------------------------------------------- the hits: short and low
def ember_hit():
    cx, cy, o = P(32)
    y0 = cy + 9
    F = []
    arms = [(12, 11), (52, 13), (92, 11), (128, 13), (168, 11)]   # only the upper half: it sits low on the tile
    for i in range(6):
        c = Lay(32)
        k = [0.55, 1, 1, 1, 0, 0][i]
        if i <= 2:
            for a, r in arms:
                petal(c, cx, y0, a + i * 3, 1, r * k, 6.5, "a", "o", "y")
            lump(c, cx, y0 - 1, [4, 5.5, 4.5][i], "ayw", "o", lob=0.08, squash=0.85)
        elif i == 3:
            for a, r in arms:
                petal(c, cx, y0, a + 9, r * 0.55, r + 2, 4.6, "a", "o", "y")
        if 2 <= i <= 4:                                     # gold flecks thrown up, not far
            for dx, dy in ((-10, -9), (-1, -14), (9, -10)):
                f = [0, 0, 0.75, 1, 1.15][i]
                chunk(c, cx + dx * f, y0 + dy * f, "y", "r")
        if i == 4:
            for a, r in arms[::2]:
                petal(c, cx, y0, a + 14, r * 0.9, r + 3, 3.4, "r", "o")
        if i == 5:
            dots(c, cx, y0 - 6, 6, 10, "a", 30, ry=6)
        F.append(c)
    return F


def violet_hit():
    cx, cy, o = P(32)
    y0 = cy + 6
    F = []
    arms = [(18, 12), (78, 10), (138, 12), (205, 9), (300, 9)]
    for i in range(6):
        c = Lay(32)
        k = [0.55, 0.9, 1, 1, 1, 0][i]
        if i <= 2:
            for q, (a, r) in enumerate(arms):
                petal(c, cx, y0, a + (8 if (q + i) % 2 else -8), 1, r * k, 5.5, "v", "o", "l")      # they jitter, as forks do
            lump(c, cx, y0, [3.2, 4.4, 3.6][i], "lw", "o", lob=0.06)
        elif i == 3:
            for q, (a, r) in enumerate(arms):
                petal(c, cx, y0, a + 12, r * 0.5, r + 2, 4.4, "v", "o", "l")
        elif i == 4:
            for a, r in arms[::2]:
                petal(c, cx, y0, a + 20, r * 0.85, r + 3, 3.4, "d", "o")
            dots(c, cx, y0, 4, 7, "l", 45)
        else:
            dots(c, cx, y0 - 1, 6, 10, "v", 15, ry=7)
        F.append(c)
    return F


def frost_hit():
    cx, cy, o = P(32)
    y0 = cy + 10
    F = []
    sh = [(14, 12), (50, 10), (90, 13), (130, 10), (166, 12)]
    for i in range(5):
        c = Lay(32)
        k = [0.6, 1, 1, 0, 0][i]
        if i <= 1:
            for a, r in sh:
                petal(c, cx, y0, a, 1, r * k, 6.5, "l", "o", "w")
            lump(c, cx, y0 - 1, [3.4, 4.4][i], "lw", "d", lob=0.06, squash=0.85)
        elif i == 2:
            for a, r in sh:
                petal(c, cx, y0, a + 5, r * 0.5, r + 2.5, 5.2, "l", "o", "w")
        elif i == 3:
            for a, r in sh[::2]:
                petal(c, cx, y0, a + 10, r * 0.9, r + 3.5, 3.6, "m", "o")
            dots(c, cx, y0 - 5, 4, 9, "l", 45, ry=5)
        else:
            dots(c, cx, y0 - 6, 6, 11, "m", 20, ry=6)
        F.append(c)
    return F


def arrow_hit():
    cx, cy, o = P(32)
    y0 = cy + 5
    F = []
    for i in range(5):
        c = Lay(32)
        if i <= 2:                                          # the strike mark: a slanted green-gold slash, as the arrow came
            L = [9, 14, 14][i]
            petal(c, cx, y0, 35, -L, L, [7.5, 9.5, 6.5][i], "g", "o", "y" if i < 2 else "l")
            petal(c, cx, y0, 125, -L * 0.6, L * 0.6, [6.5, 8, 5.5][i], "g", "o", "l")
            if i < 2:
                lump(c, cx, y0, [4, 5.2][i], "yw", "a", lob=0.05)
        if 1 <= i <= 3:                                     # two splinters of shaft thrown off
            for q, (dx, dy, a) in enumerate(((-10, -8, 120), (10, -6, 40))):
                f = [0, 0.6, 1, 1.3][i]
                petal(c, cx + dx * f, y0 + dy * f, a + i * 25, -4.4, 4.4, 4, "b", "o")
        if i == 3:
            dots(c, cx, y0 - 2, 4, 8, "g", 20, ry=5)
        if i == 4:
            dots(c, cx, y0 - 3, 6, 10, "d", 50, ry=6)
        F.append(c)
    return F


MISSILES = [("ember_bolt", ember_bolt, FIRE, "a short orange bolt with a pale core and a spark tail"),
            ("violet_spark", violet_spark, VIOLET, "a small violet fork"),
            ("ice_shard", ice_shard, ICE, "a slim navy-and-white shard"),
            ("trail_arrow", trail_arrow, ARROW, "a plain brown arrow with green fletching and an iron head"),
            ("thorn_dart", thorn_dart, THORN, "a dark-green thorn with a pale tip")]
HITS = [("ember_hit", ember_hit, FIRE, "a small low burst of orange with gold flecks; short, so a rank look shows over it"),
        ("violet_hit", violet_hit, VIOLET, "a tight knot of violet forks on the struck tile"),
        ("frost_hit", frost_hit, ICE, "a low, fast burst of pale-blue shards (in place of Tibia's ice block)"),
        ("arrow_hit", arrow_hit, STRIKE, "a short green-gold strike mark with two splinters")]

if __name__ == "__main__":
    for name, fn, pal, what in MISSILES:
        write(name, [f"# {name} (a missile, one tile): {what}.", "# missile e ne"], pal, [fn(0), fn(45)])
    for name, fn, pal, what in HITS:
        write(name, [f"# {name} (one tile): {what}."], pal, fn())
