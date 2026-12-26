#!/usr/bin/env python3
"""The Spire Shop's three tack sets for the Fell Pony (roadmap SH5), one east frame each, for Jay's look.

  python art/shop/tack.py            builds art/shop/out/tack_<set>/E_0.png and sheet.png

The pony underneath is our own bare east frame (art/output/fell_pony_c_bare, drawn by hand from scratch: no Tibia
pixel under it). Tack is painted over the pony only: a cloth or plate takes its light and shade from the pony's own
shading under it (so it wraps the body), the pony's dark outline is never painted, and the few pieces that stand
outside the body (a plume, bows, a tail ribbon) get their own outline.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
import shopkit as K  # noqa: E402

BARE = ROOT / "art" / "output" / "fell_pony_c_bare" / "frames" / "E_0.png"
OUT = (20, 16, 26, 255)


def ramp(dark, mid, light, n=5):
    pts = [dark, mid, light]
    out = []
    for i in range(n):
        x = i / (n - 1) * 2
        k = min(int(x), 1)
        f = x - k
        out.append(tuple(round(pts[k][c] + (pts[k + 1][c] - pts[k][c]) * f) for c in range(3)) + (255,))
    return out


class Pony:
    def __init__(self):
        self.a = np.array(Image.open(BARE).convert("RGBA"))
        self.base = self.a.copy()
        lum = self.base[..., :3].astype(float) @ np.array([0.30, 0.59, 0.11])
        solid = self.base[..., 3] > 0
        inner = solid.copy()                                          # the pony without its dark outline: not on the rim
        inner[1:, :] &= solid[:-1, :]; inner[:-1, :] &= solid[1:, :]; inner[:, 1:] &= solid[:, :-1]; inner[:, :-1] &= solid[:, 1:]
        self.body = inner & (lum > 12)
        self.lum = lum
        b = lum[self.body]
        self.cuts = np.quantile(b, [0.15, 0.40, 0.70, 0.90])

    def mask(self, poly):
        im = Image.new("L", (64, 64), 0)
        ImageDraw.Draw(im).polygon(poly, fill=1)
        return np.array(im).astype(bool)

    def cloth(self, poly, r, on_body=True, lift=0):
        """Fill a shape with a five-tone ramp, each pixel's tone taken from the pony's own shading under it."""
        m = self.mask(poly)
        if on_body:
            m &= self.body
        idx = np.searchsorted(self.cuts, self.lum)
        for y, x in zip(*np.nonzero(m)):
            self.a[y, x] = r[min(idx[y, x] + lift, len(r) - 1)] if self.body[y, x] else r[2]
        return m

    def edge(self, m, colour, sides="b"):
        """Paint the border of a filled shape: b bottom, t top, l left, r right."""
        for y, x in zip(*np.nonzero(m)):
            for s, (dy, dx) in (("b", (1, 0)), ("t", (-1, 0)), ("l", (0, -1)), ("r", (0, 1))):
                if s in sides and not m[y + dy, x + dx]:
                    self.a[y, x] = colour
                    break

    def line(self, pts, colour, on_body=True):
        im = Image.new("L", (64, 64), 0)
        ImageDraw.Draw(im).line(pts, fill=1)
        m = np.array(im).astype(bool)
        if on_body:
            m &= self.body
        self.a[m] = colour
        return m

    def dot(self, x, y, colour, on_body=False):
        if not on_body or self.body[y, x]:
            self.a[y, x] = colour

    def free(self, pixels):
        """A piece that stands outside the body: {(x, y): colour}; a dark outline is drawn round it on empty pixels."""
        for (x, y), c in pixels.items():
            self.a[y, x] = c
        for (x, y) in pixels:
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                yy, xx = y + dy, x + dx
                if 0 <= yy < 64 and 0 <= xx < 64 and self.a[yy, xx, 3] == 0:
                    self.a[yy, xx] = OUT


def c(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


GOLD = ramp((120, 76, 10), (226, 170, 40), (255, 236, 150))
SADDLE = [(15, 30), (31, 32), (32, 44), (27, 46), (16, 44)]


def parade():
    p = Pony()
    purple = ramp((44, 14, 70), (116, 44, 160), (190, 120, 226))
    m = p.cloth(SADDLE, purple)
    p.edge(m, GOLD[3], "blr")
    for x, y in ((18, 45), (22, 46), (26, 47), (30, 46)):               # gold tassels under the cloth's edge
        p.dot(x, y, GOLD[4], True)
        p.dot(x, y + 1, GOLD[2], True)
    for x, y in ((20, 37), (24, 38), (28, 39)):                           # a row of gold diamonds across the cloth
        p.dot(x, y, GOLD[4]); p.dot(x - 1, y, GOLD[2]); p.dot(x + 1, y, GOLD[2]); p.dot(x, y - 1, GOLD[3]); p.dot(x, y + 1, GOLD[1])
    m = p.cloth([(32, 36), (46, 39), (46, 42), (32, 40)], purple)       # breast collar
    p.edge(m, GOLD[3], "b")
    for x in (35, 39, 43):
        p.dot(x, 39 + (x - 32) // 6, GOLD[4], True)
    p.line([(15, 33), (7, 38)], purple[2])                               # crupper strap
    p.line([(47, 19), (55, 23)], purple[3])                              # bridle: cheek strap, noseband, browband
    p.line([(55, 22), (55, 27)], GOLD[3])
    p.line([(56, 22), (56, 27)], GOLD[2])
    p.line([(47, 18), (50, 21)], GOLD[4])
    white = ramp((150, 150, 176), (226, 228, 240), (255, 255, 255))
    p.free({(49, 13): GOLD[3], (50, 13): GOLD[2], (49, 12): white[2], (50, 12): white[3], (49, 11): white[3], (50, 11): white[4],
            (48, 10): white[2], (49, 10): white[4], (50, 10): white[3], (47, 9): white[1], (48, 9): white[3], (49, 9): white[4],
            (46, 9): white[1], (47, 8): white[2], (48, 8): white[3], (45, 10): white[0], (46, 10): white[1]})   # a white plume in a gold socket, curling back
    return p.a


def barding():
    p = Pony()
    steel = ramp((40, 46, 66), (126, 138, 164), (236, 242, 250))
    blue = ramp((12, 22, 70), (40, 72, 170), (110, 150, 236))
    dark = steel[0]
    m = p.cloth([(21, 30), (32, 32), (33, 45), (22, 45)], blue)          # the saddle cloth between the plates
    p.edge(m, GOLD[3], "b")
    m = p.cloth([(5, 36), (13, 30), (21, 30), (22, 45), (8, 47)], steel)  # crupper plate over the quarters
    p.edge(m, dark, "br")
    p.line([(10, 33), (12, 46)], dark); p.line([(16, 31), (17, 46)], dark)
    for x, y in ((8, 40), (14, 38), (19, 36), (14, 44), (19, 43)):
        p.dot(x, y, steel[4], True)
    m = p.cloth([(34, 37), (47, 33), (48, 48), (36, 47)], steel, lift=2)         # peytral on the chest
    p.edge(m, dark, "lb")
    p.line([(35, 41), (47, 40)], dark)
    for x, y in ((41, 37), (44, 37), (41, 43), (44, 43)):
        p.dot(x, y, steel[4], True)
    m = p.cloth([(41, 25), (46, 21), (46, 33), (40, 35), (38, 31)], steel, lift=2)   # neck plates
    p.edge(m, dark, "lb")
    p.line([(39, 29), (46, 27)], dark); p.line([(40, 33), (46, 31)], dark)
    m = p.cloth([(48, 17), (54, 18), (61, 23), (60, 25), (54, 22), (48, 21)], steel, lift=2)   # the face plate
    p.edge(m, dark, "b")
    p.dot(54, 22, (255, 255, 255, 255)); p.dot(53, 22, (20, 16, 26, 255)); p.dot(55, 22, (20, 16, 26, 255)); p.dot(54, 21, (20, 16, 26, 255))   # the eye in its cut-out
    for x, y in ((50, 19), (57, 22)):
        p.dot(x, y, GOLD[3], True)
    p.line([(33, 39), (37, 40)], blue[2])
    return p.a


def festival():
    p = Pony()
    green = ramp((14, 70, 40), (50, 150, 80), (150, 226, 150))
    red, yel, blu, pink = c("e03a3a"), c("ffd84a"), c("4a8cf0"), c("ff8ac0")
    m = p.cloth(SADDLE, green)
    p.edge(m, yel, "b")
    for i, x in enumerate(range(17, 31, 2)):                              # bunting: little flags along the top edge
        col = (red, yel, blu, pink)[i % 4]
        p.dot(x, 33 + (x - 15) // 8, col, True); p.dot(x, 34 + (x - 15) // 8, col, True); p.dot(x + 1, 33 + (x - 15) // 8, col, True)
    garland = [(34, 35), (36, 37), (38, 39), (40, 40), (42, 41), (44, 41), (46, 40)]
    for i, (x, y) in enumerate(garland):                                  # a flower garland round the base of the neck
        col = (red, yel, pink, blu)[i % 4]
        p.dot(x, y, col, True); p.dot(x + 1, y, col, True); p.dot(x, y + 1, green[1], True); p.dot(x + 1, y + 1, green[2], True)
    for i, (x, y) in enumerate(((44, 17), (40, 21), (37, 25), (35, 30))):  # bows tied down the mane
        col = (red, yel, blu, pink)[i]
        p.dot(x, y, col); p.dot(x + 1, y, col); p.dot(x, y + 1, col); p.dot(x - 1, y + 1, col)
    p.free({(3, 40): red, (2, 41): red, (3, 41): yel, (2, 42): yel, (1, 43): red, (3, 43): yel, (2, 44): red})   # ribbons on the tail
    p.dot(4, 40, red); p.dot(5, 40, yel)
    p.line([(47, 19), (55, 23)], yel)                                     # a plaited halter
    p.line([(55, 22), (55, 27)], red)
    p.free({(46, 13): pink, (47, 13): pink, (46, 14): yel, (47, 14): pink})     # a flower by the ear
    return p.a


SETS = {"parade": ("Parade tack", parade), "barding": ("War barding", barding), "festival": ("Festival ribbons", festival)}

if __name__ == "__main__":
    for key, (title, fn) in SETS.items():
        a = fn()
        d = ROOT / "art" / "shop" / "out" / f"tack_{key}"
        d.mkdir(parents=True, exist_ok=True)
        Image.fromarray(a).save(d / "E_0.png")
        K.sheet(a, f"Fell Pony tack: {title} (facing east)", d / "sheet.png")
        print("wrote", d)
