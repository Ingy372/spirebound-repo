#!/usr/bin/env python3
"""HL9: the Mesa Wyrmling's body, made the way Sunscale's is (the lead, 2026-12-26): the living animal's own east
picture (art/output/mesa_wyrmling/frames/E_0.png) rolled onto its back in one piece, so every part stays joined as
it was alive. Legs in the air and drawn short (they point at the viewer), belly up, head on its frill, the eye
shut, on an uneven pool of blood seen from straight above, most of it under the body. ONE picture, the fresh body.

  python art/sketches/hl9_wyrmling_fallen.py      # -> .local/review/hl9/wyrmling_fallen/{stage1.png, sample.png}
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
LIVE = ROOT / "art" / "output" / "mesa_wyrmling" / "frames" / "E_0.png"
OUT = ROOT / ".local" / "review" / "hl9" / "wyrmling_fallen"
LINE = (24, 14, 8)
BLOOD = [(70, 6, 6), (120, 12, 10), (164, 26, 18)]


def fallen():
    a = np.array(Image.open(LIVE).convert("RGBA"))
    out = np.zeros_like(a)
    Y, X = np.mgrid[0:64, 0:64]
    pool = np.zeros((64, 64), bool)
    for cx, cy, r in ((36, 59, 4.6), (43, 60, 3.2), (29, 58, 3.0), (50, 58, 3.6), (55, 56, 2.0), (23, 59, 1.8), (39, 62, 1.8)):
        pool |= (X - cx) ** 2 + (Y - cy) ** 2 <= r * r
    inner = np.zeros((64, 64), bool)
    for cx, cy, r in ((36, 59, 3.0), (50, 58, 2.2), (43, 60, 1.8)):
        inner |= (X - cx) ** 2 + (Y - cy) ** 2 <= r * r
    out[pool] = (*BLOOD[0], 255)
    out[pool & inner] = (*BLOOD[1], 255)
    rows = [62, 61, 59, 57] + list(range(56, 30, -1))                 # the feet and claws, short shanks, then the body turned over
    top = 59 - len(rows) + 1
    for i, y in enumerate(rows):
        m = a[y, :, 3] > 0
        out[top + i][m] = a[y][m]
    c = out[..., :3].astype(int)
    eye = (out[..., 3] > 0) & ~pool & (X >= 48) & (c.sum(axis=2) < 3 * 60)
    for x, y, i in ((34, 40, 0), (35, 40, 1), (36, 41, 2), (37, 41, 1), (38, 42, 0), (36, 42, 0)):
        if out[y, x, 3]:
            out[y, x] = (*BLOOD[i], 255)                               # the wound on the belly
    for x, y in ((52, 54), (53, 55), (51, 55)):
        if out[y, x, 3] and not pool[y, x]:
            out[y, x] = (*BLOOD[2], 255)                               # blood at the jaw
    del eye
    out[43, 55] = out[43, 54]                                         # the eye shut: its glint gone, a short dark line
    out[43, 56] = out[43, 57]
    for x in range(54, 58):
        out[42, x] = (*LINE, 255)
    return out, a


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    f, live = fallen()
    Image.fromarray(f).save(OUT / "stage1.png")
    im = Image.new("RGBA", (12 + 2 * 400, 500), (128, 128, 128, 255))
    d = ImageDraw.Draw(im)
    d.text((12, 6), "The Mesa Wyrmling's body, on its back. Game size first, then enlarged.", fill=(255, 255, 255))
    for i, (label, c) in enumerate((("NEW: the Wyrmling's body (fresh)", f), ("the Mesa Wyrmling alive", live))):
        im.alpha_composite(Image.fromarray(c), (12 + i * 400, 24))
        d.text((84 + i * 400, 50), label, fill=(255, 255, 255))
        im.alpha_composite(Image.fromarray(c).resize((384, 384), Image.NEAREST), (12 + i * 400, 100))
    im.convert("RGB").save(OUT / "sample.png")
    print(OUT / "sample.png")


if __name__ == "__main__":
    main()
