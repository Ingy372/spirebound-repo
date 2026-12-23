#!/usr/bin/env python3
"""Carry the Fell Pony's reworked throat (Jay approved it on the east standing frame, 2026-12-23) to every frame.

  python art/sketches/pony_throat_all.py            # report only, sheet -> .local/review/pony_head/pony_throat_all.png
  python art/sketches/pony_throat_all.py --apply    # also writes art/output/fell_pony_c/frames/

East: the 33 pixels changed on the standing frame (pony_throat.NEW) are laid on each walk frame where the head stands
in that frame (the offset at which the most of the old pixels are found). South is east turned about the diagonal, so
it takes the same pixels turned. West is its own drawing with the same fault mirrored (a notch of background cut up
behind the jaw): WEST below closes it the same way; north is west turned. A pixel is only written over coat, outline
or background, never over tack or mane, and every frame's count of old pixels found is printed.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import pony_throat as T  # noqa: E402

FR = T.ROOT / "art" / "output" / "fell_pony_c" / "frames"
COAT = {(0x10, 0x0a, 0x08), (0x21, 0x16, 0x11), (0x30, 0x21, 0x18), (0x44, 0x2e, 0x20), (0x5f, 0x42, 0x2c)}
# the west standing frame, rows from the column given: the notch behind the jaw is closed, the jaw's underline runs
# into the neck's front with one step (the east rework seen from the other side)
WEST = {36: (17, "11"), 37: (16, "1111"), 38: (16, "1112"), 39: (16, "oo112"), 40: (18, "o12")}       # the turn into the neck is a slant, not a shelf (the seams check)


def load(v, i):
    return np.array(Image.open(FR / f"{v}_{i}.png").convert("RGBA"))


def changes(view):
    """[(x, y, old rgba, new rgba)] on the standing frame of east or west."""
    old = load(view, 0)
    if view == "E":
        new = T.reworked()
    else:
        new = old.copy()
        for y, (x0, row) in WEST.items():
            for k, ch in enumerate(row):
                new[y, x0 + k] = (*T.C[ch], 255)
    return [(int(x), int(y), tuple(old[y, x]), tuple(new[y, x])) for y, x in np.argwhere((old != new).any(-1))]


SWELL_ROWS = 0                     # set per view in main: the first row of the east rework's swell (35), 0 for none


def carry(a, ch):
    """Lay the changes on frame a (in the standing frame's layout) at the offset where the head stands."""
    best = (-1, 0, 0)
    for dy in range(-5, 6):
        for dx in range(-5, 6):
            ok = sum(1 for x, y, o, _ in ch if tuple(a[y + dy, x + dx]) == o)
            if ok > best[0]:
                best = (ok, dx, dy)
    ok, dx, dy = best
    out, skipped = a.copy(), 0
    # the pixel of swell toward the chest (the lowest rows of the east rework) belongs only where the neck's front
    # below it already stands a pixel forward, as on the standing frame; in other walk frames it would be a bump
    low = max(y for _x, y, _o, _n in ch)
    edge = max(x for x, y, _o, _n in ch if y == low)
    swell = a[low + 1 + dy, edge + dx, 3] > 0 and tuple(int(c) for c in a[low + 1 + dy, edge + dx, :3]) == T.C["o"]
    for x, y, _o, n in ch:
        if SWELL_ROWS and y >= SWELL_ROWS and not swell:
            continue
        cur = a[y + dy, x + dx]
        if cur[3] == 0 or tuple(int(c) for c in cur[:3]) in COAT:
            out[y + dy, x + dx] = n
        else:
            skipped += 1
    # walk frames differ from the standing frame by a pixel here and there, so tidy the place just written: a hole of
    # background shut in on three sides is filled with shade, an outline pixel left inside the coat becomes shade, and
    # a pixel left standing out alone is taken off
    xs = [x + dx for x, _y, _o, _n in ch]
    ys = [y + dy for _x, y, _o, _n in ch]
    O, S = (*T.C["o"], 255), (*T.C["1"], 255)
    for _ in range(2):
        for y in range(min(ys) - 1, max(ys) + 2):
            for x in range(min(xs) - 7, max(xs) + 8):       # wide enough to shut a hole the walk frames had in the jaw
                n4 = [out[y - 1, x], out[y + 1, x], out[y, x - 1], out[y, x + 1]]
                solid = sum(1 for q in n4 if q[3])
                if out[y, x, 3] == 0 and solid >= 3:
                    out[y, x] = S
                elif tuple(out[y, x]) == O and (out[y - 1:y + 2, x - 1:x + 2, 3] > 0).all():
                    out[y, x] = S
                elif out[y, x, 3] and solid <= 1 and tuple(out[y, x]) == O:
                    out[y, x] = (0, 0, 0, 0)
    return out, ok, dx, dy, skipped


def main():
    apply = "--apply" in sys.argv
    res = {}
    for view, turned in (("E", "S"), ("W", "N")):
        ch = changes(view)
        globals()["SWELL_ROWS"] = 35 if view == "E" else 0
        for i in range(9):
            for v in (view, turned):
                a = load(v, i)
                b = a.transpose(1, 0, 2) if v == turned else a
                out, ok, dx, dy, skipped = carry(b, ch)
                out = out.transpose(1, 0, 2) if v == turned else out
                res[(v, i)] = (a, np.ascontiguousarray(out))
                print(f"{v}_{i}: {ok} of {len(ch)} old pixels found at dx {dx:+d} dy {dy:+d}; {int((a != out).any(-1).sum())} changed, {skipped} left alone (tack or mane)")
    Z = 3
    sh = Image.new("RGBA", (9 * (64 * Z + 4) + 4, 8 * (64 * Z + 4) + 4), (150, 150, 150, 255))
    for j, v in enumerate("EESSWWNN"):
        for i in range(9):
            im = Image.fromarray(res[(v, i)][j % 2])
            sh.alpha_composite(im.resize((64 * Z, 64 * Z), Image.Resampling.NEAREST), (4 + i * (64 * Z + 4), 4 + j * (64 * Z + 4)))
    T.OUT.mkdir(parents=True, exist_ok=True)
    sh.convert("RGB").save(T.OUT / "pony_throat_all.png")
    print(T.OUT / "pony_throat_all.png", "(rows: each direction before, then after)")
    if apply:
        for (v, i), (_a, out) in res.items():
            Image.fromarray(out).save(FR / f"{v}_{i}.png")
        print("written to", FR)


if __name__ == "__main__":
    main()
