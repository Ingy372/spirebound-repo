#!/usr/bin/env python3
"""The hand pass on the Frostpelt Hunter's east sample (roadmap SH5), night of 2026-12-26. Every pixel is ours.

  python art/shop/frostpelt_hand.py    art/output/shop_frostpelt_hunter/frames/E_0.png -> art/shop/out/frostpelt_hunter2/E_0.png

What was wrong with the rendered frame at the current bar (art/CLAUDE.md "East is not south", art/JAY_SAID.md):
  - the face was a brown patch darkest at the front with a dark band across it: no eye, and it read as looking at the
    camera. Now a profile as Tibia's men have it facing east: skin lightest at the front, one eye pixel, nose, jaw.
  - the wolf's head he wears as a hood was a dome with one spike and two blue blobs. Now a wolf's head lying on his
    own, pointing the way he faces: two ears, a snout out over his brow with a dark nose and one fang, one ice-blue eye.
  - the pelt was flat white. Now tufts of fur in blue-grey, laid down the back and across the ruff.
"""
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "art" / "output" / "shop_frostpelt_hunter" / "frames" / "E_0.png"
DST = ROOT / "art" / "shop" / "out" / "frostpelt_hunter2" / "E_0.png"
P = {"K": (30, 20, 17, 255), "W": (246, 248, 251, 255), "w": (236, 241, 248, 255), "e": (227, 234, 244, 255), "c": (202, 211, 225, 255),
     "a": (163, 173, 191, 255), "g": (123, 134, 156, 255), "d": (84, 96, 122, 255), "I": (120, 220, 255, 255), "n": (14, 15, 23, 255),
     "F": (255, 255, 255, 255), "l": (226, 176, 140, 255), "m": (199, 137, 105, 255), "s": (150, 92, 70, 255), "E": (40, 24, 30, 255),
     "h": (56, 59, 77, 255)}
HEAD = {  # x from 31; "." leaves the pixel as the render has it
    29: ".w.",
    30: ".ca",
    31: ".ag",
    33: "......ccwcK",
    34: "....hIwwwecnK",
    35: ".......ecaaK",
    36: ".ag.....Fk",
    37: ".gd",
    38: "..KKmlllK",
    39: "...smlEll",
    40: "...smmls",
    41: "...ssms",
}
TUFTS = [(26, 43), (30, 46), (25, 47), (28, 50), (32, 49), (27, 53), (31, 54), (24, 51)]
RUFF = [(33, 44), (36, 43), (38, 44), (35, 45)]


def main():
    a = np.array(Image.open(SRC).convert("RGBA"))
    for y, row in HEAD.items():
        for i, ch in enumerate(row):
            if ch == "k":
                a[y, 31 + i] = P["K"]
            elif ch != ".":
                a[y, 31 + i] = P[ch]
    for x, y in ((41, 32), (42, 33), (43, 33), (42, 35)):          # the snout's outline where it stands over empty space
        if a[y, x, 3] == 0 or tuple(a[y, x][:3]) != P["K"][:3]:
            a[y, x] = P["K"]
    for x, y in TUFTS:                                             # a tuft: a short shadow under a lock of fur
        for dx, dy, ch in ((0, 0, "a"), (1, 1, "a"), (2, 1, "c"), (-1, 1, "c"), (1, 2, "g")):
            if a[y + dy, x + dx, 3] and a[y + dy, x + dx, 0] > 195:
                a[y + dy, x + dx] = P[ch]
    for x, y in RUFF:
        for dx, dy, ch in ((0, 0, "c"), (1, 0, "a")):
            if a[y + dy, x + dx, 3] and a[y + dy, x + dx, 0] > 195:
                a[y + dy, x + dx] = P[ch]
    DST.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(a).save(DST)
    print(DST)


if __name__ == "__main__":
    main()
