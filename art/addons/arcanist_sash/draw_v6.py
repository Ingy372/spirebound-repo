"""The Magister's Sash, sixth drawing (DRAFT for the lead; south and east standing only, previews local).

The sash is the big shape now, not the book (the fifth pass showed a book this small cannot be both readable and on
the figure's slant). Band and brooch are the third drawing's. New:

- a large knot at the hip with one large wax seal pinned on it as its clasp;
- two long broad tails from the knot lying side by side down the robe as one violet panel, each with a fold and a
  gilt-edged swallowtail end; the knot itself stands out past the robe's edge at the hip;
- the book worn flat across the small of the back under the band: seen from the east as a thick slab behind the
  waist (cover, clasp, ember stone, page edge); from the south it is behind the body and does not show.

  python art/addons/arcanist_sash/draw_v6.py      writes local previews under .local/review/addons/sash/
"""
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import draw_v5 as W  # noqa: E402  (the band rows, parchment and leather)
V, D = W.V, W.D

V.FIX.update({"H": (164, 104, 214)})                 # the silk's highlight, on the knot and the folds
V.T.update({"w": ("torso", 6), "x": ("torso", 4), "z": ("torso", 2)})

KNOT = [".HMMN.",
        "HwwwxN",
        "MwYwzN",
        "MwwzzK",
        "NxzzKK",
        ".NKK.."]
# The two tails lie side by side down the robe on the figure's slant (each row one pixel further right), as one
# broad violet panel from the knot: gilt edge, lit silk, shadow side, a fold half way, gilt-edged swallowtail ends.
# (Tried first and dropped: tails hanging outside the outline, straight down or streaming out. At game size both
# read as a second pair of legs.)
TAILS = ["gMNgMN", "gHMgMN", "gMNgHM", "hNKgMN", "gMNhNK", "gMNgMN", "YgGgMN", "g.hYgG", "...g.h"]
BOOK_E = ["gIIIg",
          "IieiP",
          "GGYGP",
          "IiiiP",
          "gIIIq",
          "PPqPq",
          "qqrq"]


def tails(c, x, y):
    for j, row in enumerate(TAILS):
        V.grid(c, x + j, y + j, [row])


def south(c):
    V.band(c, W.BAND_S)
    V.grid(c, 41, 40, V.BROOCH)
    tails(c, 41, 55)
    V.grid(c, 38, 50, KNOT)


def east(c):
    V.band(c, W.BAND_E)
    V.grid(c, 37, 44, V.BROOCH)
    for j, row in enumerate(BOOK_E):
        V.grid(c, 25 + j // 2, 44 + j, [row])
    tails(c, 34, 55)
    V.grid(c, 31, 51, KNOT)


if __name__ == "__main__":
    loc = D.ART.parent / ".local" / "review" / "addons" / "sash"
    for d, fn in (("S", south), ("E", east)):
        c = D.Canvas("arcanist")
        fn(c)
        c.outline(keep_inside=V.EMPTY[d])
        Image.fromarray(c.px).save(loc / f"v6_{d}.png")
        for base in ("arcanist", "arcanist_m"):
            Image.fromarray(V.dressed(base, d, c.px)).save(loc / f"v6_{base}_{d}.png")
    print("drawn", loc)
