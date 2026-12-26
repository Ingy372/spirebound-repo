#!/usr/bin/env python3
"""HL9, the Hornguard drawn fresh (Jay, 2026-12-26: "this needs a total rework. scrap everything we have and draw it
fresh with a different concept."). Nothing of the old one is kept: no bronze helm, no shield, no mace, no ox-red.

The new idea (the lead's): a herdsman of the labyrinth. A bleached bull's skull is his mask and the one bright shape
on him; under it a heavy shaggy dark-brown hide mantle, bare forearms, plain legs, and a long glaive held upright in
both fists, clear of his body. Bone, dark brown and the steel of the blade. Player-sized. Drawn by hand in flat
areas, on no Tibia figure. ONE picture, facing east.

  python art/sketches/hl9_herdsman.py      # -> .local/review/hl9/herdsman/
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "workbench"))
from pl4_cousins_finish import LINE, font, spike  # noqa: E402
from pl4_drowned_east import cell  # noqa: E402
from hl9_hornguard_human import flat  # noqa: E402

OUT = ROOT / ".local" / "review" / "hl9" / "herdsman"
BONE = [(96, 84, 70), (150, 136, 112), (196, 184, 158), (226, 218, 196), (246, 242, 228)]
HIDE = [(30, 20, 15), (52, 34, 24), (76, 50, 34), (102, 70, 46), (128, 92, 62)]
SKIN = [(150, 100, 76), (198, 146, 110), (230, 184, 146)]
LEG = [(74, 66, 54), (112, 102, 84), (146, 134, 112)]
WOOD = [(48, 32, 22), (86, 60, 38), (124, 92, 58)]
STEEL = [(70, 78, 92), (120, 130, 146), (170, 180, 194), (214, 222, 232), (246, 248, 252)]


def herdsman():
    a = np.zeros((64, 64, 4), np.uint8)
    flat(a, [(50, 47), (55, 46), (58, 57), (53, 59)], LEG, (1, 0))            # the far leg
    flat(a, [(53, 58), (59, 56), (62, 61), (55, 63)], HIDE, (1, 0))               # its boot
    flat(a, [(41, 49), (47, 48), (49, 59), (44, 61)], LEG, (2, 1))            # the near leg, a gap between the two
    flat(a, [(43, 60), (51, 60), (52, 64), (43, 64)], HIDE, (1, 0))               # its boot
    flat(a, [(37, 39), (45, 35), (52, 36), (55, 41), (55, 46), (53, 51), (50, 47), (47, 52), (44, 48), (41, 52), (38, 48), (36, 45)],
         HIDE, (3, 2, 1))                                                       # the hide mantle, its lower edge ragged
    for x, y in ((40, 42), (44, 44), (48, 42), (51, 44), (45, 39)):
        a[y, x, :3] = HIDE[0]                                                      # a few tufts
        a[y + 1, x + 1, :3] = HIDE[0]
    flat(a, [(35, 27), (42, 24), (47, 27), (48, 32), (45, 36), (39, 36), (35, 32)], BONE, (4, 3, 2))   # the bull's skull
    flat(a, [(45, 29), (53, 30), (55, 34), (50, 36), (45, 35)], BONE, (4, 3, 2))  # its long muzzle, pointing east
    horn = (BONE[4], BONE[3], BONE[1])
    spike(a, [(37, 27), (34, 23), (34, 19), (36, 17)], 2.8, 1.0, horn)             # its two horns
    spike(a, [(45, 26), (48, 22), (51, 20), (54, 20)], 2.8, 1.0, horn)
    a[29:32, 43:46] = (*LINE, 255)                                                 # the eye socket
    a[30, 44] = (190, 60, 40, 255)                                                 # an ember of an eye in it
    a[32:34, 53] = (*LINE, 255)                                                    # a nostril
    a[35, 47:53, :3] = BONE[1]                                                     # the teeth line
    for y in range(21, 63):                                                        # the glaive's shaft, upright, clear of him
        a[y, 59] = (*WOOD[2], 255)
        a[y, 60] = (*WOOD[0], 255)
    flat(a, [(59, 22), (56, 16), (57, 9), (61, 3), (62, 9), (62, 17), (61, 22)], STEEL, (2, 3, 4), lit=(1, 0))   # its blade
    flat(a, [(48, 38), (57, 35), (59, 38), (50, 42)], SKIN, (2, 1))                # the upper forearm, bare
    flat(a, [(46, 45), (57, 42), (59, 45), (48, 49)], SKIN, (2, 1))                # the lower forearm
    for fy in (35, 42):                                                            # both fists closed round the shaft
        a[fy:fy + 4, 58:62] = (*SKIN[2], 255)
        a[fy + 3, 58:62, :3] = SKIN[0]
        a[fy + 1, 58:62, :3] = SKIN[1]
        a[fy - 1, 58:62] = (*LINE, 255)
        a[fy + 4, 58:62] = (*LINE, 255)
        a[fy:fy + 4, 57] = (*LINE, 255)
    op = a[..., 3] > 0
    pd = np.pad(op, 1)
    near = pd[:-2, 1:-1] | pd[2:, 1:-1] | pd[1:-1, :-2] | pd[1:-1, 2:]
    a[near & ~op] = (*LINE, 255)
    return a


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    f = herdsman()
    Image.fromarray(f).save(OUT / "E_0.png")
    im = Image.new("RGBA", (720, 460), (50, 50, 54, 255))
    d = ImageDraw.Draw(im)
    d.text((16, 8), "The Hornguard, a new idea: the skull-masked herdsman, facing east", fill="white", font=font(19))
    d.text((16, 40), "GAME SIZE", fill="white", font=font(12))
    im.alpha_composite(cell(f, 1), (16, 58))
    im.alpha_composite(cell(f, 2), (100, 58))
    d.text((270, 40), "enlarged", fill="white", font=font(12))
    im.alpha_composite(cell(f, 6).crop((26 * 6, 0, 64 * 6, 64 * 6)), (270, 58))
    im.convert("RGB").save(OUT / "sheet.png")
    g = np.zeros((72, 72, 4), np.uint8)
    g[2:66, 4:68] = f
    Image.fromarray(g).save(OUT / "padded.png")
    bg = Image.new("RGBA", (72 * 5, 72 * 5), (128, 128, 128, 255))
    bg.alpha_composite(Image.fromarray(g).resize((72 * 5, 72 * 5), Image.NEAREST))
    bg.crop((150, 0, 360, 360)).convert("RGB").save(OUT / "naming_test.png")
    print(OUT / "sheet.png")


if __name__ == "__main__":
    main()
