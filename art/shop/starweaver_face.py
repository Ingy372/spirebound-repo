#!/usr/bin/env python3
"""The Starweaver's face, by hand, in the three views that show it (2026-12-27). Only the face is touched, and every
run starts from the approved pictures themselves (art/shop/out/starweaver_approved: her four views and the eight
pictures of her approved live loop), never from a picture this file has already changed.

Jay, 2026-12-27: "i feel like i already approved the old drawing and just needed the face to make sure it matched
tibia faces. this is a total redraw." The redraw (starweaver3) is dropped. Her skin is the brown of the approved east
picture, in every view (south and west had been drawn pale); her lilac hair, crescent and robe are not touched.
  east   a profile in place of a strip of tones: brow, one eye, a lit nose, a mouth, a shaded jaw;
  south  the approved face's shape in her own skin: two eyes, a lit nose, a mouth;
  west   the approved small profile in her own skin, one eye, a lit nose;
  north  the approved picture, untouched.

  python art/shop/starweaver_face.py   -> art/shop/out/starweaver_views/{E,S,W,N}_0.png, approved_new.png,
                                           art/shop/out/starweaver2_live/{f_NN.png, film.png, sheet.png}
"""
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
A = HERE / "out" / "starweaver_approved"
D = HERE / "out" / "starweaver_views"
LIVE = HERE / "out" / "starweaver2_live"
C = {"a": "c78969", "b": "af7154", "c": "915a43", "d": "724333", "e": "542c22", "k": "100c18"}   # her skin, lit to deep; the eye

FACES = {
    # (x, y, letters) rows; a dot leaves the pixel as it is
    "E": [(36, 33, "c"),
          (36, 34, "cbc"),
          (36, 35, "cbb"),
          (36, 36, "cbkb"),        # the eye, with skin in front of it
          (36, 37, "cbba"),        # the nose catches the light
          (36, 38, "dcbc"),
          (36, 39, "dcec"),        # the mouth
          (36, 40, "ddcd"),
          (36, 41, "dde")],
    "S": [(33, 38, "bbbcd"),
          (30, 39, "bakaakcde"),
          (31, 40, "baaabcde"),
          (32, 41, "beebdde"),
          (33, 42, "cddee")],
    "W": [(27, 38, "abcd"),
          (27, 39, "akbd"),
          (27, 40, "abcdd"),
          (28, 41, "dd")],
}
BOX = {"E": (36, 33, 39, 41), "S": (30, 38, 38, 42), "W": (27, 38, 31, 41)}      # the part of each view this file changes


def rgba(h):
    return (int(h[:2], 16), int(h[2:4], 16), int(h[4:], 16), 255)


def face(a, v):
    for x0, y, row in FACES[v]:
        for i, ch in enumerate(row):
            if ch != "." and a[y, x0 + i, 3]:                        # never draws outside the figure
                a[y, x0 + i] = rgba(C[ch])
    return a


def main():
    sys.path.insert(0, str(HERE))
    import motion as M
    shutil.copyfile(A / "N_0.png", D / "N_0.png")
    for v in "ESW":
        Image.fromarray(face(np.array(Image.open(A / f"{v}_0.png").convert("RGBA")), v)).save(D / f"{v}_0.png")
    frames = [face(np.array(Image.open(p).convert("RGBA")), "E") for p in sorted((A / "live").glob("f_*.png"))]
    M.write("starweaver2_live", frames, "The Starweaver (pretty): stars that light in turn", 140)
    # approved beside new: game size first, then four times, the heads ten times
    z = 4
    sh = Image.new("RGBA", (3 * (2 * 64 * z + 40) + 10, 20 + 64 + 16 + 64 * z + 16 + 20 * 10 + 10), M.GREY)
    dr = ImageDraw.Draw(sh)
    for i, v in enumerate("ESW"):
        x = 10 + i * (2 * 64 * z + 40)
        for k, (label, d) in enumerate((("approved", A), ("new", D))):
            im = Image.open(d / f"{v}_0.png").convert("RGBA")
            dr.text((x + k * 70, 4), (f"{'east south west'.split()[i]}: " if k == 0 else "") + label, fill=(20, 20, 20, 255))
            sh.alpha_composite(im, (x + k * 70, 20))
            sh.alpha_composite(im.resize((64 * z, 64 * z), Image.NEAREST), (x + k * (64 * z + 6), 100))
            hx, hy = {"E": (24, 26), "S": (24, 28), "W": (20, 28)}[v]
            sh.alpha_composite(im.crop((hx, hy, hx + 20, hy + 20)).resize((200, 200), Image.NEAREST), (x + k * 206, 100 + 64 * z + 16))
    sh.save(D / "approved_new.png")
    print("wrote", D / "approved_new.png")


if __name__ == "__main__":
    main()
