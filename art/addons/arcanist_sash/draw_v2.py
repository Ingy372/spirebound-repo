"""The Magister's Sash, second drawing (DRAFT for the lead; south and east standing only, previews local).

Jay on the first drawing, 2026-12-22: "sash needs more detail. its close, but it looks a little weird rather than
cool." The first was a pale stripe laid over the figure with its tome hung off beside the arm. This one is worn:

- the band is violet silk in three tones with a gilt border each side, and a line of pale rune stitches down it;
  it comes out from under the mantle's edge at the left shoulder, swells over the chest and narrows where it turns
  round the waist at the right hip (the figure's body runs down and to the right on the canvas, so the band is
  nearly upright and everything that hangs, hangs down and to the right);
- a gilt brooch set with a pale-blue stone pins it on the chest;
- two wax seals hang from it as pendants on gilt cords;
- at the hip it ties in a knot with two tails, each ending in a gilt tassel, lying down the robe;
- the tome hangs from the knot on a leather strap against the thigh: a leather spine, an ink cover with gilt corner
  pieces, a stone in a gilt setting, the clasp band, pages on two sides and a red ribbon marker.

Nothing here is in the game or the overlay pipeline: draw.py and its S/E/N/W pictures stay as committed until the
lead has passed this.

  python art/addons/arcanist_sash/draw_v2.py      writes local previews under .local/review/addons/sash/
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import drawlib as D  # noqa: E402

# violet silk (a new colour for the class; goes into outfit_palettes.py as "silk" when the drawing is passed)
SILK = {"L": (186, 136, 226), "M": (128, 74, 184), "N": (86, 44, 136), "K": (48, 22, 84)}
T = {"g": ("gilt", 6), "G": ("gilt", 4), "h": ("gilt", 2), "Y": ("gilt", 7),
     "p": ("page", 7), "q": ("page", 5), "r": ("page", 3),
     "w": ("torso", 5), "x": ("torso", 3), "z": ("torso", 1), "R": ("torso", 6),
     "I": ("ink", 6), "i": ("ink", 3), "d": ("ink", 1),
     "s": ("cover", 6), "t": ("cover", 3), "m": ("gem", 4), "e": ("emberstone", 5)}

TOME = ["sgIIgp",
        "sIIIip",
        "sIYmip",          # a pale stone in a gilt setting
        "tGGGYp",          # the clasp band
        "sIiiip",
        "tgddgq",
        ".qpRq.",          # pages along the foot, and the ribbon marker
        "...x.."]
SEAL = ["wwx",
        "wYz",
        "xzz"]
BROOCH = ["gYg",
          "YmG",
          "gGh"]
KNOT = ["LLM",
        "LMN",
        "MNK"]


def grid(c, x0, y0, rows):
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch not in ". ":
                c.put(x0 + i, y0 + j, SILK[ch] + (255,) if ch in SILK else c.col(*T[ch]))


def band(c, rows):
    """rows: (y, x of the left border, pattern). The silk is lit on its left, the side the light comes from."""
    for y, x, pat in rows:
        grid(c, x, y, [pat])


def tail(c, pts, tassel):
    """A tail of the knot lying down the robe: a lit pixel with its shadow under it, then a gilt tassel."""
    for x, y in pts:
        grid(c, x, y, ["L", "N"])
    grid(c, tassel[0], tassel[1], ["Y", "G", "h"])


def south(c):
    band(c, [(38, 44, "hNNKh"),            # in the shadow of the mantle's edge it comes out from under
             (39, 44, "gLpNG"), (40, 43, "gLMNG"), (41, 43, "gLMNG"), (42, 42, "gLMNG"),
             (43, 42, "gLpNG"), (44, 41, "gLMNG"), (45, 41, "gMpNG"),      # a fold where the chest turns
             (46, 41, "gLMNh"), (47, 41, "gLpNG"), (48, 42, "gMNKG"),      # narrower and darker round the waist
             (49, 42, "gMpKh"), (50, 43, "gMKh")])
    grid(c, 43, 40, BROOCH)
    grid(c, 47, 43, ["h"]); grid(c, 47, 44, SEAL)                 # the upper seal on its cord
    grid(c, 46, 47, ["h"]); grid(c, 46, 48, SEAL)                 # the lower seal
    grid(c, 43, 51, KNOT)
    tail(c, [(46, 52), (47, 53), (48, 53), (49, 54), (50, 55)], (51, 56))
    tail(c, [(46, 54), (47, 55), (48, 56), (49, 57)], (50, 58))
    grid(c, 42, 53, ["t"])                                        # the strap
    grid(c, 38, 54, TOME)


def east(c):
    band(c, [(42, 39, "hNNKh"),
             (43, 39, "gLpNG"), (44, 38, "gLMNG"), (45, 38, "gLMNG"), (46, 38, "gLMNG"),
             (47, 38, "gLpNG"), (48, 38, "gLMNG"), (49, 39, "gMpNG"),
             (50, 39, "gLMNh"), (51, 40, "gMNKG"), (52, 40, "gMpKh"), (53, 41, "gMKh")])
    grid(c, 39, 44, BROOCH)
    grid(c, 37, 46, ["h"]); grid(c, 35, 47, SEAL)                 # two seals strung on one cord, away from the flame
    grid(c, 37, 50, ["h"]); grid(c, 35, 51, SEAL)
    grid(c, 41, 54, KNOT)
    tail(c, [(44, 55), (45, 56), (46, 56), (47, 57), (48, 58)], (49, 59))
    tail(c, [(44, 57), (45, 58), (46, 59), (47, 60)], (48, 61))
    grid(c, 40, 56, ["t"])
    grid(c, 35, 56, TOME)


EMPTY = {d: D.empty_of("arcanist", d) & D.empty_of("arcanist_m", d)
         & D.empty_of("arcanist_a1", d) & D.empty_of("arcanist_m_a1", d) for d in "SE"}


def dressed(base, d, piece=None):
    out = np.array(Image.open(D.ART / "output" / base / "frames" / f"{d}_0.png").convert("RGBA"))
    layers = [np.array(Image.open(D.ART / "output" / f"{base}_a1" / "frames" / f"{d}_0.png").convert("RGBA"))]
    if piece is not None:
        layers.append(piece)
    for a in layers:
        m = a[..., 3] > 0
        out[m] = a[m]
    return out


if __name__ == "__main__":
    loc = D.ART.parent / ".local" / "review" / "addons" / "sash"
    loc.mkdir(parents=True, exist_ok=True)
    new = {}
    for d, fn in (("S", south), ("E", east)):
        c = D.Canvas("arcanist")
        fn(c)
        c.outline(keep_inside=EMPTY[d])
        new[d] = c.px.copy()
        Image.fromarray(c.px).save(loc / f"v2_{d}.png")
    for base in ("arcanist", "arcanist_m"):
        for d in "SE":
            Image.fromarray(dressed(base, d, new[d])).save(loc / f"v2_{base}_{d}.png")
            old = np.array(Image.open(HERE / f"{d}.png").convert("RGBA"))
            Image.fromarray(dressed(base, d, old)).save(loc / f"v1_{base}_{d}.png")
    print("drawn", loc)
