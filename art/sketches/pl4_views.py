#!/usr/bin/env python3
"""PL4: the other directions of the figures Jay approved facing east (the Vault Warden and the Ember Sprite, 2026-12-23).

  python art/sketches/pl4_views.py [vault_warden_east ember_sprite_east]

West is the approved east drawing laid mirrored under the same upper-left light (pixkit.FLIP), leaned the other way.
The approved east frame is read from its studio project and never redrawn. South and north are NOT made here: a
standing figure's front and back are their own drawings (the diagonal rule is for four-legged animals).
Sheet -> .local/review/pl4/views/<name>_views.png. Nothing is installed.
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
import pixkit as K  # noqa: E402
import pl4_finish as P  # noqa: E402
import pl4_east  # noqa: E402,F401  (registers the east figures)

OUT = ROOT / ".local" / "review" / "pl4" / "views"


def east(name):
    import studio
    return studio.compose(studio.Project(f"pl4_{name}"), "E", 0)


def west(name):
    K.FLIP = True
    try:
        p = P.FIGS[name][0]()
        if name in P.FIX:
            p = P.FIX[name](p) or p
        if name in P.LEAN:
            P.lean(p, -P.LEAN[name], P.RIGID.get(name, ()))
        img = np.array(p.render("E"))
    finally:
        K.FLIP = False
    img, _ = P.tidy(img, keep_spurs=name.replace("_east", "") in ("ember_sprite", "iron_shade", "deep_sentinel"))
    return img


def main(names):
    OUT.mkdir(parents=True, exist_ok=True)
    for n in names:
        e, w = east(n), west(n)
        Image.fromarray(w).save(OUT / f"{n}_W.png")
        Z = 5
        sh = Image.new("RGBA", (3 * (64 * Z + 10) + 10, 64 * Z + 100), (150, 150, 150, 255))
        d = ImageDraw.Draw(sh)
        for i, (t, im) in enumerate((("east (approved, untouched)", e), ("west (new)", w), ("east mirrored, to compare the light", e[:, ::-1]))):
            x = 10 + i * (64 * Z + 10)
            d.text((x, 4), f"{n.replace('_east', '').replace('_', ' ')}: {t}", fill=(0, 0, 0))
            sh.alpha_composite(Image.fromarray(np.ascontiguousarray(im)).resize((64 * Z, 64 * Z), Image.Resampling.NEAREST), (x, 20))
            sh.alpha_composite(Image.fromarray(np.ascontiguousarray(im)), (x, 26 + 64 * Z))
        sh.convert("RGB").save(OUT / f"{n}_views.png")
        ys, xs = np.nonzero(w[..., 3])
        print(n, "west: x", xs.min(), xs.max(), "y", ys.min(), ys.max(), OUT / f"{n}_views.png")


if __name__ == "__main__":
    main(sys.argv[1:] or ["vault_warden_east", "ember_sprite_east"])
