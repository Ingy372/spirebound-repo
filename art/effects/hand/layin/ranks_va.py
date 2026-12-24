"""Laying-in for the Vanguard and Arcanist rank looks (PL7, effects 424 to 435): what a signature spell gains at rank 2
(one tile) and at rank 3 (two tiles: the rank 2 piece grown, with one more element). Writes .local/review/fx_hand/base/;
the drawings in art/effects/hand/ go on by hand from there.

  heavy_fall / heavy_fall3     Heavy Strike: a steel wedge of light falls on the struck tile; rank 3 a longer fall, and a
                               the ground breaks in shards thrown flat to both sides
  whirl_ring / whirl_ring3     Whirlwind: a turning ring of three blade arcs; rank 3 the wind climbs off it as a column
  split_teeth / split_teeth3   Earthsplitter: stone teeth jut from the ground; rank 3 a tall tooth and a glowing seam
  ember_burst / ember_burst3   Ember Strike: a hard burst of ember petals; rank 3 a tongue of flame climbs out of it
  fire_lick / fire_lick3       Fireburst Wave: licks of flame run across the tile; rank 3 a white-hot crest above
  arc_node / arc_node3         Arc Beam: a violet node throwing forks; rank 3 a tall fork from above strikes the node
"""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from lay import Lay, write

STEEL = {"o": "3a4462", "s": "8a98b8", "l": "c8d4ea", "w": "ffffff", "r": "c8281e", "h": "f07850", "d": "5c1016"}
STONE = {"o": "241812", "b": "5a4230", "n": "8a6a48", "g": "7c7a78", "t": "b6b0a4", "h": "e0dcd0", "e": "e85e18", "y": "ffd040"}
FIRE = {"o": "701408", "r": "d2300c", "a": "f67a16", "y": "ffc62a", "w": "fff2b4"}
VIOLET = {"d": "34146e", "v": "8a4ee0", "l": "cdb4ff", "w": "ffffff"}


def P(n):
    """The struck tile's centre in a frame n wide (a two-tile frame stands on its bottom-right tile)."""
    o = n - 32
    return o + 15.5, o + 15.5, o


def ring(c, cx, cy, rx, ry, ch, a0=0, a1=360, th=1.0):
    """An arc of an ellipse, th thick, between two angles (degrees, counter-clockwise from east)."""
    pts_out, pts_in = [], []
    steps = max(8, int(abs(a1 - a0) / 6))
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        pts_out.append((cx + (rx + th / 2) * math.cos(a), cy - (ry + th / 2) * math.sin(a)))
        pts_in.append((cx + (rx - th / 2) * math.cos(a), cy - (ry - th / 2) * math.sin(a)))
    return c.poly(pts_out + pts_in[::-1], ch)


def blade_arc(c, cx, cy, r, a0, sweep, w, fill="l", edge="o", hot="w"):
    """A blade's arc: thick at the head (a0), a point at the tail."""
    out, inn = [], []
    steps = 10
    for i in range(steps + 1):
        t = i / steps
        a = math.radians(a0 - sweep * t)
        ww = w * (1 - t) ** 0.8
        out.append((cx + (r + ww / 2) * math.cos(a), cy - (r + ww / 2) * math.sin(a)))
        inn.append((cx + (r - ww / 2) * math.cos(a), cy - (r - ww / 2) * math.sin(a)))
    m = c.poly(out + inn[::-1], fill)
    c.edge(m, edge)
    a = math.radians(a0 - sweep * 0.12)
    c.line((cx + r * math.cos(a), cy - r * math.sin(a)),
           (cx + r * math.cos(math.radians(a0 - sweep * 0.45)), cy - r * math.sin(math.radians(a0 - sweep * 0.45))), hot)
    return m


def dots(c, cx, cy, n, r, ch, turn=0, ry=None):
    for k in range(0, n, 2):                                 # fewer and square: two pixels a side, never a lone speck
        a = math.radians(360 * k / n + turn)
        x, y = round(cx + r * math.cos(a)), round(cy - (ry or r) * math.sin(a))
        for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
            c.dot(x + dx, y + dy, ch)


def wedge(c, tip, tail, w, fill="l", edge="o", core="w", red=None):
    """A wedge of light: a point at `tip`, w wide at `tail`."""
    ux, uy = tail[0] - tip[0], tail[1] - tip[1]
    L = math.hypot(ux, uy) or 1
    px, py = -uy / L * w / 2, ux / L * w / 2
    m = c.poly([tip, (tail[0] + px, tail[1] + py), (tail[0] - px, tail[1] - py)], fill)
    c.edge(m, edge)
    c.line((tip[0] + ux * 0.15, tip[1] + uy * 0.15), (tip[0] + ux * 0.8, tip[1] + uy * 0.8), core)
    if red:
        c.line((tail[0] - px * 0.8, tail[1] - py * 0.8), (tip[0] + ux * 0.3 - px * 0.2, tip[1] + uy * 0.3 - py * 0.2), red)
    return m


def tooth(c, bx, by, h, w, lean=0.0, lit="t", top="h", dark="g", edge="o"):
    """A stone tooth standing on (bx, by): lit on the left face, dark on the right, a light top facet."""
    tip = (bx + lean, by - h)
    c.poly([(bx - w / 2, by), tip, (bx + w * 0.1, by)], lit)
    c.poly([(bx + w * 0.1, by), tip, (bx + w / 2, by)], dark)
    m = c.mask([(bx - w / 2, by), tip, (bx + w / 2, by)])
    c.edge(m, edge)
    if h >= 7:
        c.line((tip[0] - 0.5, tip[1] + 2), (bx - w * 0.22, by - h * 0.45), top)
    return m


def flame(c, cx, by, h, w, lean=0.0, pal="orayw", levels=5):
    """A tongue of flame standing on (cx, by): nested teardrops, dark outside, white-hot at the foot."""
    for k in range(levels):
        f = 1 - k / (levels + 0.6)
        hh, ww = h * f, w * f
        tip = (cx + lean * f, by - hh)
        c.poly([(cx - ww / 2, by - hh * 0.18), (cx - ww * 0.32, by - hh * 0.55), tip,
                (cx + ww * 0.3, by - hh * 0.5), (cx + ww / 2, by - hh * 0.15), (cx + ww * 0.25, by), (cx - ww * 0.25, by)], pal[k])


def petal(c, cx, cy, a, r0, r1, w, fill, edge=None, core=None):
    a = math.radians(a)
    u = (math.cos(a), -math.sin(a))
    p = (-u[1], u[0])
    mid = (r0 + r1) / 2
    m = c.poly([(cx + u[0] * r0, cy + u[1] * r0), (cx + u[0] * mid + p[0] * w / 2, cy + u[1] * mid + p[1] * w / 2),
                (cx + u[0] * r1, cy + u[1] * r1), (cx + u[0] * mid - p[0] * w / 2, cy + u[1] * mid - p[1] * w / 2)], fill)
    if edge:
        c.edge(m, edge)
    if core:
        c.line((cx + u[0] * (r0 + 1), cy + u[1] * (r0 + 1)), (cx + u[0] * (mid + 1), cy + u[1] * (mid + 1)), core)
    return m


def fork(c, pts, dark="d", mid="v", core="w", width=3):
    c.path(pts, dark, width=width + 2)
    c.path(pts, mid, width=width)
    c.path(pts, core, width=1)


# ---------------------------------------------------------------- Heavy Strike
def heavy(n, big):
    cx, cy, o = P(n)
    gy = cy + 9                                              # the ground under the struck monster
    top = (cx - 22, cy - 42) if big else (cx - 11, cy - 15)   # where the wedge comes from
    F = []
    for i in range(6):
        c = Lay(n)
        if big and 2 <= i <= 4:                              # rank 3: the ground breaks: shards thrown flat to both sides
            reach = [0, 0, 12, 17, 20][i]
            for a, k in ((4, 1.0), (176, 1.0), (-12, 0.8), (192, 0.8), (22, 0.7), (158, 0.7)):
                petal(c, cx, gy - 1, a, reach * k * 0.45, reach * k, 5 if i < 4 else 3.4, "h" if i < 4 else "s", "d" if i < 4 else "o", "r" if i < 4 else None)
        if i == 0:
            t = (top[0] + (cx - top[0]) * 0.45, top[1] + (gy - top[1]) * 0.45)
            wedge(c, t, top, 8 if big else 6, red="r")
        elif i == 1:
            wedge(c, (cx, gy - 2), top, 13 if big else 9, red="r")
            for a in (0, 60, 120, 180):
                petal(c, cx, gy - 2, a, 0, 5, 3, "w", "s")
        elif i == 2:
            half = (top[0] + (cx - top[0]) * 0.5, top[1] + (gy - top[1]) * 0.5)
            wedge(c, (cx, gy - 2), half, 10 if big else 7, red="r")
            for a, r1 in ((8, 13), (40, 11), (75, 14), (110, 12), (145, 11), (172, 13)):
                petal(c, cx, gy - 3, a, 1, r1, 5, "l", "o", "w")
            for a in (24, 58, 92, 128, 160):
                petal(c, cx, gy - 3, a, 7, 14, 3, "h", "d", "r")
        elif i == 3:
            q = (top[0] + (cx - top[0]) * 0.78, top[1] + (gy - top[1]) * 0.78)
            wedge(c, (cx, gy - 3), q, 4, fill="s", core="l")
            for a, r0 in ((10, 8), (45, 9), (80, 10), (115, 9), (150, 8), (176, 9)):
                petal(c, cx, gy - 3, a, r0, r0 + 6, 4, "l", "o", "w")
            for a in (28, 62, 98, 132, 164):
                petal(c, cx, gy - 3, a, 11, 15, 2.4, "h", "d")
        elif i == 4:
            for a, r0 in ((10, 11), (50, 12), (90, 13), (130, 12), (170, 11)):
                petal(c, cx, gy - 3, a, r0, r0 + 4, 2.6, "s", "o")
            dots(c, cx, gy - 3, 7, 9, "h", 12, ry=10)
            dots(c, cx, gy - 5, 5, 6, "l", 40)
        else:
            dots(c, cx, gy - 4, 6, 13, "s", 25, ry=12)
            dots(c, cx, gy - 4, 4, 9, "r", 70, ry=10)
        F.append(c)
    return F


# ---------------------------------------------------------------- Whirlwind
def tail(c, cx, cy, rx, ry, a0, sweep, ch="w"):
    pts = [(cx + rx * math.cos(math.radians(a0 + sweep * t / 6)), cy - ry * math.sin(math.radians(a0 + sweep * t / 6))) for t in range(7)]
    c.path(pts, ch, width=1)


def whirl(n, big):
    cx, cy, o = P(n)
    F = []
    for i in range(6):
        c = Lay(n)
        turn = i * 55
        grow = [0.5, 0.85, 1, 1, 1, 1][i]
        if big:                                              # rank 3: the wind climbs off the ring as a column
            for lv, (up, rr) in enumerate(((15, 11), (24, 8.5), (32, 6), (39, 3.5))):
                if i < (lv + 1) // 2 + 1 or i > 4:           # the funnel builds upward, a band at a time
                    continue
                x = cx - 1 + [1.5, -1.5, 1, -1][(lv + i) % 4]  # it sways
                a0 = -turn * 0.9 + lv * 75
                span = 150 if i < 4 else 80
                for k in range(2):                           # two bands to a level, seen from above the side
                    ring(c, x, cy - up, rr, rr * 0.36, "o", a0 + k * 180, a0 + k * 180 + span, th=4.4)
                    ring(c, x, cy - up, rr, rr * 0.36, "s", a0 + k * 180 + 4, a0 + k * 180 + span - 4, th=2.4)
                    ring(c, x, cy - up - 0.6, rr, rr * 0.36, "l", a0 + k * 180 + 14, a0 + k * 180 + span * 0.55, th=1)
                    aa = math.radians(a0 + k * 180 + 10)
                    c.dot(round(x + rr * math.cos(aa)), round(cy - up - rr * 0.36 * math.sin(aa)), "w")
            if i == 5:
                dots(c, cx - 1, cy - 24, 7, 9, "s", 15, ry=13)
                dots(c, cx - 1, cy - 22, 4, 5, "l", 60, ry=10)
        r = 12 * grow
        if i < 4:
            for k in range(3):
                blade_arc(c, cx, cy, r, turn + k * 120, 88, 6.5 if i else 5)
            dots(c, cx, cy, 3, r + 3.4, "r", turn + 100)
        elif i == 4:
            for k in range(3):
                blade_arc(c, cx, cy, r + 1.5, turn + k * 120, 46, 4, fill="s", hot="l")
            dots(c, cx, cy, 6, r + 3, "h", turn + 20)
        else:
            dots(c, cx, cy, 6, 14, "s", turn)
            dots(c, cx, cy, 3, 9, "r", turn + 40)
        F.append(c)
    return F


# ---------------------------------------------------------------- Earthsplitter
def split(n, big):
    cx, cy, o = P(n)
    gy = cy + 13
    teeth = [(-10, 13, 7, -2), (-3, 19, 9, 0.5), (5, 15, 8, 1.5), (11, 10, 6, 2.5)]     # dx, height, width, lean
    rise = [0.3, 0.75, 1, 1, 0.7, 0.16]
    F = []
    for i in range(6):
        c = Lay(n)
        if big and 1 <= i <= 4:                              # rank 3: the seam under the teeth glows
            w = [0, 9, 14, 15, 12][i]
            c.path([(cx - w, gy - 1), (cx - w * 0.4, gy), (cx + w * 0.2, gy - 2), (cx + w, gy - 1)], "o", width=5)
            c.path([(cx - w + 1, gy - 1), (cx - w * 0.4, gy), (cx + w * 0.2, gy - 2), (cx + w - 1, gy - 1)], "e", width=3)
            if i in (2, 3):
                c.path([(cx - w * 0.6, gy - 1), (cx - w * 0.4, gy), (cx + w * 0.2, gy - 2), (cx + w * 0.6, gy - 1)], "y", width=1)
        if big:                                              # rank 3: one tall tooth behind the row
            h = 34 * rise[i]
            if i < 5:
                tooth(c, cx - 1, gy - 3, h, 11, lean=-3)
                if i in (2, 3):
                    c.line((cx - 3, gy - 6), (cx - 3.5, gy - h * 0.55), "e")
        for dx, h, w, lean in teeth:
            hh = h * rise[i]
            if hh >= 2.5:
                tooth(c, cx + dx, gy, hh, w, lean)
        if i in (1, 2):                                      # chips thrown up as the teeth break out
            for dx, dy in ((-14, -12), (-8, -21), (2, -24), (10, -19), (15, -9)):
                k = 1 if i == 1 else 1.5
                c.dot(round(cx + dx * k * 0.8), round(gy + dy * k * 0.8), "t")
                c.dot(round(cx + dx * k * 0.8) + 1, round(gy + dy * k * 0.8), "b")
        if i >= 4:                                           # dust and rubble as they sink
            dots(c, cx, gy - 2, 7, 13, "n", 10 + i * 20, ry=4)
            dots(c, cx, gy - 5, 5, 9, "t", 50, ry=5)
        F.append(c)
    return F


# ---------------------------------------------------------------- Ember Strike
def ember(n, big):
    cx, cy, o = P(n)
    F = []
    for i in range(6):
        c = Lay(n)
        if big and i >= 1:                                   # rank 3: a tongue of flame climbs out of the burst
            h = [0, 16, 30, 40, 34, 18][i]
            w = [0, 12, 15, 14, 10, 6][i]
            by = cy + 10 - (0 if i < 4 else (i - 3) * 9)
            flame(c, cx, by, h, w, lean=[0, -1, 2, -3, 3, -2][i], levels=5 if i < 5 else 3)
        if i == 0:
            for a in range(30, 390, 60):
                petal(c, cx, cy, a, 0, 5, 5, "y", "r")
            ring(c, cx, cy, 1, 1, "w", th=2.4)
        elif i == 1:
            for k in range(8):
                petal(c, cx, cy, k * 45, 1, 9 if k % 2 == 0 else 6, 5, "a", "r")
            ring(c, cx, cy, 1.6, 1.6, "y", th=3.4)
            ring(c, cx, cy, 0.8, 0.8, "w", th=1.8)
        elif i == 2:
            for k in range(8):
                petal(c, cx, cy, k * 45 + 10, 3, 14 if k % 2 == 0 else 10, 6, "a", "o", "y")
            for k in range(4):
                petal(c, cx, cy, k * 90 + 10, 0, 5, 4, "w")
        elif i == 3:
            for k in range(8):
                petal(c, cx, cy, k * 45 + 20, 8, 15, 4, "r", "o", "a")
            dots(c, cx, cy, 8, 6, "y", 0)
        elif i == 4:
            for k in range(8):
                petal(c, cx, cy, k * 45 + 28, 12, 15.4, 2.4, "r", None, None)
            dots(c, cx, cy, 6, 9, "a", 15)
        else:
            dots(c, cx, cy, 8, 14, "r", 5)
            dots(c, cx, cy, 4, 10, "a", 50)
        F.append(c)
    return F


# ---------------------------------------------------------------- Fireburst Wave
def lick(n, big):
    cx, cy, o = P(n)
    gy = cy + 13
    F = []
    spots = [(-10, 20, 9), (-3, 27, 11), (5, 22, 10), (11, 17, 8)]  # taller by half a tile (2026-12-24: small and low in the game)                      # dx, height, width
    for i in range(6):
        c = Lay(n)
        grow = [0.4, 0.8, 1, 0.9, 0.6, 0.14][i]
        if big and 1 <= i <= 4:                              # rank 3: a white-hot crest rolls over the licks
            h = [0, 20, 30, 34, 24][i]
            x = cx + [0, -6, -1, 4, 8][i]
            flame(c, x - 5, gy - 5, h * 0.62, 11, lean=[0, -3, -4, -2, 1][i], levels=4)      # the crest's back curl
            flame(c, x + 6, gy - 5, h * 0.5, 9, lean=[0, 3, 5, 6, 6][i], levels=4)
            flame(c, x, gy - 6, h, 15 if i < 4 else 10, lean=[0, 3, 5, 7, 8][i])
            for dx, dy in ((-7, -0.55), (5, -0.75), (9, -0.45)):                              # sparks torn off the tip
                c.dot(round(x + dx + i), round(gy - 6 + h * dy - 4), "y")
        for k, (dx, h, w) in enumerate(spots):
            ph = grow * (1 if (k + i) % 2 == 0 else 0.75)
            if h * ph >= 3:
                flame(c, cx + dx + (i - 2), gy, h * ph, w, lean=(1.5 if (k + i) % 2 else -1.5), levels=4)
        if i >= 3:
            dots(c, cx, gy - 12, 5, 11, "y", i * 33, ry=5)
        if i == 5:
            dots(c, cx, gy - 4, 6, 12, "r", 20, ry=4)
        F.append(c)
    return F


# ---------------------------------------------------------------- Arc Beam
def node(n, big):
    cx, cy, o = P(n)
    F = []
    arms = [[(0, 0), (5, -3), (7, -9), (13, -11)], [(0, 0), (-4, -5), (-10, -4), (-13, -10)],
            [(0, 0), (-5, 4), (-7, 10), (-13, 12)], [(0, 0), (4, 5), (10, 5), (12, 12)]]
    for i in range(6):
        c = Lay(n)
        if big and i <= 4:                                   # rank 3: a tall fork from above strikes the node
            zig = [(-9, -46), (-3, -36), (-10, -27), (-2, -18), (-6, -9), (0, 0)]
            if i == 0:
                fork(c, [(cx + x, cy + y) for x, y in zig[:3]], width=2)
            elif i in (1, 2):
                fork(c, [(cx + x, cy + y) for x, y in zig], width=3 if i == 1 else 2)
                fork(c, [(cx - 10, cy - 27), (cx - 17, cy - 22), (cx - 19, cy - 14)], width=2)
            elif i == 3:
                c.path([(cx + x, cy + y) for x, y in zig], "d", width=3)
                c.path([(cx + x, cy + y) for x, y in zig], "v", width=1)
            else:
                dots(c, cx - 5, cy - 24, 6, 5, "l", 20, ry=16)
        reach = [0.35, 0.7, 1, 1, 0.6, 0][i]
        for k, arm in enumerate(arms):
            if reach:
                jig = (1.5 if (i + k) % 2 else -1.5)
                pts = [(cx + x * reach + (jig if 0 < j < 3 else 0), cy + y * reach - (jig if j == 2 else 0)) for j, (x, y) in enumerate(arm[:2 + (reach > 0.5) + (reach > 0.9)])]
                if i < 4:
                    fork(c, pts, width=2)
                else:
                    c.path(pts, "d", width=3)
                    c.path(pts, "v", width=1)
        r = [3, 5, 6, 4, 2, 0][i]
        if r:
            ring(c, cx, cy, r / 2, r / 2, "d", th=r + 2.4)
            ring(c, cx, cy, r / 2, r / 2, "l" if i < 4 else "v", th=r)
            if r >= 4:
                ring(c, cx, cy, r / 4, r / 4, "w", th=r / 2 + 1)
        if i >= 2:
            dots(c, cx, cy, 6, [0, 0, 9, 12, 14, 15][i], "l" if i < 5 else "v", i * 25)
        if i == 5:
            dots(c, cx, cy, 4, 9, "l", 10)
        F.append(c)
    return F


SETS = [
    ("heavy_fall", 424, heavy, STEEL, "Heavy Strike rank 2: a steel wedge of light falls on the struck tile and bursts."),
    ("whirl_ring", 426, whirl, STEEL, "Whirlwind rank 2: a turning ring of three blade arcs round the tile."),
    ("split_teeth", 428, split, STONE, "Earthsplitter rank 2: stone teeth jut from the ground and sink again."),
    ("ember_burst", 430, ember, FIRE, "Ember Strike rank 2: a hard burst of ember petals."),
    ("fire_lick", 432, lick, FIRE, "Fireburst Wave rank 2: licks of flame run across the tile."),
    ("arc_node", 434, node, VIOLET, "Arc Beam rank 2: a violet node throwing four forks."),
]
RANK3 = {"heavy_fall": "a longer fall from further off, and a the ground breaks in shards thrown flat to both sides",
         "whirl_ring": "the wind climbs off the ring as a column of two smaller rings turning the other way",
         "split_teeth": "one tall tooth stands behind the row and the seam under them glows",
         "ember_burst": "a tongue of flame climbs out of the burst",
         "fire_lick": "a white-hot crest rolls over the licks",
         "arc_node": "a tall fork from above strikes the node"}

if __name__ == "__main__":
    for name, eid, fn, pal, what in SETS:
        write(name, [f"# {name} (effect {eid}, 6 frames, one tile). {what}"], pal, fn(32, False))
        write(name + "3", [f"# {name}3 (effect {eid + 1}, 6 frames, two tiles). {what.split(':')[0].replace('rank 2', 'rank 3')}: "
                           f"the rank 2 piece, and {RANK3[name]}."], pal, fn(64, True))
