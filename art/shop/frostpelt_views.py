#!/usr/bin/env python3
"""The Frostpelt Hunter's south, north and west views, with their live motion (roadmap SH5; his east is approved:
Jay, 2026-12-27, "approve"). Every pixel is ours: the model's own frames with a hand pass, as his east had.

  python art/shop/frostpelt_views.py   -> art/shop/out/frostpelt_views/{E,S,N,W}_0.png, {E,S,N,W}/f_NN.png,
                                           sheet.png, film_four.png

East is the approved picture, copied and not touched (its live loop too). What the hand pass does in the others:
  south  the model wore the wolf's head as a mask hung in front of him with his face beside it. Now the wolf's head
         lies on top of his own, pointing at us: two ears, two ice-blue eyes, a snout over his brow with a dark nose
         and two fangs; his face under it in the east face's skin, two eyes, a mouth;
  west   the head is the approved east head turned the other way (ears behind, snout over his brow, one ice eye,
         his profile under it with one eye);
  north  the model showed the wolf's eyes and his skin from behind. Now the back of the hood: two ears and fur;
  all    tufts of fur in blue-grey on the pelt, as in the east.
The live motion is the east's: icy light running down the pelt's edge, the hood's eyes swelling and fading (not
facing north, where no eye shows), one small breath at his mouth (south and west).
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SRC = ROOT / "art" / "output" / "shop_frostpelt_hunter" / "frames"
EAST = HERE / "out" / "frostpelt_hunter2" / "E_0.png"
EAST_LIVE = HERE / "out" / "frostpelt_hunter_live"
OUT = HERE / "out" / "frostpelt_views"
N = 8
P = {"K": (30, 20, 17, 255), "W": (246, 248, 251, 255), "w": (236, 241, 248, 255), "e": (227, 234, 244, 255), "c": (202, 211, 225, 255),
     "a": (163, 173, 191, 255), "g": (123, 134, 156, 255), "d": (84, 96, 122, 255), "I": (120, 220, 255, 255), "n": (14, 15, 23, 255),
     "F": (255, 255, 255, 255), "l": (226, 176, 140, 255), "m": (199, 137, 105, 255), "s": (150, 92, 70, 255), "E": (40, 24, 30, 255),
     "h": (56, 59, 77, 255), "_": (0, 0, 0, 0)}

# rows of letters from (x0, y0); "." leaves the pixel as the model has it, "_" empties it
SOUTH = (23, 24, ["....___K______K__",
                  "....__KwK____KwK_",
                  "______KwcK__KcwK_",
                  "______KwwcKKcwwK.",
                  "_____KwwWWWWWWwcK",
                  "_____KwIhWWWWhIcK",        # the hood's two ice eyes
                  "_____KeeWWWWWWcaK",
                  "______KecWnnWcaK.",        # its nose
                  "______KKaFccFaKK.",        # two fangs
                  "______KdKKKKKKdK.",        # the dark under the hood, over his brow
                  "______KwssmmssaK.",
                  "______KwmlllllaK.",
                  "______KwlEllElaK.",        # his eyes
                  "______KwmllllmaK.",
                  "______Kwwmssmwc..",        # his mouth
                  "_______Kwwmmwc...",
                  "_______KwwWWwc...",        # the ruff under his chin
                  "_______KwWWwac..."])
NORTH = (22, 23, ["..____K_____K____",
                  ".._._KwK___KwK___",
                  "..___KwcK_KcaK___",
                  "..___KwwcKcwaK___",
                  "..__KwwwwcwwcaK__",
                  "..__KwWWwcwWcaK__",
                  "..._KwWWWwcWWcagK_"[:17],
                  "..._KwWaWWcWWcagK"[:17],
                  "...KeWWWcWWaWcagK"[:17],
                  "...KeeWWWcWWWcagK"[:17],
                  "____KecWWaWWccaK.",
                  "_____KKeccccaKKg.",
                  "...KK............"])
TUFT = ((0, 0, "a"), (1, 1, "a"), (2, 1, "c"), (-1, 1, "c"), (1, 2, "g"))
EDGE = {"S": lambda xx, yy: yy > 42, "N": lambda xx, yy: yy > 37, "W": lambda xx, yy: (xx > 38) & (yy > 38)}
BREATH = {"S": [(-1, 1), (-2, 2), (-3, 2), (-3, 3), (-4, 4)], "W": [(-1, 0), (-2, -1), (-3, -1), (-4, -2), (-5, -3)]}
MOUTH = {"S": (31, 41), "W": (27, 40)}


def put(a, block):
    x0, y0, rows = block
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch != ".":
                a[y0 + j, x0 + i] = P[ch]


def tufts(a, keep_out):
    """Tufts of fur where the pelt is one flat white: a short shadow under a lock, as in the east."""
    pale = (a[..., 3] > 0) & (a[..., 0] > 195) & (a[..., 1] > 200) & (a[..., 2] > 215)
    done = []
    for y in range(6, 60, 4):
        for x in range(6 + (y // 4 % 2) * 3, 60, 6):
            if keep_out(x, y) or not pale[y - 1:y + 4, x - 2:x + 4].all():
                continue
            for dx, dy, ch in TUFT:
                a[y + dy, x + dx] = P[ch]
            done.append((x, y))
    return done


def south():
    a = np.array(Image.open(SRC / "S_0.png").convert("RGBA"))
    put(a, SOUTH)
    tufts(a, lambda x, y: y < 43 and x < 41)
    return a


def north():
    a = np.array(Image.open(SRC / "N_0.png").convert("RGBA"))
    put(a, NORTH)
    tufts(a, lambda x, y: y < 36 and x < 40)
    return a


def west():
    """The approved east head, turned the other way, on the model's west body."""
    a = np.array(Image.open(SRC / "W_0.png").convert("RGBA"))
    e = np.array(Image.open(EAST).convert("RGBA"))
    a[26:37, 27:41] = 0                                             # the model's head (a dome and a strip of ice)
    a[37:42, 27:34] = 0                                             # and his face under it
    for y in range(26, 42):
        for x in (range(24, 46) if y < 37 else range(34, 41)):      # the head, then the face under it
            if e[y, x, 3]:
                a[y, 67 - x] = e[y, x]
    tufts(a, lambda x, y: y < 42 and x < 44)
    return a


def live(base, v):
    r, g, b = (base[..., i].astype(int) for i in range(3))
    solid = base[..., 3] > 0
    yy, xx = np.indices(base.shape[:2])
    ice = solid & (r < 160) & (g > 190) & (b > 230)               # the wolf hood's eyes
    dark = solid & (r + g + b < 150)
    pale = solid & (r > 190) & (g > 200) & (b > 215)
    near = np.zeros_like(solid)                                   # pale fur lying against the outline
    for dy, dx in ((0, -1), (1, 0), (1, -1), (0, 1)):
        near |= np.roll(np.roll(dark, -dy, 0), -dx, 1)
    edge = pale & near & EDGE[v](xx, yy)
    ICE = np.array([120, 220, 255])
    frames = []
    for f in range(N):
        a = base.copy()
        for y, x in zip(*np.nonzero(edge)):                       # icy light swells and fades along the pelt's edge, running down it
            t = 0.5 + 0.5 * math.sin(2 * math.pi * (f / N - (y - 38) / 26.0))
            a[y, x, :3] = (base[y, x, :3] * (1 - 0.85 * t) + ICE * 0.85 * t).astype(np.uint8)
        k = 0.5 + 0.5 * math.sin(2 * math.pi * f / N)             # and in the hood's eyes
        for y, x in zip(*np.nonzero(ice)):
            a[y, x, :3] = (np.array([40, 120, 200]) * (1 - k) + np.array([230, 250, 255]) * k).astype(np.uint8)
        if v in BREATH and 3 <= f <= 7:                           # one small breath at his mouth
            mx, my = MOUTH[v]
            dx, dy = BREATH[v][f - 3]
            if a[my + dy, mx + dx, 3] == 0:
                a[my + dy, mx + dx] = (236, 244, 252, 255) if f < 6 else (190, 206, 230, 255)
        frames.append(a)
    return frames


def main():
    sys.path.insert(0, str(HERE))
    import motion as M
    OUT.mkdir(parents=True, exist_ok=True)
    views = {"E": np.array(Image.open(EAST).convert("RGBA")), "S": south(), "N": north(), "W": west()}
    loops = {"E": [np.array(Image.open(p).convert("RGBA")) for p in sorted(EAST_LIVE.glob("f_*.png"))]}
    for v in "SNW":
        loops[v] = live(views[v], v)
    for v in "ESNW":
        Image.fromarray(views[v]).save(OUT / f"{v}_0.png")
        (OUT / v).mkdir(exist_ok=True)
        for i, fr in enumerate(loops[v]):
            Image.fromarray(fr).save(OUT / v / f"f_{i:02d}.png")
    four = []
    for f in range(N):
        row = np.zeros((64, 4 * 70, 4), np.uint8)
        for i, v in enumerate("ESNW"):
            row[:, i * 70:i * 70 + 64] = loops[v][f]
        four.append(row)
    M.film(four, OUT / "film_four.png", 130, z=3, title="The Frostpelt Hunter, live: east (approved), south, north, west")
    z = 5
    sh = Image.new("RGBA", (4 * (64 * z + 12) + 12, 24 + 64 + 12 + 64 * z + 12), M.GREY)
    dr = ImageDraw.Draw(sh)
    for i, v in enumerate("ESNW"):
        x = 12 + i * (64 * z + 12)
        im = Image.fromarray(views[v])
        dr.text((x, 6), {"E": "east (approved, untouched)", "S": "south", "N": "north", "W": "west"}[v] + ": game size, then large", fill=(20, 20, 20, 255))
        sh.alpha_composite(im, (x, 24))
        sh.alpha_composite(im.resize((64 * z, 64 * z), Image.NEAREST), (x, 24 + 64 + 12))
    sh.save(OUT / "sheet.png")
    print("wrote", OUT / "sheet.png")


if __name__ == "__main__":
    main()
