#!/usr/bin/env python3
"""PL4, the Iron Shade made livelier (Jay, 2026-12-26: "this can look a touch cooler. animate the lighting and the neck
piece."). The figure is kept. The lightning now crawls: a different path every frame, a short arc that travels
between the gauntlets with a fork jumping off it, and a white pulse running from the collar to the hands; the purple
fire in the collar licks and flares; facing north there are three sparks, not one. Shown standing still (8 frames)
and walking (8 steps). Nothing installed.
The base (Tibia look 268) is read from the local client files when this runs; nothing made from it is committed.

  python art/sketches/pl4_shade_spark.py      # -> .local/review/pl4/shade_spark/
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "workbench"))
from pl4_cousins_finish import font, spike  # noqa: E402
from pl4_drowned_east import cell  # noqa: E402
import pl4_humans_walk as P  # noqa: E402

OUT = ROOT / ".local" / "review" / "pl4" / "shade_spark"
WHITE = (246, 238, 255)
FULL = {v: list(P.SHADE[v]["bolt"]) for v in P.SHADE}
EXTRA = {"N": [[(30, 42), (32, 40), (31, 38)], [(46, 40), (48, 38), (50, 39)]]}      # more sparks on his back view
FLARE = (0, 2, 4, 1, 3, 0, 2, 5)


def dot(a, x, y, c):
    if 1 <= x < 63 and 1 <= y < 63:
        a[y, x] = (*c, 255)


def shade(view, step, tick):
    """Third look (Jay, 2026-12-26: "the lighting moving around it is enough. you can make the neck be still. that
    looks strange. but if you could make the lightning around it orbit it, or move all around the body that would be
    cool."): the collar fire is one still flame; two arcs of lightning circle him, one round the chest and one round
    the thighs going the other way, passing in front of him on the near side and behind him on the far side."""
    rs = np.random.RandomState(1000 * "ESWN".index(view) + 37 * tick + step)
    full = FULL[view]
    V = P.SHADE[view]
    V["bolt"] = [full[0], full[0]]                                   # no bolt between the hands any more
    try:
        a = P.shade(view, step)
    finally:
        V["bolt"] = full
    dx, dy = P.POS["shade", view, step]
    for x, y in (full[0], full[-1]):                                  # both gauntlets glow
        dot(a, x + dx, y + dy, P.VIO[1])
    cx, cy = V["collar"][0] + dx, V["collar"][1] + dy                 # the collar fire: still
    hy = V["helm"][1] + dy
    m = -1 if V["flip"] else 1
    before = a.copy()
    for pts, w0 in (([(cx, cy), (cx - m, cy - 4)], 3.0), ([(cx - 2 * m, cy), (cx - m * 5, cy - 3)], 2.2),
                    ([(cx + 2 * m, cy - 1), (cx + m * 4, cy - 4)], 2.0)):
        spike(a, pts, w0, 1.0, (P.VIO[0], P.VIO[1], P.VIO[3]))
    top = int(hy + 7)                                                 # the fire stays under the helm
    a[:top] = before[:top]
    dot(a, cx, cy - 2, WHITE)
    body = a[..., 3] > 0
    ys, xs = np.nonzero(body)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    mx, w, h = (x0 + x1) / 2.0, x1 - x0, y1 - y0
    for ring, (fy, turn, phase) in enumerate(((0.40, 1, 0.0), (0.72, -1, 0.5))):
        oy = y0 + fy * h
        band = np.nonzero(body[int(oy) - 3:int(oy) + 4].any(0))[0]   # the body where this ring goes round it
        mx, rx, ry = (band.min() + band.max()) / 2.0, (band.max() - band.min()) / 2.0 + 3.0, 6.0 - ring
        head = turn * (tick / 8.0 + phase) * 2 * np.pi
        last = None
        for i in range(15, -1, -1):                                   # tail first, the white head last
            th = head - turn * i * 0.105
            x = mx + rx * np.cos(th)
            y = oy + ry * np.sin(th) + ((-1.6, 1.2, -0.6, 1.8)[i % 4] if i else 0) + rs.randint(-1, 2) * (i % 2)
            x, y = int(round(x)), int(round(y))
            near = np.sin(th) > -0.15                                 # the lower half of the ring is in front of him
            c = WHITE if i < 2 else P.VIO[1] if i < 9 else P.VIO[2]
            pts = [(x, y)] if last is None else spots(last, (x, y))
            last = (x, y)
            for qx, qy in pts:
                if 1 <= qx < 63 and 1 <= qy < 63 and (near or not body[qy, qx]):
                    a[qy, qx] = (*c, 255)
        hx, hyy = int(round(mx + rx * np.cos(head))), int(round(oy + ry * np.sin(head)))
        if np.sin(head) > -0.15 or not (0 <= hyy < 64 and 0 <= hx < 64 and body[hyy, hx]):
            for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1)):         # the head's glare
                if rs.randint(0, 3):
                    dot(a, hx + ex, hyy + ey, P.VIO[0])
            dot(a, hx, hyy, WHITE)
    return a


def spots(p, q):
    """every pixel on the straight line from p to q, so an arc has no gaps"""
    n = max(abs(q[0] - p[0]), abs(q[1] - p[1]), 1)
    return [(round(p[0] + (q[0] - p[0]) * k / n), round(p[1] + (q[1] - p[1]) * k / n)) for k in range(1, n + 1)]


def film(frames_of, path, z):
    import clearfilm
    pics = []
    for k in range(8):
        im = Image.new("RGBA", (4 * (44 * z + 4), 44 * z), (128, 128, 128, 255))
        for j, v in enumerate("ESWN"):
            im.alpha_composite(cell(frames_of(v, k), z).crop((20 * z, 20 * z, 64 * z, 64 * z)), (j * (44 * z + 4), 0))
        pics.append(np.array(im.convert("RGB")))
    clearfilm.save(pics * 3, str(path), 110)
    return pics


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    stand = {(v, k): shade(v, 0, k) for v in "ESWN" for k in range(8)}
    walk = {(v, k): shade(v, k + 1, k) for v in "ESWN" for k in range(8)}
    for name, fr in (("stand", stand), ("walk", walk)):
        (OUT / name).mkdir(exist_ok=True)
        for (v, k), f in fr.items():
            Image.fromarray(f).save(OUT / name / f"{v}_{k}.png")
        for z in (1, 4):
            film(lambda v, k: fr[v, k], OUT / f"{name}_{z}x.webp", z)
    im = Image.new("RGBA", (8 * 180 + 30, 4 * 180 + 150), (50, 50, 54, 255))
    d = ImageDraw.Draw(im)
    d.text((16, 8), "The Iron Shade standing still: eight frames, the lightning circling him, the collar still", fill="white", font=font(19))
    d.text((16, 40), "GAME SIZE (east, frames 1 to 8); below, enlarged: east, south, west, north", fill="white", font=font(12))
    for j, v in enumerate("ESWN"):
        for k in range(8):
            if j == 0:
                im.alpha_composite(cell(stand[v, k], 1).crop((20, 20, 64, 64)), (16 + k * 46, 58))
            im.alpha_composite(cell(stand[v, k], 4).crop((80, 80, 256, 256)), (16 + k * 180, 120 + j * 180))
    im.convert("RGB").save(OUT / "frames.png")
    print(OUT / "frames.png")


if __name__ == "__main__":
    main()
