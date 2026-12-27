#!/usr/bin/env python3
"""The hoof table (2026-12-26, after Jay on every pony walk: "its choppy"): where each leg's tip is in each of the
eight steps of a walk, and how far each tip jumps from one step to the next (step 8 back to step 1 included), so a
choppy walk shows as numbers before anyone has to watch it.

A tip is found without knowing the animal: the points of the silhouette that lie farthest, walking inside the
figure, from the middle of its body, and below the belly. Tips are then followed from step to step by nearness;
where two legs cross or one hides behind another the tool can lose a leg, and it says so (a step with fewer tips).

  python art/workbench/hooftable.py <folder with E_0..E_8.png> [--view E] [--picture out.png]
  python art/workbench/hooftable.py tibia:434 [--picture out.png]      (pictures with Tibia in them stay in .local)

Good to about a pixel. The largest jump is the number to compare with Tibia's horse (look 434)."""
from __future__ import annotations

import contextlib
import io
import sys
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))


def load(src, view="E"):
    if src.startswith("tibia:"):
        with contextlib.redirect_stdout(io.StringIO()):
            import construct as C
            return list(C.tibia_look(int(src.split(":")[1])).frames[view][:9])
    p = Path(src)
    if (p / "frames").is_dir():
        p = p / "frames"
    return [np.array(Image.open(p / f"{view}_{k}.png").convert("RGBA")) for k in range(9)]


def tips(frame, belly=None):
    """[(x, y)] of the leg tips: far points of the figure, measured inside it from the middle of the body, that lie
    in the lower part of the figure."""
    op = frame[..., 3] > 0
    ys, xs = np.nonzero(op)
    if belly is None:
        belly = int(ys.min() + (ys.max() - ys.min()) * 0.62)
    # the middle of the body: the opaque pixel deepest inside the figure
    depth = np.zeros(op.shape, int)
    cur = op.copy()
    while cur.any():
        depth += cur
        p = np.pad(cur, 1)
        cur = cur & p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]
    cy, cx = np.unravel_index(depth.argmax(), depth.shape)
    dist = np.full(op.shape, -1)
    dist[cy, cx] = 0
    q = deque([(cy, cx)])
    while q:
        y, x = q.popleft()
        for yy in range(max(0, y - 1), min(64, y + 2)):
            for xx in range(max(0, x - 1), min(64, x + 2)):
                if op[yy, xx] and dist[yy, xx] < 0:
                    dist[yy, xx] = dist[y, x] + 1
                    q.append((yy, xx))
    out = []
    R = 4
    for y, x in zip(ys, xs):
        if y < belly or y < cy + 12:                                 # tail tips, ears and the muzzle are not legs
            continue
        win = dist[max(0, y - R):y + R + 1, max(0, x - R):x + R + 1]
        if dist[y, x] == win.max() and dist[y, x] >= 8:
            if not any(abs(x - ox) <= R and abs(y - oy) <= R for ox, oy in out):
                out.append((int(x), int(y)))
    return sorted(out), (int(cx), int(cy))


def table(frames):
    """follow the tips through the eight steps; returns (rows, jumps, lines). rows[k] = [(x, y) or None] per leg,
    given from the middle of the body in step k."""
    found = [tips(frames[k]) for k in range(1, 9)]
    legs = [[p] for p in found[0][0]]
    for k in range(1, 8):
        now = list(found[k][0])
        for leg in legs:
            last = next((p for p in reversed(leg) if p), None)
            best = min(now, key=lambda p: abs(p[0] - last[0]) + abs(p[1] - last[1]), default=None) if last else None
            if best and abs(best[0] - last[0]) + abs(best[1] - last[1]) <= 14:
                leg.append(best)
                now.remove(best)
            else:
                leg.append(None)
        for p in now:
            legs.append([None] * k + [p])
    lines, worst = [], 0
    lines.append("  leg  " + "".join(f"  step {k}  " for k in range(1, 9)) + "  jumps from step to step (8 to 1 last)")
    for i, leg in enumerate(legs):
        if sum(1 for p in leg if p) < 4:
            continue
        cells, js = [], []
        for k in range(8):
            p = leg[k]
            cells.append(f"({p[0] - found[k][1][0]:+3d},{p[1] - found[k][1][1]:+3d}) " if p else "   --    ")
            a, b = leg[k], leg[(k + 1) % 8]
            if a and b:
                j = max(abs(b[0] - a[0]), abs(b[1] - a[1]))
                js.append(j)
        worst = max([worst] + js)
        lines.append(f"  {chr(65 + i)}    " + " ".join(cells) + "  " + " ".join(str(j) for j in js))
    lines.append(f"LARGEST JUMP of any leg tip: {worst} px")
    return legs, found, worst, lines


def main(argv):
    if not argv:
        print(__doc__)
        return 1
    view, picture = "E", None
    if "--view" in argv:
        view = argv[argv.index("--view") + 1]
    if "--picture" in argv:
        picture = argv[argv.index("--picture") + 1]
    frames = load(argv[0], view)
    legs, found, worst, lines = table(frames)
    print("\n".join(lines))
    if picture:
        Z = 6
        im = Image.new("RGB", (8 * (64 * Z + 4), 64 * Z), (128, 128, 128))
        d = ImageDraw.Draw(im)
        for k in range(8):
            c = Image.new("RGBA", (64, 64), (128, 128, 128, 255))
            c.alpha_composite(Image.fromarray(frames[k + 1]))
            im.paste(c.resize((64 * Z, 64 * Z), Image.NEAREST).convert("RGB"), (k * (64 * Z + 4), 0))
            for i, leg in enumerate(legs):
                if leg[k]:
                    x, y = leg[k]
                    d.text((k * (64 * Z + 4) + x * Z, y * Z - 14), chr(65 + i), fill=(255, 255, 0))
        Path(picture).parent.mkdir(parents=True, exist_ok=True)
        im.save(picture)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
