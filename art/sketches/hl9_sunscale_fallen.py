#!/usr/bin/env python3
"""HL9: Sunscale's body, drawn again from the LIVING dragon (Jay, 2026-12-26: "that doesnt match how it looks when
it was alive does it? it doesnt have to be exact but i think the anatomy is wrong.").

He was right. Laid beside the living Sunscale (art/output/sunscale/frames/E_0.png), part by part, the old body had:
  head     alive: big and blunt, two white horns, an orange frill, tusks, a red eye   body: a long thin snout, none of it
  neck     alive: short and thick, hidden by the frill                                body: long and thin
  wings    alive: two jagged leaf-shaped orange wings standing off the back           body: two smooth round fans
  limbs    alive: four short thick legs with white claws                              body: thin lizard legs, no claws
  tail     alive: thick, curling up behind                                            body: thin and straight
  colours  alive: gold scales, cream belly, orange wings, white horns and claws       body: gold, but no cream, no white
So the body is no longer a new drawing of a different animal. It is the living dragon's own picture, fallen: the
same head, horns, frill, body, tail and claws, pixel for pixel, with the legs folded to half their length so the
belly lies on the ground, the head dropped onto the ground, both wings collapsed flat along the back, the eye
closed, and blood under the jaw and on the flank. One picture (the fresh body); the two later stages follow it
after Jay's yes.

  python art/sketches/hl9_sunscale_fallen.py      # -> art/output/sunscale/fallen/{stage1.png,fallen.png}
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
LIVE = ROOT / "art" / "output" / "sunscale" / "frames" / "E_0.png"
OUT = ROOT / "art" / "output" / "sunscale" / "fallen"
LINE = (24, 14, 8)
BLOOD = [(70, 6, 6), (120, 12, 10), (164, 26, 18)]
SINK = 5           # how far the body comes down when the legs fold
HEAD = 3           # how much further the head drops


def paste(dst, src):
    m = src[..., 3] > 0
    dst[m] = src[m]


def fallen():
    a = np.array(Image.open(LIVE).convert("RGBA"))
    out = np.zeros_like(a)
    # blood on the ground, under the jaw and chest (drawn first: everything lies on it)
    Y, X = np.mgrid[0:64, 0:64]
    pool = ((X - 50) / 11.0) ** 2 + ((Y - 60.5) / 2.6) ** 2 <= 1
    out[pool] = (*BLOOD[1], 255)
    out[pool & (((X - 50) / 11.0) ** 2 + ((Y - 60.5) / 2.6) ** 2 > 0.62)] = (*BLOOD[0], 255)
    # the legs, folded: rows 53 to 62 keep every second row, so the feet and claws stay and the shanks halve
    legs = np.zeros_like(a)
    src_rows = [53, 55, 57, 60, 61, 62]                    # thigh, shank, then the whole foot with its claws
    for i, y in enumerate(src_rows):
        legs[62 - len(src_rows) + 1 + i] = a[y]
    paste(out, legs)
    # the wings, collapsed flat along the back: rows 7 to 28 of columns 17 to 42 pressed into 9 rows, slid back a little
    wing = np.zeros_like(a)
    rows = np.linspace(7, 28, 9).round().astype(int)
    for i, y in enumerate(rows):
        wing[25 + SINK - 4 + i, 14:40] = a[y, 17:43]
    wing[25 + SINK - 4 + 8, :, :] = wing[25 + SINK - 4 + 8, :, :]       # its last row meets the back
    paste(out, wing)
    # the body, tail and neck: rows 29 to 52 come down as they are
    body = np.zeros_like(a)
    body[29 + SINK:53 + SINK, :44] = a[29:53, :44]
    paste(out, body)
    # the head: the same head, dropped onto the ground (a pixel more for every two columns over the neck)
    head = np.zeros_like(a)
    for x in range(44, 64):
        d = SINK + min(HEAD, (x - 43) // 2)
        col = a[29:53, x]
        head[29 + d:53 + d, x] = col
    paste(out, head)
    # the eye closed: its red is the dark line now
    c = out[..., :3].astype(int)
    red = (out[..., 3] > 0) & (c[..., 0] > 150) & (c[..., 1] < 90) & (c[..., 2] < 90) & (Y < 58)
    out[red] = (*LINE, 255)
    # a wound on the flank, and blood run from the jaw
    for x, y, i in ((27, 46, 0), (28, 46, 1), (29, 47, 2), (30, 47, 1), (31, 48, 1), (32, 48, 0), (29, 48, 0), (30, 49, 0)):
        if out[y, x, 3]:
            out[y, x] = (*BLOOD[i], 255)
    for x, y in ((52, 58), (53, 59), (51, 59)):
        if out[y, x, 3]:
            out[y, x] = (*BLOOD[2], 255)
    # an outline round whatever the moves left open
    op = out[..., 3] > 0
    pd = np.pad(op, 1)
    for y in range(64):
        for x in range(64):
            if op[y, x] and tuple(out[y, x, :3]) not in (BLOOD[0], BLOOD[1]):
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
    d.text((12, 6), "Sunscale's body, made from the living dragon's own parts. Game size first, then enlarged.", fill=(255, 255, 255))
    for i, (label, c) in enumerate((("Sunscale alive", live), ("NEW: Sunscale's body (fresh)", Image.fromarray(f)))):
        im.alpha_composite(c, (12 + i * 400, 24))
        d.text((84 + i * 400, 50), label, fill=(255, 255, 255))
        im.alpha_composite(c.resize((384, 384), Image.NEAREST), (12 + i * 400, 100))
    im.convert("RGB").save(OUT / "fallen.png")
    print(OUT / "fallen.png")


if __name__ == "__main__":
    main()
