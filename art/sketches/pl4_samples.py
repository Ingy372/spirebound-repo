#!/usr/bin/env python3
"""PL4, Floor 1's last four samples, ONE picture each facing east (Jay, 2026-12-25: "knock out all of the remaining
artwork for floor 1. remember, samples."). Each keeps the idea he picked on 2026-12-23 (artwork A):

  deep     the Deep Sentinel: our stone guard grown old in the dark, crystals through the shoulders, one lamp eye,
           a pillar for a club
  shade    the Iron Shade: empty black plate, the helm floating above the collar on violet fire, lightning between
           the gauntlets
  purse    Ironpurse: an iron-banded strongbox chained high on his back, a coin sack on a chain for a flail
  teodric  Patrolman Teodric: Old Teodric before he came home; helmet lost, head bandaged, arm in a sling, a broken
           halberd for a crutch

A different Tibia figure lends each its pose, camera and proportions only; it is read from the local Tibia files
when this runs and nothing made from it is committed (pictures go under .local/). The black-outline pair for each
is written beside it for the working check, never for Jay.

  python art/sketches/pl4_samples.py [name ...]     # -> .local/review/pl4/samples/<name>/
"""
from __future__ import annotations

import colorsys
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "workbench"))
from pl4_cousins_finish import H, LINE, font, spike  # noqa: E402
from pl4_drowned_east import inside, tone, cell, outline  # noqa: E402

OUT = ROOT / ".local" / "review" / "pl4" / "samples"
SLATE = H("#161c20 #262f34 #3a464a #526062 #6e7c7a #909c96 #b8c2b8")
CRYS = (H("#f4fdff")[0], H("#9fd8f0")[0], H("#3f7fa6")[0])
BLACK = H("#101018 #20202e #343448 #4e4e68 #70708e #a0a0c0")
MAROON = H("#2a0e10 #44181a #622426 #823436 #a04a48")
HAIRD = H("#1a120c #2c1e12 #44301c #5c4226")
WOOD = H("#3a2412 #5a3a1c #7c5428 #a0723a")
IRON = H("#16181c #2a2e36 #444a56 #666e7c #8e98a6 #c0c8d2")
SACK = H("#7a6a4c #a89878 #d4c8a8 #f4eeda")
COAT = H("#3a100c #5a1a12 #7e281a #a03a26 #bc543a")
WHITE = H("#56565e #7a7a84 #a0a0aa #c2c2ca")
LEATH = H("#1c120c #30201405 #4a3220 #66482e".replace("05", ""))
LAMP = ((255, 255, 255), (170, 230, 255), (70, 150, 220))
VIO = ((255, 244, 255), (206, 150, 255), (140, 70, 230), (80, 30, 150))


def base(look):
    import construct as C
    return np.array(C.tibia_look(look).frames["E"][0]).copy()


def recolour(w, cls, ramps):
    a = w.copy()
    kind = np.full((64, 64), "", "U6")
    lum = np.zeros((64, 64))
    for y, x in zip(*np.nonzero(w[..., 3] > 0)):
        r, g, b = (int(c) for c in w[y, x, :3])
        h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        lum[y, x] = l = 0.299 * r + 0.587 * g + 0.114 * b
        kind[y, x] = "line" if l < 30 else cls(h * 360, s, v, x, y)
    for k, (ramp, lo, hi) in ramps.items():
        m = kind == k
        if m.any():
            p0, p1 = np.percentile(lum[m], 4), np.percentile(lum[m], 96)
            for y, x in zip(*np.nonzero(m)):
                a[y, x, :3] = tone(ramp, (lum[y, x] - p0) / max(1.0, p1 - p0), lo, hi)
    a[kind == "line", :3] = LINE
    return a, kind


def human(h, s, v, x, y):
    if 195 <= h <= 275 and s > 0.25:
        return "cloth"
    if s < 0.16:
        return "metal"
    if 33 <= h <= 58 and s > 0.55 and v > 0.5:
        return "hair"
    if h <= 40 and v > 0.78 and s < 0.6:
        return "skin"
    return "leath"


def fill(a, poly, shade):
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    for y in range(max(0, min(ys)), min(64, max(ys) + 1)):
        for x in range(max(0, min(xs)), min(64, max(xs) + 1)):
            if inside(poly, x + .5, y + .5):
                a[y, x] = (*shade(x, y), 255)


def rim(a, before):
    """A dark line round everything drawn here that stands outside the figure."""
    mine = (a != before).any(2) & (a[..., 3] > 0)
    pd = np.pad(mine, 1)
    near = pd[:-2, 1:-1] | pd[2:, 1:-1] | pd[1:-1, :-2] | pd[1:-1, 2:]
    a[near & (a[..., 3] == 0)] = (*LINE, 255)
    return a


def glow(a, x, y, cols):
    a[y, x] = (*cols[0], 255)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        if a[y + dy, x + dx, 3]:
            a[y + dy, x + dx, :3] = cols[1]


def deep():
    w = base(67)
    a, kind = recolour(w, lambda h, s, v, x, y: "st", {"st": (SLATE, 0, 6)})
    rng = np.random.default_rng(3)                                   # lichen in the low places
    for y, x in zip(*np.nonzero(kind == "st")):
        if rng.random() < 0.05 and (a[y, x, :3] == SLATE[1]).all():
            a[y, x, :3] = (52, 78, 64)
    before = a.copy()
    for y in range(10, 20):                                          # the old face is worn away: blank stone
        for x in range(12, 21):
            if kind[y, x] == "st":
                a[y, x, :3] = SLATE[2 + ((x + y) % 3 == 0)]
    for y in range(12, 17):                                          # one lamp eye, set on the side that looks east
        for x in range(18, 23):
            if a[y, x, 3]:
                a[y, x, :3] = SLATE[0]
    a[12:17, 18:23, :3] = LAMP[2]
    a[13:16, 19:23, :3] = LAMP[1]
    a[14, 20:23, :3] = LAMP[0]
    a[13, 21, :3] = LAMP[0]
    # crystals grown through the stone: the near shoulder, the back, the far shoulder
    for pts, w0 in (([(25, 12), (25, 5), (26, 0)], 4.0), ([(22, 11), (19, 6), (17, 2)], 3.0), ([(29, 12), (31, 7), (33, 3)], 3.0),
                    ([(12, 24), (7, 21), (3, 19)], 3.6), ([(13, 29), (8, 29), (4, 30)], 2.8), ([(11, 20), (8, 15)], 2.4),
                    ([(40, 14), (41, 9), (43, 6)], 2.4)):
        spike(a, pts, w0, 1.0, CRYS)
    # a pillar for a club, in the raised fist: a fluted drum of column, broken at the top
    P = [(40, 20), (53, 3), (60, 8), (47, 25)]
    def col(x, y):
        t = ((x - 40) * 0.79 + (y - 20) * 0.61) / 8.6                             # across the shaft
        f = int((x - 40) * 0.79 + (y - 20) * 0.61) % 3 == 1   # flutes run along it
        return tone(SLATE, 0.9 - t * 0.55 - (0.22 if f else 0), 1, 6)
    fill(a, P, col)
    for (x0, y0), (x1, y1) in (((41, 19), (47, 24)), ((52, 5), (58, 10))):          # the two bands
        for i in range(7):
            x, y = x0 + i, round(y0 + (y1 - y0) * i / 6)
            if inside(P, x + .5, y + .5):
                a[y, x, :3] = SLATE[1]
    for x, y in ((53, 3), (54, 3), (59, 8), (56, 5)):                                # the broken end
        a[y, x] = 0
    for y in range(11, 21):                                                          # the fist closes round it
        for x in range(42, 50):
            if before[y, x, 3] and 4 <= (x - 40) * 0.61 - (y - 20) * 0.79 + 0 <= 9:
                a[y, x] = before[y, x]
    return rim(a, before), w


def shade():
    w = base(268)
    a, kind = recolour(w, lambda h, s, v, x, y: "pl", {"pl": (BLACK, 1, 5)})
    head = lambda x, y: (y <= 43 and x <= 45 and x + y <= 87) or (y <= 41 and x <= 49)
    for y in range(64):
        for x in range(64):
            if a[y, x, 3] and head(x, y):
                a[y, x] = 0                                          # nobody inside: head and raised hand gone
    before = a.copy()
    for x, y in ((40, 44), (41, 43), (42, 43), (43, 42), (44, 42), (39, 45), (45, 41)):   # the empty collar's rim
        a[y, x] = (*BLACK[5], 255)
    for x, y in ((41, 44), (42, 44), (43, 43), (44, 43)):
        a[y, x] = (*BLACK[0], 255)
    for pts, w0 in (([(42, 43), (41, 38), (39, 35)], 3.4), ([(44, 42), (44, 38), (43, 36)], 2.4), ([(40, 44), (38, 40)], 2.0)):
        spike(a, pts, w0, 1.0, (VIO[1], VIO[2], VIO[3]))             # violet fire out of the collar
    a[40, 42] = (*VIO[0], 255)
    a[41, 42] = (*VIO[0], 255)
    HELM = [(33, 27), (36, 24), (41, 23), (45, 25), (46, 29), (45, 34), (41, 36), (36, 35), (33, 32)]
    fill(a, HELM, lambda x, y: tone(BLACK, 0.95 - ((x - 34) * .03 + (y - 23) * .07), 1, 5))
    for x in range(40, 46):                                          # the eye-slit, fire behind it, looking east
        a[29, x, :3] = VIO[2] if x < 44 else VIO[0]
    for y in range(31, 35):
        a[y, 43, :3] = BLACK[0]
    spike(a, [(38, 24), (35, 21), (33, 20)], 2.2, 1.0, (BLACK[5], BLACK[3], BLACK[1]))   # a bent crest
    bolt = [(47, 52), (51, 49), (50, 46), (55, 44), (53, 41), (57, 39), (54, 37), (51, 38)]
    for (x0, y0), (x1, y1) in zip(bolt, bolt[1:]):                   # lightning between the gauntlets
        n = max(abs(x1 - x0), abs(y1 - y0))
        for i in range(n + 1):
            x, y = round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)
            a[y, x] = (*VIO[0], 255)
            for dx, dy in ((1, 0), (0, 1)):
                if not a[y + dy, x + dx, 3]:
                    a[y + dy, x + dx] = (*VIO[2], 255)
    for x, y in ((47, 52), (51, 38)):
        a[y, x] = (*VIO[0], 255)
    mine = (a != before).any(2) & (a[..., 3] > 0)                    # dark rim on helm and collar only, the bolt glows bare
    pd = np.pad(mine, 1)
    near = pd[:-2, 1:-1] | pd[2:, 1:-1] | pd[1:-1, :-2] | pd[1:-1, 2:]
    yy, xx = np.mgrid[0:64, 0:64]
    a[near & (a[..., 3] == 0) & (xx <= 46) & (yy <= 37)] = (*LINE, 255)
    return a, w


def purse():
    w = base(129)
    a, kind = recolour(w, human, {"cloth": (MAROON, 0, 4), "hair": (HAIRD, 0, 3), "leath": (LEATH, 0, 3), "metal": (IRON, 0, 3)})
    before = a.copy()
    BOX = [(21, 36), (30, 26), (37, 32), (28, 42)]
    keep = before.copy()
    def wood(x, y):
        t = ((x - 21) * 0.67 - (y - 36) * 0.74) / 13.4               # along the lid
        u = ((x - 30) * 0.76 + (y - 26) * 0.65) / 9.2               # down from the lit top edge
        if abs(t - 0.2) < 0.07 or abs(t - 0.8) < 0.07 or u < 0.08 or u > 0.92:
            return tone(IRON, 0.75 - u * 0.5, 1, 5)                  # the iron bands and edges
        return tone(WOOD, 0.9 - u * 0.75 - (0.2 if int(u * 11) % 3 == 0 else 0), 0, 3)
    fill(a, BOX, wood)
    for y in range(30, 46):                                          # his head stays in front of the box
        for x in range(27, 46):
            if keep[y, x, 3] and kind[y, x] in ("hair", "skin", "line") and x + y >= 66:
                a[y, x] = keep[y, x]
    a[34, 29, :3] = a[33, 30, :3] = (240, 200, 90)                   # the lock
    a[35, 29, :3] = (150, 110, 40)
    for x in range(30, 41):                                          # a red rag round his brow
        y = 37 - (x - 30) // 4
        if a[y, x, 3] and kind[y, x] == "hair":
            a[y, x, :3] = (170, 40, 34)
    for (x0, y0), (x1, y1) in (((36, 42), (48, 49)), ((34, 46), (44, 53))):          # two leather straps hold it tight
        n = x1 - x0
        for i in range(n + 1):
            x, y = x0 + i, round(y0 + (y1 - y0) * i / n)
            if a[y, x, 3] and kind[y, x] in ("cloth", "leath"):
                a[y, x, :3] = WOOD[3]
                if a[y + 1, x, 3] and kind[y + 1, x] in ("cloth", "leath"):
                    a[y + 1, x, :3] = WOOD[0]
    a[46, 42, :3] = a[47, 43, :3] = (240, 200, 90)                   # the buckle
    haft = (WOOD[3], WOOD[2], WOOD[0])                               # a short axe in his fist, head up and forward
    spike(a, [(47, 49), (51, 44), (55, 38)], 2.2, 2.2, haft)
    BLADE = [(53, 36), (57, 33), (61, 36), (61, 41), (58, 42), (56, 39)]
    fill(a, BLADE, lambda x, y: tone(IRON, 0.35 + (x - 53) * .08 - (y - 33) * .03, 2, 5))
    for y in range(36, 42):
        a[y, 61, :3] = IRON[5]                                       # the edge
    return rim(a, before), w


def teodric():
    w = base(131)
    a, kind = recolour(w, human, {"cloth": (COAT, 1, 4), "hair": (WHITE, 0, 3), "leath": (WOOD, 0, 2), "metal": (IRON, 1, 4)})
    for y in range(44, 56):                                          # the sword at his hip is lost with the patrol
        for x in range(50, 58):
            if kind[y, x] == "metal":
                a[y, x, :3] = COAT[1 + (x + y) % 2]
    before = a.copy()
    for x, y in ((40, 42), (41, 42), (42, 42), (41, 43), (42, 43), (43, 42), (40, 43)):   # the white beard of Old Teodric
        if a[y, x, 3]:
            a[y, x, :3] = WHITE[3 if y == 42 else 2]
    for x in range(31, 44):                                          # the bandage round his bare head
        for y in (35, 36):
            yy = y + (1 if x < 35 else 0)
            if a[yy, x, 3] and kind[yy, x] in ("hair", "skin"):
                a[yy, x, :3] = (246, 242, 230) if y == 35 else (214, 206, 190)
                if y == 36 and a[yy + 1, x, 3] and kind[yy + 1, x] == "hair":
                    a[yy + 1, x, :3] = WHITE[0]
    a[36, 38, :3] = (176, 40, 34)                                    # blood through it
    a[35, 39, :3] = (176, 40, 34)
    SLING = [(42, 45), (47, 44), (49, 49), (44, 50)]
    fill(a, SLING, lambda x, y: (236, 232, 220) if (x + y) % 5 else (196, 190, 176))
    for i in range(6):                                               # its strap up to the neck
        x, y = 42 + i // 2, 44 - i // 1 // 2
        if a[y, x, 3]:
            a[y, x, :3] = (214, 208, 194)
    a[48, 47, :3] = a[49, 47, :3] = (226, 186, 150)                  # the hurt hand in it
    haft = (WOOD[3], WOOD[2], WOOD[0])
    spike(a, [(50, 33), (56, 43), (62, 55)], 2.4, 2.4, haft)         # the broken halberd he leans on
    spike(a, [(50, 33), (48, 30), (49, 28)], 2.2, 1.0, haft)         # its splintered end
    spike(a, [(51, 32), (55, 29), (57, 31), (54, 34)], 3.0, 1.2, (IRON[5], IRON[3], IRON[1]))   # what is left of the blade
    return rim(a, before), w


WHO = {"deep": ("The Deep Sentinel", deep), "shade": ("The Iron Shade", shade), "purse": ("Ironpurse", purse),
       "teodric": ("Patrolman Teodric", teodric)}


def main(names):
    work = Image.new("RGBA", (len(names) * 3 * 260, 520), (128, 128, 128, 255))
    for j, n in enumerate(names):
        title, fn = WHO[n]
        f, w = fn()
        d0 = OUT / n
        d0.mkdir(parents=True, exist_ok=True)
        Image.fromarray(f).save(d0 / "E_0.png")
        im = Image.new("RGBA", (720, 450), (50, 50, 54, 255))
        d = ImageDraw.Draw(im)
        d.text((16, 8), title + ", facing east", fill="white", font=font(19))
        d.text((16, 40), "GAME SIZE", fill="white", font=font(12))
        im.alpha_composite(cell(f, 1), (16, 58))
        im.alpha_composite(cell(f, 2), (100, 58))
        d.text((270, 40), "enlarged", fill="white", font=font(12))
        im.alpha_composite(cell(f, 6), (270, 58))
        im.convert("RGB").save(d0 / "sheet.png")
        pair = Image.new("RGBA", (520, 260), (128, 128, 128, 255))
        pair.alpha_composite(cell(outline(w), 4), (0, 0))
        pair.alpha_composite(cell(outline(f), 4), (260, 0))
        pair.convert("RGB").save(d0 / "outline_pair_working.png")
        p, q = w[..., 3] > 0, f[..., 3] > 0
        print("%-8s outline: %d px only in the base, %d only in ours, %d shared" % (n, (p & ~q).sum(), (q & ~p).sum(), (p & q).sum()))
        big = cell(f, 8)
        if n != "deep":
            big = cell(f, 16).crop((24 * 16 - 128, 20 * 16, 24 * 16 - 128 + 520, 20 * 16 + 520)).resize((520, 520))
            big = cell(f, 13).crop((22 * 13, 22 * 13, 62 * 13, 62 * 13))
        work.alpha_composite(big.crop((0, 0, 520, 520)), (j * 780, 0))
        work.alpha_composite(cell(f, 1), (j * 780 + 540, 10))
        work.alpha_composite(cell(f, 2), (j * 780 + 540, 90))
        work.alpha_composite(pair.resize((240, 120)), (j * 780 + 536, 300))
    work.convert("RGB").save(OUT / "working.png")


if __name__ == "__main__":
    main(sys.argv[1:] or list(WHO))
