#!/usr/bin/env python3
"""The Fell Pony's head and neck, east standing frame only: three sketches for Jay's pick through the lead
(Jay, 2026-12-23: "the fell pony was never approved. i dont like the neck/head area still.").

  python art/sketches/pony_head.py     # sheet -> .local/review/pony_head/pony_head_sketches.png (local: Tibia 435 beside)

The pony's body is left exactly as it is; only what is ahead of the withers is taken off and drawn again as one
shape each time (art/JAY_SAID.md, the pony lines: a neck too thick, then a bubble under the jaw from a patch, then
"a few pixel to skinny"; one smooth underline, neither a wedge nor a stalk). Nothing is installed.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "art" / "workbench"))
from pixkit import H, Pix  # noqa: E402

OUT = ROOT / ".local" / "review" / "pony_head"
COAT = H("#100a08 #211611 #302118 #442e20 #5f422c #6f5036 #845f40 #a07c58")
MANE = H("#0a090c #141318 #24252f #3a3d4d #50556a #686f86 #8890a6 #a8b0c4")
RED = H("#2c0a10 #54141e #7c1c24 #a8282a #ce3e36 #de5a4c #ea7a68 #f4a090")
GOLD = H("#3a2408 #926626 #b07e30 #ce9c3c #dcb458 #e8c878 #f2dc9c #fbf0c4")

IDEAS = {
    "A": dict(text="Arched: the neck rises in one curve to the poll and the head hangs from it, nose down, as Tibia's horse carries it",
              neck=[(33, 29), (36, 24.6), (39.6, 20), (44, 15.6), (47.6, 13.4), (49, 17), (47, 21.6), (46, 25.6), (45.8, 31), (46.6, 37.6), (36.4, 37.6), (35.6, 33)],
              head=[(46, 14), (48.6, 11.6), (51.6, 13), (55, 18), (57.6, 23), (57.6, 26.4), (55.4, 28), (53, 26.6), (51.4, 23.6), (49, 21.6), (46.6, 20.6)],
              ear=[(46.6, 13), (47.6, 6.6), (50.4, 12)], ear_far=[(49.6, 12.4), (51.6, 7.6), (52.6, 13.6)],
              mane=[(33.6, 28.4), (37, 23), (41, 18), (46, 13.6)], lock=[(48.6, 11.6), (51.4, 14.6), (52.4, 17.6)],
              eye=(52.6, 17.6), nostril=(56.6, 26), band=[(56.4, 21.4), (52.6, 25.6)], strap=[(54.4, 23.6), (48, 16.6)]),
    "B": dict(text="Level: a short, stocky pony's head carried forward and low, a deep jaw, a heavy forelock",
              neck=[(33, 29), (36.6, 25), (40.6, 21.4), (44.6, 18), (48, 16.4), (49, 20), (47, 23.6), (46, 27.6), (45.8, 32), (46.6, 37.6), (36.4, 37.6), (35.6, 33)],
              head=[(46, 17), (48.6, 14), (52, 14.6), (56, 17.6), (59.6, 20.6), (60, 24), (58, 26), (55, 25.4), (52, 25), (49, 24.4), (46.6, 22.6)],
              ear=[(46.6, 16), (47.4, 9.6), (50.4, 15)], ear_far=[(49.6, 15), (51.4, 10.4), (52.6, 15.6)],
              mane=[(33.6, 28.4), (37.6, 24), (42, 20), (46.6, 16.6)], lock=[(48.6, 14), (52.4, 16.4), (54, 19.6)],
              eye=(54, 19.4), nostril=(59, 23), band=[(57.6, 19), (55.4, 25)], strap=[(56.6, 21.4), (48.4, 19.6)]),
    "C": dict(text="Tucked: the neck upright and proud, the chin drawn in toward the chest, the crest of the mane standing",
              neck=[(33, 29), (35, 24), (37.6, 19), (41, 14.6), (45, 12.4), (47, 16), (46, 21), (45.6, 25.6), (45.6, 31), (46.6, 37.6), (36.4, 37.6), (35.6, 33)],
              head=[(43.6, 13.6), (46, 11), (49, 12), (51.4, 16.6), (53, 22), (53, 26.6), (51, 28.6), (49, 27.6), (48.4, 24), (47.4, 20.6), (44.4, 19)],
              ear=[(44, 12.4), (44.6, 5.6), (47.6, 11)], ear_far=[(47, 11.4), (48.6, 6.6), (50, 12.4)],
              mane=[(33.6, 28.4), (35.6, 22.6), (38.6, 17), (43.4, 12.6)], lock=[(46, 11), (48.6, 13.6), (49, 16.6)],
              eye=(50, 17.4), nostril=(52, 26.6), band=[(52.4, 21.6), (48.6, 24.4)], strap=[(50.6, 22.6), (45.6, 16)]),
}


def body():
    """The pony as it is, with everything ahead of the withers taken off."""
    a = np.array(Image.open(ROOT / "art" / "output" / "fell_pony_c" / "frames" / "E_0.png").convert("RGBA"))
    r, g, b = (a[..., i].astype(int) for i in range(3))
    yy, xx = np.indices(a.shape[:2])
    slate = (b > r + 6) & (a[..., 3] > 0)
    gone = ((xx >= 36) & (yy <= 35)) | ((xx >= 30) & (yy <= 28)) | (slate & (xx >= 30) & (yy <= 37))
    a[gone] = 0
    return a


def draw(k):
    d = IDEAS[k]
    p = Pix()
    p.part("ear_far", Pix.m_poly(d["ear_far"], 0.4), COAT, lo=1, hi=3.4, r=1)
    p.part("neck", Pix.m_blob(d["neck"]), COAT, lo=1.5, hi=5.4, r=4, top=0.3)
    p.part("mane", Pix.m_tube(d["mane"], (4.2, 2.6)), MANE, lo=1.5, hi=5.4, r=2)
    p.part("head", Pix.m_blob(d["head"]), COAT, lo=2, hi=6, r=3)
    p.part("ear", Pix.m_poly(d["ear"], 0.4), COAT, lo=2, hi=5.4, r=1)
    p.part("lock", Pix.m_tube(d["lock"], (2.6, 1.0)), MANE, lo=2, hi=5.4, r=1)
    # the muzzle is paler; the jaw's round cheek catches a little light; the underline of the neck is in shade
    nx, ny = d["nostril"]
    p.paint(Pix.m_ell(nx - 0.6, ny - 0.4, 2.6, 2.6), COAT, d=1.2, on=["head"])
    nx, ny = round(nx), round(ny)
    # the halter: a noseband and a cheek strap, a gold ring where they meet
    for pts in (d["band"], d["strap"]):
        q = [(round(x), round(y)) for x, y in pts]
        from pixkit import path
        q = path(q)
        p.paint(Pix.m_px(q), RED, on=["head"])
        p.stroke(q, 0, on=["head"], absolute=4)
    rx, ry = (round(v) for v in d["strap"][0])
    p.set([(rx, ry)], GOLD, 4)
    ex, ey = d["eye"]
    ex, ey = round(ex), round(ey)
    p.colour([(ex - 1, ey), (ex, ey - 1), (ex + 1, ey - 1)], (16, 10, 8))        # the eye as the pony has it now: dark, one light point
    p.colour([(ex, ey)], (255, 250, 236))
    p.set([(nx, ny)], COAT, 0)
    for i in range(3):                                   # the mane falls in locks
        x, y = d["mane"][i]
        x2, y2 = d["mane"][i + 1]
        p.stroke([((x + x2) / 2, (y + y2) / 2 - 1.6), ((x + x2) / 2 + 1.6, (y + y2) / 2 + 2)], -1.6, on=["mane"])
    img = np.array(p.render("E"))
    out = body()
    m = img[..., 3] > 0
    out[m] = img[m]
    return out


def main():
    import construct as C
    OUT.mkdir(parents=True, exist_ok=True)
    now = np.array(Image.open(ROOT / "art" / "output" / "fell_pony_c" / "frames" / "E_0.png").convert("RGBA"))
    t = Image.fromarray(C.tibia_look(435).frames["E"][0])
    tt = Image.new("RGBA", (64, 64))
    tt.alpha_composite(t, (64 - t.width, 64 - t.height))
    cells = [("the pony now", Image.fromarray(now), (24, 2, 64, 42))] + [(f"{k}", Image.fromarray(draw(k)), (24, 2, 64, 42)) for k in IDEAS] \
        + [("Tibia horse 435 (comparison only)", tt, (24, 12, 64, 52))]
    Z = 6                                                # the head and neck at 6x (3x is too small to judge a jaw line), the whole pony at 3x under it
    W = 40 * Z + 14
    sh = Image.new("RGBA", (len(cells) * W + 14, 40 * Z + 64 * 3 + 110), (150, 150, 150, 255))
    d = ImageDraw.Draw(sh)
    d.text((14, 6), "The Fell Pony's head and neck, facing east: three sketches (the body is untouched)", fill=(0, 0, 0))
    for i, (label, im, bx) in enumerate(cells):
        x = 14 + i * W
        d.text((x, 24), label if len(label) > 2 else f"sketch {label}", fill=(0, 0, 0))
        sh.alpha_composite(im.crop(bx).resize((40 * Z, 40 * Z), Image.Resampling.NEAREST), (x, 40))
        sh.alpha_composite(im.resize((192, 192), Image.Resampling.NEAREST), (x, 46 + 40 * Z))
        sh.alpha_composite(im, (x + 196, 46 + 40 * Z + 128))
        if label in IDEAS:
            words, line, yy = IDEAS[label]["text"].split(), "", 46 + 40 * Z + 196
            for w in words:
                if len(line) + len(w) > 38:
                    d.text((x, yy), line, fill=(0, 0, 0))
                    line, yy = "", yy + 13
                line += w + " "
            d.text((x, yy), line, fill=(0, 0, 0))
    sh.convert("RGB").save(OUT / "pony_head_sketches.png")
    print(OUT / "pony_head_sketches.png")


if __name__ == "__main__":
    main()
