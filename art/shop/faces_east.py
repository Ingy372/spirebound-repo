#!/usr/bin/env python3
"""The stored face (art/heads/face.py, art/FACE_RULES.md) set into the approved Gilded Duelist and Frostpelt Hunter,
facing east, standing. Approved art is kept: each starts from his approved east picture and only the face's box
changes (keepcheck), and the same patch is laid on every frame of the approved live loop.

  Duelist   the noble face, his own skin (one tone added between his two lightest so the face has its four steps).
            Skin the stored face has no cell for becomes his hair (left and top) or outline (right).
  Hunter    the citizen face. His hood showed four rows of face. The two eyes stand five rows apart and need a row
            of skin beyond each, so the hood's mouth is opened by two rows above and one below. The fur collar still
            covers the jaw, and the hood the hair.

  python art/shop/faces_east.py   -> art/shop/out/gilded_duelist_noble, art/shop/out/frostpelt_hunter_citizen
"""
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "out"
sys.path.insert(0, str(ROOT / "art" / "heads"))
from face import HEADS, EYE, OUTLINE          # noqa: E402

# name: (approved east, live folder, head, where the head's 16 x 16 square sits, skin a..d, box of the face,
#        extra pixels inside the box: (x, y, colour))
HAIR, HAIR_D, LINE = (0x68, 0x44, 0x2a), (0x46, 0x2c, 0x1e), (0x1e, 0x14, 0x11)
PIECES = {
    "gilded_duelist_noble": dict(
        src=OUT / "gilded_duelist_approved" / "E_0.png", live=OUT / "gilded_duelist_live", head="noble", at=(26, 29),
        skin=[(0xaa, 0x70, 0x54), (0xde, 0xaa, 0x80), (0xea, 0xbd, 0x94), (0xf6, 0xd0, 0xa8)], box=(34, 33, 39, 41),
        extra=[(35, 33, HAIR), (36, 33, HAIR), (37, 33, HAIR),                       # the old forehead row is fringe now
               (34, 34, HAIR), (35, 34, HAIR), (38, 34, LINE),
               (34, 35, HAIR), (35, 35, HAIR), (39, 35, LINE),
               (34, 36, HAIR), (39, 36, LINE), (34, 37, HAIR), (34, 38, HAIR),
               (34, 39, HAIR), (35, 39, HAIR_D), (34, 40, HAIR_D), (35, 40, HAIR_D), (39, 40, LINE),
               (34, 41, HAIR_D), (35, 41, HAIR_D), (38, 41, LINE)]),
    "frostpelt_hunter_citizen": dict(
        src=OUT / "frostpelt_views" / "E_0.png", live=OUT / "frostpelt_hunter_live", head="citizen", at=(26, 32),
        skin=[(0x96, 0x5c, 0x46), (0xc7, 0x89, 0x69), (0xd5, 0x9c, 0x7a), (0xe2, 0xb0, 0x8c)], box=(34, 35, 39, 42),
        # The lead, 2026-12-27: "the eyes sit on the top and bottom edge of the opening and melt into the outline, so he
        # looks like a blank patch. Open the hood's mouth by one row above and one below so there is skin beyond each eye."
        only=lambda x, y: (y >= 36 and not (x == 39 and y >= 40)),                   # the hood covers the hair, the fur collar the jaw
        extra=[(36, 35, LINE), (37, 35, LINE), (35, 36, LINE), (38, 36, LINE), (39, 37, LINE)]),
}


def patch(a, P):
    pal = {"e": EYE}
    pal.update(zip("abcd", P["skin"]))
    ox, oy = P["at"]
    x0, y0, x1, y1 = P["box"]
    for y, row in enumerate(HEADS[P["head"]]["E"]):
        for x, ch in enumerate(row):
            X, Y = ox + x, oy + y
            if ch in pal and x0 <= X <= x1 and y0 <= Y <= y1 and P.get("only", lambda *_: True)(X, Y):
                a[Y, X] = (*pal[ch], 255)
    for x, y, c in P["extra"]:
        a[y, x] = (*c, 255)
    return a


def main():
    for name, P in PIECES.items():
        d = OUT / name
        d.mkdir(parents=True, exist_ok=True)
        base = np.array(Image.open(P["src"]).convert("RGBA"))
        new = patch(base.copy(), P)
        Image.fromarray(new).save(d / "E_0.png")
        for v in "NW":
            Image.open(P["src"].parent / f"{v}_0.png").save(d / f"{v}_0.png")     # only so the face check has four directions
        Image.fromarray(np.ascontiguousarray(new.transpose(1, 0, 2))).save(d / "S_0.png")   # east flipped corner to corner by the computer, for
                                                                                              # the check only: his south is not part of this piece yet
        r = subprocess.run([sys.executable, str(ROOT / "art" / "workbench" / "keepcheck.py"), str(P["src"]), str(d / "E_0.png"), "--box", *map(str, P["box"])], capture_output=True, text=True)
        print(name, "standing:", r.stdout.strip())
        x0, y0, x1, y1 = P["box"]
        same, lines, frames = [], set(), []
        for i, f in enumerate(sorted(P["live"].glob("f_*.png"))):
            old = np.array(Image.open(f).convert("RGBA"))
            same.append(bool((old[y0:y1 + 1, x0:x1 + 1] == base[y0:y1 + 1, x0:x1 + 1]).all()))
            fr = patch(old.copy(), P)
            Image.fromarray(fr).save(d / f.name)
            Image.fromarray(fr).save(d / f"E_{i + 1}.png")                         # the same, named for the face check
            r = subprocess.run([sys.executable, str(ROOT / "art" / "workbench" / "keepcheck.py"), str(f), str(d / f.name), "--box", *map(str, P["box"])], capture_output=True, text=True)
            lines.add(r.stdout.strip())
            frames.append(fr)
        print(name, "live frames whose face box was the standing picture's:", same, "; keep check on each:", sorted(lines))
        G = (128, 128, 128, 255)
        sh = Image.new("RGBA", (12 + 2 * (64 + 12 + 192 + 12 + 384 + 24), 26 + 384 + 12), G)
        dr = ImageDraw.Draw(sh)
        for i, (label, pic) in enumerate((("approved", base), ("with the " + P["head"] + " face", new))):
            x = 12 + i * (64 + 12 + 192 + 12 + 384 + 24)
            t = Image.new("RGBA", (64, 64), G)
            t.alpha_composite(Image.fromarray(pic))
            dr.text((x, 6), label + ": game size, three times, the head large", fill=(20, 20, 20, 255))
            sh.paste(t, (x, 26))
            sh.paste(t.resize((192, 192), Image.NEAREST), (x + 76, 26))
            hx, hy = P["box"][0] - 9, P["box"][1] - 9
            sh.paste(t.crop((hx, hy, hx + 24, hy + 24)).resize((384, 384), Image.NEAREST), (x + 280, 26))
        sh.save(d / "sheet.png")
        g = []
        for fr in frames:
            t = Image.new("RGBA", (64 + 12 + 192, 192), G)
            t.alpha_composite(Image.fromarray(fr), (0, 0))
            t.alpha_composite(Image.fromarray(fr).resize((192, 192), Image.NEAREST), (76, 0))
            g.append(t)
        g[0].save(d / "film.png", save_all=True, append_images=g[1:], duration=120, loop=0)


if __name__ == "__main__":
    main()
