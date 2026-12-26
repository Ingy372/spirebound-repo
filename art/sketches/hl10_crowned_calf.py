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


CALF_BRIDLE = (56, 50)     # the halter on the calf's nose, in the calf's frame: its reins run from here to the hand point
RIDER_AT = (17, 5)          # where the new rider's frame is laid so his hips sit on the calf's saddle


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
    # Jay, 2026-12-26: "the fluffy spikes on its back make it look unridable. im sure that will be going through
    # the player when mounted." So the back is cut smooth and low from the rump to the withers, with a clear place
    # for the saddle; the wool stays on the neck, the chest and the rump's side.
    back = lambda x: 37.0 - (x - 20) * 0.19                           # the back line, rump (left) to withers
    wool = [tuple(int(v) for v in a[y, x, :3]) for y in range(36, 44) for x in range(22, 42) if a[y, x, 3] and lum[y, x] > 110]
    wool.sort(key=sum)
    lit, mid = wool[int(len(wool) * 0.8)], wool[int(len(wool) * 0.4)]
    for x in range(19, 43):
        yb = int(round(back(x)))
        a[:yb, x] = 0
        if a[yb + 1, x, 3] or a[yb + 2, x, 3]:
            a[yb, x] = (*LINE, 255)
            a[yb + 1, x] = (*(lit if x % 5 else mid), 255)             # a smooth lit top to the back
            a[yb + 2, x] = (*(mid if (x + 1) % 4 else lit), 255)
    for x in range(43, 50):                                           # the neck wool kept, but no taller than the rider's knee
        col = np.nonzero(a[:27, x, 3])[0]
        if len(col):
            a[:27, x] = 0
            a[27, x] = (*LINE, 255)
    for y in range(20, 34):                                           # the cut end of the neck wool closed
        if a[y, 43, 3] and not a[y, 42, 3]:
            a[y, 43, :3] = LINE
    # the saddle: a blue cloth hanging from the back, gold edged, and a leather seat on top with a cantle and pommel
    top = [(30, int(round(back(30))) + 1), (41, int(round(back(41))) + 1)]
    cloth = [top[0], top[1], (43, 47), (32, 49)]
    flat(a, cloth, CLOTH, (2, 1, 0))
    for (x0, y0), (x1, y1) in zip(cloth, cloth[1:] + cloth[:1]):
        n = max(abs(x1 - x0), abs(y1 - y0))
        for i in range(n + 1):
            a[round(y0 + (y1 - y0) * i / n), round(x0 + (x1 - x0) * i / n), :3] = GOLD[1]
    a[41:44, 37, :3] = GOLD[2]
    a[42, 36:39, :3] = GOLD[2]
    LEATH = [(70, 40, 22), (116, 70, 38), (160, 104, 60)]
    for x in range(31, 41):
        yb = int(round(back(x)))
        rise = 2 if x in (31, 40) else 1 if x in (32, 39) else 0      # cantle behind, pommel in front
        for y in range(yb - 1 - rise, yb + 2):
            a[y, x] = (*LEATH[2 if y == yb - 1 - rise else 1 if y <= yb else 0], 255)
        a[yb - 2 - rise, x] = (*LINE, 255)
    a[int(round(back(30))) - 1:int(round(back(30))) + 2, 30] = (*LINE, 255)
    a[int(round(back(41))) - 1:int(round(back(41))) + 2, 41] = (*LINE, 255)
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
    # with a rider, as the client draws them: the Vanguard, seated as on the pony (his hips over the saddle)
    import contextlib, io
    with contextlib.redirect_stdout(io.StringIO()):
        import stage as St
        rider = np.array(St.load_rider("ours:vanguard").frames["E"][0])
    at = (4, 6)
    new = ROOT / ".local" / "review" / "hl18" / "upright" / "E_0.png"     # the riding pose drawn again (hl18_rider_upright.py)
    if new.exists():
        import hl18_rider_upright as H
        rider, at = np.array(Image.open(new).convert("RGBA")), RIDER_AT
        rider = H.with_reins(rider, (CALF_BRIDLE[0] + 8 - at[0], CALF_BRIDLE[1] + 8 - at[1]))   # the calf's own reins
    both = Image.new("RGBA", (72, 72), (128, 128, 128, 255))
    both.alpha_composite(Image.fromarray(f), (8, 8))
    both.alpha_composite(Image.fromarray(rider), at)               # 4 px back toward the tail, 2 px up: hips on the saddle
    d.text((16, 150), "with a rider", fill="white", font=font(12))
    im.alpha_composite(both.crop((8, 8, 72, 72)), (16, 168))
    im.alpha_composite(both.crop((8, 8, 72, 72)).resize((192, 192), Image.NEAREST), (16, 244))
    im.convert("RGB").save(OUT / "sheet.png")
    print(OUT / "sheet.png")


if __name__ == "__main__":
    main()
