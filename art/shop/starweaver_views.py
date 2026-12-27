#!/usr/bin/env python3
"""The Starweaver's south, north and west views (roadmap SH5; her east is approved): the same hand pass her east got,
on the model's own frames. Every pixel is ours; nothing here starts from a Tibia sprite.

  python art/shop/starweaver_views.py   -> art/shop/out/starweaver_views/{E,S,N,W}_0.png, sheet.png

What the hand pass does in each view, as in the east: the model's moon (a blob at game size) is taken off and a
crescent drawn standing on her brow; the stars come off as specks and are drawn as joined constellations; the star
in her hand is drawn as a star; facing south she gets her eyes, facing west one eye.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "art" / "output" / "shop_starweaver" / "frames"
OUT = ROOT / "art" / "shop" / "out" / "starweaver_views"
K = (16, 12, 24, 255)
MOON, MOON_SH = (255, 252, 226, 255), (214, 196, 132, 255)
STAR, RAY, THREAD = (255, 255, 255, 255), (188, 208, 255, 255), (112, 140, 226, 255)
SKIN, SKIN_SH, EYE = (206, 142, 110, 255), (150, 92, 70, 255), (40, 24, 30, 255)
ROBE = (30, 38, 110, 255)
# the east crescent, opening forward (right); west is its mirror; south and north see it face on, horns up
SIDE = ["...XX..", "..XX...", ".XX....", ".XX....", ".XXX..X", "..sXXXX", "...sss."]
FRONT = ["X.......X", "XX.....XX", ".XXX.XXX.", "..XXXXX..", "...sss..."]      # a moon on its back, as a bowl


def is_moon(c):
    return c[3] > 0 and c[0] > 170 and c[1] > 150 and int(c[0]) - int(c[2]) > 22 and int(c[1]) - int(c[2]) > 8      # gold to pale gold; not skin, not lilac


def is_white(c):
    return c[3] > 0 and c[0] > 150 and c[1] > 180 and c[2] > 235


def is_dark(c):
    return c[3] > 0 and tuple(int(q) for q in c[:3]) == K[:3]      # the outline only: the robe's deep navy is not outline


def reline(a):
    """One dark pixel round the figure wherever colour meets empty space; dark pixels left with no colour beside them go."""
    solid = a[..., 3] > 0
    dark = solid & (a[..., 0] == K[0]) & (a[..., 1] == K[1]) & (a[..., 2] == K[2])
    col = solid & ~dark
    p = np.pad(col, 1)
    near = p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:] | p[:-2, :-2] | p[:-2, 2:] | p[2:, :-2] | p[2:, 2:]
    a[dark & ~near] = (0, 0, 0, 0)
    near4 = p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
    a[~(a[..., 3] > 0) & near4] = K
    return a


def moon_off(a, box):
    x0, y0, x1, y1 = box
    for y in range(y0, y1):
        for x in range(x0, x1):
            if is_moon(a[y, x]):
                a[y, x] = (0, 0, 0, 0)
    for _ in range(3):                                             # the blob's own outline goes with it: dark pixels in the
        for y in range(y0, y1):                                    # box that no longer have colour beside them
            for x in range(x0, x1):
                c = a[y, x]
                if c[3] and int(c[0]) + int(c[1]) + int(c[2]) < 110:
                    near = a[max(0, y - 1):y + 2, max(0, x - 1):x + 2].reshape(-1, 4)
                    if not any(q[3] and int(q[0]) + int(q[1]) + int(q[2]) >= 110 for q in near):
                        a[y, x] = (0, 0, 0, 0)


def crescent(a, rows, ox, oy, flip=False):
    for j, row in enumerate(rows):
        row = row[::-1] if flip else row
        for i, ch in enumerate(row):
            if ch != ".":
                a[oy + j, ox + i] = MOON if ch == "X" else MOON_SH


def whites_to(a, box, colour):
    x0, y0, x1, y1 = box
    for y in range(y0, y1):
        for x in range(x0, x1):
            if is_white(a[y, x]):
                a[y, x] = colour


def constellation(a, stars, name):
    for (x0, y0), (x1, y1) in zip(stars, stars[1:]):
        n = max(abs(x1 - x0), abs(y1 - y0))
        for k in range(n + 1):
            x, y = round(x0 + (x1 - x0) * k / n), round(y0 + (y1 - y0) * k / n)
            if a[y, x, 3] and not is_dark(a[y, x]):
                a[y, x] = THREAD
    for x, y in stars:
        for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            if a[y + dy, x + dx, 3] == 0 or is_dark(a[y + dy, x + dx]):
                print(f"   {name}: star at {x},{y} hangs off the robe at {x + dx},{y + dy}")
        a[y, x] = STAR
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if a[y + dy, x + dx, 3] and not is_dark(a[y + dy, x + dx]):
                a[y + dy, x + dx] = RAY


def hand_star(a, x, y):
    a[y, x] = STAR
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        a[y + dy, x + dx] = STAR
        a[y + 2 * dy, x + 2 * dx] = RAY
    for dx, dy in ((1, 1), (-1, -1), (1, -1), (-1, 1)):
        a[y + dy, x + dx] = RAY


FACE = {"l": (233, 187, 155, 255), "m": (216, 162, 130, 255), "S": (175, 113, 84, 255), "M": (140, 70, 66, 255), "E": EYE, "K": K}


def face(a, ox, oy, rows):
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch != ".":
                a[oy + j, ox + i] = FACE[ch]


def south(a):
    moon_off(a, (22, 24, 31, 34))
    a = reline(a)
    crescent(a, FRONT, 25, 26)
    # Her face (the lead, 2026-12-26 night: "two eyes and a mouth line where Tibia's citizen woman has them; now it
    # reads as a dark patch"). Measured beside look 136, never drawn over: a face five to six pixels wide under the
    # fringe, light skin, the eyes low and wide apart, a short mouth line, a shaded far cheek.
    face(a, 31, 38, ["..mllm.", "lEllEm.", "mllllS.", ".mMMmS.", "..SS..."])
    whites_to(a, (22, 44, 31, 53), (0, 0, 0, 0))                   # the star in her hand: a blob in the render
    a = reline(a)
    hand_star(a, 26, 48)
    whites_to(a, (38, 51, 49, 63), (150, 160, 200, 255))           # the front seam: silver, the stitched stars drawn on it
    constellation(a, [(42, 54), (44, 57), (46, 60)], "S seam")
    constellation(a, [(51, 51), (55, 54), (53, 58), (58, 59)], "S skirt")
    return reline(a)


def north(a):
    moon_off(a, (22, 22, 31, 37))
    a = reline(a)
    crescent(a, FRONT, 26, 26)
    whites_to(a, (42, 26, 49, 35), (0, 0, 0, 0))                   # the star she holds up
    a = reline(a)
    hand_star(a, 46, 31)
    whites_to(a, (52, 42, 64, 57), (150, 160, 200, 255))           # the train's hem: silver, not specks of white
    constellation(a, [(46, 40), (50, 43), (47, 47), (52, 50)], "N star-cloth")
    constellation(a, [(42, 53), (46, 56), (51, 55)], "N skirt")
    return reline(a)


def west(a):
    moon_off(a, (19, 26, 35, 34))
    whites_to(a, (21, 30, 27, 33), (0, 0, 0, 0))
    a = reline(a)
    crescent(a, SIDE, 23, 25, flip=True)
    # Her face in profile (the lead: "brow, eye and chin"): the fringe's dark edge is the brow, one eye under it, a
    # nose pixel forward, the chin below; lightest at the front, shaded toward the hair.
    face(a, 26, 38, [".llmS", "KlEmS", ".mlmS", "..SS."])
    constellation(a, [(46, 49), (50, 52), (47, 56), (52, 59)], "W star-cloth")
    constellation(a, [(39, 50), (42, 54), (40, 58)], "W skirt")
    return reline(a)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    east = Image.open(ROOT / "art" / "shop" / "out" / "starweaver2" / "E_0.png").convert("RGBA")
    east.save(OUT / "E_0.png")
    z = 6
    sheet = Image.new("RGBA", (4 * 64 + 12 + 4 * (64 * z + 6), 64 * z + 12), (128, 128, 128, 255))
    for i, (v, fn) in enumerate((("E", None), ("S", south), ("N", north), ("W", west))):
        if fn:
            print(v)
            a = fn(np.array(Image.open(SRC / f"{v}_0.png").convert("RGBA")))
            Image.fromarray(a).save(OUT / f"{v}_0.png")
        im = Image.open(OUT / f"{v}_0.png").convert("RGBA")
        sheet.alpha_composite(im, (i * 67, 64 * z - 70))           # game size first
        sheet.alpha_composite(im.resize((64 * z, 64 * z), Image.NEAREST), (4 * 64 + 12 + i * (64 * z + 6), 0))
    sheet.save(OUT / "sheet.png")
    print(OUT)


if __name__ == "__main__":
    main()
