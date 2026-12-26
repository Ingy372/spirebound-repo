#!/usr/bin/env python3
"""HL18: the riders facing east and south sat properly on the pony (Jay, 2026-12-26: "the west and north drawing look
ok. east and south the rider needs to be re-positioned. it looks funny."). West, north and the walk are left alone.

Measured on Tibia's own rider (look 131 riding, on horse 392): facing east his head stands 16 px left of and 21 px
above his boots, clear above the horse's back; ours lay flatter (22 across, 17 up) with the head down at the rump.
So the east rider is stood up by a turn of 15 degrees about his hips and moved onto the saddle; the south rider is
turned 8 degrees the other way and moved onto the pony's back, so his head is above his hips and not beside the horse.
A sample: the Vanguard only, one picture. Nothing installed; Tibia's rider is read from the local client files.

  python art/sketches/hl18_reseat.py      # -> .local/review/hl18/reseat/sample.png
"""
from __future__ import annotations

import contextlib
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "art" / "workbench"))
OUT = ROOT / ".local" / "review" / "hl18" / "reseat"
# per direction: degrees turned (PIL: negative is clockwise on the screen), the point turned about, and the move
SEAT = {"E": (-15, (34, 40), (4, -3)), "S": (8, (40, 34), (8, 1))}


def reseat(frame, d):
    ang, c, (dx, dy) = SEAT[d]
    a = np.array(Image.fromarray(np.array(frame)).rotate(ang, Image.NEAREST, center=c))
    o = np.zeros_like(a)
    h, w = a.shape[:2]
    o[max(0, dy):h + min(0, dy), max(0, dx):w + min(0, dx)] = a[max(0, -dy):h + min(0, -dy), max(0, -dx):w + min(0, -dx)]
    return o


def main():
    with contextlib.redirect_stdout(io.StringIO()):
        import construct as C
        import stage as S
        pony, horse = C.load_look("ours:fell_pony_c"), C.load_look("tibia:392")
        ours, theirs = S.load_rider("ours:vanguard"), S.load_rider("tibia:131")
    new = S.Rider("vanguard", {d: ([reseat(f, d) for f in v] if d in SEAT else v) for d, v in ours.frames.items()}, ours.shift)
    G = np.array([[[128, 128, 128, 255]] * 32] * 32, np.uint8)
    OUT.mkdir(parents=True, exist_ok=True)
    f = ImageFont.truetype("arial.ttf", 14)
    cols = (("Tibia's own rider", horse, theirs), ("ours before", pony, ours), ("ours now", pony, new))
    im = Image.new("RGB", (1010, 760), (48, 48, 52))
    dr = ImageDraw.Draw(im)
    dr.text((12, 8), "The Vanguard on the pony, facing east and south", fill="white", font=ImageFont.truetype("arial.ttf", 19))
    dr.text((12, 40), "GAME SIZE", fill="white", font=f)
    dr.text((330, 40), "enlarged", fill="white", font=f)
    for i, d in enumerate("ES"):
        for j, (t, mount, r) in enumerate(cols):
            c = S.compose(mount, r, d, 0, G, mount.shift).convert("RGB").crop((0, 0, 96, 72))
            im.paste(c, (12 + j * 100, 78 + i * 80))
            im.paste(c.resize((96 * 2, 72 * 2), 0), (330 + j * 222, 78 + i * 152))
            if i == 0:
                dr.text((12 + j * 100, 60), t.replace("Tibia's own rider", "Tibia").replace("ours ", ""), fill="white", font=f)
                dr.text((330 + j * 222, 60), t, fill="white", font=f)
    for i, d in enumerate("ES"):
        c = S.compose(pony, new, d, 0, G, pony.shift).convert("RGB").crop((0, 0, 96, 72))
        im.paste(c.resize((96 * 5, 72 * 5), 0), (12 + i * 500, 392))
        dr.text((12 + i * 500, 374), "ours now, facing " + ("east", "south")[i], fill="white", font=f)
    im.save(OUT / "sample.png")
    print(OUT / "sample.png")


if __name__ == "__main__":
    main()
