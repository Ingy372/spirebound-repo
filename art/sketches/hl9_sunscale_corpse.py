#!/usr/bin/env python3
"""HL9: a corpse for Sunscale (look 2367), which still leaves a dead human's body. No Tibia corpse is gold and winged,
so this one is made from our own approved Sunscale: sunk flat onto its belly, its wings fallen, the colours dulled a step, the eye shut, a dark pool beneath. ONE picture; decay stages follow Jay's yes.

  python art/sketches/hl9_sunscale_corpse.py      # -> .local/review/hl9/sunscale_corpse/sheet.png
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "art" / "sketches"))
OUT = ROOT / ".local" / "review" / "hl9" / "sunscale_corpse"
LINE = (26, 16, 12)


def corpse():
    live = Image.open(ROOT / "art" / "output" / "sunscale" / "frames" / "E_0.png").convert("RGBA")
    box = live.getbbox()
    body = live.crop(box).rotate(7, Image.NEAREST, expand=True)   # sunk forward onto its chest
    w, h = body.size
    body = body.resize((w, max(8, int(h * 0.58))), Image.NEAREST)                                   # slumped flat
    body = body.crop(body.getbbox())
    if body.size[0] > 62:
        body = body.crop(((body.size[0] - 62) // 2, 0, (body.size[0] - 62) // 2 + 62, body.size[1]))
    if body.size[1] > 50:
        body = body.crop((0, body.size[1] - 50, body.size[0], body.size[1]))
    a = np.zeros((64, 64, 4), np.uint8)
    bw, bh = body.size
    ox, oy = (64 - bw) // 2, 60 - bh
    b = np.array(body)
    yy, xx = np.mgrid[0:64, 0:64]
    pool = ((xx - 32) / 22.0) ** 2 + ((yy - 55) / 6.5) ** 2 <= 1.0                                   # the pool it lies in
    a[pool] = (92, 20, 18, 255)
    a[pool & (((xx - 30) / 15.0) ** 2 + ((yy - 55) / 4.0) ** 2 <= 1.0)] = (122, 28, 24, 255)
    sub = a[oy:oy + bh, ox:ox + bw]
    m = b[..., 3] > 0
    c = b[..., :3].astype(float)
    grey = c.mean(2, keepdims=True)
    c = (c * 0.78 + grey * 0.22) * 0.86                                                             # the gold gone dull
    sub[m, :3] = np.clip(c[m], 0, 255).astype(np.uint8)
    sub[m, 3] = 255
    lum = a[..., :3].astype(int).sum(2)
    bright = (a[..., 3] > 0) & ~pool & (lum > 600)                                                   # the eye's glint: shut
    a[bright, :3] = (60, 40, 30)
    op = a[..., 3] > 0
    pd = np.pad(op, 1)
    near = pd[:-2, 1:-1] | pd[2:, 1:-1] | pd[1:-1, :-2] | pd[1:-1, 2:]
    a[near & ~op] = (*LINE, 255)
    return a, np.array(live)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    f, live = corpse()
    Image.fromarray(f).save(OUT / "corpse.png")
    im = Image.new("RGBA", (760, 420), (50, 50, 54, 255))
    d = ImageDraw.Draw(im)
    from pl4_cousins_finish import font
    from pl4_drowned_east import cell
    d.text((16, 8), "Sunscale's body", fill="white", font=font(19))
    d.text((16, 40), "GAME SIZE: alive, dead", fill="white", font=font(12))
    im.alpha_composite(cell(live, 1), (16, 58))
    im.alpha_composite(cell(f, 1), (90, 58))
    d.text((200, 40), "enlarged", fill="white", font=font(12))
    im.alpha_composite(cell(f, 5), (200, 58))
    im.convert("RGB").save(OUT / "sheet.png")
    print(OUT / "sheet.png")


if __name__ == "__main__":
    main()
