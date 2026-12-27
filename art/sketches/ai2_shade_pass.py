#!/usr/bin/env python3
"""AI2, shading only, on two east pictures whose stance already fits (the lead, after onepic.py): the Glass Fox had
too few highlights and too little light on its top; the Heron King's body was too even and in too many colours.
No outline, pose or part is changed.

  Glass Fox: every pixel on the top of a form (the first two under an upper edge) goes one or two steps up its own
  blue ramp, and the under-side one step down; a few short glints on the crown, back and tail.
  Heron King: its greys are gathered into seven tones and its golds into four, then the same top light and
  under-shade, so the body turns from light back to dark belly.

  python art/sketches/ai2_shade_pass.py      # -> .local/review/season2/<name>/shade/{E_0.png, sample.png}
"""
from __future__ import annotations

import colorsys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
S2 = ROOT / ".local" / "review" / "season2"
FOX = [(22, 44, 92), (44, 84, 140), (80, 128, 184), (132, 178, 220), (196, 226, 244), (226, 242, 252)]
GREY = [(30, 36, 50), (54, 64, 82), (77, 89, 110), (120, 130, 148), (160, 168, 182), (191, 196, 207), (220, 224, 232)]
GOLD = [(110, 74, 18), (156, 108, 28), (206, 160, 60), (240, 204, 100)]


def lum(p):
    return (int(p[0]) * 3 + int(p[1]) * 4 + int(p[2])) / 8


def nearest(p, ramp):
    return min(range(len(ramp)), key=lambda i: sum((int(p[c]) - ramp[i][c]) ** 2 for c in range(3)))


def depths(solid):
    """for every pixel: how many solid pixels lie above it before the form's upper edge, and below before its lower"""
    top = np.zeros(solid.shape, int)
    bot = np.zeros(solid.shape, int)
    for x in range(64):
        n = 0
        for y in range(64):
            n = n + 1 if solid[y, x] else 0
            top[y, x] = n
        n = 0
        for y in range(63, -1, -1):
            n = n + 1 if solid[y, x] else 0
            bot[y, x] = n
    return top, bot


def fox():
    f = np.array(Image.open(S2 / "glass_fox" / "E_0.png").convert("RGBA"))
    out = f.copy()
    idx = np.full(f.shape[:2], -1)
    for y, x in zip(*np.nonzero(f[..., 3])):
        p = tuple(int(v) for v in f[y, x, :3])
        if p in FOX:
            idx[y, x] = FOX.index(p)
    top, bot = depths(idx >= 0)
    for y, x in zip(*np.nonzero(idx >= 0)):
        i = idx[y, x]
        if top[y, x] == 1:
            i = min(4, i + 2)
        elif top[y, x] == 2:
            i = min(4, i + 1)
        elif bot[y, x] <= 2 and top[y, x] > 4:
            i = max(0, i - 1)
        out[y, x, :3] = FOX[i]
    ys, xs = np.nonzero(idx >= 0)
    rng = np.random.default_rng(5)
    rim = [(y, x) for y, x in zip(ys, xs) if top[y, x] == 1 and x % 5 == int(rng.integers(0, 5))]
    for y, x in rim[:9]:                                              # short glints along the top
        out[y, x, :3] = FOX[5]
        if idx[y, x + 1] >= 0 and top[y, x + 1] == 1:
            out[y, x + 1, :3] = (255, 255, 255)
    return f, out


def heron():
    f = np.array(Image.open(S2 / "heron_king" / "E_0.png").convert("RGBA"))
    out = f.copy()
    kind = np.zeros(f.shape[:2], int)                                 # 1 grey feathers, 2 gold
    for y, x in zip(*np.nonzero(f[..., 3])):
        p = f[y, x]
        h, s, v = colorsys.rgb_to_hsv(p[0] / 255, p[1] / 255, p[2] / 255)
        if v < 0.11:
            continue                                                  # the outline and the black crest
        if s < 0.3:
            kind[y, x] = 1
        elif 25 <= h * 360 <= 60:
            kind[y, x] = 2
    top, bot = depths(kind == 1)
    for y, x in zip(*np.nonzero(kind == 1)):
        i = nearest(f[y, x], GREY)
        if top[y, x] <= 2:
            i = min(6, i + 1)
        elif bot[y, x] <= 3 and top[y, x] > 3:
            i = max(0, i - 2)
        elif bot[y, x] <= 6 and top[y, x] > 6:
            i = max(0, i - 1)
        out[y, x, :3] = GREY[i]
    for y, x in zip(*np.nonzero(kind == 2)):
        out[y, x, :3] = GOLD[nearest(f[y, x], GOLD)]
    return f, out


def count(a):
    return len({tuple(int(v) for v in p[:3]) for p in a[a[..., 3] > 0]})


def main():
    for name, fn, title in (("glass_fox", fox, "The Glass Fox"), ("heron_king", heron, "The Heron King")):
        old, new = fn()
        d = S2 / name / "shade"
        d.mkdir(parents=True, exist_ok=True)
        Image.fromarray(new).save(d / "E_0.png")
        im = Image.new("RGBA", (12 + 2 * 400, 500), (128, 128, 128, 255))
        dr = ImageDraw.Draw(im)
        dr.text((12, 6), f"{title}, facing east: shading only. Game size first, then enlarged.", fill=(255, 255, 255))
        for i, (label, c) in enumerate((("NEW shading", new), ("as it was", old))):
            im.alpha_composite(Image.fromarray(c), (12 + i * 400, 24))
            dr.text((84 + i * 400, 50), label, fill=(255, 255, 255))
            im.alpha_composite(Image.fromarray(c).resize((384, 384), Image.NEAREST), (12 + i * 400, 100))
        im.convert("RGB").save(d / "sample.png")
        same = ((old[..., 3] > 0) == (new[..., 3] > 0)).all()
        print(name, "colours", count(old), "->", count(new), "| outline unchanged:", bool(same), "|", d / "sample.png")


if __name__ == "__main__":
    main()
