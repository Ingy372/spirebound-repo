#!/usr/bin/env python3
"""HL18: the three riders WALKING, side by side (Jay, 2026-12-27: "let me see all three mounts walking side by side
please. i think the horse is still off. i can let it go if it looks close enough at game size and walking").

One looping film facing east: the Arcanist on the Fell Pony, the Vanguard on the Crowned Calf, the Vanguard on the
Fell Pony, and Tibia's knight on Tibia's horse at the end of the row. Game size on top, twice the size below.
In every frame the rider is laid at his seat plus however far the mount's back has sunk or risen in that frame
(measured from the frame itself), and the rein runs from his hand to the bridle where it is in that frame. The film
holds Tibia's sprites and the riders are drawn over Tibia's poses, so it stays under .local/.

  python art/sketches/hl18_riders_walk.py     # -> .local/review/hl18/walk/{riders_walk.gif, strip.png} and the checks
"""
from __future__ import annotations

import contextlib
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "art" / "workbench"))
sys.path.insert(0, str(ROOT / "art" / "sketches"))
OUT = ROOT / ".local" / "review" / "hl18" / "walk"
PONY = ROOT / ".local" / "review" / "hl10" / "whole" / "fell_pony_c" / "frames"
GREY = (128, 128, 128, 255)
MS = 100


def back_level(frames, x0, x1):
    """how far the top of the back, between two columns, sits below the standing frame's, frame by frame"""
    top = lambda f: np.array([np.nonzero(f[:, x, 3])[0].min() for x in range(x0, x1)])
    t0 = top(frames[0])
    return [int(np.median(top(f) - t0)) for f in frames]


def head_level(frames, box):
    """how far the head (a box of the standing frame) has moved down in each frame: the best of -3..3"""
    x0, y0, x1, y1 = box
    ref = frames[0][y0:y1, x0:x1].astype(int)
    out = []
    for f in frames:
        out.append(min(range(-3, 4), key=lambda d: np.abs(f[y0 + d:y1 + d, x0:x1].astype(int) - ref).sum()))
    return out


def main():
    with contextlib.redirect_stdout(io.StringIO()):
        import construct as C
        import stage as S
        import hl18_rider_fresh as R
        import hl18_arcanist_rider as ARC
        import hl18_rider_upright as OLD
        import hl10_crowned_calf as CALF
        tm, tr = C.tibia_look(392), S.load_rider("tibia:131")
        grey = np.zeros_like(S.ground_tile("grass"))
        grey[...] = GREY
        tib = [S.compose(tm, tr, "E", k, grey, tm.shift) for k in range(9)]
    OUT.mkdir(parents=True, exist_ok=True)
    van, arc = R.rider(), ARC.rider()
    pony = [np.array(Image.open(PONY / f"E_{k}.png").convert("RGBA")) for k in range(9)]
    aur = [np.array(Image.open(ROOT / "art" / "output" / "crowned_aurochs" / "frames" / f"E_{k}.png").convert("RGBA")) for k in range(9)]
    p_back = back_level(pony, 24, 40)
    p_head = head_level(pony, (44, 8, 64, 34))
    a_back = back_level(aur, 22, 42)
    a_head = head_level(aur, (48, 30, 64, 60))
    K = CALF.K
    c_back = [int(round(v * K)) for v in a_back]
    c_head = [int(round(v * K)) for v in a_head]
    calf = []
    for k in range(9):
        f = CALF.calf(k, lift=-a_back[k], nod=c_head[k] - c_back[k])[0]
        calf.append(np.roll(f, c_back[k], axis=0))
    old_at = (CALF.tx(35) - R.SEAT[0] + 2, CALF.ty(34) - R.SEAT[1] + 3)
    calf_at = (old_at[0] - 3, old_at[1] - 2)

    def seated(mount, rider, at, bridle, ring):
        c = Image.new("RGBA", (96, 96), GREY)
        c.alpha_composite(Image.fromarray(mount), (24, 24))
        reins = OLD.with_reins(np.zeros_like(rider), (bridle[0] - at[0], bridle[1] - at[1]), hand=R.HAND)
        c.alpha_composite(Image.fromarray(reins), (24 + at[0], 24 + at[1]))
        if ring:
            ImageDraw.Draw(c).rectangle([24 + bridle[0] - 1, 24 + bridle[1] - 1, 24 + bridle[0], 24 + bridle[1]], fill=(*R.GOLD[2], 255))
        c.alpha_composite(Image.fromarray(rider), (24 + at[0], 24 + at[1]))
        return c.crop((16, 12, 92, 88))

    x0, y0, x1, y1 = Image.fromarray((np.array(tib[0])[..., :3] != 128).any(-1).astype(np.uint8) * 255).getbbox()
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    labels = ["Arcanist, Fell Pony", "Vanguard, Crowned Calf", "Vanguard, Fell Pony", "Tibia's knight and horse"]
    rows, report = [], []
    for k in range(9):
        on = lambda r: seated(pony[k], r, (R.ON_PONY[0], R.ON_PONY[1] + p_back[k]), (R.PONY_NOSE[0], R.PONY_NOSE[1] + p_head[k]), False)
        cells = [on(arc),
                 seated(calf[k], van, (calf_at[0], calf_at[1] + c_back[k]), (CALF.CALF_BRIDLE[0], CALF.CALF_BRIDLE[1] + c_head[k]), True),
                 on(van), tib[k].crop((cx - 38, cy - 38, cx + 38, cy + 38))]
        rows.append(cells)
        # the checks: the rein's end lies on the bridle (a red pixel of the noseband within one pixel), and the
        # seat rides the back (no empty pixel between the rider's seat row and the mount under his hips)
        nose = (R.PONY_NOSE[0], R.PONY_NOSE[1] + p_head[k])
        f = pony[k].astype(int)
        near = f[nose[1] - 1:nose[1] + 2, nose[0] - 1:nose[0] + 2]
        red = bool(((near[..., 0] > 100) & (near[..., 1] < 60) & (near[..., 3] > 0)).any())
        sx, sy = R.ON_PONY[0] + R.SEAT[0], R.ON_PONY[1] + p_back[k] + R.SEAT[1]
        gap = int((pony[k][sy:sy + 4, sx - 2:sx + 3, 3] == 0).sum())
        report.append((k, p_back[k], p_head[k], red, gap, c_back[k], c_head[k]))

    def sheet(cells, z, with_labels):
        w = 76 * z
        im = Image.new("RGBA", (4 * (w + 10) + 10, w + (18 if with_labels else 6)), GREY)
        d = ImageDraw.Draw(im)
        for i, c in enumerate(cells):
            im.alpha_composite(c.resize((w, w), Image.NEAREST), (10 + i * (w + 10), 2))
            if with_labels:
                d.text((12 + i * (w + 10), w + 4), labels[i], fill=(255, 255, 255))
        return im

    film = []
    for k in range(1, 9):
        small, big = sheet(rows[k], 1, False), sheet(rows[k], 2, True)
        fr = Image.new("RGBA", (big.width, small.height + big.height + 22), GREY)
        ImageDraw.Draw(fr).text((10, 4), "Walking east. Game size, then twice the size.", fill=(255, 255, 255))
        fr.alpha_composite(small, ((big.width - small.width) // 2 * 0, 18))
        fr.alpha_composite(big, (0, 22 + small.height))
        film.append(fr.convert("RGB").quantize(colors=255, dither=Image.Dither.NONE))
    film[0].save(OUT / "riders_walk.gif", save_all=True, append_images=film[1:], duration=MS, loop=0, disposal=1)
    strip = Image.new("RGBA", (8 * 76 * 3 + 20, 4 * 76 * 3 + 20), GREY)        # every frame, to look at one by one
    for i in range(4):
        for k in range(1, 9):
            strip.alpha_composite(rows[k][i].resize((228, 228), Image.NEAREST), (10 + (k - 1) * 228, 10 + i * 228))
    strip.convert("RGB").save(OUT / "strip.png")
    print("frame  pony back  pony head  rein on the red band  empty under the seat  calf back  calf head")
    for r in report:
        print("%5d %10d %10d %21s %21d %10d %10d" % r)
    bad = [r[0] for r in report if not r[3] or r[4] or r[1] != r[2]]
    print("RESULT:", "PASS: the rider keeps his seat and the rein its noseband in every pony frame" if not bad else f"FAIL in frames {bad}")
    print(OUT / "riders_walk.gif")


if __name__ == "__main__":
    main()
