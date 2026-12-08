#!/usr/bin/env python3
"""The Fell Pony's standing east frame: ears and legs drawn pixel by pixel (the Fable session, 2026-12-08).

    python art/puppets/fell_pony_cam/hand_E.py      writes standing_E.png, the ear and leg parts and parts.json

Jay accepted the body, back, croup, tail, mane, forelock, eye and head (commit 5a37f869); those pixels are
frozen_E.png (that commit's frame with every ear and leg pixel taken out) and this script can not change one of them: it
refuses to paint on a frozen pixel. Everything else here is a hand-written pixel grid, one row of letters per
row of the sprite. finish.py made the frozen parts and is kept as the record of them; it no longer writes the frame.

What the grids hold (Jay: "ears are too skinny ... tibias are a lot wider"; "the legs are choppy and broken. its not
a complete leg all the way down"):
- ears: leaves three pixels of fill wide through the middle with a one-pixel tip; the near ear's lower half tucks
  behind the forelock, the far ear is lower, a step darker and leans away;
- legs: one unbroken outline down each side from body to hoof. Hind legs: the front of the gaskin slopes back to the
  hock, the point of the hock stands out behind, the cannon drops plumb, the pastern carries the hoof forward.
  Forelegs: the forearm slopes forward from the breast, a knee that bulges to the front, the cannon on to the fetlock.
  One light band runs the length of each leg through coat and stocking; the stocking starts at the joint through one
  row of dark coat (no dither); the feather widens the foot and hangs over the hoof. Far legs a step darker.
Hoof and joint positions are the underlay's (art/models/fell_pony_cam.py through finish.py's underlay_legs()).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
PAL = {
    "K": (34, 20, 10),                                                        # outline
    "A": (204, 156, 88), "B": (171, 120, 58), "C": (144, 97, 44), "D": (88, 58, 25), "E": (44, 26, 10),   # coat
    "c": (122, 82, 36), "d": (88, 58, 25), "e": (58, 36, 14),                 # far-side coat
    "G": (118, 100, 80), "H": (78, 64, 52), "I": (46, 37, 30),                # stocking
    "h": (62, 50, 40), "i": (38, 30, 24),                                     # far-side stocking
    "P": (200, 182, 146), "Q": (155, 140, 113), "q": (110, 98, 80),           # feather
    "N": (20, 17, 16), "n": (70, 62, 54),                                     # hoof
}
# the underlay's hoof centre and knee or hock (None where the underlay hides it), from finish.py's check
TARGET = {"near_fore": ((58.1, 60.7), (53.4, 55.8)), "far_fore": ((48.1, 58.9), None),
          "near_hind": ((25.3, 60.3), (23.1, 55.0)), "far_hind": ((33.9, 59.4), None)}

# each leg: last row of the upper leg, first row of the foot, then {row: (first column, letters)}
LEGS = {
    "far_hind": (55, 58, {
        48: (33, "eee"),
        49: (31, "dcccddK"),
        50: (30, "dcccddK"),
        51: (29, "KdcccddK"),
        52: (29, "KdccddK"),
        53: (29, "KdccddK"),
        54: (29, "KdcdddK"),
        55: (30, "KdddeK"),
        56: (31, "KhhiK"),
        57: (31, "KhhiK"),
        58: (31, "KQqhhqK"),
        59: (31, "KQqhqQK"),
        60: (32, "KNnNNK"),
        61: (33, "KKKK"),
    }),
    "far_fore": (55, 58, {
        48: (44, "K"),
        49: (41, "Kdccd"),
        50: (41, "Kdccde"),
        51: (41, "KdccdK"),
        52: (41, "KdccdK"),
        53: (42, "KdccdK"),
        54: (43, "KdccdK"),
        55: (44, "KdddK"),
        56: (45, "KhhiK"),
        57: (45, "KhhiK"),
        58: (45, "KQqhhqK"),
        59: (45, "KQqhqQK"),
        60: (46, "KNnNNK"),
        61: (47, "KKKK"),
    }),
    "near_hind": (55, 59, {
        46: (19, "DCCCC"),
        47: (19, "DCABCCCCDDE"),
        48: (19, "DCABCCCCCDD"),
        49: (19, "DCABCCCCCDDK"),
        50: (19, "DCABCCCCDDK"),
        51: (19, "DCABCCCDDK"),
        52: (19, "DCBBCCCDK"),
        53: (19, "DCBBCCDK"),
        54: (20, "DBBCCDK"),
        55: (20, "DDCDDEK"),
        56: (20, "KKGHHIK"),
        57: (21, "KGHHIK"),
        58: (21, "KGHHIK"),
        59: (21, "KPPQHQK"),
        60: (21, "KPPQHQPK"),
        61: (22, "KNNnNNK"),
        62: (23, "KKKKK"),
    }),
    "near_fore": (56, 59, {
        46: (47, "DCBK"),
        47: (45, "EDCABCCK"),
        48: (45, "KDCABCCDK"),
        49: (46, "KDCABCDK"),
        50: (47, "KDCABCDK"),
        51: (48, "KCABCDK"),
        52: (49, "KCABCDK"),
        53: (50, "KCBCDK"),
        54: (51, "KCBCDK"),
        55: (51, "KCABCDK"),
        56: (51, "KDDCDDK"),
        57: (53, "KGHHIK"),
        58: (54, "KGHHIK"),
        59: (54, "KPQHHQK"),
        60: (55, "KPPQQPK"),
        61: (56, "KNNnNNK"),
        62: (57, "KKKKK"),
    }),
}
EARS = {
    "far_ear": {
        15: (58, "K"),
        16: (57, "KcK"),
        17: (56, "KccdK"),
        18: (57, "ccdK"),
        19: (58, "cdK"),
        20: (59, "K"),
    },
    "near_ear": {
        13: (53, "K"),
        14: (52, "KAK"),
        15: (51, "KACDK"),
        16: (51, "KACDK"),
        17: (51, "AC"),
        18: (51, "BC"),
        19: (51, "CD"),
        20: (51, "CD"),
    },
}
PAINT_ORDER = ["far_hind", "far_fore", "far_ear", "near_hind", "near_fore", "near_ear"]


def draw():
    frozen = np.asarray(Image.open(HERE / "frozen_E.png").convert("RGBA"))
    out = frozen.copy()
    label = {}                                         # part name -> mask
    for nm in PAINT_ORDER:
        if nm in LEGS:
            last_upper, first_foot, rows = LEGS[nm]
            part_of = lambda y: "upper" if y <= last_upper else ("lower" if y < first_foot else "hoof")
        else:
            rows, part_of = EARS[nm], None
        for y, (x0, letters) in rows.items():
            for i, ch in enumerate(letters):
                x = x0 + i
                if frozen[y, x, 3]:
                    raise SystemExit(f"{nm}: row {y} column {x} is a frozen pixel")
                out[y, x] = (*PAL[ch], 255)
                key = f"{nm}_{part_of(y)}" if part_of else nm
                for m in label.values():
                    m[y, x] = False
                label.setdefault(key, np.zeros((64, 64), bool))[y, x] = True
    return out, label


def centre(m):
    ys, xs = np.nonzero(m)
    return (round(float(xs.mean()), 1), round(float(ys.mean()), 1)) if len(ys) else None


if __name__ == "__main__":
    out, label = draw()
    Image.fromarray(out).save(HERE / "standing_E.png")
    meta = json.loads((HERE / "parts.json").read_text())
    for nm, m in label.items():
        ys, xs = np.nonzero(m)
        x0, y0, x1, y1 = int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1
        L = np.zeros((64, 64, 4), np.uint8)
        L[m] = out[m]
        Image.fromarray(L[y0:y1, x0:x1]).save(HERE / "parts" / f"{nm}.png")
        meta["parts"][nm] = {"file": f"parts/{nm}.png", "at": [x0, y0], "pivot": [x0 + (x1 - x0) // 2, y0]}
    (HERE / "parts.json").write_bytes((json.dumps(meta, indent=1) + "\n").encode())
    print("leg        hoof: underlay -> drawn (px)        knee/hock: underlay -> drawn (px)")
    worst = 0.0
    for nm, (th, tj) in TARGET.items():
        last_upper = LEGS[nm][0]
        up = label[f"{nm}_upper"]
        joint = np.zeros_like(up)
        joint[last_upper] = up[last_upper]              # the row where the upper leg meets the lower
        dh, dj = centre(label[f"{nm}_hoof"]), centre(joint)
        dist = lambda a, b: round(float(np.hypot(a[0] - b[0], a[1] - b[1])), 1) if a and b else 0.0
        worst = max(worst, dist(th, dh), dist(tj, dj))
        print(f"{nm:10s} {th} -> {dh} ({dist(th, dh)})    {tj} -> {dj if tj else None} ({dist(tj, dj)})")
    print("largest difference:", worst, "px", "(ok)" if worst <= 1.0 else "(OVER 1 px)")
