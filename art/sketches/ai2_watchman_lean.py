#!/usr/bin/env python3
"""AI2, the Unrelieved Watchman facing east on Tibia's lean (Jay: "i like it a lot, but make sure it looks like it
belongs in the game"; "almost every drawing is looking at the camera instead a side view"; the lead after onepic.py:
he stood straight up where Tibia's figures lean about 45 degrees).

Tibia's ghost (look 48, east, standing; read at run time) lends the lean, the size, the reaching arm and the
trailing robe with its many small tones. Changed, so it is our Watchman and not that ghost: the ghost's face is gone
under a brimmed iron helm; under the brim, on the east side only, a black face with ONE pale eye; the reaching fist
holds a halberd (shaft, axe blade to the east, spike on top); a lantern hangs lit from his other hand; the hem is
torn. His own teal. ONE picture; it stays in .local (a Tibia frame is under it).

  python art/sketches/ai2_watchman_lean.py      # -> .local/review/season2/watchman/lean/{E_0.png, sample.png, close.png, outline_pair_working.png}
"""
from __future__ import annotations

import contextlib
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "art" / "workbench"))
OUT = ROOT / ".local" / "review" / "season2" / "watchman" / "lean"
LINE = (8, 14, 18)
TEAL = [(18, 34, 41), (22, 52, 62), (34, 76, 88), (48, 102, 113), (71, 131, 140), (96, 159, 165), (124, 185, 189),
        (155, 208, 208), (186, 228, 225)]
BLACK = (10, 12, 18)
EYE = (236, 252, 248)
IRON = [(36, 42, 54), (70, 80, 96), (100, 110, 126), (146, 156, 153), (196, 206, 204)]
WOOD = [(40, 52, 56), (74, 92, 94)]
GLOW = [(124, 185, 189), (192, 232, 228), (236, 252, 248)]


def put(a, x, y, c):
    if 0 <= x < 64 and 0 <= y < 64:
        a[y, x] = (*c, 255)


def figure():
    with contextlib.redirect_stdout(io.StringIO()):
        import construct as C
        t = C._canvas([C.tibia_look(48).frames["E"][0]], 64)[0]
    lum = (t[..., 0].astype(float) * 3 + t[..., 1] * 4 + t[..., 2]) / 8
    out = np.zeros_like(t)
    cells = [(y, x) for y, x in zip(*np.nonzero(t[..., 3])) if lum[y, x] >= 45]
    ls = np.array([lum[y, x] for y, x in cells])
    order = ls.argsort().argsort() / max(1, len(ls) - 1)
    for (y, x), r in zip(cells, order):
        out[y, x] = (*TEAL[min(len(TEAL) - 1, int(r * len(TEAL)))], 255)
    for y, x in zip(*np.nonzero((t[..., 3] > 0) & (lum < 45))):
        out[y, x] = (*LINE, 255)
    # ---- the helm: a smooth iron dome where the ghost's face was, and a brim across it
    for y in range(32, 43):
        for x in range(36, 50):
            if not out[y, x, 3] or tuple(out[y, x, :3]) == LINE and not (37 <= x <= 46 and 34 <= y <= 40):
                continue
            side = (x - 42) + (y - 38)                                 # along the body's axis: below zero is the crown
            if side <= 1:
                lit = -((x - 41) * 0.6 + (y - 36) * 0.8) / 5
                out[y, x] = (*IRON[max(0, min(4, int(2.2 + lit * 2.2)))], 255)
    for n in range(2, 10):                                             # the brim: a broad band across the head, a little past it each side
        x, y = 37 + n, 43 - n
        put(out, x, y, IRON[3])
        put(out, x + 1, y, IRON[2])
        put(out, x + 1, y + 1, IRON[0])
    # ---- under the brim, on the east side only: a black face with one eye
    for x, y in ((45, 37), (46, 37), (47, 37), (44, 38), (45, 38), (46, 38), (47, 38), (48, 38), (44, 39), (45, 39),
                 (46, 39), (47, 39), (45, 40), (46, 40), (47, 36), (48, 37)):
        put(out, x, y, BLACK)
    put(out, 46, 38, EYE)
    put(out, 47, 38, EYE)
    put(out, 45, 38, EYE)
    put(out, 46, 39, GLOW[1])
    # ---- the halberd in the reaching fist
    for y in range(18, 52):
        x = int(round(56.5 + (y - 43) * 0.3))                         # the shaft leans as he does
        if y < 39 or y > 45:                                           # the fist stays in front of the shaft
            put(out, x, y, WOOD[1])
            put(out, x + 1, y, WOOD[0])
    for dy in (-4, -3, -2, -1):                                        # the spike
        put(out, 48, 18 + dy, IRON[4])
        put(out, 49, 18 + dy, IRON[2])
    for n, w in enumerate((2, 4, 5, 6, 6, 6, 5, 4, 2)):                # the axe blade, a crescent to the east
        for i in range(w):
            put(out, 51 + n // 3 + i, 17 + n, IRON[4 if i == w - 1 else 3 if i >= w - 3 else 2])
    for x, y in ((47, 21), (46, 21), (46, 22), (47, 22), (45, 22)):    # the back hook
        put(out, x, y, IRON[3])
    for dx, dy, c in ((-1, 0, LINE), (0, 0, TEAL[8]), (1, 0, TEAL[8]), (2, 0, TEAL[6]), (0, 1, TEAL[8]), (1, 1, TEAL[7]), (2, 1, TEAL[5]),
                      (0, 2, TEAL[7]), (1, 2, TEAL[6]), (2, 2, TEAL[4]), (0, 3, LINE), (1, 3, LINE), (2, 3, LINE)):   # the fist closed round the shaft
        put(out, 55 + dx, 41 + dy, c)
    # ---- the lantern, hanging lit from his other hand at his west side
    for x, y in ((42, 48), (41, 49), (40, 50)):
        put(out, x, y, TEAL[6])
    for dx, dy, c in ((1, 0, IRON[1]), (2, 0, IRON[1]), (0, 1, IRON[0]), (1, 1, IRON[2]), (2, 1, IRON[2]), (3, 1, IRON[0]),
                      (0, 2, IRON[0]), (1, 2, GLOW[2]), (2, 2, GLOW[1]), (3, 2, IRON[0]),
                      (0, 3, IRON[0]), (1, 3, GLOW[1]), (2, 3, GLOW[2]), (3, 3, IRON[0]),
                      (0, 4, IRON[0]), (1, 4, GLOW[0]), (2, 4, GLOW[1]), (3, 4, IRON[0]),
                      (0, 5, IRON[0]), (1, 5, IRON[1]), (2, 5, IRON[1]), (3, 5, IRON[0])):
        put(out, 37 + dx, 50 + dy, c)
    # ---- the torn hem
    for x, y in ((51, 63), (52, 63), (52, 62), (56, 63), (55, 63), (55, 62), (49, 61), (49, 62)):
        out[y, x] = 0
    # ---- the outline, last, outside whatever was added
    op = out[..., 3] > 0
    pd = np.pad(op, 1)
    for y, x in zip(*np.nonzero(~op)):
        if pd[y + 1, x] or pd[y + 1, x + 2] or pd[y, x + 1] or pd[y + 2, x + 1]:
            out[y, x] = (*LINE, 255)
    return out, t


def grey(f, z, box=None):
    c = Image.new("RGBA", (64, 64), (128, 128, 128, 255))
    c.alpha_composite(Image.fromarray(f))
    if box:
        c = c.crop(box)
    return c.resize((c.width * z, c.height * z), Image.NEAREST)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    f, t = figure()
    Image.fromarray(f).save(OUT / "E_0.png")
    im = Image.new("RGBA", (12 + 2 * 400, 500), (128, 128, 128, 255))
    d = ImageDraw.Draw(im)
    d.text((12, 6), "The Unrelieved Watchman, facing east. Game size first, then enlarged.", fill=(255, 255, 255))
    for i, (label, c) in enumerate((("NEW: the Watchman", f), ("Tibia's ghost, whose lean it stands on", t))):
        im.alpha_composite(grey(c, 1), (12 + i * 400, 24))
        d.text((84 + i * 400, 50), label, fill=(255, 255, 255))
        im.alpha_composite(grey(c, 6), (12 + i * 400, 100))
    im.convert("RGB").save(OUT / "sample.png")
    grey(f, 10, (28, 8, 64, 64)).convert("RGB").save(OUT / "close.png")
    pair = Image.new("RGB", (2 * 300, 460), (128, 128, 128))
    for i, c in enumerate((f, t)):
        blk = np.zeros_like(c)
        blk[c[..., 3] > 0] = (0, 0, 0, 255)
        pair.paste(grey(blk, 8, (28, 8, 64, 64)).convert("RGB"), (i * 300, 0))
    pair.save(OUT / "outline_pair_working.png")
    print(OUT / "sample.png")


if __name__ == "__main__":
    main()
