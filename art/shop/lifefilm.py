#!/usr/bin/env python3
"""The wolf's east walk beside two of Tibia's own wolves, game size and twice (local only: it holds Tibia's sprites).
python art/shop/lifefilm.py -> .local/review/sh5/wolf_life_east.gif and wolf_life_east_sheet.png
The "before" column is whatever stands in .local/review/sh5/wolf_life_before (the round Jay last saw)."""
import contextlib
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

R = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(R / "art/workbench"))
with contextlib.redirect_stdout(io.StringIO()):
    import construct as C
    tib = {n: [np.array(C._canvas([C.tibia_look(i).frames["E"][k]], 64)[0]) for k in range(1, 9)] for n, i in (("Tibia's war wolf", 3), ("Tibia's winter wolf", 52))}
new = [np.array(Image.open(R / f"art/shop/out/moonpelt_wolf/E_life/E_{k}.png").convert("RGBA")) for k in range(1, 9)]
old = [np.array(Image.open(R / f".local/review/sh5/wolf_life_before/E_{k}.png").convert("RGBA")) for k in range(1, 9)]
cols = [("wolf last time", old), ("wolf now", new)] + list(tib.items())
G = (128, 128, 128, 255)
W = 12 + 4 * 140
frames = []
for k in range(8):
    im = Image.new("RGBA", (W, 26 + 64 + 12 + 128 + 12), G)
    d = ImageDraw.Draw(im)
    for i, (name, fr) in enumerate(cols):
        t = Image.fromarray(fr[k]).convert("RGBA")
        d.text((12 + i * 140, 6), name, fill=(20, 20, 20, 255))
        im.alpha_composite(t, (12 + i * 140, 26))
        im.alpha_composite(t.resize((128, 128), Image.NEAREST), (12 + i * 140, 26 + 76))
    frames.append(im)
frames[0].save(R / ".local/review/sh5/wolf_life_east.gif", save_all=True, append_images=frames[1:], duration=100, loop=0, disposal=1)
sheet = Image.new("RGBA", (W * 4, frames[0].height * 2), G)
for k in range(8):
    sheet.paste(frames[k], ((k % 4) * W, (k // 4) * frames[0].height))
sheet.save(R / ".local/review/sh5/wolf_life_east_sheet.png")
