#!/usr/bin/env python3
"""AI2: the Unrelieved Watchman and the Walking Cairn facing EAST as true side views (Jay, 2026-12-26: "we have
stopped following the art directions. almost every drawing is looking at the camera instead a side view of it facing
the proper way."). Their east pictures were the south pictures with the face kept: both eyes, chest square to us.

art/CLAUDE.md, "East is not south": facing east a figure is seen from its side: one eye at most, the face and chest
turned the way it walks, the near arm and leg in front of the far ones. So, one picture each, beside the south view:
  * the Watchman: the helm in profile with its brim reaching forward, the black face open only at the front with ONE
    eye, the neck guard closing the back of the head, a narrower cloak, the near arm across the body holding the
    lantern out in front, the halberd upright in the far hand beyond him;
  * the Cairn: a narrower stack, the head stone with a brow jutting east and ONE ember eye under it, the near arm
    (shoulder, forearm, fist) hanging in front of the chest boulder, only the far fist showing beyond, the near leg
    and foot in front of the far ones, which stand a step behind.

  python art/sketches/ai2_side_east.py      # -> .local/review/season2/<name>/side/{E_0.png,side.png}
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ai2_round as R  # noqa: E402

SPEC, DARK, IRON, STONE, MOSS = R.SPEC, R.DARK, R.IRON, R.STONE, R.MOSS


def watchman_east():
    f = R.Fig(lean=17, about=(46.0, 40.0), size=0.9, move=(-5.0, -1.0))
    folds = lambda x, y: 0.06 * np.sin(x * 1.1) + 0.04 * np.sin(x * 0.5 - 1.0)
    cloak = lambda x, y: folds(x, y) - np.clip((y - 50) / 14.0, 0, 1) * 0.25
    f.put([(57.5, 8), (60.5, 8), (60.5, 63), (57.5, 63)], SPEC, round_=1.6, base=0.36)            # the halberd, beyond him
    f.put([(57.6, 9), (59, 1), (60.4, 9)], SPEC, round_=0.8, base=0.8)                            # its spike
    f.put([(60.5, 9), (64, 8), (67.5, 12), (68, 17), (64.5, 21.5), (60.5, 20)], SPEC, round_=0.5, base=0.46,
          tex=lambda x, y: (x - 62) * 0.09)                                                        # the blade, edge forward
    f.put([(56, 40), (62, 40), (62, 44), (56, 44)], SPEC, round_=1.3, base=0.6)                   # the far fist on the shaft
    f.put([(40, 40), (44, 35), (51, 35), (55, 40), (56, 50), (55 + 0, 60), (52.5, 53), (50, 63), (47.5, 54), (44.5, 62),
           (42, 53), (40, 58), (39, 47)], SPEC, round_=1.3, base=0.36, tex=cloak, hi=0.72)       # the cloak from its side: narrower
    f.put([(47 + 5 * np.cos(t), 37.5 + 3.2 * np.sin(t)) for t in np.linspace(0, 6.283, 24)], SPEC,
          round_=1.0, base=0.52, hi=0.8)                                                           # one shoulder toward us
    f.put([(40, 27), (47, 27), (47, 36), (44, 37), (40, 33)], SPEC, round_=1.2, base=0.36)        # the neck guard: the back of the head
    f.flat([(47, 27), (54, 27), (55, 32), (51, 36.5), (47, 36)], DARK[0])                         # the black face, open only to the east
    f.put([(41, 25), (43, 18.5), (48, 15.5), (53, 18), (55.5, 26), (47, 25.5)], SPEC, round_=1.7, base=0.62)   # the helm's dome, round from the side
    f.put([(38, 27), (46, 23), (59, 25.5), (61, 29.5), (47, 28), (39, 30)], SPEC, round_=0.9, base=0.74)   # the brim, long to the front
    f.put([(44, 38), (49, 37.5), (55, 45), (53, 49), (46, 43)], SPEC, round_=1.5, base=0.46, tex=folds)   # the near arm, reaching forward
    f.put([(51.5, 46), (56, 46), (56, 50), (51.5, 50)], SPEC, round_=1.2, base=0.78)              # its hand
    a = f.finish()
    hx, hy = (int(round(v)) for v in f.turn([(54, 50.5)])[0])
    K, D, M, L, W = (10, 12, 18), IRON[1], IRON[3], SPEC[4], SPEC[5]
    rows = ["..KKKK..", ".KMMMMK.", "KMMMMMMK", "KDDDDDDK", "KWWLKLLK", "KWLLKLLK", "KWLLKLLK", "KLLLKLLK", "KDDDDDDK", ".KKKKKK."]
    hy = min(hy, 63 - len(rows))
    hx = min(hx, 59)
    for r, row in enumerate(rows):
        for c, ch in enumerate(row):
            if ch != ".":
                a[hy + r, hx - 4 + c] = (*{"K": K, "D": D, "M": M, "L": L, "W": W}[ch], 255)
    x, y = f.turn([(51.4, 30.6)])[0]                                                              # ONE cold eye
    a[int(y):int(y) + 2, int(x):int(x) + 2] = (*SPEC[5], 255)
    return a


def cairn_east():
    f = R.Fig(lean=15, about=(44.0, 40.0), size=0.94, move=(0.0, 0.0))
    f.seam = 0.22
    st = lambda k: R.grain(1.6 + 0.37 * k, 0.07)
    stones = [
        ([(33, 53), (41, 52), (43, 58), (41, 62), (33, 61), (31, 57)], 0.36),        # 1 the far foot, a step behind
        ([(34, 45), (41, 44), (43, 50), (41, 54), (34, 53)], 0.38),                  # 2 the far leg
        ([(56, 36), (61, 36), (63, 43), (60, 47), (56, 44)], 0.38),                  # 3 the far fist, showing beyond the chest
        ([(36, 38), (46, 36.5), (55, 38), (57, 43), (55, 47), (45, 48), (37, 47), (34, 43)], 0.5),   # 4 the hip slab, end on
        ([(43, 46), (53, 45), (56, 51), (54, 55), (44, 55), (41, 50)], 0.52),        # 5 the near leg
        ([(43, 55), (54, 53), (58, 58), (57, 63), (44, 63), (41, 59)], 0.5),         # 6 the near foot, forward
        ([(36, 21), (45, 17.5), (54, 19), (58, 26), (57, 36), (46, 38.5), (37, 37), (34, 29)], 0.55),   # 7 the chest boulder, bulging east
        ([(38, 20), (46, 19), (49, 25), (46, 30.5), (39, 30), (36, 25)], 0.62),      # 8 the near shoulder, on the chest's side
        ([(39, 30), (47, 30), (49.5, 37), (47, 42), (40, 41.5), (37.5, 36)], 0.56),  # 9 the near forearm, hanging in front
        ([(40, 41.5), (48.5, 41.5), (51, 48), (47.5, 52), (40.5, 50.5), (38, 46)], 0.62),   # 10 the near fist
        ([(39, 8.5), (47, 7), (53, 9), (58, 11.5), (55, 16), (50, 18.5), (41, 18.5), (37, 13.5)], 0.6),  # 11 the head stone, its brow jutting east
        ([(41, 2.5), (46, 2), (48.5, 5), (46, 7.5), (41, 7.5), (39.5, 5)], 0.66),    # 12 the little top stone
    ]
    for k, (pts, base) in enumerate(stones):
        f.put(pts, STONE, round_=1.5, base=base, tex=st(k), hi=0.92)
    a = f.finish()
    rng = np.random.RandomState(7)
    part = f.part
    gap = np.zeros((64, 64), bool)
    gap[:, :-1] |= (part[:, :-1] != part[:, 1:]) & (part[:, :-1] > 0) & (part[:, 1:] > 0)
    gap[:-1, :] |= (part[:-1, :] != part[1:, :]) & (part[:-1, :] > 0) & (part[1:, :] > 0)
    a[gap, :3] = (26, 24, 26)
    for k in range(1, len(stones) + 1):
        ys, xs = np.nonzero(part == k)
        if not len(ys):
            continue
        for x in np.unique(xs):
            col = ys[xs == x]
            if k in (4, 7, 8, 11, 12) and (x // 3 + k) % 3 != 0:
                for dy in range(1, 1 + rng.randint(1, 3)):
                    y = col.min() + dy
                    if part[y, x] == k:
                        a[y, x, :3] = MOSS[min(3, 3 - dy + rng.randint(0, 2))]
        for _ in range(3):
            i = rng.randint(len(ys))
            y, x = ys[i], xs[i]
            a[y, x, :3] = STONE[1]
            if x + 1 < 64 and part[y, x + 1] == k:
                a[y, x + 1, :3] = STONE[5]
    bx, by = (int(round(v)) for v in f.turn([(50.0, 12.0)])[0])
    a[by, bx - 1:bx + 5, :3] = (26, 24, 26)                                          # the brow's crack, at the front of the head
    a[by + 1:by + 4, bx:bx + 4, :3] = STONE[1]                                       # the hollow under it
    a[by + 1:by + 3, bx + 1:bx + 3] = (255, 190, 60, 255)                            # ONE ember eye
    a[by + 1, bx + 1] = (255, 246, 200, 255)
    return a


FIGS = {"watchman": ("The Unrelieved Watchman", watchman_east), "walking_cairn": ("The Walking Cairn", cairn_east)}


def main():
    for name, (title, fn) in FIGS.items():
        out = R.OUT / name / "side"
        out.mkdir(parents=True, exist_ok=True)
        e = fn()
        Image.fromarray(e).save(out / "E_0.png")
        south = np.array(Image.open(R.OUT / name / "frames" / "S_0.png").convert("RGBA"))
        old = np.array(Image.open(R.OUT / name / "frames" / "E_0.png").convert("RGBA"))
        im = Image.new("RGBA", (12 + 3 * 400, 500), (128, 128, 128, 255))
        d = ImageDraw.Draw(im)
        d.text((12, 6), f"{title}: facing east as a true side view. Game size first, then enlarged.", fill=(255, 255, 255))
        for i, (label, fr) in enumerate((("NEW: facing east, from the side", e), ("facing south (as you saw it)", south),
                                         ("the east you sent back", old))):
            c = Image.fromarray(fr)
            im.alpha_composite(c, (12 + i * 400, 24))
            d.text((84 + i * 400, 50), label, fill=(255, 255, 255))
            im.alpha_composite(c.resize((384, 384), Image.NEAREST), (12 + i * 400, 100))
        im.convert("RGB").save(out / "side.png")
        print(out / "side.png")


if __name__ == "__main__":
    main()
