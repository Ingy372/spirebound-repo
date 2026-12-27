#!/usr/bin/env python3
"""AI2, the Glass Fox standing (Jay, 2026-12-27: "why is it drawn sitting? is this a monster or is this a decoration
for a house?"). It is a monster, met in the Shard Fields at night, so it stands on four legs in the stance of Tibia's
fox (look 1029, facing east: back level, head carried forward, fore legs set forward and hind legs back, ready to
walk). Kept from the picture he saw: the head, ears and eye pixel for pixel, the six crystal blues and their shading
(light on top, a tone darker underneath, cut faces a tone apart, glints along the top), the warm light at its heart.
Drawn new: the level trunk, the four standing legs and the tail carried out behind.

  python art/sketches/ai2_glass_fox_stand.py    # -> .local/review/season2/glass_fox/stand/{E_0.png, sample.png, pair.png}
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
SRC = ROOT / ".local" / "review" / "season2" / "glass_fox" / "shade" / "E_0.png"
OUT = ROOT / ".local" / "review" / "season2" / "glass_fox" / "stand"
FOX = [(22, 44, 92), (44, 84, 140), (80, 128, 184), (132, 178, 220), (196, 226, 244), (226, 242, 252)]
GLOW = [(255, 196, 96), (255, 232, 160), (255, 252, 230)]
LINE = (10, 16, 34)
DOWN = 6       # the head is carried this many rows lower than when it sat


def limb(t, pts, widths, far=False):
    """a rounded crystal limb through the points, as tone numbers: light on top, a tone darker underneath, the cut
    faces a tone apart; a far limb is two tones darker"""
    for (x0, y0), (x1, y1), w0, w1 in zip(pts, pts[1:], widths, widths[1:]):
        n = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
        for k in range(n + 1):
            u = k / n
            cx, cy, w = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, w0 + (w1 - w0) * u
            for y in range(int(cy - w) - 1, int(cy + w) + 2):
                for x in range(int(cx - w) - 1, int(cx + w) + 2):
                    if 0 <= x < 64 and 0 <= y < 64 and (x + .5 - cx) ** 2 + (y + .5 - cy) ** 2 <= w * w:
                        v = (y + .5 - cy) / w - (x + .5 - cx) / w * 0.35       # lit from above and a little from the left
                        i = 4 if v < -0.55 else 3 if v < -0.1 else 2 if v < 0.5 else 1
                        i -= ((x * 3 + y * 5) // 7) % 2 if 1 < i < 4 else 0
                        t[y, x] = max(0, i - (2 if far else 0))


def layer(a, fn):
    """draw one part and lay it on the picture with its own deep-blue edge, so legs and tail read apart"""
    t = np.full((64, 64), -1)
    fn(t)
    op = t >= 0
    for y, x in zip(*np.nonzero(op)):
        edge = any(not (0 <= y + dy < 64 and 0 <= x + dx < 64) or not op[y + dy, x + dx] for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)))
        a[y, x] = (*FOX[(0 if t.max() <= 2 else 1) if edge else t[y, x]], 255)   # a far part's edge is the deepest blue, a near one's a tone lighter


def fox():
    src = np.array(Image.open(SRC).convert("RGBA"))
    a = np.zeros_like(src)
    # the tail, carried out behind and a little down: three crystal blades close together
    layer(a, lambda t: (limb(t, [(22, 43), (14, 46), (6, 50)], [3.4, 3.0, 1.2]), limb(t, [(22, 44), (15, 49), (9, 54)], [3.0, 2.6, 1.0]),
                        limb(t, [(22, 42), (15, 43), (8, 45)], [2.6, 2.2, 1.0])))
    # the far legs: the hind one set back, the fore one forward
    layer(a, lambda t: (limb(t, [(27, 49), (30, 55), (28, 61)], [2.8, 2.0, 1.6], far=True), limb(t, [(48, 49), (52, 55), (53, 61)], [2.6, 1.9, 1.6], far=True)))
    # the trunk: level back, deep chest, tucked belly
    layer(a, lambda t: limb(t, [(25, 44.5), (34, 44), (44, 45), (48, 44)], [5.6, 5.2, 6.2, 5.6]))
    # the near hind leg: thigh, hock bent back, the foot under it
    layer(a, lambda t: limb(t, [(25, 46), (22, 52), (19, 55.5), (20.5, 61)], [4.2, 2.8, 1.9, 1.7]))
    layer(a, lambda t: limb(t, [(20, 61.3), (23, 61.3)], [1.6, 1.4]))
    # the near fore leg, set a little forward
    layer(a, lambda t: limb(t, [(44, 48), (45.5, 55), (46.5, 61)], [3.4, 2.1, 1.7]))
    layer(a, lambda t: limb(t, [(46.5, 61.3), (49.5, 61.3)], [1.6, 1.4]))
    # the neck: from the shoulders up to where the head now sits
    layer(a, lambda t: limb(t, [(45, 43), (50, 37), (53, 33)], [5.4, 4.6, 4.0]))
    # the head, ears and eye he saw, pixel for pixel, carried lower and forward of the chest
    for y in range(18, 34):
        for x in range(44, 64):
            if src[y, x, 3] and y + DOWN < 64:
                a[y + DOWN, x] = src[y, x]
    # the light at its heart, in the chest
    for x, y in ((45, 44), (48, 44), (46, 43), (47, 43), (46, 45), (47, 45)):       # a pale ring, so it reads as light inside the glass
        a[y, x] = (*FOX[5], 255)
    a[44, 46] = (*GLOW[2], 255)
    a[44, 47] = (*GLOW[1], 255)
    # a ridge of small shards along the back, and glints on the top edge
    for bx, h in ((30, 3), (35, 4), (40, 3)):
        for k in range(h):
            for dx in range(-(h - k) // 2, (h - k) // 2 + 1):
                a[39 - k, bx + dx - k // 2] = (*FOX[4 if dx <= 0 else 2], 255)
    op = a[..., 3] > 0
    for x in range(24, 46, 5):
        ys = np.nonzero(op[:, x])[0]
        if len(ys) and tuple(a[ys[0] + 1, x, :3]) in FOX:
            a[ys[0] + 1, x] = (*FOX[5], 255)
    # the dark line, last, round the whole animal
    pd = np.pad(op, 1)
    near = pd[:-2, 1:-1] | pd[2:, 1:-1] | pd[1:-1, :-2] | pd[1:-1, 2:]
    a[near & ~op] = (*LINE, 255)
    return a, src


def grey(a, z):
    c = Image.new("RGBA", (64, 64), (128, 128, 128, 255))
    c.alpha_composite(Image.fromarray(a))
    return c.resize((64 * z, 64 * z), Image.NEAREST)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    new, old = fox()
    Image.fromarray(new).save(OUT / "E_0.png")
    with contextlib.redirect_stdout(io.StringIO()):
        import construct as C
        tf = C._canvas([C.tibia_look(1029).frames["E"][0]], 64)[0]
    cells = [("BEFORE: sitting", old), ("NEW: standing, ready to walk", new), ("Tibia's fox, facing east", tf)]
    Z = 6
    im = Image.new("RGBA", (12 + 3 * (64 * Z + 10), 100 + 64 * Z), (128, 128, 128, 255))
    d = ImageDraw.Draw(im)
    d.text((12, 6), "The Glass Fox, a monster of the Shard Fields at night, facing east. Game size first, then enlarged.", fill=(255, 255, 255))
    for i, (label, c) in enumerate(cells):
        x = 12 + i * (64 * Z + 10)
        im.alpha_composite(grey(c, 1), (x, 22))
        d.text((x + 72, 50), label, fill=(255, 255, 255))
        im.alpha_composite(grey(c, Z), (x, 92))
    im.convert("RGB").save(OUT / "sample.png")
    pair = Image.new("RGB", (2 * 64 * Z + 40, 64 * Z + 40), (128, 128, 128))
    dd = ImageDraw.Draw(pair)
    for i, (lab, c) in enumerate((("A", new), ("B", tf))):
        pair.paste(grey(c, Z).convert("RGB"), (10 + i * (64 * Z + 20), 30))
        dd.text((14 + i * (64 * Z + 20), 8), lab, fill=(255, 255, 255))
    pair.save(OUT / "pair.png")
    print(OUT / "sample.png")


if __name__ == "__main__":
    main()
