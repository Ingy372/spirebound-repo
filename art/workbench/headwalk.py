#!/usr/bin/env python3
"""Carry an approved, hand-drawn head from the standing frame into every walk frame (style book P8).

  python art/workbench/headwalk.py <name> --note "why"  [--dry]

After a look's walk is rendered again, the touch-ups that put the approved head on each walk frame no longer fit (bench.py
reports them STALE). The head is one piece: in each walk frame it is the standing head moved by whole pixels with the bob.
For every direction whose standing frame has a head touch-up this measures how far the head moved in the new render and
stores a fresh touch-up for that frame. The standing frames and their touch-ups are never changed. An approved look is
frozen, so FORCE=1 is needed (Jay asked for the walk), or work in a copy.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bench as B  # noqa: E402

HEAD = {"hair", "skin", "eye", "brow", "nose", "strand"}
REACH = 5


def moved(m, dx, dy):
    out = np.zeros_like(m)
    h, w = m.shape
    ys, xs = np.nonzero(m)
    ys, xs = ys + dy, xs + dx
    ok = (ys >= 0) & (ys < h) & (xs >= 0) & (xs < w)
    out[ys[ok], xs[ok]] = m[ys[ok] - dy, xs[ok] - dx]
    return out


def offset(a, b, rows):
    """How far the head parts of `a` (standing) moved in `b`: the shift that agrees best over the head's rows."""
    best = None
    for dy in range(-REACH, REACH + 1):
        for dx in range(-REACH, REACH + 1):
            s = 0
            for part in ("skin", "hair"):
                p = a == part
                p[rows[1] + 1:] = False
                q = b == part
                mv = moved(p, dx, dy)
                s += int((mv & q).sum()) * 2 - int(mv.sum())
            k = (s, -abs(dx) - abs(dy))
            if best is None or k > best[0]:
                best = (k, dx, dy)
    return best[1], best[2]


def leftovers(sp, k, placed, rows, o, air):
    """The render's own head is a little bigger than the approved one: clear what of it still peeks out round the edge
    (hair or outline that touches no armour, cloth or gear), and only where the standing figure, moved, has open air."""
    parts = sp.base_parts(k)
    h, w = parts.shape
    codes = sp.codes(sp.base()[k], k)
    body = (parts != "") & (parts != "#") & ~np.isin(parts, list(HEAD))
    ops = []
    xs = [x for x, _ in placed]
    for y in range(max(0, rows[0]), min(h, rows[1] + 1)):
        for x in range(max(0, min(xs) - 3), min(w, max(xs) + 4)):
            if (x, y) in placed or parts[y, x] not in HEAD | {"#"}:
                continue
            if air[y, x] and not body[max(0, y - 1):y + 2, max(0, x - 1):x + 2].any():
                ops.append({"op": "set", "x": x - o[0], "y": y - o[1], "c": "empty"})
            elif parts[y, x] == "#" and any((x + i, y + j) in placed for i in (-2, -1, 0, 1, 2) for j in (-2, -1, 0, 1, 2)) \
                    and (parts[max(0, y - 1):y + 2, max(0, x - 1):x + 2] != "").all():
                # the old head's edge drawn across armour or cloth: give it back the colour of what it crosses
                near = [codes[j, i] for j in range(max(0, y - 1), min(h, y + 2)) for i in range(max(0, x - 1), min(w, x + 2)) if body[j, i]]
                same = [sp.code_part[c] for c in near]
                if len(near) >= 3 and len(set(same)) == 1:
                    c = max(sorted(set(near)), key=near.count)
                    ops.append({"op": "set", "x": x - o[0], "y": y - o[1], "c": sp.code_canon.get(c, c)})
    return ops


def carry(name, note, dry=False):
    sp = B.Sprite(name)
    sp.sync_base()
    keep, views = [], []
    for e in sp.touch["edits"]:
        if e["frames"][0].endswith("_0"):
            keep.append(e)
            views.append((e["frames"][0][0], e))
    sp.touch["edits"] = keep
    frames, stale = sp.compose()
    if stale:
        raise SystemExit(f"{name}: the standing frame itself changed ({[s['frame'] for s in stale]}): nothing done")
    for v, e in views:
        k0 = f"{v}_0"
        o = sp.origin(k0, e["anchor"])
        touched = {(op["x"] + o[0], op["y"] + o[1]) for op in e["ops"]}
        base0, codes0 = sp.base_parts(k0), sp.codes(frames[k0], k0)
        parts0 = sp.parts_of(codes0)
        rows = (min(y for _, y in touched), max(y for _, y in touched))
        cells = set(touched)
        for y, x in zip(*np.nonzero(np.isin(parts0, list(HEAD)))):
            if rows[0] <= y <= rows[1]:
                cells.add((int(x), int(y)))
        # the head's own outline against the open air goes with it too, even where the standing touch-up left it alone
        empty0 = frames[k0][..., 3] == 0
        head0 = np.isin(parts0, list(HEAD))
        for y, x in zip(*np.nonzero(parts0 == "#")):
            if rows[0] - 1 <= y <= rows[1] and head0[max(0, y - 1):y + 2, max(0, x - 1):x + 2].any() \
                    and empty0[max(0, y - 1):y + 2, max(0, x - 1):x + 2].any():
                cells.add((int(x), int(y)))
        for k in [k for k in sp.keys if k[0] == v and k != k0]:
            dx, dy = offset(base0, sp.base_parts(k), rows)
            ok = sp.origin(k, e["anchor"])
            now = sp.base()[k]
            ops = []
            for x, y in sorted(cells, key=lambda c: (c[1], c[0])):
                X, Y = x + dx, y + dy
                want = frames[k0][y, x]
                if not (0 <= X < 64 and 0 <= Y < 64) or (now[Y, X] == want).all():
                    continue
                c = codes0[y, x]
                c = "empty" if want[3] == 0 else sp.code_canon.get(c, c)
                ops.append({"op": "set", "x": X - ok[0], "y": Y - ok[1], "c": c})
            ops += leftovers(sp, k, {(x + dx, y + dy) for x, y in cells}, (rows[0] + dy - 3, rows[1] + dy), ok,
                             moved(empty0, dx, dy))
            print(f"{name} {k}: head moved {dx:+d},{dy:+d}; {len(ops)} pixels")
            if not dry:
                B.make_edit(sp, k, ops, note, anchor=e["anchor"], convert=False)
    return sp


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("name")
    ap.add_argument("--note", required=True)
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    carry(a.name, a.note, a.dry)
