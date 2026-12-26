#!/usr/bin/env python3
"""PL4, Duskfang (east only) built on the war wolf's own frame, part by part, the way the approved mounts were built
on Tibia's mounts (Jay, 2026-12-25: "the feet are to round, the body is a weird shape, the head is getting better but
it still is off. the tail looks like another leg").

The war wolf's frame is read from the local Tibia files at run time and nothing made from it is committed: every
picture goes under .local/. What is the wolf's: the body, the narrow jointed legs and flat paws, the head, the tail
that leaves the rump and hangs clear behind. What is ours: the dusk coat in whole tone steps, a pale chest and jaw,
raised hackles from neck to loin, the crescent moon on the shoulder, lit violet eyes, a fuller tail in the coat's colour.

  python art/sketches/pl4_duskfang_wolf.py      # -> .local/review/pl4/duskfang/wolf/
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "art" / "workbench"))
from pl4_cousins_finish import CRESCENT, DUSKC, INDIGO, LINE, MOON, PALE, edge, font, lum, patch, ridge  # noqa: E402

OUT = ROOT / ".local" / "review" / "pl4" / "duskfang" / "wolf"
WAR_WOLF = 3
COAT = [DUSKC[0], DUSKC[1], DUSKC[2], DUSKC[3], DUSKC[4], DUSKC[4], DUSKC[5], DUSKC[6]]      # dark flank to lit back


def wolf():
    import construct as C
    return np.array(C.tibia_look(WAR_WOLF).frames["E"][0]).copy()


def duskfang():
    w = wolf()
    a = w.copy()
    op = w[..., 3] > 0
    l = np.array([[lum(w[y, x]) for x in range(64)] for y in range(64)])
    line = op & (l < 40)
    fur = op & ~line
    lo, hi = np.percentile(l[fur], 3), np.percentile(l[fur], 97)
    ys, xs = np.nonzero(op)
    top = {x: ys[xs == x].min() for x in set(xs.tolist())}
    for y, x in zip(*np.nonzero(fur)):
        t = min(1.0, max(0.0, (l[y, x] - lo) / (hi - lo)))
        k = int(round(t * (len(COAT) - 1)))
        under = (46 <= x <= 58 and 46 <= y <= 50) or (38 <= x <= 46 and 48 <= y <= 51)      # the jaw and the throat: pale
        saddle = 18 <= x <= 44 and y - top[x] <= 4                  # a dark saddle from neck to loin, under the hackles
        mark = 29 <= x <= 37 and 39 <= y <= 47                      # and dark fur behind the moon mark
        a[y, x, :3] = PALE[min(5, 2 + k // 2)] if under else COAT[max(0, k - 2) if saddle or mark else k]
    a[line, :3] = LINE
    for y, x in zip(*np.nonzero(op & (w[..., 0] > 200) & (w[..., 2] < 90))):     # the eyes, lit violet
        a[y, x, :3] = (255, 236, 150)
    # the tail: the wolf's own, a pixel fuller down its back edge, in the coat's colour
    for y in range(41, 52):
        row = np.nonzero(a[y, :12, 3])[0]
        if len(row):
            x = row.min()
            if x > 0:
                a[y, x - 1] = (*COAT[2 if y % 3 else 3], 255)
    # the hackles, neck to loin, pale at the tips
    ridge(a, [(24, 2), (28, 3), (32, 3), (36, 4), (40, 3)], (COAT[6], COAT[4], COAT[1]), 0.5, box=(14, 26, 44, 42), tip=PALE[4])
    patch(a, 31, 41, CRESCENT, {"M": MOON[1], "m": MOON[0]})
    return edge(a)


def cell(f, z, bg=(128, 128, 128, 255)):
    im = Image.new("RGBA", (64, 64), bg)
    im.alpha_composite(Image.fromarray(f))
    return im.resize((64 * z, 64 * z), Image.NEAREST)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    f, w = duskfang(), wolf()
    Image.fromarray(f).save(OUT / "duskfang_E.png")
    old = np.array(Image.open(OUT.parent / "frames" / "duskfang_matched_E.png").convert("RGBA"))
    im = Image.new("RGBA", (1000, 500), (50, 50, 54, 255))
    d = ImageDraw.Draw(im)
    d.text((20, 8), "Duskfang, east: redrawn on the war wolf's build", fill="white", font=font(19))
    for k, (t, g) in enumerate((("GAME SIZE: new", f), ("the one you sent back", old), ("Tibia's war wolf", w))):
        d.text((20 + k * 200, 40), t, fill="white", font=font(12))
        im.alpha_composite(cell(g, 1), (20 + k * 200, 58))
        im.alpha_composite(cell(g, 2), (90 + k * 200, 58))
    d.text((20, 196), "enlarged: new", fill="white", font=font(14))
    im.alpha_composite(cell(f, 4), (20, 218))
    d.text((300, 196), "enlarged: the one you sent back", fill="white", font=font(14))
    im.alpha_composite(cell(old, 4), (300, 218))
    d.text((580, 196), "enlarged: Tibia's war wolf", fill="white", font=font(14))
    im.alpha_composite(cell(w, 4), (580, 218))
    im.convert("RGB").save(OUT / "sheet.png")
    print(OUT / "sheet.png")


if __name__ == "__main__":
    main()
