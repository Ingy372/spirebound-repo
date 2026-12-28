#!/usr/bin/env python3
"""The silly skins' drawing kit (Spire Shop, SH5; brief docs/design/shop-art-night-brief-2026-12-27.md).

Every pixel is ours: a figure is described as shapes in its own upright space (u across, v down the body) and laid
onto the 64x64 square through the game's lean, the stance the approved Snowman Suit stands in (head up-left, feet
down-right; a turn of 35 degrees, so round things stay round). Nothing is read from Tibia's pictures.

  Fig()                 a frame under construction
  .ell/.box/.poly       a shaded shape (ramp dark to light; `group` names the part it belongs to, for the inner lines)
  .dot(u, v, colour)    one pixel placed by hand, in figure space
  .px(x, y, colour)     one pixel placed by hand, on the square
  .render()             -> 64x64 RGBA with inner part lines and a dark outline
  write(name, frames, ms, title, idea)   loop.gif (game size on grey and on dark ground, then 3x), sheet.png (6x),
                        frames/E_0_<i>.png, black.png (the outline filled black), and the checks' lines
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "art" / "shopskins" / "out"
GREY = (128, 128, 128, 255)
DARK = (44, 44, 50, 255)
LINE = (26, 18, 16)
import math
X0, Y0, LEAN = 27.0, 26.0, math.radians(35)      # the lean: the figure turned 35 degrees, head up-left, feet down-right; round stays round
CA, SA = math.cos(LEAN), math.sin(LEAN)


def to_xy(u, v):
    return X0 + u * CA + v * SA, Y0 - u * SA + v * CA


class Fig:
    def __init__(self, level=False):
        # level=True: a mount, which stands level on the square; figure space is then the square itself
        self.o = (0.0, 0.0, 1.0, 0.0) if level else (X0, Y0, CA, SA)
        self.k = 1.0
        self.shapes = []
        self.dots = []
        self.pixels = []

    def lean(self, degrees, about=(32.0, 40.0), move=(0.0, 0.0), scale=1.0):
        """a level mount turned onto Tibia's lean: rump low on the left, head high on the right, legs trailing down-right"""
        ca, sa = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
        cx, cy = about
        self.k = scale
        self.o = (cx - (cx * ca + cy * sa) * scale + move[0], cy - (-cx * sa + cy * ca) * scale + move[1], ca, sa)
        return self

    def _add(self, inside, box, ramp, group, col, flat):
        self.shapes.append(dict(inside=inside, box=box, ramp=ramp, group=group or f"g{len(self.shapes)}", col=col, flat=flat))

    def ell(self, cu, cv, ru, rv, ramp, group=None, col=None, flat=False):
        self._add(lambda u, v: ((u - cu) / ru) ** 2 + ((v - cv) / rv) ** 2 <= 1.0, (cu, cv, ru, rv), ramp, group, col, flat)

    def box(self, u0, v0, u1, v1, ramp, group=None, col=None, flat=False):
        self._add(lambda u, v: u0 <= u <= u1 and v0 <= v <= v1, ((u0 + u1) / 2, (v0 + v1) / 2, max(0.5, (u1 - u0) / 2), max(0.5, (v1 - v0) / 2)),
                  ramp, group, col, flat)

    def poly(self, pts, ramp, group=None, col=None, flat=False):
        us, vs = [p[0] for p in pts], [p[1] for p in pts]

        def inside(u, v):
            n, hit = len(pts), False
            for i in range(n):
                (a, b), (c, d) = pts[i], pts[(i + 1) % n]
                if (b > v) != (d > v) and u < (c - a) * (v - b) / (d - b) + a:
                    hit = not hit
            return hit
        self._add(inside, ((min(us) + max(us)) / 2, (min(vs) + max(vs)) / 2, max(0.5, (max(us) - min(us)) / 2), max(0.5, (max(vs) - min(vs)) / 2)),
                  ramp, group, col, flat)

    def dot(self, u, v, c):
        self.dots.append((u, v, c))

    def px(self, x, y, c):
        self.pixels.append((x, y, c))

    def render(self):
        a = np.zeros((64, 64, 4), np.uint8)
        grp = np.full((64, 64), -1)
        names = {}
        for y in range(64):
            for x in range(64):
                ox, oy, ca, sa = self.o
                dx, dy = (x + 0.5 - ox) / self.k, (y + 0.5 - oy) / self.k
                u, v = dx * ca - dy * sa, dx * sa + dy * ca
                for s in reversed(self.shapes):
                    if s["inside"](u, v):
                        cu, cv, ru, rv = s["box"]
                        t = 0.5 - 0.10 * (u - cu) / ru - 0.48 * (v - cv) / rv       # light from the upper left of the square
                        t = max(0.0, min(0.999, t))
                        if s["col"]:
                            c = s["col"](u, v, t)
                        elif s["flat"]:
                            c = s["ramp"][len(s["ramp"]) // 2]
                        else:
                            c = s["ramp"][int(t * len(s["ramp"]))]
                        a[y, x] = (*c, 255)
                        grp[y, x] = names.setdefault(s["group"], len(names))
                        break
        b = a.copy()                                                   # inner lines where two parts meet
        for y in range(63):
            for x in range(63):
                if a[y, x, 3] and ((a[y, x + 1, 3] and grp[y, x + 1] != grp[y, x]) or (a[y + 1, x, 3] and grp[y + 1, x] != grp[y, x])):
                    b[y, x, :3] = [int(v * 0.42) for v in a[y, x, :3]]
        a = b
        for u, v, c in self.dots:
            ox, oy, ca, sa = self.o
            x, y = ox + (u * ca + v * sa) * self.k, oy + (-u * sa + v * ca) * self.k
            if 0 <= int(x) < 64 and 0 <= int(y) < 64:
                a[int(y), int(x)] = (*c, 255)
        for x, y, c in self.pixels:
            if 0 <= x < 64 and 0 <= y < 64:
                a[y, x] = (*c, 255) if c else (0, 0, 0, 0)
        op = a[..., 3] > 0
        pd = np.pad(op, 1)
        for y, x in zip(*np.nonzero(~op)):
            if pd[y + 1, x] or pd[y + 1, x + 2] or pd[y, x + 1] or pd[y + 2, x + 1]:
                a[y, x] = (*LINE, 255)
        return a


def pieces(f):
    op = f[..., 3] > 0
    seen = np.zeros_like(op)
    n = 0
    for y, x in zip(*np.nonzero(op)):
        if seen[y, x]:
            continue
        n += 1
        st = [(y, x)]
        seen[y, x] = True
        while st:
            cy, cx = st.pop()
            for ny in (cy - 1, cy, cy + 1):
                for nx in (cx - 1, cx, cx + 1):
                    if 0 <= ny < 64 and 0 <= nx < 64 and op[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True
                        st.append((ny, nx))
    return n


def cell(f, z, ground):
    c = Image.new("RGBA", (64, 64), ground)
    c.alpha_composite(Image.fromarray(f))
    return c.resize((64 * z, 64 * z), Image.NEAREST)


def write(name, frames, ms, title):
    out = OUT / name
    (out / "frames").mkdir(parents=True, exist_ok=True)
    for i, f in enumerate(frames):
        Image.fromarray(f).save(out / "frames" / f"E_0_{i}.png")
    film = []
    for f in frames:
        im = Image.new("RGBA", (2 * 200 + 8, 22 + 68 + 196 + 4), GREY)
        ImageDraw.Draw(im).rectangle([204, 18, 408, 300], fill=DARK)
        ImageDraw.Draw(im).text((6, 4), title, fill=(255, 255, 255))
        for n, g in enumerate((GREY, DARK)):
            im.alpha_composite(cell(f, 1, g), (4 + n * 204 + 64, 22))
            im.alpha_composite(cell(f, 3, g), (4 + n * 204, 22 + 68))
        film.append(im.convert("RGB").quantize(colors=255, dither=Image.Dither.NONE))
    film[0].save(out / "loop.gif", save_all=True, append_images=film[1:], duration=ms, loop=0, disposal=1)
    Z = 6
    n = min(4, len(frames))
    pick = [frames[i * len(frames) // n] for i in range(n)]
    sheet = Image.new("RGB", (n * (64 * Z + 4) + 4, 64 * Z + 8), (128, 128, 128))
    for i, f in enumerate(pick):
        sheet.paste(cell(f, Z, GREY).convert("RGB"), (4 + i * (64 * Z + 4), 4))
    sheet.save(out / "sheet.png")
    blk = frames[0].copy()
    blk[blk[..., 3] > 0, :3] = 0
    Image.fromarray(np.array(cell(blk, 3, GREY))).save(out / "black.png")
    op = [f[..., 3] > 0 for f in frames]
    ch = [round(100 * ((frames[i] != frames[i - 1]).any(-1) & (op[i] | op[i - 1])).sum() / max(1, (op[i] | op[i - 1]).sum())) for i in range(len(frames))]
    edge = max(int(o[0].sum() + o[-1].sum() + o[:, 0].sum() + o[:, -1].sum()) for o in op)
    box = np.nonzero(op[0])
    print(f"{name}: {len(frames)} frames; pieces per frame {[pieces(f) for f in frames]}; share of the picture that changes into each frame, "
          f"the loop's own join first: {ch}; pixels on the square's edge, worst frame: {edge}; "
          f"stands in x {box[1].min()} to {box[1].max()}, y {box[0].min()} to {box[0].max()} (the Snowman Suit: x 22 to 60, y 27 to 63)")
    return out


if __name__ == "__main__":
    sys.exit(__doc__)
