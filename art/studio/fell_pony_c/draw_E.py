#!/usr/bin/env python3
"""The Fell Pony's standing east frame drawn inside the camera Jay picked (2026-12-09: "i think these two are the
closest to the camera angles": east = a camera tilted 55 degrees down).

    python art/studio/fell_pony_c/draw_E.py      writes this project's layers/E/<part>.png and standing_E.png

Nothing of the earlier ponies is used here but the palette. The silhouette is the camera's mask
(art/workbench/cameras/horse_mask_E.png). planes_E.png holds, for every pixel of that mask, what the grey render of our
own pony model shows there: which part it is (red: 1 body, 2 neck and chest, 3 head, 4 muzzle, 5 ear, 6 mane, 7 leg,
8 hoof, 9 tail) and how much light a lamp at the upper left puts on that surface (green). Where instinct and the
render disagree, the render wins: what it shows as a top surface (back, rump, the top of the neck and head) is drawn
lit, the flank under it is the darker side, the far legs stay hidden behind the barrel.

Step 1, blocking: each coat pixel takes one of five clean tones from the render's light. Step 2, by hand (the grids
and lists below): one dark outline, the mane seen from on top along the crest with pale tips and locks falling toward
us, the forelock, two broad leaf ears, the eye, the pale muzzle, dark stockings with a feather flare over light
hooves, a tail with weight. Mane, ears, feather and tail leave the mask by a pixel or two (they are not on the model).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
PAL = {
    "K": (34, 20, 10), "X": (14, 10, 8),
    "A": (204, 156, 88), "B": (171, 120, 58), "C": (144, 97, 44), "D": (88, 58, 25), "E": (44, 26, 10),
    "Y": (247, 221, 136), "W": (255, 252, 240),
    "M": (31, 25, 22), "m": (60, 52, 44), "g": (86, 75, 62), "T": (200, 182, 146),
    "G": (118, 100, 80), "H": (78, 64, 52), "I": (46, 37, 30),
    "P": (200, 182, 146), "Q": (155, 140, 113), "q": (110, 98, 80),
    "N": (30, 25, 22), "n": (78, 68, 58), "o": (128, 114, 96),
}
BODY, NECK, HEAD, MUZZLE, EAR, MANE, LEG, HOOF, TAIL = range(1, 10)
STEPS = [(192, "A"), (160, "B"), (105, "C"), (50, "D"), (0, "E")]      # the render's light -> coat tone

# ---- by hand: {row: (first column, letters)}; "." leaves the pixel alone ------------------------------------
MANE = {
    18: (44, "XTT"),
    19: (42, "XTTmM"),
    20: (40, "XTTmMM"),
    21: (39, "XTmmMMX"),
    22: (38, "XTmmMMmX"),
    23: (37, "XTmmMXMM"),
    24: (36, "XTmmMMmXX"),
    25: (35, "XTmmMXMMm"),
    26: (34, "XTmmMMmXMX"),
    27: (33, "XTmmMXMM.M"),
    28: (32, "XTmmMMmX.X"),
    29: (32, "XmmMMXMM"),
    30: (32, "XmMMmX.M"),
    31: (31, "XTmMX..X"),
    32: (31, "XmMX"),
    33: (32, "XX"),
}
FORELOCK = {
    19: (48, "XMmMX"),
    20: (49, "MmMM"),
    21: (50, "MmM"),
    22: (50, "MTM"),
    23: (51, "TM"),
    24: (52, "T"),
}
EARS = {
    "far_ear": {14: (47, "K"), 15: (46, "KBK"), 16: (45, "KBCDK"), 17: (45, "KBCDK"), 18: (46, "BCD")},
    "near_ear": {14: (52, "K"), 15: (51, "KAK"), 16: (50, "KABCK"), 17: (50, "KABCK"), 18: (51, "ABC")},
}
FACE = {
    21: (54, "AA"),
    22: (55, "AA"),
    23: (56, "AA"),
    24: (54, "KK.AA"),
    25: (54, "KW..AA"),
    26: (58, "AA"),
    28: (60, "YY"),
    29: (59, "YYKY"),
    30: (59, "YYY"),
    31: (59, "BY"),
    32: (58, "KKK"),
}
TAILG = {
    37: (8, "XM"), 38: (7, "XMm"), 39: (6, "XMmM"), 40: (5, "XMmMM"), 41: (4, "XMmmMM"), 42: (4, "XMmgMM"),
    43: (4, "XMmgMM"), 44: (4, "XMmmMM"), 45: (4, "XMmgMM"), 46: (4, "XMmmMX"), 47: (4, "XMmgMX"), 48: (4, "XMmmMX"),
    49: (5, "XMmMX"), 50: (5, "XMmgMX"), 51: (5, "XTmMMX"), 52: (5, "XmMM"), 53: (5, "XTmM"), 54: (5, "XmTM"),
    55: (6, "XTm"), 56: (6, "XT"), 57: (7, "X"),
}
FEET = {
    "near_hind": {
        53: (9, "KCBCCCDDDDEEEK"),
        54: (9, "KCBCCDDDDEEEK"),
        55: (9, "KDCBCCDDEEK"),
        56: (9, "KHGGHHIIIK"),
        57: (9, "KHGGHHIIK"),
        58: (10, "KHGGHIIK"),
        59: (9, "KQPPPPQQqK"),
        60: (9, "KPPPPPQQqK"),
        61: (10, "KPnooonNK"),
        62: (11, "KKKKKKK"),
    },
    "near_fore": {
        53: (35, "KEEDDCBCCCDDDK"),
        54: (36, "KEEDCBCCCDDDK"),
        55: (38, "KEEDCBCCDDK"),
        56: (39, "KEHGGHHIIK"),
        57: (40, "KHGGHHIIK"),
        58: (41, "KHGGHIIK"),
        59: (40, "KQPPPPQQqK"),
        60: (40, "KPPPPPQQqK"),
        61: (41, "KPnooonNK"),
        62: (42, "KKKKKKK"),
    },
}
PATCH = {}                                   # last corrections on the body/neck/head layers


def grid(rows):
    L = np.zeros((64, 64, 4), np.uint8)
    for y, (x0, letters) in rows.items():
        for i, ch in enumerate(letters):
            if ch != ".":
                L[y, x0 + i] = (*PAL[ch], 255)
    return L


def block():
    """Step 1: the planes of the render as clean coat tones, split into part layers."""
    pl = np.asarray(Image.open(HERE / "planes_E.png").convert("RGBA")).astype(int)
    part, light, on = pl[..., 0], pl[..., 1].astype(float), pl[..., 3] > 0
    for _ in range(2):                                        # the light smoothed a little, so the tones fall in bands
        acc, cnt = light * on, on.astype(float)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            acc = acc + np.roll(light * on, (dy, dx), (0, 1)); cnt = cnt + np.roll(on, (dy, dx), (0, 1))
        light = np.where(on, acc / np.maximum(cnt, 1), 0)
    light = light + 28 * np.isin(part, (NECK, HEAD, MUZZLE, EAR, MANE))   # chest and head face us: a step lighter
    tone = np.full((64, 64), "", object)
    for y, x in zip(*np.nonzero(on)):
        tone[y, x] = next(ch for lim, ch in STEPS if light[y, x] >= lim)
        if tone[y, x] == "E" and all(on[min(63, y + d), x] and part[min(63, y + d), x] not in (LEG, HOOF) for d in (1, 2)):
            tone[y, x] = "D"                                  # the darkest tone only along the underside, never as a blot
    for _ in range(2):                                        # no lone pixels: a pixel no neighbour agrees with follows them
        new = tone.copy()
        for y, x in zip(*np.nonzero(on)):
            nb = [tone[yy, xx] for yy, xx in ((y-1, x), (y+1, x), (y, x-1), (y, x+1)) if 0 <= yy < 64 and 0 <= xx < 64 and on[yy, xx]]
            if nb and tone[y, x] not in nb:
                new[y, x] = max(set(nb), key=nb.count)
        tone = new
    lay = {n: np.zeros((64, 64, 4), np.uint8) for n in ("tail", "body", "neck", "near_hind", "near_fore", "head")}
    for y, x in zip(*np.nonzero(on)):
        p = part[y, x]
        nm = ("tail" if p == TAIL else "head" if p in (HEAD, MUZZLE, EAR, MANE) else "neck" if p == NECK else
              ("near_hind" if x < 30 else "near_fore") if p in (LEG, HOOF) else "body")
        lay[nm][y, x] = (*PAL[tone[y, x]], 255)
    return lay, on


ORDER = ["tail", "body", "neck", "near_hind", "near_fore", "head", "far_ear", "mane", "near_ear", "forelock"]


def compose(lay):
    out = np.zeros((64, 64, 4), np.uint8)
    for nm in ORDER:
        if nm in lay:
            m = lay[nm][..., 3] > 0
            out[m] = lay[nm][m]
    return out


def over(layer, g):
    m = g[..., 3] > 0
    layer[m] = g[m]


def build():
    lay, on = block()
    over(lay["tail"], grid(TAILG))
    over(lay["head"], grid(FACE))
    for nm, rows in FEET.items():
        over(lay[nm], grid(rows))
    for nm, rows in PATCH.items():
        over(lay[nm], grid(rows))
    lay["mane"] = grid(MANE)
    lay["forelock"] = grid(FORELOCK)
    for nm, rows in EARS.items():
        lay[nm] = grid(rows)
    whole = compose(lay)[..., 3] > 0                            # one dark outline round the whole figure
    for nm in ("tail", "body", "neck", "near_hind", "near_fore", "head"):
        L = lay[nm]
        for y, x in zip(*np.nonzero(L[..., 3] > 0)):
            if any(not (0 <= yy < 64 and 0 <= xx < 64 and whole[yy, xx]) for yy, xx in ((y-1, x), (y+1, x), (y, x-1), (y, x+1))):
                if tuple(L[y, x][:3]) not in (PAL["P"], PAL["T"]):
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
