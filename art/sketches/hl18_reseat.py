#!/usr/bin/env python3
"""HL18: the riders facing east and south sat properly on the pony (Jay, 2026-12-26: "the west and north drawing look
ok. east and south the rider needs to be re-positioned. it looks funny."). West, north and the walk are left alone.

Second try (Jay, 2026-12-26, on the first: "worse. you slide him the wrong direction. examine the picture for
correctness and that it matches the horse and rider on the tibia horse."). Measured with the mount stage
(`stage.py seat`, Tibia's rider 131 on horse 392 beside ours), facing east, standing:

  Tibia   hips over the middle of the saddle (0 px off); head 8 px above the back line under him, feet 24 px below
          it; his middle 0.34 of the way from the horse's tail to its head; 72% of him over the horse
  ours    hips 8 px in FRONT of the saddle's middle, on the withers; head 12 above the back, feet 19 below; 0.47 along

So he is not turned at all this time: he is moved 8 px back toward the tail and 3 px down, which gives 8 above, 23
below, 0.34 along and 73% over the pony. South is the same move about the diagonal (3 right, 8 up), as south is the
east view turned. The first try turned him and moved him 4 px toward the head: the wrong way.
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
# per direction: the move in pixels (x right, y down)
SEAT = {"E": (-8, 3), "S": (3, -8)}


def reseat(frame, d):
    dx, dy = SEAT[d]
    a = np.array(frame)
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
    cols = (("Tibia's own rider", horse, theirs), ("ours today", pony, ours), ("ours new", pony, new))
    for d in "ES":
        for t, mount, r in cols:
            n = S.seat_numbers(mount, r, d, mount.shift)
            print(d, t, {k: n[k] for k in ("above_back", "below_back", "on_mount", "along")})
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
        dr.text((12 + i * 500, 374), "ours new, facing " + ("east", "south")[i], fill="white", font=f)
    im.save(OUT / "sample.png")
    print(OUT / "sample.png")


if __name__ == "__main__":
    main()
