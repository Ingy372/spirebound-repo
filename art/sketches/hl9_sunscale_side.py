#!/usr/bin/env python3
"""HL9: Sunscale's body, round 5. Jay on the last one: "it kinda looks like it still standing, just compressed. not
dead"; before that: "look at a tibian dead body, a hydra, hell hound, or dragon. make the corpse look similar."
Tibia's dead beasts lie on their side: the legs stick out along the ground, nothing stands up, the head lies flat.
So the living dragon's own parts (art/output/sunscale/frames/E_0.png) are laid down, not pressed down:
  legs    turned a quarter, lying along the ground toward the east, the far pair showing behind the near pair
  wing    hanging limp over the flank, its tips to the ground
  tail    fallen out of its curl, lying on the ground behind
  head    rolled over onto its horns, jaw up, eye shut, on the ground in its blood
ONE picture, the fresh body; the rotting stages follow his yes.

  python art/sketches/hl9_sunscale_side.py      # -> .local/review/hl9/sunscale_side/{stage1.png, sample.png}
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
LIVE = ROOT / "art" / "output" / "sunscale" / "frames" / "E_0.png"
OUT = ROOT / ".local" / "review" / "hl9" / "sunscale_side"
LINE = (24, 14, 8)
BLOOD = [(70, 6, 6), (120, 12, 10), (164, 26, 18)]
SINK = 8


def paste(dst, src, y, x):
    h, w = src.shape[:2]
    for yy in range(h):
        for xx in range(w):
            if src[yy, xx, 3] and 0 <= y + yy < 64 and 0 <= x + xx < 64:
                dst[y + yy, x + xx] = src[yy, xx]


def squash(piece, rows):
    idx = np.linspace(0, piece.shape[0] - 1, rows).round().astype(int)
    return piece[idx]


def fallen():
    a = np.array(Image.open(LIVE).convert("RGBA"))
    out = np.zeros_like(a)
    Y, X = np.mgrid[0:64, 0:64]
    # the blood: an uneven pool on the ground, seen from straight above, spreading from under the wounded flank and
    # the head; the body lies on most of it
    pool = np.zeros((64, 64), bool)
    for cx, cy, r in ((30, 59, 5.2), (37, 60, 3.6), (23, 58, 3.4), (44, 59, 3.0), (50, 58, 4.4), (56, 56, 2.6), (17, 60, 2.2), (33, 62, 2.4), (60, 59, 1.6), (12, 57, 1.4)):
        pool |= (X - cx) ** 2 + (Y - cy) ** 2 <= r * r
    inner = np.zeros((64, 64), bool)
    for cx, cy, r in ((30, 59, 3.6), (37, 60, 2.2), (50, 58, 2.8), (23, 58, 1.8)):
        inner |= (X - cx) ** 2 + (Y - cy) ** 2 <= r * r
    out[pool] = (*BLOOD[0], 255)
    out[pool & inner] = (*BLOOD[1], 255)
    # Second try (the first laid cut parts side by side and read as a heap): the whole dragon rolled onto its back
    # in one piece, so every part stays joined as it was alive. Legs in the air and drawn short (they point at the
    # viewer), belly up, the head on its horns with the jaw up, the wings crushed flat on the ground under it.
    rows = [62, 61, 59, 57, 55, 53] + list(range(52, 28, -1)) + [int(v) for v in np.linspace(28, 7, 7).round()]
    top = 59 - len(rows) + 1
    for i, y in enumerate(rows):
        m = a[y, :, 3] > 0
        out[top + i][m] = a[y][m]
    c = out[..., :3].astype(int)
    red = (out[..., 3] > 0) & (c[..., 0] > 150) & (c[..., 1] < 90) & (c[..., 2] < 90) & ~pool
    out[red] = (*LINE, 255)                                            # the eye shut
    for x, y, i in ((27, 40, 0), (28, 40, 1), (29, 41, 2), (30, 41, 1), (31, 42, 1), (32, 42, 0), (30, 43, 0)):
        if out[y, x, 3]:
            out[y, x] = (*BLOOD[i], 255)                               # the wound on the flank
    op = out[..., 3] > 0
    pd = np.pad(op, 1)
    for y in range(64):
        for x in range(64):
            if op[y, x] and tuple(int(v) for v in out[y, x, :3]) not in (BLOOD[0], BLOOD[1]):
                edge = not (pd[y, x + 1] and pd[y + 2, x + 1] and pd[y + 1, x] and pd[y + 1, x + 2])
                if edge and sum(int(v) for v in out[y, x, :3]) > 3 * 70:
                    out[y, x] = (*LINE, 255)
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    f = fallen()
    Image.fromarray(f).save(OUT / "stage1.png")
    live = Image.open(LIVE).convert("RGBA")
    im = Image.new("RGBA", (12 + 2 * 400, 500), (128, 128, 128, 255))
    d = ImageDraw.Draw(im)
    d.text((12, 6), "Sunscale's body, on its back. Game size first, then enlarged.", fill=(255, 255, 255))
    for i, (label, c) in enumerate((("NEW: Sunscale's body (fresh)", Image.fromarray(f)), ("Sunscale alive", live))):
        im.alpha_composite(c, (12 + i * 400, 24))
        d.text((84 + i * 400, 50), label, fill=(255, 255, 255))
        im.alpha_composite(c.resize((384, 384), Image.NEAREST), (12 + i * 400, 100))
    im.convert("RGB").save(OUT / "sample.png")
    print(OUT / "sample.png")


if __name__ == "__main__":
    main()
