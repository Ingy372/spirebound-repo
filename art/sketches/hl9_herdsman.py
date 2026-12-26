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


def slinger():
    """The Hornguard Slinger, in the herdsman's manner so the two belong together: the same hide mantle and plain
    legs, a smaller skull mask of a young bull with short horns, a sling whirling above his head in one bare arm and
    a bag of stones at his hip in the other hand. Follows Jay's answer on the herdsman."""
    a = np.zeros((64, 64, 4), np.uint8)
    flat(a, [(50, 47), (55, 46), (58, 57), (53, 59)], LEG, (1, 0))
    flat(a, [(53, 58), (59, 56), (62, 61), (55, 63)], HIDE, (1, 0))
    flat(a, [(41, 49), (47, 48), (49, 59), (44, 61)], LEG, (2, 1))
    flat(a, [(43, 60), (51, 60), (52, 64), (43, 64)], HIDE, (1, 0))
    flat(a, [(37, 39), (45, 35), (52, 36), (55, 41), (55, 46), (53, 51), (50, 47), (47, 52), (44, 48), (41, 52), (38, 48), (36, 45)],
         HIDE, (3, 2, 1))
    for x, y in ((40, 42), (44, 44), (48, 42), (51, 44), (45, 39)):
        a[y, x, :3] = HIDE[0]
        a[y + 1, x + 1, :3] = HIDE[0]
    flat(a, [(37, 29), (43, 27), (47, 29), (48, 33), (45, 36), (40, 36), (37, 33)], BONE, (4, 3, 2))   # a young bull's skull
    flat(a, [(45, 30), (51, 31), (52, 34), (48, 36), (45, 35)], BONE, (4, 3, 2))
    horn = (BONE[4], BONE[3], BONE[1])
    spike(a, [(38, 29), (36, 26), (36, 24)], 2.4, 1.0, horn)                       # short horns
    spike(a, [(45, 28), (47, 25), (49, 24)], 2.4, 1.0, horn)
    a[30:33, 43:46] = (*LINE, 255)
    a[31, 44] = (190, 60, 40, 255)
    a[32:34, 50] = (*LINE, 255)
    flat(a, [(50, 37), (53, 36), (58, 26), (55, 25)], SKIN, (2, 1))                # the sling arm, raised
    a[22:26, 54:58] = (*SKIN[2], 255)                                              # its fist
    a[25, 54:58, :3] = SKIN[0]
    for x, y in ((56, 21), (57, 19), (58, 17), (59, 15), (60, 13), (60, 11), (59, 9), (57, 8), (55, 8), (53, 9), (52, 11), (52, 13), (53, 15), (54, 17), (55, 19), (55, 21)):
        a[y, x] = (*WOOD[2], 255)                                                  # the sling's cords, a loop in the air
    for y in range(6, 11):                                                         # the stone in its cradle
        for x in range(54, 59):
            if (x - 56) ** 2 + (y - 8) ** 2 <= 5:
                a[y, x] = (*STEEL[2 if y < 8 else 1], 255)
    flat(a, [(47, 44), (55, 46), (56, 49), (48, 48)], SKIN, (2, 1))                # the other arm, down at his hip
    flat(a, [(54, 47), (59, 47), (60, 53), (56, 55), (53, 52)], WOOD, (2, 1, 0))   # a bag of stones
    a[46:48, 55:58] = (*SKIN[2], 255)                                              # the hand on its neck
    a[50, 56] = (*STEEL[2], 255)
    a[51, 57] = (*STEEL[2], 255)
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
    g, h = slinger(), herdsman()
    Image.fromarray(g).save(OUT / "slinger_E_0.png")
    im = Image.new("RGBA", (760, 460), (50, 50, 54, 255))
    d = ImageDraw.Draw(im)
    d.text((16, 8), "The Hornguard Slinger, facing east (beside the herdsman)", fill="white", font=font(19))
    d.text((16, 40), "GAME SIZE: slinger, herdsman", fill="white", font=font(12))
    im.alpha_composite(cell(g, 1), (16, 58))
    im.alpha_composite(cell(h, 1), (86, 58))
    im.alpha_composite(cell(g, 2), (16, 130))
    d.text((270, 40), "enlarged", fill="white", font=font(12))
    im.alpha_composite(cell(g, 6).crop((26 * 6, 0, 64 * 6, 64 * 6)), (270, 58))
    im.alpha_composite(cell(h, 6).crop((26 * 6, 0, 64 * 6, 64 * 6)), (510, 58))
    im.convert("RGB").save(OUT / "slinger_sheet.png")
    print(OUT / "slinger_sheet.png")


if __name__ == "__main__":
    main()
