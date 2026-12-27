#!/usr/bin/env python3
"""The hole check (lead, 2026-12-26, after Jay named the gap at the pony's neck twice): fails when any empty pixel is
enclosed inside the figure, in any frame of any view. Ground showing through a body is a hole; ground between two
legs or under a rein is not, and those are allowed only where listed by hand in ALLOW.

    python art/shop/holes.py <folder of frames> [<folder> ...]     every *.png in each folder (and one level below)
    python art/shop/holes.py --plant                                proves it: a planted hole must be found

An empty pixel is enclosed when no path of empty pixels (up, down, left, right) leads from it to the frame's edge."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

# True gaps, by hand: (name part of the path, view letter or "*", box x0, y0, x1, y1 inclusive, why)
ALLOW = [
    ("moonpelt_wolf", "E", 4, 44, 18, 58, "between the tufts of the tail"), ("moonpelt_wolf", "W", 44, 44, 58, 58, "between the tufts of the tail"),
    ("moonpelt_wolf", "S", 44, 4, 58, 18, "between the tufts of the tail"), ("moonpelt_wolf", "N", 44, 44, 58, 58, "between the tufts of the tail"),
    ("moonpelt_wolf", "E", 0, 46, 63, 63, "between the legs"), ("moonpelt_wolf", "W", 0, 46, 63, 63, "between the legs"),
    ("moonpelt_wolf", "S", 46, 0, 63, 63, "between the legs"), ("moonpelt_wolf", "N", 46, 0, 63, 63, "between the legs"),
    ("emberstag", "E", 38, 3, 63, 30, "between the antler's tines and their flames"),
    ("emberstag", "W", 0, 3, 26, 30, "between the antler's tines and their flames"),
    ("emberstag", "S", 3, 38, 30, 63, "between the antler's tines and their flames"),
    ("emberstag", "N", 3, 0, 30, 26, "between the antler's tines and their flames"),
    ("emberstag", "E", 0, 46, 63, 63, "between the legs"), ("emberstag", "W", 0, 46, 63, 63, "between the legs"),
    ("emberstag", "S", 46, 0, 63, 63, "between the legs"), ("emberstag", "N", 46, 0, 63, 63, "between the legs"),
]


def enclosed(a):
    """[(pixels, (x, y) of one of them)] for every patch of empty pixels with no way out to the frame's edge."""
    empty = a[..., 3] == 0
    h, w = empty.shape
    out_ = np.zeros_like(empty)
    stack = [(y, x) for y in range(h) for x in (0, w - 1) if empty[y, x]] + [(y, x) for x in range(w) for y in (0, h - 1) if empty[y, x]]
    for y, x in stack:
        out_[y, x] = True
    while stack:
        y, x = stack.pop()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            yy, xx = y + dy, x + dx
            if 0 <= yy < h and 0 <= xx < w and empty[yy, xx] and not out_[yy, xx]:
                out_[yy, xx] = True
                stack.append((yy, xx))
    holes = empty & ~out_
    found, seen = [], np.zeros_like(holes)
    for y0, x0 in zip(*np.nonzero(holes)):
        if seen[y0, x0]:
            continue
        stack, comp = [(y0, x0)], []
        seen[y0, x0] = True
        while stack:
            y, x = stack.pop()
            comp.append((int(x), int(y)))
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                yy, xx = y + dy, x + dx
                if 0 <= yy < h and 0 <= xx < w and holes[yy, xx] and not seen[yy, xx]:
                    seen[yy, xx] = True
                    stack.append((yy, xx))
        found.append(comp)
    return found


def view_of(path):
    for part in (path.parent.name, path.stem[:1]):
        if part in ("E", "S", "N", "W"):
            return part
    return "E"                                                       # a sample folder with no view folders holds east frames


def allowed(path, v, comp):
    p = str(path).replace("\\", "/")
    for part, view, x0, y0, x1, y1, _why in ALLOW:
        if part in p and view in ("*", v) and all(x0 <= x <= x1 and y0 <= y <= y1 for x, y in comp):
            if part == "tack_parade" and view == "*":                 # FLAG: only holes whose rim is flag purple or gold, not coat
                a = np.array(Image.open(path).convert("RGBA"))
                rim = [tuple(int(c) for c in a[y + dy, x + dx, :3]) for x, y in comp for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1))
                       if 0 <= y + dy < 64 and 0 <= x + dx < 64 and a[y + dy, x + dx, 3]]
                if not all((r > 100 and b > 120 and g < 140) or (r > 180 and g > 120 and b < 170) or r + g + b < 110 or (r > 110 and g > 80 and b < 80) for r, g, b in rim):
                    continue
            return True
    return False


def check(folders):
    bad = n = 0
    for folder in folders:
        folder = Path(folder)
        files = sorted(set(folder.glob("*.png")) | set(folder.glob("*/*.png")))
        files = [f for f in files if Image.open(f).size == (64, 64)]
        fb = 0
        for f in files:
            n += 1
            v = view_of(f)
            for comp in enclosed(np.array(Image.open(f).convert("RGBA"))):
                if not allowed(f, v, comp):
                    fb += 1
                    xs, ys = [c[0] for c in comp], [c[1] for c in comp]
                    print(f"  HOLE {f.parent.name}/{f.name}: {len(comp)} empty px enclosed at x {min(xs)} to {max(xs)}, y {min(ys)} to {max(ys)}")
        print(f"{folder}: {len(files)} frames, {fb} hole(s)")
        bad += fb
    print("HOLES:", "none" if not bad else f"{bad} FOUND", f"({n} frames)")
    return bad == 0


def plant():
    a = np.zeros((64, 64, 4), np.uint8)
    a[20:40, 20:44] = (90, 60, 40, 255)
    ok = not enclosed(a)
    a[28:31, 30:33] = 0
    ok &= len(enclosed(a)) == 1 and len(enclosed(a)[0]) == 9
    a[28:31, 30:44] = 0                                               # the same gap opened to the outside is no hole
    ok &= not enclosed(a)
    print("holes plant:", "PASS" if ok else "FAIL")
    return ok


if __name__ == "__main__":
    sys.exit(0 if (plant() if sys.argv[1:] == ["--plant"] else check(sys.argv[1:])) else 1)
