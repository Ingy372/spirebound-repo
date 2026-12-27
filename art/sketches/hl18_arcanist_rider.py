#!/usr/bin/env python3
"""HL18: the Arcanist riding, ONE east picture, on Tibia's own mounted pose as the Vanguard now is (the lead,
2026-12-26: "seated, robe split over the saddle, no skirt block on the flank"). Tibia's mounted mage facing east
(look 130, mounted; read at run time) lends the seat, the lean, both arms to the reins and the leg down the flank.
Ours, part for part: grey hair, the face, the dark cloak with its gold hem hanging down the back, crimson sleeves
and robe, the robe parted over the thigh so the leg shows as a leg, a gold hem above a dark boot, the pale gem at
the collar. Built on a Tibia frame, so every picture stays under .local/ (Q199).

  python art/sketches/hl18_arcanist_rider.py      # -> .local/review/hl18/arcanist/{E_0.png, sample.png}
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
sys.path.insert(0, str(ROOT / "art" / "sketches"))
OUT = ROOT / ".local" / "review" / "hl18" / "arcanist"

LINE = (20, 12, 14)
RED = [(50, 7, 13), (82, 13, 19), (120, 20, 27), (167, 34, 38)]
CLOAK = [(30, 16, 18), (52, 8, 14), (82, 13, 19)]
GOLD = [(120, 76, 10), (181, 130, 27), (238, 198, 87)]
HAIR = [(44, 34, 34), (78, 64, 62), (120, 104, 100), (176, 162, 156)]
SKIN = [(150, 98, 74), (199, 137, 105), (224, 172, 138)]
BOOT = [(26, 20, 21), (49, 39, 39), (78, 62, 60)]
SASH = [(96, 60, 10), (160, 112, 22), (216, 164, 44)]
GEM = (190, 250, 255)


def material(k, x, y):
    if k == "#":
        return None
    head = y <= 35 and x <= 25
    if k == "y":
        return CLOAK                                  # Tibia's long hair down the back: our cloak; our own head is laid over it below
    if k == "p":
        return SKIN
    if k in "on":
        if x >= 36 and y <= 34:
            return SKIN                               # the two hands at the reins
        if 40 <= y <= 41 and x <= 36:
            return SASH                               # the belt: gold
        return RED                                    # sleeves
    if k == "b":
        return RED
    if k == "g":
        return BOOT
    return RED


def rider():
    with contextlib.redirect_stdout(io.StringIO()):
        import construct as C
        import hl18_rider_fresh as R
        t = C.tibia_look(130, mounted=True).frames["E"][0]
    out = np.zeros_like(t)
    f = t.astype(float)
    lum = (f[..., 0] * 3 + f[..., 1] * 4 + f[..., 2]) / 8
    groups = {}
    for y in range(64):
        for x in range(64):
            k = R.kind(t[y, x])
            if k == ".":
                continue
            ramp = material(k, x, y)
            if ramp is None:
                out[y, x] = (*LINE, 255)
                continue
            groups.setdefault((id(ramp), k), []).append((y, x, ramp))
    for cells in groups.values():                                     # Tibia's light and shade, in our tones
        ls = np.array([lum[y, x] for y, x, _ in cells])
        lo, hi = ls.min(), ls.max()
        for (y, x, ramp), l in zip(cells, ls):
            i = 1 if hi == lo else int(round((l - lo) / (hi - lo) * (len(ramp) - 1)))
            if ramp is RED:
                i = min(i, 2)                                         # calm cloth: three clean steps, no glints
            out[y, x] = (*ramp[i], 255)
    op = out[..., 3] > 0

    def inked(y, x):
        return op[y, x] and tuple(int(v) for v in out[y, x, :3]) == LINE

    # ---- ours, by hand: the cloak's gold hem (its lowest and hindmost pixels), the robe's hem above the boot,
    # the parting of the robe over the thigh, the gem at the collar
    for y in range(36, 46):
        for x in range(16, 26):
            if op[y, x] and not inked(y, x) and (inked(y + 1, x) or inked(y, x - 1)) and tuple(int(v) for v in out[y, x, :3]) in CLOAK:
                out[y, x] = (*GOLD[2 if (x + y) % 3 else 1], 255)
    for x in range(31, 42):
        for y in range(52, 49, -1):
            if op[y, x] and not inked(y, x) and tuple(int(v) for v in out[y, x, :3]) in RED and (inked(y + 1, x) or tuple(int(v) for v in out[y + 1, x, :3]) in BOOT):
                out[y, x] = (*GOLD[1], 255)
                break
    for n in range(6):                                                # the parting: a dark fold from the lap down the thigh
        x, y = 33 + n, 46 + n // 2
        if op[y, x] and not inked(y, x):
            out[y, x] = (*RED[0], 255)
    for x, y, c in ((29, 34, GEM), (30, 34, (120, 200, 230))):
        if op[y, x] and not inked(y, x):
            out[y, x] = (*c, 255)
    # ---- our own approved Arcanist's head (art/output/arcanist/frames/E_0.png: the dark hair, its parting, the face
    # in profile), laid where Tibia's rider carries the head, one pixel lower toward the back as the rider leans
    a = np.array(Image.open(ROOT / "art" / "output" / "arcanist" / "frames" / "E_0.png").convert("RGBA"))
    for y in range(30, 43):
        for x in range(27, 41):
            if a[y, x, 3]:
                tx, ty = x - 15, y - 6 + (1 if x < 32 else 0)
                out[ty, tx] = a[y, x]
    # ---- the back of the hood and cloak (the lead, 2026-12-27): it ended in a straight cut with no line and stray
    # gold. The corners are rounded off, a dark line closes the back, and the gold stays at belt and robe hem only
    for y in range(22, 48):
        for x in range(10, 24):
            if out[y, x, 3] and int(out[y, x, 0]) > 170 and int(out[y, x, 1]) > 120 and int(out[y, x, 2]) < 110:
                out[y, x] = (*LINE, 255)
    out[:48, :13] = 0
    for x, y in ((13, 25), (13, 26), (13, 36), (13, 37), (14, 37), (14, 25)):
        out[y, x] = 0
    for x, y in ((14, 26), (15, 25), (14, 36), (15, 37)) + tuple((13, y) for y in range(27, 36)):
        out[y, x] = (*LINE, 255)
    return out


def sample():
    with contextlib.redirect_stdout(io.StringIO()):
        import construct as C
        import stage as S
        import hl18_rider_fresh as R
        import hl18_rider_upright as OLD
        tm, tr = C.tibia_look(392), S.load_rider("tibia:130")
        om = C.load_look("ours:fell_pony_c")
        grey = np.zeros_like(S.ground_tile("grass"))
        grey[...] = (128, 128, 128, 255)
        tib = S.compose(tm, tr, "E", 0, grey, tm.shift)
    OUT.mkdir(parents=True, exist_ok=True)
    r = rider()
    Image.fromarray(r).save(OUT / "E_0.png")
    def seated(at, bridle):
        c = Image.new("RGBA", (96, 96), (128, 128, 128, 255))
        c.alpha_composite(Image.fromarray(om.frames["E"][0]), (24, 24))
        reins = OLD.with_reins(np.zeros_like(r), (bridle[0] - at[0], bridle[1] - at[1]), hand=R.HAND)
        c.alpha_composite(Image.fromarray(reins), (24 + at[0], 24 + at[1]))
        c.alpha_composite(Image.fromarray(r), (24 + at[0], 24 + at[1]))
        return c.crop((16, 12, 92, 88))

    before = seated(R.OLD_ON_PONY, OLD.PONY_BRIDLE)
    pony = seated(R.ON_PONY, R.PONY_NOSE)       # Jay, 2026-12-27: three pixels back, the rein to the red noseband
    x0, y0, x1, y1 = Image.fromarray((np.array(tib)[..., :3] != 128).any(-1).astype(np.uint8) * 255).getbbox()
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    tib = tib.crop((cx - 38, cy - 38, cx + 38, cy + 38))
    cells = [("BEFORE", before), ("NEW: 3 back, rein to the red noseband", pony), ("Tibia's mage on Tibia's horse", tib)]
    im = Image.new("RGBA", (3 * 480, 76 + 30 + 76 * 6 + 20), (128, 128, 128, 255))
    d = ImageDraw.Draw(im)
    d.text((12, 6), "The Arcanist riding, facing east. Game size first, then enlarged.", fill=(255, 255, 255))
    for i, (label, cimg) in enumerate(cells):
        im.alpha_composite(cimg, (12 + i * 480, 26))
        d.text((100 + i * 480, 56), label, fill=(255, 255, 255))
        im.alpha_composite(cimg.resize((76 * 6, 76 * 6), Image.NEAREST), (12 + i * 480, 116))
    im.convert("RGB").save(OUT / "sample.png")
    pair = Image.new("RGB", (2 * 76 * 6 + 60, 76 * 6 + 50), (128, 128, 128))
    dd = ImageDraw.Draw(pair)
    for i, (lab, cimg) in enumerate((("A", tib), ("B", pony))):
        pair.paste(cimg.resize((76 * 6, 76 * 6), Image.NEAREST).convert("RGB"), (10 + i * (76 * 6 + 30), 34))
        dd.text((14 + i * (76 * 6 + 30), 8), lab, fill=(255, 255, 255))
    pair.save(OUT / "pair.png")
    print(OUT / "sample.png")


if __name__ == "__main__":
    sample()
