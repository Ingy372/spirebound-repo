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


INK = (16, 10, 8)
NEAR = [(48, 33, 24), (68, 46, 32), (95, 66, 44)]                     # the pony's own leg tones: shade, coat, light
FAR = [(33, 22, 17), (48, 33, 24), (58, 40, 28)]
HOOF = [(124, 110, 90), (182, 166, 136), (232, 220, 190)]
FARHOOF = [(74, 66, 60), (118, 106, 96), (150, 136, 112)]
BELLY = 46            # the body picture is the standing view down to this row; below it everything is drawn per step
STRIDE = 7            # a hoof on the ground travels from +STRIDE to -STRIDE about its place under the joint
LIFT = (4, 4)         # how high the lifted hoof is in its two steps in the air
#        name         joint (x, y)  hoof under it (x, bottom row)  first step of its cycle  knee bends
LEGS = (("far hind", (15.0, 43.0), (15.0, 58), 4, -1, FAR, FARHOOF),
        ("far front", (44.0, 43.0), (46.0, 59), 6, +1, FAR, FARHOOF),
        ("near hind", (10.5, 43.0), (11.0, 61), 0, -1, NEAR, HOOF),
        ("near front", (40.5, 45.0), (42.5, 62), 2, +1, NEAR, HOOF))


def hoof_at(c):
    """the pony's own hoof table, one leg's cycle of eight steps: (x from its place, lift). Six steps on the ground,
    going back by equal amounts; two in the air coming forward in an arc; step 8 leads into step 1 like any other."""
    if c <= 5:
        return STRIDE - c * (2 * STRIDE / 5), 0
    return -STRIDE + (c - 5) * (2 * STRIDE / 3), LIFT[c - 6]


def table():
    """[(leg name, [(x, y) of the hoof's bottom middle in steps 1..8])]"""
    out = []
    for name, _, (hx, hy), off, *_ in LEGS:
        out.append((name, [(round(hx + hoof_at((i + off) % 8)[0]), hy - hoof_at((i + off) % 8)[1]) for i in range(8)]))
    return out


def seg_dist(px, py, a, b):
    ax, ay = a
    bx, by = b
    vx, vy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * vx + (py - ay) * vy) / (vx * vx + vy * vy + 1e-9)))
    cx, cy = ax + t * vx, ay + t * vy
    return ((px - cx) ** 2 + (py - cy) ** 2) ** 0.5, t, px - cx


def draw_leg(a, joint, hoof, bend, lifted, tones, hooftones, top, reach=0.0):
    """one leg from its joint inside the body to its hoof: thigh and shank as tapering limbs, lit from the left, the
    coat running up to the joint with no line; a planted hoof stays where it is and the leg is stretched to it."""
    jx, jy = joint
    hx, hb = hoof
    # a fore leg trailing behind keeps its knee ahead of the leg's line, a hind leg reaching forward keeps its hock
    # behind it: the pastern comes down over the hoof instead of the whole leg meeting it at a slant
    turn = max(0.0, -reach * bend)
    ankle = (hx + bend * 0.3 * turn, hb - 3.0)
    mx, my = (jx + ankle[0]) / 2, (jy + ankle[1]) / 2
    knee = (mx + bend * ((5.0 if bend > 0 else 3.0) if lifted else 1.6 + (0.55 if bend > 0 else 0.3) * turn), my - (2.0 if lifted else 0.0))
    for y in range(max(0, top), 64):
        for x in range(64):
            best = None
            for (p, q, w0, w1) in ((joint, knee, 5.2, 3.5), (knee, ankle, 3.5, 3.0)):
                d, t, side = seg_dist(x + 0.5, y + 0.5, p, q)
                w = w0 + (w1 - w0) * t
                if d <= w and (best is None or d / w < best[0]):
                    best = (d / w, side / w)
            if best is None:
                continue
            sd = best[1]
            a[y, x] = (*(tones[2] if -0.7 < sd < -0.35 else tones[0] if sd > 0.45 else tones[1]), 255)
    x0 = int(round(hx)) - 3
    for yy, row in ((hb - 2, (1, 1, 1, 0, 0, 0)), (hb - 1, (2, 2, 1, 1, 0, 0)), (hb, (2, 2, 1, 1, 0, 0))):
        for i, t in enumerate(row):
            a[yy, x0 + i] = (*hooftones[t], 255)


def frame(k, stand):
    i = k - 1
    bob = BOB[i]
    body = np.zeros_like(stand)
    body[bob:BELLY + 1 + bob] = stand[:BELLY + 1]
    for y in range(BELLY - 2 + bob, BELLY + 1 + bob):                 # the old underline and leg tops: coat, not ink
        for x in range(5, 39):
            if body[y, x, 3] and dark(body[y, x]):
                body[y, x, :3] = NEAR[0]
    out = np.zeros_like(stand)
    for n, (name, joint, hoof, off, bend, tones, hooftones) in enumerate(LEGS):
        if n == 2:
            m = body[..., 3] > 0
            out[m] = body[m]                                          # the far legs lie behind the body, the near ones on it
        c = (i + off) % 8
        dx, lift = hoof_at(c)
        draw_leg(out, (joint[0], joint[1] + bob), (hoof[0] + dx, hoof[1] - lift), bend, lift > 0, tones, hooftones,
                 0 if n < 2 else (BELLY - 4 if n == 2 else BELLY - 1) + bob, reach=0.0 if lift else dx)   # the haunch turns with the hind leg
    return outline_last(out, INK), (0, bob, 0)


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
    print("the pony's own hoof table (x, bottom row of each hoof in steps 1 to 8):")
    for name, cells in table():
        js = [max(abs(cells[(n + 1) % 8][0] - cells[n][0]), abs(cells[(n + 1) % 8][1] - cells[n][1])) for n in range(8)]
        print(f"  {name:10s} " + " ".join(f"({x:2d},{y:2d})" for x, y in cells) + "   jumps " + " ".join(str(j) for j in js))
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
