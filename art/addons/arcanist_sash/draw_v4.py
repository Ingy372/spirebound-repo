"""The Magister's Sash, fourth pass (DRAFT for the lead; south and east standing only, previews local).

The band and brooch are the third drawing's (draw_v3.py), passed by the lead. The book is new: the lead, 2026-12-22,
on the third: "a flat square pasted at the hem, and its pale face is the brightest block on the figure". So it is an
open grimoire floating beside the flame hand, drawn on the figure's slant and seen from above: two page wings as a
rhombus, the far wing a tone darker, the dark cover's edge showing on the two near sides, a gilt spine end, a red
ribbon, two or three text ticks, warm parchment and never white, and ember motes rising between book and flame.
It sits outside the outline at hand height, so the silhouette changes at the middle of the figure.

SET ASIDE: a floating book breaks rule A10 (Jay, 2026-12-08: no pets, no floating things, no props). The lead
withdrew the request the same day; the worn tome is draw_v5.py. Kept only as the record of the parchment tones.

  python art/addons/arcanist_sash/draw_v4.py      writes local previews under .local/review/addons/sash/
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import draw_v3 as V  # noqa: E402
D = V.D

# warm parchment, never white (fixed here; into outfit_palettes.py when the drawing is passed)
V.FIX.update({"P": (226, 198, 142), "q": (196, 162, 106), "r": (168, 134, 88), "u": (104, 74, 46), "t": (70, 44, 30)})
V.T.update({"d": ("ink", 1), "I": ("ink", 4), "R": ("torso", 6), "x": ("torso", 3)})

# every second row lies one pixel further right: the slant of the figure
BOOK = ["dPPPPurrrrd",
        "dPtPqurrtrd",
        "dPPtqurtrrd",
        "dPtPqurrtrd",
        "dPPqqurrrrd",
        "IIIIIgIIIII",
        ".....Rx"]


def book(c, x, y):
    for j, row in enumerate(BOOK):
        V.grid(c, x + j // 2, y + j, [row])


def south(c):
    V.band(c, [(38, 44, "hNNKK"), (39, 44, "gMMNN"), (40, 43, "gMMNN"), (41, 43, "gMMNN"), (42, 42, "gMMNN"),
               (43, 42, "gMMNN"), (44, 41, "gMMNN"), (45, 41, "gMMNN"), (46, 41, "gMNNK"), (47, 41, "gMNNK"),
               (48, 42, "gMNNK"), (49, 42, "gNNKK"), (50, 43, "hNKK")])
    V.grid(c, 41, 40, V.BROOCH)
    book(c, 19, 52)
    for x, y, ch in ((31, 53, "e"), (33, 55, "E"), (32, 57, "e")):
        V.grid(c, x, y, [ch])


def east(c):
    V.band(c, [(42, 39, "hNNKK"), (43, 39, "gMMNN"), (44, 38, "gMMNN"), (45, 38, "gMMNN"), (46, 38, "gMMNN"),
               (47, 38, "gMMNN"), (48, 38, "gMMNN"), (49, 39, "gMNNK"), (50, 39, "gMNNK"), (51, 40, "gMNNK"),
               (52, 40, "gNNKK"), (53, 41, "hNKK")])
    V.grid(c, 37, 44, V.BROOCH)
    book(c, 49, 38)
    for x, y, ch in ((51, 46, "e"), (53, 47, "E"), (50, 48, "e")):
        V.grid(c, x, y, [ch])


if __name__ == "__main__":
    loc = D.ART.parent / ".local" / "review" / "addons" / "sash"
    for d, fn in (("S", south), ("E", east)):
        c = D.Canvas("arcanist")
        fn(c)
        c.outline(keep_inside=V.EMPTY[d])
        Image.fromarray(c.px).save(loc / f"v4_{d}.png")
        for base in ("arcanist", "arcanist_m"):
            Image.fromarray(V.dressed(base, d, c.px)).save(loc / f"v4_{base}_{d}.png")
    print("drawn", loc)
