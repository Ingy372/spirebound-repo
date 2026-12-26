#!/usr/bin/env python3
"""AI2i2, the once-a-season monsters: the Heron King, ONE picture facing east ("a tall grey heron in a crown of
reeds, standing in the shallows"). Drawn by hand in flat tones, no Tibia figure under it: a tall bird on long legs,
an S-bent white neck, a long dagger beak, a black plume, grey wings and a crown of reeds.

  python art/sketches/ai2_heron_king.py      # -> .local/review/season2/heron_king/sheet.png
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

OUT = ROOT / ".local" / "review" / "season2" / "heron_king"
GREY = [(44, 52, 66), (74, 86, 104), (108, 122, 140), (146, 160, 176), (188, 198, 208)]
WHITE = [(120, 128, 140), (176, 184, 192), (222, 228, 232), (250, 252, 252)]
BEAK = [(150, 96, 20), (222, 160, 40), (250, 214, 96)]
LEGS = [(70, 60, 30), (120, 104, 50), (164, 146, 76)]
REED = [(54, 78, 30), (96, 126, 44), (150, 176, 70)]
DARK = [(16, 18, 26), (34, 38, 52)]


def heron():
    a = np.zeros((64, 64, 4), np.uint8)
    flat(a, [(24, 44), (33, 38), (44, 35), (52, 37), (54, 42), (51, 48), (42, 50), (32, 49)], GREY, (3, 2, 1))   # the body
    flat(a, [(22, 46), (30, 42), (41, 40), (47, 43), (42, 47), (31, 49), (24, 50)], GREY, (2, 1, 0))             # the folded wing
    for x, y in ((28, 46), (32, 45), (36, 44), (40, 44)):
        a[y, x, :3] = GREY[3]
        a[y + 1, x - 1, :3] = GREY[3]
    flat(a, [(49, 38), (53, 36), (55, 30), (52, 25), (51, 20), (54, 17), (57, 19), (55, 23), (58, 29), (57, 37), (54, 43)], WHITE, (3, 2, 1))   # the S-bent neck
    for y in range(38, 45):                                                                # chest plumes
        a[y, 54 + (y % 2), :3] = WHITE[1]
    flat(a, [(49, 14), (53, 10), (59, 11), (62, 15), (60, 20), (53, 21), (50, 18)], WHITE, (3, 2, 1))                     # the head
    a[13:15, 51:58] = (*DARK[0], 255)                                                       # the black cap
    spike(a, [(51, 14), (47, 16), (43, 20)], 1.8, 1.0, (DARK[1], DARK[0], DARK[0]))                              # its plume
    a[15:17, 57:59] = (250, 200, 40, 255)                                                   # the eye
    a[16, 58] = (*DARK[0], 255)
    for pts in ([(52, 12), (51, 7), (49, 3)], [(54, 11), (54, 6), (55, 1)], [(57, 12), (58, 7), (60, 4)]):
        spike(a, pts, 1.6, 1.0, (REED[2], REED[1], REED[0]))                                # the crown of reeds
    a[10:12, 51:59] = (*BEAK[1], 255)                                                       # its band
    a[11, 51:59, :3] = BEAK[0]
    a[1:3, 54:57] = (112, 72, 36, 255)                                                      # a reed's brown head
    a = np.roll(a, -6, axis=1)                                                              # room for the beak
    spike(a, [(55, 16), (59, 18), (63, 21)], 3.0, 1.0, (BEAK[2], BEAK[1], BEAK[0]))         # the dagger beak
    for (x0, y0), (x1, y1) in (((43, 48), (45, 54)), ((45, 54), (43, 61)), ((37, 49), (39, 55)), ((39, 55), (37, 61))):
        for y in range(y0, y1 + 1):                                                         # long thin legs with a knee
            a[y, round(x0 + (x1 - x0) * (y - y0) / (y1 - y0))] = (*LEGS[2], 255)
    a[15:17, 51:53] = (250, 200, 40, 255)                                                   # the eye
    a[16, 52] = (*DARK[0], 255)
    for x0 in (41, 35):                                                                     # spread toes
        a[62, x0:x0 + 6] = (*LEGS[1], 255)
    op = a[..., 3] > 0
    pd = np.pad(op, 1)
    near = pd[:-2, 1:-1] | pd[2:, 1:-1] | pd[1:-1, :-2] | pd[1:-1, 2:]
    a[near & ~op] = (*LINE, 255)
    return a


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    f = heron()
    Image.fromarray(f).save(OUT / "E_0.png")
    im = Image.new("RGBA", (700, 470), (50, 50, 54, 255))
    d = ImageDraw.Draw(im)
    d.text((16, 8), "The Heron King, facing east", fill="white", font=font(19))
    d.text((16, 40), "GAME SIZE", fill="white", font=font(12))
    im.alpha_composite(cell(f, 1), (16, 58))
    im.alpha_composite(cell(f, 2), (100, 58))
    d.text((270, 40), "enlarged", fill="white", font=font(12))
    im.alpha_composite(cell(f, 6), (270, 58))
    im.convert("RGB").save(OUT / "sheet.png")
    print(OUT / "sheet.png")


if __name__ == "__main__":
    main()
