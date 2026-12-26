#!/usr/bin/env python3
"""The hand pass on the Starweaver's east sample (roadmap SH5): the crescent and the constellations, drawn pixel by
pixel over the rendered frame, because at game size the model's own came out as a blob and as specks.

  python art/shop/starweaver_hand.py     art/output/shop_starweaver/frames/E_0.png -> art/shop/out/starweaver/E_0.png

For the sample only. On Jay's yes these pixels go into the pixel workbench (art/workbench) so they survive a render.
"""
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "art" / "output" / "shop_starweaver" / "frames" / "E_0.png"
DST = ROOT / "art" / "shop" / "out" / "starweaver" / "E_0.png"
OUT = (16, 12, 24, 255)
MOON, MOON_SH = (255, 252, 226, 255), (214, 196, 132, 255)
STAR, RAY, THREAD = (255, 255, 255, 255), (188, 208, 255, 255), (112, 140, 226, 255)
CRESCENT = ["...XX..",
            "..XX...",
            ".XX....",
            ".XX....",
            ".XXX..X",
            "..sXXXX",
            "...sss."]


STARS = ([(35, 47), (40, 51), (35, 55), (40, 59)], [(47, 56), (52, 54), (55, 58)])          # the approved east of 2026-12-26
STARS2 = ([(38, 46), (43, 49), (41, 53), (47, 56)], [(52, 55), (56, 58), (53, 61)])         # the robe that fits the frame


def main(src=SRC, dst=DST, stars=STARS):
    a = np.array(Image.open(src).convert("RGBA"))
    # 1. take the rendered moon blob off (everything left of the hair's top-left corner)
    a[24:34, 20:31][(a[24:34, 20:31, 3] > 0)] = (0, 0, 0, 0)
    for y in range(30, 34):                                  # close the hair's outline where the blob sat
        for x in range(28, 32):
            if a[y, x, 3] == 0 and (a[y, x + 1, 3] > 0 and tuple(a[y, x + 1]) != OUT):
                a[y, x] = OUT
    # 2. a crescent moon standing on the brow, horns up and forward
    ox, oy = 26, 23
    drawn = []
    for j, row in enumerate(CRESCENT):
        for i, ch in enumerate(row):
            if ch != ".":
                a[oy + j, ox + i] = MOON if ch == "X" else MOON_SH
                drawn.append((ox + i, oy + j))
    for x, y in drawn:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if a[y + dy, x + dx, 3] == 0:
                a[y + dy, x + dx] = OUT
    # 3. the specks the render left near the hem go back to robe blue
    low = a[56:63, 48:60]
    white = (low[..., 0] > 235) & (low[..., 1] > 235) & (low[..., 2] > 235)
    low[white] = (44, 58, 150, 255)

    def constellation(stars):
        for (x0, y0), (x1, y1) in zip(stars, stars[1:]):   # the joining thread first, the stars over it
            n = max(abs(x1 - x0), abs(y1 - y0))
            for k in range(n + 1):
                a[round(y0 + (y1 - y0) * k / n), round(x0 + (x1 - x0) * k / n)] = THREAD
        for x, y in stars:
            a[y, x] = STAR
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                a[y + dy, x + dx] = RAY

    constellation(stars[0])                                        # four joined stars down the star-cloth
    constellation(stars[1])                                        # three on the skirt
    dst.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(a).save(dst)


if __name__ == "__main__":
    main()
    main(dst=ROOT / "art" / "shop" / "out" / "starweaver2" / "E_0.png", stars=STARS2) if "--fit" in __import__("sys").argv else None
