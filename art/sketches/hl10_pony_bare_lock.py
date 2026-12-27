#!/usr/bin/env python3
"""HL10: the bare Fell Pony given the two fixes its tack already has (Jay, 2026-12-26, on the Parade tack: "the upper
body looks weirdly stiff. the south drawing still has a gap at the neck."), so pony and tack match frame for frame.

Both fixes are the shop session's own (art/shop/tack.py, commit e6e9274b) and are used from there, not written twice:
  * facing south, the notch of empty pixels between the mane's crest and the back (x 27 to 30, y 30 to 35) is closed;
  * the body is still ONE locked picture (the standing view of that direction), but it now rises and falls through
    three levels as Tibia's horse does (`tack.BOB`), where it had two.
Only the legs come from the pony's own walk frames. Nothing is installed: frames go to .local/review/hl10/lock/.

  python art/sketches/hl10_pony_bare_lock.py [fell_pony_c] [red_dun] [grulla]   # -> .local/review/hl10/lock/<name>/frames
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "art" / "shop"))
sys.path.insert(0, str(ROOT / "art" / "workbench"))
import lockwalk as LW  # noqa: E402
import tack as T  # noqa: E402

LOCK = ROOT / ".local" / "review" / "hl10" / "lock"
# the same pony in its three coats: the bare Fell Pony (approved frames) and the two coats (their own frames, local)
SRC = {"fell_pony_c": T.PONY, "red_dun": LOCK / "red_dun" / "src", "grulla": LOCK / "grulla" / "src"}
PONY = [T.PONY]


def stand(v):
    pic = T._png(PONY[0] / f"{v}_0.png")
    if v == "S":
        line = tuple(pic[35, 35])                                    # the old top outline of the back: it ends up inside the neck
        T._close_neck(pic)
        # the tack's fix draws the crest's new edge; on the bare pony the pixels behind that edge were still empty
        # (a hole right through the neck, x 31 to 36, y 31 to 36). Filled with the coat, darker under the cloth.
        coat, shade = pic[38, 31].copy(), pic[37, 30].copy()
        for y in range(30, 37):
            for x in range(28, 37):
                if pic[y, x, 3] == 0:
                    pic[y, x] = shade if (y <= 31 or pic[y - 1, x, 3] == 0) else coat
        for y in range(33, 38):
            for x in range(31, 38):
                if tuple(pic[y, x]) == line and pic[y - 1, x, 3] and pic[y + 1, x, 3] and pic[y, x - 1, 3] and pic[y, x + 1, 3]:
                    pic[y, x] = coat
    return pic


def walk(v, k):
    side = "E" if v in "ES" else "W"
    turn = v in "SN"
    cut = T.CUT[side]
    old = T._png(PONY[0] / f"{v}_0.png")                     # the standing view as it is today: where the legs hang from
    up, step = stand(v), T._png(PONY[0] / f"{v}_{k}.png")
    if turn:
        old, up, step = old.transpose(1, 0, 2), up.transpose(1, 0, 2), step.transpose(1, 0, 2)
    dx, dy0 = LW.H.match(old, step, LW.body_box(old, cut - 2))
    dy = T.BOB[side][k - 1]
    o = step.copy()
    o[:max(0, cut + dy0 + 1)] = 0
    for y in range(cut + dy + 1, cut + dy0 + 1):            # the body is higher than the legs' tops: the legs reach up
        o[y] = step[cut + dy0 + 1]
    o[:max(0, cut + dy + 1)] = 0
    up = up.copy()
    up[cut + 1:] = 0
    ys, xs = np.nonzero(up[..., 3])
    ok = (ys + dy >= 0) & (ys + dy < 64) & (xs + dx >= 0) & (xs + dx < 64)
    o[ys[ok] + dy, xs[ok] + dx] = up[ys[ok], xs[ok]]
    T._drop_loose(o)
    return np.ascontiguousarray(o.transpose(1, 0, 2) if turn else o), (int(dx), int(dy), int(dy0))


def main():
    for name in sys.argv[1:] or SRC:
        PONY[0] = SRC[name]
        out = LOCK / name / "frames"
        out.mkdir(parents=True, exist_ok=True)
        for v in "ESWN":
            Image.fromarray(stand(v)).save(out / f"{v}_0.png")
            moves = []
            for k in range(1, 9):
                f, m = walk(v, k)
                Image.fromarray(f).save(out / f"{v}_{k}.png")
                moves.append(m[1])
            print(name, v, "the locked body's level per frame:", moves)
        print(out)


if __name__ == "__main__":
    main()
