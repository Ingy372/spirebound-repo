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
  shoulder and leg are one shape. Cannons are five rows long and five pixels of fill wide (four on the near hind: Jay, "a little bit to thick"). One light band runs the length of each leg through
  coat and stocking; the stocking starts at the joint through one row of dark coat (no dither). The feather (our
  mark against Tibia's horse) flares to seven pixels over the hoof; the hoof has a light top and a dark line under it.
  Far legs are a step darker and stand one pixel higher.
The accepted body is drawn RAISE rows higher than frozen_E.png holds it, with longer cannons (see RAISE below).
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
# Jay, 2026-12-08, on the walk: "the angle on it might still be wrong? it looks higher from tibias horse image". The
# study (.local/review/hl10/angle/angle_study.txt) found three causes; the two that need no accepted pixel repainted
# are done here: the whole accepted body stands RAISE px higher on the canvas with the cannons that much longer (they
# were 3 px, shorter than the feather and hoof under them), and the far legs stand 6 px from the near ones instead of
# 8 and 9, so there is open air under the belly as there is under Tibia's horse instead of four legs in a row.
RAISE = 2

# each leg: last row of the upper leg, first row of the foot, then {row: (first column, letters)}
LEGS = {
    "far_hind": (51, 57, {
        46: (31, "eee"),
        47: (30, "dcccdK"),
        48: (29, "dcccddK"),
        49: (28, "KdcccdK"),
        50: (28, "KcccdeK"),
        51: (28, "KdddeeK"),
        52: (28, "KhHhhiK"),
        53: (28, "KhHhhiK"),
        54: (28, "KhHhhiK"),
        55: (28, "KhHhhiK"),
        56: (28, "KhHhhiK"),
        57: (27, "KQQQQqqK"),
        58: (27, "KQQQqqqK"),
        59: (28, "KnnnnNK"),
        60: (28, "KNnnNNK"),
        61: (29, "KKKKK"),
    }),
    "far_fore": (51, 57, {
        47: (43, "Kdcccdd"),
        48: (43, "Kdcccdd"),
        49: (43, "KdccddK"),
        50: (43, "KdcccdK"),
        51: (43, "KddddeK"),
        52: (43, "KhHhhiK"),
        53: (43, "KhHhhiK"),
        54: (43, "KhHhhiK"),
        55: (43, "KhHhhiK"),
        56: (43, "KhHhhiK"),
        57: (42, "KQQQQqqK"),
        58: (42, "KQQQqqqK"),
        59: (43, "KnnnnNK"),
        60: (43, "KNnnNNK"),
        61: (44, "KKKKK"),
    }),
    "near_hind": (52, 58, {
        44: (19, "DCCCC"),
        45: (19, "DCABCCCCDDE"),
        46: (19, "DCABCCCCCDD"),
        47: (19, "DCABBCCCCCDDK"),
        48: (19, "KDCABBCCCCDK"),
        49: (19, "KKDCABCCCDK"),
        50: (19, "KKKDABCCDK"),
        51: (19, "KKBABCCDK"),
        52: (20, "KKCBCDDK"),
        53: (22, "KGGHIK"),
        54: (22, "KGGHIK"),
        55: (22, "KGGHIK"),
        56: (22, "KGGHIK"),
        57: (22, "KGGHIK"),
        58: (20, "KQPPPPQqK"),
        59: (20, "KPPPPQQqK"),
        60: (20, "KPPnmmnnNK"),
        61: (22, "KnnnnNNK"),
        62: (23, "KKKKKK"),
    }),
    "near_fore": (52, 58, {
        40: (51, "K"),
        41: (50, "DK"),
        42: (49, "DCK"),
        43: (49, "DCCK"),
        44: (47, "DCBBCK"),
        45: (45, "KDCABCCK"),
        46: (44, "KDCBABCCDK"),
        47: (45, "KDCBABCCDK"),
        48: (46, "KDCBABCDK"),
        49: (47, "KDCABCDK"),
        50: (48, "KDCABCDK"),
        51: (49, "KCAABCDK"),
        52: (49, "KDCBCDDK"),
        53: (49, "KHGGHIK"),
        54: (49, "KHGGHIK"),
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
        13: (58, "K"),
        14: (57, "KcK"),
        15: (56, "KccdK"),
        16: (57, "ccdK"),
        17: (58, "cdK"),
        18: (59, "K"),
    },
    "near_ear": {
        11: (53, "K"),
        12: (52, "KAK"),
        13: (51, "KACDK"),
        14: (51, "KACDK"),
        15: (51, "AC"),
        16: (51, "BC"),
        17: (51, "CD"),
        18: (51, "CD"),
    },
}
PAINT_ORDER = ["far_hind", "far_fore", "far_ear", "near_hind", "near_fore", "near_ear"]


def draw():
    frozen = np.roll(np.asarray(Image.open(HERE / "frozen_E.png").convert("RGBA")), -RAISE, axis=0)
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
                if frozen[y, x, 3] and nm.startswith("far_") and nm in LEGS:
                    continue                           # a far leg goes behind the body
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
    meta["raise"] = RAISE              # frozen_E.png and the frozen parts' "at" are RAISE rows lower than they are drawn
    (HERE / "parts.json").write_bytes((json.dumps(meta, indent=1) + "\n").encode())
    print("wrote standing_E.png;", int((out[..., 3] > 0).sum()), "pixels")
