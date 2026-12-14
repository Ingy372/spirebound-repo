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
# Which outfit: `python art/studio/vanguard_ride/ride.py [name] [--export]`. The Vanguard's own numbers are below; another
# outfit's differences go in OUTFITS (the same pose carried to each outfit: the lead, 2026-12-13).
NAME = "vanguard"

# Where the figure goes, per direction: how far the riding render is moved on the rider's own canvas so the seat lands
# on the saddle cloth of the Fell Pony (the client draws the rider's canvas 8 px up-left of the mount's).
SEAT = {"E": (-5, 2), "W": (10, 0)}
# ---- the hand work on the riding render (the lead, 2026-12-11: "the near leg must read as a leg ... a thigh along the
# saddle, a clear knee, a short lower leg ending in a boot in a darker tone"; "too much white steel"; "the cape must
# end at the rump"). All in the riding render's own canvas coordinates, before SEAT moves it.
# Pixels taken out, as boxes (x0, y0, x1, y1), inclusive: the rendered legs (lumps of plate) and the far leg.
ERASE = {"E": [(41, 36, 63, 63), (35, 43, 63, 63)], "W": [(0, 46, 63, 63)]}
# The cape facing west ends at the rump: nothing right of this line (x allowed up to CAPE[0] + (y - CAPE[1]) * CAPE[2],
# and never past CAPE[3]).
CAPE = {"W": (34, 26, 0.8, 40)}
# Plate toned down, as (box, steps down the steel ramp): the folded parts take mid and dark tones, the highlights stay
# on the near shoulder and the hair.
STEEL = [(24, 28, 42), (46, 51, 68), (70, 80, 100), (111, 122, 145), (140, 151, 173), (172, 181, 199), (206, 212, 222),
         (236, 242, 250)]
TONE = {"E": [((36, 23, 47, 36), 3), ((25, 35, 33, 42), 1)], "W": [((24, 34, 31, 41), 1), ((26, 18, 32, 24), 2)]}
# The near leg, drawn by hand: {row: (first column, letters)}; letters from PAL, "." leaves alone, "_" clears.
PAINT = {
    "E": {37: (41, "KKKKKKK"),
          38: (40, "KccbbbbKK"),
          39: (40, "KcbbbbaSSK"),
          40: (40, "KbbaaaaSsK"),
          41: (40, "KKaaaansnK"),
          42: (41, "KKKKKnsnK"),
          43: (45, "KnsnK"),
          44: (45, "KnnmK"),
          45: (45, "KmnmKK"),
          46: (44, "KmnnmmmK"),
          47: (44, "KmmmmmlK"),
          48: (44, "KKKKKKKK")},
    "W": {46: (22, "KSSabbbbcK"),
          47: (22, "KsSaaaabbK"),
          48: (22, "KnsnaaaKK"),
          49: (22, "KmnnKKKK"),
          50: (20, "KKKmnmK"),
          51: (19, "KmmmnnmK"),
          52: (19, "KlmmmmmK"),
          53: (19, "KKKKKKKK")},
}
# (the shin and boot one step lighter since the first ride in the game: they were hard to find on the brown coat)
PAL = {"K": (30, 20, 17), "d": (16, 18, 28), "l": (46, 51, 68), "m": (70, 80, 100), "n": (111, 122, 145), "s": (172, 181, 199),
       "S": (172, 181, 199), "z": (10, 16, 54), "a": (14, 22, 70), "b": (20, 35, 99), "c": (25, 47, 127)}
# How the rider follows the mount's back through the walk (pixels, per walk frame 1..8), read from the mount's frames.
BOB = {}


def load(p):
    return np.array(Image.open(p).convert("RGBA"))


def pushed(a):
    """A standing-canvas picture moved onto the riding render's canvas."""
    out = np.zeros_like(a)
    out[:64 - PUSH, :64 - PUSH] = a[PUSH:, PUSH:]
    return out


def _steel(px):
    r, g, b_ = (int(v) for v in px[:3])
    return max(r, g, b_) - min(r, g, b_) < 40 and b_ >= r and 0.299 * r + 0.587 * g + 0.114 * b_ > 60


def seated(d):
    r = load(OUT / f"{NAME}_ride" / "frames" / f"{d}_0.png")
    base = pushed(load(OUT / NAME / "bench_base" / f"{d}_0.png"))
    appr = pushed(load(OUT / NAME / "frames" / f"{d}_0.png"))
    same = (r == base).all(-1)
    touched = (appr != base).any(-1)
    c = r.copy()
    put = touched & (same | ((r[..., 3] > 0) & (appr[..., 3] > 0)))   # the approved hand work (all of it is on the head)
    c[put] = appr[put]
    for (x0, y0, x1, y1), steps in TONE.get(d, []):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if c[y, x, 3] and _steel(c[y, x]):
                    i = min(range(len(STEEL)), key=lambda j: sum((int(a_) - int(b_)) ** 2 for a_, b_ in zip(STEEL[j], c[y, x][:3])))
                    c[y, x, :3] = STEEL[max(i - steps, 1)]
    gone = np.zeros((64, 64), bool)
    for x0, y0, x1, y1 in ERASE[d]:
        gone[y0:y1 + 1, x0:x1 + 1] = True
    if d in CAPE:
        cx, cy, k, cap = CAPE[d]
        for y in range(64):
            lim = int(min(cap, cx + (y - cy) * k)) if y >= cy else cx
            gone[y, lim + 1:] |= c[y, lim + 1:, 3] > 0
    gone &= c[..., 3] > 0
    c[gone] = 0
    for y, x in zip(*np.nonzero(c[..., 3] > 0)):           # the cut edge gets the outline back
        if any(0 <= yy < 64 and 0 <= xx < 64 and gone[yy, xx] for yy, xx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1))):
            c[y, x] = (*PAL["K"], 255)
    for y, (x0, row) in PAINT[d].items():
        x0 += PAINT_DX.get(d, 0)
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


# ---- the other class outfits (roadmap HL17): the same seat on each.
# A Ranger's near leg is the Vanguard's hand-drawn shape in trouser cloth and boot leather, moved in to the slimmer hip.
# A robed outfit keeps its robe: seated, it drapes over the mount's side with the near boot showing under it, so only
# the far boot (which the mount hides) is painted out and the hem is cut at the mount's belly line.
PAINT_DX = {}                  # a slimmer outfit's hand-drawn leg moved in to its hip, columns per direction
ROBE_PAINT = {"E": {34: (46, "___"), 35: (46, "_____"), 36: (45, "K______"), 37: (45, "KKKKKKK"), 38: (46, "rrrrrrr"),
                    39: (46, "rrrrrr")}, "W": {}}
ROBE_ERASE = {"E": [(0, 51, 63, 63)], "W": [(0, 53, 63, 63)]}
_K = {"K": (30, 20, 17)}
_RANGER = {"TONE": {}, "CAPE": {}, "PAINT_DX": {"E": -3},
           "PAL": {**_K, "c": (120, 98, 68), "b": (101, 81, 56), "a": (81, 64, 43), "S": (181, 130, 82), "s": (181, 130, 82),
                   "n": (150, 101, 60), "m": (130, 85, 51), "l": (81, 50, 28)}}
_ARCANIST = {"TONE": {}, "CAPE": {}, "PAINT": ROBE_PAINT, "ERASE": ROBE_ERASE, "PAL": {**_K, "r": (82, 13, 19)}}
_MYSTIC = {"TONE": {}, "CAPE": {}, "PAINT": ROBE_PAINT, "ERASE": ROBE_ERASE, "PAL": {**_K, "r": (175, 166, 145)}}
OUTFITS = {"vanguard_f": {}, "ranger": _RANGER, "ranger_f": _RANGER, "arcanist": _ARCANIST, "arcanist_m": _ARCANIST,
           "mystic": _MYSTIC, "mystic_m": _MYSTIC}


def main(argv):
    global NAME, HERE
    names = [a for a in argv if not a.startswith("--")]
    if names and names[0] != "vanguard":
        NAME = names[0]
        globals().update(OUTFITS.get(NAME, {}))
        HERE = HERE.parent / f"{NAME}_ride"
        HERE.mkdir(exist_ok=True)
    (HERE / "frames").mkdir(exist_ok=True)
    allf = {d: frames(d) for d in DIRS}
    for d in DIRS:
        for k, f in enumerate(allf[d]):
            Image.fromarray(f).save(HERE / "frames" / f"{d}_{k}.png")
    print("wrote 36 riding frames")
    if "--export" in argv:
        dst = OUT / NAME / "ride"
        dst.mkdir(parents=True, exist_ok=True)
        for d in DIRS:
            for k, f in enumerate(allf[d]):
                Image.fromarray(f).save(dst / f"{d}_{k}.png")
        print(f"exported to {dst}")
        for a in (1, 2):                                   # the addons ride along: what they add above the legs
            src = OUT / f"{NAME}_a{a}" / "overlay"
            if not src.is_dir():
                continue
            dst = OUT / f"{NAME}_a{a}" / "ride"
            dst.mkdir(parents=True, exist_ok=True)
            for d in "EW":
                r = load(OUT / f"{NAME}_ride" / "frames" / f"{d}_0.png")
                base = pushed(load(OUT / NAME / "bench_base" / f"{d}_0.png"))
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
