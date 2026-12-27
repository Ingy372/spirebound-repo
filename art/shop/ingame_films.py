#!/usr/bin/env python3
"""Jay's films of the shop pieces in the real game (SH5), cut from fxcap's raw frames at full size and full colour
(never resized, never GIF): for each shot a real-speed film, the same at a third of the speed, and six stills.

    python art/shop/ingame_films.py        -> .local/review/sh5/films/   (they show the client's stock sprites: local only)

The raw frames come from .local/scratch/shop_film.py (the filming client and its test server, effects staged as
numbers 700 to 712; nothing installed in the live game)."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "art" / "workbench"))
import fxcap as F  # noqa: E402

OUT = ROOT / ".local" / "review" / "sh5" / "films"
SHOTS = [  # raw name, file name, (from ms, to ms), crop box in the raw frame or None
    ("shop_fin_petals", "finisher petals", (1900, 3300), (128, 64, 448, 384)),
    ("shop_fin_glass", "finisher glass", (1900, 3300), (128, 64, 448, 384)),
    ("shop_fin_bolt", "finisher lightning", (1900, 3300), (128, 64, 448, 384)),
    ("shop_aura_snow_stand", "snow aura standing", (500, 5200), None),
    ("shop_aura_snow_walk", "snow aura walking", (1200, 8600), None),
]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for raw, name, (t0, t1), box in SHOTS:
        fr = F.load_raw(raw)
        fr = fr[0] if isinstance(fr, tuple) else fr
        pick = [(ms, Image.fromarray(np.asarray(a)[..., :3])) for ms, a in fr if t0 <= ms <= t1]
        ims = [im.crop(box) if box else im for _, im in pick]
        gaps = [max(20, b[0] - a[0]) for a, b in zip(pick, pick[1:])] + [600]
        ims[0].save(OUT / f"{name}.webp", save_all=True, append_images=ims[1:], duration=gaps, loop=0, lossless=True)
        ims[0].save(OUT / f"{name}, slow.webp", save_all=True, append_images=ims[1:], duration=[g * 3 for g in gaps], loop=0, lossless=True)
        n = 6
        idx = [round(i * (len(ims) - 1) / (n - 1)) for i in range(n)] if "aura" in name else None
        if idx is None:                                            # the six busiest moments of a finisher, in order
            diff = [float(np.abs(np.asarray(a, int) - np.asarray(ims[-1], int)).mean()) for a in ims]
            first = next(i for i, d in enumerate(diff) if d > max(diff) * 0.25)
            idx = [min(len(ims) - 1, first + k * 4) for k in range(n)]
        w, h = ims[0].size
        sheet = Image.new("RGB", (n * (w + 4), h), (30, 30, 30))
        for k, i in enumerate(idx):
            sheet.paste(ims[i], (k * (w + 4), 0))
        sheet.save(OUT / f"{name}, stills.png")
        print(name, len(ims), "frames", ims[0].size)


if __name__ == "__main__":
    main()
