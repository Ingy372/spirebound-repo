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
    "W": dict(fist=(24.5, 39.0), dir=(-0.42, 0.908), run=(6, 15)),
    "N": dict(fist=(13.0, 41.0), dir=(-0.10, 0.995), run=(8, 15)),
    "S": dict(fist=(54.5, 39.3), dir=(0.400, 0.917), run=(8, 15)),
}
# West and north again (Jay, 2026-12-26: "on the west view and north view the arm looks broken. south view is the
# best."): the arm is drawn whole, as it hangs in the south view: shoulder, upper arm, elbow, forearm, fist, each
# (point, half-width). Facing west the old raised arm, which bent back down to the fist, is cut away (CUT).
ARM = {
    # shoulder, elbow, wrist as ONE limb (Jay, 2026-12-26, second time: "arm is still broken looking west and
    # north"): west the forearm came out of the hip with no upper arm; north it hung as a stump below a shoulder
    # that did not reach it. Now the arm starts in the shoulder mass under the spikes, bends once at the elbow and
    # ends in the fist, in the south view's proportions (a long arm, about a third of it above the elbow), in the
    # body's own dark stone with a dark line round it so it reads as a limb lying over the body.
    "W": [((27.0, 13.5), 5.6), ((31.5, 26.0), 4.4), ((26.0, 36.5), 3.7)],
    "N": [((13.5, 12.5), 5.6), ((8.0, 26.0), 4.4), ((12.5, 39.5), 3.7)],
}
CUT = {"W": [(31, 0), (50, 0), (50, 30), (45, 28), (39, 22), (34, 15.5), (31, 12)]}
OLD = {v: D.VIEWS[v]["pillar"] for v in D.VIEWS}


def sentinel(view):
    D.VIEWS[view]["pillar"] = [(0, 0), (0.1, 0), (0.1, 0.1), (0, 0.1)]     # the old grey pillar is not drawn
    try:
        a = D.sentinel(view, 0)
    finally:
        D.VIEWS[view]["pillar"] = OLD[view]
    H = HOLD[view]
    X, Y = grid()
    if view in CUT:
        m = Image.new("L", (64, 64), 0)
        ImageDraw.Draw(m).polygon(CUT[view], fill=1)
        gone = (np.array(m) > 0) & (a[..., 3] > 0)
        a[gone] = 0
        pd = np.pad(gone, 1)
        scar = (pd[:-2, 1:-1] | pd[2:, 1:-1] | pd[1:-1, :-2] | pd[1:-1, 2:]) & (a[..., 3] > 0)
        a[scar] = (*D.SLATE[0], 255)
    if view in ARM:
        pts = ARM[view]
        dist = np.full((64, 64), 9.0)          # how far inside the arm (0 at its middle line, 1 at its edge)
        for ((x0, y0), r0_), ((x1, y1), r1_) in zip(pts, pts[1:]):
            L = max(1e-6, (x1 - x0) ** 2 + (y1 - y0) ** 2)
            t = np.clip(((X - x0) * (x1 - x0) + (Y - y0) * (y1 - y0)) / L, 0, 1)
            rr = r0_ + (r1_ - r0_) * t
            dist = np.minimum(dist, np.hypot(X - (x0 + (x1 - x0) * t), Y - (y0 + (y1 - y0) * t)) / rr)
        (ex, ey), er = pts[1]

        def stone(x, y):
            lit = 0.34 - (x - ex) * 0.045 - (y - ey) * 0.006        # lit from the upper left
            lit += (0.2, -0.05, -0.16, 0.07)[((x * 3 + y * 2) // 5 + (y // 3)) % 4]   # the rock's slanting planes
            if np.hypot(x + .5 - pts[0][0][0], y + .5 - pts[0][0][1]) < 2.6:
                lit += 0.2                                          # the shoulder's cap
            if abs(np.hypot(x + .5 - ex, y + .5 - ey) - er * 0.9) < 0.6 and y + .5 > ey - 1:
                return D.SLATE[0]                                   # the crease under the elbow
            return tone(D.SLATE, lit, 1, 5)
        ring = (dist > 1.0) & (dist <= 1.0 + 1.0 / 4.2) & (a[..., 3] > 0)
        a[ring, :3] = D.SLATE[0]                                    # a dark line round the limb where it lies on the body
        stamp(a, dist <= 1.0, stone)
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
