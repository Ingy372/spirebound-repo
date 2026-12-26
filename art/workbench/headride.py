#!/usr/bin/env python3
"""Makes the head of a mount built on a Tibia base ride its walk the way the base's own head does (2026-12-26, after
Jay on the Hornwater Steer and the Chime Hart: "the neck is moving in a different rhythm than the body and it makes
it looks broken"; "the nose is cut off on the walk for facing east").

The first walks moved our approved front (head, neck, collar, chest) partly with the base's saddle and partly with
the base's head, which swings on its own; on a body we drew to stand differently that reads as a head, or a whole
front, sliding about on the animal. So, for every east and west walk frame:
  1. measure how far the base's SHOULDERS have moved from the standing frame, and how far our front has;
  2. bend our frame by the difference: in full over the front box, fading to nothing over 8 px behind and below it
     and to nothing at the top of the legs, so no step opens;
  3. lay our approved standing front, pixel for pixel, at that place (this also gives back any part of the muzzle
     that an earlier frame edge had cut off): the front now rides the shoulders, frame by frame;
  4. south is each east frame turned about the diagonal and north each west frame, as these mounts are built;
  5. the whole set is moved by one shift so that no pixel touches a frame edge; the shift is printed, and the
     installer must move the creature back by it so it keeps its place under the rider.
The approved standing frames are not changed, only moved by the one shift.

  python art/workbench/headride.py <frames folder> <tibia look> <out folder> --head-e y0,y1,x0,x1 --head-w y0,y1,x0,x1 --legs <row>

Output holds Tibia pixels: under .local/ only.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import headsync as H  # noqa: E402

PAD = 8


def pad(f):
    o = np.zeros((64 + 2 * PAD, 64 + 2 * PAD, 4), np.uint8)
    o[PAD:PAD + 64, PAD:PAD + 64] = f
    return o


def weights(box, legs):
    """1 inside the head box, fading over 8 px outside it, and to nothing at the legs' top row"""
    y0, y1, x0, x1 = box
    Y, X = np.mgrid[0:64, 0:64]
    dx = np.maximum(np.maximum(x0 - X, X - (x1 - 1)), 0)
    dy = np.maximum(np.maximum(y0 - Y, Y - (y1 - 1)), 0)
    t = np.clip(1 - np.hypot(dx, dy) / 8.0, 0, 1)
    t *= np.clip((legs - Y) / 6.0, 0, 1)
    inside = (Y >= y0) & (Y < y1) & (X >= x0) & (X < x1)
    t[inside] = 1
    return t, inside


def ride(ours, base, box, legs, view="E"):
    """ours, base: lists of nine 64x64 frames of one side view -> nine padded frames, and what was done"""
    hb = [box[2], box[0], box[3] - 1, box[1] - 1]                     # x0, y0, x1, y1 for the matcher
    t, inside = weights(box, legs)
    tp = np.zeros((64 + 2 * PAD,) * 2)
    tp[PAD:PAD + 64, PAD:PAD + 64] = t
    out, log = [pad(ours[0])], []
    for k in range(1, len(ours)):
        want, have = H.match(base[0], base[k], H.regions(base[0], view)[1]), H.match(ours[0], ours[k], hb)
        cx, cy = want[0] - have[0], want[1] - have[1]
        src = pad(ours[k])
        o = np.zeros_like(src)
        n = src.shape[0]
        for y in range(n):
            for x in range(n):
                sy, sx = y - int(round(cy * tp[y, x])), x - int(round(cx * tp[y, x]))
                if 0 <= sy < n and 0 <= sx < n:
                    o[y, x] = src[sy, sx]
        for y, x in zip(*np.nonzero(inside & (ours[0][..., 3] > 0))):      # the approved head, pixel for pixel
            o[y + want[1] + PAD, x + want[0] + PAD] = ours[0][y, x]
        out.append(o)
        log.append((k, want, have, (cx, cy)))
    return out, log


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("frames")
    ap.add_argument("look", type=int)
    ap.add_argument("out")
    ap.add_argument("--head-e", required=True)
    ap.add_argument("--head-w", required=True)
    ap.add_argument("--legs", type=int, default=47)
    a = ap.parse_args(argv)
    out = Path(a.out)
    if ".local" not in out.resolve().parts:
        raise SystemExit("the output holds Tibia pixels: give a folder under .local/")
    ours, base = H.load("dir:" + a.frames), H.load(f"tibia:{a.look}")
    for s, e in (("S", "E"), ("N", "W")):
        same = all(np.array_equal(ours.frames[s][k], ours.frames[e][k].transpose(1, 0, 2)) for k in range(len(ours.frames[e])))
        print(f"today's {s} frames are the {e} frames turned about the diagonal: {same}")
    new = {}
    for d, box in (("E", a.head_e), ("W", a.head_w)):
        box = [int(v) for v in box.split(",")]
        new[d], log = ride(ours.frames[d], base.frames[d], box, a.legs, d)
        for k, want, have, c in log:
            print(f"  {d} frame {k}: base shoulders {want}, our front was {have}, bent by {c}")
    new["S"] = [f.transpose(1, 0, 2) for f in new["E"]]
    new["N"] = [f.transpose(1, 0, 2) for f in new["W"]]
    allm = np.zeros((64 + 2 * PAD,) * 2, bool)
    for fr in new.values():
        for f in fr:
            allm |= f[..., 3] > 0
    ys, xs = np.nonzero(allm)
    w, h = xs.max() - xs.min() + 1, ys.max() - ys.min() + 1
    if w > 62 or h > 62:
        print(f"the figure is {w}x{h} over all frames (so is its base): it cannot clear every edge of a 64x64 frame; not moved")
        ox = oy = PAD
    else:
        ox = min(PAD, xs.min() - 1) if xs.max() - PAD <= 62 else xs.max() - 62      # move only as far as needed
        oy = min(PAD, ys.min() - 1) if ys.max() - PAD <= 62 else ys.max() - 62
    (out / "frames").mkdir(parents=True, exist_ok=True)
    for d, fr in new.items():
        for k, f in enumerate(fr):
            Image.fromarray(np.ascontiguousarray(f[oy:oy + 64, ox:ox + 64])).save(out / "frames" / f"{d}_{k}.png")
    shift = (ox - PAD, oy - PAD)
    (out / "shift.txt").write_text(f"{shift[0]} {shift[1]}\n", encoding="utf-8")
    print(f"the whole set is moved {shift[0]} px left and {shift[1]} px up; the installer moves the creature back by "
          f"({shift[0]}, {shift[1]}) to keep its place (written to shift.txt)")
    lines, ok = H.check(H.load("dir:" + str(out / "frames")), base)
    (out / "headsync.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(q for q in lines if "FAIL" in q or "pass" in q or "RESULT" in q))
    return 0


if __name__ == "__main__":
    sys.exit(main())
