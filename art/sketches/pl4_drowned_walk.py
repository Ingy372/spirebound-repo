#!/usr/bin/env python3
"""PL4, the Drowned Warden: the other three views and the walk, after Jay's yes to the east picture
("approve pl4-drowned-warden-anchor-east", 2026-12-25).

The same figure in every view: the anchor across his shoulders (ring at one end, crown and two flukes at the other),
the closed great helm with lit water behind the slit, sea-green plate with rust, weed. Helm, ring, crown and weed
are found again on every step of the walk by matching the body under them, so they ride with him. The base is read
from the local Tibia files when this runs and nothing made from it is committed (pictures go under .local/).

  python art/sketches/pl4_drowned_walk.py      # -> .local/review/pl4/drowned_walk/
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
from pl4_cousins_finish import LINE, font, spike  # noqa: E402
from pl4_drowned_east import BASE, SEA, KELP, RUST, WATER, inside, tone, cell  # noqa: E402
from pl4_vault_giant import _gray, ride  # noqa: E402

OUT = ROOT / ".local" / "review" / "pl4" / "drowned_walk"
UP = [[(0, 0), (-7, 0), (-12, -4), (-14, -10)], [(0, 0), (7, 1), (13, -2), (16, -8)]]        # flukes of a hanging anchor
SIDE = [[(0, 0), (1, -7), (-2, -12), (-7, -14)], [(0, 0), (1, 7), (-2, 12), (-7, 14)]]       # of one lying on its side
VIEWS = {
    "E": dict(helm=[(20, 15), (24, 12), (31, 11), (36, 13), (38, 17), (38, 24), (35, 28), (24, 28), (20, 24)],
              slit=(28, 37, 21), seam=33, ring=(31, 7), shackle=[(24, 7), (27, 7)], stem=[(20, 52), (21, 57), (22, 60)], arms=UP,
              weed=[("h", [(24, 28), (25, 32), (23, 36)]), ("h", [(30, 28), (31, 33)]), ("h", [(34, 27), (36, 31), (35, 35)]),
                    ("c", [(17, 22), (15, 26), (16, 31)]), ("c", [(18, 30), (14, 34), (15, 40)]), ("c", [(17, 37), (13, 41)]),
                    ("c", [(9, 55), (7, 59), (9, 61)]), ("c", [(36, 57), (38, 61)])]),
    "W": dict(helm=[(5, 26), (8, 21), (14, 20), (18, 23), (19, 33), (15, 38), (8, 38), (5, 33)],
              slit=(5, 13, 29), seam=9, ring=(31, 9), shackle=[(23, 8), (26, 8)], stem=[(20, 51), (21, 55), (22, 58)], arms=UP,
              weed=[("h", [(8, 38), (7, 42), (9, 46)]), ("h", [(13, 38), (13, 43)]), ("h", [(17, 36), (18, 41), (17, 44)]),
                    ("c", [(23, 22), (25, 27), (24, 32)]), ("c", [(23, 34), (26, 39), (25, 44)]),
                    ("c", [(9, 53), (7, 57), (9, 60)]), ("c", [(36, 55), (38, 60)])]),
    "N": dict(helm=[(20, 9), (24, 5), (31, 4), (36, 7), (37, 13), (35, 17), (22, 17), (20, 14)],
              slit=None, seam=None, ring=(7, 28), shackle=[(6, 19), (6, 22)], stem=[(50, 18), (54, 19), (57, 20)], arms=SIDE,
              weed=[("h", [(23, 17), (22, 21), (24, 25)]), ("h", [(29, 17), (29, 22)]), ("h", [(34, 17), (35, 21), (34, 24)]),
                    ("c", [(52, 9), (50, 13), (51, 16)]), ("c", [(52, 31), (50, 36)]), ("r", [(5, 33), (4, 37), (6, 40)])]),
    "S": dict(helm=[(9, 24), (13, 20), (20, 20), (24, 24), (24, 33), (20, 38), (13, 38), (9, 34)],
              slit=(11, 21, 30), seam=16, ring=(7, 30), shackle=[(6, 22), (6, 24)], stem=[(49, 20), (53, 21), (56, 22)], arms=SIDE,
              weed=[("h", [(11, 37), (10, 41), (12, 45)]), ("h", [(16, 38), (16, 43)]), ("h", [(21, 37), (22, 41), (21, 45)]),
                    ("c", [(51, 11), (49, 15), (50, 18)]), ("c", [(51, 33), (49, 38)]), ("r", [(5, 35), (4, 39), (6, 42)])]),
}
SHANK = {"E": (0, 0, 24, 63), "W": (16, 0, 24, 63), "N": (2, 14, 56, 23), "S": (2, 15, 54, 24)}     # where the pole runs
POS = {}
_LOOK = {}


def base(view, step=0):
    if not _LOOK:
        import construct as C
        _LOOK["l"] = C.tibia_look(BASE)
    return np.array(_LOOK["l"].frames[view][step]).copy()


def sh(pts, d):
    return [(min(61, max(2, x + d[0])), min(61, max(2, y + d[1]))) for x, y in pts]


SPAN = {}


def warden(view, step=0):
    V = VIEWS[view]
    w = base(view, step)
    a = w.copy()
    op = w[..., 3] > 0
    kind = np.full((64, 64), "", "U4")
    lum = np.zeros((64, 64))
    hsv = {}
    grey = np.zeros((64, 64), bool)
    for y, x in zip(*np.nonzero(op)):
        r, g, b = (int(c) for c in w[y, x, :3])
        h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        hsv[y, x] = (h * 360, s, v)
        lum[y, x] = 0.299 * r + 0.587 * g + 0.114 * b
        grey[y, x] = s < 0.2 and lum[y, x] > 45
    big = np.zeros((64, 64), bool)                           # the iron balls: clumps of grey (not an eye's two pixels)
    for y, x in zip(*np.nonzero(grey)):
        if grey[max(0, y - 2):y + 3, max(0, x - 2):x + 3].sum() >= 8:
            big[y, x] = True
    pd = np.pad(big, 4)
    zone = np.zeros((64, 64), bool)
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            if dx * dx + dy * dy <= 16:
                zone |= pd[4 + dy:68 + dy, 4 + dx:68 + dx]
    for (y, x), (h, s, v) in hsv.items():
        l = lum[y, x]
        if zone[y, x] and (s < 0.2 or l < 30 or (h < 30 and s > 0.6)):
            kind[y, x] = "x"                                 # the balls and their cups: gone, the anchor's ends go there
        elif l < 30:
            kind[y, x] = "o"
        elif h <= 45 and s > 0.5 and SHANK[view][0] <= x <= SHANK[view][2] and SHANK[view][1] <= y <= SHANK[view][3]:
            kind[y, x] = "rust"                              # the pole: the anchor's shank
        elif h < 40 and s > 0.6 and v < 0.75:
            kind[y, x] = "kelp"
        else:
            kind[y, x] = "sea"
    for k, ramp, lo, hi in (("rust", RUST, 0, 5), ("kelp", KELP, 0, 4), ("sea", SEA, 0, 5)):
        m = kind == k
        if not m.any():
            continue
        if step == 0 or (view, k) not in SPAN:
            SPAN[view, k] = (np.percentile(lum[m], 4), np.percentile(lum[m], 96))
        p0, p1 = SPAN[view, k]
        for y, x in zip(*np.nonzero(m)):
            a[y, x, :3] = tone(ramp, (lum[y, x] - p0) / max(1.0, p1 - p0), lo, hi)
    a[kind == "o", :3] = LINE
    a[kind == "x"] = 0
    for (y, x), (h, s, v) in hsv.items():                    # rust blooming on the plate, on the same spots of him every step
        if kind[y, x] == "sea" and int(w[y, x, 0]) * 7 + int(w[y, x, 1]) * 13 + int(w[y, x, 2]) * 29 + 0 == 0:
            pass
        if kind[y, x] == "sea" and (int(w[y, x, 0]) * 7 + int(w[y, x, 1]) * 13 + int(w[y, x, 2]) * 29) % 31 == 0:
            a[y, x, :3] = RUST[3]
    before = a.copy()
    # where helm, ring and crown have gone on this step
    hx = sum(p[0] for p in V["helm"]) / len(V["helm"])
    hy = sum(p[1] for p in V["helm"]) / len(V["helm"])
    off = {"h": (0, 0), "r": (0, 0), "c": (0, 0)}
    if step:
        g0, g = _gray(base(view, 0)), _gray(w)
        off["h"] = ride(g0, g, (hx, hy), 6, 6)
        end = V["stem"][0]
        inner = (min(52, max(11, end[0])), min(52, max(11, end[1])))
        off["c"] = ride(g0, g, inner, 6, 6)
        rs = V["shackle"][0]
        off["r"] = ride(g0, g, (min(52, max(11, rs[0])), min(52, max(11, rs[1]))), 6, 6)
    POS[view, step] = dict(off)
    helm = sh(V["helm"], off["h"])
    x0, y0 = min(p[0] for p in helm), min(p[1] for p in helm)
    for y in range(64):
        for x in range(64):
            if inside(helm, x + .5, y + .5):
                a[y, x] = (*tone(SEA, 0.62 - ((x - x0) * .020 + (y - y0) * .034), 1, 6), 255)
    if V["slit"]:
        sx0, sx1, sy = V["slit"]
        dx, dy = off["h"]
        for x in range(x0 + 1, x0 + (max(p[0] for p in helm) - x0) - 1):      # the brow band
            if inside(helm, x + .5, sy + dy - 2 + .5):
                a[sy + dy - 2, x, :3] = SEA[1]
        for y in range(y0 + 2, max(p[1] for p in helm) - 1):                  # the seam down the face
            if inside(helm, V["seam"] + dx + .5, y + .5):
                a[y, V["seam"] + dx, :3] = SEA[2]
        for x in range(sx0, sx1 + 1):                                         # the slit, water lit behind it
            if inside(helm, x + dx + .5, sy + dy + .5):
                a[sy + dy, x + dx] = (*WATER[0 if x % 3 else 1], 255)
                a[sy + dy + 1, x + dx, :3] = SEA[0]
    else:
        for x in range(x0 + 2, max(p[0] for p in helm) - 1, 4):               # the back of the helm: three plates
            for y in range(y0 + 3, max(p[1] for p in helm)):
                if inside(helm, x + .5, y + .5):
                    a[y, x, :3] = SEA[2]
    rust3 = (RUST[5], RUST[3], RUST[1])
    cx, cy = V["ring"][0] + off["r"][0], V["ring"][1] + off["r"][1]
    for y in range(max(0, cy - 6), min(64, cy + 7)):
        for x in range(max(0, cx - 6), min(64, cx + 7)):
            d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
            if 2.6 <= d <= 5.2:
                a[y, x] = (*tone(RUST, 0.55 - ((x - cx) + (y - cy)) / 16, 1, 5), 255)
    spike(a, sh(V["shackle"], off["r"]), 3.2, 3.2, rust3)
    stem = sh(V["stem"], off["c"])
    spike(a, stem, 4.6, 4.6, rust3)
    crown = V["stem"][-1]
    for arm in V["arms"]:
        pts = sh([(crown[0] + p[0], crown[1] + p[1]) for p in arm], off["c"])
        spike(a, pts, 6.0, 2.4, rust3)
        tip, prev = pts[-1], pts[-2]
        ux, uy = tip[0] - prev[0], tip[1] - prev[1]
        n = max(1.0, (ux * ux + uy * uy) ** 0.5)
        ux, uy = ux / n, uy / n
        barb = [(tip[0] - uy * 3 - ux, tip[1] + ux * 3 - uy), (tip[0] + ux * 3, tip[1] + uy * 3), (tip[0] + uy * 3 - ux, tip[1] - ux * 3 - uy)]
        spike(a, sh([(round(p[0]), round(p[1])) for p in barb], (0, 0)), 3.4, 1.0, rust3)
    weed = (KELP[4], KELP[3], KELP[1])
    for on, pts in V["weed"]:
        spike(a, sh(pts, off[on]), 2.6, 1.0, weed)
    mine = (a != before).any(2) & (a[..., 3] > 0)
    pd = np.pad(mine, 1)
    near = pd[:-2, 1:-1] | pd[2:, 1:-1] | pd[1:-1, :-2] | pd[1:-1, 2:]
    a[near & (a[..., 3] == 0)] = (*LINE, 255)
    return a


def publish(title, fn, out):
    """Frames, the four-view sheet with the walk under it, and two lossless films, for any figure fn(view, step)."""
    import clearfilm
    (out / "frames").mkdir(parents=True, exist_ok=True)
    fr = {}
    for v in "NESW":
        for i in range(9):
            fr[v, i] = fn(v, i)
            Image.fromarray(fr[v, i]).save(out / "frames" / f"{v}_{i}.png")
    im = Image.new("RGBA", (4 * 262 + 30, 150 + 262 + 4 * 68 + 40), (50, 50, 54, 255))
    d = ImageDraw.Draw(im)
    d.text((16, 8), title + ": north, east, south, west, and the walk", fill="white", font=font(19))
    d.text((16, 40), "GAME SIZE", fill="white", font=font(12))
    for j, v in enumerate("NESW"):
        im.alpha_composite(cell(fr[v, 0], 1), (16 + j * 74, 58))
        im.alpha_composite(cell(fr[v, 0], 4), (16 + j * 262, 150))
    d.text((16, 132), "enlarged: standing", fill="white", font=font(13))
    d.text((16, 420), "the walk at game size: 8 steps, north, east, south, west", fill="white", font=font(13))
    for r_, v in enumerate("NESW"):
        for i in range(1, 9):
            im.alpha_composite(cell(fr[v, i], 1), (16 + (i - 1) * 68, 440 + r_ * 68))
    im.convert("RGB").save(out / "views.png")
    for z in (1, 4):
        pics = []
        for i in list(range(1, 9)) * 3:
            c = Image.new("RGBA", (4 * 64 * z, 64 * z), (128, 128, 128, 255))
            for j, v in enumerate("NESW"):
                c.alpha_composite(cell(fr[v, i], z), (j * 64 * z, 0))
            pics.append(np.array(c.convert("RGB")))
        clearfilm.save(pics, str(out / f"walk_{z}x.webp"), 110)
    return fr


def main():
    fr = publish("The Drowned Warden", warden, OUT)
    for v in "NESW":
        print(v, "helm / crown offsets over the 8 steps:", [(POS[v, i]["h"], POS[v, i]["c"]) for i in range(1, 9)])
    old = np.array(Image.open(ROOT / ".local/review/pl4/drowned_east/E_0.png").convert("RGBA"))
    print("east standing vs the approved picture: %d of 4096 pixels differ" % int((old != fr["E", 0]).any(2).sum()))
    print(OUT / "views.png")


if __name__ == "__main__":
    main()
