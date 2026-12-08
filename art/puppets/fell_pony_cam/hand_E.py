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
- legs: one unbroken outline down each side from body to hoof. Hind legs: the front of the gaskin slopes back from
  the stifle to the hock, a dark notch and a light point mark the hock against the tail, the cannon drops plumb, the
  hoof sits a pixel forward. Forelegs stand square under the shoulder: a broad forearm tapering to a knee that bulges
  forward, a plumb cannon; the chest's outline runs straight down into the forearm's front edge (rows 42 to 46), so
  shoulder and leg are one shape. Cannons are five pixels of fill wide (four on the near hind: Jay, "a little bit to thick"). One light band runs the length of each leg through
  coat and stocking; the stocking starts at the joint through one row of dark coat (no dither). The feather (our
  mark against Tibia's horse) flares to seven pixels over the hoof; the hoof has a light top and a dark line under it.
  Far legs are a step darker and stand one pixel higher.
Hind hoof and hock positions are the underlay's (art/models/fell_pony_cam.py through finish.py's underlay_legs()).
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
    "N": (30, 25, 22), "n": (78, 68, 58), "m": (128, 114, 96),                # hoof
}
# the underlay's hoof centre and knee or hock (None where the underlay hides it), from finish.py's check
# The forelegs no longer follow the underlay in this frame (the lead, 2026-12-08: the underlay braced the near foreleg
# far out in front like a prop; it now stands under the shoulder), so only the hind legs are checked.
TARGET = {
          "near_hind": ((25.3, 60.3), (23.1, 55.0)), "far_hind": ((33.9, 59.4), None)}

# each leg: last row of the upper leg, first row of the foot, then {row: (first column, letters)}
LEGS = {
    "far_hind": (53, 57, {
        48: (33, "eee"),
        49: (32, "dcccdK"),
        50: (31, "dcccddK"),
        51: (30, "KdcccdK"),
        52: (30, "KcccdeK"),
        53: (30, "KdddeeK"),
        54: (30, "KhHhhiK"),
        55: (30, "KhHhhiK"),
        56: (30, "KhHhhiK"),
        57: (30, "KQQQQqqK"),
        58: (30, "KQQQqqqK"),
        59: (30, "KqnnnnNK"),
        60: (31, "KNnnNNK"),
        61: (32, "KKKKK"),
    }),
    "far_fore": (53, 57, {
        49: (40, "Kdcccdd"),
        50: (40, "Kdcccdd"),
        51: (40, "KdccddK"),
        52: (40, "KdcccdK"),
        53: (40, "KddddeK"),
        54: (40, "KhHhhiK"),
        55: (40, "KhHhhiK"),
        56: (40, "KhHhhiK"),
        57: (39, "KQQQQqqK"),
        58: (39, "KQQQqqqK"),
        59: (40, "KnnnnNK"),
        60: (40, "KNnnNNK"),
        61: (41, "KKKKK"),
    }),
    "near_hind": (54, 58, {
        46: (19, "DCCCC"),
        47: (19, "DCABCCCCDDE"),
        48: (19, "DCABCCCCCDD"),
        49: (19, "DCABBCCCCCDDK"),
        50: (19, "KDCABBCCCCDK"),
        51: (19, "KKDCABCCCDK"),
        52: (19, "KKKDABCCDK"),
        53: (19, "KKBABCCDK"),
        54: (20, "KKCBCDDK"),
        55: (22, "KGGHIK"),
        56: (22, "KGGHIK"),
        57: (22, "KGGHIK"),
        58: (20, "KQPPPPQqK"),
        59: (20, "KPPPPQQqK"),
        60: (20, "KPPnmmnnNK"),
        61: (22, "KnnnnNNK"),
        62: (23, "KKKKKK"),
    }),
    "near_fore": (54, 58, {
        42: (51, "K"),
        43: (50, "DK"),
        44: (49, "DCK"),
        45: (49, "DCCK"),
        46: (47, "DCBBCK"),
        47: (45, "KDCABCCK"),
        48: (44, "KDCBABCCDK"),
        49: (45, "KDCBABCCDK"),
        50: (46, "KDCBABCDK"),
        51: (47, "KDCABCDK"),
        52: (48, "KDCABCDK"),
        53: (49, "KCAABCDK"),
        54: (49, "KDCBCDDK"),
        55: (49, "KHGGHIK"),
        56: (49, "KHGGHIK"),
        57: (49, "KHGGHIK"),
        58: (48, "KQPPPPQqK"),
        59: (48, "KPPPPQQqK"),
        60: (48, "KPPnmmnNK"),
        61: (49, "KnnnnNNK"),
        62: (50, "KKKKKK"),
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
