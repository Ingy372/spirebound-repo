"""Laying-in for the caster looks and the rest of the spell looks brief (docs/design/spell-looks-art-brief-2026-12-24.md,
order 3). Looks drawn round or over the caster are two-tile frames, centred on the figure (which stands up-left of its
tile); looks on the ground are one tile. The brief's "thin green ring" is drawn as a turning circle of fat leaves: Jay
sent rings and thin lines back on 2026-12-23 (art/STYLE_BOOK.md, spell_effects_by_hand). Writes .local/review/fx_hand/base/.
"""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from lay import Lay, write
from ranks_va import P, petal, dots
from redo_dec23 import chunk, lump, flame

FX, FY = 40.5, 36.0                                          # the middle of a figure in a two-tile frame

LEAF = {"o": "0c3a1a", "d": "1e8a3a", "g": "4ed05a", "l": "b4f59a", "w": "f6fff0"}
VIOLET = {"o": "2a0e5e", "d": "5a2aa8", "v": "9858f0", "l": "dcc8ff", "w": "ffffff"}
GOLD = {"o": "5a3a06", "a": "d88a10", "y": "ffd23a", "l": "fff0a0", "w": "ffffff"}
RED = {"o": "4a0808", "a": "b81a10", "y": "f2502a", "l": "ffb08a", "w": "ffffff"}
WIND = {"o": "56688a", "m": "a8b8d4", "l": "e2eaf6", "w": "ffffff"}
WINDG = {"o": "1e6a34", "m": "62c46a", "l": "c2f2b0", "w": "f6fff0"}
STEEL = {"o": "2a3448", "d": "66748e", "m": "a8b4c8", "l": "e4eaf4", "w": "ffffff"}
ROOT = {"o": "24140a", "d": "5a3a1c", "b": "8a5e2e", "l": "c49a5a", "g": "4c9a34"}
CINDER = {"o": "2a0604", "d": "7a1208", "r": "c8280c", "a": "ff8a1a", "y": "ffe45a", "w": "ffffff"}
IRON = {"o": "1e222c", "d": "566074", "m": "98a2b6", "l": "dfe5f0", "w": "ffffff"}
MOTE = {"o": "0c3a1a", "d": "1e8a3a", "g": "4ed05a", "l": "b4f59a", "w": "ffffff"}
DART = {"o": "5a3a06", "a": "d88a10", "y": "ffd23a", "l": "fff0a0", "w": "ffffff"}


def leaf_circle():
    """Fat leaves turning round the caster, opening outward and letting go."""
    F = []
    for i in range(8):
        c = Lay(64)
        r = [5, 9, 13, 16, 18, 20, 22, 24][i]
        n = 6
        for k in range(n):
            if i >= 6 and k % 2:
                continue
            a = 360 * k / n + i * 22
            x = FX + r * math.cos(math.radians(a)); y = FY + 4 - r * 0.62 * math.sin(math.radians(a))
            L = [3, 4, 5, 5, 5, 4.5, 3.5, 0][i]
            if i < 7:
                petal(c, x, y, a + 100, -L, L, [3.5, 4.5, 5.5, 5.5, 5.5, 4.5, 3.6, 0][i], "g" if i < 6 else "d", "o", "l" if i < 5 else None)
            else:
                chunk(c, x - 1, y - 1, "g", "d")
        F.append(c)
    return F


def violet_glow():
    """Tongues of violet light rising round the caster and lifting off."""
    F = []
    spots = [(-11, 26, 8, -2), (-3, 34, 10, 0), (6, 30, 9, 1), (12, 22, 8, 2)]
    for i in range(8):
        c = Lay(64)
        k = [0.3, 0.6, 0.85, 1, 1, 0.8, 0.5, 0][i]
        base = FY + 16
        for q, (dx, h, w, lean) in enumerate(spots):
            hh = h * k * (1 if (q + i) % 2 == 0 else 0.82)
            if hh >= 4 and i < 7:
                flame(c, FX + dx, base, hh, w, lean + (1.5 if (q + i) % 2 else -1.5), chars="dvl", edge="o")
        if 3 <= i <= 6:                                     # motes lifting off the tips
            for q, (dx, h, w, lean) in enumerate(spots):
                chunk(c, FX + dx + lean - 1, base - h - 3 - (i - 3) * 3, "l", "d")
        if i == 7:
            for q, (dx, h, w, lean) in enumerate(spots):
                chunk(c, FX + dx + lean * 2 - 1, base - h * 0.9 - 8, "v", "o")
                chunk(c, FX + dx - 1, base - h * 0.4, "l", "d")
        F.append(c)
    return F


def dawn_flare():
    """A quick gold flare above the caster's head."""
    F = []
    x, y = FX - 1, FY - 22
    long_ = [(90, 13), (270, 9), (0, 12), (180, 12)]
    short = [(45, 7), (135, 7), (225, 6), (315, 6)]
    for i in range(7):
        c = Lay(64)
        k = [0.4, 0.8, 1, 1, 0.9, 0, 0][i]
        if i <= 4:
            w = [4, 5.5, 6, 5, 3.6][i]
            for a, r in long_:
                petal(c, x, y, a, 1 if i < 4 else r * 0.5, r * k + (2 if i == 4 else 0), w, "y", "o", "w" if i < 4 else None)
            if 1 <= i <= 3:
                for a, r in short:
                    petal(c, x, y, a, 1, r * k, 4.5, "y", "o", "l")
            if i < 4:
                lump(c, x, y, [3, 4.5, 5, 3.5][i], "ylw", "a", lob=0.06)
        if i == 5:
            for a, r in long_ + short[:2]:
                chunk(c, x + (r + 2) * math.cos(math.radians(a)) - 1, y - (r + 2) * math.sin(math.radians(a)) - 1, "y", "a")
        if i == 6:
            dots(c, x, y, 6, 14, "y", 30)
        F.append(c)
    return F


def wind_swirl():
    """A low swirl of wind: three fat comma strokes chasing each other round the feet, never joining into a ring."""
    cx, cy, o = P(32)
    F = []
    for i in range(8):
        c = Lay(32)
        r = [6, 9, 11, 12, 13, 13, 14, 14][i]
        span = [50, 70, 80, 80, 75, 60, 40, 0][i]
        for k in range(3):
            if i >= 6 and k == 1:
                continue
            a0 = 120 * k + i * 50
            pts = []
            for t in range(0, span + 1, 5):
                a = math.radians(a0 + t)
                rr = r * (0.7 + 0.3 * t / max(span, 1))          # each stroke winds outward: a comma, not an arc of a ring
                pts.append((cx + rr * math.cos(a), cy + 6 - rr * 0.5 * math.sin(a)))
            if i < 7:
                c.path(pts, "o", width=5)
                c.path(pts, "l", width=3)
                c.path(pts[len(pts) // 2:], "w", width=2)
            else:
                chunk(c, pts[0][0] - 1, pts[0][1] - 1, "l", "o")
        F.append(c)
    return F


def shield_flash():
    """A steel-white flash in the shape of a shield's rim, over the caster."""
    F = []
    def rim(s):
        pts = [(-9, -12), (0, -14), (9, -12), (10, 0), (6, 9), (0, 14), (-6, 9), (-10, 0)]
        return [(FX + x * s, FY + 1 + y * s) for x, y in pts]
    for i in range(5):
        c = Lay(64)
        s = [0.6, 1, 1.08, 1.16, 1.25][i]
        p = rim(s)
        if i <= 2:
            closed = p + [p[0]]
            c.path(closed, "o", width=6 if i < 2 else 5)
            c.path(closed, "m" if i == 2 else "l", width=4 if i < 2 else 3)
            if i < 2:
                c.path(closed[:4], "w", width=2)
            if i == 1:                                      # glints on the rim
                for q in (1, 3, 5):
                    lump(c, p[q][0], p[q][1], 2.6, "lw", "d", lob=0.05)
        elif i == 3:                                        # the rim breaks into four pieces
            for a, b in ((0, 2), (2, 4), (4, 6), (6, 8)):
                seg = (p + [p[0]])[a:b + 1][:2]
                c.path(seg, "o", width=5); c.path(seg, "m", width=3)
        else:
            for q in range(0, 8, 2):
                chunk(c, p[q][0] - 1, p[q][1] - 1, "l", "d")
            for q in range(1, 8, 2):
                chunk(c, p[q][0] - 1, p[q][1] - 1, "m", "o")
        F.append(c)
    return F


def war_shout():
    """Shout lines bursting outward from the caster: fat dashes thrown out in a round."""
    F = []
    rays = [(15, 1), (55, 0.8), (95, 1), (135, 0.8), (175, 1), (215, 0.8), (255, 1), (300, 0.8), (340, 0.9)]
    for i in range(7):
        c = Lay(64)
        r1 = [8, 13, 18, 22, 25, 27, 29][i]
        L = [5, 7, 8, 8, 6, 4, 0][i]
        w = [4.5, 5.5, 6, 5.5, 4.6, 3.6, 0][i]
        for q, (a, m) in enumerate(rays):
            if i >= 5 and q % 2:
                continue
            rr = r1 * m
            if i < 6:
                x, y = FX, FY - 4
                # squash the round a little: the figure is seen from above
                ax = math.radians(a)
                px, py = x + (rr - L) * math.cos(ax), y - (rr - L) * 0.8 * math.sin(ax)
                qx, qy = x + rr * math.cos(ax), y - rr * 0.8 * math.sin(ax)
                ang = math.degrees(math.atan2(-(qy - py), qx - px))
                petal(c, px, py, ang, 0, math.hypot(qx - px, qy - py), w, "y", "o", "l" if i < 4 else None)
            else:
                ax = math.radians(a)
                chunk(c, FX + rr * math.cos(ax) - 1, FY - 4 - rr * 0.8 * math.sin(ax) - 1, "y", "a")
        if i <= 1:
            lump(c, FX, FY - 12, [3.5, 2.6][i], "ylw", "a", lob=0.06)      # the shout itself, at the head
        F.append(c)
    return F


def root_snare():
    """Brown roots rise from the ground and close over the tile, hold, and sink."""
    cx, cy, o = P(32)
    F = []
    roots = [((-13, 12), (-12, 0), (-5, -8), (1, -3)), ((13, 12), (12, 1), (6, -9), (-2, -5)),
             ((-6, 14), (-9, 5), (-1, 2), (5, 5)), ((7, 14), (9, 6), (2, 0), (-5, 3))]
    grow = [0.3, 0.6, 0.85, 1, 1, 1, 0.55, 0]
    for i in range(8):
        c = Lay(32)
        for q, r in enumerate(roots):
            if i == 7:                                      # sunk: a clod of earth where each root stood
                chunk(c, cx + r[0][0] - 1, cy + r[0][1] - 2, "b" if q % 2 == 0 else "d", "o")
                continue
            n = max(2, round(1 + grow[i] * 3))
            pts = [(cx + x, cy + y) for x, y in r[:n]]
            if grow[i] < 1:                                 # the last piece only part grown
                (x0, y0), (x1, y1) = pts[-2], pts[-1]
                f = (grow[i] * 3) % 1 or 1
                pts[-1] = (x0 + (x1 - x0) * f, y0 + (y1 - y0) * f)
            c.path(pts, "o", width=5)
            c.path(pts, "b" if q % 2 == 0 else "d", width=3)
            if q % 2 == 0:
                c.path(pts[:2], "l", width=1)                # a lit side on the near roots
            if 3 <= i <= 5 and q < 2:                        # a leaf bud at the tip while it holds
                chunk(c, pts[-1][0] - 1, pts[-1][1] - 2, "g", "o")
        F.append(c)
    return F


def cinder_blast():
    """A round blast of dark red cinders with a bright centre, two tiles."""
    cx, cy = 32 + 15.5 - 9, 32 + 15.5 - 9
    F = []
    for i in range(8):
        c = Lay(64)
        R = [6, 11, 15, 18, 19, 21, 23, 24][i]
        if i <= 3:
            lump(c, cx, cy, R, "dra", "o", lob=0.2, turn=i * 0.5)
            lump(c, cx - 1, cy - 1, R * [0.7, 0.62, 0.55, 0.4][i], "ayw" if i < 3 else "ay", "r", lob=0.12)
        if 4 <= i <= 5:                                     # the blast breaks into a round of burning clods
            n = 6
            for k in range(n):
                a = math.radians(60 * k + 20 + i * 12)
                rr = [0, 0, 0, 0, 11, 16][i]
                lump(c, cx + rr * math.cos(a), cy - rr * math.sin(a), [0, 0, 0, 0, 6.5, 4.2][i], "dra" if i == 4 else "dr", "o", lob=0.2, turn=k)
            if i == 4:
                lump(c, cx, cy, 5, "ray", "o", lob=0.15)
        if i >= 2:                                          # cinders thrown out of it
            n = 9
            for k in range(n):
                if i >= 6 and k % 2:
                    continue
                if i == 7 and k % 4:
                    continue
                a = math.radians(360 * k / n + 17)
                rr = R + [0, 0, 2, 3, 4, 3, 2, 2][i] + (k % 3)
                chunk(c, cx + rr * math.cos(a) - 1, cy - rr * math.sin(a) - 1, "a" if k % 2 else "r", "o", s=3 if i < 6 else 2)
        F.append(c)
    return F


def caltrop(c, x, y, s=1.0, lit="l"):
    for a in (90, 210, 330):
        petal(c, x, y, a, 0, 4.2 * s, 2.8, "m", "o", lit)
    chunk(c, x - 1, y - 1, "l")


def caltrops():
    """A handful of iron spikes scattered on a tile."""
    cx, cy, o = P(32)
    F = []
    spots = [(-9, 3), (2, -3), (9, 6), (-3, 10), (8, -9)]
    for i in range(6):
        c = Lay(32)
        for q, (dx, dy) in enumerate(spots):
            land = q // 2                                   # they land in three beats
            if i < land:
                continue
            if i == land:
                caltrop(c, cx + dx, cy + dy - 6, 0.9)        # still falling
            elif i <= 4:
                caltrop(c, cx + dx, cy + dy, 1.0, "w" if i == land + 1 else "l")
            else:
                chunk(c, cx + dx - 1, cy + dy - 1, "m", "o")
        F.append(c)
    return F


# ---------------------------------------------------------------- two missiles
def mframe(deg):
    c = Lay(32)
    a = math.radians(deg)
    k = 1.0 if deg == 0 else 1.1

    def at(u, v):
        return (15.5 + u * k * math.cos(a) + v * math.sin(a), 15.5 - u * k * math.sin(a) + v * math.cos(a))
    return c, at


def green_mote(deg):
    c, at = mframe(deg)
    for u, r in ((-11, 1), (-7, 2)):                         # a short trail
        x, y = at(u, 0)
        chunk(c, x - 1, y - 1, "g", "d", s=2 if r == 1 else 3)
    x, y = at(3, 0)
    lump(c, x, y, 5.2, "glw", "o", lob=0.06)
    return c


def light_dart(deg):
    c, at = mframe(deg)
    m = c.poly([at(-10, -1.3), at(-2, -3.2), at(11, -1.1), at(11, 1.1), at(-2, 3.2), at(-10, 1.3)], "y")
    c.poly([at(-6, -0.8), at(0, -1.8), at(10, -0.7), at(10, 0.7), at(0, 1.8), at(-6, 0.8)], "l")
    c.poly([at(3, -0.9), at(10, -0.6), at(10, 0.6), at(3, 0.9)], "w")
    c.edge(m, "o")
    x, y = at(-14, 0); chunk(c, x - 1, y - 1, "y", "a")
    return c


EFFECTS = [("leaf_circle", leaf_circle, LEAF, "two tiles", "the brief's green ring: fat leaves turning round the caster, opening outward"),
           ("violet_glow", violet_glow, VIOLET, "two tiles", "tongues of violet light rising round the caster"),
           ("dawn_flare", dawn_flare, GOLD, "two tiles", "a quick gold flare above the caster's head"),
           ("wind_swirl", wind_swirl, WIND, "one tile", "a low swirl of wind in white"),
           ("wind_swirl_green", wind_swirl, WINDG, "one tile", "the wind swirl tinted green for the Ranger"),
           ("shield_flash", shield_flash, STEEL, "two tiles", "a steel-white flash in the shape of a shield's rim"),
           ("war_shout", war_shout, GOLD, "two tiles", "gold shout lines bursting outward from the caster"),
           ("war_shout_red", war_shout, RED, "two tiles", "the war shout in red"),
           ("root_snare", root_snare, ROOT, "one tile", "brown roots closing over a tile"),
           ("cinder_blast", cinder_blast, CINDER, "two tiles", "a round blast of dark red cinders with a bright centre"),
           ("caltrops", caltrops, IRON, "one tile", "a handful of iron spikes scattered on a tile")]
MISSILES = [("green_mote", green_mote, MOTE, "a soft green light with a short trail (healing)"),
            ("light_dart", light_dart, DART, "a gold dart of light")]

if __name__ == "__main__":
    for name, fn, pal, size, what in EFFECTS:
        write(name, [f"# {name} ({size}): {what}."], pal, fn())
    for name, fn, pal, what in MISSILES:
        write(name, [f"# {name} (a missile, one tile): {what}.", "# missile e ne"], pal, [fn(0), fn(45)])
