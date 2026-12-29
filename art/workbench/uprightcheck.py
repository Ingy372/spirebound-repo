#!/usr/bin/env python3
"""The upright check (Jay, 2026-12-28: "all of the silly skins are on a 45 slant for some reason. they arent drawn
with their feet to the ground"). For OBJECTS worn as skins only (chest, barrel, duck, ghost). Tibia's people and
creatures lean, and are checked with tibiacheck.py: used on people, this check was the lead's mistake (2026-12-29).

A figure stands upright with both soles flat on one ground line. For every picture given it finds the feet (the
separate lumps in the figure's lowest rows) and fails when:
  - a sole is not flat: fewer than six in ten of a foot's columns lie in level stretches of three or more (a tilted sole is a
    staircase);
  - the soles are not level: one foot's lowest row is more than 2 px above the other's (the far foot may stand a
    pixel or two higher, never more);
  - the underside is not level: the figure's lowest outline (feet, hem, belly) climbs more than 0.3 px a column to one
    side, which is a slant or a foot in the air;
  - the body is not upright: the line from the middle of the soles to the middle of the figure's top third leans
    more than 9 degrees from straight up.
It reads one standing figure a picture. For a figure wider than it is tall (an animal on all fours, a long bird)
the lean is not read, since its head is carried out in front: its feet and underside are.

  python art/workbench/uprightcheck.py --object <picture or folder> [...]     RESULT: PASS or FAIL, a line a picture
  python art/workbench/uprightcheck.py --plant                       a planted tilt, which must be caught
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

BAND, FLAT, LEVEL, LEAN, SLOPE = 4, 0.6, 2, 9.0, 0.3


def lumps(mask):
    seen = np.zeros_like(mask)
    out = []
    for y, x in zip(*np.nonzero(mask)):
        if seen[y, x]:
            continue
        st, cells = [(y, x)], []
        seen[y, x] = True
        while st:
            cy, cx = st.pop()
            cells.append((cy, cx))
            for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
                if 0 <= ny < mask.shape[0] and 0 <= nx < mask.shape[1] and mask[ny, nx] and not seen[ny, nx]:
                    seen[ny, nx] = True
                    st.append((ny, nx))
        out.append(cells)
    return out


def check(a):
    """-> (faults, numbers) for one RGBA picture"""
    op = a[..., 3] > 0
    if not op.any():
        return ["empty picture"], {}
    ys, xs = np.nonzero(op)
    top, bot = ys.min(), ys.max()
    h = bot - top + 1
    feet = []
    low = np.zeros_like(op)
    zone = BAND                                                        # feet are looked for in the lowest four rows
    low[bot - zone + 1:bot + 1] = op[bot - zone + 1:bot + 1]
    for cells in lumps(low):
        cx = sorted({x for _y, x in cells})
        if len(cx) < 3:
            continue
        under = {x: max(y for y, xx in cells if xx == x) for x in cx}  # the underside, column by column
        bottom = max(under.values())
        flat, run = 0, [cx[0]]                                         # how much of it lies in level stretches of 3 columns or more:
        for x in cx[1:] + [None]:                                      # a flat sole is one stretch, a lifted foot beside a standing
            if x is not None and x == run[-1] + 1 and under[x] == under[run[0]]:   # one is two, a tilted sole is a staircase of ones and twos
                run.append(x)
                continue
            flat += len(run) if len(run) >= 3 else 0
            run = [x]
        feet.append(dict(x0=cx[0], x1=cx[-1], bottom=bottom, flat=flat, width=len(cx)))
    faults = []
    if not feet:
        return ["no feet found in the lowest rows"], {}
    for f in feet:
        if f["flat"] < FLAT * f["width"]:
            faults.append(f"the sole at x {f['x0']} to {f['x1']} is not flat on the ground: only {f['flat']} of its {f['width']} columns lie in level stretches; the rest climb like a staircase")
    cols = np.nonzero(op.any(0))[0]                                    # the underside of the whole figure, column by column
    under = np.array([np.nonzero(op[:, x])[0].max() for x in cols])
    keep = under >= bot - max(BAND, int(h * 0.35))                     # only what hangs in the lowest third: feet, hems, a belly
    slope = 0.0
    if keep.sum() >= 6:
        slope = float(np.polyfit(cols[keep], under[keep], 1)[0])
        if abs(slope) > SLOPE:
            faults.append(f"the figure's underside is not level: it climbs {abs(slope):.2f} px a column toward the {'east' if slope < 0 else 'west'} "
                          f"({SLOPE} allowed): it stands on a slant, or one foot is in the air")
    bottoms = [f["bottom"] for f in feet]
    if max(bottoms) - min(bottoms) > LEVEL:
        faults.append(f"the soles are not level: their lowest rows are {bottoms} ({max(bottoms) - min(bottoms)} px apart; {LEVEL} allowed)")
    fx = sum((f["x0"] + f["x1"]) / 2 for f in feet) / len(feet)
    third = op.copy()
    third[top + max(1, h // 3):] = False
    ty, tx = np.nonzero(third)
    lean = math.degrees(math.atan2(tx.mean() - fx, max(bottoms) - ty.mean()))
    wide = (xs.max() - xs.min() + 1) > 1.15 * h                        # an animal on all fours carries its head out in front:
    if abs(lean) > LEAN and not wide:                                  # its lean is not read, its feet and underside are
        faults.append(f"the body is not upright: from the soles to the top third it leans {lean:+.0f} degrees from straight up ({LEAN:.0f} allowed)")
    return faults, dict(feet=len(feet), bottoms=[int(b) for b in bottoms], lean=round(lean, 1), slope=round(slope, 2))


def files(args):
    out = []
    for a in args:
        p = Path(a)
        out += sorted(p.glob("*.png")) if p.is_dir() else [p]
    return out


def plant():
    a = np.zeros((64, 64, 4), np.uint8)
    a[20:56, 28:40] = (200, 200, 200, 255)                             # a body
    a[56:60, 26:33] = a[56:60, 35:42] = (90, 60, 40, 255)              # two boots, flat on one line
    assert check(a)[0] == [], check(a)
    t = np.array(Image.fromarray(a).rotate(-35, resample=Image.NEAREST, center=(34, 40)))
    bad = check(t)[0]
    assert any("not flat" in b for b in bad) and any("not upright" in b for b in bad), bad
    u = a.copy()
    u[56:60, 35:42] = 0
    u[51:55, 35:42] = (90, 60, 40, 255)                                # one boot five rows up in the air
    assert any("not level" in b for b in check(u)[0]), check(u)
    print("planted: an upright figure passes; the same figure turned 35 degrees fails on its soles and its lean; a boot in the air fails")


def main(argv):
    if argv[:1] == ["--plant"]:
        return plant()
    if "--object" not in argv:
        sys.exit("uprightcheck is for objects only: add --object. People and creatures: art/workbench/tibiacheck.py")
    argv = [a for a in argv if a != "--object"]
    if not argv:
        sys.exit(__doc__)
    worst = 0
    for p in files(argv):
        faults, n = check(np.array(Image.open(p).convert("RGBA")))
        print(f"{p.parent.name}/{p.name}: {'ok' if not faults else 'FAIL'}  feet {n.get('feet')}, lowest rows {n.get('bottoms')}, lean {n.get('lean')} degrees, underside slope {n.get('slope')}")
        for f in faults:
            print("    " + f)
        worst += bool(faults)
    print("RESULT:", "PASS" if not worst else f"FAIL ({worst} pictures)")
    return 1 if worst else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
