#!/usr/bin/env python3
"""HL9: Sunscale's body, on its belly as Tibia's dragon lies (Jay, 2026-12-26 and 27: "again look at a tibian dead
body"; "corpse art needs to be compared to tibia corpse art"). Tibia's dead dragons (items 5973, 5984) and the
dragonling and draptor were laid out first. What they share: the animal lies sunk on its belly facing left, neck and
head stretched on the ground, the wings fallen flat, the tail limp, legs buckled out with the claws showing, deep
shadow underneath, dark gashes, little blood. Sunscale is drawn that way in the living dragon's own colours
(art/output/sunscale/frames/E_0.png): heavy scaled trunk, the sail collapsed flat behind the back, the head (its own
pixels) down with the jaw open and the eye a dark hollow, a torn flank. Freshly fallen only.

  python art/sketches/hl9_sunscale_belly.py     # -> .local/review/hl9/sunscale_belly/{stage1.png, row.png, pair.png}
(the row holds Tibia's sprites and stays local)"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from hl9_wyrmling_slump import BLOOD, LINE, inked, ramp_of, scaled   # noqa: E402

LIVE = ROOT / "art" / "output" / "sunscale" / "frames" / "E_0.png"
OUT = ROOT / ".local" / "review" / "hl9" / "sunscale_belly"
ROW = (5973, 5984, 12329, 16144)


def fallen():
    live = np.array(Image.open(LIVE).convert("RGBA"))
    a = np.zeros_like(live)
    lum = lambda p: (int(p[0]) * 3 + int(p[1]) * 4 + int(p[2])) / 8
    wing = lambda p: int(p[0]) > int(p[1]) * 1.38
    GOLD = ramp_of(live, lambda p: not wing(p) and 60 < lum(p) < 200 and int(p[2]) < 170)
    DEEP = tuple(int(c * .45) for c in GOLD[0])
    FAR = [tuple(int(c * .6) for c in t) for t in GOLD]

    def put(layer):
        layer = inked(layer)
        m = layer[..., 3] > 0
        a[m] = layer[m]

    # ---- the sail, collapsed flat on the ground behind the back: its own pixels, 24 rows pressed into 11 and
    # leaning toward the tail
    t = np.zeros_like(a)
    for ty in range(33, 45):
        sy = 7 + int((ty - 33) * 24 / 12)
        for x in range(16, 46):
            if live[sy, x, 3] and 0 <= x - (44 - ty) // 2 < 64:
                t[ty, x - (44 - ty) // 2] = live[sy, x]
    put(t)
    # ---- the tail, limp on the ground, its end curled round
    t = np.zeros_like(a)
    scaled(t, [(14, 53), (8, 57), (3.5, 53), (5, 47)], [4.8, 3.8, 2.8, 1.7], GOLD, DEEP)
    put(t)
    # ---- the far legs in the dark under the belly
    t = np.zeros_like(a)
    scaled(t, [(22, 57), (25, 61.3), (29, 62)], [2.6, 2.2, 1.6], FAR, DEEP)
    scaled(t, [(41, 57), (43, 61)], [2.6, 2.0], FAR, DEEP)
    put(t)
    # ---- the trunk, heavy on the ground from hip to shoulder, and the neck stretched out from it
    t = np.zeros_like(a)
    scaled(t, [(15, 52.5), (27, 50), (39, 52)], [7.6, 9.8, 8.4], GOLD, DEEP)
    scaled(t, [(39, 53), (47, 55)], [7.0, 5.6], GOLD, DEEP)
    for bx in range(14, 42, 5):                                       # a row of dull back plates
        for y in range(41, 45):
            for x in (bx, bx + 1):
                if t[y, x, 3]:
                    t[y, x] = (*GOLD[2 if y < 43 else 1], 255)
    put(t)
    # ---- the head, its own pixels, down on the ground with the jaw fallen open
    t = np.zeros_like(a)
    for y in range(29, 53):
        for x in range(44, 63):
            if live[y, x, 3]:
                jaw = y >= 47 and x >= 49
                ty = y + 8 + (2 if jaw else 0)
                if ty < 64:
                    t[ty, x] = live[y, x]
    for x in range(50, 60):                                           # the mouth's dark inside and the tongue
        t[55, x] = (*BLOOD[0], 255)
        t[56, x] = (36, 4, 6, 255)
    for x, y in ((57, 56), (58, 56), (59, 57), (60, 57)):
        t[y, x] = (196, 84, 84, 255)
    put(t)
    for y in range(36, 62):                                           # dead: no red eye, no glint; a dark hollow
        for x in range(44, 63):
            p = a[y, x]
            if p[3] and int(p[0]) > 150 and int(p[1]) < int(p[0]) * 0.5 and int(p[2]) < 90 and y < 52:
                a[y, x] = (*LINE, 255)
    # ---- the near legs, buckled out along the ground, claws at their ends
    t = np.zeros_like(a)
    scaled(t, [(17, 56), (12, 60.5), (7, 62.2)], [3.6, 2.8, 1.9], GOLD, DEEP, low=0.6)
    scaled(t, [(35, 57), (32, 61), (27, 62.4)], [3.4, 2.7, 1.9], GOLD, DEEP, low=0.6)
    put(t)
    for x, y in ((4, 62), (5, 63), (4, 63), (24, 62), (25, 63), (24, 63)):
        a[y, x] = (238, 232, 214, 255)
    # ---- the wound: a long torn gash along the flank, dark inside, blood running down from it; blood at the mouth
    for n in range(13):
        x, y = 18 + n, 46 + (n * 3) // 12 + (1 if n in (4, 9) else 0)
        a[y, x] = (*BLOOD[2], 255)
        a[y + 1, x] = (36, 4, 6, 255)
        a[y + 2, x] = (*BLOOD[0 if n % 3 else 1], 255)
        if n in (2, 6, 7, 11):
            for d in range(3, 6 + n % 3):
                if a[y + d, x, 3]:
                    a[y + d, x] = (*BLOOD[1 if d % 2 else 0], 255)
    for x, y, k in ((56, 62, 1), (57, 62, 0), (58, 63, 1), (59, 63, 0), (60, 62, 0), (57, 63, 0), (61, 63, 0), (55, 63, 0),
                    (20, 63, 0), (21, 63, 1), (22, 63, 0)):
        a[y, x] = (*BLOOD[k], 255)
    return np.ascontiguousarray(a[:, ::-1]), live


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    f, live = fallen()
    Image.fromarray(f).save(OUT / "stage1.png")
    sys.path.insert(0, str(ROOT / "tools"))
    import maprender as M
    R = M.Renderer()
    tib = []
    for iid in ROW:
        s = R.sprite(iid, 0, 0, 0).convert("RGBA")
        c = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
        c.alpha_composite(s, (64 - s.width, 64 - s.height))
        tib.append((f"Tibia's item {iid}", c))
    cells = tib[:2] + [("NEW: Sunscale's body", Image.fromarray(f))] + tib[2:] + [("Sunscale alive", Image.fromarray(live))]
    Z = 5
    im = Image.new("RGBA", (12 + len(cells) * (64 * Z + 8), 150 + 64 * Z), (128, 128, 128, 255))
    d = ImageDraw.Draw(im)
    d.text((12, 6), "Sunscale's body in a row of Tibia's own bodies. Game size first, then enlarged.", fill=(255, 255, 255))
    for i, (label, c) in enumerate(cells):
        x = 12 + i * (64 * Z + 8)
        im.alpha_composite(c, (x, 26))
        d.text((x, 100), label, fill=(255, 255, 255))
        im.alpha_composite(c.resize((64 * Z, 64 * Z), Image.NEAREST), (x, 124))
    im.convert("RGB").save(OUT / "row.png")
    pair = Image.new("RGB", (3 * (64 * 6 + 20) + 10, 64 * 6 + 120), (128, 128, 128))
    dd = ImageDraw.Draw(pair)
    for i, (lab, c) in enumerate((("A", tib[0][1]), ("B", Image.fromarray(f)), ("C", tib[3][1]))):
        bg = Image.new("RGBA", (64, 64), (128, 128, 128, 255))
        bg.alpha_composite(c)
        pair.paste(bg.convert("RGB"), (10 + i * 404, 24))
        pair.paste(bg.resize((384, 384), Image.NEAREST).convert("RGB"), (10 + i * 404, 100))
        dd.text((14 + i * 404, 6), lab, fill=(255, 255, 255))
    pair.save(OUT / "pair.png")
    print(OUT / "row.png")


if __name__ == "__main__":
    main()
