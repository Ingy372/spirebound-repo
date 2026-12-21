#!/usr/bin/env python3
"""The four class outfits beside Tibia's knight, hunter, mage and druid, as in the 2026-12-06 review, plus the
review's numbers for both. Work by looking at these after every change (art/OUTFIT_RULES.md P8).

    python tools/art_outfit_review.py                       # the four base outfits
    python tools/art_outfit_review.py vanguard ranger       # some of them

Writes (Jay's PC only: they hold Tibia's sprites, so they live in .local/ and never go in git):
    .local/review/outfits_stand.png    standing N E S W, ours | Tibia's, 6x
    .local/review/outfits_walk_S.png   all 8 walk frames facing south, ours above Tibia's, 6x
    .local/review/outfits_walk_E.png   ...facing east
    .local/review/outfits_walk_N.png / _W.png
Tibia's frames come from tools/art_refs.py (.local/artref/ref_<knight|hunter|mage|druid>.png: rows N/E/S/W,
columns stand + 8 walk, 64 px cells).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "art" / "pipeline"))
from check_creature import person_stats  # noqa: E402

PAIRS = {"vanguard": "knight", "ranger": "hunter", "arcanist": "mage", "mystic": "druid"}
OUT = ROOT / ".local" / "review"
BG = (150, 150, 150, 255)
Z = 6
CROP = (8, 8, 64, 64)                     # people fill the canvas's lower-right 56x56


def ours(name):
    return {(d, f): np.array(Image.open(ROOT / "art" / "output" / name / "frames" / f"{d}_{f}.png").convert("RGBA"))
            for d in "NESW" for f in range(9)}


def tibia(name):
    im = np.array(Image.open(ROOT / ".local" / "artref" / f"ref_{name}.png").convert("RGBA"))
    return {(d, f): im[r * 64:(r + 1) * 64, f * 64:(f + 1) * 64] for r, d in enumerate("NESW") for f in range(9)}


def cell(a):
    im = Image.fromarray(a).crop(CROP)
    bg = Image.new("RGBA", im.size, BG)
    bg.alpha_composite(im)
    return bg.resize((im.width * Z, im.height * Z), Image.NEAREST)


def main(names):
    OUT.mkdir(parents=True, exist_ok=True)
    cw = (CROP[2] - CROP[0]) * Z
    ch = (CROP[3] - CROP[1]) * Z
    sets = [(n, ours(n), PAIRS[n], tibia(PAIRS[n])) for n in names]
    # standing
    img = Image.new("RGB", (8 * cw + 60, len(sets) * ch + 30), (60, 60, 60))
    dr = ImageDraw.Draw(img)
    dr.text((10, 8), "standing N E S W: ours | Tibia's (reference only, never shipped)", fill=(240, 240, 240))
    for r, (n, o, t, tf) in enumerate(sets):
        for c, d in enumerate("NESW"):
            img.paste(cell(o[d, 0]), (c * cw, 30 + r * ch))
            img.paste(cell(tf[d, 0]), (60 + (4 + c) * cw, 30 + r * ch))
    img.save(OUT / "outfits_stand.png")
    for d in "SENW":
        img = Image.new("RGB", (8 * cw, 2 * len(sets) * ch + 30), (60, 60, 60))
        ImageDraw.Draw(img).text((10, 8), f"walk facing {d}, 8 frames: ours above Tibia's (reference only)",
                                 fill=(240, 240, 240))
        for r, (n, o, t, tf) in enumerate(sets):
            for f in range(1, 9):
                img.paste(cell(o[d, f]), ((f - 1) * cw, 30 + 2 * r * ch))
                img.paste(cell(tf[d, f]), ((f - 1) * cw, 30 + (2 * r + 1) * ch))
        img.save(OUT / f"outfits_walk_{d}.png")
    keys = ["cover", "width", "outline", "colour", "motion_N", "motion_E", "motion_S", "motion_W"]
    print(f"{'':10}" + "".join(f"{k:>10}" for k in keys))
    for n, o, t, tf in sets:
        for label, fr in ((n, o), (t, tf)):
            st = person_stats(fr)
            print(f"{label:10}" + "".join(f"{st[k]:>10.2f}" if isinstance(st[k], float) else f"{st[k]:>10}" for k in keys))
    print(f"wrote {OUT}/outfits_stand.png, outfits_walk_[SENW].png")


if __name__ == "__main__":
    main(sys.argv[1:] or list(PAIRS))
