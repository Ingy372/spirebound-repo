#!/usr/bin/env python3
"""The Fell Pony's standing east frame in stance A (Jay, 2026-12-08, picked "horse A" from three rough sketches).

    python art/studio/fell_pony_a/draw_E.py [--dump]     writes this project's layers/E/<part>.png and standing_E.png

Stance A against the frame Jay had accepted before: the barrel 8 px shorter (the body turned a third of the way
round, as Tibia's horse is), the neck steep and the head carried 5 px higher and 6 px further back, over the forelegs.
What is kept, pixel for pixel, from the accepted frame (art/puppets/fell_pony_cam): the head, eye, forelock, both
ears, the tail, the hindquarters' outline and all four legs. What is drawn new here: the neck and the mane (hand
grids below), and the tones of the barrel, haunch and shoulder, which are now shaded by form (light on the top of the
haunch, the ribs and the shoulder blade; no wide light band along the back, which read as a view from above).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PUP = ROOT / "art" / "puppets" / "fell_pony_cam"
sys.path.insert(0, str(PUP))
import hand_E          # noqa: E402  the accepted standing frame's legs and ears
import walk_hand_E as W  # noqa: E402  the accepted body split into pieces

PAL = {
    "K": (34, 20, 10), "X": (14, 10, 8),
    "A": (204, 156, 88), "B": (171, 120, 58), "C": (144, 97, 44), "D": (88, 58, 25), "E": (44, 26, 10),
    "F": (163, 113, 53),
    "M": (31, 25, 22), "m": (60, 52, 44), "g": (86, 75, 62), "T": (200, 182, 146),
}
LET = {v: k for k, v in PAL.items()}
N_CUT, CUT0 = 8, 33            # columns taken out of the barrel, from this column
HEAD = (-6, -5)                # the head, forelock and ears: x, y
FAR_IN = 3                     # far legs toward the near ones

# the neck and mane, drawn by hand: {row: (first column, letters)}; "." leaves the pixel alone
ROWS = {
    7: (41, "XTTM"),
    8: (40, "XTTmM"),
    9: (39, "XTTmMM"),
    10: (39, "XmmmXM"),
    11: (38, "XTTmXMM"),
    12: (38, "XmmmmXM"),
    13: (37, "XTTmmXMM"),
    14: (37, "XmmgmmXX"),
    15: (36, "XTTmgmXMX"),
    16: (36, "XmmmXmmXC"),
    17: (36, "XmgmXMMXC"),
    18: (35, "XTTmmXMMXB"),
    19: (35, "XmmgmXMXCB"),
    20: (34, "XTTmmmXMXCB"),
    21: (35, "XmgmXMXCBB"),
    22: (35, "XmmXMMXCBB"),
    23: (35, "XmgXMXCXBBB"),
    24: (34, "XTTmXMXCCBBB"),
    25: (35, "XmmXMXCBBBBD"),
    26: (35, "XmgXXCBBBBBBD"),
    27: (35, "XmMXCCBBBABBD"),
    28: (35, "XmXCCBBBAABBBD"),
    29: (35, "XMXCCBBAAABBBCD"),
    30: (35, "XXCCBBAAAABBBCCCDK"),
}
MANE_LETTERS = "XTmMg"
NECK = {y: (x0, "".join(c if c not in MANE_LETTERS else "." for c in r)) for y, (x0, r) in ROWS.items()}
MANE = {y: (x0, "".join(c if c in MANE_LETTERS else "." for c in r)) for y, (x0, r) in ROWS.items()}
# the light on the body, by form (the lightest coat tone): a crescent round the top of the haunch, a short dash on
# the ribs, and the shoulder blade running up into the light on the neck. {row: [(first column, last column), ...]}
LIGHT_ROWS = {
    31: [(44, 47)],
    32: [(45, 48)],
    33: [(27, 31), (45, 48)],
    34: [(26, 32), (36, 40), (46, 48)],
    35: [(26, 32), (37, 39), (46, 49)],
    36: [(26, 30), (46, 49)],
    37: [(27, 29), (47, 49)],
    38: [(47, 48)],
}
CREASE = [(43, y) for y in range(35, 42)]          # the line behind the shoulder


def base():
    """The kept pieces in stance A, each on its own layer."""
    fz, own, ears = W.pieces()
    st, label = hand_E.draw()
    lay = {}

    def put(nm, mask, f):
        L = lay.setdefault(nm, np.zeros((64, 64, 4), np.uint8))
        for y, x in zip(*np.nonzero(mask)):
            r = f(x, y)
            if r and 0 <= r[0] < 64 and 0 <= r[1] < 64:
                L[r[1], r[0]] = st[y, x]

    grp = lambda *names: np.any([label[k] for k in label if any(k.startswith(n) for n in names)], axis=0)
    put("far_hind", grp("far_hind"), lambda x, y: (x + N_CUT - FAR_IN, y))
    put("far_fore", grp("far_fore"), lambda x, y: (x + FAR_IN, y))
    put("far_ear", label["far_ear"], lambda x, y: (x + HEAD[0], y + HEAD[1]))
    put("tail", own == "tail", lambda x, y: (x + N_CUT, y))
    put("body", own == "barrel", lambda x, y: (x + N_CUT, y) if x < CUT0 else (None if x < CUT0 + N_CUT else (x, y)))
    put("body", own == "neck", lambda x, y: (x, y) if y >= 30 else None)           # shoulder and chest
    put("near_hind", grp("near_hind"), lambda x, y: (x + N_CUT, y))
    put("near_fore", grp("near_fore"), lambda x, y: (x, y))
    put("head", own == "head", lambda x, y: (x + HEAD[0], y + HEAD[1]))
    put("near_ear", label["near_ear"], lambda x, y: (x + HEAD[0], y + HEAD[1]))
    put("forelock", own == "forelock", lambda x, y: (x + HEAD[0], y + HEAD[1]))
    return lay


ORDER = ["far_hind", "far_fore", "far_ear", "tail", "body", "near_hind", "neck", "near_fore", "mane", "head",
         "near_ear", "forelock"]


def grid_layer(rows):
    L = np.zeros((64, 64, 4), np.uint8)
    for y, (x0, letters) in rows.items():
        for i, ch in enumerate(letters):
            if ch != ".":
                L[y, x0 + i] = (*PAL[ch], 255)
    return L


def compose(lay):
    out = np.zeros((64, 64, 4), np.uint8)
    for nm in ORDER:
        if nm in lay:
            m = lay[nm][..., 3] > 0
            out[m] = lay[nm][m]
    return out


def dump(img, x0=20, x1=58, y0=4, y1=40):
    print("     " + "".join(str(x // 10) for x in range(x0, x1)))
    print("     " + "".join(str(x % 10) for x in range(x0, x1)))
    for y in range(y0, y1):
        print(f"{y:3d}  " + "".join("." if not img[y, x, 3] else LET.get(tuple(int(v) for v in img[y, x, :3]), "?")
                                    for x in range(x0, x1)))


def build():
    lay = base()
    lay["neck"] = grid_layer(NECK)
    lay["mane"] = grid_layer(MANE)
    reshade(lay)
    return lay


def reshade(lay):
    """The body's tones by form: mid coat over the flank, darker toward the belly, round highlights, one outline."""
    body = lay["body"]
    m = body[..., 3] > 0
    whole = compose(lay)[..., 3] > 0
    top = np.where(m.any(0), m.argmax(0), 0)
    bot = np.where(m.any(0), 63 - m[::-1].argmax(0), 0)
    for y, x in zip(*np.nonzero(m)):
        edge = any(not (0 <= yy < 64 and 0 <= xx < 64 and whole[yy, xx])
                   for yy, xx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)))
        if edge:
            ch = "K"
        else:
            t = (y - top[x]) / max(1, bot[x] - top[x])
            ch = "B" if t < 0.72 else "C" if t < 0.86 else "D" if t < 0.94 else "E"
            if any(x0 <= x <= x1 for x0, x1 in LIGHT_ROWS.get(y, [])):
                ch = "A"
            elif (x, y) in CREASE:
                ch = "C"
        body[y, x] = (*PAL[ch], 255)


if __name__ == "__main__":
    lay = build()
    out = compose(lay)
    if "--dump" in sys.argv:
        dump(out)
    (HERE / "layers" / "E").mkdir(parents=True, exist_ok=True)
    for nm in ORDER:
        Image.fromarray(lay[nm]).save(HERE / "layers" / "E" / f"{nm}.png")
    Image.fromarray(out).save(HERE / "standing_E.png")
    print("wrote standing_E.png:", int((out[..., 3] > 0).sum()), "pixels")
