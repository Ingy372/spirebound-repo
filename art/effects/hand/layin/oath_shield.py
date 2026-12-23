"""Laying-in for oath_halo, second design (effect 403, Undying Oath): a chunky gold shield of light that swells out of
a blob over the fighter, takes a glint and breaks into lumps. Jay sent the first design back (a clean gold ring: "very
foreign to tibia"); this one follows Tibia's own holy effects: blobs, lumps, a bold outline, no thin rings.
Writes .local/review/fx_hand/base/oath_halo.txt."""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import numpy as np
from lay import Lay, write

CX, CY = 40.5, 35.0     # on the figure: the game draws a character 8 px up and left of its tile
SH = [(-11, -13), (-4, -14), (4, -14), (11, -13), (12, -2), (9, 7), (0, 15), (-9, 7), (-12, -2)]


def shield(c, k=1.0, dx=0, dy=0, glint=None, boss=True):
    pts = [(CX + x * k + dx, CY + y * k + dy) for x, y in SH]
    m = c.poly(pts, "g")
    c.poly([(CX + x * k + dx, CY + y * k + dy) for x, y in [(2, -14), (11, -13), (12, -2), (9, 7), (0, 15), (3, 0)]], "d")
    c.poly([(CX + x * k + dx, CY + y * k + dy) for x, y in [(-10, -12), (10, -12), (10, -9), (-10, -9)]], "l")
    c.poly([(CX + x * k + dx, CY + y * k + dy) for x, y in [(-10, -8), (-7, -8), (-8, 2), (-10, -2)]], "l")
    c.edge(m, "o")
    if boss and k > 0.7:
        b = c.poly([(CX + dx, CY - 5 * k + dy), (CX + 4 * k + dx, CY + dy), (CX + dx, CY + 5 * k + dy), (CX - 4 * k + dx, CY + dy)], "l")
        c.edge(b, "o")
        c.dot(int(CX + dx), int(CY + dy - 1), "w")
        c.dot(int(CX + dx) - 1, int(CY + dy), "w")
    if glint is not None:
        g = c.mask([(CX - 14, CY + glint + 5), (CX + 14, CY + glint - 9), (CX + 14, CY + glint - 5), (CX - 14, CY + glint + 9)]) & m
        c.g[g & (c.g != "o")] = "w"
    return m


def blob(c, r, ch, bumps=6, turn=0.0, amp=0.28):
    pts = []
    for i in range(24):
        a = 2 * math.pi * i / 24
        rr = r * (1 + amp * math.sin(bumps * a + turn))
        pts.append((CX + rr * math.cos(a), CY + 1 - rr * math.sin(a)))
    return c.poly(pts, ch)


def lumps(c, spread, shrink):
    """The shield broken into six lumps that drift outward."""
    full = Lay(64)
    shield(full, boss=False)
    ys, xs = np.mgrid[0:64, 0:64]
    ang = (np.degrees(np.arctan2(CY - ys, xs - CX)) + 360) % 360
    dist = np.hypot(xs - CX, ys - CY)
    for k in range(6):
        a0 = k * 60 + 10
        part = (full.g != ".") & (ang >= a0) & (ang < a0 + 60) & (dist > 3 + shrink) & (dist < 15 - shrink * 0.6)
        am = math.radians(a0 + 30)
        dx, dy = round(spread * math.cos(am)), round(-spread * math.sin(am))
        py, px = np.nonzero(part)
        ok = (px + dx >= 8) & (px + dx < 64) & (py + dy >= 4) & (py + dy < 64)
        piece = np.zeros((64, 64), bool)
        piece[py[ok] + dy, px[ok] + dx] = True
        vals = full.g[py[ok], px[ok]]
        c.g[py[ok] + dy, px[ok] + dx] = np.where(vals == "o", "g", vals)
        c.edge(piece, "o")


F = []
c = Lay(64); m = blob(c, 4, "l", 3, 0.5, 0.12); c.edge(m, "o"); c.dot(40, 36, "w"); F.append(c)
c = Lay(64); m = blob(c, 8, "g", 4, 1.4, 0.13); blob(c, 5, "l", 3, 0.2, 0.15); c.edge(m, "o"); blob(c, 2, "w", 3); F.append(c)
c = Lay(64); shield(c, 0.72); F.append(c)
c = Lay(64); shield(c, 1.0, glint=-8); F.append(c)
c = Lay(64); shield(c, 1.0, glint=4)
for a in (25, 80, 150, 205, 330):
    c.dot(round(CX + 16 * math.cos(math.radians(a))), round(CY - 17 * math.sin(math.radians(a))), "l")
F.append(c)
c = Lay(64); lumps(c, 3, 0); c.dot(40, 35, "w"); F.append(c)
c = Lay(64); lumps(c, 6, 3.5); F.append(c)
c = Lay(64)
for k in range(6):
    a = math.radians(k * 60 + 40)
    x, y = round(CX + 13 * math.cos(a)), round(CY - 13 * math.sin(a))
    c.dot(x, y, "g"); c.dot(x + 1, y, "d"); c.dot(x, y - 1, "l")
F.append(c)
write("oath_halo", ["# oath_halo (effect 403, 8 frames): Undying Oath. A lump of gold light swells into a shield over the fighter,",
                    "# takes a glint across its face and breaks into lumps: a guard taken up. Second design (2026-12-23): Jay sent",
                    "# the gold ring back as foreign to Tibia; this follows Tibia's holy effects (blobs, lumps, a bold line).",
                    "# o the dark line, d dark gold (the shaded side), g gold, l pale gold, w white."],
      {"o": "4e2e08", "d": "a86a10", "g": "e8a81c", "l": "ffe070", "w": "fffbe0"}, F)
