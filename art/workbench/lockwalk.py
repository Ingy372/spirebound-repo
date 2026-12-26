#!/usr/bin/env python3
"""The locked-body walk: head, neck, chest, back, saddle and rump are ONE locked picture.

Jay sent mount walks back three times for the same fault ("the neck is moving in a different rhythm than the body",
"still something happening at the neck/body line. its twitching", "another deer popping up"). Moving the head to
follow the shoulders failed three times, so it is no longer posed at all (the lead, 2026-12-26): everything above
the belly line is the approved standing picture of that direction, moved as one piece, in whole pixels, to where
the body is in each walk frame. Only what is below the belly line (the legs) comes from the walk frame. Nothing
above the legs can twitch, because nothing above the legs is drawn per frame, and nothing of an older front can
show through, because the frame is cleared above the line before the locked picture is laid.

  python art/workbench/lockwalk.py <frames dir> <out dir> --cut E=46 W=46 [N=45 S=46] [--diagonal]

<frames dir> holds <N|E|S|W>_<0..8>.png (0 standing: untouched). --cut gives the belly line: for east and west the
last row that belongs to the body; for north and south (which Tibia draws as the side view turned about the
diagonal, legs to the right) the last column. --diagonal builds south from east and north from west by that turn
instead (creatures whose standing frames are built that way). Writes <out>/frames and prints the ghost check
(headsync.ghosts) for every frame; the output folder must be under .local when the frames stand on a Tibia base.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import headsync as H  # noqa: E402


def body_box(stand, cut):
    """the middle of the locked picture (the saddle and the barrel): what the body's place is read from"""
    op = stand[..., 3] > 0
    op[cut + 1:] = False
    ys, xs = np.nonzero(op)
    w = xs.max() - xs.min()
    x0, x1 = xs.min() + int(w * 0.25), xs.max() - int(w * 0.25)
    sub = op[:, x0:x1 + 1]
    yy = np.nonzero(sub.any(1))[0]
    return [int(x0), int(max(yy.min(), cut - 16)), int(x1), int(cut)]


def lock(stand, frame, cut, want=None):
    """one walk frame: legs from the frame, everything above the belly line from the standing picture. want: where
    the Tibia base's body is in this frame; the frame (its legs) is slid there first, so the body rides as the
    base's does."""
    dx, dy = H.match(stand, frame, body_box(stand, cut))
    if want is not None and want != (dx, dy):
        sx, sy = want[0] - dx, want[1] - dy
        slid = np.zeros_like(frame)
        ys, xs = np.nonzero(frame[..., 3])
        ok = (ys + sy >= 0) & (ys + sy < 64) & (xs + sx >= 0) & (xs + sx < 64)
        slid[ys[ok] + sy, xs[ok] + sx] = frame[ys[ok], xs[ok]]
        frame, (dx, dy) = slid, want
    out = frame.copy()
    line = cut + dy
    out[:max(0, line + 1)] = 0                                        # cleared: no older front can show through
    up = stand.copy()
    up[cut + 1:] = 0
    moved = np.zeros_like(up)
    h, w = up.shape[:2]
    ys, xs = np.nonzero(up[..., 3])
    ok = (ys + dy >= 0) & (ys + dy < h) & (xs + dx >= 0) & (xs + dx < w)
    moved[ys[ok] + dy, xs[ok] + dx] = up[ys[ok], xs[ok]]
    m = moved[..., 3] > 0
    out[m] = moved[m]
    return out, (dx, dy)


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("frames")
    a.add_argument("out")
    a.add_argument("--cut", nargs="+", required=True)
    a.add_argument("--diagonal", action="store_true")
    a.add_argument("--base", help="tibia:<id>: move the locked picture by this base's body offset per frame")
    a.add_argument("--shift", default="0,0", help="x,y: move the whole set this far left and up, to clear the frame edge")
    o = a.parse_args(argv)
    cuts = {c.split("=")[0]: int(c.split("=")[1]) for c in o.cut}
    src = Path(o.frames)
    fr = {v: [np.array(Image.open(src / f"{v}_{k}.png").convert("RGBA")) for k in range(9)] for v in "NESW"}
    T = lambda f: f.transpose(1, 0, 2)
    base = H.load(o.base) if o.base else None
    res = {}
    for v in "EWSN":
        if v in "SN" and o.diagonal:
            res[v] = [T(f) for f in res["E" if v == "S" else "W"]]
            continue
        turn = v in "SN"                                             # legs to the right: work on the turned picture
        fs = [T(f) for f in fr[v]] if turn else fr[v]
        outv, moves = [fs[0]], []
        for k in range(1, 9):
            want = None
            if base is not None and not turn:
                want = tuple(int(c) for c in H.match(base.frames[v][0], base.frames[v][k], H.regions(base.frames[v][0], v)[1]))
            f, mv = lock(fs[0], fs[k], cuts[v], want)
            outv.append(f)
            moves.append(mv)
        print(f"facing {v}: the locked picture is moved by {moves}")
        res[v] = [T(f) for f in outv] if turn else outv
    sx, sy = (int(c) for c in o.shift.split(","))
    if sx or sy:
        for v in "NESW":
            for k, f in enumerate(res[v]):
                g = np.zeros_like(f)
                g[:64 - sy, :64 - sx] = f[sy:, sx:]
                res[v][k] = g
        print(f"the whole set is moved {sx} px left and {sy} px up; the installer moves the creature back by ({sx}, {sy})")
    out = Path(o.out) / "frames"
    out.mkdir(parents=True, exist_ok=True)
    for v in "NESW":
        for k, f in enumerate(res[v]):
            Image.fromarray(f).save(out / f"{v}_{k}.png")
    cutsall = dict(cuts)
    if o.diagonal:
        cutsall["S"], cutsall["N"] = cuts["E"], cuts["W"]
    for v in cutsall:                                                 # the belly line moved with the set
        cutsall[v] -= sy if (v in "EW" or o.diagonal) else sx
    print("belly lines of the written frames:", " ".join(f"{v}={c}" for v, c in cutsall.items()))
    lines, ok = H.ghosts(H.load(f"dir:{out}"), cutsall)
    print("\n".join(lines))
    (Path(o.out) / "ghosts.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
