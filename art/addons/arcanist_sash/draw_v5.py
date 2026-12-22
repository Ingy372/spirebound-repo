"""The Magister's Sash, fifth pass (DRAFT for the lead; south and east standing only, previews local).

Band and brooch are the third drawing's (draw_v3.py), passed by the lead. The tome is WORN (rule A10: nothing
floats): a thick closed grimoire strapped to the sash's end at the hip, lying on the robe on the figure's slant as a
true rhombus (every row one pixel further right), half of it over the robe's edge so the outline breaks at hip
height. Dark ink cover with gilt corners and a gilt clasp band, one ember stone, a thick parchment page edge on the
two near sides, a red ribbon marker hanging, and a leather strap with a gilt buckle up to the band. No motes.

  python art/addons/arcanist_sash/draw_v5.py      writes local previews under .local/review/addons/sash/
"""
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import draw_v3 as V  # noqa: E402
D = V.D

V.FIX.update({"P": (226, 198, 142), "q": (196, 162, 106), "r": (150, 116, 74),      # parchment, never white
              "L": (122, 78, 44), "l": (74, 44, 26)})                                # the strap's leather
V.T.update({"I": ("ink", 4), "i": ("ink", 2), "d": ("ink", 1), "R": ("torso", 6), "x": ("torso", 3)})

TOME = ["gIIIIgPq",
        "IiiiiIPq",
        "IigeiIPq",        # the ember stone
        "YGGEGGYg",        # the clasp band, over the page edge to its catch
        "IiigiIPq",
        "gIIIIgPq",
        "PPqPPqPq",        # the page block along the near side
        "qqrqqrqr"]


def tome(c, x, y):
    for j, row in enumerate(TOME):
        V.grid(c, x + j, y + j, [row])
    V.grid(c, x + 10, y + 8, ["R", "x"])            # the ribbon marker


BAND_S = [(38, 44, "hNNKK"), (39, 44, "gMMNN"), (40, 43, "gMMNN"), (41, 43, "gMMNN"), (42, 42, "gMMNN"),
          (43, 42, "gMMNN"), (44, 41, "gMMNN"), (45, 41, "gMMNN"), (46, 41, "gMNNK"), (47, 41, "gMNNK"),
          (48, 42, "gMNNK"), (49, 42, "gNNKK"), (50, 43, "hNKK")]
BAND_E = [(42, 39, "hNNKK"), (43, 39, "gMMNN"), (44, 38, "gMMNN"), (45, 38, "gMMNN"), (46, 38, "gMMNN"),
          (47, 38, "gMMNN"), (48, 38, "gMMNN"), (49, 39, "gMNNK"), (50, 39, "gMNNK"), (51, 40, "gMNNK"),
          (52, 40, "gNNKK"), (53, 41, "hNKK")]


def south(c):
    V.band(c, BAND_S)
    V.grid(c, 41, 40, V.BROOCH)
    V.grid(c, 41, 51, ["Ll", "gY", "Ll"])           # strap and buckle from the band's end to the tome
    tome(c, 36, 54)


def east(c):
    V.band(c, BAND_E)
    V.grid(c, 37, 44, V.BROOCH)
    V.grid(c, 36, 51, ["LgL", "lYl"])
    tome(c, 28, 51)


if __name__ == "__main__":
    loc = D.ART.parent / ".local" / "review" / "addons" / "sash"
    for d, fn in (("S", south), ("E", east)):
        c = D.Canvas("arcanist")
        fn(c)
        c.outline(keep_inside=V.EMPTY[d])
        Image.fromarray(c.px).save(loc / f"v5_{d}.png")
        for base in ("arcanist", "arcanist_m"):
            Image.fromarray(V.dressed(base, d, c.px)).save(loc / f"v5_{base}_{d}.png")
    print("drawn", loc)
