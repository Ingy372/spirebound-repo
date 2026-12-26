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


def flag(p, f, x0=23, y0=30, top=7):
    """A pennant on a pole behind the saddle, streaming back off the pony and waving: the wave runs along the cloth
    and grows toward the free end (frame f of 8)."""
    pix = {}
    purple = ramp((44, 14, 70), (116, 44, 160), (190, 120, 226))
    for y in range(top, y0 + 1):                                        # the pole, leaning a little back
        x = x0 - (y0 - y) // 12
        pix[(x, y)] = c("8a6a3a") if y > top + 1 else GOLD[4]
    pix[(x0 - (y0 - top) // 12, top - 1)] = GOLD[4]
    px = x0 - (y0 - top) // 12 - 1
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
            pix[(px - k, top + 1 + dy + j)] = col
    p.free(pix)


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
    tail = {(3, 40): red[2], (2, 41): red[3], (3, 41): white[3], (2, 42): white[4], (1, 43): red[3], (3, 43): white[3], (2, 44): red[2]}
    p.free(tail)                                                          # a red and white ribbon on the tail
    p.a[20:25, 51:57] = p.base[20:25, 51:57]                              # the eye is the approved pony's own, pixel for pixel (Jay: "make the eyes normal")
    return p.a


SETS = {"parade": ("Parade tack, the flag flying", parade, 110), "barding": ("War barding, a glint now and then", barding, 110),
        "festival": ("Midwinter lights", festival, 160)}

def walk_east(cut=48):
    """The three tack sets on the WALKING pony, facing east, by the locked walk (art/workbench/lockwalk.py): everything
    from the belly line up (the pony's head, neck and body with its tack and the tack's own motion) is the standing
    picture moved as one piece; only the legs come from the pony's approved walk frames. The belly line is taken at
    row 48, just under the lowest hem of any of the three."""
    sys.path.insert(0, str(ROOT / "art" / "workbench"))
    import lockwalk as LW
    import motion as M
    pony = ROOT / "art" / "output" / "fell_pony_c" / "frames"
    out = []
    for key, n in (("parade", 8), ("festival", 8), ("barding", 6)):
        d = M.OUT / f"tack_{key}"
        frames, moves = [], []
        for k in range(8):
            stand = np.array(Image.open(d / ("f_05.png" if key == "barding" else f"f_{k % n:02d}.png")).convert("RGBA"))   # the barding's glint rests while it walks
            step = np.array(Image.open(pony / f"E_{k + 1}.png").convert("RGBA"))
            bare = np.array(Image.open(BARE).convert("RGBA"))
            dx, dy = LW.H.match(bare, step, LW.body_box(bare, 46))      # where the pony's body is in this step, read from the bare pony
            o = step.copy()
            o[:max(0, cut + dy + 1)] = 0
            up = stand.copy()
            up[cut + 1:] = 0
            ys, xs = np.nonzero(up[..., 3])
            ok = (ys + dy >= 0) & (ys + dy < 64) & (xs + dx >= 0) & (xs + dx < 64)
            o[ys[ok] + dy, xs[ok] + dx] = up[ys[ok], xs[ok]]
            frames.append(o)
            moves.append((int(dx), int(dy)))
        (d / "walk_E").mkdir(exist_ok=True)
        for i, a in enumerate(frames):
            Image.fromarray(a).save(d / "walk_E" / f"f_{i:02d}.png")
        M.film(frames, d / "film_walk.png", 100, title=f"Fell Pony tack, walking east: {key}")
        M.strip(frames, d / "sheet_walk.png", title=f"Fell Pony tack, walking east: {key}")
        print(key, "walking east: the locked picture rides by", moves)
        out.append(d)
    return out


if __name__ == "__main__":
    if sys.argv[1:] == ["walk"]:
        walk_east()
        sys.exit(0)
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
