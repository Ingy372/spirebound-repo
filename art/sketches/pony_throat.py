#!/usr/bin/env python3
"""The Fell Pony, east standing frame: the one place Jay marked, reworked (2026-12-23: "this is the area that is
messed up and needs work. everything else on the pony is good.").

  python art/sketches/pony_throat.py     # -> .local/review/pony_head/pony_throat_sheet.png and fell_pony_c_E_0_throat.png

His crop (.local/artref/jay/2026-12-23_pony_bad_area.png, a 6x screen grab) matches the frame at x 40-57, y 24-41:
the underside of the jaw, the throat, and the front of the neck down to the breast strap. What was wrong there: a
notch of background cut up behind a square jaw corner, and a neck front that ran back in under the jaw, forward again
and then straight down. Now the jaw's underside rounds up into the throat and the neck's front falls from it in one
line that swells a pixel forward toward the chest; the shade under the jaw is laid as one shadow.
Only the pixels listed in NEW change. The installed frame is not touched: the result is written beside the sheet.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent.parent
SRC = ROOT / "art" / "output" / "fell_pony_c" / "frames" / "E_0.png"
CROP = ROOT / ".local" / "artref" / "jay" / "2026-12-23_pony_bad_area.png"
OUT = ROOT / ".local" / "review" / "pony_head"
BOX = (40, 24, 58, 42)
C = {"o": (0x10, 0x0a, 0x08), "1": (0x21, 0x16, 0x11), "2": (0x30, 0x21, 0x18), "3": (0x44, 0x2e, 0x20), ".": None}
# rows of the reworked place, from column 42: o outline, 1-3 the coat's own dark, mid-dark and mid tones, . background
NEW = {27: "33221122222",      # x 42-52: the notch is closed; the shade under the jaw starts here
       28: "3322111111",       # x 42-51: the jaw's underside runs back into the throat with no corner cut behind it
       29: "322211ooooo",      # x 42-52: the jaw's underline, and the throat turning down from it
       30: "22221o",           # one step back: the turn from jaw to neck is a curve, not a square corner
       31: "2221o",
       32: "2221o",
       33: "2221o",
       34: "2221o",
       35: "22211o",           # the neck's front swells a pixel forward toward the chest
       36: "22211o",
       37: "22111o",
       38: "22111o"}


def reworked():
    a = np.array(Image.open(SRC).convert("RGBA"))
    for y, row in NEW.items():
        for i, ch in enumerate(row):
            a[y, 42 + i] = (0, 0, 0, 0) if C[ch] is None else (*C[ch], 255)
    return a


def big(a, box, z):
    im = Image.fromarray(a).crop(box)
    bg = Image.new("RGBA", im.size, (150, 150, 150, 255))
    bg.alpha_composite(im)
    return bg.resize((im.width * z, im.height * z), Image.Resampling.NEAREST)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    old = np.array(Image.open(SRC).convert("RGBA"))
    new = reworked()
    Image.fromarray(new).save(OUT / "fell_pony_c_E_0_throat.png")
    ch = np.argwhere((old != new).any(-1))
    print(f"{len(ch)} pixels changed, x {ch[:, 1].min()}-{ch[:, 1].max()}, y {ch[:, 0].min()}-{ch[:, 0].max()}")
    crop = Image.open(CROP).convert("RGBA").resize((144, 144), Image.Resampling.NEAREST)
    sh = Image.new("RGBA", (3 * 160 + 2 * 204 + 150, 250), (150, 150, 150, 255))
    d = ImageDraw.Draw(sh)
    for i, (t, im) in enumerate((("Jay's crop", crop), ("the same place now, 8x", big(old, BOX, 8)), ("reworked, 8x", big(new, BOX, 8)))):
        d.text((10 + i * 160, 6), t, fill=(0, 0, 0))
        sh.alpha_composite(im, (10 + i * 160, 22))
    for i, (t, a) in enumerate((("the pony before, 3x", old), ("after, 3x", new))):
        x = 490 + i * 270
        d.text((x, 6), t, fill=(0, 0, 0))
        sh.alpha_composite(big(a, (0, 0, 64, 64), 3), (x, 22))
        sh.alpha_composite(big(a, (0, 0, 64, 64), 1), (x + 196, 150))
    sh.convert("RGB").save(OUT / "pony_throat_sheet.png")
    print(OUT / "pony_throat_sheet.png")


if __name__ == "__main__":
    main()
