"""PL19 sketch first: three roughs per weapon family (wand, rod, bow, crossbow, spear) for the weapon strikes of
docs/design/spell-looks-art-brief-2026-12-24.md. Each rough is the thing in flight (east and north-east) and the
moment it lands. Roughs only: Jay picks one direction per family and only that is finished into nine directions and
a full hit. Writes .local/review/fx_hand/pl19_roughs.png (4x on our grass green).

  python art/sketches/pl19_weapon_strikes.py
"""
import math
import sys
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "art" / "effects" / "hand"))
sys.path.insert(0, str(ROOT / "art" / "effects" / "hand" / "layin"))
from lay import Lay                                           # noqa: E402
from ranks_va import petal, dots                              # noqa: E402
from redo_dec23 import chunk, lump                            # noqa: E402

PAL = {"o": "2a1a08", "b": "7a4e22", "s": "b8864a", "h": "d8dce4", "i": "8a94a8", "k": "3a4252", "w": "ffffff",
       "r": "e03a0c", "a": "ff9a1e", "y": "ffe45a", "R": "5a0c04",
       "d": "14441a", "n": "4cae30", "e": "b0ee5c", "t": "2a8a8a", "c": "8ee0e0",
       "p": "c8a06a", "u": "e8dcc0", "x": "b02a1e", "v": "9ad0ff", "m": "5a88c8"}
CX, CY = 15.5, 15.5


def fr(deg):
    c = Lay(32)
    a = math.radians(deg)
    k = 1.0 if deg == 0 else 1.1

    def at(u, v):
        return (CX + u * k * math.cos(a) + v * math.sin(a), CY - u * k * math.sin(a) + v * math.cos(a))
    return c, at


def shaft(c, at, u0, u1, dark="o", wood="b", lit="s"):
    c.line(at(u0, 0), at(u1, 0), dark, width=4)
    c.line(at(u0 + 1, 0), at(u1, 0), wood, width=2)
    c.line(at(u0 + 3, -0.5), at(u1 - 1, -0.5), lit)


def fletch(c, at, u, fill="n", lit="e", edge="d", size=1.0):
    for s in (-1, 1):
        m = c.poly([at(u, s * 4 * size), at(u + 3.5, s * 4 * size), at(u + 7, s * 0.8), at(u + 2.5, s * 0.8)], fill)
        c.poly([at(u + 1.5, s * 3 * size), at(u + 3.2, s * 3 * size), at(u + 5.5, s * 1.2), at(u + 3.5, s * 1.2)], lit)
        c.edge(m, edge)


def head(c, at, u, fill="h", edge="o", w=3.4, L=6.5):
    m = c.poly([at(u, -w), at(u + L, 0), at(u, w), at(u + 2, 0)], fill)
    c.edge(m, edge)


# ---------------------------------------------------------------- wands
def wand_a(deg):                                             # hearth sparks: three sparks tumbling round a pale core
    c, at = fr(deg)
    for u, v in ((-7, -4), (-9, 3), (2, 5)):
        x, y = at(u, v); lump(c, x, y, 2.8, "ay", "R", lob=0.1)
    x, y = at(4, -1); lump(c, x, y, 4.6, "ayw", "R", lob=0.1)
    return c


def wand_b(deg):                                             # a comet: one round ember and a tapering tail of fire
    c, at = fr(deg)
    m = c.poly([at(-13, 0), at(2, -4), at(6, 0), at(2, 4)], "r")
    c.poly([at(-7, 0), at(2, -2.4), at(5, 0), at(2, 2.4)], "a")
    c.edge(m, "R")
    x, y = at(6, 0); lump(c, x, y, 5, "ayw", "R", lob=0.06)
    return c


def wand_c(deg):                                             # a cut ember-stone: a glowing diamond with two chips circling it
    c, at = fr(deg)
    m = c.poly([at(-6, 0), at(1, -5), at(10, 0), at(1, 5)], "a")
    c.poly([at(-3, 0), at(1, -3), at(8, 0)], "y")
    c.poly([at(0, -1.2), at(5, -0.6), at(1, -2.6)], "w")
    c.edge(m, "R")
    for u, v in ((-10, -4), (-11, 4)):
        x, y = at(u, v); chunk(c, x - 1, y - 1, "y", "r", s=3)
    return c


def pop(kind):
    c = Lay(32)
    y0 = CY + 7
    if kind == "a":                                          # hearth pop: a small pop of orange with gold flecks
        for a in (20, 65, 115, 160):
            petal(c, CX, y0, a, 1, 11, 6, "a", "R", "y")
        lump(c, CX, y0 - 1, 5, "ayw", "R", lob=0.08)
        for dx, dy in ((-10, -11), (0, -15), (10, -11)):
            chunk(c, CX + dx, y0 + dy, "y", "r")
    elif kind == "b":                                        # a burst that throws the comet's fire out flat along the ground
        for a, r in ((8, 14), (172, 14), (40, 9), (140, 9), (90, 8)):
            petal(c, CX, y0, a, 1, r, 6.5, "r", "R", "a")
        lump(c, CX, y0 - 1, 5.5, "ayw", "R", lob=0.08)
    else:                                                    # the stone breaks: a four-point glint and four shards
        for a, r in ((90, 13), (0, 11), (180, 11), (270, 6)):
            petal(c, CX, y0 - 4, a, 1, r, 5, "y", "R", "w")
        for a in (45, 135):
            m = petal(c, CX, y0 - 4, a, 9, 14, 4.5, "a", "R")
        lump(c, CX, y0 - 4, 4, "yw", "a", lob=0.05)
    return c


# ---------------------------------------------------------------- rods
def rod_a(deg):                                              # reed dart: a pale green shaft, a brown root tail
    c, at = fr(deg)
    c.path([at(-13, 3), at(-10, -1), at(-6, 0)], "o", width=4); c.path([at(-13, 3), at(-10, -1), at(-6, 0)], "b", width=2)
    c.path([at(-11, -4), at(-8, -1)], "o", width=4); c.path([at(-11, -4), at(-8, -1)], "b", width=2)
    m = c.poly([at(-7, -2.4), at(4, -2.4), at(12, 0), at(4, 2.4), at(-7, 2.4)], "n")
    c.poly([at(-5, -1.4), at(4, -1.4), at(9, -0.2), at(-5, 0)], "e")
    c.poly([at(6, -1), at(11, 0), at(6, 1)], "u")
    c.edge(m, "d")
    return c


def rod_b(deg):                                              # a winged seed: a brown seed with two leaf wings, spinning
    c, at = fr(deg)
    for s in (-1, 1):
        m = c.poly([at(-11, s * 6.5), at(-3, s * 7), at(2, s * 1.5), at(-5, s * 1)], "n")
        c.poly([at(-8, s * 5), at(-3.5, s * 5.4), at(0, s * 2), at(-4, s * 2)], "e")
        c.edge(m, "d")
    x, y = at(5, 0); lump(c, x, y, 4.6, "bsp", "o", lob=0.06)
    return c


def rod_c(deg):                                              # a bead of spring water, smaller beads strung behind it
    c, at = fr(deg)
    for u, s in ((-12, 2), (-7, 3)):
        x, y = at(u, 0); chunk(c, x - s / 2, y - s / 2, "c", "t", s=s)
    m = c.poly([at(-3, 0), at(3, -4.6), at(9, -3), at(11, 0), at(9, 3), at(3, 4.6)], "t")
    c.poly([at(0, 0), at(3, -3), at(8, -2), at(9.5, 0), at(8, 2), at(3, 3)], "c")
    c.poly([at(4, -2.4), at(8, -1.6), at(5, -0.6)], "w")
    c.edge(m, "d")
    return c


def splash(kind):
    c = Lay(32)
    y0 = CY + 9
    if kind == "a":                                          # reed splash: green drops and brown threads thrown up
        for a, r in ((30, 12), (75, 15), (110, 14), (150, 12)):
            petal(c, CX, y0, a, 2, r, 5.5, "n", "d", "e")
        for dx in (-8, 7):
            c.path([(CX + dx, y0), (CX + dx * 1.3, y0 - 8), (CX + dx * 1.0, y0 - 13)], "o", width=4)
            c.path([(CX + dx, y0), (CX + dx * 1.3, y0 - 8), (CX + dx * 1.0, y0 - 13)], "b", width=2)
        for dx, dy in ((-3, -18), (11, -14)):
            chunk(c, CX + dx, y0 + dy, "e", "d", s=3)
    elif kind == "b":                                        # the seed splits and throws four leaves
        for a, r in ((25, 13), (70, 12), (115, 13), (160, 12)):
            x, y = CX + r * math.cos(math.radians(a)), y0 - 3 - r * math.sin(math.radians(a))
            petal(c, x, y, a + 60, -4.5, 4.5, 5.5, "n", "d", "e")
        lump(c, CX, y0 - 2, 3.6, "bs", "o", lob=0.08)
    else:                                                    # a crown of water standing up off the tile
        for dx, h in ((-10, 9), (-5, 14), (0, 11), (5, 15), (10, 9)):
            petal(c, CX + dx, y0, 90 - dx * 2.2, 0, h, 5.5, "t", "d", "c")
        for dx, dy in ((-7, -19), (8, -20)):
            chunk(c, CX + dx, y0 + dy, "c", "t", s=3)
    return c


# ---------------------------------------------------------------- bows
def bow_a(deg):                                              # the plain trail arrow; each bow changes fletching and head colour
    c, at = fr(deg)
    fletch(c, at, -12)
    shaft(c, at, -10, 8)
    head(c, at, 6)
    return c


def bow_b(deg):                                              # the arrow drawn short, with a long streak of the bow's colour behind it
    c, at = fr(deg)
    for u0, u1 in ((-14, -11.5), (-9.5, -5)):
        c.line(at(u0, 0), at(u1, 0), "d", width=4); c.line(at(u0, 0), at(u1, 0), "e", width=2)
    fletch(c, at, -5, size=0.9)
    shaft(c, at, -3, 9)
    head(c, at, 7, L=6)
    return c


def bow_c(deg):                                              # a broad hunting head and big feathers: a heavier, showier arrow
    c, at = fr(deg)
    fletch(c, at, -13, size=1.4)
    shaft(c, at, -10, 6)
    m = c.poly([at(3, -5.2), at(13, 0), at(3, 5.2), at(6, 0)], "h")
    c.poly([at(5, -2.6), at(11, -0.4), at(6.5, -0.4)], "w")
    c.edge(m, "o")
    return c


def bowhit(kind):
    c = Lay(32)
    y0 = CY + 5
    if kind == "a":                                          # the arrow hit: a green-gold strike mark and two splinters
        petal(c, CX, y0, 35, -13, 13, 9, "n", "d", "y")
        petal(c, CX, y0, 125, -8, 8, 7, "n", "d", "e")
        lump(c, CX, y0, 4.6, "yw", "a", lob=0.05)
        for dx, dy, a in ((-10, -9, 120), (10, -7, 40)):
            petal(c, CX + dx, y0 + dy, a, -4, 4, 4, "b", "o")
    elif kind == "b":                                        # the streak carries on through: a long slash, a feather knocked loose
        petal(c, CX, y0, 20, -15, 15, 7, "e", "d", "w")
        lump(c, CX, y0, 4, "yw", "a", lob=0.05)
        m = petal(c, CX - 8, y0 - 11, 70, -5, 5, 5, "n", "d", "e")
    else:                                                    # the arrow stands in the ground quivering, dust kicked up
        c.path([(CX + 1, y0 + 6), (CX + 9, y0 - 12)], "o", width=4); c.path([(CX + 1, y0 + 6), (CX + 9, y0 - 12)], "b", width=2)
        petal(c, CX + 9, y0 - 12, 70, -1, 6, 8, "n", "d", "e")
        for dx, r in ((-8, 4), (-2, 5), (6, 4)):
            lump(c, CX + dx, y0 + 7, r, "pu", "b", lob=0.12, squash=0.75)
    return c


# ---------------------------------------------------------------- crossbows
def xbow_a(deg):                                             # the trail bolt: short and thick, dark wood, a green band
    c, at = fr(deg)
    for s in (-1, 1):
        m = c.poly([at(-8, s * 4), at(-5, s * 4), at(-2, s * 1.5), at(-7, s * 1.5)], "s"); c.edge(m, "o")
    c.line(at(-7, 0), at(5, 0), "o", width=6)
    c.line(at(-6, 0), at(5, 0), "b", width=4)
    c.line(at(-4, -1), at(4, -1), "s")
    c.line(at(-1, 0), at(1, 0), "n", width=4)
    head(c, at, 4, w=4, L=5.5)
    return c


def xbow_b(deg):                                             # a square iron-headed bolt with a short pale streak of wind
    c, at = fr(deg)
    for v in (-3, 3):
        c.line(at(-14, v), at(-8, v), "m", width=3); c.line(at(-13, v), at(-9, v), "v", width=2)
    c.line(at(-7, 0), at(4, 0), "o", width=6)
    c.line(at(-6, 0), at(4, 0), "b", width=4)
    m = c.poly([at(3, -4), at(9, -4), at(11, 0), at(9, 4), at(3, 4)], "i")
    c.poly([at(4.5, -2.6), at(8.5, -2.6), at(9.5, -0.4), at(4.5, -0.4)], "h")
    c.edge(m, "k")
    return c


def xbow_c(deg):                                             # a quarrel with wide flared vanes and a long needle head
    c, at = fr(deg)
    for s in (-1, 1):
        m = c.poly([at(-11, s * 6), at(-7, s * 6), at(-1, s * 1.5), at(-9, s * 1.5)], "x")
        c.poly([at(-9.5, s * 4.6), at(-7.6, s * 4.6), at(-4, s * 2.2), at(-8, s * 2.2)], "a")
        c.edge(m, "R")
    c.line(at(-8, 0), at(3, 0), "o", width=5)
    c.line(at(-7, 0), at(3, 0), "b", width=3)
    m = c.poly([at(2, -2.6), at(13, 0), at(2, 2.6)], "h"); c.poly([at(4, -1), at(11, 0), at(4, 0)], "w"); c.edge(m, "o")
    return c


def punch(kind):
    c = Lay(32)
    y0 = CY + 6
    if kind == "a":                                          # the bolt hit: a tight burst of grey-white chips
        for a, r in ((15, 11), (60, 9), (105, 11), (150, 9), (200, 8), (335, 8)):
            petal(c, CX, y0, a, 3, r, 5, "h", "k", "w")
        lump(c, CX, y0, 4, "hw", "k", lob=0.06)
    elif kind == "b":                                        # a hard square punch mark with wind thrown off both sides
        for a in (45, 135, 225, 315):
            petal(c, CX, y0, a, 2, 9, 6, "h", "k", "w")
        lump(c, CX, y0, 4.5, "hw", "k", lob=0.04)
        for s in (-1, 1):
            c.path([(CX + s * 10, y0 + 4), (CX + s * 14, y0 - 2), (CX + s * 12, y0 - 8)], "m", width=4)
            c.path([(CX + s * 10, y0 + 4), (CX + s * 14, y0 - 2), (CX + s * 12, y0 - 8)], "v", width=2)
    else:                                                    # the quarrel sticks: a red vane showing, stone chips and dust
        c.path([(CX, y0 + 4), (CX + 6, y0 - 8)], "o", width=5); c.path([(CX, y0 + 4), (CX + 6, y0 - 8)], "b", width=3)
        petal(c, CX + 6, y0 - 8, 65, -1, 5, 8, "x", "R", "a")
        for dx, dy in ((-10, -3), (-6, -10), (12, 1)):
            petal(c, CX + dx, y0 + dy, 40 + dx * 6, -3, 3, 4.5, "h", "k")
        lump(c, CX - 3, y0 + 6, 4.5, "pu", "b", lob=0.12, squash=0.7)
    return c


# ---------------------------------------------------------------- spears
def spear_a(deg):                                            # the trail spear: a long brown shaft, a green wrap, flying straight
    c, at = fr(deg)
    L = 15 if deg == 0 else 14.5
    shaft(c, at, -L, L - 8)
    c.line(at(-2, 0), at(2, 0), "d", width=4); c.line(at(-1.5, 0), at(1.5, 0), "n", width=2)
    m = c.poly([at(L - 10, -3.4), at(L - 6, -3.8), at(L, 0), at(L - 6, 3.8), at(L - 10, 3.4), at(L - 8, 0)], "h")
    c.poly([at(L - 8, -2), at(L - 5.5, -2.4), at(L - 2, -0.4), at(L - 7, -0.4)], "w")
    c.edge(m, "o")
    return c


def spear_b(deg):                                            # the same spear with a green pennant streaming from the neck
    c, at = fr(deg)
    L = 15 if deg == 0 else 14.5
    m = c.poly([at(L - 11, 1), at(L - 14, 7), at(L - 19, 5), at(L - 23, 8), at(L - 22, 3), at(L - 17, 1)], "n")
    c.poly([at(L - 13, 2.4), at(L - 15, 5), at(L - 19, 3.4), at(L - 17, 2.2)], "e")
    c.edge(m, "d")
    shaft(c, at, -L, L - 8)
    head(c, at, L - 9, w=3.6, L=9)
    return c


def spear_c(deg):                                            # a throwing javelin: a broad leaf blade, a weighted butt, speed lines
    c, at = fr(deg)
    L = 15 if deg == 0 else 14.5
    for v in (-4.5, 4.5):
        c.line(at(-L, v), at(-L + 6, v), "s", width=2)
    shaft(c, at, -L + 2, L - 10)
    x, y = at(-L + 2, 0); lump(c, x, y, 2.8, "ih", "k", lob=0.05)
    m = c.poly([at(L - 13, 0), at(L - 9, -5), at(L, 0), at(L - 9, 5)], "h")
    c.poly([at(L - 10, -0.5), at(L - 8.5, -3.4), at(L - 2, -0.5)], "w")
    c.line(at(L - 12, 0), at(L - 2, 0), "i")
    c.edge(m, "o")
    return c


def dust(kind):
    c = Lay(32)
    y0 = CY + 6
    if kind in "ab":                                         # spear dust: a kick of dust and the shaft standing in the ground
        c.path([(CX - 1, y0 + 6), (CX + 9, y0 - 19)], "o", width=4); c.path([(CX - 1, y0 + 6), (CX + 9, y0 - 19)], "b", width=2)
        c.line((CX + 3, y0 - 5), (CX + 5, y0 - 9), "n", width=3)
        if kind == "b":
            m = c.poly([(CX + 7, y0 - 15), (CX + 15, y0 - 13), (CX + 12, y0 - 8), (CX + 5, y0 - 10)], "n"); c.edge(m, "d")
        for dx, r in ((-9, 4.5), (-3, 6), (5, 5), (11, 4)):
            lump(c, CX + dx, y0 + 7, r, "pu", "b", lob=0.12, squash=0.75)
    else:                                                    # the javelin goes through: a white gash and clods thrown up
        petal(c, CX, y0, 30, -14, 14, 8, "h", "k", "w")
        for dx, dy in ((-9, -9), (-1, -13), (9, -10)):
            lump(c, CX + dx, y0 + dy, 3, "bs", "o", lob=0.12)
        for dx, r in ((-7, 4), (6, 4.5)):
            lump(c, CX + dx, y0 + 8, r, "pu", "b", lob=0.12, squash=0.75)
    return c


FAMILIES = [
    ("Wand", [("A  hearth sparks: three sparks tumbling round a pale core", wand_a, lambda: pop("a")),
              ("B  comet: one ember with a tail of fire", wand_b, lambda: pop("b")),
              ("C  ember-stone: a cut glowing stone, two chips circling", wand_c, lambda: pop("c"))]),
    ("Rod", [("A  reed dart: pale green shaft, brown root tail", rod_a, lambda: splash("a")),
             ("B  winged seed: a brown seed with two leaf wings", rod_b, lambda: splash("b")),
             ("C  spring bead: a bead of water, smaller beads behind", rod_c, lambda: splash("c"))]),
    ("Bow", [("A  trail arrow: plain, each bow its own fletching and head", bow_a, lambda: bowhit("a")),
             ("B  streak arrow: shorter arrow, a streak of the bow's colour", bow_b, lambda: bowhit("b")),
             ("C  hunting arrow: broad head, big feathers, stands where it lands", bow_c, lambda: bowhit("c"))]),
    ("Crossbow", [("A  trail bolt: short and thick, dark wood, green band", xbow_a, lambda: punch("a")),
                  ("B  iron bolt: square iron head, a streak of wind, a hard punch mark", xbow_b, lambda: punch("b")),
                  ("C  quarrel: flared red vanes, needle head, sticks in", xbow_c, lambda: punch("c"))]),
    ("Spear", [("A  trail spear: brown shaft, green wrap, stands in the ground", spear_a, lambda: dust("a")),
               ("B  pennant spear: the same with a green pennant streaming", spear_b, lambda: dust("b")),
               ("C  javelin: broad leaf blade, weighted butt, goes through", spear_c, lambda: dust("c"))]),
]


def picture(c, Z):
    rows = c.rows()
    im = Image.new("RGB", (32, 32), (96, 114, 86))
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                h = PAL[ch]
                im.putpixel((x, y), (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)))
    return im.resize((32 * Z, 32 * Z), Image.NEAREST), im


def main():
    Z, pad, lab = 4, 8, 16
    cellw = 3 * 32 * Z + 2 * 4 + 3 * 32 + 16
    W = 70 + 3 * (cellw + pad) + pad
    rowh = lab + 32 * Z + pad + 6
    sheet = Image.new("RGB", (W, 30 + len(FAMILIES) * rowh), (150, 150, 150))
    d = ImageDraw.Draw(sheet)
    d.text((8, 8), "PL19 weapon strikes: three roughs per weapon family. In each: flying east, flying north-east, landing; then the same at game size.", fill=(0, 0, 0))
    for r, (fam, opts) in enumerate(FAMILIES):
        y = 30 + r * rowh
        d.text((8, y + lab + 50), fam, fill=(0, 0, 0))
        for k, (label, fly, land) in enumerate(opts):
            x = 70 + k * (cellw + pad)
            d.text((x, y), label, fill=(0, 0, 0))
            for q, c in enumerate((fly(0), fly(45), land())):
                big, small = picture(c, Z)
                sheet.paste(big, (x + q * (32 * Z + 4), y + lab))
                sheet.paste(small, (x + 3 * (32 * Z + 4) + 8 + (q % 2) * 34 + (0 if q < 2 else 0), y + lab + (0 if q < 2 else 36)) if q < 2 else (x + 3 * (32 * Z + 4) + 8, y + lab + 36))
    out = ROOT / ".local" / "review" / "fx_hand" / "pl19_roughs.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)
    print(out, sheet.size)


if __name__ == "__main__":
    main()
