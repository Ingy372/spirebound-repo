#!/usr/bin/env python3
"""How alive a mount's walk is, facing east: where the nose (the frontmost point above the legs) and the tail
(the rearmost point above the legs; a first try that read the lowest point of the rear read a hind paw instead) stand in each walk frame, measured against the middle of the back, so the body's own rise and
fall is taken out. Jay, 2026-12-27: "upon seeing the tibian horses animation, this needs to have more life to it.
the tail can move, head can sway".

  python art/shop/lifecheck.py tibia:392 tibia:390 ours:<folder with E_0..E_8.png>
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "art" / "workbench"))


def frames(spec):
    kind, _, name = spec.partition(":")
    if kind == "tibia":
        import construct as C
        return C.tibia_look(int(name)).frames["E"]
    return [np.array(Image.open(Path(name) / f"E_{k}.png").convert("RGBA")) for k in range(9)]


def points(a):
    solid = a[..., 3] > 0
    ys, xs = np.nonzero(solid)
    top, bot, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    upper = solid.copy()
    upper[top + int((bot - top) * 0.62):] = False                 # above the legs
    uy, ux = np.nonzero(upper)
    front = ux >= x1 - 2                                           # the nose: the front three columns of the head
    nose = (int(ux.max()), float(uy[front].mean()))
    tail = (float(ux.min()), float(uy[ux <= ux.min() + 1].mean()))    # the tail: the rearmost point above the legs (its two rear columns)
    mid = (x0 + x1) // 2
    back = float(min(y for y, x in zip(uy, ux) if abs(x - mid) <= 2))   # the top of the back at the middle
    return nose, tail, back


def measure(spec):
    fr = frames(spec)[1:]
    rows = [points(a) for a in fr]
    nose_y = [round(n[1] - b, 1) for n, t, b in rows]
    nose_x = [n[0] for n, t, b in rows]
    over = [round(63 - n[1], 1) for n, t, b in rows]
    rest = [f"  nose over the ground (the bottom of the square): up and down {round(max(over) - min(over), 1)} px {over}"]
    tail_y = [round(t[1] - b, 1) for n, t, b in rows]
    tail_x = [round(t[0], 1) for n, t, b in rows]
    back = [b for n, t, b in rows]
    rng = lambda v: round(max(v) - min(v), 1)                       # noqa: E731
    print(f"{spec} ({len(fr)} walk frames)")
    print(f"  back rises and falls {rng(back)} px: {back}")
    print(f"  nose against the back: up and down {rng(nose_y)} px {nose_y}; forward and back {rng(nose_x)} px {nose_x}")
    print(f"  tail (the rearmost point above the legs) against the back: up and down {rng(tail_y)} px {tail_y}; forward and back {rng(tail_x)} px {tail_x}")
    print(*rest, sep="\n")
    return rng(nose_y), rng(nose_x), rng(tail_y), rng(tail_x)


if __name__ == "__main__":
    for s in sys.argv[1:]:
        measure(s)
