"""The Magister's Sash, third drawing (DRAFT for the lead; south and east standing only, previews local).

The lead on the second drawing, 2026-12-22: at game size it was "a string of violet beads on an already ornate
robe"; Tibia's second addons change the figure's OUTLINE with one or two big simple shapes. So:

- the tome is the hero: a thick grimoire nine pixels square hanging on a short gilt chain outside the robe's outline
  at the hip: dark ink leather, a broad gilt clasp band, a bright page block on two sides, one glowing ember stone
  on the cover, and three ember motes rising from it toward the flame hand;
- the sash carries it: one broad band, five pixels, deep violet in two tones with a single gilt edge, no stitches,
  and one large round brooch with an ember stone where it crosses the chest;
- nothing smaller than two pixels except highlights and the motes; no hanging seals.

Nothing here is in the game or the overlay pipeline (draw.py is still what arcanist_n2 builds).

  python art/addons/arcanist_sash/draw_v3.py      writes local previews under .local/review/addons/sash/
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import drawlib as D  # noqa: E402

# deep violet silk and the ember colours (fixed here; they go into outfit_palettes.py when the drawing is passed)
FIX = {"M": (124, 66, 176), "N": (78, 38, 124), "K": (44, 20, 76),
       "E": (255, 236, 150), "e": (255, 150, 40), "f": (206, 74, 20)}
T = {"g": ("gilt", 6), "G": ("gilt", 4), "h": ("gilt", 2), "Y": ("gilt", 7),
     "P": ("page", 7), "q": ("page", 5), "r": ("page", 3),
     "I": ("ink", 5), "i": ("ink", 3), "d": ("ink", 1)}

TOME = ["dIIIIIiPq",
        "dIiiiiiPq",
        "dIigggiPq",
        "dIgeEgiPq",       # the ember stone in its gilt setting
        "gYYefYYYg",       # the clasp band, two rows, right across the cover and the pages
        "GGGgGGGGh",
        "dIigggiPq",
        "dddddddPq",
        "rPPPPPPPq"]       # the page block along the foot
BROOCH = [".gYg.",
          "gYeYG",
          "YeEfG",
          "gGfGh",
          ".Ghh."]


def grid(c, x0, y0, rows):
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch not in ". ":
                c.put(x0 + i, y0 + j, FIX[ch] + (255,) if ch in FIX else c.col(*T[ch]))


def band(c, rows):
    for y, x, pat in rows:
        grid(c, x, y, [pat])


def chain(c, pts):
    for x, y in pts:
        grid(c, x, y, ["gG"])


def south(c):
    band(c, [(38, 44, "hNNKK"), (39, 44, "gMMNN"), (40, 43, "gMMNN"), (41, 43, "gMMNN"), (42, 42, "gMMNN"),
             (43, 42, "gMMNN"), (44, 41, "gMMNN"), (45, 41, "gMMNN"), (46, 41, "gMNNK"), (47, 41, "gMNNK"),
             (48, 42, "gMNNK"), (49, 42, "gNNKK"), (50, 43, "hNKK")])
    grid(c, 41, 40, BROOCH)
    chain(c, [(42, 51), (41, 52), (40, 53)])
    grid(c, 36, 54, TOME)
    for x, y, ch in ((34, 52, "e"), (33, 55, "E"), (35, 57, "e")):      # ember motes, toward the flame hand
        grid(c, x, y, [ch])


def east(c):
    band(c, [(42, 39, "hNNKK"), (43, 39, "gMMNN"), (44, 38, "gMMNN"), (45, 38, "gMMNN"), (46, 38, "gMMNN"),
             (47, 38, "gMMNN"), (48, 38, "gMMNN"), (49, 39, "gMNNK"), (50, 39, "gMNNK"), (51, 40, "gMNNK"),
             (52, 40, "gNNKK"), (53, 41, "hNKK")])
    grid(c, 37, 44, BROOCH)
    chain(c, [(36, 52), (35, 53)])
    grid(c, 26, 54, TOME)
    for x, y, ch in ((24, 52, "e"), (29, 51, "E"), (23, 56, "e")):
        grid(c, x, y, [ch])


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
    for d, fn in (("S", south), ("E", east)):
        c = D.Canvas("arcanist")
        fn(c)
        c.outline(keep_inside=EMPTY[d])
        Image.fromarray(c.px).save(loc / f"v3_{d}.png")
        for base in ("arcanist", "arcanist_m"):
            Image.fromarray(dressed(base, d, c.px)).save(loc / f"v3_{base}_{d}.png")
            Image.fromarray(dressed(base, d)).save(loc / f"v0_{base}_{d}.png")
    print("drawn", loc)
