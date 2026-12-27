#!/usr/bin/env python3
"""AI2, Mattock (the badger with the miner's pack) and Thimble (the hedgehog under a thimble), facing east and seen
from above as Tibia's badger is (the lead, after onepic.py: ours were drawn from the side, in 148 and 79 colours,
and touched the tile's edge). Tibia's badger (look 105, east, standing; read at run time) lends the size, the low
body seen from above and its shading. Ours: Mattock keeps a badger's coat in our own warmer greys and carries his
pack on his back (a strapped box with a lit lantern, a red bedroll, a pick laid across); Thimble's back is a coat of
quills, his face is fawn, and a steel thimble sits on his head. Few colours; wholly inside the tile. ONE picture
each; they stay in .local (a Tibia frame is under them).

  python art/sketches/ai2_burrowers_above.py      # -> .local/review/season2/{mattock,thimble}/above/{E_0.png, sample.png, close.png}
"""
from __future__ import annotations

import contextlib
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "art" / "workbench"))
S2 = ROOT / ".local" / "review" / "season2"
LINE = (14, 13, 15)
COAT = [(34, 32, 34), (58, 55, 56), (84, 80, 80), (112, 108, 106), (144, 140, 136), (232, 230, 224)]     # the last is the white of the face
WOOD = [(70, 44, 26), (112, 74, 42), (150, 106, 62)]
RED = [(110, 28, 26), (160, 44, 38), (200, 70, 56)]
STEEL = [(84, 92, 106), (140, 150, 164), (204, 212, 222)]
LAMP = [(214, 150, 40), (255, 226, 120)]
QUILL = [(52, 36, 26), (92, 66, 44), (140, 108, 74), (196, 168, 124), (232, 214, 176)]
FAWN = [(110, 78, 52), (156, 116, 80), (196, 156, 112)]


def base():
    with contextlib.redirect_stdout(io.StringIO()):
        import construct as C
        return C._canvas([C.tibia_look(105).frames["E"][0]], 64)[0]


def put(a, x, y, c):
    if 0 <= x < 64 and 0 <= y < 64:
        a[y, x] = (*c, 255)


def outline(a):
    op = a[..., 3] > 0
    pd = np.pad(op, 1)
    for y, x in zip(*np.nonzero(~op)):
        if pd[y + 1, x] or pd[y + 1, x + 2] or pd[y, x + 1] or pd[y + 2, x + 1]:
            a[y, x] = (*LINE, 255)
    return a


def lum(t):
    f = t.astype(float)                                                # whole numbers of this size wrap round
    return (f[..., 0] * 3 + f[..., 1] * 4 + f[..., 2]) / 8


def mattock():
    t = base()
    L = lum(t)
    out = np.zeros_like(t)
    for y, x in zip(*np.nonzero(t[..., 3])):
        l = L[y, x]
        i = min(4, int((l - 20) / 36))
        if y <= 46 and x < 48 and l >= 20:
            i = min(4, i + 1)                                          # top light along the back, above the legs
        out[y, x] = (*(LINE if l < 20 else COAT[5] if l > 190 and x >= 46 else COAT[i]), 255)
    # the pack on his back: a strapped box, a lit lantern on its east end, a red bedroll on top, a pick across
    for y in range(39, 44):
        for x in range(39, 47):
            put(out, x, y, WOOD[2 if y == 39 else 1 if x < 45 else 0])
    for x in (41, 44):
        for y in range(39, 46):
            put(out, x, y, WOOD[0])                                    # the straps run down onto his flanks
    for y in range(36, 39):
        for x in range(38, 48):
            put(out, x, y, RED[2 if y == 36 else 1 if y == 37 else 0])
    for dx, dy, c in ((0, 0, STEEL[0]), (0, 1, LAMP[1]), (1, 1, LAMP[0]), (0, 2, LAMP[0]), (1, 2, LAMP[1]), (0, 3, STEEL[0]), (1, 0, STEEL[0]), (1, 3, STEEL[0])):
        put(out, 47 + dx, 39 + dy, c)
    for n in range(11):                                                # the pick's haft, laid across the pack
        put(out, 36 + n, 43 - int(n * 0.8), WOOD[2])
    for dx, dy, i in ((-3, 1, 1), (-2, 0, 2), (-1, -1, 2), (0, -1, 2), (1, -1, 2), (2, 0, 2), (3, 1, 1), (-1, 0, 1), (0, 0, 1), (1, 0, 1)):
        put(out, 47 + dx, 34 + dy, STEEL[i])
    out = outline(out)
    out = np.roll(out, -2, axis=1)                                     # wholly inside the tile
    return out, t


def thimble():
    t = base()
    L = lum(t)
    out = np.zeros_like(t)
    for y, x in zip(*np.nonzero(t[..., 3])):
        l = L[y, x]
        head = x >= 52 and y <= 50
        inside = all(t[yy, xx, 3] for yy, xx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)))
        if l < 20 and not (inside and (head or y < 51)):
            out[y, x] = (*LINE, 255)
        elif head or y >= 51:
            out[y, x] = (*FAWN[0 if l < 70 else 1 if l < 150 else 2], 255)                 # face, belly and feet
        else:
            band = (x + (7 * y * y + 3 * y) % 5 + (y // 3)) % 5        # quills lie back from the brow in uneven, staggered rows: light tip west, dark root east
            out[y, x] = (*QUILL[(4, 3, 2, 1, 0)[band] if l > 55 else (2, 2, 1, 0, 0)[band]], 255)
    for x in range(33, 52, 3):                                         # quill tips break the outline along his back and rump
        top = int(np.nonzero(out[:, x, 3])[0].min())
        put(out, x, top - 1, QUILL[3])
        put(out, x - 1, top - 2, QUILL[4])
    for y in range(44, 51, 2):
        left = int(np.nonzero(out[y, :, 3])[0].min())
        put(out, left - 1, y, QUILL[3])
        put(out, left - 2, y - 1, QUILL[4])
    put(out, 58, 45, LINE)                                             # one dark eye, the nose
    put(out, 59, 45, (255, 255, 255))
    put(out, 62, 47, LINE)
    put(out, 61, 47, LINE)
    for dx, dy, i in ((1, 0, 2), (2, 0, 2), (3, 0, 1), (0, 1, 2), (1, 1, 1), (2, 1, 2), (3, 1, 1), (4, 1, 0), (0, 2, 2), (1, 2, 2), (2, 2, 1), (3, 2, 1), (4, 2, 0),
                      (0, 3, 1), (1, 3, 1), (2, 3, 0), (3, 3, 1), (4, 3, 0), (-1, 4, 2), (0, 4, 1), (1, 4, 1), (2, 4, 1), (3, 4, 0), (4, 4, 0), (5, 4, 0)):
        put(out, 54 + dx, 37 + dy, STEEL[i])                           # the thimble: a dimpled steel cup with a rolled rim
    out = np.roll(outline(out), -2, axis=1)                            # wholly inside the tile
    return out, t


def grey(f, z, box=None):
    c = Image.new("RGBA", (64, 64), (128, 128, 128, 255))
    c.alpha_composite(Image.fromarray(f))
    if box:
        c = c.crop(box)
    return c.resize((c.width * z, c.height * z), Image.NEAREST)


def main():
    for name, fn, title in (("mattock", mattock, "Mattock"), ("thimble", thimble, "Thimble")):
        f, t = fn()
        d = S2 / name / "above"
        d.mkdir(parents=True, exist_ok=True)
        Image.fromarray(f).save(d / "E_0.png")
        im = Image.new("RGBA", (12 + 2 * 400, 500), (128, 128, 128, 255))
        dr = ImageDraw.Draw(im)
        dr.text((12, 6), f"{title}, facing east, seen from above. Game size first, then enlarged.", fill=(255, 255, 255))
        for i, (label, c) in enumerate(((f"NEW: {title}", f), ("Tibia's badger, whose size and view it stands on", t))):
            im.alpha_composite(grey(c, 1), (12 + i * 400, 24))
            dr.text((84 + i * 400, 50), label, fill=(255, 255, 255))
            im.alpha_composite(grey(c, 6), (12 + i * 400, 100))
        im.convert("RGB").save(d / "sample.png")
        grey(f, 12, (28, 24, 64, 58)).convert("RGB").save(d / "close.png")
        op = f[..., 3] > 0
        edge = op[0].any() or op[63].any() or op[:, 0].any() or op[:, 63].any()
        print(name, "colours", len({tuple(int(v) for v in p[:3]) for p in f[op]}), "| touches the tile edge:", bool(edge), "|", d / "sample.png")


if __name__ == "__main__":
    main()
