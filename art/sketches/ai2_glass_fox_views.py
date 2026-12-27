#!/usr/bin/env python3
"""AI2, the Glass Fox's other three standing views, from the east picture Jay approved (2026-12-27: "approve").
Built the way Tibia builds a four-legged animal (art/CLAUDE.md, the diagonal rule): west is east turned round,
south is east turned about the diagonal and north is west turned the same way, as Tibia's own fox is. East is the
approved file itself, untouched.

  python art/sketches/ai2_glass_fox_views.py  # -> .local/review/season2/glass_fox/views/{frames/*_0.png, sample.png}
(the sample holds Tibia's fox and stays local)"""
from __future__ import annotations

import contextlib
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "art" / "workbench"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
EAST = ROOT / ".local" / "review" / "season2" / "glass_fox" / "stand" / "E_0.png"
OUT = ROOT / ".local" / "review" / "season2" / "glass_fox" / "views"


FOX = [(22, 44, 92), (44, 84, 140), (80, 128, 184), (132, 178, 220), (196, 226, 244), (226, 242, 252)]
GLOW = [(255, 196, 96), (255, 232, 160), (255, 252, 230)]
LINE = (10, 16, 34)


def shear(a, k, m):
    """whole-pixel shears on a wide canvas, so every pixel stays a pixel: each column slid down by k per column to
    the right, then each row slid sideways by m per row; the body then runs down the screen at a slant as Tibia's"""
    big = np.zeros((128, 128, 4), np.uint8)
    for x in range(64):
        dy = int(round(k * x))
        big[32 + dy:96 + dy, 32 + x] = a[:, x]
    out = np.zeros_like(big)
    for y in range(128):
        dx = int(round(m * (y - 64)))
        if dx >= 0:
            out[y, dx:] = big[y, :128 - dx]
        else:
            out[y, :dx] = big[y, -dx:]
    return out


def form(a, pts, widths, cap=4, dark=0, edge=1):
    """a rounded crystal form through the points: each pixel shaded by where it lies across the form (lit from the
    upper left), whichever way the form runs; its own deep-blue edge"""
    samples = []
    for (x0, y0), (x1, y1), w0, w1 in zip(pts, pts[1:], widths, widths[1:]):
        n = int(max(abs(x1 - x0), abs(y1 - y0)) * 3) + 1
        samples += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, w0 + (w1 - w0) * i / n) for i in range(n + 1)]
    t = np.full(a.shape[:2], -1)
    for y in range(a.shape[0]):
        for x in range(a.shape[1]):
            best = min(samples, key=lambda q: ((x + .5 - q[0]) ** 2 + (y + .5 - q[1]) ** 2) / (q[2] * q[2]))
            cx, cy, w = best
            if (x + .5 - cx) ** 2 + (y + .5 - cy) ** 2 > w * w:
                continue
            v = ((x + .5 - cx) * 0.55 + (y + .5 - cy) * 0.85) / w
            i = 4 if v < -0.5 else 3 if v < -0.05 else 2 if v < 0.5 else 1
            i -= ((x * 3 + y * 5) // 7) % 2 if 1 < i < 4 else 0
            t[y, x] = max(0, min(i, cap) - dark)
    op = t >= 0
    pd = np.pad(op, 1)
    inner = pd[:-2, 1:-1] & pd[2:, 1:-1] & pd[1:-1, :-2] & pd[1:-1, 2:]
    for y, x in zip(*np.nonzero(op)):
        a[y, x] = (*FOX[t[y, x] if inner[y, x] else min(edge, t[y, x])], 255)


def tri(a, base0, base1, tip, lit, dark):
    """a small cut crystal (an ear): lit on the side the light comes from"""
    (x0, y0), (x1, y1), (x2, y2) = base0, base1, tip
    d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
    for y in range(int(min(y0, y1, y2)), int(max(y0, y1, y2)) + 1):
        for x in range(int(min(x0, x1, x2)), int(max(x0, x1, x2)) + 1):
            u = ((y1 - y2) * (x - x2) + (x2 - x1) * (y - y2)) / d
            v = ((y2 - y0) * (x - x2) + (x0 - x2) * (y - y2)) / d
            if u >= -0.05 and v >= -0.05 and u + v <= 1.05:
                a[y, x] = (*(lit if u >= v else dark), 255)


# where things are in the approved east picture
HIPS = {"hind_far": (29, 48), "hind_near": (24, 48), "fore_far": (49, 48), "fore_near": (44, 48)}
NECK = (48, 40)


def turned(e, south):
    """south or north: the approved east picture's own trunk, tail, shards and heart (legs taken off), turned about the diagonal and slanted as Tibia's fox runs; then, by hand, four short firm legs
    out to the right as Tibia's fox has them, each ending in a pale paw"""
    src = e.copy()
    src[51:, :60] = 0                                                  # the legs come off below the belly
    for x in range(60):
        if src[50, x, 3]:
            src[50, x] = (*LINE, 255)
    if not south:
        src = np.ascontiguousarray(src[:, ::-1])
    k, m = (0.4, -0.25) if south else (0.0, 0.3)
    body = shear(np.ascontiguousarray(src.transpose(1, 0, 2)), k, m)
    marks = {}
    for name, (x, y) in {**HIPS, "neck": NECK, "heart": (46, 44)}.items():
        mk = np.zeros((64, 64, 4), np.uint8)
        mk[x if south else 63 - x, y] = 255                            # turned: (x, y) -> row x, column y
        ys, xs = np.nonzero(shear(mk, k, m)[..., 3])
        marks[name] = (int(xs[0]), int(ys[0]))
    a = np.zeros_like(body)
    step = ((4, 1), (7, 6)) if south else ((4, -1), (8, 3))
    for name in HIPS:                                                  # the legs first, so the trunk lies over their tops
        x, y = marks[name]
        far = name.endswith("far")
        # dark, thin and short, bent once, close under the body as Tibia's fox carries them (pale wide ones read as fins)
        form(a, [(x - 2, y), (x + step[0][0], y + step[0][1]), (x + step[1][0], y + step[1][1])], [1.6, 1.25, 1.1], cap=2, dark=1 if far else 0, edge=0)
        ex, ey = x + step[1][0], y + step[1][1]
        for dx, dy in ((0, 0), (0, 1), (-1, 1)) if south else ((0, 0), (1, 0), (1, -1)):   # a small dark paw, turned the way it walks
            a[ey + dy, ex + dx] = (*FOX[0], 255)
    mb = body[..., 3] > 0
    a[mb] = body[mb]
    op = a[..., 3] > 0
    pd = np.pad(op, 1)
    near = pd[:-2, 1:-1] | pd[2:, 1:-1] | pd[1:-1, :-2] | pd[1:-1, 2:]
    a[near & ~op] = (*LINE, 255)
    ys, xs = np.nonzero(a[..., 3])
    h, w = ys.max() - ys.min() + 1, xs.max() - xs.min() + 1
    assert h <= 64 and w <= 64, (h, w)
    res = np.zeros((64, 64, 4), np.uint8)
    res[64 - h:, 63 - w:63] = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return res


def views():
    e = np.array(Image.open(EAST).convert("RGBA"))
    return {"E": e, "S": turned(e, True), "W": np.ascontiguousarray(e[:, ::-1]), "N": turned(e, False)}


def main():
    fr = views()
    (OUT / "frames").mkdir(parents=True, exist_ok=True)
    for d, f in fr.items():
        Image.fromarray(f).save(OUT / "frames" / f"{d}_0.png")
    with contextlib.redirect_stdout(io.StringIO()):
        import construct as C
        fx = {d: np.array(C._canvas([C.tibia_look(1029).frames[d][0]], 64)[0]) for d in "ESWN"}
    Z = 5
    im = Image.new("RGBA", (16 + 4 * (64 * Z + 8), 30 + 70 + 2 * (64 * Z + 22)), (128, 128, 128, 255))
    dr = ImageDraw.Draw(im)
    dr.text((12, 6), "The Glass Fox standing: east (approved), south, west, north. Game size first, then enlarged; Tibia's fox below.", fill=(255, 255, 255))
    for i, d in enumerate("ESWN"):
        x = 12 + i * (64 * Z + 8)
        im.alpha_composite(Image.fromarray(fr[d]), (x, 26))
        dr.text((x + 70, 50), {"E": "east (approved, untouched)", "S": "south", "W": "west", "N": "north"}[d], fill=(255, 255, 255))
        im.alpha_composite(Image.fromarray(fr[d]).resize((64 * Z, 64 * Z), Image.NEAREST), (x, 96))
        im.alpha_composite(Image.fromarray(fx[d]).resize((64 * Z, 64 * Z), Image.NEAREST), (x, 96 + 64 * Z + 20))
    im.convert("RGB").save(OUT / "sample.png")
    print(OUT / "sample.png")


if __name__ == "__main__":
    main()
