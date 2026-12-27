#!/usr/bin/env python3
"""AI2, the Heron King stood over his feet (Jay, 2026-12-27: "looks good art wise but its turned weird. i approve the
artwork"). The drawing is kept pixel for pixel; what changes is how he stands. Before, the body sloped down to a tail
on the ground and both legs were thrown far forward, so he looked as if he were sliding or sitting back. Now the body
lies nearly level as Tibia's flamingo's does facing east (the tail lifted ten rows by sliding the body's columns, no
pixel redrawn), and two thin wader's legs come down under the body to feet a little ahead of it, the far one darker.

  python art/sketches/ai2_heron_stand.py     # -> .local/review/season2/heron_king/stand/{E_0.png, sample.png, pair.png}
(the sample holds Tibia's flamingo and stays local)"""
from __future__ import annotations

import contextlib
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "art" / "workbench"))
SRC = ROOT / ".local" / "review" / "season2" / "heron_king" / "shade" / "E_0.png"
OUT = ROOT / ".local" / "review" / "season2" / "heron_king" / "stand"
LEG = [(120, 84, 22), (176, 128, 36), (222, 170, 60)]
FAR = [(84, 60, 18), (124, 90, 26), (156, 116, 40)]
LINE = (16, 18, 26)


def golden(p):
    return int(p[0]) > int(p[2]) + 40


def band(a, pts, tones, w=3):
    """a thin leg through the points: w pixels wide, its light on the left edge, its shade on the right"""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = int(max(abs(x1 - x0), abs(y1 - y0))) * 2 + 1
        for k in range(n + 1):
            x, y = x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n
            for i in range(w):
                a[int(round(y)), int(round(x)) + i] = (*tones[2 if i == 0 else 0 if i == w - 1 else 1], 255)


def foot(a, x, y, tones):
    """three toes forward and one back, flat on the ground"""
    for dx, dy, t in ((-2, 0, 0), (-1, 0, 1), (0, 0, 1), (1, 0, 2), (2, 0, 2), (3, 0, 1), (4, 0, 1), (3, 1, 0), (4, 1, 0),
                      (1, 1, 1), (2, 1, 0), (2, -1, 1), (3, -1, 2), (4, -1, 1)):
        a[y + dy, x + dx] = (*tones[t], 255)


def stand():
    f = np.array(Image.open(SRC).convert("RGBA"))
    out = np.zeros_like(f)
    legs = np.zeros(f.shape[:2], bool)
    for y in range(47, 64):
        for x in range(33, 64):
            if f[y, x, 3] and golden(f[y, x]):
                legs[y, x] = True
    for y in range(64):
        for x in range(64):
            if not f[y, x, 3] or legs[y, x]:
                continue
            dy = -int(round(max(0, 44 - x) * 0.32)) if y >= 34 and x < 44 else 0     # the body's columns slide up toward the tail
            out[y + dy, x] = f[y, x]
    out[47:, 50:] = 0                                               # a dark pixel of the old legs' edge was left out there
    body = out[..., 3] > 0
    new = np.zeros_like(f)
    band(new, [(40, 49), (43, 55), (42, 60)], FAR)                  # the far leg, behind
    foot(new, 43, 61, FAR)
    m = new[..., 3] > 0
    out[m & ~body] = new[m & ~body]
    new = np.zeros_like(f)
    band(new, [(35, 49), (38, 56), (37, 61)], LEG)                  # the near leg
    foot(new, 38, 62, LEG)
    m = new[..., 3] > 0
    out[m & ~body] = new[m & ~body]
    op = out[..., 3] > 0                                            # the body's lower edge closed where the old legs left it open
    for y in range(40, 56):
        for x in range(20, 50):
            if body[y, x] and not golden(out[y, x]) and not op[y + 1, x] and sum(out[y, x, :3].astype(int)) > 150:
                out[y, x] = (*LINE, 255)
    return out, f


def grey(a, z, box=None):
    c = Image.new("RGBA", (64, 64), (128, 128, 128, 255))
    c.alpha_composite(Image.fromarray(a))
    if box:
        c = c.crop(box)
    return c.resize((c.width * z, c.height * z), Image.NEAREST)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    new, old = stand()
    Image.fromarray(new).save(OUT / "E_0.png")
    with contextlib.redirect_stdout(io.StringIO()):
        import construct as C
        fl = C._canvas([C.tibia_look(212).frames["E"][0]], 64)[0]
    cells = [("BEFORE", old), ("NEW: stood over his feet", new), ("Tibia's flamingo, facing east", fl)]
    Z = 6
    im = Image.new("RGBA", (12 + 3 * (64 * Z + 10), 100 + 64 * Z), (128, 128, 128, 255))
    d = ImageDraw.Draw(im)
    d.text((12, 6), "The Heron King, facing east. Game size first, then enlarged.", fill=(255, 255, 255))
    for i, (label, c) in enumerate(cells):
        x = 12 + i * (64 * Z + 10)
        im.alpha_composite(grey(c, 1), (x, 22))
        d.text((x + 72, 50), label, fill=(255, 255, 255))
        im.alpha_composite(grey(c, Z), (x, 92))
    im.convert("RGB").save(OUT / "sample.png")
    pair = Image.new("RGB", (2 * 64 * Z + 40, 64 * Z + 40), (128, 128, 128))
    dd = ImageDraw.Draw(pair)
    for i, (lab, c) in enumerate((("A", fl), ("B", new))):
        pair.paste(grey(c, Z).convert("RGB"), (10 + i * (64 * Z + 20), 30))
        dd.text((14 + i * (64 * Z + 20), 8), lab, fill=(255, 255, 255))
    pair.save(OUT / "pair.png")
    print(OUT / "sample.png")


if __name__ == "__main__":
    main()
