#!/usr/bin/env python3
"""HL10: the Crowned Calf, the rare mount that follows a party out of the Crowned Aurochs' hall. ONE picture, facing
east. It is the Aurochs' own young: our approved Aurochs taken down to a pony's size, its great horn cut back to a
short one, the outline made whole again, and a saddle cloth on its back. Nothing installed.

  python art/sketches/hl10_crowned_calf.py      # -> .local/review/hl10/calf/sheet.png
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "art" / "sketches"))
sys.path.insert(0, str(ROOT / "art" / "workbench"))
OUT = ROOT / ".local" / "review" / "hl10" / "calf"
LINE = (24, 18, 18)
CLOTH = [(26, 38, 92), (40, 60, 132), (62, 88, 170)]
GOLD = [(150, 104, 30), (214, 164, 60), (246, 214, 120)]
S = 0.72


def calf():
    from hl9_hornguard_human import flat
    big = Image.open(ROOT / "art" / "output" / "crowned_aurochs" / "frames" / "E_0.png").convert("RGBA")
    w = int(64 * S)
    a = np.zeros((64, 64, 4), np.uint8)
    a[64 - w:, 64 - w:] = np.array(big.resize((w, w), Image.NEAREST))
    a[:31, 50:62] = 0                                                # the great horn cut back to a calf's short one
    op = a[..., 3] > 0
    lum = a[..., :3].astype(int) @ np.array([299, 587, 114]) // 1000
    pd = np.pad(op, 1)
    edge = op & ~(pd[:-2, 1:-1] & pd[2:, 1:-1] & pd[1:-1, :-2] & pd[1:-1, 2:])
    a[edge & (lum > 70), :3] = LINE                                  # the outline made whole again
    flat(a, [(27, 41), (37, 39), (39, 49), (29, 51)], CLOTH, (2, 1, 0))   # a saddle cloth
    for (x0, y0), (x1, y1) in (((27, 41), (37, 39)), ((37, 39), (39, 49)), ((39, 49), (29, 51)), ((29, 51), (27, 41))):
        n = max(abs(x1 - x0), abs(y1 - y0))
        for i in range(n + 1):
            a[round(y0 + (y1 - y0) * i / n), round(x0 + (x1 - x0) * i / n), :3] = GOLD[1]
    a[44:47, 33, :3] = GOLD[2]
    a[45, 32:35, :3] = GOLD[2]
    a[47, 56] = (250, 210, 60, 255)                                  # its eye
    return a, np.array(big)


def main():
    from pl4_cousins_finish import font
    from pl4_drowned_east import cell
    OUT.mkdir(parents=True, exist_ok=True)
    f, big = calf()
    Image.fromarray(f).save(OUT / "E_0.png")
    im = Image.new("RGBA", (640, 460), (50, 50, 54, 255))
    d = ImageDraw.Draw(im)
    d.text((16, 8), "The Crowned Calf, facing east", fill="white", font=font(19))
    d.text((16, 40), "GAME SIZE: the calf, the Crowned Aurochs", fill="white", font=font(12))
    im.alpha_composite(cell(f, 1), (16, 58))
    im.alpha_composite(cell(big, 1), (86, 58))
    d.text((330, 40), "enlarged", fill="white", font=font(12))
    im.alpha_composite(cell(f, 6), (230, 58))
    im.convert("RGB").save(OUT / "sheet.png")
    print(OUT / "sheet.png")


if __name__ == "__main__":
    main()
