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


def form(a, pts, widths, cap=4, dark=0, edge=1, plain=False):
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
            i -= ((x * 3 + y * 5) // 7) % 2 if 1 < i < 4 and not plain else 0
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


def tip(a, at, r, tones):
    """recolour a form's end pale (the brush's tip, the muzzle)"""
    for y in range(64):
        for x in range(64):
            d = (x - at[0]) ** 2 + (y - at[1]) ** 2
            if a[y, x, 3] and d <= r * r and tuple(int(v) for v in a[y, x, :3]) in FOX[2:]:
                a[y, x] = (*FOX[tones[0] if d <= r * r * 0.4 else tones[1]], 255)


def fresh(south):
    """south or north drawn from nothing in the fox's blues (the lead, 2026-12-27, after the turned pictures read
    as a fish), on the stance of Tibia's own fox in these views, measured and not traced: the tail a brush standing
    straight behind, a slim body running down the screen at a slant, four short dark legs at its right side all
    pointing down the screen, and at the end the head seen full on: two ears, the face, the muzzle. Head first."""
    a = np.zeros((64, 64, 4), np.uint8)
    if south:
        tail, trunk = [(48, 25), (52, 18), (53, 10)], [(46, 28), (42, 36), (37, 43)]
        legs = [[(55, 26), (58, 31), (58, 37)], [(50, 31), (52, 36), (52, 43)], [(47, 40), (50, 45), (50, 51)], [(42, 45), (44, 50), (44, 57)]]
        hx, hy = 31, 49
    else:
        tail, trunk = [(48, 46), (53, 53), (54, 61)], [(37, 29), (42, 37), (46, 43)]
        legs = [[(47, 26), (51, 30), (51, 36)], [(42, 30), (45, 35), (45, 42)], [(55, 39), (58, 44), (58, 50)], [(50, 43), (52, 48), (52, 55)]]
        hx, hy = 31, 24
    form(a, tail, [1.9, 4.8, 3.2], plain=True)                                     # one brush of a tail, its tip pale
    tip(a, tail[-1], 7.5, (5, 4))
    for n, leg in enumerate(legs):                                     # four short firm legs, dark, each on a small paw
        form(a, leg, [2.0, 1.6, 1.5], cap=3, dark=1 if n % 2 == 0 else 0, edge=1, plain=True)   # the body's own blue, the far one of each pair a tone darker
        x, y = leg[-1]
        for dx, dy in ((-2, 1), (-1, 1), (0, 1), (1, 1), (-2, 2), (-1, 2), (0, 2)):
            a[y + dy, x + dx] = (*FOX[3 if dy == 1 else 1], 255)                    # a paw with pale toes
    form(a, trunk, [4.4, 4.3, 4.8], plain=True)                                    # a slim body
    for (x, y) in ((40, 33), (44, 27)) if south else ((39, 35), (43, 42)):   # two small shards on the back
        for k in range(3):
            a[y - k, x - 4 - k] = (*FOX[5], 255)
            a[y - k, x - 3 - k] = (*FOX[3], 255)
            if k < 2:
                a[y - k + 1, x - 3 - k] = (*FOX[1], 255)
    qx, qy = (40, 40) if south else (40, 33)                           # the light at its heart
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        a[qy + dy, qx + dx] = (*FOX[5], 255)
    a[qy, qx] = (*GLOW[2], 255)
    # ---- the head, full on
    for side in (-1, 1):                                               # two ears, tall and apart, pale inside from the front
        base0, base1, top = (hx + side * 2, hy - 3), (hx + side * 7, hy - 1), (hx + side * 7, hy - 11)
        tri(a, base0, base1, top, FOX[1] if not south else FOX[3], FOX[1])
        if south:
            tri(a, (hx + side * 4, hy - 3), (hx + side * 6, hy - 2), (hx + side * 6, hy - 8), FOX[5], FOX[4])
    form(a, [(hx - 2.2, hy - 1), (hx + 2.2, hy - 1)], [4.8, 4.8], cap=3 if not south else 4)
    form(a, [(hx, hy + 1), (hx, hy + 4)] if south else [(hx, hy - 2), (hx, hy - 4)], [4.6, 3.0], cap=3 if not south else 4)   # the face narrowing to a wedge, a fox's        # the skull, wide at the cheeks
    if south:
        form(a, [(hx, hy + 4), (hx, hy + 10)], [2.6, 1.3], edge=3)       # the muzzle, coming down toward us, pale
        tip(a, (hx, hy + 9), 5.5, (5, 4))
        for dx, dy in ((0, 11), (-1, 11), (0, 12)):
            a[hy + dy, hx + dx] = (*LINE, 255)                         # the nose
        for side in (-1, 1):                                           # the eyes, warm like the heart, under a dark brow
            ex = hx + side * 3 - (1 if side > 0 else 0)
            a[hy + 1, ex] = a[hy + 1, ex + 1] = (*GLOW[0], 255)
            a[hy, ex] = a[hy, ex + 1] = (*LINE, 255)
            a[hy + 2, ex + (1 if side < 0 else 0)] = (*FOX[1], 255)
        for side in (-1, 1):                                           # pale cheek tufts
            a[hy + 4, hx + side * 6] = a[hy + 3, hx + side * 7] = (*FOX[5], 255)
    else:
        form(a, [(hx, hy - 5), (hx, hy - 9)], [2.3, 1.3], edge=3)       # from behind: only the muzzle's pale end shows past the head
        tip(a, (hx, hy - 9), 4.0, (5, 4))
        a[hy - 11, hx] = a[hy - 11, hx - 1] = (*LINE, 255)
        for y in range(hy - 2, hy + 5):                                # the dark stripe down the back of the head and neck
            a[y, hx] = (*FOX[1], 255)
    op = a[..., 3] > 0
    pd = np.pad(op, 1)
    near = pd[:-2, 1:-1] | pd[2:, 1:-1] | pd[1:-1, :-2] | pd[1:-1, 2:]
    a[near & ~op] = (*LINE, 255)
    return a


def views():
    e = np.array(Image.open(EAST).convert("RGBA"))
    return {"E": e, "S": fresh(True), "W": np.ascontiguousarray(e[:, ::-1]), "N": fresh(False)}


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
