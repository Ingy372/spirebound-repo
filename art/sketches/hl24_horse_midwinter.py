#!/usr/bin/env python3
"""Midwinter horse skin: the santa hat moves (Jay, 2026-12-28: "looking great, make sure the santa hat moves around
and i approve").

Only the hat changes: the lights, the wire and the horse are the approved ones (hl21_horse_skins.midwinter with its
own hat left off). The fur band stays on the brow, so the hat rides wherever the head goes; the cone sways over it,
each row a little further than the one below, and the bobble on the tip follows a beat behind and drops as it
swings back. Built on Jay's approved dun horse, so its pictures stay on this PC.

  python art/sketches/hl24_horse_midwinter.py     # -> .local/review/hl21/midwinter/
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hl21_horse_skins as H  # noqa: E402

SWAY = (0, 1, 2, 2, 1, 0, -1, -1)                    # the cone's swing, in pixels at the tip
ROWS = {19: (45, 51), 18: (44, 50), 17: (43, 48), 16: (42, 46), 15: (41, 44), 14: (40, 42)}


def hat(a, f):
    s, late = SWAY[f % 8], SWAY[(f - 1) % 8]
    for y, (x0, x1) in ROWS.items():                 # the cone: the band's row stays, the tip's row swings furthest
        dx = round(s * (19 - y) / 5.0)
        for x in range(x0, x1 + 1):
            t = 3 if x == x1 and y <= 17 else 2 if (x - x0) >= (x1 - x0) / 2 else 1
            H.put(a, x + dx, y, H.HAT[t if y < 19 else max(0, t - 1)])
    for x in range(45, 53):                          # the fur band, on the brow behind the ear: it never leaves the head
        y = 20 + (1 if x >= 49 else 0)
        H.put(a, x, y, H.FUR[2 if x % 2 else 1])
        H.put(a, x, y + 1, H.FUR[0] if a[y + 1, x, 3] else H.FUR[1])
    bx, by = late, (1 if late < 0 else 0)            # the bobble, a beat behind, dropping as it swings back
    tip = round(s * 5 / 5.0)
    for x in range(min(40 + tip, 40 + bx), max(40 + tip, 40 + bx) + 1):      # the tip always reaches its bobble
        H.put(a, x, 14 + by, H.HAT[2])
    for x, y, c in ((38, 14, H.FUR[1]), (39, 13, H.FUR[2]), (39, 14, H.FUR[2]), (38, 15, H.FUR[0]), (39, 15, H.FUR[1]), (40, 13, H.FUR[1])):
        H.put(a, x + bx, y + by, c)


def main():
    base = np.array(Image.open(H.BASE).convert("RGBA"))
    frames = []
    for f in range(8):
        H.santa_hat = lambda a, f=f: hat(a, f)
        frames.append(H.midwinter(base, f))
    skin = np.zeros((64, 64), bool)
    for fr in frames:
        skin |= (fr != base).any(-1)
    out = H.save("midwinter", base, frames, 260, "Left: the approved horse. Right: Midwinter, the hat swaying. Game size, then 3x.", skin)
    old = [np.array(Image.open(out / "approved" / f"E_0_{i}.png").convert("RGBA")) for i in range(8)]
    box = (36, 11, 54, 23)
    worst = 0
    for a, b in zip(old, frames):
        d = (a != b).any(-1)
        d[box[1]:box[3], box[0]:box[2]] = False
        worst = max(worst, int(d.sum()))
    print(f"pixels changed outside the hat's box x {box[0]} to {box[2]}, y {box[1]} to {box[3]}, against the approved loop, worst of 8 frames: {worst}")
    print("the hat's own pixels that change from frame to frame:", [int((frames[i][11:23, 36:54] != frames[(i + 1) % 8][11:23, 36:54]).any(-1).sum()) for i in range(8)])


if __name__ == "__main__":
    main()
