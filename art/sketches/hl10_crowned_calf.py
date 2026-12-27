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
S = 0.85        # was 0.72: under a rider the calf was nearly hidden (lead, 2026-12-26: "draw it larger under a rider,
                # about the pony's body size, so the saddle, the crown and the horns all show round the Vanguard")
K = S / 0.72    # every place below was set at 0.72 and is carried out from the lower right corner by this
tx = ty = lambda v: int(round(64 - (64 - v) * K))

CALF_BRIDLE = (57, 54)   # the bit ring under the calf's muzzle, in the calf's frame: its reins run from here to the hand
                         # point and pass 7 px under the eye (Jay, 2026-12-26: "the reign almost going into its eye lol")
RIDER_AT = (tx(35) - 25, ty(34) - 40)   # the rider's frame laid so his seat (25, 40 in his frame) is on the calf's saddle


def calf(k=0, lift=0, nod=0):
    """k: which of the Aurochs' east frames (0 stands, 1 to 8 walk). lift: how far that frame's body sits above the
    standing one, taken out here so the back and saddle are cut at one height (the film puts it back). nod: how far
    the head sits below the body's own level in that frame, for the eye."""
    from hl9_hornguard_human import flat
    src = Image.open(ROOT / "art" / "output" / "crowned_aurochs" / "frames" / f"E_{k}.png").convert("RGBA")
    big = Image.new("RGBA", src.size, (0, 0, 0, 0))
    big.alpha_composite(src, (0, lift))
    w = int(64 * S)
    a = np.zeros((64, 64, 4), np.uint8)
    a[64 - w:, 64 - w:] = np.array(big.resize((w, w), Image.NEAREST))
    a[:ty(31), tx(50):tx(62)] = 0                                    # the great horn cut back to a calf's short one
    op = a[..., 3] > 0
    lum = a[..., :3].astype(int) @ np.array([299, 587, 114]) // 1000
    pd = np.pad(op, 1)
    edge = op & ~(pd[:-2, 1:-1] & pd[2:, 1:-1] & pd[1:-1, :-2] & pd[1:-1, 2:])
    a[edge & (lum > 70), :3] = LINE                                  # the outline made whole again
    # Jay, 2026-12-26: "the fluffy spikes on its back make it look unridable. im sure that will be going through
    # the player when mounted." So the back is cut smooth and low from the rump to the withers, with a clear place
    # for the saddle; the wool stays on the neck, the chest and the rump's side.
    back = lambda x: 64 - (64 - (37.0 - ((64 - (64 - x) / K) - 20) * 0.19)) * K   # the back line, rump (left) to withers
    wool = [tuple(int(v) for v in a[y, x, :3]) for y in range(ty(36), ty(44)) for x in range(tx(22), tx(42)) if a[y, x, 3] and lum[y, x] > 110]
    wool.sort(key=sum)
    lit, mid = wool[int(len(wool) * 0.8)], wool[int(len(wool) * 0.4)]
    for x in range(tx(19), tx(43)):
        yb = int(round(back(x)))
        a[:yb, x] = 0
        if a[yb + 1, x, 3] or a[yb + 2, x, 3]:
            a[yb, x] = (*LINE, 255)
            a[yb + 1, x] = (*(lit if x % 5 else mid), 255)             # a smooth lit top to the back
            a[yb + 2, x] = (*(mid if (x + 1) % 4 else lit), 255)
    for x in range(tx(43), tx(50)):                                   # the neck wool kept, but no taller than the rider's knee
        col = np.nonzero(a[:ty(27), x, 3])[0]
        if len(col):
            a[:ty(27), x] = 0
            a[ty(27), x] = (*LINE, 255)
    for y in range(ty(20), ty(34)):                                   # the cut end of the neck wool closed
        if a[y, tx(43), 3] and not a[y, tx(43) - 1, 3]:
            a[y, tx(43), :3] = LINE
    # the saddle: a blue cloth hanging from the back, gold edged, and a leather seat on top with a cantle and pommel
    x0, x1 = tx(30), tx(41)
    top = [(x0, int(round(back(x0))) + 1), (x1, int(round(back(x1))) + 1)]
    cloth = [top[0], top[1], (tx(43), ty(47)), (tx(32), ty(49))]
    flat(a, cloth, CLOTH, (2, 1, 0))
    for (xa, ya), (xb, yb) in zip(cloth, cloth[1:] + cloth[:1]):
        n = max(abs(xb - xa), abs(yb - ya))
        for i in range(n + 1):
            a[round(ya + (yb - ya) * i / n), round(xa + (xb - xa) * i / n), :3] = GOLD[1]
    cx, cy = tx(37), ty(42)
    a[cy - 1:cy + 2, cx, :3] = GOLD[2]
    a[cy, cx - 1:cx + 2, :3] = GOLD[2]
    LEATH = [(70, 40, 22), (116, 70, 38), (160, 104, 60)]
    for x in range(x0 + 1, x1):
        yb = int(round(back(x)))
        rise = 2 if x in (x0 + 1, x1 - 1) else 1 if x in (x0 + 2, x1 - 2) else 0      # cantle behind, pommel in front
        for y in range(yb - 1 - rise, yb + 2):
            a[y, x] = (*LEATH[2 if y == yb - 1 - rise else 1 if y <= yb else 0], 255)
        a[yb - 2 - rise, x] = (*LINE, 255)
    a[int(round(back(x0))) - 1:int(round(back(x0))) + 2, x0] = (*LINE, 255)
    a[int(round(back(x1))) - 1:int(round(back(x1))) + 2, x1] = (*LINE, 255)
    a[ty(47) + nod, tx(56)] = (250, 210, 60, 255)                     # its eye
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
        rider = H.with_reins(rider, (CALF_BRIDLE[0] - at[0], CALF_BRIDLE[1] - at[1]))   # the calf's own reins
    both = Image.new("RGBA", (96, 96), (128, 128, 128, 255))
    both.alpha_composite(Image.fromarray(f), (24, 24))
    both.alpha_composite(Image.fromarray(rider), (at[0] + 24, at[1] + 24))               # 4 px back toward the tail, 2 px up: hips on the saddle
    d.text((16, 150), "with a rider", fill="white", font=font(12))
    im.alpha_composite(both.crop((16, 16, 88, 88)), (16, 168))
    im.alpha_composite(both.crop((16, 16, 88, 88)).resize((216, 216), Image.NEAREST), (16, 244))
    im.convert("RGB").save(OUT / "sheet.png")
    print(OUT / "sheet.png")


if __name__ == "__main__":
    main()
