#!/usr/bin/env python3
"""Midwinter horse skin, the other three directions standing (south, west, north), after Jay's yes to east with the
hat moving (2026-12-28). The same pieces as east: the wire of coloured lights along the rein and round the saddle
cloth, bulbs changing colour and every other one dimming, and the santa hat on the poll with its cone swaying and the
bobble a beat behind. Each direction is dressed on Jay's approved dun horse's own standing picture for that
direction (local only: those are built on Tibia frames), so the horse itself is not touched.

  python art/sketches/hl25_midwinter_views.py     # -> .local/review/hl21/midwinter/views/
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hl21_horse_skins as H  # noqa: E402
import hl24_horse_midwinter as M  # noqa: E402

FRAMES = H.BASE.parent
OUT = H.OUT / "midwinter" / "views"
# per direction: the rein's box and whether it runs across or down; the saddle cloth's box; the hat: mirrored?, moved by
SPEC = {
    "S": dict(rein=(37, 36, 42, 53), down=True, cloth=(31, 17, 50, 39), flip=True, at=(11, 27)),
    "W": dict(rein=(13, 43, 34, 49), down=False, cloth=(31, 32, 50, 53), flip=True, at=(1, 7)),
    "N": dict(rein=(44, 9, 48, 30), down=True, cloth=(35, 31, 52, 49), flip=False, at=(-15, -11)),
}


def paths(base, sp):
    red = np.zeros((64, 64), bool)
    for y, x in zip(*np.nonzero(base[..., 3])):
        red[y, x] = H.is_red(base[y, x])
    x0, y0, x1, y1 = sp["rein"]
    line = {}
    for y, x in zip(*np.nonzero(red)):
        if x0 <= x <= x1 and y0 <= y <= y1:
            line.setdefault(y if sp["down"] else x, (x, y))
    rein = [line[k] for k in sorted(line)]
    x0, y0, x1, y1 = sp["cloth"]
    cloth = np.zeros((64, 64), bool)
    for y in range(y0, y1 + 1):
        xs = [x for x in range(x0, x1 + 1) if red[y, x]]
        if xs:
            cloth[y, min(xs):max(xs) + 1] = True
    edge = [(x, y) for y, x in zip(*np.nonzero(cloth)) if not (cloth[y - 1, x] and cloth[y + 1, x] and cloth[y, x - 1] and cloth[y, x + 1])]
    cy, cx = np.mean([p[1] for p in edge]), np.mean([p[0] for p in edge])
    edge.sort(key=lambda p: math.atan2(p[1] - cy, p[0] - cx))
    return rein, edge


def dress(base, sp, f):
    a = base.copy()
    hat = np.zeros_like(base)
    M.hat(hat, f)                                        # the east hat, as approved, then set on this head
    if sp["flip"]:
        hat = hat[:, ::-1]
    for y, x in zip(*np.nonzero(hat[..., 3])):
        xx, yy = x + sp["at"][0], y + sp["at"][1]
        if 0 <= xx < 64 and 0 <= yy < 64:
            a[yy, xx] = hat[y, x]
    rein, edge = paths(base, sp)
    for path, start in ((rein, 0), (edge, 1)):
        for x, y in path:
            H.put(a, x, y, H.WIRE)
        for n, (x, y) in enumerate(path[1::3]):
            c = H.BULBS[(n + start + f) % 4]
            dim = (n + f) % 2 == 1 and f % 2 == 1
            if dim:
                c = tuple(int(v * 0.45 + w * 0.55) for v, w in zip(c, H.WIRE))
            H.put(a, x, y, c)
            if not dim:
                for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                    xx, yy = x + dx, y + dy
                    if 0 <= xx < 64 and 0 <= yy < 64 and base[yy, xx, 3] and (xx, yy) not in path and tuple(base[yy, xx, :3]) != (0, 0, 0):
                        a[yy, xx, :3] = [int(u * 0.55 + v * 0.45) for u, v in zip(a[yy, xx, :3], c)]
                        break
    H.outline(a, base)
    return a


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    east = [np.array(Image.open(H.OUT / "midwinter" / "frames" / f"E_0_{i}.png").convert("RGBA")) for i in range(8)]
    loops = {"E": east}
    for d, sp in SPEC.items():
        base = np.array(Image.open(FRAMES / f"{d}_0.png").convert("RGBA"))
        loops[d] = [dress(base, sp, f) for f in range(8)]
        (OUT / d).mkdir(exist_ok=True)
        for i, fr in enumerate(loops[d]):
            Image.fromarray(fr).save(OUT / d / f"{d}_0_{i}.png")
        skin = np.zeros((64, 64), bool)
        for fr in loops[d]:
            skin |= (fr != base).any(-1)
        ys, xs = np.nonzero(skin)
        rein, edge = paths(base, sp)
        print(f"{d}: the skin covers {int(skin.sum())} pixels, x {xs.min()} to {xs.max()}, y {ys.min()} to {ys.max()}; {len(rein)} wire pixels on the rein, {len(edge)} round the cloth; "
              f"pixels on the picture's edge, worst frame: {max(int((fr[0, :, 3] > 0).sum() + (fr[63, :, 3] > 0).sum() + (fr[:, 0, 3] > 0).sum() + (fr[:, 63, 3] > 0).sum()) for fr in loops[d])}")
    cell = lambda fr, z: Image.alpha_composite(Image.new("RGBA", (64, 64), H.GREY), Image.fromarray(fr)).resize((64 * z, 64 * z), Image.NEAREST).convert("RGB")
    film = []
    for i in range(8):
        c = Image.new("RGB", (4 * 200 + 8, 22 + 70 + 196), (128, 128, 128))
        ImageDraw.Draw(c).text((6, 4), "Midwinter horse: east (approved once the hat moves), south, west, north. Game size, then 3x.", fill=(255, 255, 255))
        for n, d in enumerate("ESWN"):
            c.paste(cell(loops[d][i], 1), (4 + n * 200 + 64, 22))
            c.paste(cell(loops[d][i], 3), (4 + n * 200, 22 + 70))
        film.append(c.quantize(colors=255, dither=Image.Dither.NONE))
    film[0].save(OUT / "loop.gif", save_all=True, append_images=film[1:], duration=260, loop=0, disposal=1)
    Z = 6
    sheet = Image.new("RGB", (3 * (64 * Z + 4) + 4, 64 * Z + 8), (128, 128, 128))
    for n, d in enumerate("SWN"):
        sheet.paste(cell(loops[d][2], Z), (4 + n * (64 * Z + 4), 4))
    sheet.save(OUT / "sheet.png")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
