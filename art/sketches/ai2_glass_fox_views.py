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
EAST = ROOT / ".local" / "review" / "season2" / "glass_fox" / "stand" / "E_0.png"
OUT = ROOT / ".local" / "review" / "season2" / "glass_fox" / "views"


def slant(a, k, m):
    """whole-pixel shears, so every pixel stays a pixel: each column slid down by k per column to the right (the
    legs, which lie level after the turn, then point down and outward as Tibia's do), then each row slid sideways
    by m per row (the body then runs down the screen at a slant, not bolt upright). Set back at the lower right."""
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
    ys, xs = np.nonzero(out[..., 3])
    h, w = ys.max() - ys.min() + 1, xs.max() - xs.min() + 1
    assert h <= 64 and w <= 64, (h, w)
    res = np.zeros_like(a)
    res[64 - h:, 64 - w - 1:63] = out[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return res


def views():
    e = np.array(Image.open(EAST).convert("RGBA"))
    w = np.ascontiguousarray(e[:, ::-1])
    turn = lambda a: np.ascontiguousarray(a.transpose(1, 0, 2))
    return {"E": e, "S": slant(turn(e), 0.4, -0.25), "W": w, "N": slant(turn(w), 0.0, 0.3)}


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
