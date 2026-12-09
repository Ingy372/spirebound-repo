#!/usr/bin/env python3
"""The Fell Pony's standing east frame, drawn by hand inside the camera Jay picked (2026-12-09: "i think these two are
the closest to the camera angles": east = a camera tilted 55 degrees down, back and rump seen from on top).

    python art/studio/fell_pony_c/draw_E.py      writes this project's layers/E/<part>.png and standing_E.png

Every pixel here is a hand-written letter: one row of letters per row of the sprite, per part. The silhouette is the
camera's mask (art/workbench/cameras/horse_mask_E.png); planes_E.png (what the grey render of our own model shows at
each pixel of that mask: red = which part, green = how lit) is the underlay the first blocking was taken from and is
kept as the record of it. Nothing of the earlier ponies is used.

What the lead sent back on the first pass (2026-12-09) and what answers it here:
- "a pull toy: a level box on two stumps": the back dips behind the withers, the belly is tucked up at the flank, each
  near leg is one shape from the body down with a hock or knee, a cannon, a feather and a hoof, and a far hind and far
  fore show behind them, darker and shorter (further from the camera, so higher on the picture).
- head: forehead and nose bridge seen from on top and lit, an eye under a lid, a round cheek with the jaw in shadow, a
  small mealy muzzle with a nostril and a mouth line, wide leaf ears.
- mane and tail in locks with a cool sheen, the mane falling over the near side of the neck, a forelock, the tail
  hanging to the hocks. These, the ears and the feather leave the mask (they are not on the model).
- depth: haunch, barrel and shoulder are separate masses, each with its own light and a crease between them; a
  highlight runs along the back and rump, a core shadow under the barrel.
- coat: dark, with pale feather and muzzle as the bright accents.
Third pass (the lead, 2026-12-09: "it still reads as a side view ... ours has no top plane"; "vertical bands ... read
as stripes"): the back, croup and top of the barrel are one lit plane two tone steps above the flank, which darkens
down to a core shadow; the masses meet in soft dark wedges low on the flank, never in full-height bands; the belly
curves; the legs come out from under the body's shadow with a gaskin or forearm wider than the cannon and the hind
leg angled at the hock; of each far leg only a sliver shows, inside the mask.
The outer outline is put on by build(): any coat pixel on the edge of the figure becomes the outline colour.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
PAL = {
    "K": (16, 10, 8), "X": (10, 9, 12),
    "h": (160, 118, 80), "a": (132, 95, 64), "b": (95, 66, 44), "c": (68, 46, 32), "d": (48, 33, 24), "e": (33, 22, 17), "f": (22, 14, 11),
    "Y": (196, 164, 124), "y": (140, 108, 80), "W": (255, 250, 236),
    "M": (20, 19, 24), "m": (36, 37, 47), "g": (58, 61, 77), "T": (104, 111, 134),
    "P": (232, 220, 190), "Q": (182, 166, 136), "q": (124, 110, 90),
    "N": (30, 25, 22), "n": (74, 66, 60), "o": (118, 106, 96),
}

# ---- {row: (first column, letters)}; "." leaves the pixel alone ---------------------------------------------------
BODY = {
    31: (18, "bbb"),
    32: (15, "bbaaaaabb"),
    33: (13, "bbahhhhhaab........abbbbbbbbbbbbbcccdd"),
    34: (12, "bahhhhhhaabbbbbbbbbbaaabbbbbbbbbbbcccdd"),
    35: (12, "baahhhhaaabbahhhhhhaaaaabbbbbbbbbbcccdd"),
    36: (11, "bbaaahhaaabbbbaahhhhaaaaabbbbbbbbbccccdd"),
    37: (11, "cbbaaaaaabbbbbbbaaaabaaabbbbbbbbbcccccdd"),
    38: (11, "cbbbaaaabbbccbbbbbbbbbbbbbbbbbbbcccccdd"),
    39: (11, "ccbbbbbbbbcccccbbbbbbbbbbbcbbbbccccccdd"),
    40: (11, "cccbbbbbbcccccccccccccccccccbbcccccddd"),
    41: (11, "dcccbbbbccccdcccccccccccccccccccccdddd"),
    42: (11, "dccccccccccdddcccccccccccddccccccddddd"),
    43: (11, "dccccccccccddddcccccccccdddcccccddddd"),
    44: (11, "ddcccccccddddddddcccddddddddcccccdddd"),
    45: (11, "ddcccccccddeeddddddddddddddddccccddd"),
    46: (11, "eddccccccddeeeddddddddddddeddccccdde"),
    47: (12, "ddcccccddeeeeeedddddddeeeeddcccdde"),
    48: (12, "eddccccddeefeeeeeeeeeeeeeeeddccdde"),
    49: (11, "eeddddddddefffeeeeeeeeeeeefeeddddee"),
    50: (10, "eeeeddddeeefffffeeeeeeeeeefffeeeeeeef"),
    51: (25, "fffeeeeefff"),
    52: (28, "ffffff"),
}
NECK = {
    26: (44, "cc"),
    27: (42, "dccc"),
    28: (40, "edcccc"),
    29: (39, "edccbcc"),
    30: (37, "eedcbbbcc"),
    31: (35, "eedccbbbbcc"),
    32: (33, "eeedccbbbbbcc"),
}
HEAD = {
    18: (47, "bbbb"),
    19: (46, "cbbbbbbbb"),
    20: (46, "ccbbbbbbaab"),
    21: (46, "ccbbbbbbbaab"),
    22: (46, "cccbbbbcccbaa"),
    23: (46, "cccbbbeeeecba"),
    24: (46, "dccbbbcKWecbaa"),
    25: (46, "dccbbbbcedcbba"),
    26: (46, "ddcbbbbbbcccbba"),
    27: (46, "ddccbbbbbcccbbyY"),
    28: (46, "eddccbbbcccdcyYYY"),
    29: (46, "eddcccbbccddyyYKY"),
    30: (46, "eeddccccdddeyyyYy"),
    31: (46, "feeddddd.dyyyyyy"),
    32: (46, "feeee.....yeeeey"),
    33: (56, "yyyy"),
}
EARS = {
    "far_ear": {14: (47, "K"), 15: (46, "KdK"), 16: (45, "KdddK"), 17: (45, "KdceK"), 18: (45, "KdceK")},
    "near_ear": {13: (53, "K"), 14: (52, "KbK"), 15: (51, "KbcdK"), 16: (50, "KbbceK"), 17: (50, "KbcdeK"),
                 18: (50, "KbcddK")},
}
MANE = {
    18: (43, "XTg"),
    19: (41, "XTggmm"),
    20: (40, "XTgmmMM"),
    21: (39, "XTgmMMmM"),
    22: (38, "XggmMXgmM"),
    23: (37, "XTgmMXggmM"),
    24: (36, "XTgmMXTgmXM"),
    25: (35, "XggmMXggmMXX"),
    26: (34, "XTgmXMggmMX"),
    27: (33, "XTgmXXTgmMX"),
    28: (32, "XTgmMXggmMXX"),
    29: (32, "XgmMXTgmMX"),
    30: (31, "XTgmMXggmX"),
    31: (30, "XTgmMXggmMX"),
    32: (30, "XggmMXgmMX"),
    33: (30, "XTgmXXgmX"),
    34: (30, "XgmMX.XX"),
    35: (30, "XmMX"),
    36: (31, "XX"),
}
FORELOCK = {
    17: (49, "X"),
    18: (48, "XgmMX"),
    19: (48, "XTgmMX"),
    20: (49, "XTgmMX"),
    21: (50, "XgmMX"),
    22: (51, "XgMX"),
    23: (52, "X"),
}
TAIL = {
    36: (9, "XX"),
    37: (8, "XTm"),
    38: (7, "XTgmM"),
    39: (6, "XTgmMM"),
    40: (5, "XTgmmMM"),
    41: (5, "XTgmMMM"),
    42: (5, "XggmMXM"),
    43: (4, "XTggmMXM"),
    44: (4, "XTgmmMXM"),
    45: (4, "XggmmMXM"),
    46: (4, "XggmMXmM"),
    47: (4, "XTgmMXmM"),
    48: (4, "XTgmMXmM"),
    49: (4, "XggmMXmX"),
    50: (4, "XgmmMXmX"),
    51: (5, "XgmMX"),
    52: (5, "XTmMX"),
    53: (5, "XgmMX"),
    54: (6, "XgmX"),
    55: (6, "XTmX"),
    56: (7, "XX"),
}
LEGS = {
    "far_hind": {
        52: (21, "fK"),
        53: (20, "efK"),
        54: (18, "eefK"),
        55: (17, "eeeK"),
        56: (17, "qqK"),
        57: (18, "KK"),
    },
    "far_fore": {
        52: (35, "Kf"),
        53: (36, "Kf"),
        54: (36, "Kee"),
        55: (37, "Kee"),
        56: (38, "Kqq"),
        57: (38, "KnN"),
        58: (39, "K"),
    },
    "near_hind": {
        51: (10, "edcbbbccddeK"),
        52: (9, "KdcbbbbccdeK"),
        53: (9, "KdcbbbccdeK"),
        54: (8, "KbbbbccdeK"),
        55: (9, "KdcbbcdK"),
        56: (10, "KdcbcdK"),
        57: (11, "KdcbcdK"),
        58: (11, "KdcbcdK"),
        59: (10, "KQPPPQqK"),
        60: (10, "KPQPPQqqK"),
        61: (11, "KPnoonNK"),
        62: (12, "KKKKKKK"),
    },
    "near_fore": {
        51: (37, "Kedcbbccdde"),
        52: (37, "KdcbbbbcddK"),
        53: (38, "KdcbbbccdK"),
        54: (39, "KdcbbbcdK"),
        55: (40, "KdcbbbbcK"),
        56: (41, "KdcbcdK"),
        57: (41, "KdcbcdK"),
        58: (41, "KdcbcdK"),
        59: (40, "KQPPPQqK"),
        60: (40, "KPQPPQqqK"),
        61: (41, "KPnoonNK"),
        62: (42, "KKKKKKK"),
    },
}
ORDER = ["tail", "far_hind", "far_fore", "body", "neck", "near_hind", "near_fore", "head", "far_ear", "mane",
         "near_ear", "forelock"]
COAT = set("habcdefYy")                                  # only coat pixels are turned into outline at the figure's edge


def grid(rows):
    L = np.zeros((64, 64, 4), np.uint8)
    for y, (x0, letters) in rows.items():
        for i, ch in enumerate(letters):
            if ch != ".":
                L[y, x0 + i] = (*PAL[ch], 255)
    return L


def compose(lay):
    out = np.zeros((64, 64, 4), np.uint8)
    for nm in ORDER:
        m = lay[nm][..., 3] > 0
        out[m] = lay[nm][m]
    return out


def build():
    lay = {"tail": grid(TAIL), "body": grid(BODY), "neck": grid(NECK), "head": grid(HEAD), "mane": grid(MANE),
           "forelock": grid(FORELOCK)}
    lay.update({nm: grid(rows) for nm, rows in {**LEGS, **EARS}.items()})
    whole = compose(lay)[..., 3] > 0
    coat = {PAL[ch] for ch in COAT}
    for nm in ("body", "neck", "head", "near_hind", "near_fore", "far_hind", "far_fore"):
        L = lay[nm]
        for y, x in zip(*np.nonzero(L[..., 3] > 0)):
            if tuple(int(v) for v in L[y, x][:3]) in coat and any(
                    not (0 <= yy < 64 and 0 <= xx < 64 and whole[yy, xx])
                    for yy, xx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1))):
                L[y, x] = (*PAL["K"], 255)
    return lay


if __name__ == "__main__":
    lay = build()
    out = compose(lay)
    (HERE / "layers" / "E").mkdir(parents=True, exist_ok=True)
    for nm in ORDER:
        Image.fromarray(lay[nm]).save(HERE / "layers" / "E" / f"{nm}.png")
    Image.fromarray(out).save(HERE / "standing_E.png")
    print("wrote standing_E.png:", int((out[..., 3] > 0).sum()), "pixels")
