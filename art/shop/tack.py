#!/usr/bin/env python3
"""The Spire Shop's three tack sets for the Fell Pony (roadmap SH5), one east frame each, for Jay's look.

  python art/shop/tack.py            builds art/shop/out/tack_<set>/E_0.png and sheet.png

The pony underneath is our own bare east frame (art/shop/base/fell_pony_bare_E_0.png: the approved pony of 2026-12-23, art/output/fell_pony_c, with its red tack
taken off and the approved throat kept; drawn by hand from scratch: no Tibia
pixel under it). Tack is painted over the pony only: a cloth or plate takes its light and shade from the pony's own
shading under it (so it wraps the body), the pony's dark outline is never painted, and the few pieces that stand
outside the body (a plume, bows, a tail ribbon) get their own outline.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
import shopkit as K  # noqa: E402

BARE = ROOT / "art" / "shop" / "base" / "fell_pony_bare_E_0.png"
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


BARE_W = ROOT / "art" / "shop" / "base" / "fell_pony_bare_W_0.png"   # the approved west pony with its own saddle lifted off (its studio layers)


def T(x, y):
    """A place on the east pony's body -> the same place on the west pony's body (the west pony is its own drawing,
    a little shorter and two rows lower; its head and neck are placed by hand, not by this)."""
    return (round(60 - (x - 5) * 0.905), y + 2)


def TP(poly):
    return [T(x, y) for x, y in poly]


class Pony:
    def __init__(self, west=False):
        self.a = np.array(Image.open(BARE_W if west else BARE).convert("RGBA"))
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


def flag(p, f, x0=23, y0=30, top=7, back=-1):
    """A pennant on a pole behind the saddle, streaming back off the pony and waving: the wave runs along the cloth
    and grows toward the free end (frame f of 8)."""
    pix = {}
    purple = ramp((44, 14, 70), (116, 44, 160), (190, 120, 226))
    for y in range(top, y0 + 1):                                        # the pole, leaning a little back
        x = x0 + back * ((y0 - y) // 12)
        pix[(x, y)] = c("8a6a3a") if y > top + 1 else GOLD[4]
    pix[(x0 + back * ((y0 - top) // 12), top - 1)] = GOLD[4]
    px = x0 + back * ((y0 - top) // 12) + back
    n = 15
    for k in range(n):                                                  # column k of the cloth, from the pole to the tail
        amp = 0.4 + 2.2 * k / n
        dy = round(amp * math.sin(2 * math.pi * (k / 9.0 - f / 8.0)))
        h = 8 if k < n - 4 else 8 - (k - (n - 5))                       # the cloth narrows to a swallow tail
        for j in range(h):
            if k >= n - 4 and (h // 2 - 1) < j < (h // 2 + (k - (n - 5)) - 1):
                continue                                                # the notch of the swallow tail
            crest = math.cos(2 * math.pi * (k / 9.0 - f / 8.0))         # light on the swell, shade in the fold
            tone = 3 if crest > 0.5 else (2 if crest > -0.3 else 1)
            col = GOLD[3 if tone > 1 else 2] if j in (0, h - 1) or (j == 3 and k < n - 5) else purple[tone]
            pix[(px + back * k, top + 1 + dy + j)] = col
    p.free(pix)


HAND_E = (36, 34)      # the rider's one hand point facing east, as it falls on the pony (art/OUTFIT_RULES.md, "Reins belong to the mount")


REINS = [True]         # only the east view has a hand point so far; the other three get reins when theirs is set


def reins(p, bit, cols):
    """Two straps from the bridle to the hand point, part of the tack: drawn over the pony, under the rider."""
    if not REINS[0]:
        return
    n = max(abs(bit[0] - HAND_E[0]), abs(bit[1] - HAND_E[1]))
    for dy, col in ((0, cols[0]), (1, cols[1])):
        for k in range(n + 1):
            x, y = round(HAND_E[0] + (bit[0] - HAND_E[0]) * k / n), round(HAND_E[1] + (bit[1] - HAND_E[1]) * k / n) + dy
            p.a[y, x] = col


def parade(f=0):
    p = Pony()
    purple = ramp((44, 14, 70), (116, 44, 160), (190, 120, 226))
    cream = ramp((120, 100, 80), (226, 210, 180), (255, 250, 232))
    m = p.cloth([(13, 30), (31, 32), (33, 46), (27, 48), (14, 46)], purple)        # a long caparison over back and flank
    p.edge(m, GOLD[3], "blr")
    for x in range(15, 33, 2):                                           # a gold fringe hanging off the hem
        p.dot(x, 47 + (1 if 20 < x < 30 else 0), GOLD[4], True); p.dot(x, 48 + (1 if 20 < x < 30 else 0), GOLD[2], True)
    m2 = p.cloth([(15, 34), (31, 36), (31, 38), (15, 36)], cream)        # a cream band with gold studs
    for x in (17, 21, 25, 29):
        p.dot(x, 35 + (x - 15) // 8, GOLD[4], True)
    for x, y in ((19, 40), (24, 41), (29, 42)):                          # gold diamonds below the band
        p.dot(x, y, GOLD[4], True); p.dot(x - 1, y, GOLD[2], True); p.dot(x + 1, y, GOLD[2], True); p.dot(x, y - 1, GOLD[3], True); p.dot(x, y + 1, GOLD[1], True)
    m = p.cloth([(32, 36), (46, 39), (46, 43), (32, 41)], purple)        # breast collar with a gold boss and drops
    p.edge(m, GOLD[3], "tb")
    for x in (35, 39, 43):
        p.dot(x, 40 + (x - 32) // 6, GOLD[4], True)
    p.dot(40, 44, GOLD[4], True); p.dot(40, 45, GOLD[2], True)
    p.line([(13, 33), (7, 38)], purple[2]); p.line([(13, 34), (7, 39)], GOLD[2])   # crupper strap, gold edged
    p.line([(47, 19), (55, 23)], purple[3])                              # bridle: cheek strap, noseband, browband
    p.line([(55, 22), (55, 27)], GOLD[3])
    p.line([(56, 22), (56, 27)], GOLD[2])
    p.line([(47, 18), (50, 21)], GOLD[4])
    for x, y in ((43, 17), (40, 21), (37, 25), (35, 29)):                # gold rings plaited down the mane
        p.dot(x, y, GOLD[4]); p.dot(x, y + 1, GOLD[2])
    white = ramp((150, 150, 176), (226, 228, 240), (255, 255, 255))
    sway = (0, 0, 1, 1, 1, 0, 0, 0)[f % 8]                               # the plume's tip nods
    p.free({(49, 13): GOLD[3], (50, 13): GOLD[2], (49, 12): white[2], (50, 12): white[3], (49, 11): white[3], (50, 11): white[4],
            (48, 10): white[2], (49, 10): white[4], (50, 10): white[3], (47, 9): white[1], (48, 9): white[3], (49, 9): white[4],
            (46, 9 + sway): white[1], (47, 8 + sway): white[2], (48, 8): white[3], (45, 10 + sway): white[0], (46, 10 + sway): white[1]})
    reins(p, (55, 26), (GOLD[3], purple[1]))
    flag(p, f % 8)
    return p.a


def barding(f=0):
    p = Pony()
    steel = ramp((40, 46, 66), (126, 138, 164), (236, 242, 250))
    blue = ramp((12, 22, 70), (40, 72, 170), (110, 150, 236))
    dark = steel[0]
    plates = np.zeros((64, 64), bool)
    m = p.cloth([(21, 30), (32, 32), (33, 46), (22, 46)], blue)          # the saddle cloth between the plates
    p.edge(m, GOLD[3], "b")
    for x, y in ((25, 37), (29, 38)):                                    # a gold tower stitched on the cloth
        p.dot(x, y, GOLD[4], True); p.dot(x, y + 1, GOLD[3], True); p.dot(x, y + 2, GOLD[2], True); p.dot(x - 1, y + 2, GOLD[2], True); p.dot(x + 1, y + 2, GOLD[2], True)
    m = p.cloth([(5, 36), (13, 30), (21, 30), (22, 46), (8, 47)], steel)  # crupper plate over the quarters
    plates |= m
    p.edge(m, GOLD[2], "b"); p.edge(m, dark, "r")
    p.line([(10, 33), (12, 46)], dark); p.line([(16, 31), (17, 46)], dark)
    p.line([(7, 41), (21, 40)], dark)                                     # a second row of lames
    for x, y in ((8, 39), (14, 37), (19, 35), (9, 44), (14, 44), (19, 43)):
        p.dot(x, y, steel[4], True)
    m = p.cloth([(34, 37), (47, 33), (48, 48), (36, 47)], steel, lift=2)         # peytral on the chest
    plates |= m
    p.edge(m, dark, "l"); p.edge(m, GOLD[2], "b")
    p.line([(35, 41), (47, 40)], dark)
    for x, y in ((38, 38), (41, 37), (44, 36), (38, 44), (41, 44), (44, 44)):
        p.dot(x, y, steel[4], True)
    for x, y in ((41, 41), (42, 41), (41, 42), (42, 42)):                 # a blue enamel boss, gold ringed
        p.dot(x, y, blue[3], True)
    p.dot(40, 41, GOLD[3], True); p.dot(43, 42, GOLD[3], True); p.dot(41, 40, GOLD[4], True); p.dot(42, 43, GOLD[2], True)
    m = p.cloth([(41, 25), (46, 21), (46, 33), (40, 35), (38, 31)], steel, lift=2)   # neck plates
    plates |= m
    p.edge(m, dark, "lb")
    p.line([(39, 29), (46, 27)], dark); p.line([(40, 33), (46, 31)], dark)
    for x, y in ((43, 25), (42, 30), (43, 33)):
        p.dot(x, y, GOLD[3], True)
    m = p.cloth([(48, 17), (54, 18), (61, 23), (60, 25), (54, 22), (48, 21)], steel, lift=2)   # the face plate
    plates |= m
    p.edge(m, dark, "b")
    p.dot(54, 22, (255, 255, 255, 255)); p.dot(53, 22, (20, 16, 26, 255)); p.dot(55, 22, (20, 16, 26, 255)); p.dot(54, 21, (20, 16, 26, 255))   # the eye in its cut-out
    for x, y in ((50, 19), (57, 22)):
        p.dot(x, y, GOLD[3], True)
    p.free({(52, 16): steel[4], (53, 15): steel[4], (54, 14): steel[3]})   # a short spike on the brow
    p.line([(33, 39), (37, 40)], blue[2])
    reins(p, (56, 26), (blue[3], blue[0]))
    f %= 8
    if f < 5:                                                             # a glint that runs along the steel, then rests
        gx = 6 + f * 13
        for y, x in zip(*np.nonzero(plates & p.body)):
            d = (x + (y - 30) * 0.6) - gx
            if -1 <= d <= 0:                                              # two tones up at its heart, one beside it: never white
                cur = tuple(int(v) for v in p.a[y, x])
                if cur in steel:
                    p.a[y, x] = steel[min(steel.index(cur) + 2, len(steel) - 1)]
            elif -2 <= d <= 1:
                cur = tuple(int(v) for v in p.a[y, x])
                if cur in steel:
                    p.a[y, x] = steel[min(steel.index(cur) + 1, len(steel) - 1)]
    return p.a


LIGHTS = [c("ff3030"), c("ffd030"), c("38d060"), c("3890ff"), c("ff60d0")]


def bulb(p, x, y, i, f):
    """One fairy light: its colour steps on every other frame, and every third bulb in turn flares white with a
    halo of its own colour."""
    col = LIGHTS[(i + f // 2) % len(LIGHTS)]
    flare = (i + f) % 3 == 0
    if flare:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            xx, yy = x + dx, y + dy
            if p.a[yy, xx, 3] > 0 and tuple(p.a[yy, xx]) != OUT:
                p.a[yy, xx] = tuple(int(0.55 * v + 0.45 * w) for v, w in zip(p.a[yy, xx][:3], col[:3])) + (255,)
        p.a[y, x] = (255, 255, 255, 255)
    else:
        p.a[y, x] = col


def festival(f=0):
    p = Pony()
    green = ramp((10, 60, 34), (40, 132, 70), (130, 210, 130))
    red = ramp((90, 10, 16), (200, 36, 40), (255, 130, 110))
    white = ramp((150, 150, 176), (226, 228, 240), (255, 255, 255))
    wire = c("123a22")
    m = p.cloth([(14, 30), (31, 32), (32, 45), (27, 47), (15, 45)], red)  # a red winter blanket
    p.edge(m, white[3], "b")                                              # with a white fur hem
    for y, x in zip(*np.nonzero(m)):
        if m[y + 1, x] and not m[y + 2, x]:
            p.a[y, x] = white[2]
    m = p.cloth([(32, 37), (46, 40), (46, 42), (32, 39)], green)          # a green collar with a gold bell
    p.dot(41, 42, GOLD[4], True); p.dot(41, 43, GOLD[3], True); p.dot(42, 43, GOLD[2], True)
    p.line([(57, 24), (57, 27)], red[2])                                  # a red noseband, well clear of the eye
    hat = {}                                                              # a santa hat on the poll, behind the ear: white trim, red cone flopping back, a bobble
    for y, (x0, x1) in {15: (41, 45), 14: (40, 45), 13: (39, 44), 12: (38, 43), 11: (37, 41), 10: (36, 39)}.items():
        for x in range(x0, x1 + 1):
            hat[(x, y)] = red[4] if x == x0 else red[3] if x < x0 + 3 else red[2] if x < x1 else red[1]
    for x in range(42, 46):
        hat[(x, 16)] = white[4]
    for x in range(41, 46):
        hat[(x, 17)] = white[3] if x > 41 else white[2]
    hat[(41, 16)] = white[3]
    bob = (0, 0, 1, 1, 1, 0, 0, 0)[f % 8]                                 # the bobble bounces
    hat[(35, 11 + bob)] = red[2]; hat[(35, 10 + bob)] = red[3]
    for dx, dy, t in ((0, 0, 4), (1, 0, 4), (2, 0, 3), (0, 1, 4), (1, 1, 3), (2, 1, 2), (0, 2, 3), (1, 2, 2), (2, 2, 2)):
        hat[(32 + dx, 11 + bob + dy)] = white[t]
    p.free(hat)
    def swag(x0, y0, x1, y1, sag, step=3):
        pts = []
        n = max(abs(x1 - x0), 1)
        for k in range(n + 1):
            t = k / n
            pts.append((round(x0 + (x1 - x0) * t), round(y0 + (y1 - y0) * t + sag * 4 * t * (1 - t))))
        return pts

    runs = [swag(44, 20, 36, 33, 0), swag(34, 32, 24, 32, 3), swag(24, 32, 14, 32, 3), swag(13, 32, 7, 43, 0),
            swag(31, 40, 23, 40, 3), swag(23, 40, 15, 40, 3)]
    i = 0
    for pts in runs:                                                      # the wire first, then a bulb every third pixel
        for x, y in pts:
            if p.body[y, x]:
                p.a[y, x] = wire
        for x, y in pts[1::3]:
            if p.a[y, x, 3] > 0:
                bulb(p, x, y, i, f)
            i += 1
    reins(p, (57, 26), (red[3], red[0]))
    tail = {(3, 40): red[2], (2, 41): red[3], (3, 41): white[3], (2, 42): white[4], (1, 43): red[3], (3, 43): white[3], (2, 44): red[2]}
    p.free(tail)                                                          # a red and white ribbon on the tail
    p.a[20:25, 51:57] = p.base[20:25, 51:57]                              # the eye is the approved pony's own, pixel for pixel (Jay: "make the eyes normal")
    return p.a


# ---------------------------------------------------------------- the same three sets on the pony facing WEST
def parade_w(f=0):
    p = Pony(west=True)
    purple = ramp((44, 14, 70), (116, 44, 160), (190, 120, 226))
    cream = ramp((120, 100, 80), (226, 210, 180), (255, 250, 232))
    m = p.cloth(TP([(13, 30), (31, 32), (33, 46), (27, 48), (14, 46)]), purple)
    p.edge(m, GOLD[3], "blr")
    for x in range(15, 33, 2):
        p.dot(*T(x, 47 + (1 if 20 < x < 30 else 0)), GOLD[4], True); p.dot(*T(x, 48 + (1 if 20 < x < 30 else 0)), GOLD[2], True)
    p.cloth(TP([(15, 34), (31, 36), (31, 38), (15, 36)]), cream)
    for x in (17, 21, 25, 29):
        p.dot(*T(x, 35 + (x - 15) // 8), GOLD[4], True)
    for x, y in ((19, 40), (24, 41), (29, 42)):
        cx, cy = T(x, y)
        p.dot(cx, cy, GOLD[4], True); p.dot(cx - 1, cy, GOLD[2], True); p.dot(cx + 1, cy, GOLD[2], True); p.dot(cx, cy - 1, GOLD[3], True); p.dot(cx, cy + 1, GOLD[1], True)
    m = p.cloth([(36, 39), (22, 43), (22, 47), (36, 44)], purple)        # breast collar, sloping down to the lowered chest
    p.edge(m, GOLD[3], "tb")
    for x, y in ((33, 41), (29, 43), (25, 44)):
        p.dot(x, y, GOLD[4], True)
    p.dot(28, 46, GOLD[4], True); p.dot(28, 47, GOLD[2], True)
    p.line([T(13, 33), T(7, 38)], purple[2]); p.line([T(13, 34), T(7, 39)], GOLD[2])
    p.line([(18, 28), (9, 33)], purple[3])                               # bridle: cheek strap, noseband, browband
    p.line([(7, 31), (7, 36)], GOLD[3])
    p.line([(6, 32), (6, 36)], GOLD[2])
    p.line([(18, 27), (14, 29)], GOLD[4])
    for x, y in ((22, 27), (25, 29), (28, 31), (31, 33)):                # gold rings plaited down the mane
        p.dot(x, y, GOLD[4]); p.dot(x, y + 1, GOLD[2])
    white = ramp((150, 150, 176), (226, 228, 240), (255, 255, 255))
    sway = (0, 0, 1, 1, 1, 0, 0, 0)[f % 8]
    plume = {(49, 13): GOLD[3], (50, 13): GOLD[2], (49, 12): white[2], (50, 12): white[3], (49, 11): white[3], (50, 11): white[4],
             (48, 10): white[2], (49, 10): white[4], (50, 10): white[3], (47, 9): white[1], (48, 9): white[3], (49, 9): white[4],
             (46, 9 + sway): white[1], (47, 8 + sway): white[2], (48, 8): white[3], (45, 10 + sway): white[0], (46, 10 + sway): white[1]}
    p.free({(20 + (50 - x), y + 9): c_ for (x, y), c_ in plume.items()})  # the plume on the poll, nodding back
    fx, fy = T(23, 30)
    flag(p, f % 8, x0=fx, y0=fy, top=9, back=1)
    return p.a


def barding_w(f=0):
    p = Pony(west=True)
    steel = ramp((40, 46, 66), (126, 138, 164), (236, 242, 250))
    blue = ramp((12, 22, 70), (40, 72, 170), (110, 150, 236))
    dark = steel[0]
    plates = np.zeros((64, 64), bool)
    m = p.cloth(TP([(21, 30), (32, 32), (33, 46), (22, 46)]), blue)
    p.edge(m, GOLD[3], "b")
    for x, y in ((25, 37), (29, 38)):
        cx, cy = T(x, y)
        p.dot(cx, cy, GOLD[4], True); p.dot(cx, cy + 1, GOLD[3], True); p.dot(cx, cy + 2, GOLD[2], True); p.dot(cx - 1, cy + 2, GOLD[2], True); p.dot(cx + 1, cy + 2, GOLD[2], True)
    m = p.cloth(TP([(5, 36), (13, 30), (21, 30), (22, 46), (8, 47)]) + [(61, 38)], steel)   # crupper plate over the quarters
    plates |= m
    p.edge(m, GOLD[2], "b"); p.edge(m, dark, "l")
    p.line([T(10, 33), T(12, 46)], dark); p.line([T(16, 31), T(17, 46)], dark)
    p.line([T(7, 41), T(21, 40)], dark)
    for x, y in ((8, 39), (14, 37), (19, 35), (9, 44), (14, 44), (19, 43)):
        p.dot(*T(x, y), steel[4], True)
    m = p.cloth([(34, 38), (22, 37), (20, 49), (33, 49)], steel, lift=2)  # peytral on the chest
    plates |= m
    p.edge(m, dark, "r"); p.edge(m, GOLD[2], "b")
    p.line([(33, 43), (21, 43)], dark)
    for x, y in ((30, 40), (27, 40), (24, 40), (30, 46), (27, 46), (24, 46)):
        p.dot(x, y, steel[4], True)
    for x, y in ((27, 43), (26, 43), (27, 44), (26, 44)):
        p.dot(x, y, blue[3], True)
    p.dot(28, 43, GOLD[3], True); p.dot(25, 44, GOLD[3], True); p.dot(27, 42, GOLD[4], True); p.dot(26, 45, GOLD[2], True)
    m = p.cloth([(21, 30), (27, 28), (34, 35), (33, 38), (23, 38)], steel, lift=2)   # neck plates, under the mane
    plates |= m
    p.edge(m, dark, "rb")
    p.line([(22, 33), (32, 36)], dark)
    for x, y in ((24, 32), (28, 34), (25, 36)):
        p.dot(x, y, GOLD[3], True)
    m = p.cloth([(17, 27), (11, 28), (3, 32), (4, 34), (10, 30), (17, 30)], steel, lift=2)   # the face plate
    plates |= m
    p.edge(m, dark, "b")
    p.a[30:33, 9:13] = p.base[30:33, 9:13]                               # the eye shows in its cut-out
    for x, y in ((15, 28), (7, 31)):
        p.dot(x, y, GOLD[3], True)
    p.free({(12, 26): steel[4], (11, 25): steel[4], (10, 24): steel[3]})   # a short spike on the brow
    f %= 8
    if f < 5:
        gx = 62 - f * 11
        for y, x in zip(*np.nonzero(plates & p.body)):
            d = (x - (y - 30) * 0.6) - gx
            cur = tuple(int(v) for v in p.a[y, x])
            if cur in steel and -2 <= d <= 1:
                p.a[y, x] = steel[min(steel.index(cur) + (2 if -1 <= d <= 0 else 1), len(steel) - 1)]
    return p.a


def festival_w(f=0):
    p = Pony(west=True)
    green = ramp((10, 60, 34), (40, 132, 70), (130, 210, 130))
    red = ramp((90, 10, 16), (200, 36, 40), (255, 130, 110))
    white = ramp((150, 150, 176), (226, 228, 240), (255, 255, 255))
    wire = c("123a22")
    m = p.cloth(TP([(14, 30), (31, 32), (32, 45), (27, 47), (15, 45)]), red)
    p.edge(m, white[3], "b")
    for y, x in zip(*np.nonzero(m)):
        if m[y + 1, x] and not m[y + 2, x]:
            p.a[y, x] = white[2]
    p.cloth([(36, 40), (22, 44), (22, 46), (36, 42)], green)             # a green collar with a gold bell
    p.dot(28, 45, GOLD[4], True); p.dot(28, 46, GOLD[3], True); p.dot(27, 46, GOLD[2], True)
    p.line([(6, 32), (6, 35)], red[2])                                   # a red noseband, clear of the eye
    hat = {}
    for y, (x0, x1) in {15: (41, 45), 14: (40, 45), 13: (39, 44), 12: (38, 43), 11: (37, 41), 10: (36, 39)}.items():
        for x in range(x0, x1 + 1):
            hat[(x, y)] = red[4] if x == x0 else red[3] if x < x0 + 3 else red[2] if x < x1 else red[1]
    for x in range(42, 46):
        hat[(x, 16)] = white[4]
    for x in range(41, 46):
        hat[(x, 17)] = white[3] if x > 41 else white[2]
    hat[(41, 16)] = white[3]
    bob = (0, 0, 1, 1, 1, 0, 0, 0)[f % 8]
    hat[(35, 11 + bob)] = red[2]; hat[(35, 10 + bob)] = red[3]
    for dx, dy, t in ((0, 0, 4), (1, 0, 4), (2, 0, 3), (0, 1, 4), (1, 1, 3), (2, 1, 2), (0, 2, 3), (1, 2, 2), (2, 2, 2)):
        hat[(32 + dx, 11 + bob + dy)] = white[t]
    p.free({(19 + (45 - x), y + 8): c_ for (x, y), c_ in hat.items()})    # the santa hat behind the ear, flopping back

    def swag(x0, y0, x1, y1, sag):
        n = max(abs(x1 - x0), 1)
        return [(round(x0 + (x1 - x0) * k / n), round(y0 + (y1 - y0) * k / n + sag * 4 * (k / n) * (1 - k / n))) for k in range(n + 1)]

    a_, b_, c2, d_ = T(34, 32), T(24, 32), T(14, 32), T(7, 43)
    runs = [swag(21, 28, 33, 35, 0), swag(*a_, *b_, 3), swag(*b_, *c2, 3), swag(c2[0] + 1, c2[1], d_[0], d_[1], 0),
            swag(*T(31, 40), *T(23, 40), 3), swag(*T(23, 40), *T(15, 40), 3)]
    i = 0
    for pts in runs:
        for x, y in pts:
            if p.body[y, x]:
                p.a[y, x] = wire
        for x, y in pts[1::3]:
            if p.a[y, x, 3] > 0:
                bulb(p, x, y, i, f)
            i += 1
    p.free({(60, 42): red[2], (61, 43): red[3], (60, 43): white[3], (61, 44): white[4], (62, 45): red[3], (60, 45): white[3], (61, 46): red[2]})
    p.a[30:33, 9:13] = p.base[30:33, 9:13]                               # the pony's own eye
    return p.a


WEST = {"parade": parade_w, "barding": barding_w, "festival": festival_w}


SETS = {"parade": ("Parade tack, the flag flying", parade, 110), "barding": ("War barding, a glint now and then", barding, 110),
        "festival": ("Midwinter lights", festival, 160)}

PONY = ROOT / "art" / "output" / "fell_pony_c" / "frames"
CUT = {"E": 48, "W": 50}                                       # the belly line, just under the lowest hem


def _png(path):
    return np.array(Image.open(path).convert("RGBA"))


def _fix(v, pic, tacked):
    """South and north are east and west turned about the diagonal, but the approved pony's south and north carry a
    few hand-set pixels of their own: keep those wherever the tack has not painted. pic is in the side-view's lay."""
    side = "E" if v == "S" else "W"
    own, turned = _png(PONY / f"{v}_0.png").transpose(1, 0, 2), _png(PONY / f"{side}_0.png")
    diff = (own != turned).any(-1) & ~tacked
    out = pic.copy()
    out[diff] = own[diff]
    return out


# The rider's hand point in each view (art/OUTFIT_RULES.md; west, south and north are provisional until his riding
# views are drawn: the Floors 1 and 2 session corrects them there and the reins follow), and where each set's bridle
# gives the reins off.
HANDS = {"E": HAND_E, "W": (27, 32), "S": (37, 31), "N": (37, 22)}
BITS = {"parade": {"W": (8, 35), "S": (26, 55), "N": (35, 8)}, "festival": {"W": (7, 35), "S": (26, 57), "N": (35, 7)},
        "barding": {"W": (6, 34), "S": (26, 56), "N": (34, 6)}}
REIN_COLS = {"parade": (GOLD[3], ramp((44, 14, 70), (116, 44, 160), (190, 120, 226))[1]),
             "festival": (ramp((90, 10, 16), (200, 36, 40), (255, 130, 110))[3], ramp((90, 10, 16), (200, 36, 40), (255, 130, 110))[0]),
             "barding": (ramp((12, 22, 70), (40, 72, 170), (110, 150, 236))[3], ramp((12, 22, 70), (40, 72, 170), (110, 150, 236))[0])}


def _close_neck(pic):
    """Jay, 2026-12-26, twice: "the south drawing still has a gap at the neck". Facing south the mane's crest stood
    clear of the back with a notch of empty pixels between them, so the neck looked hung on by its underside. First
    the crest's new edge is drawn (x 27 to 30); then, as the Floors session did on the bare pony (commit 8c5ce6ef,
    the same lines), every empty pixel behind that edge is filled with coat, darker along its top, and the old top
    outline of the back, now inside the neck, is turned to coat. Colours are read from the bare pony, never from
    tack. art/shop/holes.py fails any frame where ground still shows through the figure."""
    bare = _png(PONY / "S_0.png")
    dark, mane = tuple(bare[34, 27]), tuple(bare[36, 25])
    coat, shade, line = bare[38, 31].copy(), bare[37, 30].copy(), tuple(bare[35, 35])
    for x, top in {27: 33, 28: 32, 29: 31, 30: 30}.items():          # the new top edge, column by column
        for y in range(top, 37):
            if pic[y, x, 3] == 0 or tuple(pic[y, x]) == dark:
                pic[y, x] = dark if y == top else mane if y <= top + 2 else coat
    for y in range(30, 37):
        for x in range(28, 37):
            if pic[y, x, 3] == 0:
                pic[y, x] = shade if (y <= 31 or pic[y - 1, x, 3] == 0) else coat
    for y in range(33, 38):
        for x in range(31, 38):
            if tuple(pic[y, x]) == line and pic[y - 1, x, 3] and pic[y + 1, x, 3] and pic[y, x - 1, 3] and pic[y, x + 1, 3]:
                pic[y, x] = coat


# How the locked picture rises and falls through the stride, in pixels below its standing place. Measured on Tibia's
# horse (look 392; body_box match, 2026-12-26): east and south -1, 0, +1, 0 twice a stride; west and north +1, +2,
# +1, 0. Ours had only two levels (0, 1, 1, 1), which is what read as stiff (Jay: "the upper body looks weirdly
# stiff"). The same three-level cycle is given here, set so the body never has to leave the legs.
BOB = {"E": (0, 1, 2, 1, 0, 1, 2, 1), "W": (0, 1, 0, -1, 0, 1, 0, -1)}


def stand(key, v, f):
    """One standing frame of a tack set in any direction (frame f of its loop)."""
    side = "E" if v in "ES" else "W"
    REINS[0] = v == "E"
    pic = (SETS[key][1] if side == "E" else WEST[key])(f)
    REINS[0] = True
    if v == "E":
        return pic
    if v in "SN":
        bare = _png(BARE if side == "E" else BARE_W)
        pic = np.ascontiguousarray(_fix(v, pic, (pic != bare).any(-1)).transpose(1, 0, 2))
    if v == "S":
        _close_neck(pic)
    hand, bit = HANDS[v], BITS[key][v]                               # the reins of this view, drawn after the turn
    n = max(abs(bit[0] - hand[0]), abs(bit[1] - hand[1]))
    for d, col in ((0, REIN_COLS[key][0]), (1, REIN_COLS[key][1])):
        for k in range(n + 1):
            x, y = round(hand[0] + (bit[0] - hand[0]) * k / n), round(hand[1] + (bit[1] - hand[1]) * k / n)
            x, y = (x + d, y) if v in "SN" else (x, y + d)           # the second strap beside the first
            if pic[y, x, 3] > 0 or v == "W":
                pic[y, x] = col
    return pic


def loop_frames(key):
    return list(range(8)) if key != "barding" else [0, 1, 2, 3, 4, 7]


def _drop_loose(a, small=12):
    """A lifted hoof whose leg joins the body above the belly line is left as a loose bit once the locked picture
    covers that join (west and north, frame 7). Nothing is left hanging in the air: a loose bit under 12 px goes."""
    op = a[..., 3] > 0
    seen = np.zeros_like(op)
    for y0, x0 in zip(*np.nonzero(op)):
        if seen[y0, x0]:
            continue
        stack, comp = [(y0, x0)], []
        seen[y0, x0] = True
        while stack:
            y, x = stack.pop()
            comp.append((y, x))
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    yy, xx = y + dy, x + dx
                    if 0 <= yy < 64 and 0 <= xx < 64 and op[yy, xx] and not seen[yy, xx]:
                        seen[yy, xx] = True
                        stack.append((yy, xx))
        if len(comp) < small:
            for y, x in comp:
                a[y, x] = 0


def walk_frame(key, v, k, f):
    """Walk frame k (1 to 8) of a tack set in direction v, by the locked walk: everything from the belly line up is the
    standing picture (frame f of the tack's own loop) moved as one piece by whole pixels; only the legs come from the
    pony's approved walk frame. South and north are built in the side view's lay and turned."""
    import lockwalk as LW
    side = "E" if v in "ES" else "W"
    turn = v in "SN"
    cut = CUT[side]
    bare = _png(BARE if side == "E" else BARE_W)
    up = stand(key, v, f)
    step = _png(PONY / f"{v}_{k}.png")
    if turn:
        up, step = up.transpose(1, 0, 2), step.transpose(1, 0, 2)
        bare = _fix(v, bare, np.zeros((64, 64), bool))
    dx, dy0 = LW.H.match(bare, step, LW.body_box(bare, cut - 2))     # where the pony's own body is in this step: the legs hang from there
    dy = BOB[side][k - 1]                                            # where the locked picture goes: Tibia's rise and fall
    o = step.copy()
    o[:max(0, cut + dy0 + 1)] = 0
    for y in range(cut + dy + 1, cut + dy0 + 1):                     # the body is higher than the legs' tops: the legs reach up to it
        o[y] = step[cut + dy0 + 1]
    o[:max(0, cut + dy + 1)] = 0
    up = up.copy()
    up[cut + 1:] = 0
    ys, xs = np.nonzero(up[..., 3])
    ok = (ys + dy >= 0) & (ys + dy < 64) & (xs + dx >= 0) & (xs + dx < 64)
    o[ys[ok] + dy, xs[ok] + dx] = up[ys[ok], xs[ok]]
    _drop_loose(o)
    return np.ascontiguousarray(o.transpose(1, 0, 2) if turn else o), (int(dx), int(dy))


def views():
    """Every tack set in all four directions, standing and walking, with its own motion, plus the ghost check."""
    sys.path.insert(0, str(ROOT / "art" / "workbench"))
    import headsync as H
    import motion as M
    import types
    good = True
    for key in SETS:
        d = M.OUT / f"tack_{key}"
        lf = loop_frames(key)
        rest = lf[-1] if key == "barding" else 0
        for kind in ("stand", "walk"):
            four = []
            for i in range(len(lf) if kind == "stand" else 8):
                row = np.zeros((64, 4 * 70, 4), np.uint8)
                for j, v in enumerate("ESNW"):
                    if kind == "stand":
                        a = stand(key, v, lf[i])
                    else:
                        a, _ = walk_frame(key, v, i + 1, rest if key == "barding" else i)
                    (d / v).mkdir(exist_ok=True)
                    Image.fromarray(a).save(d / v / f"{kind}_{i:02d}.png")
                    row[:, j * 70:j * 70 + 64] = a
                four.append(row)
            ms = ([110] * 5 + [4000] if key == "barding" else SETS[key][2]) if kind == "stand" else 100
            M.film(four, d / f"film_four_{kind}.png", ms, z=3, title=f"Fell Pony tack, {SETS[key][0]}, {'standing' if kind == 'stand' else 'walking'}: east, south, north, west")
            if kind == "walk":
                M.strip(four, d / "sheet_four_walk.png", z=1, title=f"Fell Pony tack, {key}, walking: every frame")
        frozen = types.SimpleNamespace(frames={v: [stand(key, v, rest)] + [walk_frame(key, v, k, rest)[0] for k in range(1, 9)] for v in "NESW"})
        lines, ok = H.ghosts(frozen, {"E": CUT["E"], "S": CUT["E"], "W": CUT["W"], "N": CUT["W"]})   # with the tack's own motion held still,
        print(key, *lines, sep="\n")                                                                # so only the lock is judged
        good &= ok
    return good


if __name__ == "__main__":
    if sys.argv[1:] == ["views"]:
        sys.exit(0 if views() else 1)
    import motion as M
    for key, (title, fn, ms) in SETS.items():
        if len(sys.argv) > 1 and key not in sys.argv[1:]:
            continue
        frames = [fn(f) for f in range(8)]
        if key == "barding":            # the glint crosses in five frames, then ONE still frame is held: 15 to 20 seconds in the game
            frames, ms = frames[:5] + [fn(7)], [ms] * 5 + [4000]      # (shortened to 4 seconds in this picture)
        d = M.write(f"tack_{key}", frames, f"Fell Pony tack: {title}", ms)
        Image.fromarray(frames[0]).save(d / "E_0.png")
        print("wrote", d)
