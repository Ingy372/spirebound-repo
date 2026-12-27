#!/usr/bin/env python3
"""The Gilded Duelist's face, by hand, in the three views that show it. Only the face is touched, and every run
starts from the approved pictures themselves (art/shop/out/gilded_duelist_approved, the views of 26 December, commit
7c1608a0), never from a picture this file has already changed.

Jay, 2026-12-27: "it was looking good and i had approved the outfit, but the face was off. now we have 2 faces and the
outfit looks like it may have been changed as well." The west view had been redrawn (hat, plume and cape with it) and
the south face widened against the brown hair beside it, which then read as a second face. Now:
  east   the approved figure with the face of 27 December (brow, one eye, nose, a two-pixel moustache);
  south  the approved figure and face; only the hair on his shoulder beside the face is changed, to dark hair with
         an outline between it and his cheek, so it cannot be read as a second face;
  west   the approved figure; the face keeps its shape and takes the other views' skin, one eye and the moustache;
  north  the approved picture, untouched.

  python art/shop/duelist_face.py     -> art/shop/out/gilded_duelist_views/{E,S,N,W}_0.png, film_four_stand.png, approved_new.png
"""
from pathlib import Path

import numpy as np
from PIL import Image

D = Path(__file__).resolve().parent / "out" / "gilded_duelist_views"
C = {"L": "f6d0a8", "M": "deaa80", "D": "aa7054", "d": "8a5640",      # skin: lit, middle, shade, deep shade
     "h": "68442a", "H": "8c603a", "k": "462c1e",                      # his brown hair: middle, lit, dark
     "e": "181214", "o": "1e1411", "b": "2a1a14"}                      # eye, outline, beard

FACES = {
    # rows of letters from (x, y); a dot leaves the pixel as it is
    "E": (30, 33, ["khHHhhkD.",
                   "khHhkDDMD",
                   "khhhMLLMeM",
                   "khhkMLLLLL",
                   "khhkDMLLMM",
                   "khhkDMLHHM",      # the moustache: two mid-brown pixels under the nose, skin below (a dark bar read as a shout)
                   ".khkDDMLD.",
                   "..kkDDMDD"]),
    # south: the approved face, shaded with the middle and shade tones the east face uses (the face check wants one
    # skin in every view; the approved south face was nearly all the lit tone), and the brown hair on his shoulder,
    # right of the face: an outline between cheek and hair, and the hair dark
    "S": (29, 35, ["MMLLMMD",
                   "MLLLLMD",
                   "MeLLeMDkkk",
                   ".MLLLMDokhk",
                   ".DMLMDDokkh",
                   ".......ohkk",
                   "........kkh",
                   "........kkk"]),
    # west: the approved profile; the same skin as the other views, one eye, the moustache
    "W": (27, 34, [".DMLM",
                   ".MLLMD",
                   "MLLeLMD",
                   ".MLLMD",
                   ".HHLMD",
                   "..DMD"]),
}
BOX = {"E": (30, 33, 39, 40), "S": (29, 35, 39, 42), "W": (26, 34, 33, 39), "N": None}     # the part of each view this file may change


def rgba(h):
    return (int(h[:2], 16), int(h[2:4], 16), int(h[4:], 16), 255)


def main():
    import shutil
    import sys
    A = D.parent / "gilded_duelist_approved"
    shutil.copyfile(A / "N_0.png", D / "N_0.png")
    for v, (x0, y0, rows) in FACES.items():
        a = np.array(Image.open(A / f"{v}_0.png").convert("RGBA"))
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch != "." and a[y0 + j, x0 + i, 3]:                # never draws outside the figure
                    a[y0 + j, x0 + i] = rgba(C[ch])
        Image.fromarray(a).save(D / f"{v}_0.png")
        print("wrote", D / f"{v}_0.png")
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import motion as M
    row = np.zeros((64, 4 * 70, 4), np.uint8)                      # the page's picture, as outfit_motion.duelist_views lays it out
    for i, v in enumerate("ESNW"):
        row[:, i * 70:i * 70 + 64] = np.array(Image.open(D / f"{v}_0.png").convert("RGBA"))
    M.film([row, row], D / "film_four_stand.png", 600, z=3, title="The Gilded Duelist standing: east, south, north, west")
    # approved beside new: game size first, then four times, the heads eight times
    from PIL import ImageDraw
    z = 4
    sh = Image.new("RGBA", (4 * (64 + 2 * 64 * z + 30) + 10, 20 + 64 + 16 + 64 * z + 16 + 26 * 8 + 10), M.GREY)
    dr = ImageDraw.Draw(sh)
    for i, v in enumerate("ESNW"):
        x = 10 + i * (64 + 2 * 64 * z + 30)
        for k, (label, d) in enumerate((("approved", A), ("new", D))):
            im = Image.open(d / f"{v}_0.png").convert("RGBA")
            dr.text((x + k * 70, 4), (f"{'east south north west'.split()[i]}: " if k == 0 else "") + label, fill=(20, 20, 20, 255))
            sh.alpha_composite(im, (x + k * 70, 20))
            sh.alpha_composite(im.resize((64 * z, 64 * z), Image.NEAREST), (x + k * (64 * z + 6), 100))
            if v != "N":
                hx, hy = {"E": (24, 26), "S": (20, 26), "W": (20, 26)}[v]
                sh.alpha_composite(im.crop((hx, hy, hx + 26, hy + 26)).resize((26 * 8, 26 * 8), Image.NEAREST), (x + k * (26 * 8 + 6), 100 + 64 * z + 16))
    sh.save(D / "approved_new.png")


if __name__ == "__main__":
    main()
