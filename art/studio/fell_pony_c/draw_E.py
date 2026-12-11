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
ORDER = ["tail", "body", "stripe", "neck", "near_hind", "near_fore", "head", "mane", "forelock", "far_ear", "near_ear"]

# ---- the hand finish: {layer: {row: (first column, letters)}}; "." leaves the pixel alone ------------------------
FINISH = {
    "head": {
        26: (52, "eeee"),
        27: (53, "KWe"),
        28: (53, "de.....yYY"),
        29: (57, "yyYKy"),
        30: (57, "yyyyy"),
        31: (56, "uyyyyu"),
        32: (57, "uuu"),
    },
    "far_ear": {15: (45, "K"), 16: (44, "KdK"), 17: (43, "KdcK"), 18: (43, "KdcdK"), 19: (44, "dc")},
    "near_ear": {20: (45, "K"), 21: (44, "KbK"), 22: (44, "KbcK"), 23: (44, "KbcdK"), 24: (45, "KcdK")},
    "forelock": {19: (46, "mgmM"), 20: (46, "gmMM"), 21: (46, "mgmM"), 22: (47, "gmM"), 23: (47, "mM"), 24: (48, "M")},
    "mane": {
        19: (42, "XTgm"),
        20: (40, "XTgmM"),
        21: (39, "XTgmMm"),
        22: (38, "XggmMX"),
        23: (37, "XTgmMXm"),
        24: (36, "XTgmMXgm"),
        25: (35, "XggmMXgmX"),
        26: (34, "XTgmXMgmX"),
        27: (33, "XTgmXXTgmX"),
        28: (32, "XTgmMXggmX"),
        29: (32, "XgmMXTgmX"),
        30: (32, "XTgmXXgmX"),
        31: (31, "XTgmMXgmX"),
        32: (31, "XggmMXmX"),
        33: (31, "XgmMX.X"),
        34: (31, "XmMX"),
    },
    "tail": {
        37: (8, "XTm"),
        38: (7, "XTgmM"),
        39: (6, "XTgmMM"),
        40: (5, "XTgmMM"),
        41: (5, "XggmMM"),
        42: (5, "XTgmMX"),
        43: (5, "XTgmMX"),
        44: (5, "XggmMX"),
        45: (5, "XTgmMX"),
        46: (5, "XggmMX"),
        47: (6, "XTgmMX"),
        48: (6, "XggmX"),
        49: (7, "XTgmX"),
        50: (7, "XgmMX"),
        51: (8, "XgmX"),
        52: (8, "XTmX"),
        53: (8, "XX"),
    },
    "near_hind": {
        57: (10, "ab"),
        58: (11, "dd"),
        59: (11, "QPPQqon"),
        60: (12, "PQPqon"),
        61: (12, "qPnN"),
    },
    "near_fore": {
        55: (45, "bb"),
        56: (44, "ddd"),
        59: (42, "QPPQon"),
        60: (42, "PQPqon"),
        61: (43, "qnN"),
    },
}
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
        lay_of[y, x] = (("near_hind" if x < mid else "near_fore") if nm in LEGS else LAYER.get(nm, "body"))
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
    return lay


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


def build(finish=True):
    lay = base()
    if finish:
        for nm, rows in FINISH.items():
            g = grid(rows)
            m = g[..., 3] > 0
            lay[nm][m] = g[m]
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
    lay = build("--base" not in sys.argv)
    out = compose(lay)
    (HERE / "layers" / "E").mkdir(parents=True, exist_ok=True)
    for nm in ORDER:
        Image.fromarray(lay[nm]).save(HERE / "layers" / "E" / f"{nm}.png")
    Image.fromarray(out).save(HERE / "standing_E.png")
    print("wrote standing_E.png:", int((out[..., 3] > 0).sum()), "pixels")
