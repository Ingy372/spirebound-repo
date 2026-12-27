#!/usr/bin/env python3
"""HL18: the Vanguard's riding pose, fourth time, drawn FRESH over Tibia's own mounted pose (Jay, 2026-12-26: "why
does the character look so awkward? ... somethings going on with it"; lead: stop building the rider from our standing
figure).

What Tibia's mounted people have, read off the knight, hunter and mage facing east (look 131, 129, 130, mounted):
  * the head is about 11 px across and sits up and to the LEFT, well behind the hips, the whole figure leaning as
    one line down to the boot at the lower right; the box is 29 wide and 33 tall (ours was 32 by 34, head too big);
  * the back is short: about 12 px from the collar to the saddle;
  * BOTH arms show: the far one reaches forward along the top of the figure, the near one comes down from a
    shoulder plate at the lower left and its forearm runs forward under the chest; both hands end at the same
    column, where the reins are;
  * the thigh lies along the saddle and ends in a knee about 8 px in front of the hip; the shin drops only 5 px to a
    boot that points forward at the horse's belly; a strap and stirrup hang behind it.
Our Vanguard is painted part for part over that pose, as mounts are made on Tibia bases: brown hair and his face,
the navy tabard with a gold collar and trim, steel plates on the shoulders, steel arms and gauntlets, a navy skirt
over the thigh, a steel boot. The pose is Tibia's pixel for pixel; the materials, tones and trim are ours. Because
it is built on a Tibia frame, every picture stays under .local/ (Q199's rule).

  python art/sketches/hl18_rider_fresh.py      # -> .local/review/hl18/fresh/{E_0.png,sample.png}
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
OUT = ROOT / ".local" / "review" / "hl18" / "fresh"

LINE = (22, 18, 20)
NAVY = [(14, 24, 70), (24, 44, 116), (40, 68, 160), (62, 92, 190)]
STEEL = [(70, 76, 90), (128, 136, 150), (190, 198, 208), (236, 240, 244)]
DARKSTEEL = [(38, 42, 54), (66, 72, 88), (104, 112, 130), (150, 158, 174)]
GOLD = [(120, 84, 14), (200, 150, 40), (240, 204, 90)]
HAIR = [(70, 44, 22), (112, 72, 36), (150, 104, 58), (182, 134, 82)]
SKIN = [(150, 98, 74), (204, 150, 116), (238, 192, 156)]
HIDE = [(48, 28, 16), (92, 58, 30), (140, 92, 50)]
SKIRT = [(10, 18, 54), (18, 34, 92), (30, 54, 132)]
LEG = [(96, 104, 120), (120, 128, 144), (140, 148, 162), (170, 178, 190)]


def kind(p):
    if p[3] == 0:
        return "."
    h, s, v = colorsys.rgb_to_hsv(p[0] / 255, p[1] / 255, p[2] / 255)
    h *= 360
    if v < 0.2:
        return "#"
    if s < 0.16:
        return "g"
    if 200 <= h <= 280:
        return "b"
    if 38 <= h <= 60 and s > 0.55:
        return "y"
    if h <= 45 and s < 0.5 and v > 0.7:
        return "p"
    if h <= 45 and v >= 0.5:
        return "o"
    return "n"


def material(k, x, y):
    """which of OUR materials a pixel of Tibia's pose becomes, by what it is there and where it lies"""
    head = x <= 27 and 27 <= y <= 39
    if k == "#":
        return None
    if y <= 26:                                   # what the knight carries on his back: our far shoulder plate
        return STEEL
    if k == "y":
        return HAIR if head else GOLD             # the buckle at the belt is yellow too
    if k in "po" and head and x >= 21:
        return SKIN if k == "p" else (GOLD if x >= 25 else SKIN)
    if 40 <= y <= 47 and x <= 25:                 # the near shoulder plate: steel with a gold rim
        return STEEL if k == "b" else GOLD
    if k in "po":                                 # both arms and both hands: steel
        return STEEL
    if k == "n":
        return GOLD if (x <= 27 and y <= 38) else HIDE
    if k == "b":
        if (y <= 36 and x >= 31) or (x >= 36 and y <= 37):
            return DARKSTEEL                      # the cuffs at the hands
        if y >= 44 and x >= 31:
            return SKIRT                          # the thigh under the tabard's skirt: navy, as Tibia's knight's is blue, so the steel boot below it reads
        return NAVY
    if k == "g":
        return STEEL if y >= 50 else HIDE         # the boot: bright steel against the pony's flank
    return NAVY


def rider():
    with contextlib.redirect_stdout(io.StringIO()):
        import construct as C
        t = C.tibia_look(131, mounted=True).frames["E"][0]
    out = np.zeros_like(t)
    lum = (t[..., 0].astype(int) * 3 + t[..., 1] * 4 + t[..., 2]) / 8
    groups = {}
    for y in range(64):
        for x in range(64):
            k = kind(t[y, x])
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
            i = 0 if hi == lo else int(round((l - lo) / (hi - lo) * (len(ramp) - 1)))
            if ramp is STEEL:
                i = 2 if hi == lo else min(i, 2)                      # the brightest steel is kept for the lit edges laid by hand
            out[y, x] = (*ramp[i], 255)
    # ---- ours, by hand: the tabard's gold trim down the chest, a gold belt, a lit edge on each plate, the eye
    for x, y in ((29, 31), (30, 33), (30, 34), (31, 36), (31, 37)):
        if out[y, x, 3] and tuple(out[y, x, :3]) != LINE:
            out[y, x] = (*GOLD[2 if y % 2 else 1], 255)
    for x in range(27, 33):
        if out[39, x, 3] and tuple(out[39, x, :3]) != LINE:
            out[39, x] = (*GOLD[1], 255)
    for x, y in ((19, 41), (20, 41), (19, 42), (21, 25), (22, 25)):
        if out[y, x, 3] and tuple(out[y, x, :3]) != LINE:
            out[y, x] = (*STEEL[3], 255)
    return out


HAND = (36, 37)        # between his two hands, in the rider's own frame
SEAT = (31, 41)        # his hips, in the rider's own frame
OLD_ON_PONY = (0, -3)  # where both samples had him until 2026-12-27
ON_PONY = (-3, -3)     # Jay, 2026-12-27: "our rider needs to be slide back a few pixels"
PONY_NOSE = (56, 26)   # the red noseband on the Fell Pony's muzzle: "the horses red reign needs to connect at the red on its nose"


def cell(img, z):
    return img.resize((img.width * z, img.height * z), Image.NEAREST)


def sample():
    with contextlib.redirect_stdout(io.StringIO()):
        import construct as C
        import stage as S
        import hl18_rider_upright as OLD
        import hl10_crowned_calf as CALF
        tm, tr = C.tibia_look(392), S.load_rider("tibia:131")
        om = C.load_look("ours:fell_pony_c")
        g = S.ground_tile("grass")
        grey = np.zeros_like(g)
        grey[...] = (128, 128, 128, 255)
        tib = S.compose(tm, tr, "E", 0, grey, tm.shift)
        calf = CALF.calf()[0]
    OUT.mkdir(parents=True, exist_ok=True)
    r = rider()
    Image.fromarray(r).save(OUT / "E_0.png")

    def seated(mount, at, bridle, ring=True):
        """the mount, its own reins from its bridle to the hand point, then the rider over both"""
        c = Image.new("RGBA", (96, 96), (128, 128, 128, 255))
        c.alpha_composite(Image.fromarray(mount), (24, 24))
        reins = OLD.with_reins(np.zeros_like(r), (bridle[0] - at[0], bridle[1] - at[1]), hand=HAND)
        c.alpha_composite(Image.fromarray(reins), (24 + at[0], 24 + at[1]))
        if ring:
            ImageDraw.Draw(c).rectangle([24 + bridle[0] - 1, 24 + bridle[1] - 1, 24 + bridle[0], 24 + bridle[1]], fill=(*GOLD[2], 255))   # the bit ring
        c.alpha_composite(Image.fromarray(r), (24 + at[0], 24 + at[1]))
        return c.crop((16, 12, 92, 88))

    pony = seated(om.frames["E"][0], ON_PONY, PONY_NOSE, ring=False)
    old_at = (CALF.tx(35) - SEAT[0] + 2, CALF.ty(34) - SEAT[1] + 3)  # where he sat on the calf until 2026-12-27
    at = (old_at[0] - 3, old_at[1] - 2)                              # Jay: "slide back a few pixels ... and maybe rise up one or two"
    old_calf = seated(calf, old_at, CALF.CALF_BRIDLE)
    on_calf = seated(calf, at, CALF.CALF_BRIDLE)
    x0, y0, x1, y1 = Image.fromarray((np.array(tib)[..., :3] != 128).any(-1).astype(np.uint8) * 255).getbbox()
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    tib = tib.crop((cx - 38, cy - 38, cx + 38, cy + 38))
    cells = [("BEFORE: on the Crowned Calf", old_calf), ("NEW: 3 back, 2 up", on_calf),
             ("NEW: on the Fell Pony, 3 back", pony), ("Tibia's knight on Tibia's horse", tib)]
    W = 4 * 480
    im = Image.new("RGBA", (W, 76 + 30 + 76 * 6 + 60), (128, 128, 128, 255))
    d = ImageDraw.Draw(im)
    d.text((12, 6), "The Vanguard riding, facing east: sat further back. Game size first, then enlarged.", fill=(255, 255, 255))
    for i, (label, c) in enumerate(cells):
        im.alpha_composite(c, (12 + i * 480, 26))
        d.text((100 + i * 480, 56), label, fill=(255, 255, 255))
        im.alpha_composite(cell(c, 6), (12 + i * 480, 116))
    im.convert("RGB").save(OUT / "sample.png")
    ours = Image.new("RGBA", (2 * 480, 76 * 6 + 20), (128, 128, 128, 255))       # the same without Tibia's: for a fresh eye
    for i, (_, c) in enumerate(cells[1:3]):
        ours.alpha_composite(cell(c, 6), (10 + i * 480, 10))
    ours.convert("RGB").save(OUT / "ours_only.png")
    print(OUT / "sample.png")


if __name__ == "__main__":
    sample()
