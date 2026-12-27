#!/usr/bin/env python3
"""HL10: the bare Fell Pony walking EAST, built the way art/CLAUDE.md "How a mount walks" says (Jay, 2026-12-26:
"for all horses the legs are still messed up. its choppy, and there is a line almost seperating the leg from the body
as it walks."). The locked body is gone.

  * Shoulders, haunches, belly and legs are the pony's own drawing for EVERY frame (art/output/fell_pony_c/frames,
    its approved walk, in which each leg swings from the shoulder or hip and was never cut from the body).
  * Only the head and neck are one picture, the approved standing view's, set on the shoulders of each frame, so
    they cannot drift from the body (in the old walk the head moved up to 3 px against the body: "the neck is out of
    sync"). The join runs across the base of the neck along pixels the two pictures share.
  * The whole animal rises and falls through three levels a stride, as Tibia's horse does (0, 1, 2, 1 twice).
  * The outline is drawn last, round the whole animal: any dark line left INSIDE the coat where two pieces met is
    painted out, and every edge pixel is the outline colour.
The approved standing view is not changed. Tibia's horse (look 434) is only laid beside it for the page.

  python art/sketches/hl10_pony_walk_east.py      # -> .local/review/hl10/whole/fell_pony_c/{frames,steps.png,walk.gif,walk_slow.gif}
"""
from __future__ import annotations

import contextlib
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "art" / "workbench"))
import lockwalk as LW  # noqa: E402

SRC = ROOT / "art" / "output" / "fell_pony_c" / "frames"
OUT = ROOT / ".local" / "review" / "hl10" / "whole" / "fell_pony_c"
NECK = (30, 29)        # in the standing view: from this column on, everything down to this row is head, neck and mane
REACH = 6              # rows above the neck's base in which the join may follow the pixels both pictures share
BOB = (0, 1, 2, 1, 0, 1, 2, 1)


def png(p):
    return np.array(Image.open(p).convert("RGBA"))


def dark(px):
    return int(px[0]) + int(px[1]) + int(px[2]) < 150


def outline_last(a, ink):
    """the outline, drawn last round the whole animal: a dark pixel that has coat above and below it, or left and
    right of it, and is no part of a longer drawn line, is a leftover of two pieces meeting and takes the coat; then
    every pixel on the animal's edge is the outline colour."""
    op = a[..., 3] > 0
    for y in range(1, 63):
        for x in range(1, 63):
            if not op[y, x] or not dark(a[y, x]):
                continue
            n = sum(1 for yy, xx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)) if op[yy, xx] and dark(a[yy, xx]))
            if n:
                continue                                              # part of a drawn line (an eye, a strap's edge, a leg)
            for (y0, x0), (y1, x1) in (((y - 1, x), (y + 1, x)), ((y, x - 1), (y, x + 1))):
                if op[y0, x0] and op[y1, x1] and not dark(a[y0, x0]) and not dark(a[y1, x1]):
                    a[y, x] = a[y0, x0]
                    break
    pd = np.pad(op, 1)
    edge = op & ~(pd[:-2, 1:-1] & pd[2:, 1:-1] & pd[1:-1, :-2] & pd[1:-1, 2:])
    for y, x in zip(*np.nonzero(edge)):
        if not dark(a[y, x]) and sum(int(v) for v in a[y, x, :3]) < 560:     # the pale hooves keep their own edge
            a[y, x, :3] = ink
    return a


def frame(k, stand):
    step = png(SRC / f"E_{k}.png")
    dx, dy = (int(v) for v in LW.H.match(stand, step, LW.body_box(stand, 46)))     # where this frame's shoulders are
    moved = np.zeros_like(stand)
    ys, xs = np.nonzero(stand[..., 3])
    ok = (ys + dy >= 0) & (ys + dy < 64) & (xs + dx >= 0) & (xs + dx < 64)
    moved[ys[ok] + dy, xs[ok] + dx] = stand[ys[ok], xs[ok]]
    last = LW.seam_line(moved, step, NECK[1] + dy, REACH)             # the join across the neck's base
    out = step.copy()
    for x in range(NECK[0] + dx, 64):
        out[:last[x] + 1, x] = moved[:last[x] + 1, x]                 # the frame's own head is gone; the standing one sits there
    s = BOB[k - 1] - dy                                               # the whole animal to Tibia's level for this step
    if s:
        o = np.zeros_like(out)
        if s > 0:
            o[s:] = out[:-s]
        else:
            o[:s] = out[-s:]
        out = o
    return outline_last(out, tuple(int(v) for v in stand[14, 46, :3])), (dx, dy, s)


def share(a, b):
    u = (a[..., 3] > 0) | (b[..., 3] > 0)
    return round(100 * ((a != b).any(-1) & u).sum() / u.sum())


def pieces(a):
    """how many separate pieces the picture is in (8-connected)"""
    op = a[..., 3] > 0
    seen = np.zeros_like(op)
    n = 0
    for y, x in zip(*np.nonzero(op)):
        if seen[y, x]:
            continue
        n += 1
        stack = [(y, x)]
        seen[y, x] = True
        while stack:
            cy, cx = stack.pop()
            for yy in range(max(0, cy - 1), min(64, cy + 2)):
                for xx in range(max(0, cx - 1), min(64, cx + 2)):
                    if op[yy, xx] and not seen[yy, xx]:
                        seen[yy, xx] = True
                        stack.append((yy, xx))
    return n


def on_grey(f, z):
    c = Image.new("RGBA", (64, 64), (128, 128, 128, 255))
    c.alpha_composite(Image.fromarray(f))
    return c.resize((64 * z, 64 * z), Image.NEAREST).convert("RGB")


def main():
    (OUT / "frames").mkdir(parents=True, exist_ok=True)
    stand = png(SRC / "E_0.png")
    Image.fromarray(stand).save(OUT / "frames" / "E_0.png")
    ours = []
    for k in range(1, 9):
        f, mv = frame(k, stand)
        Image.fromarray(f).save(OUT / "frames" / f"E_{k}.png")
        ours.append(f)
        print(f"step {k}: shoulders at {mv[:2]}, whole animal moved {mv[2]} px, pieces {pieces(f)}, bottom row {int((f[63, :, 3] > 0).sum())} px")
    print("share of the picture that changes from step to step:", [share(ours[i], ours[(i + 1) % 8]) for i in range(8)])
    with contextlib.redirect_stdout(io.StringIO()):
        import construct as C
        tib = C.tibia_look(434).frames["E"]
    print("Tibia's horse 434:", [share(tib[1 + i], tib[1 + (i + 1) % 8]) for i in range(8)])
    Z = 3
    im = Image.new("RGB", (150 + 8 * (64 * Z + 6), 40 + 2 * (64 * Z + 8)), (40, 40, 46))
    d = ImageDraw.Draw(im)
    d.text((10, 10), "Walking east, the eight steps of the walk, three times game size", fill=(255, 255, 255))
    for r, (label, fr) in enumerate((("Tibia's horse", tib[1:9]), ("our Fell Pony", ours))):
        d.text((10, 40 + r * (64 * Z + 8) + 90), label, fill=(255, 255, 255))
        for i, f in enumerate(fr):
            im.paste(on_grey(f, Z), (150 + i * (64 * Z + 6), 36 + r * (64 * Z + 8)))
    im.save(OUT / "steps.png")
    for name, ms in (("walk.gif", 100), ("walk_slow.gif", 400)):
        frames = []
        for i in range(8):
            c = Image.new("RGB", (2 * 64 * Z + 30 + 2 * 74, 64 * Z + 20), (128, 128, 128))
            c.paste(on_grey(tib[1 + i], 1), (6, 10 + 64))
            c.paste(on_grey(ours[i], 1), (76, 10 + 64))
            c.paste(on_grey(tib[1 + i], Z), (154, 10))
            c.paste(on_grey(ours[i], Z), (154 + 64 * Z + 10, 10))
            frames.append(c)
        frames[0].save(OUT / name, save_all=True, append_images=frames[1:], duration=ms, loop=0)
    big = Image.new("RGB", (4 * 390, 2 * 390), (128, 128, 128))
    for i, f in enumerate(ours):
        big.paste(on_grey(f, 6), ((i % 4) * 390, (i // 4) * 390))
    big.save(OUT / "big.png")
    print(OUT / "steps.png")


if __name__ == "__main__":
    main()
