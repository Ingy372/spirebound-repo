#!/usr/bin/env python3
"""HL9, the Hornguard, ONE picture facing east, third try (Jay, 2026-12-26, on the simple picture: "this is still
weird and messy. i dont know what im looking at ... a disconnected arm thats maybe holding a mace?").

The base is a soldier already (the big Tibia warrior, look 277: two arms, two legs, a weapon gripped in the fist)
and its anatomy is left alone. Only what he wears and carries changes: the cap becomes a bronze helm with two
horns, the chest a bronze breastplate over ox-red cloth, the long hammer a short mace whose haft still passes
through the same fist, and a plain ox-red shield hangs on the near arm. The base is read from the local Tibia
files when this runs and nothing made from it is committed.

  python art/sketches/hl9_hornguard_soldier.py      # -> .local/review/hl9/east_soldier/
"""
from __future__ import annotations

import colorsys
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "workbench"))
from pl4_cousins_finish import LINE, font, spike  # noqa: E402
from pl4_drowned_east import inside, tone, cell, outline  # noqa: E402
from hl9_hornguard_shield import BRONZE, OXRED, LEATH, IRON, BONE, fill  # noqa: E402

OUT = ROOT / ".local" / "review" / "hl9" / "east_soldier"
TORSO = [(20, 14), (38, 16), (42, 24), (40, 36), (24, 38), (18, 28)]
SH = [(5, 33), (14, 29), (23, 32), (26, 44), (20, 52), (10, 51), (4, 43)]


def haftx(y):
    return 46 - (y - 14) * 0.146


def soldier():
    import construct as C
    w = np.array(C.tibia_look(277).frames["E"][0]).copy()
    a = w.copy()
    kind = np.full((64, 64), "", "U5")
    lum = np.zeros((64, 64))
    for y, x in zip(*np.nonzero(w[..., 3] > 0)):
        r, g, b = (int(c) for c in w[y, x, :3])
        h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        h *= 360
        lum[y, x] = l = 0.299 * r + 0.587 * g + 0.114 * b
        if l < 30:
            kind[y, x] = "o"
        elif s < 0.16 and l > 55:
            kind[y, x] = "x" if (x >= 36 and y <= 15) else "pad"       # hammer head: gone; pauldrons: ox-red leather
        elif 180 <= h <= 250 and s > 0.3:
            kind[y, x] = "helm"                                        # the cap: the bronze helm
        elif (h <= 12 or h >= 345) and s > 0.55:
            if abs(x - haftx(y)) <= 2.6 and y >= 12:
                kind[y, x] = "haft" if y <= 30 else ("x" if y > 48 else "red")   # a short mace: the haft ends below the fist
            else:
                kind[y, x] = "x" if (x >= 48 and y <= 17) else "strap"   # the hammer's red wrapping goes with it
        elif 12 < h <= 45 and s > 0.5 and v < 0.62:
            kind[y, x] = "skirt"
        elif inside(TORSO, x + .5, y + .5) and not (12 <= x <= 26 and 14 <= y <= 27):
            kind[y, x] = "plate"
        else:
            kind[y, x] = "skin"                                        # face, arms, hands and legs stay his own
            if 150 <= h <= 200 and s > 0.3:                            # the war paint is washed off
                a[y, x, :3] = (214, 160, 120)
    for k, ramp, lo, hi in (("helm", BRONZE, 2, 6), ("plate", BRONZE, 1, 5), ("strap", BRONZE, 0, 2), ("red", OXRED, 1, 4), ("pad", OXRED, 0, 3),
                            ("skirt", OXRED, 0, 2), ("haft", LEATH, 1, 3)):
        m = kind == k
        if m.any():
            p0, p1 = np.percentile(lum[m], 4), np.percentile(lum[m], 96)
            for y, x in zip(*np.nonzero(m)):
                a[y, x, :3] = tone(ramp, (lum[y, x] - p0) / max(1.0, p1 - p0), lo, hi)
    a[kind == "o", :3] = LINE
    a[kind == "x"] = 0
    for y, x in zip(*np.nonzero(kind == "o")):                         # outline left hanging where the hammer was
        if (x >= 34 and y <= 15) or (y > 48 and abs(x - haftx(y)) <= 4):
            if not any(kind[y + j, x + i] not in ("", "o", "x") for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= x + i < 64 and 0 <= y + j < 64):
                a[y, x] = 0
    before = a.copy()
    horn = (BONE[3], BONE[2], BONE[0])
    spike(a, [(12, 13), (10, 8), (11, 4), (14, 2)], 3.6, 1.0, horn)    # two horns rising from the helm
    spike(a, [(17, 12), (18, 7), (20, 4), (23, 2)], 3.6, 1.0, horn)
    spike(a, [(46, 13), (47, 9), (47, 6)], 2.6, 2.6, (LEATH[3], LEATH[2], LEATH[0]))   # the haft goes on above the fist
    for y in range(0, 14):
        for x in range(40, 56):
            dd = ((x - 47.5) ** 2 + (y - 5.5) ** 2) ** 0.5
            if dd <= 4.6:
                a[y, x] = (*tone(IRON, 0.9 - dd / 7 - ((x - 47.5) + (y - 5.5)) / 13, 1, 5), 255)

    def sh(x, y):
        edge_ = not all(inside(SH, x + .5 + i, y + .5 + j) for i, j in ((2, 0), (-2, 0), (0, 2), (0, -2)))
        return tone(BRONZE, 0.85 - (y - 29) * .015, 3, 6) if edge_ else tone(OXRED, 0.9 - (y - 30) * .025 - (x - 5) * .01, 1, 4)
    fill(a, SH, sh)                                                    # a plain shield on the near arm
    mine = (a != before).any(2) & (a[..., 3] > 0)
    pd = np.pad(mine, 1)
    near = pd[:-2, 1:-1] | pd[2:, 1:-1] | pd[1:-1, :-2] | pd[1:-1, 2:]
    a[near & (a[..., 3] == 0)] = (*LINE, 255)
    a[near & (before[..., 3] > 0) & ~mine & np.isin(kind, ("pad",)), :3] = LINE   # horns stand dark-edged against the shoulder
    for y in range(64):
        for x in range(64):
            if not inside(SH, x + .5, y + .5) and before[y, x, 3] and not mine[y, x]:
                if any(inside(SH, x + .5 + i, y + .5 + j) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    a[y, x, :3] = LINE
    return a, w


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    f, w = soldier()
    Image.fromarray(f).save(OUT / "E_0.png")
    im = Image.new("RGBA", (720, 450), (50, 50, 54, 255))
    d = ImageDraw.Draw(im)
    d.text((16, 8), "The Hornguard, facing east", fill="white", font=font(19))
    d.text((16, 40), "GAME SIZE", fill="white", font=font(12))
    im.alpha_composite(cell(f, 1), (16, 58))
    im.alpha_composite(cell(f, 2), (100, 58))
    d.text((270, 40), "enlarged", fill="white", font=font(12))
    im.alpha_composite(cell(f, 6), (270, 58))
    im.convert("RGB").save(OUT / "sheet.png")
    cell(f, 1).convert("RGB").save(OUT / "game_size.png")
    cell(f, 2).convert("RGB").save(OUT / "game_size_2x.png")
    vw = np.array(Image.open(ROOT / ".local/review/pl4/vault_giant/frames/E_0.png").convert("RGBA"))
    wk = Image.new("RGBA", (3 * 260, 260), (128, 128, 128, 255))
    for j, g in enumerate((w, vw, f)):
        wk.alpha_composite(cell(outline(g), 4), (j * 260, 0))
    wk.convert("RGB").save(OUT / "outline_three_working.png")
    p, q, v = w[..., 3] > 0, f[..., 3] > 0, vw[..., 3] > 0
    print("outline vs the base: %d only base, %d only ours; vs the Vault Warden: %d only his, %d only ours" % ((p & ~q).sum(), (q & ~p).sum(), (v & ~q).sum(), (q & ~v).sum()))


if __name__ == "__main__":
    main()
