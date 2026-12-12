"""The Vanguard's riding pose (the frames the client draws while the outfit is mounted): python art/studio/vanguard_ride/ride.py

Built on top of the approved outfit, never beside it (art/OUTFIT_RULES.md "Riding"):
  1. art/models/vanguard_ride.py poses the approved model with its legs astride and nothing else changed
     (sh art/pipeline/render.sh vanguard_ride);
  2. every pixel the pose did not move is taken from the approved standing frame, hand touch-ups included;
  3. the far leg, which the mount's body hides, is taken out and the join is finished by hand (ERASE, PAINT);
  4. the figure is moved so its seat is on the mount's saddle (SEAT), and rides the mount's back up and down per frame;
  5. south and north are the east and west riding frames turned about the diagonal, exactly as Tibia's own riding
     outfit is built (checked on outfit 128: pixel for pixel in all nine frames) and as the mount is: the rider then
     sits on the same spot of the animal in all four directions.
Writes frames/<dir>_<0..8>.png here and, with --export, art/output/vanguard/ride/.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / "art" / "output"
DIRS = "NESW"
PUSH = 8                       # the riding render sits 8 px up-left of the standing figure on its canvas
MOUNT = "fell_pony_c"

# Where the figure goes, per direction: how far the riding render is moved on the rider's own canvas so the seat lands
# on the saddle cloth of the Fell Pony (the client draws the rider's canvas 8 px up-left of the mount's).
SEAT = {"E": (-5, 2), "W": (10, 0)}
# Pixels taken out (the far leg and what hung from it), as boxes (x0, y0, x1, y1) on the riding render, inclusive.
ERASE = {"E": [], "W": []}
# Hand pixels put in afterwards on the riding render: {row: (first column, letters)}; letters from PAL, "." leaves alone,
# "_" clears.
PAINT = {"E": {}, "W": {}}
PAL = {"K": (24, 16, 16), "k": (40, 32, 36)}
# How the rider follows the mount's back through the walk (pixels, per walk frame 1..8), read from the mount's frames.
BOB = {}


def load(p):
    return np.array(Image.open(p).convert("RGBA"))


def pushed(a):
    """A standing-canvas picture moved onto the riding render's canvas."""
    out = np.zeros_like(a)
    out[:64 - PUSH, :64 - PUSH] = a[PUSH:, PUSH:]
    return out


def seated(d):
    r = load(OUT / "vanguard_ride" / "frames" / f"{d}_0.png")
    base = pushed(load(OUT / "vanguard" / "bench_base" / f"{d}_0.png"))
    appr = pushed(load(OUT / "vanguard" / "frames" / f"{d}_0.png"))
    same = (r == base).all(-1)
    touched = (appr != base).any(-1)
    c = r.copy()
    c[same & touched] = appr[same & touched]        # the approved hand work, wherever the pose left the figure alone
    for x0, y0, x1, y1 in ERASE[d]:
        c[y0:y1 + 1, x0:x1 + 1] = 0
    for y, (x0, row) in PAINT[d].items():
        for i, ch in enumerate(row):
            if ch == "_":
                c[y, x0 + i] = 0
            elif ch != ".":
                c[y, x0 + i] = (*PAL[ch], 255)
    return c


def moved(a, dx, dy):
    out = np.zeros_like(a)
    h, w = a.shape[:2]
    xs0, xs1 = max(0, -dx), min(w, w - dx)
    ys0, ys1 = max(0, -dy), min(h, h - dy)
    out[ys0 + dy:ys1 + dy, xs0 + dx:xs1 + dx] = a[ys0:ys1, xs0:xs1]
    lost = int((a[..., 3] > 0).sum() - (out[..., 3] > 0).sum())
    return out, lost


def back_bob(d):
    """How many pixels the mount's back sits above or below its standing place in each walk frame (along the screen's
    up for east and west; south and north are those turned about the diagonal, so the same amount goes sideways)."""
    src = "E" if d in "ES" else "W"
    tops = []
    for k in range(9):
        al = load(OUT / f"{MOUNT}_bare" / "frames" / f"{src}_{k}.png")[..., 3] > 0
        cols = al[:, 20:34] if src == "E" else al[:, 34:48]          # over the saddle
        tops.append(int(np.argmax(cols.any(1))))
    return [t - tops[0] for t in tops]


def frames(d):
    if d in "SN":                                          # the diagonal rule: south from east, north from west
        return [np.ascontiguousarray(f.transpose(1, 0, 2)) for f in frames("E" if d == "S" else "W")]
    c = seated(d)
    out = []
    bob = back_bob(d)
    for k in range(9):
        dx, dy = SEAT[d]
        dy += bob[k]
        f, lost = moved(c, dx, dy)
        if lost:
            print(f"  {d}_{k}: {lost} px fall off the canvas")
        out.append(f)
    return out


def main(argv):
    (HERE / "frames").mkdir(exist_ok=True)
    allf = {d: frames(d) for d in DIRS}
    for d in DIRS:
        for k, f in enumerate(allf[d]):
            Image.fromarray(f).save(HERE / "frames" / f"{d}_{k}.png")
    print("wrote 36 riding frames")
    if "--export" in argv:
        dst = OUT / "vanguard" / "ride"
        dst.mkdir(parents=True, exist_ok=True)
        for d in DIRS:
            for k, f in enumerate(allf[d]):
                Image.fromarray(f).save(dst / f"{d}_{k}.png")
        print(f"exported to {dst}")
        for a in (1, 2):                                   # the addons ride along: what they add above the legs
            src = OUT / f"vanguard_a{a}" / "overlay"
            if not src.is_dir():
                continue
            dst = OUT / f"vanguard_a{a}" / "ride"
            dst.mkdir(parents=True, exist_ok=True)
            for d in "EW":
                r = load(OUT / "vanguard_ride" / "frames" / f"{d}_0.png")
                base = pushed(load(OUT / "vanguard" / "bench_base" / f"{d}_0.png"))
                ov = pushed(load(src / f"{d}_0.png"))
                ov[(r != base).any(-1)] = 0                # where the pose moved the figure the standing addon no longer fits
                bob = back_bob(d)
                for k in range(9):
                    dx, dy = SEAT[d]
                    f, _ = moved(ov, dx, dy + bob[k])
                    f[allf[d][k][..., 3] == 0] = 0         # and never outside the seated figure
                    Image.fromarray(f).save(dst / f"{d}_{k}.png")
                    Image.fromarray(np.ascontiguousarray(f.transpose(1, 0, 2))).save(dst / f"{'S' if d == 'E' else 'N'}_{k}.png")
            print(f"exported addon {a} to {dst}")


if __name__ == "__main__":
    main(sys.argv[1:])
