#!/usr/bin/env python3
"""PL4, the Drowned Warden, ONE picture facing east (Jay, 2026-12-25, on the recoloured frost giant: "to similar
with just a recolor"; and: a sample is one drawing).

The base lends the pose, the camera and the proportions only: a Tibia giant who carries a pole across his shoulders,
both fists round it. Everything a player would know him by is ours: the pole is the shank of THE ANCHOR, with its
ring at one end and its two flukes at the other; a closed great helm with water lit behind the slit; plate gone
sea-green and rusted; weed hanging from helm, shank and flukes; a kelp-rag at the hip. The base is read from the
local Tibia files when this runs and nothing made from it is committed (pictures go under .local/).

  python art/sketches/pl4_drowned_east.py      # -> .local/review/pl4/drowned_east/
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
from pl4_cousins_finish import H, LINE, edge, font, spike  # noqa: E402

OUT = ROOT / ".local" / "review" / "pl4" / "drowned_east"
BASE = 280
SEA = H("#0c2428 #14383c #1e5054 #2c6c6c #428a86 #62aaa0 #8ccabc")
KELP = H("#0e1c10 #183018 #244824 #346232 #4a7e42")
RUST = H("#3a1a0c #5c2a12 #80401a #a45a26 #c47a3a #de9c58")
WATER = ((90, 220, 230), (210, 255, 250))
HELM = [(20, 15), (24, 12), (31, 11), (36, 13), (38, 17), (38, 24), (35, 28), (24, 28), (20, 24)]


def base():
    import construct as C
    return np.array(C.tibia_look(BASE).frames["E"][0]).copy()


def inside(poly, x, y):
    n, c = len(poly), False
    for i in range(n):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
            c = not c
    return c


def tone(ramp, t, lo, hi):
    return ramp[int(round(lo + max(0.0, min(1.0, t)) * (hi - lo)))]


def warden():
    w = base()
    a = w.copy()
    kind = np.full((64, 64), "", "U4")
    lum = np.zeros((64, 64))
    for y, x in zip(*np.nonzero(w[..., 3] > 0)):
        r, g, b = (int(c) for c in w[y, x, :3])
        h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        h *= 360
        lum[y, x] = l = 0.299 * r + 0.587 * g + 0.114 * b
        ball = (26 <= x <= 41 and y <= 14) or (26 <= x <= 40 and y >= 50 and x + y >= 78 and x < 41)
        if ball and (s < 0.2 or l < 30 or (h < 30 and s > 0.6)):
            kind[y, x] = "x"                       # the iron balls and their cups: gone, the anchor's ends go there
        elif l < 30:
            kind[y, x] = "o"
        elif x <= 24 and 10 <= h <= 40 and s > 0.68:
            kind[y, x] = "rust"                    # the pole: the anchor's shank
        elif h < 40 and s > 0.6 and v < 0.75:
            kind[y, x] = "kelp"                    # leather and loincloth: kelp rags
        else:
            kind[y, x] = "sea"                     # skin: sea-green plate
    for k, ramp, lo, hi in (("rust", RUST, 0, 5), ("kelp", KELP, 0, 4), ("sea", SEA, 0, 5)):
        m = kind == k
        p0, p1 = np.percentile(lum[m], 4), np.percentile(lum[m], 96)
        for y, x in zip(*np.nonzero(m)):
            a[y, x, :3] = tone(ramp, (lum[y, x] - p0) / max(1.0, p1 - p0), lo, hi)
    a[kind == "o", :3] = LINE
    a[kind == "x"] = 0
    rng = np.random.default_rng(7)                 # rust blooming on the plate
    for y, x in zip(*np.nonzero(kind == "sea")):
        if rng.random() < 0.035 and y > 28:
            a[y, x, :3] = RUST[3]
    before = a.copy()
    # the closed great helm
    for y in range(9, 30):
        for x in range(17, 41):
            if inside(HELM, x + .5, y + .5):
                lit = 0.62 - ((x - 20) * .020 + (y - 11) * .034)
                a[y, x] = (*tone(SEA, lit, 1, 6), 255)
    for x in range(21, 38):                        # its brow band and the seam down the face
        a[19, x, :3] = SEA[1]
    for y in range(13, 28):
        a[y, 33, :3] = SEA[2]
    for x in range(28, 38):                        # the slit, water lit behind it
        a[21, x] = (*WATER[0 if x % 3 else 1], 255)
        a[22, x, :3] = SEA[0]
    for x, y in ((23, 16), (27, 14), (36, 16), (23, 25), (29, 26)):
        a[y, x, :3] = RUST[4]                      # rivets gone to rust
    # the anchor: the ring at the top end, the crown and two flukes at the bottom end
    rust3 = (RUST[5], RUST[3], RUST[1])
    cx, cy = 31, 7
    for y in range(0, 14):
        for x in range(24, 39):
            d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
            if 2.6 <= d <= 5.2:
                a[y, x] = (*tone(RUST, 0.55 - ((x - cx) + (y - cy)) / 16, 1, 5), 255)
    spike(a, [(24, 7), (27, 7)], 3.2, 3.2, rust3)                              # the shackle between ring and shank
    spike(a, [(20, 52), (21, 57), (22, 60)], 4.6, 4.6, rust3)                  # the crown
    spike(a, [(22, 60), (15, 60), (10, 56), (8, 50)], 6.0, 2.4, rust3)         # the near arm and its fluke
    spike(a, [(22, 60), (29, 61), (35, 58), (38, 52)], 6.0, 2.4, rust3)        # the far arm and its fluke
    spike(a, [(8, 52), (5, 47), (10, 46)], 4.4, 1.0, rust3)
    spike(a, [(38, 54), (42, 49), (36, 48)], 4.4, 1.0, rust3)
    # weed: from the shank, the helm and the flukes
    weed = (KELP[4], KELP[3], KELP[1])
    for pts in ([(17, 22), (15, 26), (16, 31)], [(18, 30), (14, 34), (15, 40)], [(17, 37), (13, 41)],
                [(24, 28), (25, 32), (23, 36)], [(30, 28), (31, 33)], [(34, 27), (36, 31), (35, 35)],
                [(9, 55), (7, 59), (9, 62)], [(36, 57), (38, 61)]):
        spike(a, pts, 2.2, 1.0, weed)
    mine = (a != before).any(2) & (a[..., 3] > 0)                # the dark line round everything drawn here
    pd = np.pad(mine, 1)
    near = pd[:-2, 1:-1] | pd[2:, 1:-1] | pd[1:-1, :-2] | pd[1:-1, 2:]
    a[near & (a[..., 3] == 0)] = (*LINE, 255)
    return a


def outline(f):
    m = f[..., 3] > 0
    o = np.zeros((64, 64, 4), np.uint8)
    o[m] = (0, 0, 0, 255)
    return o


def cell(f, z):
    bg = Image.new("RGBA", (64, 64), (128, 128, 128, 255))
    bg.alpha_composite(Image.fromarray(f))
    return bg.resize((64 * z, 64 * z), Image.NEAREST)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    f, w = warden(), base()
    Image.fromarray(f).save(OUT / "E_0.png")
    im = Image.new("RGBA", (720, 450), (50, 50, 54, 255))
    d = ImageDraw.Draw(im)
    d.text((16, 8), "The Drowned Warden, facing east", fill="white", font=font(19))
    d.text((16, 40), "GAME SIZE", fill="white", font=font(12))
    im.alpha_composite(cell(f, 1), (16, 58))
    im.alpha_composite(cell(f, 2), (100, 58))
    d.text((270, 40), "enlarged", fill="white", font=font(12))
    im.alpha_composite(cell(f, 6), (270, 58))
    im.convert("RGB").save(OUT / "sheet.png")
    wk = Image.new("RGBA", (2 * 260, 260), (128, 128, 128, 255))                  # the working pair: both filled black
    wk.alpha_composite(cell(outline(w), 4), (0, 0))
    wk.alpha_composite(cell(outline(f), 4), (260, 0))
    wk.convert("RGB").save(OUT / "outline_pair_working.png")
    a, b = w[..., 3] > 0, f[..., 3] > 0
    print("outline: %d px only in the base, %d px only in ours, %d shared (%.0f%% of ours is new ground)" % ((a & ~b).sum(), (b & ~a).sum(), (a & b).sum(), 100 * (b & ~a).sum() / b.sum()))
    print(OUT / "sheet.png")


if __name__ == "__main__":
    main()
