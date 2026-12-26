#!/usr/bin/env python3
"""PL4, the Deep Sentinel, the four standing views again (Jay, 2026-12-26: "looks cool but the thing in its hand needs
to look like hes grasping it. also its not in the south drawing at all."). Everything else is kept.

The pillar is now pale cut marble, not his own grey stone, so it shows in every view (facing south it was lost
against his leg); it runs through the fist with stone showing above and below it, and three stone fingers wrap
round it. The same hand holds it in all four views. Standing views only; the walk follows Jay's yes.
The base (Tibia look 67) is read from the local client files when this runs; nothing made from it is committed.

  python art/sketches/pl4_deep_grasp.py      # -> .local/review/pl4/deep_grasp/
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "workbench"))
from pl4_cousins_finish import font  # noqa: E402
from pl4_drowned_east import tone, cell  # noqa: E402
from pl4_purse_axe import stamp, grid  # noqa: E402
import pl4_deep_walk as D  # noqa: E402

OUT = ROOT / ".local" / "review" / "pl4" / "deep_grasp"
MARBLE = [(74, 64, 58), (124, 110, 98), (172, 158, 142), (208, 198, 182), (236, 230, 216), (252, 249, 240)]
# per view: the fist's centre, the pillar's direction from the fist to its broken end, how far it runs past the fist
# each way (butt side, broken side)
HOLD = {
    "E": dict(fist=(47.4, 17.3), dir=(0.607, -0.794), run=(8, 15)),
    "W": dict(fist=(43.4, 20.3), dir=(0.607, -0.794), run=(8, 15)),
    "N": dict(fist=(16.4, 39.9), dir=(0.141, 0.990), run=(8, 15)),
    "S": dict(fist=(54.5, 39.3), dir=(0.400, 0.917), run=(8, 15)),
}
OLD = {v: D.VIEWS[v]["pillar"] for v in D.VIEWS}


def sentinel(view):
    D.VIEWS[view]["pillar"] = [(0, 0), (0.1, 0), (0.1, 0.1), (0, 0.1)]     # the old grey pillar is not drawn
    try:
        a = D.sentinel(view, 0)
    finally:
        D.VIEWS[view]["pillar"] = OLD[view]
    H = HOLD[view]
    X, Y = grid()
    (fx, fy), (dx, dy), (r0, r1) = H["fist"], H["dir"], H["run"]
    s = (X - fx) * dx + (Y - fy) * dy
    q = -(X - fx) * dy + (Y - fy) * dx
    drum = (abs(q) <= 3.7) & (s >= -r0) & (s <= r1) & ~((s > r1 - 2.2) & (np.floor(q + 10) % 3 == 0))   # a broken end

    def marble(x, y):
        ss = (x + .5 - fx) * dx + (y + .5 - fy) * dy
        qq = -(x + .5 - fx) * dy + (y + .5 - fy) * dx
        if abs(ss + r0 - 1.2) < 1.2:
            return MARBLE[5 if qq < 1 else 3]                               # the ring at its foot
        if int(np.floor(qq + 10)) % 2 == 0:
            return tone(MARBLE, 0.45 - qq * 0.07, 1, 3)                     # the flutes
        return tone(MARBLE, 0.8 - qq * 0.09, 2, 5)
    stamp(a, drum, marble)
    hand = (abs(q) <= 4.8) & (abs(s) <= 3.3)

    def finger(x, y):
        ss = (x + .5 - fx) * dx + (y + .5 - fy) * dy
        qq = -(x + .5 - fx) * dy + (y + .5 - fy) * dx
        if abs(abs(ss) - 1.15) < 0.5:
            return D.SLATE[0]                                               # the gaps between three fingers
        return tone(D.SLATE, 0.75 - qq * 0.08, 3, 6)
    stamp(a, hand, finger)
    return a


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "frames").mkdir(exist_ok=True)
    fr = {v: sentinel(v) for v in "ESWN"}
    for v, f in fr.items():
        Image.fromarray(f).save(OUT / "frames" / f"{v}_0.png")
    names = {"E": "facing east", "S": "facing south", "W": "facing west", "N": "facing north"}
    im = Image.new("RGBA", (4 * 266 + 30, 440), (50, 50, 54, 255))
    d = ImageDraw.Draw(im)
    d.text((16, 8), "The Deep Sentinel: the pillar grasped in his fist, in all four views", fill="white", font=font(19))
    d.text((16, 40), "GAME SIZE", fill="white", font=font(12))
    for j, v in enumerate("ESWN"):
        im.alpha_composite(cell(fr[v], 1), (16 + j * 70, 58))
        d.text((16 + j * 266, 134), names[v], fill="white", font=font(12))
        im.alpha_composite(cell(fr[v], 4), (16 + j * 266, 152))
    im.convert("RGB").save(OUT / "views.png")
    print(OUT / "views.png")


if __name__ == "__main__":
    main()
