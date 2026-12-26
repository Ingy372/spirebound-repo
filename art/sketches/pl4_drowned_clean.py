#!/usr/bin/env python3
"""PL4, the Drowned Warden's approved frames tidied (the lead, 2026-12-26): only stray marks, nothing of his look.
Loose groups of up to 9 pixels that touch nothing are cleared, and the strip of weed that hung detached at the right
edge of the frame facing north is moved left until it joins him. Run once on the frames `pl4_drowned_walk.py` wrote;
the untouched frames are kept beside them in `frames_before`.

  python art/sketches/pl4_drowned_clean.py      # -> .local/review/pl4/drowned_walk/frames (in place)
"""
from __future__ import annotations

import shutil
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
FR = ROOT / ".local" / "review" / "pl4" / "drowned_walk" / "frames"


def groups(f):
    seen = np.zeros((64, 64), bool)
    out = []
    for y0, x0 in zip(*np.nonzero(f[..., 3] > 0)):
        if seen[y0, x0]:
            continue
        g, todo = [], [(y0, x0)]
        seen[y0, x0] = True
        while todo:
            y, x = todo.pop()
            g.append((y, x))
            for j in (-1, 0, 1):
                for i in (-1, 0, 1):
                    yy, xx = y + j, x + i
                    if 0 <= yy < 64 and 0 <= xx < 64 and f[yy, xx, 3] and not seen[yy, xx]:
                        seen[yy, xx] = True
                        todo.append((yy, xx))
        out.append(g)
    return sorted(out, key=len, reverse=True)


def clean(f):
    f = f.copy()
    for g in groups(f)[1:]:
        if len(g) <= 9:
            for y, x in g:
                f[y, x] = 0
        elif max(x for y, x in g) == 63:                             # the weed at the frame's edge: back onto him
            px = [(y, x, f[y, x].copy()) for y, x in g]
            for y, x, _ in px:
                f[y, x] = 0
            for k in range(1, 7):
                if any(f[y, x - k - 1, 3] or f[max(0, y - 1), x - k, 3] or f[min(63, y + 1), x - k, 3] for y, x, _ in px):
                    break
            for y, x, c in px:
                if not f[y, x - k, 3]:
                    f[y, x - k] = c
    return f


def main():
    before = FR.parent / "frames_before"
    if not before.exists():
        shutil.copytree(FR, before)
    for p in sorted(before.glob("*.png")):
        a = np.array(Image.open(p).convert("RGBA"))
        b = clean(a)
        n = int((a != b).any(2).sum())
        if n:
            Image.fromarray(b).save(FR / p.name)
            print(p.name, n, "pixels changed; loose groups left:", [len(g) for g in groups(b)[1:]])


if __name__ == "__main__":
    main()
