#!/usr/bin/env python3
"""The Gilded Duelist's face, by hand, in the three views that show it (2026-12-27; Jay: "it doesnt look like a tibia
face"; the face check: a pale patch 12 wide facing east against Tibia's 5, one skin average per view). Only the face
is touched: the same three skin tones in every view, a brow in the hat's shadow, one eye high in the face, a nose, a
moustache and a small pointed beard. Every pixel is set outright, so running it twice changes nothing.

  python art/shop/duelist_face.py     -> art/shop/out/gilded_duelist_views/{E,S,W}_0.png and film_four_stand.png

Run it after outfit_motion.duelist_views() whenever that is run again, which lays the old faces back.
"""
from pathlib import Path

import numpy as np
from PIL import Image

D = Path(__file__).resolve().parent / "out" / "gilded_duelist_views"
C = {"L": "f6d0a8", "M": "deaa80", "D": "aa7054", "d": "8a5640",      # skin: lit, middle, shade, deep shade
     "h": "68442a", "H": "8c603a", "k": "462c1e",                      # his brown hair: middle, lit, dark
     "e": "181214", "o": "1e1411", "b": "2a1a14"}                      # eye, outline, beard

FACES = {
    # rows of letters from (x, y); a dot leaves the pixel as it is
    "E": (30, 33, ["khHHhhkD.",
                   "khHhkDDMD",
                   "khhhMLLMeM",
                   "khhkMLLLLL",
                   "khhkDMLLMM",
                   "khhkDMLHHM",      # the moustache: two mid-brown pixels under the nose, skin below (a dark bar read as a shout)
                   ".khkDDMLD.",
                   "..kkDDMDD"]),
    # south: the fringe under the hat was blond while east and west have brown hair; it is brown now
    "S": (26, 33, ["kHHHkhhk",
                   "kHHHHhhhk",
                   "...DDMMMMDD",
                   "...DMLLLLMD",
                   "...MeLLeMD",
                   "...MLLLLMD",
                   "....DMbbMD",
                   "....dDMMDd"]),
    "W": (26, 33, [".DDD",
                   ".MLLM",
                   "MeLLLM",
                   ".LLLMM",
                   ".MbbMM",
                   "..MLD.",
                   "...bD"]),
}


def rgba(h):
    return (int(h[:2], 16), int(h[2:4], 16), int(h[4:], 16), 255)


def main():
    for v, (x0, y0, rows) in FACES.items():
        a = np.array(Image.open(D / f"{v}_0.png").convert("RGBA"))
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch != "." and a[y0 + j, x0 + i, 3]:                # never draws outside the figure
                    a[y0 + j, x0 + i] = rgba(C[ch])
        Image.fromarray(a).save(D / f"{v}_0.png")
        print("wrote", D / f"{v}_0.png")
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import motion as M
    row = np.zeros((64, 4 * 70, 4), np.uint8)                      # the page's picture, as outfit_motion.duelist_views lays it out
    for i, v in enumerate("ESNW"):
        row[:, i * 70:i * 70 + 64] = np.array(Image.open(D / f"{v}_0.png").convert("RGBA"))
    M.film([row, row], D / "film_four_stand.png", 600, z=3, title="The Gilded Duelist standing: east, south, north, west")


if __name__ == "__main__":
    main()
