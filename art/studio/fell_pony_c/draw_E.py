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
    # the lid and eye, high on the head (Jay: "the eyes are to low"); the pale mealy nose: a small patch round the
    # nostril and lip on a coat-coloured muzzle
    "head": {
        20: (51, "eeee"),
        21: (52, "KWe"),
        22: (52, "de"),
        23: (61, "y"),
        24: (59, "yKy"),
        25: (58, "yYY"),
        26: (58, "uyy"),
    },
    "far_ear": {
        11: (46, "KdK"),
        12: (45, "KdcK"),
        13: (45, "Kdcd"),
        14: (46, "dcd"),
        10: (47, "KK"),
    },
    "near_ear": {
        16: (44, "K"),
        17: (43, "KaK"),
        18: (43, "KabK"),
        19: (43, "KabcK"),
        20: (44, "KbcK"),
    },
    "forelock": {
        15: (46, "gmM"),
        16: (46, "mgM"),
        17: (46, "gmM"),
        18: (47, "mM"),
        19: (48, "mM"),
        20: (49, "M"),
    },
    # a brush mane along the crest, narrow enough that the neck shows under it
    "mane": {
        14: (44, "XTgm"),
        15: (42, "XTgmM"),
        16: (40, "XTgmM"),
        17: (39, "XggmM"),
        18: (39, "XTgmM"),
        19: (38, "XTgmMX"),
        20: (37, "XggmMX"),
        21: (36, "XTgmMX"),
        22: (35, "XTgmMX"),
        23: (34, "XggmMX"),
        24: (33, "XTgmMX"),
        25: (33, "XggmMX"),
        26: (32, "XTgmMX"),
        27: (32, "XggmMX"),
        28: (32, "XTgmMX"),
        29: (32, "XggmMX"),
        30: (31, "XXTgmX"),
        31: (32, "XgmMX"),
        32: (32, "XTmX"),
        33: (32, "XmX"),
    },
    # the tail keeps to the render's tail (within a pixel or two): hair locks, no wider
    "tail": {
        31: (10, "XT"),
        32: (9, "XTg"),
        33: (8, "XTgm"),
        34: (7, "XTgm"),
        35: (6, "XTgmM"),
        36: (6, "XTgmM"),
        37: (6, "XggmM"),
        38: (6, "XTgmM"),
        39: (6, "XggmM"),
        40: (7, "XTgmM"),
        41: (7, "XggmM"),
        42: (7, "XTgmM"),
        43: (8, "XgmM"),
        44: (9, "XTm"),
        45: (10, "XmX"),
        46: (10, "XX"),
    },
    # the far foreleg comes out from under the chest (Jay: it looked "beside the horse instead of under it"): darker
    # than the near legs, its own dark line where it leaves the chest, a dim feather and hoof
    "far_fore": {
        49: (44, "Ked"),
        50: (44, "Ked"),
        51: (44, "Kedd"),
        52: (44, "Keddd"),
        53: (45, "edqQq"),
        54: (47, "Qnn"),
        45: (46, "e"),
    },
    # slim legs (Jay: "the proportions of all the limbs look a little fat"): a light edge, the pale feather, the hoof
    "near_hind": {
        47: (13, "bb"),
        48: (13, "b"),
        55: (12, "qQq"),
        56: (12, "QPPo"),
        57: (12, "PQnn"),
    },
    "near_fore": {
        51: (37, "bb"),
        52: (38, "b"),
        59: (41, "qQPq"),
        60: (41, "QPPo"),
        61: (41, "PQnn"),
    },
}
# pixels taken off the render's outline by hand, (row, column): Jay, 2026-12-11, "there are a few pixels sticking out
# causing it look a little sloppy ... the front right leg, the back right leg, and the snout/mouth". No lone pixel or
# one-pixel bump is left on the outline; rough() below lists any that come back.
ERASE = [(22, 62), (26, 62), (28, 55), (28, 56), (28, 57), (28, 58), (28, 59),      # the nose corner and the lip step
         (56, 10),                                                                   # the near hind hoof's heel
         (52, 50), (54, 45)]                                                                   # the far fore fetlock's corner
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


TACK_SHIFT = (1, 1)  # (rows, columns): the tack was laid out before the figure moved a pixel down and right
OUTLINE_SKIP = set("PT")                                 # pale hair tips at the edge stay pale


def far_fore_at(y, x):
    """The far foreleg's pixels in the render. Pulled in under the chest (Jay: it looked "beside the horse instead of
    under it") it stands so near the body's centre line that the render's near/far rule calls it a near leg, so it is
    told apart by where it is: ahead of the near foreleg and above its knee."""
    return x >= 44 and y <= 55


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
        lay_of[y, x] = ("far_fore" if nm in FAR or (nm in LEGS and far_fore_at(y, x)) else
                        ("near_hind" if x < mid else "near_fore") if nm in LEGS else LAYER.get(nm, "body"))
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
                L[y, x0 + i] = (*PAL[ch], 255)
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
            y, x = y + TACK_SHIFT[0], x + TACK_SHIFT[1]
            if base.on[y, x]:                            # the tack lies on the animal, never off it
                lay["tack"][y, x] = (*next(c for lim, c in TACK_PAL[ch] if base.light[y, x] >= lim), 255)
    if finish:
        for y, x in ERASE:
            for nm in ORDER:
                lay[nm][y, x] = 0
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


def rough(al):
    """The outline's loose ends: (spurs, dents). A spur is a filled pixel held by one neighbour or none (a pixel
    sticking out); a dent is an empty pixel closed in on three sides or four."""
    def nb(y, x):
        return sum(1 for yy, xx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)) if 0 <= yy < 64 and 0 <= xx < 64 and al[yy, xx])
    spurs = [(int(y), int(x)) for y, x in zip(*np.nonzero(al)) if nb(y, x) <= 1]
    dents = [(int(y), int(x)) for y, x in zip(*np.nonzero(~al)) if nb(y, x) >= 3]
    return spurs, dents


if __name__ == "__main__":
    import sys
    lay = build("--base" not in sys.argv, "--bare" not in sys.argv)
    out = compose(lay)
    (HERE / "layers" / "E").mkdir(parents=True, exist_ok=True)
    for nm in ORDER:
        Image.fromarray(lay[nm]).save(HERE / "layers" / "E" / f"{nm}.png")
    Image.fromarray(out).save(HERE / "standing_E.png")
    print("wrote standing_E.png:", int((out[..., 3] > 0).sum()), "pixels")
    spurs, dents = rough(out[..., 3] > 0)
    print("outline: pixels sticking out (row, column):", spurs or "none", "| one-pixel dents:", dents or "none")
