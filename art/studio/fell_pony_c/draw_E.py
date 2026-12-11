#!/usr/bin/env python3
"""The Fell Pony's standing east frame, built from the INSIDE of the camera render Jay picked.

    python art/studio/fell_pony_c/draw_E.py      writes this project's layers/E/<part>.png and standing_E.png

Jay, 2026-12-11, on the third pass (a hand drawing inside the render's outline): "it drew there the same exact camera
angle as the last ones youve sent me. the grey render does not match the angle of the horse on the right that was
drawn." An outline does not carry a camera; the inside does. So:

1. The base is the render itself. render_E.png (baked by art/workbench/partmatch.py from the camera ladder's rung C
   render of our own model) says, for every pixel, which part shows there, how lit that surface is by an upper-left
   lamp, and whether it faces up. Every part boundary in the sprite is that map's boundary: how low the neck and chest
   mass reaches, how much of the body is back seen from on top (down to row 44) and how little is flank, that the
   head is a dome seen from above with the eye low and the muzzle hanging at the front, that only two legs show.
   base() turns the light into clean tone steps of the coat, hair, muzzle and hoof ramps. No boundary is moved.
2. The hand finish goes ON TOP and moves no form: the grids below (FINISH) add the eye and lid, nostril and mouth,
   ear shapes, locks in the mane, forelock and tail, the eel stripe's ends, the feather and hoof, knee and hock
   marks where the render's leg segments meet, and build() puts one dark outline round the figure.

python art/workbench/partmatch.py compare fell_pony_c     says, part by part, how far the sprite has left the render.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
PAL = {
    "K": (16, 10, 8), "X": (10, 9, 12),
    "h": (160, 118, 80), "a": (132, 95, 64), "b": (95, 66, 44), "c": (68, 46, 32), "d": (48, 33, 24), "e": (33, 22, 17),
    "f": (22, 14, 11),
    "Y": (196, 164, 124), "y": (140, 108, 80), "u": (98, 74, 56), "W": (255, 250, 236),
    "M": (20, 19, 24), "m": (36, 37, 47), "g": (58, 61, 77), "T": (104, 111, 134),
    "P": (232, 220, 190), "Q": (182, 166, 136), "q": (124, 110, 90),
    "N": (30, 25, 22), "n": (74, 66, 60), "o": (118, 106, 96),
}
# the render's light (0..1) -> tone, per material; first limit the light reaches from the top wins
RAMP = {
    "coat": [(0.985, "h"), (0.94, "a"), (0.83, "b"), (0.66, "c"), (0.50, "d"), (0.30, "e"), (0.0, "f")],
    "hair": [(0.97, "g"), (0.80, "m"), (0.0, "M")],
    "muzzle": [(0.80, "Y"), (0.60, "y"), (0.0, "u")],
    "hoof": [(0.60, "o"), (0.40, "n"), (0.0, "N")],
}
MATERIAL = {"mane": "hair", "mane_hi": "hair", "stripe": "hair", "tail_base": "hair", "tail_tip": "hair",
            "muzzle": "muzzle", "nose": "muzzle", "paw_near": "hoof", "paw_far": "hoof"}
LAYER = {"tail_base": "tail", "tail_tip": "tail", "neck": "neck", "head": "head", "snout": "head", "nose": "head",
         "ear": "head", "eye": "head", "muzzle": "head", "rim": "head", "jaw": "head", "line": "head",
         "mane": "forelock", "mane_hi": "forelock", "stripe": "stripe"}
LEGS = ("leg_near", "paw_near", "sock_mid", "sock_near")
FAR = ("leg_far", "paw_far", "sock_far")                # the far foreleg, stepped half a stride ahead of the chest
ORDER = ["tail", "far_fore", "body", "stripe", "neck", "near_hind", "near_fore", "head", "tack", "mane", "forelock", "far_ear", "near_ear"]

# ---- the hand finish: {layer: {row: (first column, letters)}}; "." leaves the pixel alone ------------------------
FINISH = {
    "head": {
        # the lid and eye; and the pale mealy nose: a small patch round the nostril and lip on a coat-coloured muzzle
        22: (50, "eeee......yY"),
        23: (51, "KWe.....yKY"),
        24: (51, "de......yYy"),
        25: (58, "yyyu"),
        26: (57, "uuu"),
    },
    "far_ear": {9: (46, "K"), 10: (45, "KdK"), 11: (44, "KdcK"), 12: (44, "KdcdK"), 13: (45, "dc")},
    "near_ear": {15: (43, "K"), 16: (42, "KaK"), 17: (42, "KabK"), 18: (42, "KabcK"), 19: (43, "KbcK")},
    "forelock": {14: (45, "gmM"), 15: (45, "mgM"), 16: (45, "gmM"), 17: (46, "mM"), 18: (47, "mM"), 19: (48, "M")},
    # a brush mane along the crest, narrow enough that the neck shows under it
    "mane": {
        13: (42, "XTgm"),
        14: (40, "XTgmM"),
        15: (38, "XTgmM"),
        16: (37, "XggmM"),
        17: (37, "XTgmM"),
        18: (36, "XTgmMX"),
        19: (35, "XggmMX"),
        20: (34, "XTgmMX"),
        21: (33, "XTgmMX"),
        22: (32, "XggmMX"),
        23: (31, "XTgmMX"),
        24: (31, "XggmMX"),
        25: (30, "XTgmMX"),
        26: (30, "XggmMX"),
        27: (30, "XTgmMX"),
        28: (30, "XggmMX"),
        29: (30, "XTgmX"),
        30: (30, "XgmMX"),
        31: (30, "XTmX"),
        32: (30, "XmX"),
    },
    # the tail keeps to the render's tail (within a pixel or two): hair locks, no wider
    "tail": {
        30: (8, "XT"),
        31: (7, "XTg"),
        32: (6, "XTgm"),
        33: (5, "XTgm"),
        34: (4, "XTgmM"),
        35: (4, "XTgmM"),
        36: (4, "XggmM"),
        37: (4, "XTgmM"),
        38: (4, "XggmM"),
        39: (5, "XTgmM"),
        40: (5, "XggmM"),
        41: (5, "XTgmM"),
        42: (6, "XgmM"),
        43: (7, "XTm"),
        44: (8, "XmX"),
        45: (8, "XX"),
    },
    # the far foreleg, half a stride ahead of the chest: the third leg Jay asked for. A whole leg from chest to hoof,
    # darker than the near legs (it stands in the body's shadow), with its own dark line against the chest.
    "far_fore": {37: (48, "Kd"), 38: (48, "Kdc"), 39: (48, "Kdcd"), 40: (47, "Kdccd"), 41: (47, "Kdccd"),
                 42: (46, "Kdcccd"), 43: (46, "Kdccdd"), 44: (45, "Kdccdd"), 45: (45, "dqQQqd"),
                 46: (45, "qQQQqn"), 47: (45, "dqQqnn"), 48: (46, "NnnN")},
    "near_hind": {
        49: (6, "ab"),
        54: (14, "on"),
        55: (8, "qQPPQqon"),
        56: (9, "QPQqonn"),
        57: (10, "qPnNN"),
    },
    "near_fore": {
        56: (40, "bbb"),
        57: (39, "dddd"),
        59: (39, "QPPQqon"),
        60: (39, "PQPPqon"),
        61: (40, "qPQnN"),
        62: (41, "NN"),
    },
}
# ---- the tack: a saddle cloth with a gold border, a girth, a breast strap with a medallion, a headstall -----------
# Letters name the material (R cloth, G gold, S leather); the tone of each pixel is the render's light there, so the
# tack bends with the body under it.
TACK_PAL = {"R": [(0.94, (206, 62, 54)), (0.83, (168, 40, 42)), (0.66, (124, 28, 36)), (0.0, (84, 20, 30))],
            "G": [(0.83, (246, 208, 104)), (0.60, (206, 156, 60)), (0.0, (146, 102, 38))],
            "S": [(0.83, (150, 92, 50)), (0.60, (112, 64, 36)), (0.0, (76, 42, 26))]}
TACK_ROWS = {                                            # straps and the headstall, by hand
    19: (56, "R"), 20: (56, "RR"), 21: (56, "RR"), 22: (56, "G"), 23: (55, "RR"), 24: (55, "RR"), 25: (55, "R"),
    26: (55, "R"),                                       # the noseband
}


def tack_cells():
    cells = {}
    for x in range(17, 29):                              # the cloth: over the back, down the near side, leaning with it
        top, bot = round(27.6 + (x - 17) * 0.17), round(39.5 + (x - 17) * 0.22)
        for y in range(top, bot + 1):
            edge = x in (17, 28) or y == bot
            cells[(y, x)] = "G" if edge else "R"
    for y in range(35, 38):                              # a small gold lozenge on the cloth
        for x in range(22, 25):
            if abs(y - 36) + abs(x - 23) <= 1:
                cells[(y, x)] = "G"
    for y in range(42, 47):                              # the girth
        cells[(y, 22)] = cells[(y, 23)] = "S"
    for x in range(29, 48):                              # the breast strap, two pixels deep, with a gold medallion
        y = round(35 + (x - 29) * 0.28)
        cells[(y, x)] = cells[(y + 1, x)] = "G" if 38 <= x <= 40 else "R"
    cells[(round(35 + 10 * 0.28) - 1, 39)] = cells[(round(35 + 10 * 0.28) + 2, 39)] = "G"
    for y, (x0, letters) in TACK_ROWS.items():
        for i, ch in enumerate(letters):
            cells[(y, x0 + i)] = ch
    return cells


SHIFT_X = 1          # every grid above sits one pixel right: the reshaped muzzle made the figure a pixel longer
OUTLINE_SKIP = set("PT")                                 # pale hair tips at the edge stay pale


def load():
    a = np.asarray(Image.open(HERE / "render_E.png").convert("RGBA")).astype(int)
    names = json.loads((HERE / "render_E.png.json").read_text())["parts"]
    on = a[..., 3] > 0
    return np.where(on, a[..., 0] // 8, -1), a[..., 1] / 255.0, on & (a[..., 2] > 127), names


def base():
    """The render as clean tone steps, split into layers along the render's own part boundaries."""
    part, light, top, names = load()
    on = part >= 0
    mat = np.full((64, 64), "", object)
    lay_of = np.full((64, 64), "", object)
    mid = 30
    for y, x in zip(*np.nonzero(on)):
        nm = names[part[y, x]]
        mat[y, x] = MATERIAL.get(nm, "coat")
        lay_of[y, x] = (("near_hind" if x < mid else "near_fore") if nm in LEGS else
                        "far_fore" if nm in FAR else LAYER.get(nm, "body"))
    for _ in range(2):                                   # the light evened out inside each material, never across one
        new = light.copy()
        for y, x in zip(*np.nonzero(on)):
            v = [light[yy, xx] for yy, xx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1), (y, x))
                 if 0 <= yy < 64 and 0 <= xx < 64 and on[yy, xx] and mat[yy, xx] == mat[y, x]]
            new[y, x] = sum(v) / len(v)
        light = new
    tone = np.full((64, 64), "", object)
    for y, x in zip(*np.nonzero(on)):
        tone[y, x] = next(ch for lim, ch in RAMP[mat[y, x]] if light[y, x] >= lim)
    for _ in range(3):                                   # lone pixels follow their neighbours of the same material
        new = tone.copy()
        for y, x in zip(*np.nonzero(on)):
            nb = [tone[yy, xx] for yy, xx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1))
                  if 0 <= yy < 64 and 0 <= xx < 64 and on[yy, xx] and mat[yy, xx] == mat[y, x]]
            if len(nb) >= 2 and nb.count(tone[y, x]) == 0:
                new[y, x] = max(set(nb), key=nb.count)
        tone = new
    lay = {nm: np.zeros((64, 64, 4), np.uint8) for nm in ORDER}
    for y, x in zip(*np.nonzero(on)):
        lay[lay_of[y, x]][y, x] = (*PAL[tone[y, x]], 255)
    base.light, base.on = light, on
    return lay


def grid(rows):
    L = np.zeros((64, 64, 4), np.uint8)
    for y, (x0, letters) in rows.items():
        for i, ch in enumerate(letters):
            if ch != ".":
                L[y, x0 + i + SHIFT_X] = (*PAL[ch], 255)
    return L


def compose(lay):
    out = np.zeros((64, 64, 4), np.uint8)
    for nm in ORDER:
        m = lay[nm][..., 3] > 0
        out[m] = lay[nm][m]
    return out


def build(finish=True, tack=True):
    lay = base()
    if finish:
        for nm, rows in FINISH.items():
            g = grid(rows)
            m = g[..., 3] > 0
            lay[nm][m] = g[m]
    if finish and tack:
        for (y, x), ch in tack_cells().items():
            x += SHIFT_X
            if base.on[y, x]:                            # the tack lies on the animal, never off it
                lay["tack"][y, x] = (*next(c for lim, c in TACK_PAL[ch] if base.light[y, x] >= lim), 255)
    whole = compose(lay)[..., 3] > 0
    for y, x in zip(*np.nonzero(whole)):                 # a single pixel hanging off the figure is render grit: dropped
        if not any(0 <= yy < 64 and 0 <= xx < 64 and whole[yy, xx] for yy, xx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1))):
            for nm in ORDER:
                lay[nm][y, x] = 0
    whole = compose(lay)[..., 3] > 0
    skip = {PAL[ch] for ch in OUTLINE_SKIP}
    for nm in ORDER:                                     # one dark outline round the whole figure
        L = lay[nm]
        for y, x in zip(*np.nonzero(L[..., 3] > 0)):
            if tuple(int(v) for v in L[y, x][:3]) not in skip and any(
                    not (0 <= yy < 64 and 0 <= xx < 64 and whole[yy, xx])
                    for yy, xx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1))):
                L[y, x] = (*PAL["K"], 255)
    return lay


if __name__ == "__main__":
    import sys
    lay = build("--base" not in sys.argv, "--bare" not in sys.argv)
    out = compose(lay)
    (HERE / "layers" / "E").mkdir(parents=True, exist_ok=True)
    for nm in ORDER:
        Image.fromarray(lay[nm]).save(HERE / "layers" / "E" / f"{nm}.png")
    Image.fromarray(out).save(HERE / "standing_E.png")
    print("wrote standing_E.png:", int((out[..., 3] > 0).sum()), "pixels")
