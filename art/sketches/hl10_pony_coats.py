#!/usr/bin/env python3
"""HL10: the Grulla and the Red Dun coats of the Fell Pony, each as ONE picture facing east of the same animal (the
pony's shape and walk are approved; only the coat changes, the tack stays). Grulla: mouse-grey with dark legs, a dark
mane and tail. Red Dun: a warm red-tan coat with a deeper red mane, tail and legs. Nothing installed.

  python art/sketches/hl10_pony_coats.py      # -> .local/review/hl10/coats/
"""
from __future__ import annotations

import colorsys
import contextlib
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "art" / "workbench"))
sys.path.insert(0, str(ROOT / "art" / "sketches"))
OUT = ROOT / ".local" / "review" / "hl10" / "coats"
COATS = {
    "grulla": dict(coat=[(50, 48, 54), (80, 78, 84), (112, 110, 114), (144, 142, 144), (176, 174, 172), (204, 202, 198)],
                   hair=[(20, 18, 22), (40, 38, 44), (62, 60, 66)], points=2),
    "red_dun": dict(coat=[(92, 40, 22), (134, 64, 32), (174, 92, 48), (206, 124, 70), (230, 158, 98), (244, 190, 132)],
                    hair=[(64, 20, 12), (98, 34, 18), (132, 52, 26)], points=1),
}


def coat(a, name):
    C = COATS[name]
    a = a.copy()
    op = a[..., 3] > 0
    ys = np.nonzero(op.any(1))[0]
    legs_from = ys[0] + (ys[-1] - ys[0]) * 0.72                      # the legs' lower part carries the dark points
    kind = np.zeros(a.shape[:2], "U4")
    lum = np.zeros(a.shape[:2])
    for y, x in zip(*np.nonzero(op)):
        r, g, b = (int(v) for v in a[y, x, :3])
        h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        h *= 360
        lum[y, x] = 0.299 * r + 0.587 * g + 0.114 * b
        if lum[y, x] < 34:
            continue                                                 # the outline stays
        if 12 <= h <= 45 and s > 0.22 and v < 0.8:
            kind[y, x] = "coat"
        elif s < 0.3 and v < 0.5:
            kind[y, x] = "hair"                                      # mane, forelock and tail
    for k, ramp in (("coat", C["coat"]), ("hair", C["hair"])):
        m = kind == k
        if not m.any():
            continue
        p0, p1 = np.percentile(lum[m], 4), np.percentile(lum[m], 96)
        for y, x in zip(*np.nonzero(m)):
            t = min(1.0, max(0.0, (lum[y, x] - p0) / max(1.0, p1 - p0)))
            i = int(round(t * (len(ramp) - 1)))
            if k == "coat" and y >= legs_from:
                i = max(0, i - C["points"])
            a[y, x, :3] = ramp[i]
    return a


def main():
    with contextlib.redirect_stdout(io.StringIO()):
        import construct as C
        from pl4_cousins_finish import font
        base = np.array(C.load_look("ours:fell_pony_c").frames["E"][0])
    OUT.mkdir(parents=True, exist_ok=True)
    for name, title in (("grulla", "The Grulla Fell Pony"), ("red_dun", "The Red Dun Fell Pony")):
        f = coat(base, name)
        Image.fromarray(f).save(OUT / f"{name}_E_0.png")
        h, w = f.shape[:2]
        im = Image.new("RGBA", (40 + w * 2 + 30 + w * 6, 80 + h * 6), (50, 50, 54, 255))
        d = ImageDraw.Draw(im)
        d.text((16, 8), title + ", facing east (the Dun beside it at game size)", fill="white", font=font(19))
        d.text((16, 40), "GAME SIZE", fill="white", font=font(12))
        for j, g in enumerate((f, base)):
            bg = Image.new("RGBA", (w, h), (128, 128, 128, 255))
            bg.alpha_composite(Image.fromarray(g))
            im.alpha_composite(bg, (16 + j * (w + 6), 58))
        bg = Image.new("RGBA", (w, h), (128, 128, 128, 255))
        bg.alpha_composite(Image.fromarray(f))
        im.alpha_composite(bg.resize((w * 6, h * 6), Image.NEAREST), (40 + w * 2, 58))
        im.convert("RGB").save(OUT / f"{name}.png")
        print(OUT / f"{name}.png", f.shape)


def full(name):
    """After Jay's yes to the east picture: the same coat on every direction and every walk frame of the pony."""
    with contextlib.redirect_stdout(io.StringIO()):
        import construct as C
        look = C.load_look("ours:fell_pony_c")
    out = OUT / name / "frames"
    out.mkdir(parents=True, exist_ok=True)
    n = 0
    for d, frames in look.frames.items():
        for k, f in enumerate(frames):
            Image.fromarray(coat(np.array(f), name)).save(out / f"{d}_{k}.png")
            n += 1
    print(out, n, "frames")


if __name__ == "__main__":
    full(sys.argv[2]) if sys.argv[1:2] == ["full"] else main()
