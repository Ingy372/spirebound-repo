#!/usr/bin/env python3
"""AI2i2, the once-a-season monsters: the Glass Fox, ONE picture facing east ("a fox grown out of shard crystal, light
moving inside it"). The pose is a Tibia fox's (look 1029, read from the local client files when this runs; nothing
made from it is committed); the outline is ours: its whole body is cut crystal in a few cold tones with a warm light
at its heart, tall shard ears, a ridge of shards down its back and a tail that is a spray of crystal blades.

  python art/sketches/ai2_glass_fox.py      # -> .local/review/season2/glass_fox/sheet.png
"""
from __future__ import annotations

import contextlib
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "workbench"))
from pl4_cousins_finish import LINE, font, spike  # noqa: E402
from pl4_drowned_east import cell, outline  # noqa: E402

OUT = ROOT / ".local" / "review" / "season2" / "glass_fox"
ICE = [(28, 52, 92), (52, 96, 150), (92, 150, 204), (150, 204, 236), (208, 238, 250), (250, 254, 255)]
GLOW = [(255, 196, 96), (255, 232, 160), (255, 252, 230)]
SH = (ICE[5], ICE[4], ICE[2])


def fox():
    with contextlib.redirect_stdout(io.StringIO()):
        import construct as C
        w = np.array(C.tibia_look(1029).frames["E"][0]).copy()
    a = w.copy()
    op = w[..., 3] > 0
    lum = np.where(op, 0.299 * w[..., 0] + 0.587 * w[..., 1] + 0.114 * w[..., 2], 0.0)
    body = op & (lum >= 28)
    p0, p1 = np.percentile(lum[body], 4), np.percentile(lum[body], 96)
    for y, x in zip(*np.nonzero(body)):
        t = (lum[y, x] - p0) / max(1.0, p1 - p0)
        facet = ((x * 3 + y * 5) // 7) % 2                           # cut faces: neighbouring facets a tone apart
        a[y, x, :3] = ICE[int(np.clip(round(t * 2) + 1 + facet, 1, 4))]
    a[op & (lum < 28), :3] = ICE[1]                                  # its dark parts are deep blue glass
    for (x, y), c in (((50, 45), 2), ((49, 46), 1), ((51, 46), 1), ((48, 47), 0), ((52, 44), 0), ((46, 47), 0)):
        a[y, x, :3] = GLOW[c]                                        # the light at its heart
    a[38, 58, :3] = GLOW[2]                                          # its eye
    a[39, 58, :3] = GLOW[1]
    before = a.copy()
    spike(a, [(55, 37), (55, 34), (55, 32)], 2.0, 1.0, SH)           # shard ears
    spike(a, [(57, 36), (58, 33), (59, 31)], 1.8, 1.0, SH)
    spike(a, [(46, 45), (43, 42), (42, 40)], 2.0, 1.0, SH)           # one shard on its back
    for pts, w0 in (([(39, 51), (34, 49), (29, 46)], 3.4), ([(39, 52), (33, 52), (27, 51)], 3.4), ([(39, 53), (34, 55), (30, 57)], 2.6)):
        spike(a, pts, w0, 1.0, SH)                                   # the tail: a brush of three crystal blades, close together
    now = a[..., 3] > 0
    pd = np.pad(now, 1)
    near = pd[:-2, 1:-1] | pd[2:, 1:-1] | pd[1:-1, :-2] | pd[1:-1, 2:]
    a[near & ~now] = (*LINE, 255)                                    # one dark line round the whole fox keeps it readable
    return a, w


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    f, w = fox()
    Image.fromarray(f).save(OUT / "E_0.png")
    im = Image.new("RGBA", (700, 460), (50, 50, 54, 255))
    d = ImageDraw.Draw(im)
    d.text((16, 8), "The Glass Fox, facing east", fill="white", font=font(19))
    d.text((16, 40), "GAME SIZE", fill="white", font=font(12))
    im.alpha_composite(cell(f, 1), (16, 58))
    im.alpha_composite(cell(f, 2), (100, 58))
    d.text((270, 40), "enlarged", fill="white", font=font(12))
    im.alpha_composite(cell(f, 9).crop((22 * 9, 22 * 9, 64 * 9, 64 * 9)), (270, 58))
    im.convert("RGB").save(OUT / "sheet.png")
    wk = Image.new("RGBA", (520, 260), (128, 128, 128, 255))
    wk.alpha_composite(cell(outline(w), 4), (0, 0))
    wk.alpha_composite(cell(outline(f), 4), (260, 0))
    wk.convert("RGB").save(OUT / "outline_pair_working.png")
    p, q = w[..., 3] > 0, f[..., 3] > 0
    print("outline: %d px only in the base, %d only in ours, %d shared" % ((p & ~q).sum(), (q & ~p).sum(), (p & q).sum()))


if __name__ == "__main__":
    main()
