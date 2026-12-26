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
    rs = np.random.RandomState(1000 * "ESWN".index(view) + 37 * tick + step)
    full = FULL[view]
    n = len(full)
    if n > 4:                                                         # a short arc that travels from hand to hand
        i0 = (tick * 2) % (n - 3)
        path = full[i0:i0 + 5]
    else:
        path = list(full)
    path = [p if i in (0, len(path) - 1) else (p[0] + rs.randint(-1, 2), p[1] + rs.randint(-1, 2)) for i, p in enumerate(path)]
    V = P.SHADE[view]
    V["bolt"] = path
    try:
        a = P.shade(view, step)
    finally:
        V["bolt"] = full
    dx, dy = P.POS["shade", view, step]
    for x, y in (full[0], full[-1]):                                  # both gauntlets always glow
        dot(a, x + dx, y + dy, P.VIO[1])
    k = rs.randint(1, len(path) - 1) if len(path) > 2 else 0          # a fork jumps off the arc
    fx, fy = path[k][0] + dx, path[k][1] + dy
    for i in range(1, 4):
        fx, fy = fx + rs.randint(-1, 2), fy - 1 if tick % 2 else fy + 1
        dot(a, fx, fy, P.VIO[0] if i < 3 else P.VIO[2])
    for sp in EXTRA.get(view, []):
        if (tick + len(sp)) % 3 != 2:
            for i, (x, y) in enumerate(sp):
                dot(a, x + dx + rs.randint(0, 2), y + dy, P.VIO[0] if i != 1 else WHITE)
    cx, cy = V["collar"][0] + dx, V["collar"][1] + dy
    hy = V["helm"][1] + dy
    m = -1 if V["flip"] else 1
    h = FLARE[tick % 8]
    before = a.copy()
    for pts, w0 in (([(cx, cy), (cx - m * (1 + tick % 2), cy - 3 - h // 2)], 3.0),
                    ([(cx - 2 * m, cy), (cx - m * (4 + h % 3), cy - 2 - h // 3)], 2.2),
                    ([(cx + 2 * m, cy - 1), (cx + m * (3 + (h + 1) % 3), cy - 3 - h // 2)], 2.0)):
        spike(a, pts, w0, 1.0, (P.VIO[0], P.VIO[1], P.VIO[3]))
    top = int(hy + 7)                                                 # the fire stays under the helm
    a[:top] = before[:top]
    dot(a, cx, cy - 1 - (tick % 3), WHITE)
    # a white pulse runs from the collar down to the hands
    way = [(cx, cy)] + [(p[0] + dx, p[1] + dy) for p in path]
    t = (tick % 8) / 7.0 * (len(way) - 1)
    i = min(len(way) - 2, int(t))
    px = round(way[i][0] + (way[i + 1][0] - way[i][0]) * (t - i))
    py = round(way[i][1] + (way[i + 1][1] - way[i][1]) * (t - i))
    for ex, ey in ((0, 0), (1, 0), (0, 1), (-1, 0), (0, -1)):
        dot(a, px + ex, py + ey, WHITE if (ex, ey) == (0, 0) else P.VIO[0])
    return a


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
    d.text((16, 8), "The Iron Shade standing still: eight frames of lightning and collar fire", fill="white", font=font(19))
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
