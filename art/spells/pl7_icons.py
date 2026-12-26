#!/usr/bin/env python3
"""PL7: the icons of SP2's seven new spells, finished in the manner of the game's own spell icons.

The lead's judgement of the three sketch directions (2026-12-22): all three were flat emblems on a flat field, which
beside the game's icons read as imported from another game. The game's spell icons are a full square of moving
element light (a swirl of four or five tones, darker to the corners) with one outlined, shaded thing on it and a few
white glints. So the best IDEA of each spell is kept and redrawn that way:

  Crescent Cut   A  one steel half-moon sweep with a red inner edge        (on steel-grey wind)
  Earthsplitter  B  the ground torn open bottom to top, molten inside       (on brown rock)
  Tremor Stomp   A  the ground breaking in plates under a foot coming down    (on dust; redrawn 2026-12-23)
  Lance Shot     A  one long golden arrow corner to corner, a bright trail  (on Ranger green)
  Cinder Burst   A  cinders flying out from a violet core                   (on ember red)
  Static Field   A  yellow-white forks standing on a lit round of ground   (on storm-dark violet; redrawn 2026-12-23)
  Springtide     A  a ring of spring water rising round a sprouting leaf    (on frost blue)

  python art/spells/pl7_icons.py            # icons -> art/output/spells/spell_<name>.png, sheets -> .local/review/spells_pl7/

Our own drawing only: no pixel or colour is read from the game's sheet (the review sheet shows the stock icons
beside ours for the lead's eye, and stays under .local/).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "sketches"))
from sketchkit import ROOT, R, Sketch, bez, bres, circle, _hash  # noqa: E402

N = 32
OUT = ROOT / "art" / "output" / "spells"
REVIEW = ROOT / ".local" / "review" / "spells_pl7"
OUTLINE = (18, 14, 18)


# ------------------------------------------------------------------------------------------------ the element field
def _noise(x, y, seed):
    """Smooth value noise at any point."""
    xi, yi = math.floor(x), math.floor(y)
    fx, fy = x - xi, y - yi
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b = _hash(xi + seed * 131, yi), _hash(xi + 1 + seed * 131, yi)
    c, d = _hash(xi + seed * 131, yi + 1), _hash(xi + 1 + seed * 131, yi + 1)
    return (a + (b - a) * fx) * (1 - fy) + (c + (d - c) * fx) * fy


def field(tones, seed, centre=(16, 16), arms=3, twist=2.2, rough=0.9, glow=0.55, vignette=0.5, flow=None):
    """A square of moving light: `arms` spiral arms round `centre` broken up by noise, bright at the centre and dark
    at the corners, in the given tones (dark to light). flow=(dx, dy): streaks along that direction instead."""
    v = np.zeros((N, N))
    for y in range(N):
        for x in range(N):
            dx, dy = x + 0.5 - centre[0], y + 0.5 - centre[1]
            r = math.hypot(dx, dy)
            n = _noise(x / 5.0, y / 5.0, seed) + 0.5 * _noise(x / 2.3, y / 2.3, seed + 7)
            if flow:
                along = (dx * flow[0] + dy * flow[1])
                across = (-dx * flow[1] + dy * flow[0])
                w = math.sin(across * 0.75 + along * 0.12 + rough * 3.0 * n)
            else:
                w = math.sin(arms * math.atan2(dy, dx) + twist * math.log(r + 1.5) + rough * 3.0 * n)
            val = 0.5 + 0.34 * w + 0.16 * (n - 0.75)
            val += glow * max(0.0, 1 - r / 15.0) ** 1.5
            val -= vignette * (r / 22.0) ** 2
            v[y, x] = val
    return v


def paint(v, tones, seed=0):
    """Tone values 0..1 into the tones, with a one-pixel checker on the steps so bands melt like the game's."""
    k = len(tones)
    img = np.zeros((N, N, 3), np.uint8)
    for y in range(N):
        for x in range(N):
            t = min(max(v[y, x], 0.0), 0.999) * k
            lo = int(t)
            f = t - lo
            if f > 0.72 and lo + 1 < k and (x + y) % 2 == 0:
                lo += 1
            elif f < 0.22 and lo > 0 and (x + y) % 2 == 1 and _hash(x * 7 + seed, y * 3) > 0.5:
                lo -= 1
            img[y, x] = tones[lo]
    return img


class Icon:
    def __init__(self, v, tones, seed=0):
        self.v, self.tones, self.seed = v.copy(), tones, seed
        self.layers = []            # RGBA images laid over the field in order

    def light(self, pts, power=0.5, radius=4.0):
        """Brighten the field round points (the glow under something bright)."""
        for y in range(N):
            for x in range(N):
                d = min(math.hypot(x + 0.5 - px, y + 0.5 - py) for px, py in pts)
                if d < radius:
                    self.v[y, x] += power * (1 - d / radius) ** 1.4
        return self

    def shade(self, pts, power=0.4, radius=3.0):
        return self.light(pts, -power, radius)

    def over(self, sketch, outline=True, colour=OUTLINE):
        im = np.asarray(sketch.render(outline=False)).copy()
        if outline:
            solid = im[..., 3] > 0
            pad = np.pad(solid, 1)
            near = pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:]
            edge = near & ~solid
            im[edge, :3] = colour
            im[edge, 3] = 255
        self.layers.append(Image.fromarray(im, "RGBA"))
        return self

    def dots(self, pts, colour):
        im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
        for x, y in pts:
            if 0 <= x < N and 0 <= y < N:
                im.putpixel((int(x), int(y)), tuple(colour) + (255,))
        self.layers.append(im)
        return self

    def glint(self, x, y, colour=(255, 255, 255), arm=1, soft=None):
        """A star glint: a bright pixel with short arms, as the game's icons carry."""
        soft = soft or tuple((c + 255) // 2 for c in colour)
        pts = [(x + d, y) for d in range(-arm, arm + 1)] + [(x, y + d) for d in range(-arm, arm + 1)]
        self.dots(pts, soft)
        return self.dots([(x, y)], colour)

    def render(self):
        base = Image.fromarray(paint(self.v, self.tones, self.seed), "RGB").convert("RGBA")
        for im in self.layers:
            base.alpha_composite(im)
        return base.convert("RGB")


# ------------------------------------------------------------------------------------------------ colours (ours)
def T(*stops, n=6):
    """n tones through the given colours, dark to light."""
    out = []
    for i in range(n):
        x = i / (n - 1) * (len(stops) - 1)
        k = min(int(x), len(stops) - 2)
        f = x - k
        out.append(tuple(round(stops[k][c] + (stops[k + 1][c] - stops[k][c]) * f) for c in range(3)))
    return out


F_STEEL = T((20, 24, 34), (58, 66, 84), (120, 132, 152), (206, 216, 230))
F_ROCK = T((30, 20, 14), (78, 54, 36), (138, 102, 68), (206, 172, 124))
F_DUST = T((34, 26, 22), (92, 70, 54), (160, 128, 96), (226, 200, 160))
F_GREEN = T((4, 26, 14), (14, 74, 40), (52, 142, 70), (170, 226, 130))
F_EMBER = T((44, 6, 4), (134, 22, 8), (226, 84, 16), (255, 196, 88))
F_VIOLET = T((22, 6, 44), (70, 22, 118), (138, 66, 200), (224, 176, 255))
F_FROST = T((6, 26, 62), (22, 78, 142), (74, 150, 214), (198, 236, 255))

STEEL = R((34, 40, 54), (250, 252, 255), (150, 164, 186))
RED = R((52, 4, 6), (255, 150, 120), (190, 26, 26))
ROCK = R((34, 24, 16), (214, 182, 138), (120, 90, 62))
HOT = R((120, 16, 0), (255, 248, 190), (250, 128, 24))
GOLD = R((92, 56, 4), (255, 252, 204), (236, 184, 52))
WOOD = R((44, 24, 10), (206, 156, 96), (124, 78, 40))
LEAF = R((10, 54, 20), (206, 252, 160), (70, 168, 70))
VIOLET = R((30, 8, 60), (236, 196, 255), (128, 60, 190))
SPARK = R((140, 100, 220), (255, 255, 255), (228, 212, 255))
WATER = R((12, 56, 104), (238, 252, 255), (96, 184, 232))
EMBER = R((130, 20, 0), (255, 250, 196), (255, 140, 24))

ICONS = {}


def icon(name):
    def deco(fn):
        ICONS[name] = fn
        return fn
    return deco


# ------------------------------------------------------------------------------------------------ the seven
@icon("crescent_cut")
def _():
    ic = Icon(field(F_STEEL, 3, centre=(22, 24), arms=2, twist=3.4, rough=0.8, glow=0.4, vignette=0.42), F_STEEL, 3)
    outer = circle(21, 22, 17.0, 30, 168, 296)          # a slash seen as it ends: thick in the middle, a point at each end
    inner = circle(24.5, 25.5, 16.6, 30, 178, 284)
    ic.light(circle(23, 24, 13.5, 14, 185, 280), 0.28, 4.5)
    wake = circle(24.5, 25.5, 16.4, 24, 184, 278) + circle(28.5, 29.5, 17.2, 24, 192, 268)[::-1]   # the red the cut leaves in its hollow
    ic.over(Sketch().poly(wake, RED, lo=2, hi=7), outline=False)
    ic.over(Sketch().poly(outer + inner[::-1], STEEL, lo=3, hi=7))
    edge = [(round(x), round(y)) for x, y in circle(21.6, 22.6, 16.6, 40, 186, 268)]
    ic.dots(edge, (255, 255, 255))
    ic.glint(27, 6).glint(4, 26, arm=0)
    ic.dots([(29, 14), (12, 29), (3, 4), (20, 30)], (226, 232, 244))
    return ic.render()


@icon("earthsplitter")
def _():
    rift = [(13.5, 32), (19.5, 32), (18.5, 25), (22, 17.5), (17.5, 9), (20, 0), (15, 0), (12.5, 8.5), (16.5, 17), (11.5, 24.5)]
    core = [(16.5, 31), (15.5, 25), (19, 17.5), (15.2, 9), (17.4, 1)]
    ic = Icon(field(F_ROCK, 11, centre=(16, 16), arms=4, twist=0.6, rough=1.5, glow=0.0, vignette=0.4), F_ROCK, 11)
    ic.light(core, 0.42, 6.0)
    ic.over(Sketch().poly(rift, HOT, lo=3, hi=6), colour=(40, 10, 4))
    ic.over(Sketch().line(core, (1.3, 0.9), HOT, tone=7, thresh=0.3), outline=False)
    for p in ([(12, 24), (7, 22), (3, 24)], [(22, 17), (27, 19), (31, 17)], [(13, 8), (8, 6), (5, 2)], [(19, 26), (25, 28), (28, 32)]):
        ic.over(Sketch().line(p, 0.8, ROCK, tone=0, thresh=0.3), outline=False)
    for x, y, r in ((6, 11, 2.3), (27, 8, 2.0), (26, 24, 2.4), (6, 28, 1.7)):
        ic.over(Sketch().poly([(x - r, y + 0.4), (x - 0.4, y - r), (x + r, y - 0.6), (x + r * 0.5, y + r * 0.9), (x - r * 0.5, y + r)], ROCK, lo=3, hi=7))
    ic.dots([(10, 15), (23, 12), (21, 4), (10, 30)], (255, 214, 120))
    ic.glint(18, 18, colour=(255, 255, 230), arm=1, soft=(255, 226, 150))
    return ic.render()


@icon("tremor_stomp")
def _():
    # the lead, 2026-12-23: "the boot reads as an item, show the ground breaking under a foot". So the ground is the
    # picture: plates of it tilting up round the point of impact with light in the cracks, and only a shin and foot
    # coming down into the frame from the top.
    hit = (15, 17)
    ic = Icon(field(F_DUST, 5, centre=hit, arms=0, twist=0.0, rough=1.3, glow=0.3, vignette=0.5), F_DUST, 5)
    ic.light([hit, (15, 20)], 0.55, 9.0)
    cracks = ([hit, (8, 19), (4, 17), (0, 19)], [hit, (22, 19), (27, 17), (32, 19)], [hit, (10, 24), (5, 27), (3, 32)],
              [hit, (21, 24), (25, 27), (28, 32)], [hit, (15, 24), (17, 28), (15, 32)])
    for c in cracks:
        ic.over(Sketch().line(c, (2.6, 1.0), HOT, lo=3, hi=7, thresh=0.3), colour=(46, 14, 4))
    for pts in ([(1, 21), (7, 20.5), (9, 23), (4.5, 26.5), (0.5, 26)], [(31, 21), (24, 20.5), (22.5, 23), (26, 26.5), (31.5, 26)],
                [(7, 27), (12, 24.5), (15, 28.5), (12.5, 31.5), (5.5, 31.5)], [(19, 26), (23.5, 27.5), (25.5, 31.5), (18, 31.5), (17.5, 29)]):
        ic.over(Sketch().poly(pts, ROCK, lo=2, hi=7))                                             # plates tilted up
    foot = [(18, -1), (25.5, -1), (23.5, 9), (24, 16), (6.5, 16), (6, 13.5), (10, 11), (16.5, 9.5)]   # shin from the top right, toe to the left
    s = Sketch().poly(foot, STEEL, lo=1, hi=6)
    s.poly([(6.5, 14.4), (24, 14.4), (24, 16), (6.5, 16)], STEEL, lo=0, hi=2)                     # the sole, in shadow
    s.poly([(17.2, 5.2), (24.4, 5.2), (23.8, 8), (16.8, 8)], RED, lo=3, hi=6)                     # the Vanguard's red band
    ic.over(s)
    ic.dots([(20, 0), (20, 1), (20, 2), (20, 3), (11, 12), (12, 12), (13, 11)], (236, 242, 255))
    for x, y in ((3, 9), (28, 11), (6, 4), (30, 5)):                                              # stones thrown up
        ic.over(Sketch().ell(x, y, 1.5, 1.3, ROCK, lo=3, hi=7))
    ic.dots([(1, 3), (12, 2), (28, 15), (2, 14)], (250, 236, 200))
    ic.glint(15, 21, colour=(255, 255, 230), arm=1, soft=(255, 226, 150)).glint(27, 18, colour=(255, 255, 230), arm=0)
    return ic.render()


@icon("lance_shot")
def _():
    ic = Icon(field(F_GREEN, 9, centre=(22, 10), flow=(0.72, -0.69), rough=0.8, glow=0.35, vignette=0.45), F_GREEN, 9)
    shaft = [(3.5, 28.5), (25.5, 6.5)]
    ic.light([(4 + i, 28 - i) for i in range(0, 22, 2)], 0.5, 4.5)
    ic.over(Sketch().line([(0.5, 31.5), (9, 23)], (2.4, 0.8), GOLD, tone=5, thresh=0.35), outline=False)      # the trail
    s = Sketch().line(shaft, 1.5, GOLD, lo=3, hi=7)
    s.poly([(22, 5.5), (30.5, 1.5), (26.5, 10)], STEEL, lo=3, hi=7)                                  # the head
    s.poly([(3, 24.5), (7.5, 24.5), (5, 27)], LEAF, lo=2, hi=6)                                     # fletching
    s.poly([(7.5, 29), (7.5, 24.5), (5, 27)], LEAF, lo=1, hi=4)
    ic.over(s)
    ic.glint(28, 4).glint(15, 9, arm=0).glint(24, 20, arm=0)
    ic.dots([(9, 15), (20, 24), (27, 13)], (226, 255, 190))
    return ic.render()


@icon("cinder_burst")
def _():
    ic = Icon(field(F_EMBER, 2, centre=(16, 16), arms=5, twist=1.6, rough=1.0, glow=0.5, vignette=0.6), F_EMBER, 2)
    for i in range(9):
        a = math.radians(i * 40 + 12)
        r0, r1 = 5.5, (13.5 if i % 2 else 11.0)
        p0 = (16 + r0 * math.cos(a), 16 + r0 * math.sin(a))
        p1 = (16 + r1 * math.cos(a), 16 + r1 * math.sin(a))
        ic.over(Sketch().line([p0, p1], (1.9, 0.6), EMBER, lo=4, hi=7), outline=False)
        cx, cy = 16 + (r1 + 1.6) * math.cos(a), 16 + (r1 + 1.6) * math.sin(a)
        ic.over(Sketch().ell(cx, cy, 1.25, 1.25, EMBER, lo=5, hi=7), colour=(96, 14, 2))
    ic.over(Sketch().ell(16, 16, 5.2, 5.2, VIOLET, lo=2, hi=7), colour=(34, 6, 40))
    ic.over(Sketch().ell(15.2, 15.0, 2.2, 2.2, SPARK, lo=5, hi=7), outline=False)
    ic.glint(14, 14).dots([(3, 3), (28, 5), (4, 27), (27, 28)], (255, 236, 150))
    return ic.render()


@icon("static_field")
def _():
    # the lead, 2026-12-23: "the bolt is lost in the purple". The field is now storm-dark and the forks are thick,
    # yellow-white and outlined like any other object on the game's icons, standing on a lit patch of ground.
    dark = T((8, 2, 20), (30, 8, 62), (70, 26, 124), (142, 82, 206))
    ic = Icon(field(dark, 6, centre=(16, 22), arms=3, twist=2.2, rough=0.9, glow=0.2, vignette=0.6), dark, 6)
    ground = [(16 + 14.5 * math.cos(math.radians(a)), 25.5 + 5.2 * math.sin(math.radians(a))) for a in range(0, 360, 15)]
    ic.over(Sketch().poly(ground, VIOLET, lo=1, hi=4), colour=(10, 2, 24))
    inner = [(16 + 10.5 * math.cos(math.radians(a)), 25.5 + 3.4 * math.sin(math.radians(a))) for a in range(0, 360, 15)]
    ic.over(Sketch().poly(inner, VIOLET, lo=4, hi=7), outline=False)
    bolt = R((150, 96, 10), (255, 255, 255), (255, 236, 130))
    forks = ([(6, 25), (8.5, 19), (4.5, 16.5), (6, 10)], [(16, 26.5), (19.5, 16), (13.5, 12.5), (18, 0)],
             [(26, 25), (23.5, 19.5), (27.5, 17), (26, 11)])
    for f in forks:
        ic.over(Sketch().line(f, (2.3, 1.2), bolt, lo=5, hi=7, thresh=0.3), colour=(10, 2, 24))
    for f in forks:                                                                # the white heart of each fork
        pix = []
        for a, b in zip(f, f[1:]):
            pix += bres((round(a[0]), round(a[1])), (round(b[0]), round(b[1])))
        ic.dots([q for q in pix if q[1] < 25], (255, 255, 255))
    for x, y in ((6, 25), (16, 26), (26, 25)):                                     # where each one bites the ground
        ic.glint(x, y, colour=(255, 255, 255), arm=1, soft=(255, 236, 130))
    ic.dots([(10, 6), (28, 3), (2, 12), (13, 30), (20, 30), (24, 6)], (255, 236, 130))
    ic.glint(27, 7, arm=0).glint(4, 4, arm=0)
    return ic.render()


@icon("springtide")
def _():
    ic = Icon(field(F_FROST, 4, centre=(16, 14), arms=3, twist=2.0, rough=0.9, glow=0.65, vignette=0.5), F_FROST, 4)
    edge = (8, 36, 84)
    back = [(16 + 12 * math.cos(math.radians(a)), 23 + 4.6 * math.sin(math.radians(a))) for a in range(180, 361, 10)]
    ic.over(Sketch().line(back, 1.4, WATER, lo=2, hi=4, thresh=0.3), colour=edge)
    for x, h in ((4.5, 8), (8.5, 12), (23.5, 12), (27.5, 8)):                     # the water standing up, behind
        ic.over(Sketch().line([(x, 23), (x + (16 - x) * 0.12, 23 - h)], (2.8, 1.0), WATER, lo=3, hi=7), colour=edge)
    s = Sketch().line([(16, 26.5), (16, 16)], 1.2, LEAF, lo=2, hi=5)
    left = bez((16, 16.5), (8.5, 17.5), (7.5, 10.5), 10) + bez((7.5, 10.5), (13.5, 9.5), (16, 16.5), 10)
    right = bez((16, 15.5), (23.5, 15.5), (24.5, 7.5), 10) + bez((24.5, 7.5), (17.5, 8), (16, 15.5), 10)
    s.poly(left, LEAF, lo=3, hi=7)
    s.poly(right, LEAF, lo=2, hi=6)
    ic.over(s, colour=(6, 34, 14))
    ic.dots(bres((15, 16), (9, 12)) + bres((17, 15), (23, 9)), (24, 96, 36))        # the leaves' midribs
    front = [(16 + 12 * math.cos(math.radians(a)), 23 + 4.6 * math.sin(math.radians(a))) for a in range(0, 181, 10)]
    ic.over(Sketch().line(front, 2.2, WATER, lo=3, hi=7), colour=edge)
    ic.dots([(7, 26), (8, 27), (12, 28), (20, 28), (24, 27)], (255, 255, 255))
    for x, y in ((3, 7), (29, 6), (16, 3)):                                        # drops thrown high
        ic.over(Sketch().ell(x, y, 1.2, 1.5, WATER, lo=4, hi=7), colour=edge)
    ic.glint(21, 4, arm=0).glint(9, 5, arm=0)
    return ic.render()


# ------------------------------------------------------------------------------------------------ sheets
STOCK_NOW = {"elemental_chaos": 48, "crescent_cut": 24, "earthsplitter": 24, "tremor_stomp": 24, "lance_shot": 24, "cinder_burst": 43,
             "static_field": 40, "springtide": 8}
NEIGHBOURS = {"elemental_chaos": (48, 49, 51), "crescent_cut": (17, 18, 19), "earthsplitter": (24, 16, 34), "tremor_stomp": (23, 22, 24),
              "lance_shot": (103, 105, 120), "cinder_burst": (25, 26, 43), "static_field": (39, 40, 50),
              "springtide": (8, 1, 31)}


@icon("elemental_chaos")                                    # SP3, 2026-12-25: fire, ice and lightning in one swirl
def _():
    fire, ice, bolt = T((60, 6, 2), (196, 50, 8), (252, 150, 32)), T((6, 26, 74), (30, 112, 192), (150, 222, 250)), T((24, 6, 58), (98, 38, 190), (206, 160, 255))
    v = field(fire, 21, arms=3, twist=3.0, rough=0.5, glow=0.5, vignette=0.4)
    ic = Icon(v, fire, 21)
    sides = [paint(v, t, 21) for t in (fire, ice, bolt)]
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    for y in range(N):
        for x in range(N):
            r = math.hypot(x - 15.5, y - 15.5)
            a = (math.degrees(math.atan2(y - 15.5, x - 15.5)) + 90 + r * 5) % 360
            im.putpixel((x, y), tuple(int(c) for c in sides[int(a // 120)][y, x]) + (255,))
    ic.layers.append(im)
    # one white star where the three meet, its points long and short, outlined like the things on the game's icons
    for rad, col in ((9.6, (255, 236, 150)), (6.6, (255, 255, 255))):
        q = Image.new("L", (N * 6, N * 6), 0)
        pts = []
        for k in range(12):
            d = (rad if k % 4 == 0 else rad * 0.72) if k % 2 == 0 else rad * 0.36
            pts.append((96 + d * 6 * math.cos(math.radians(k * 30 - 90)), 96 + d * 6 * math.sin(math.radians(k * 30 - 90))))
        ImageDraw.Draw(q).polygon(pts, fill=255)
        m = np.asarray(q, float).reshape(N, 6, N, 6).mean(axis=(1, 3)) > 120
        lay = np.zeros((N, N, 4), np.uint8)
        if rad > 9:
            e = np.pad(m, 1)
            e = (e[:-2, 1:-1] | e[2:, 1:-1] | e[1:-1, :-2] | e[1:-1, 2:]) & ~m
            lay[e] = OUTLINE + (255,)
        lay[m] = col + (255,)
        ic.layers.append(Image.fromarray(lay, "RGBA"))
    ic.dots([(5, 9), (8, 25), (26, 8)], (255, 255, 255)).dots([(24, 25), (4, 18)], (190, 236, 255))
    return ic.render()


def stock(i):
    f = ROOT / ".local" / "client" / "data" / "images" / "game" / "spells" / "spell-icons-32x32.png"
    return Image.open(f).convert("RGB").crop((i * 32, 0, i * 32 + 32, 32)) if f.exists() else None


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    REVIEW.mkdir(parents=True, exist_ok=True)
    made = {}
    for name, fn in ICONS.items():
        made[name] = fn()
        made[name].save(OUT / f"spell_{name}.png")
    z, pad = 5, 10
    sheet = Image.new("RGB", (pad + 150 + (32 * z + pad) * 5 + 60, pad + len(made) * (32 * z + 46)), (150, 150, 150))
    d = ImageDraw.Draw(sheet)
    for r, (name, im) in enumerate(made.items()):
        y = pad + r * (32 * z + 46)
        d.text((pad, y + 4), name.replace("_", " ").title(), fill=(20, 20, 40))
        d.text((pad, y + 20), "ours, 5x and real size", fill=(60, 60, 60))
        sheet.paste(im.resize((32 * z, 32 * z), Image.NEAREST), (pad + 150, y))
        sheet.paste(im, (pad + 100, y + 60))
        x = pad + 150 + 32 * z + pad + 30
        d.text((x, y + 32 * z + 2), "the game's icons of the same kind (stock; first = used today)", fill=(90, 40, 40))
        for k, i in enumerate((STOCK_NOW[name],) + NEIGHBOURS[name]):
            st = stock(i)
            if st:
                sheet.paste(st.resize((32 * z, 32 * z), Image.NEAREST), (x + k * (32 * z + pad), y))
    sheet.save(REVIEW / "pl7_icons_finished_lead.png")
    # a strip as the action bar shows them: ours between stock neighbours, real size and 2x
    strip = Image.new("RGB", (pad * 2 + 34 * 21, 34 * 2 + pad * 3 + 68), (60, 60, 60))
    seq = []
    for name in made:
        seq += [stock(NEIGHBOURS[name][0]), made[name], stock(NEIGHBOURS[name][1])]
    for k, im in enumerate(seq):
        if im:
            strip.paste(im, (pad + k * 34, pad))
    big = strip.crop((pad, pad, pad + 34 * 21, pad + 32)).resize((34 * 21 * 2, 64), Image.NEAREST)
    wide = Image.new("RGB", (pad * 2 + 34 * 21 * 2, pad * 3 + 32 + 64), (60, 60, 60))
    wide.paste(strip.crop((pad, pad, pad + 34 * 21, pad + 32)), (pad, pad))
    wide.paste(big, (pad, pad * 2 + 32))
    wide.save(REVIEW / "pl7_icons_in_a_row_lead.png")
    print(f"pl7 icons: {len(made)} made -> {OUT} ; sheets -> {REVIEW}")


if __name__ == "__main__":
    main()
