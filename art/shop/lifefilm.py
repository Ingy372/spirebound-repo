#!/usr/bin/env python3
"""The wolf's east walk beside Tibia's horse and the Crowned Calf, game size and twice (local only: it holds Tibia's
horse). python art/shop/lifefilm.py -> .local/review/sh5/wolf_life_east.gif and wolf_life_east_sheet.png"""
import contextlib
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

R = Path(__file__).resolve().parents[2]
for q in ("art/workbench", "art/sketches", "art/shop"):
    sys.path.insert(0, str(R / q))
with contextlib.redirect_stdout(io.StringIO()):
    import construct as C
    import hl10_crowned_calf as CALF
    import hl18_riders_walk as FILM
    tm = C.tibia_look(392)
    horse = [np.array(C._canvas([tm.frames["E"][k]], 64)[0]) for k in range(1, 9)]
    aur = [np.array(Image.open(R / "art/output/crowned_aurochs/frames" / f"E_{k}.png").convert("RGBA")) for k in range(9)]
    a_back, a_head = FILM.back_level(aur, 22, 42), FILM.head_level(aur, (48, 30, 64, 60))
    cb, ch = [int(round(v * CALF.K)) for v in a_back], [int(round(v * CALF.K)) for v in a_head]
    calf = [np.roll(np.array(CALF.calf(k, lift=-a_back[k], nod=ch[k] - cb[k])[0]), cb[k], axis=0) for k in range(1, 9)]
new = [np.array(Image.open(R / f"art/shop/out/moonpelt_wolf/E_life/E_{k}.png").convert("RGBA")) for k in range(1, 9)]
old = [np.array(Image.open(R / f"art/shop/out/moonpelt_wolf/E/walk_{k:02d}.png").convert("RGBA")) for k in range(8)]
cols = [("wolf before", old), ("wolf now", new), ("Tibia's horse", horse), ("the Crowned Calf", calf)]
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
