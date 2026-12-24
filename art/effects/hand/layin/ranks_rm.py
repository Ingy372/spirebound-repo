"""Laying-in for the Ranger and Mystic rank looks (PL7, effects 436 to 447), drawn to the rules of art/STYLE_BOOK.md
"spell_effects_by_hand" (no ring, nothing thinner than two pixels, no lone speck). Rank 2 is one tile; rank 3 is two
tiles holding the rank 2 piece grown, with one more element. The spell session's first lay-ins (rings, thin crosses)
were the starting ideas; these replace them. Writes .local/review/fx_hand/base/.

  pierce_burst / pierce_burst3   Piercing Shot: a white puncture throwing fat green splinters; rank 3 a gold lance of light
                                 driven down through it
  scatter_rain / scatter_rain3   Scatter Shot: three arrows drive into the ground; rank 3 five from higher, gold-headed
  glance_spark / glance_spark3   Ricochet: the arrow glances off: a white lump, a fat wedge in and one out; rank 3 a gold burst
  frost_burst / frost_burst3     Frost Strike: fat shards of ice burst from the hit and fly off as chips; rank 3 a tall
                                 crystal stands up out of the burst
  mend_rise / mend_rise3         Mend: lumps of green light rise round the healed; rank 3 a crown of gold leaves opens above
  rime_teeth / rime_teeth3       Frost Wave: ice teeth jut from rimed ground; rank 3 one tall tooth behind the row
"""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from lay import Lay, write
from ranks_va import P, petal, wedge, tooth, dots
from redo_dec23 import blob, chunk, lump

GREEN = {"o": "0c3a1a", "d": "1e8a3a", "g": "4ed05a", "l": "b4f59a", "w": "ffffff", "y": "ffd84a", "a": "c88a14", "s": "9a6a36", "b": "4a2e16"}
ICE = {"o": "1c3a6e", "d": "3c78c0", "m": "6cb4e0", "l": "b8e4ff", "w": "ffffff"}


# ---------------------------------------------------------------- Piercing Shot
def pierce(n, big):
    cx, cy, o = P(n)
    F = []
    spl = [(20, 13), (75, 9), (140, 12), (200, 10), (265, 13), (320, 9)]          # angle, reach: unequal on purpose
    for i in range(6):
        c = Lay(n)
        k = [0.35, 0.8, 1, 1, 1, 0][i]
        if big and i <= 3:                                   # rank 3: a gold lance of light comes down through the puncture
            top = (cx - 20, cy - 40)
            f = [0.5, 1, 1, 1][i]
            tip = (top[0] + (cx - top[0]) * f, top[1] + (cy - top[1]) * f)
            back = top if i < 2 else (top[0] + (cx - top[0]) * (0.35 if i == 2 else 0.7), top[1] + (cy - top[1]) * (0.35 if i == 2 else 0.7))
            wedge(c, tip, back, [7, 11, 8, 5][i], fill="y", edge="a", core="w")
        if i <= 2:
            for a, r in spl:
                petal(c, cx, cy, a, 1, r * k, 5.5, "g", "o", "l")
            lump(c, cx, cy, [3, 4.5, 5, 0, 0, 0][i], "lw", "d", lob=0.08)
        elif i == 3:
            for a, r in spl:
                petal(c, cx, cy, a + 6, r * 0.55, r + 2, 4.5, "g", "o", "l")
            lump(c, cx, cy, 2.5, "lw", None, lob=0.05)
        elif i == 4:
            for a, r in spl[::2]:
                petal(c, cx, cy, a + 12, r * 0.8, r + 2.5, 3.4, "d", "o")
            dots(c, cx, cy, 6, 9, "l", 40)
        else:
            dots(c, cx, cy, 8, 13, "g", 15)
        if big and i in (2, 3, 4):                           # gold chips thrown wide
            for q, (dx, dy) in enumerate(((-17, -8), (15, -14), (-9, -22), (6, -27))):
                f = [0, 0, 0.6, 0.85, 1][i]
                chunk(c, cx + dx * f, cy + dy * f, "y", "a")
        F.append(c)
    return F


# ---------------------------------------------------------------- Scatter Shot
def arrow(c, x, y, L, gold=False):
    """An arrow standing in the ground at (x, y), leaning back to the upper left: a two-pixel shaft, a fat fletching."""
    tx, ty = x - L * 0.42, y - L
    c.path([(tx, ty), (x, y)], "b", width=3)
    c.path([(tx, ty), (x - 0.5, y - 1)], "s", width=2)
    chunk(c, tx - 2, ty - 2, "l", "d", s=3)
    chunk(c, tx - 1, ty - 1, "w" if not gold else "y", None, s=2)
    if gold:
        chunk(c, x - 1, y - 3, "y", "a")


def scatter(n, big):
    cx, cy, o = P(n)
    gy = cy + 12
    arrows = [(-7, 0, 15), (3, 1, 17), (10, -3, 13)] + ([(-13, -5, 20), (-1, -7, 24)] if big else [])
    order = [0, 1, 2, 1, 2]                                  # the frame each arrow lands in
    F = []
    for i in range(6):
        c = Lay(n)
        for k in sorted(range(len(arrows)), key=lambda q: arrows[q][1]):
            dx, dy, L = arrows[k]
            if not big:
                L = L
            x, y = cx + dx, gy + dy
            t = i - order[k]
            if t < 0 or i == 5:
                continue
            if t == 0:                                       # still in the air, a little up its own line
                arrow(c, x - 5, y - 11, L, gold=big)
            else:
                LL = L if i < 4 else L * 0.6                 # sinking away at the end
                arrow(c, x, y, LL, gold=big and i < 4)
                m = blob(c, x, y + 0.5, 3.2 if t == 1 else 2.4, 1.6, "b", n=10, lob=0.1)
                if t == 1:                                   # earth kicked up as it lands
                    chunk(c, x + 3, y - 4, "s", "b"); chunk(c, x - 5, y - 2, "b")
        if i == 5:
            for dx, dy, L in arrows:
                chunk(c, cx + dx - 1, gy + dy - 1, "b")
            dots(c, cx, gy - 8, 6, 10, "g", 30, ry=6)
        F.append(c)
    return F


# ---------------------------------------------------------------- Ricochet
def spikes(c, cx, cy, lens, core, turn, w, fill, edge, hot):
    for k, L in enumerate(lens):
        if L > 2:
            petal(c, cx, cy, turn + 360 * k / len(lens), 0.5, L, w, fill, edge, hot)
    if core:
        lump(c, cx, cy, core, "lw", "d", lob=0.08)


def glance(n, big):
    cx, cy, o = P(n)
    F = []
    for i in range(6):
        c = Lay(n)
        if big and 1 <= i <= 4:                              # rank 3: a gold burst behind the glance
            R = [0, 12, 19, 22, 24][i]
            lens = [R, R * 0.6, R * 0.9, R * 0.55, R, R * 0.65, R * 0.85]
            if i < 4:
                spikes(c, cx, cy, lens, 0, 12, 6 if i < 3 else 4.5, "y", "a", "w")
            else:
                for k, L in enumerate(lens):
                    petal(c, cx, cy, 12 + 360 * k / 7, L * 0.7, L, 3.4, "y", "a")
        # the glance itself: the arrow comes in from the lower left and leaves to the upper right, bent
        if i <= 3:
            inn = [8, 13, 14, 9][i]
            out = [4, 10, 15, 15][i]
            petal(c, cx, cy, 205, 1, inn, 5.5, "g", "o", "l")
            petal(c, cx, cy, 55, 1 if i < 3 else 6, out, 5.5, "g", "o", "l")
            if i >= 1:
                petal(c, cx, cy, 130, 1, [0, 6, 8, 6][i], 4, "d", "o")
                petal(c, cx, cy, 320, 1, [0, 7, 9, 7][i], 4, "d", "o")
            lump(c, cx, cy, [3, 4.5, 4.5, 3][i], "lw", "d", lob=0.08)
        elif i == 4:
            petal(c, cx, cy, 55, 10, 15.4, 3.4, "g", "o")
            petal(c, cx, cy, 205, 8, 13, 3, "d", "o")
            dots(c, cx, cy, 6, 8, "l", 20)
        else:
            dots(c, cx, cy, 8, 13, "g", 40)
            if big:
                dots(c, cx, cy - 4, 6, 20, "y", 10, ry=18)
        F.append(c)
    return F


# ---------------------------------------------------------------- Frost Strike
def frost(n, big):
    cx, cy, o = P(n)
    F = []
    sh = [(15, 13), (80, 10), (150, 13), (215, 10), (285, 12), (340, 8)]
    for i in range(6):
        c = Lay(n)
        if big and i <= 4:                                   # rank 3: a tall crystal stands up out of the burst
            h = [10, 26, 38, 40, 24][i]
            tooth(c, cx - 1, cy + 9, h, 12 if i < 4 else 9, lean=-3, lit="l", top="w", dark="d", edge="o")
        k = [0.4, 0.8, 1, 1, 1, 0][i]
        if i <= 2:
            for a, r in sh:
                petal(c, cx, cy, a, 1, r * k, 6, "m", "o", "w")
            lump(c, cx, cy, [2.5, 3.5, 4][i], "lw", "d", lob=0.06)
        elif i == 3:
            for a, r in sh:
                petal(c, cx, cy, a + 5, r * 0.5, r + 2, 5, "m", "o", "l")
        elif i == 4:
            for a, r in sh[::2]:
                petal(c, cx, cy, a + 10, r * 0.85, r + 2.5, 3.6, "d", "o")
            dots(c, cx, cy, 6, 9, "l", 50)
        else:
            dots(c, cx, cy, 8, 13, "m", 20)
            if big:
                dots(c, cx - 2, cy - 14, 6, 9, "l", 0, ry=14)
        F.append(c)
    return F


# ---------------------------------------------------------------- Mend
def mote(c, x, y, r, gold=False):
    lump(c, x, y, r, "glw" if not gold else "yw", "d" if not gold else "a", lob=0.06)


def mend(n, big):
    cx, cy, o = P(n)
    gy = cy + 12
    cols = [(-11, 0.0), (-3, 0.5), (5, 0.2), (12, 0.7)]       # dx, how far behind in its climb
    F = []
    for i in range(6):
        c = Lay(n)
        top = 46 if big else 24
        for k, (dx, lag) in enumerate(cols):
            t = (i - lag * 1.6) / 4.2                         # 0 at the feet, 1 at the top
            if t < 0 or t > 1.05:
                continue
            y = gy - top * t
            r = 3.6 if 0.15 < t < 0.8 else 2.4
            if t > 0.12 and i < 5:                           # what it leaves behind: a square or two of pale green
                chunk(c, cx + dx - 1, y + r + 2, "g", "d")
            if t > 0.35 and i < 5:
                chunk(c, cx + dx - 1, y + r + 7, "d")
            if i == 5:                                       # the last of them: squares of light, no lump
                chunk(c, cx + dx - 1, y - 1, "y" if big and k % 2 else "l", "d")
                continue
            mote(c, cx + dx + (1 if (i + k) % 2 else -1), y, r, gold=big and k % 2 == 1)
        if i == 0:
            m = blob(c, cx, gy, 9, 2.6, "g", lob=0.12, n=18); c.edge(m, "d")
            blob(c, cx, gy - 0.4, 5, 1.2, "l", lob=0.05, n=12)
        if big and 2 <= i <= 5:                              # rank 3: a crown of gold leaves opens above the head
            hx, hy = cx - 7, cy - 34                         # above the figure, which stands up-left of its tile
            op = [0, 0, 0.5, 1, 1, 0.6][i]
            if i < 5:
                for a, L in ((35, 11), (90, 13), (145, 11), (5, 8), (175, 8)):
                    petal(c, hx, hy, a, 1.5, L * op, 5.5, "y", "a", "w")
                lump(c, hx, hy, 3.2, "lw", "d", lob=0.06)
            else:
                for a, L in ((35, 11), (90, 13), (145, 11)):
                    petal(c, hx, hy, a, L * 0.7, L + 2, 3.4, "y", "a")
        if i == 5:
            dots(c, cx, gy - top * 0.8, 6, 10, "l", 30, ry=5)
        F.append(c)
    return F


# ---------------------------------------------------------------- Frost Wave
def rime(n, big):
    cx, cy, o = P(n)
    gy = cy + 13
    teeth = [(-10, 12, 7, -2), (-3, 17, 9, 0.5), (5, 14, 8, 1.5), (11, 9, 6, 2.5)]
    rise = [0.3, 0.75, 1, 1, 0.7, 0.16]
    F = []
    for i in range(6):
        c = Lay(n)
        w = [8, 12, 14.5, 14.5, 13, 4][i]                    # the rimed ground under them
        m = blob(c, cx, gy - 0.5, w, 3.0, "l", lob=0.12, n=20, waves=7); c.edge(m, "d")
        if big and i < 5:                                    # rank 3: one tall tooth behind the row
            h = 36 * rise[i]
            tooth(c, cx - 1, gy - 3, h, 11, lean=-3, lit="l", top="w", dark="d", edge="o")
        for dx, h, tw, lean in teeth:
            hh = h * rise[i]
            if hh >= 2.5:
                tooth(c, cx + dx, gy, hh, tw, lean, lit="l", top="w", dark="m", edge="o")
        if i in (1, 2):
            for dx, dy in ((-13, -11), (-6, -20), (4, -22), (12, -15)):
                f = 0.8 if i == 1 else 1.15
                chunk(c, cx + dx * f, gy + dy * f, "w", "m")
        if i >= 4:
            dots(c, cx, gy - 5, 6, 11, "m", 30 + i * 20, ry=5)
        F.append(c)
    return F


SETS = [
    ("pierce_burst", 436, pierce, GREEN, "Piercing Shot rank 2: a white puncture throwing six fat green splinters.",
     "a lance of gold light is driven down through the puncture and gold chips fly wide"),
    ("scatter_rain", 438, scatter, GREEN, "Scatter Shot rank 2: three arrows drive into the ground one after another.",
     "five arrows from higher up, gold-headed"),
    ("glance_spark", 440, glance, GREEN, "Ricochet rank 2: the arrow glances off: a white lump, a fat wedge in and a fat wedge out.",
     "a gold burst opens behind the glance"),
    ("frost_burst", 442, frost, ICE, "Frost Strike rank 2: fat shards of ice burst from the hit and fly off as chips.",
     "a tall crystal stands up out of the burst"),
    ("mend_rise", 444, mend, GREEN, "Mend rank 2: four lumps of green light climb from the feet of the healed.",
     "they climb twice as high, two of them gold, and a crown of gold leaves opens above the head"),
    ("rime_teeth", 446, rime, ICE, "Frost Wave rank 2: ice teeth jut from rimed ground and sink again.",
     "one tall tooth stands behind the row"),
]

if __name__ == "__main__":
    for name, eid, fn, pal, what, more in SETS:
        write(name, [f"# {name} (effect {eid}, 6 frames, one tile). {what}"], pal, fn(32, False))
        write(name + "3", [f"# {name}3 (effect {eid + 1}, 6 frames, two tiles). {what.split(':')[0].replace('rank 2', 'rank 3')}: "
                           f"the rank 2 piece, and {more}."], pal, fn(64, True))
