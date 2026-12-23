#!/usr/bin/env python3
"""HL9: three rough sketch directions (A, B, C) for each Floor 2 creature that has no look of its own yet.

  python art/sketches/hl9_sketches.py              # every sheet -> .local/review/hl9/sketch/
  python art/sketches/hl9_sketches.py aurochs      # one creature

Sketch stage only (CLAUDE.md "Sketch first", art/JAY_SAID.md "The order of work"): shape, colour and idea, south and
east at 3x and at game size, on plain grey. Jay picks one direction per creature through the lead; only the pick is
finished (key standing frame by a Fable session), and nothing here is installed.

How (the rules of 2026-12-20/21): a four-legged creature is built on a Tibia base's own frames as a new animal, not a
recolour, and drawn the way Tibia draws that view. So each sketch starts from the base's east standing frame: the base
is recoloured into our ramps by its own light, the parts our animal does not have are cut away, and the new parts
(heads, horns, crowns, crests, fleece) are blocked in by hand on top. South is the east sketch turned about the
diagonal, as the base's own south is (checked with `construct.py poses`). The two humanoids are sketched on our own
approved class bodies instead (Vanguard, Ranger), both views from their own frames.

Every sheet holds Tibia pixels, so it stays under .local/ and is never committed. Two sheets per creature:
  <name>_sketches.png   the three directions, east and south, 3x and 1x, each with its idea in a line
  <name>_lead.png       the same with the Tibia base and the camera block underlay beside them, for the lead
"""
from __future__ import annotations

import colorsys
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "art" / "workbench"))
import construct as C  # noqa: E402

OUT = ROOT / ".local" / "review" / "hl9" / "sketch"
GREY = (128, 128, 128, 255)
INK = (20, 20, 20, 255)
LINE = (24, 16, 12)
SS = 4


# ------------------------------------------------------------------ colour
def ramp(dark, mid, light, n=8):
    pts = [np.array(dark, float), np.array(mid, float), np.array(light, float)]
    out = []
    for i in range(n):
        t = i / (n - 1) * 2
        a, b = (pts[0], pts[1]) if t <= 1 else (pts[1], pts[2])
        f = t if t <= 1 else t - 1
        out.append(tuple(int(v) for v in a * (1 - f) + b * f))
    return out


def hsv(rgb):
    return colorsys.rgb_to_hsv(*(np.array(rgb[:3]) / 255.0))


def lum(rgb):
    return 0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]


def recolour(img, classes, keep_dark=40):
    """classes: [(name, test(rgb)->bool, ramp)]; each class's pixels mapped by their own light onto its ramp."""
    a = img.copy()
    op = a[..., 3] > 0
    ys, xs = np.nonzero(op)
    groups = {}
    for y, x in zip(ys, xs):
        p = tuple(int(v) for v in a[y, x, :3])
        if lum(p) < keep_dark:
            a[y, x, :3] = LINE
            continue
        for name, test, rmp in classes:
            if test(p):
                groups.setdefault(name, (rmp, []))[1].append((y, x, lum(p)))
                break
    for name, (rmp, px) in groups.items():
        ls = np.array([l for _, _, l in px])
        lo, hi = np.percentile(ls, 3), np.percentile(ls, 97)
        for y, x, l in px:
            t = min(max((l - lo) / max(hi - lo, 1), 0), 1)
            a[y, x, :3] = rmp[min(len(rmp) - 1, 1 + int(t * (len(rmp) - 1.01)))]
    return a


# ------------------------------------------------------------------ shapes on the 64 px grid
def mask(draw):
    im = Image.new("L", (64 * SS, 64 * SS), 0)
    draw(ImageDraw.Draw(im), SS)
    return np.asarray(im, np.float32).reshape(64, SS, 64, SS).mean(axis=(1, 3)) / 255.0 >= 0.5


def poly(pts):
    return mask(lambda d, s: d.polygon([(x * s, y * s) for x, y in pts], fill=255))


def ell(cx, cy, rx, ry):
    return mask(lambda d, s: d.ellipse([(cx - rx) * s, (cy - ry) * s, (cx + rx) * s, (cy + ry) * s], fill=255))


def stroke(pts, w0, w1=None):
    """A tapering thick line (horns, tails): width w0 at the first point to w1 at the last."""
    w1 = w0 if w1 is None else w1

    def dr(d, s):
        n = len(pts) - 1
        for i in range(n):
            w = (w0 + (w1 - w0) * i / n) * s
            (x0, y0), (x1, y1) = pts[i], pts[i + 1]
            d.line([(x0 * s, y0 * s), (x1 * s, y1 * s)], fill=255, width=max(1, int(w)))
            d.ellipse([x1 * s - w / 2, y1 * s - w / 2, x1 * s + w / 2, y1 * s + w / 2], fill=255)
    return mask(dr)


def curve(p0, c, p1, n=12):
    return [((1 - t) ** 2 * p0[0] + 2 * t * (1 - t) * c[0] + t * t * p1[0],
             (1 - t) ** 2 * p0[1] + 2 * t * (1 - t) * c[1] + t * t * p1[1]) for t in (i / n for i in range(n + 1))]


def paint(a, m, rmp, edge=True):
    """Fill a new part: lit from the upper left, darker to the lower right, a dark seam where it overlaps the base."""
    ys, xs = np.nonzero(m)
    if not len(ys):
        return a
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    inner = ndimage.binary_erosion(m)
    for y, x in zip(ys, xs):
        t = 1 - (0.65 * (y - y0) / max(y1 - y0, 1) + 0.35 * (x - x0) / max(x1 - x0, 1))
        k = 1 + int(t * (len(rmp) - 2.01))
        if edge and not inner[y, x]:
            k = max(0, k - 2) if (y + 1 < 64 and not m[y + 1, x]) or (x + 1 < 64 and not m[y, x + 1]) else k
        a[y, x, :3] = rmp[k]
        a[y, x, 3] = 255
    return a


def erase(a, m):
    a[m] = 0
    return a


def outline(a):
    op = a[..., 3] > 0
    edge = op & ~ndimage.binary_erosion(op)
    for y, x in zip(*np.nonzero(edge)):
        if lum(a[y, x, :3]) > 60:
            a[y, x, :3] = LINE
    # lone pixels hanging off the outline go
    lab, n = ndimage.label(op, structure=np.ones((3, 3)))
    if n > 1:
        sizes = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
        for k, sz in enumerate(sizes, 1):
            if sz < 4:
                a[lab == k] = 0
    return a


def south(east):
    return east.transpose(1, 0, 2).copy()


# ------------------------------------------------------------------ the creatures
def base_e(look):
    return C.load_look(f"tibia:{look}").frames["E"][0].copy()


def is_pale(p):
    h, s, v = hsv(p)
    return s < 0.22 and v > 0.62


ANY = lambda p: True  # noqa: E731


# ------------------------------------------------------------------ drawing a new figure from its own parts
class Fig:
    """A figure drawn from its own parts, back to front, on an empty 64x64 canvas (no base pixel is used)."""

    def __init__(self):
        self.a = np.zeros((64, 64, 4), np.uint8)

    def add(self, m, rmp, edge=True):
        paint(self.a, m, rmp, edge)
        return m

    def tex(self, m, rmp, seed=1, dark=0.10, light=0.06, length=2):
        """Hair or fleece: short dark strands and a few light ones inside a part (never on its rim)."""
        rng = np.random.default_rng(seed)
        inner = ndimage.binary_erosion(m, iterations=1)
        ys, xs = np.nonzero(inner)
        y0, y1 = (ys.min(), ys.max()) if len(ys) else (0, 1)
        for y, x in zip(ys, xs):
            r = rng.random()
            if r < dark:
                for k in range(length):
                    if y + k < 64 and inner[y + k, x]:
                        self.a[y + k, x, :3] = rmp[1 if (y - y0) > (y1 - y0) * 0.5 else 2]
            elif r < dark + light and (y - y0) < (y1 - y0) * 0.55:
                self.a[y, x, :3] = rmp[-1]

    def dot(self, x, y, c):
        self.a[y, x, :3] = c
        self.a[y, x, 3] = 255

    def line(self, pts, c):
        """Thin dark lines inside a part (slits, ribs, seams)."""
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
            for i in range(n + 1):
                x, y = int(round(x0 + (x1 - x0) * i / n)), int(round(y0 + (y1 - y0) * i / n))
                if 0 <= x < 64 and 0 <= y < 64 and self.a[y, x, 3]:
                    self.a[y, x, :3] = c

    def done(self):
        return outline(self.a)


def leg(x, y0, y1, w0, w1, lean=0.0):
    """A tapered leg from (x, y0) down to a hoof on y1 (lean moves the foot sideways)."""
    xb = x + lean
    return poly([(x - w0 / 2, y0), (x + w0 / 2, y0), (xb + w1 / 2, y1 - 2), (xb + w1 / 2 + 0.6, y1 + 0.5),
                 (xb - w1 / 2 - 0.6, y1 + 0.5), (xb - w1 / 2, y1 - 2)])


def hoof(fig, x, y, w, rmp):
    fig.add(poly([(x - w / 2 - 0.6, y - 1.5), (x + w / 2 + 0.6, y - 1.5), (x + w / 2 + 0.8, y + 0.5), (x - w / 2 - 0.8, y + 0.5)]), rmp)


def spiral(cx, cy, r0, r1, a0, turns, n=18):
    pts = []
    for i in range(n + 1):
        t = i / n
        ang = np.radians(a0 + 360 * turns * t)
        r = r0 + (r1 - r0) * t
        pts.append((cx + r * np.cos(ang), cy + r * np.sin(ang)))
    return pts


def arc(cx, cy, rx, ry, a0, a1, n=16):
    return [(cx + rx * np.cos(np.radians(a0 + (a1 - a0) * i / n)), cy + ry * np.sin(np.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + 1)]


def shear(a, k=0.55, foot=62):
    """Tibia draws its people leaning: the head sits up and to the left of the feet. Upright drawing -> game lean."""
    out = np.zeros_like(a)
    for y in range(64):
        s = int(round(k * (foot - y)))
        if s >= 64:
            continue
        out[y, :64 - s] = a[y, s:]
    return out


# ------------------------------------------------------------------ colour sets (ours)
UMBER = ramp((22, 12, 6), (92, 58, 32), (186, 140, 90))
UMBER_D = ramp((12, 6, 4), (52, 32, 18), (110, 78, 50))
ASH = ramp((30, 30, 32), (112, 110, 106), (220, 216, 204))
ASH_D = ramp((16, 16, 18), (64, 62, 62), (130, 126, 122))
SADDLE = ramp((120, 116, 104), (196, 190, 172), (246, 242, 228))
EMBER = ramp((36, 10, 4), (134, 52, 24), (226, 136, 82))
EMBER_D = ramp((20, 6, 2), (76, 28, 12), (150, 76, 44))
CREAM = ramp((110, 94, 66), (214, 194, 150), (255, 248, 222))
BLACKH = ramp((10, 10, 12), (48, 44, 44), (120, 112, 106))
IVORY = ramp((96, 80, 56), (214, 200, 168), (255, 252, 236))
BONE = ramp((88, 80, 66), (196, 188, 168), (250, 246, 232))
GOLD = ramp((86, 48, 6), (216, 160, 38), (255, 246, 172))
RUBY = (200, 30, 40)
MUZZLE = ramp((60, 40, 34), (146, 114, 98), (220, 196, 176))
HOOF = ramp((10, 8, 8), (40, 34, 30), (90, 80, 70))
SAND = ramp((70, 44, 14), (198, 150, 70), (252, 226, 150))
SAND_D = ramp((40, 24, 8), (120, 84, 36), (190, 146, 80))
RUST = ramp((70, 18, 10), (170, 66, 34), (240, 140, 96))
PALE = ramp((130, 104, 70), (226, 206, 160), (255, 248, 222))
TERRA = ramp((56, 20, 10), (170, 80, 46), (236, 160, 110))
TERRA_D = ramp((32, 12, 6), (100, 46, 26), (170, 96, 60))
SLATE = ramp((24, 26, 30), (84, 88, 96), (170, 176, 186))
OCHRE_D = ramp((50, 30, 8), (130, 90, 30), (200, 150, 70))
SUNGOLD = ramp((90, 52, 6), (226, 172, 40), (255, 250, 190))
SUNGOLD_D = ramp((50, 28, 4), (150, 98, 20), (220, 164, 50))
WHITEGOLD = ramp((130, 108, 60), (236, 222, 170), (255, 255, 244))
AMBER = ramp((70, 30, 4), (210, 120, 20), (255, 210, 110))
FLAME = ramp((90, 20, 6), (230, 90, 30), (255, 200, 120))
FLEECE_G = ramp((60, 54, 48), (150, 138, 122), (222, 214, 198))
FACE_T = ramp((40, 24, 14), (120, 84, 54), (196, 160, 120))
DUN = ramp((80, 58, 30), (176, 140, 88), (238, 214, 166))
HORN_D = ramp((30, 24, 20), (96, 80, 64), (176, 156, 130))
LEATHER = ramp((34, 20, 10), (110, 74, 42), (190, 148, 100))
BRONZE = ramp((56, 30, 8), (170, 110, 40), (250, 214, 136))
OXRED = ramp((40, 8, 6), (128, 36, 26), (210, 104, 76))
IRON = ramp((22, 24, 28), (96, 100, 108), (196, 200, 208))
WOOD = ramp((36, 22, 10), (106, 72, 40), (170, 130, 84))
FUR = ramp((40, 30, 22), (110, 92, 72), (196, 178, 150))
SKIN = ramp((80, 44, 28), (176, 118, 84), (236, 190, 150))
OCHRE = ramp((60, 40, 10), (176, 130, 50), (240, 210, 130))
WOOL = ramp((40, 40, 42), (120, 118, 114), (206, 204, 198))
RED = ramp((80, 16, 12), (176, 44, 32), (236, 120, 96))


# ------------------------------------------------------------------ the creatures (all east view; south = east turned)
def aurochs():
    """Crowned Aurochs, the Floor 2 raid boss. Base checked: Mammoth 199 (one pose every way); used for size and
    stance only, every pixel drawn new: a bull's head and horns instead of trunk and tusks, a shoulder hump, a crown."""
    out = []

    # A: the Gilded Crown: towering shoulder hump, lyre horns sweeping forward, a gold circlet with three tall points
    f = Fig()
    for x in (22, 37):
        f.add(leg(x, 46, 58, 6, 4), UMBER_D); hoof(f, x, 58, 4, HOOF)
    f.add(stroke(curve((7, 36), (2, 44), (4, 52)), 2.2, 1.5), UMBER_D); f.add(ell(4, 53, 1.6, 2.2), UMBER_D)
    body = f.add(poly([(5, 44), (6, 35), (12, 30), (22, 28), (30, 22), (37, 14), (45, 15), (51, 23), (53, 34), (52, 44),
                       (46, 50), (34, 52), (20, 52), (9, 50)]), UMBER)
    f.tex(body, UMBER, seed=3)
    for x in (13, 44):
        f.add(leg(x, 44, 62, 7, 5), UMBER); hoof(f, x, 62, 5, HOOF)
    f.add(poly([(48, 44), (53, 51), (50, 57), (46, 50)]), UMBER_D)                                 # dewlap
    f.add(poly([(47, 30), (55, 31), (60, 37), (62, 46), (61, 53), (56, 56), (52, 52), (49, 44), (46, 38)]), UMBER_D)
    f.add(ell(58.5, 53, 3, 2.5), MUZZLE); f.dot(59, 53, LINE)
    f.add(stroke(curve((50, 31), (44, 22), (50, 13)), 3.2, 1.0), ramp((70, 60, 44), (170, 158, 130), (220, 212, 190)))
    f.add(stroke(curve((55, 32), (63, 25), (59, 13)), 3.8, 1.0), IVORY)
    f.add(poly([(46, 28), (57, 29), (57, 33), (46, 32)]), GOLD)
    for x, top in ((48, 21), (51.5, 18), (55, 21)):
        f.add(poly([(x - 1.6, 29), (x, top), (x + 1.6, 29)]), GOLD)
    f.dot(51, 25, RUBY); f.dot(52, 31, RUBY)
    f.dot(55, 38, (255, 70, 30)); f.dot(56, 38, (255, 210, 150))
    out.append((f.done(), "A  Gilded Crown: towering hump, lyre horns forward, a gold circlet with three tall points"))

    # B: the Steppe King: ash grey, pale saddle, black head carried low, horns spread wide, a natural crown of bone tines
    f = Fig()
    for x in (21, 36):
        f.add(leg(x, 47, 58, 6, 4), ASH_D); hoof(f, x, 58, 4, HOOF)
    f.add(stroke(curve((6, 38), (1, 46), (3, 54)), 2.2, 1.4), ASH_D); f.add(ell(3, 55, 1.6, 2.2), BLACKH)
    body = f.add(poly([(4, 44), (6, 37), (14, 34), (24, 31), (30, 23), (36, 15), (44, 14), (50, 22), (53, 34), (52, 44),
                       (46, 50), (32, 52), (18, 51), (8, 49)]), ASH)
    f.tex(body, ASH, seed=5)
    f.add(poly([(14, 35), (24, 32), (30, 26), (36, 20), (42, 19), (40, 26), (30, 32), (18, 37)]), SADDLE, edge=False)
    for x in range(30, 46, 4):
        yb = 16 + abs(x - 39) * 0.6
        f.add(poly([(x - 1.3, yb + 2), (x + 0.5, yb - 5), (x + 1.6, yb + 2)]), BONE)
    for x in (12, 44):
        f.add(leg(x, 44, 62, 7, 5), ASH); hoof(f, x, 62, 5, HOOF)
    f.add(poly([(49, 32), (56, 34), (61, 41), (62, 50), (59, 56), (54, 56), (50, 49), (47, 40)]), BLACKH)
    f.add(poly([(50, 46), (55, 55), (52, 61), (48, 54)]), BLACKH)                                  # long beard
    f.add(ell(59, 54, 2.8, 2.4), MUZZLE)
    f.add(stroke(curve((49, 32), (36, 30), (34, 16)), 4.2, 1.0), ramp((10, 10, 10), (60, 56, 54), (140, 134, 128)))
    f.add(stroke(curve((55, 34), (64, 32), (62, 16)), 4.0, 1.0), BLACKH)
    for x, top in ((48, 24), (50.5, 22), (53, 22), (55.5, 25)):
        f.add(poly([(x - 1.1, 33), (x, top), (x + 1.1, 33)]), BONE)
    f.dot(56, 40, (255, 210, 60))
    out.append((f.done(), "B  Steppe King: ash grey, pale saddle, low black head, horns spread wide, a crown of bone tines"))

    # C: the Ember Ox: long and low, cream mane, head carried high, horns that curve up and meet as a gold-banded crown
    f = Fig()
    for x in (20, 38):
        f.add(leg(x, 46, 58, 6, 4), EMBER_D); hoof(f, x, 58, 4, HOOF)
    f.add(stroke(curve((5, 38), (0, 46), (2, 54)), 2.2, 1.5), EMBER_D); f.add(ell(2, 55, 1.6, 2.2), CREAM)
    body = f.add(poly([(3, 42), (5, 34), (14, 31), (28, 29), (38, 26), (46, 26), (52, 30), (54, 40), (50, 48), (36, 51),
                       (18, 51), (7, 49)]), EMBER)
    f.tex(body, EMBER, seed=7)
    mane = f.add(poly([(24, 30), (32, 23), (42, 20), (50, 22), (54, 30), (51, 42), (48, 35), (44, 39), (40, 32), (36, 36),
                       (32, 31), (28, 34)]), CREAM)
    f.tex(mane, CREAM, seed=8, dark=0.14)
    for x in (12, 45):
        f.add(leg(x, 44, 62, 6.5, 4.5), EMBER); hoof(f, x, 62, 4.5, HOOF)
    f.add(poly([(50, 23), (57, 23), (62, 29), (63, 37), (60, 41), (55, 40), (51, 35)]), EMBER_D)
    f.add(ell(60.5, 38, 2.5, 2.2), MUZZLE)
    f.add(stroke(curve((52, 24), (46, 14), (55, 9)), 3.4, 1.2), BLACKH)
    f.add(stroke(curve((56, 25), (64, 17), (56, 9)), 3.6, 1.2), BLACKH)
    for cx, cy in ((48, 17), (61, 17), (55.5, 9)):
        f.add(ell(cx, cy, 1.7, 1.7), GOLD)
    f.add(ell(56, 44, 2.2, 2.5), GOLD); f.dot(56, 45, LINE)                                      # herd bell
    f.dot(57, 29, (255, 230, 120))
    out.append((f.done(), "C  Ember Ox: long and low, cream mane, head high, horns meet in a gold-banded crown, herd bell"))
    return dict(name="crowned_aurochs", title="Crowned Aurochs (Floor 2 raid boss)", base=199, block="crowned_aurochs",
                sketches=out)


def wyrmling():
    """Mesa Wyrmling, a young mesa drake (Floor 2 normal monster). Base checked: Dragon Hatchling 271 (not one pose)."""
    out = []
    # A: low basking drake, a ribbed neck frill, stubby folded wings, a bone club on the tail
    f = Fig()
    for p in ([(28, 50), (24, 55), (26, 57)], [(44, 50), (47, 55), (49, 56)]):
        f.add(stroke(p, 3, 2.5), SAND_D)
    f.add(stroke(curve((26, 50), (14, 55), (6, 49)), 5, 3), SAND)
    f.add(ell(5, 48, 3.2, 2.8), BONE)
    for d in ((-3, -3), (-4, 0), (-2, 2)):
        f.add(poly([(5, 48), (5 + d[0] * 1.4 - 0.8, 48 + d[1] * 1.4), (5 + d[0] * 1.4 + 0.8, 48 + d[1] * 1.4 + 0.8)]), BONE)
    body = f.add(ell(36, 50, 13, 5.5), SAND)
    f.add(ell(38, 53, 9, 2), PALE, edge=False)
    f.add(poly([(28, 45), (38, 42), (44, 45), (35, 48)]), RUST)
    f.add(stroke([(45, 48), (51, 44)], 5, 4), SAND)
    fr = f.add(ell(52, 40, 6, 7.5), RUST)
    for ang in (-150, -110, -70, -30, 10, 50):
        f.line([(52, 41), (52 + 6 * np.cos(np.radians(ang)), 41 + 7 * np.sin(np.radians(ang)))], (90, 26, 14))
    f.add(poly([(51, 39), (58, 39), (63, 42), (62, 46), (55, 46), (50, 44)]), SAND)
    for p in ([(30, 52), (27, 58), (31, 59)], [(42, 52), (44, 58), (48, 59)]):
        f.add(stroke(p, 3.5, 3), SAND)
    f.dot(57, 41, (40, 10, 4)); f.dot(58, 41, (255, 240, 160))
    out.append((f.done(), "A  Basking: low and long, a ribbed red neck frill, stubby folded wings, a bone club tail"))

    # B: upright runner, no wings, bone crest, long forked tail held level
    f = Fig()
    f.add(stroke([(39, 49), (36, 56), (39, 60)], 4, 3), SAND_D)
    f.add(stroke(curve((36, 46), (22, 44), (10, 41)), 5, 2), SAND)
    f.add(stroke([(10, 41), (4, 36)], 2, 1), SAND); f.add(stroke([(10, 41), (3, 43)], 2, 1), SAND)
    f.add(poly([(34, 45), (38, 37), (45, 32), (51, 35), (51, 45), (45, 51), (37, 50)]), SAND)
    f.add(poly([(45, 36), (50, 37), (49, 46), (44, 49)]), PALE, edge=False)
    for x in range(36, 48, 3):
        f.line([(x, 38 + (46 - x) * 0.3), (x + 2, 45)], (120, 70, 26))
    f.add(stroke([(47, 36), (52, 28)], 5, 4), SAND)
    f.add(poly([(49, 26), (55, 23), (62, 26), (62, 29), (55, 31), (50, 30)]), SAND)
    f.add(poly([(48, 27), (44, 17), (49, 21), (51, 14), (54, 22), (56, 24)]), BONE)
    f.add(stroke([(48, 40), (52, 44), (55, 43)], 2, 1.6), SAND_D)
    f.add(ell(42, 49, 4.5, 5), SAND)
    f.add(stroke([(43, 52), (47, 57), (45, 61), (49, 62)], 3.5, 3), SAND)
    f.dot(56, 26, (255, 80, 40))
    out.append((f.done(), "B  Upright runner: no wings, banded ochre, a forked bone crest, a forked tail held level"))

    # C: stocky armoured burrower, a ridge of back plates, broad head with a nose horn, a heavy spiked club tail
    f = Fig()
    for x in (32, 44):
        f.add(stroke([(x, 52), (x + 1, 58)], 4.5, 4), TERRA_D)
    f.add(stroke(curve((26, 51), (16, 52), (10, 47)), 7, 5), TERRA)
    f.add(ell(8, 46, 4.2, 3.6), BONE)
    for d in ((-1, -1), (-1, 1), (0, -1.3)):
        f.add(poly([(8, 46), (8 + d[0] * 6 - 1, 46 + d[1] * 5), (8 + d[0] * 6 + 1, 46 + d[1] * 5 + 1)]), BONE)
    body = f.add(poly([(22, 52), (24, 44), (32, 39), (44, 38), (52, 42), (54, 50), (48, 56), (30, 57)]), TERRA)
    for i, x in enumerate((26, 31, 36, 41, 46)):
        y0 = 42 - (2 if 30 < x < 44 else 0)
        f.add(poly([(x - 2.6, y0 + 1), (x, y0 - 5), (x + 2.6, y0 + 1)]), SLATE)
    f.add(ell(38, 53, 9, 2.4), PALE, edge=False)
    f.add(poly([(50, 42), (58, 41), (63, 45), (63, 51), (56, 53), (50, 50)]), TERRA)
    f.add(stroke([(60, 43), (62, 36)], 2.6, 1), BONE)
    for x in (29, 47):
        f.add(stroke([(x, 54), (x - 0.5, 61)], 5, 4.5), TERRA); hoof(f, x - 0.5, 62, 4, HOOF)
    f.dot(56, 45, (255, 240, 120))
    out.append((f.done(), "C  Armoured burrower: stocky, slate back plates, a nose horn, a spiked bone club tail"))
    return dict(name="mesa_wyrmling", title="Mesa Wyrmling (Floor 2, the Bone Mesa)", base=271, block="mesa_wyrmling",
                sketches=out)


def sunscale():
    """Sunscale, the golden roaming boss of Floor 2. Base checked: Wyvern 239 (not one pose); far bigger than it."""
    out = []
    # A: sun-sail drake: a tall gold sail on the back, wings folded tight, a long whip tail, a blunt horned head
    f = Fig()
    for x in (22, 38):
        f.add(stroke([(x, 50), (x + 1, 58)], 4, 3.5), SUNGOLD_D)
    f.add(stroke(curve((16, 48), (0, 54), (3, 34)) + curve((3, 34), (5, 26), (10, 28))[1:], 4, 1), SUNGOLD)
    sail = f.add(poly(arc(30, 44, 17, 22, 180, 360, 20)), AMBER)
    for ang in range(195, 360, 18):
        f.line([(30, 44), (30 + 17 * np.cos(np.radians(ang)), 44 + 22 * np.sin(np.radians(ang)))], (110, 52, 6))
    f.add(ell(32, 47, 17, 7), SUNGOLD)
    f.add(ell(34, 51, 12, 2.4), WHITEGOLD, edge=False)
    f.add(poly([(24, 44), (40, 42), (46, 46), (30, 49)]), SUNGOLD_D)
    f.add(stroke([(46, 44), (53, 35)], 7, 5), SUNGOLD)
    f.add(poly([(50, 30), (58, 29), (63, 33), (62, 38), (55, 39), (50, 36)]), SUNGOLD)
    for p in (curve((53, 30), (48, 24), (43, 23)), curve((56, 30), (54, 22), (49, 19))):
        f.add(stroke(p, 2.6, 1), WHITEGOLD)
    for x in (18, 44):
        f.add(stroke([(x, 52), (x + 1, 61)], 5, 4), SUNGOLD); hoof(f, x + 1, 62, 4, HOOF)
    f.dot(57, 33, (255, 70, 20))
    out.append((f.done(), "A  Sun Sail: a tall ribbed sail on the back, wings folded, a whip tail, a blunt horned head"))

    # B: sun-disc frill behind a long-necked head, broad scalloped wings raised, a whip tail
    f = Fig()
    f.add(poly([(28, 38), (16, 10), (9, 14), (3, 26), (10, 30), (14, 36), (22, 40)]), FLAME)
    f.add(stroke(curve((18, 48), (4, 58), (2, 44)), 4, 1), WHITEGOLD)
    for x in (24, 38):
        f.add(stroke([(x, 50), (x + 1, 58)], 4, 3.5), ramp((90, 70, 40), (170, 150, 110), (220, 206, 170)))
    f.add(ell(32, 47, 15, 6.5), WHITEGOLD)
    disc = f.add(ell(50, 22, 10, 10), AMBER)
    for ang in range(0, 360, 30):
        f.line([(50, 22), (50 + 10 * np.cos(np.radians(ang)), 22 + 10 * np.sin(np.radians(ang)))], (150, 70, 4))
    f.add(stroke([(42, 42), (50, 28)], 6, 4), WHITEGOLD)
    f.add(poly([(48, 24), (55, 22), (62, 26), (61, 30), (54, 31), (49, 29)]), WHITEGOLD)
    wing = f.add(poly([(34, 40), (32, 6), (24, 2), (16, 12), (20, 18), (16, 24), (22, 28), (20, 34), (28, 38)]), FLAME)
    for t in (0.3, 0.55, 0.8):
        f.line([(33, 40), (32 - 16 * t, 6 + 26 * (1 - t) * 0.4)], (120, 30, 8))
    for x in (20, 44):
        f.add(stroke([(x, 52), (x + 1, 61)], 4.5, 4), WHITEGOLD); hoof(f, x + 1, 62, 4, HOOF)
    f.dot(56, 25, (255, 60, 20))
    out.append((f.done(), "B  White Sun: a sun-disc frill behind the head, broad scalloped flame wings raised, whip tail"))

    # C: gliding serpent drake: a long arched body, fans of gold-leaf feathers for wings, a crowned head
    f = Fig()
    far = poly([(36, 38), (34, 22), (40, 10), (44, 14), (46, 24), (44, 34)])
    f.add(far, SUNGOLD_D)
    wing = poly([(34, 40), (28, 24), (24, 10), (30, 4), (36, 8), (34, 12), (38, 16), (34, 20), (36, 26), (32, 28),
                 (34, 34)] + [(26, 30), (20, 26), (14, 28), (18, 32), (12, 34), (18, 38), (14, 42), (24, 42)])
    f.add(wing, GOLD)
    for tip in ((26, 8), (22, 28), (16, 33), (17, 40)):
        f.line([(33, 38), tip], (130, 76, 6))
    f.add(stroke(curve((4, 58), (12, 32), (30, 42)), 5.5, 2), SUNGOLD)
    f.add(stroke(curve((28, 41), (42, 52), (50, 34)), 6.5, 5), SUNGOLD)
    f.add(stroke(curve((30, 44), (40, 52), (46, 44)), 2, 2), WHITEGOLD)
    f.add(poly([(48, 28), (56, 27), (63, 31), (62, 35), (54, 37), (48, 34)]), SUNGOLD)
    for p in ((50, 29, 42, 20), (53, 28, 48, 17), (56, 28, 56, 18)):
        f.add(stroke([(p[0], p[1]), (p[2], p[3])], 2.2, 1), AMBER)
    for x in (34, 44):
        f.add(stroke([(x, 50), (x + 2, 58)], 3.5, 3), SUNGOLD); hoof(f, x + 2, 59, 3, HOOF)
    f.dot(57, 31, (255, 60, 20))
    out.append((f.done(), "C  Gilded Glider: a long arched serpent body, gold-leaf feather fans for wings, a crowned head"))
    return dict(name="sunscale", title="Sunscale (Floor 2 roaming boss)", base=239, block="mesa_wyrmling", sketches=out)


def wether():
    """Fell Wether, a hill ram (Floor 2 herd animal). Base checked: Sheep 14 (one pose); ours taller and heavier."""
    out = []
    # A: stocky bell ram: deep curly fleece, huge spiral horns, a red bell collar
    f = Fig()
    for x in (30, 46):
        f.add(leg(x, 50, 58, 4, 3), FACE_T); hoof(f, x, 58, 3, HOOF)
    body = f.add(ell(38, 46, 16, 9.5), FLEECE_G)
    f.tex(body, FLEECE_G, seed=11, dark=0.16, light=0.10)
    for x in (26, 49):
        f.add(leg(x, 51, 62, 5, 3.5), FACE_T); hoof(f, x, 62, 3.5, HOOF)
    f.add(poly([(49, 35), (56, 35), (61, 41), (61, 46), (56, 48), (51, 44)]), FACE_T)
    f.add(stroke(spiral(52, 40, 6.5, 1.5, -120, 1.1), 4, 2), CREAM)
    f.line(spiral(52, 40, 5, 1.5, -100, 0.9), (140, 120, 86))
    f.add(stroke([(47, 46), (53, 50)], 2.2, 2.2), RED)
    f.add(ell(53, 52.5, 2, 2.3), GOLD); f.dot(53, 53, LINE)
    f.dot(58, 41, LINE)
    out.append((f.done(), "A  Bell Ram: stocky, deep curly grey fleece, huge cream spiral horns, a red bell collar"))

    # B: tall fell ram: long black legs, leaner cream fleece, horns sweeping back and down, a beard
    f = Fig()
    for x in (30, 45):
        f.add(leg(x, 44, 57, 3.5, 2.6), BLACKH); hoof(f, x, 57, 2.6, HOOF)
    body = f.add(ell(37, 40, 14, 8), CREAM)
    f.tex(body, CREAM, seed=13, dark=0.14)
    for x in (25, 48):
        f.add(leg(x, 45, 62, 4.2, 3), BLACKH); hoof(f, x, 62, 3, HOOF)
    f.add(stroke([(46, 36), (52, 30)], 6, 5), CREAM)
    f.add(poly([(51, 26), (57, 26), (62, 32), (61, 37), (56, 38), (52, 34)]), BLACKH)
    f.add(poly([(55, 37), (59, 37), (57, 44)]), BLACKH)
    f.add(stroke(curve((53, 27), (42, 24), (45, 36)) + curve((45, 36), (47, 40), (50, 38))[1:], 4, 1.6), HORN_D)
    f.dot(58, 30, (230, 200, 120))
    out.append((f.done(), "B  Tall Fell Ram: long black legs, cream fleece, back-swept dark horns, a black beard"))

    # C: shag ram: fleece hanging to the ground in a ragged fringe, horns curled wide on both sides, a long beard
    f = Fig()
    f.add(stroke(spiral(47, 38, 6, 1.5, 60, 1.0), 3.6, 2), HORN_D)                                  # far horn
    body = f.add(poly([(21, 46), (24, 37), (33, 32), (46, 33), (51, 40), (52, 51), (50, 58), (47, 55), (44, 59),
                       (41, 55), (38, 59), (35, 55), (32, 59), (29, 55), (26, 58), (22, 53)]), DUN)
    f.tex(body, DUN, seed=17, dark=0.18, length=3)
    for x in (27, 48):
        hoof(f, x, 62, 3.6, HOOF)
        f.add(poly([(x - 1.8, 58), (x + 1.8, 58), (x + 1.8, 61), (x - 1.8, 61)]), FACE_T)
    f.add(poly([(49, 34), (56, 33), (61, 39), (61, 44), (56, 46), (51, 42)]), FACE_T)
    f.add(poly([(54, 44), (59, 44), (58, 52), (55, 49)]), DUN)
    f.add(stroke(spiral(53, 39, 7, 1.5, -140, 1.15), 4.2, 2), CREAM)
    f.dot(58, 39, LINE)
    out.append((f.done(), "C  Shag Ram: fleece to the ground in a ragged fringe, horns curled wide both sides, long beard"))
    return dict(name="fell_wether", title="Fell Wether (Floor 2 herd animal, a hill ram)", base=14, block="fell_wether",
                sketches=out)


# ---- the Aurochs herd's garrison: drawn upright from their own parts, then leaned the way Tibia leans people
def hornguard():
    out = []

    def a_view(v):            # A: tower shield and spear, a horned bronze great helm, horned pauldrons
        f = Fig()
        if v == "E":
            f.add(stroke([(51, 47), (53, 62)], 5, 4.5), IRON)
            f.add(stroke([(47, 12), (47, 62)], 1.6), WOOD); f.add(poly([(45.5, 13), (47, 5), (48.5, 13)]), IRON)
            f.add(poly([(39, 33), (54, 33), (56, 49), (39, 49)]), OXRED)
            f.add(stroke([(45, 47), (44, 62)], 5.5, 5), IRON)
            f.add(ell(43, 34, 6, 4.2), BRONZE); f.add(stroke([(39, 33), (35, 28)], 2.4, 1), BONE)
            f.add(poly([(41, 21), (52, 21), (54, 30), (52, 34), (41, 34)]), BRONZE)
            f.line([(46, 27), (53, 27)], LINE)
            f.add(stroke(curve((43, 23), (34, 20), (37, 11)), 3.6, 1), BONE)
            f.add(stroke(curve((51, 23), (59, 18), (57, 10)), 3.6, 1), BONE)
            f.add(poly([(50, 30), (61, 30), (62, 52), (56, 59), (49, 52)]), IRON)
            f.add(stroke([(50, 30), (61, 30), (62, 52), (56, 59), (49, 52), (50, 30)], 1.2), BRONZE)
            f.add(ell(55.5, 43, 2.5, 3), BONE); f.add(stroke(curve((53, 41), (51, 37), (53, 36)), 1.2), BONE)
            f.add(stroke(curve((58, 41), (60, 37), (58, 36)), 1.2), BONE)
        else:
            f.add(stroke([(37, 12), (37, 62)], 1.6), WOOD); f.add(poly([(35.5, 13), (37, 5), (38.5, 13)]), IRON)
            for x in (44, 52):
                f.add(stroke([(x, 47), (x, 62)], 5.5, 5), IRON)
            f.add(poly([(40, 33), (56, 33), (57, 49), (39, 49)]), OXRED)
            f.add(poly([(44, 36), (52, 36), (52, 46), (48, 49), (44, 46)]), BRONZE)
            for cx, sx in ((39, -1), (57, 1)):
                f.add(ell(cx, 34, 5, 4), BRONZE); f.add(stroke([(cx, 32), (cx + sx * 5, 27)], 2.4, 1), BONE)
            f.add(poly([(42, 21), (54, 21), (55, 32), (41, 32)]), BRONZE)
            f.line([(44, 27), (52, 27)], LINE); f.line([(48, 27), (48, 31)], LINE)
            for sx in (-1, 1):
                f.add(stroke(curve((48 + sx * 5, 23), (48 + sx * 13, 20), (48 + sx * 11, 11)), 3.6, 1), BONE)
            f.add(poly([(52, 32), (62, 32), (62, 52), (57, 58), (52, 52)]), IRON)
            f.add(ell(57, 43, 2.3, 2.8), BONE)
        return shear(f.done())

    def b_view(v):            # B: a herd banner on a back pole, a masked iron helm with forward horns, a halberd
        f = Fig()
        pole_x = 38 if v == "E" else 41
        f.add(stroke([(pole_x, 3), (pole_x, 40)], 1.6), WOOD)
        flag = f.add(poly([(pole_x, 4), (pole_x - 13, 5), (pole_x - 10, 12), (pole_x - 14, 20), (pole_x, 18)]), OXRED)
        f.add(ell(pole_x - 6, 11, 2.2, 2.4), BONE)
        legs = [(46, 47, 45, 62), (51, 47, 53, 62)] if v == "E" else [(44, 47, 44, 62), (52, 47, 52, 62)]
        for x0, y0, x1, y1 in legs:
            f.add(stroke([(x0, y0), (x1, y1)], 5.5, 5), IRON)
        f.add(poly([(40, 34), (56, 34), (57, 46), (39, 46)]), IRON)
        f.add(poly([(38, 45), (58, 45), (59, 53), (37, 53)]), BLACKH)
        f.line([(42, 46), (42, 52)], (120, 112, 106)); f.line([(48, 46), (48, 52)], (120, 112, 106))
        f.line([(54, 46), (54, 52)], (120, 112, 106))
        f.add(poly([(42, 34), (54, 34), (53, 38), (43, 38)]), BONE, edge=False)
        f.add(poly([(42, 22), (54, 22), (55, 33), (41, 33)]), IRON)
        f.add(poly([(44, 27), (53, 27), (52, 31), (45, 31)]), BLACKH)
        if v == "E":
            f.add(stroke(curve((50, 23), (58, 20), (62, 25)), 3.4, 1.2), BONE)
            f.add(stroke(curve((44, 23), (42, 17), (48, 15)), 3, 1.2), BONE)
        else:
            for sx in (-1, 1):
                f.add(stroke(curve((48 + sx * 5, 23), (48 + sx * 10, 17), (48 + sx * 6, 13)), 3.2, 1.2), BONE)
        hx = 59 if v == "E" else 58
        f.add(stroke([(hx, 10), (hx, 62)], 1.6), WOOD)
        f.add(poly([(hx, 12), (hx + 4.5, 14), (hx + 4.5, 22), (hx, 20)]), IRON)
        f.add(poly([(hx - 0.8, 12), (hx, 5), (hx + 0.8, 12)]), IRON)
        return shear(f.done())

    def c_view(v):            # C: a hunched brute in a bull-hide cloak, an aurochs-skull helm, a great maul on the shoulder
        f = Fig()
        legs = [(45, 50, 44, 62), (51, 50, 53, 62)] if v == "E" else [(43, 50, 42, 62), (53, 50, 54, 62)]
        for x0, y0, x1, y1 in legs:
            f.add(stroke([(x0, y0), (x1, y1)], 6, 5.5), LEATHER)
        cloak = f.add(poly([(34, 34), (40, 28), (56, 28), (62, 36), (60, 52), (36, 52)]), FUR)
        f.tex(cloak, FUR, seed=21, dark=0.18, length=3)
        f.add(poly([(42, 34), (54, 34), (55, 50), (41, 50)]), OXRED)
        f.add(stroke([(42, 41), (54, 41)], 2, 2), BRONZE)
        f.add(poly([(42, 24), (53, 24), (55, 33), (50, 36), (45, 36), (41, 33)]), BONE)
        f.add(poly([(44, 28), (47, 28), (47, 30), (44, 30)]), BLACKH); f.add(poly([(49, 28), (52, 28), (52, 30), (49, 30)]), BLACKH)
        for sx in (-1, 1):
            f.add(stroke(curve((47.5 + sx * 5, 26), (47.5 + sx * 16, 24), (47.5 + sx * 15, 15)), 3.8, 1), IVORY)
        if v == "E":
            f.add(stroke([(38, 44), (58, 18)], 2.2), WOOD)
            f.add(poly([(54, 12), (63, 14), (62, 23), (53, 21)]), IRON)
        else:
            f.add(stroke([(56, 46), (40, 16)], 2.2), WOOD)
            f.add(poly([(35, 10), (44, 10), (44, 19), (35, 19)]), IRON)
        return shear(f.done())

    for fn, idea in ((a_view, "A  Shield-wall: a horned bronze great helm, horned pauldrons, a tower shield with the herd skull, spear"),
                     (b_view, "B  Banner-guard: the herd banner on a back pole, a masked iron helm, forward horns, halberd"),
                     (c_view, "C  Hide-brute: hunched in a bull-hide cloak, an aurochs-skull helm with wide horns, great maul")):
        out.append(([fn("E"), fn("S")], idea))
    return dict(name="hornguard", title="Hornguard (Floor 2 labyrinth garrison of the Aurochs herd)", base=131,
                ours_body="vanguard", humanoid=True, sketches=out)


def slinger():
    out = []

    def a_view(v):            # A: horned leather hood, a sling whirled overhead, a stone pouch, a short cape
        f = Fig()
        legs = [(46, 48, 45, 62), (50, 48, 52, 62)] if v == "E" else [(45, 48, 45, 62), (51, 48, 51, 62)]
        f.add(poly([(40, 33), (54, 33), (57, 50), (39, 50)]), LEATHER)
        for x0, y0, x1, y1 in legs:
            f.add(stroke([(x0, y0), (x1, y1)], 4.5, 4), LEATHER)
        f.add(poly([(42, 34), (53, 34), (54, 48), (42, 48)]), OCHRE)
        f.add(ell(52 if v == "E" else 53, 47, 3, 3), LEATHER)
        f.add(poly([(42, 24), (52, 24), (54, 31), (52, 35), (42, 35)]), LEATHER)
        f.add(poly([(45, 28), (52, 28), (51, 33), (45, 33)]) if v == "S" else poly([(48, 28), (54, 28), (53, 33), (48, 33)]), SKIN)
        for sx in ((-1, 1) if v == "S" else (-1, 0.6)):
            f.add(stroke(curve((47 + sx * 4, 25), (47 + sx * 8, 23), (47 + sx * 7, 18)), 2.6, 1), BONE)
        ax = 55 if v == "E" else 56
        f.add(stroke([(ax - 3, 36), (ax, 26), (ax + 1, 18)], 3, 2.5), SKIN)
        cord = ramp((60, 40, 20), (140, 100, 60), (200, 170, 120))
        f.add(stroke([(ax + 1, 18), (ax + 6, 10)], 1.1), cord)
        f.add(stroke(arc(ax - 1, 12, 7, 6, 200, 330, 12), 0.9), ramp((110, 110, 110), (170, 170, 170), (220, 220, 220)))
        f.add(ell(ax + 6, 9.5, 1.8, 1.8), SLATE)
        return shear(f.done())

    def b_view(v):            # B: a bundle of javelins on the back, a round buckler, a horned leather helm, one javelin raised
        f = Fig()
        for dx in (-3, 0, 3):
            f.add(stroke([(44 + dx, 50), (36 + dx, 14)], 1.4), WOOD)
            f.add(poly([(36 + dx - 1, 15), (35.5 + dx, 10), (37 + dx, 14)]), IRON)
        legs = [(46, 48, 45, 62), (50, 48, 52, 62)] if v == "E" else [(45, 48, 45, 62), (51, 48, 51, 62)]
        for x0, y0, x1, y1 in legs:
            f.add(stroke([(x0, y0), (x1, y1)], 4.5, 4), LEATHER)
        f.add(poly([(41, 33), (53, 33), (54, 49), (41, 49)]), RED)
        f.add(stroke([(41, 34), (54, 46)], 2.2, 2.2), BONE)
        f.add(poly([(42, 24), (52, 24), (53, 33), (41, 33)]), LEATHER)
        f.add(poly([(44, 28), (51, 28), (51, 33), (44, 33)]), SKIN)
        for sx in (-1, 1):
            f.add(stroke(curve((47 + sx * 5, 25), (47 + sx * 11, 26), (47 + sx * 12, 20)), 2.8, 1), BONE)
        bx = 41 if v == "E" else 39
        f.add(ell(bx, 42, 5, 5), BRONZE); f.add(ell(bx, 42, 1.5, 1.5), IRON)
        jx = 56
        f.add(stroke([(jx - 4, 36), (jx, 24)], 3, 2.6), SKIN)
        f.add(stroke([(jx - 6, 40), (jx + 4, 10)], 1.4), WOOD); f.add(poly([(jx + 3, 12), (jx + 5, 6), (jx + 5.5, 12)]), IRON)
        return shear(f.done())

    def c_view(v):            # C: crouched in a wide fur-collared cloak, a ram-horned hood, bolas swinging low
        f = Fig()
        cloak = f.add(poly([(36, 34), (58, 34), (61, 54), (34, 54)]), WOOL)
        legs = [(45, 52, 43, 62), (51, 52, 54, 62)] if v == "E" else [(43, 52, 41, 62), (53, 52, 55, 62)]
        for x0, y0, x1, y1 in legs:
            f.add(stroke([(x0, y0), (x0 + (x1 - x0) * 0.4 + 2, y0 + 5), (x1, y1)], 4.5, 4), LEATHER)
        fur = f.add(ell(47, 35, 12, 4.5), FUR)
        f.tex(fur, FUR, seed=31, dark=0.2, length=2)
        f.add(poly([(42, 26), (52, 26), (54, 34), (40, 34)]), WOOL)
        f.add(poly([(44, 29), (51, 29), (50, 34), (45, 34)]), SKIN)
        for sx in (-1, 1):
            f.add(stroke(spiral(47 + sx * 7, 30, 4, 1, -90 + sx * 60, 0.9), 2.8, 1.6), HORN_D)
        bx = 58 if v == "E" else 59
        f.add(stroke([(bx - 2, 42), (bx + 1, 50)], 1), LEATHER)
        f.add(stroke([(bx + 1, 50), (bx - 3, 57)], 0.8), LEATHER); f.add(stroke([(bx + 1, 50), (bx + 5, 56)], 0.8), LEATHER)
        f.add(ell(bx - 3, 57, 1.6, 1.6), SLATE); f.add(ell(bx + 5, 56, 1.6, 1.6), SLATE)
        return shear(f.done())

    for fn, idea in ((a_view, "A  Sling-whirler: a horned leather hood, the sling whirling overhead, a stone pouch"),
                     (b_view, "B  Javelin-man: a bundle of javelins on the back, a round bronze buckler, a horned helm"),
                     (c_view, "C  Bolas-hunter: crouched in a wide fur-collared cloak, a ram-horned hood, bolas")):
        out.append(([fn("E"), fn("S")], idea))
    return dict(name="hornguard_slinger", title="Hornguard Slinger (Floor 2, the herd's skirmisher)", base=137,
                ours_body="ranger", humanoid=True, sketches=out)


ALL = {"aurochs": aurochs, "wyrmling": wyrmling, "sunscale": sunscale, "wether": wether, "hornguard": hornguard,
       "slinger": slinger}


# ------------------------------------------------------------------ sheets
def cell(a, z):
    im = Image.fromarray(a.astype(np.uint8))
    bg = Image.new("RGBA", im.size, GREY)
    bg.alpha_composite(im)
    return bg.resize((im.width * z, im.height * z), Image.NEAREST)


def silh(m, z, col=(60, 60, 60)):
    im = np.zeros((64, 64, 4), np.uint8)
    im[m] = (*col, 255)
    return cell(im, z)


def overlap(base, ours, z):
    """Base outline in orange, ours in blue, both in white: the outlines must not match."""
    im = np.zeros((64, 64, 4), np.uint8)
    im[base & ~ours] = (230, 140, 40, 255)
    im[ours & ~base] = (60, 110, 230, 255)
    im[base & ours] = (245, 245, 245, 255)
    return cell(im, z)


def iou(a, b):
    return (a & b).sum() / max((a | b).sum(), 1)


def sheet(spec, lead):
    z = 3
    W = 64 * z
    sk = [((s if spec.get("humanoid") else [s, south(s)]), idea) for s, idea in spec["sketches"]]
    bases = []
    if lead:
        e = base_e(spec["base"])
        bases.append((f"Tibia {spec['base']}", e if spec.get("humanoid") else e))
        if spec.get("ours_body"):
            bases.append((f"our {spec['ours_body']}",
                          np.asarray(Image.open(ROOT / "art" / "output" / spec["ours_body"] / "frames" / "E_0.png").convert("RGBA"))))
    rows_h = W + 64 + 40 + (len(bases) * (64 * 2 + 30) if lead else 0)
    width = max(20 + len(sk) * (2 * W + 20), 900)
    img = Image.new("RGBA", (width, 30 + rows_h + (W + 40 if lead else 0)), GREY)
    d = ImageDraw.Draw(img)
    d.text((10, 6), spec["title"] + ": three rough directions, east and south, 3x and game size (sketch only)", fill=INK)
    report = []
    for i, (views, idea) in enumerate(sk):
        x = 20 + i * (2 * W + 20)
        for j, v in enumerate(views):
            img.alpha_composite(cell(v, z), (x + j * W, 26))
            img.alpha_composite(cell(v, 1), (x + j * 70, 26 + W + 8))
        d.text((x, 26 + W + 76), idea[:70], fill=INK)
        if len(idea) > 70:
            d.text((x, 26 + W + 88), idea[70:], fill=INK)
        if lead:
            ours = views[0][..., 3] > 0
            for k, (lab, b) in enumerate(bases):
                bm = b[..., 3] > 0
                y = 26 + W + 104 + k * (64 * 2 + 30)
                img.alpha_composite(silh(ours, 1), (x, y))
                img.alpha_composite(silh(bm, 1, (150, 90, 30)), (x + 70, y))
                img.alpha_composite(overlap(bm, ours, 2), (x + 140, y))
                s = iou(bm, ours)
                d.text((x, y + 130), f"east outline vs {lab}: {s:.0%} shared", fill=INK)
                report.append(f"{spec['name']} {idea[:2].strip()} vs {lab}: {s:.0%} of the outlines shared")
    if lead:
        by = 26 + rows_h
        e = base_e(spec["base"])
        img.alpha_composite(cell(e, z), (20, by)); img.alpha_composite(cell(south(e) if not spec.get("humanoid") else
                                                                          C.load_look(f"tibia:{spec['base']}").frames["S"][0], z), (20 + W, by))
        d.text((20, by + W + 4), f"Tibia base {spec['base']} (local only); silhouettes above: ours grey, base brown, overlap white", fill=INK)
        if spec.get("block"):
            p = OUT / f"block_{spec['block']}" / "block_E.png"
            if p.exists():
                bl = Image.open(p).convert("RGBA")
                bl = bl.resize((bl.width * 2, bl.height * 2), Image.NEAREST)
                img.alpha_composite(bl, (40 + 2 * W, by))
                d.text((40 + 2 * W, by + bl.height + 4), "camera block underlay (horse camera)", fill=INK)
    return img, report


def main(argv):
    OUT.mkdir(parents=True, exist_ok=True)
    names = argv or list(ALL)
    lines = []
    for n in names:
        spec = ALL[n]()
        sheet(spec, False)[0].save(OUT / f"{spec['name']}_sketches.png")
        img, rep = sheet(spec, True)
        img.save(OUT / f"{spec['name']}_lead.png")
        lines += rep
        print("wrote", OUT / f"{spec['name']}_sketches.png", "and _lead.png")
    print("\n".join(lines))
    (OUT / "outline_overlap.txt").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main(sys.argv[1:])
