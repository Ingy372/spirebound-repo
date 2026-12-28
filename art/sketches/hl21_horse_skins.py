#!/usr/bin/env python3
"""HL21: the horse's first two skins, on Tibia's horse in our dun (Jay approved it, 2026-12-27), EAST standing, one
picture each, with the live motion that needs no walking shown as a loop.

  a. Midwinter (Jay: "christmas lights that change color and flash"; "yes!! give it a santa hat as well and make the
     eyes normal"): a dark wire wound along the breast strap and reins and round the saddle cloth, single bright
     bulbs on it with a soft pixel beside each, four colours taking turns and every other bulb dimming in turn; a
     small santa hat behind the ear. The eye is the horse's own.
  b. War armour (Jay: "turn down the shine. the effect should only happen like once ever 15-20 seconds maybe"):
     plates on face, neck, breast and rump. Each plate takes the horse's own light and shade under it, tone for
     tone, into dark steel, so it follows the horse's shape; a thin gold rim, a red band inside it on breast and
     rump. One quiet glint crosses the breast plate once in 16 seconds.

The horse under the skin is the approved picture's own pixels (.local/review/hl20/horse/frames/E_0.png, built on a
Tibia frame, so it and everything made here stay under .local/). The script prints how many pixels differ from the
approved horse outside the skin's own pixels: it must be 0.

  python art/sketches/hl21_horse_skins.py     # -> .local/review/hl21/<skin>/{E_0.png, frames/, loop.gif, sheet.png}
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / ".local" / "review" / "hl20" / "horse" / "frames" / "E_0.png"
OUT = ROOT / ".local" / "review" / "hl21"
GREY = (128, 128, 128, 255)
LINE = (10, 8, 8)
WIRE = (20, 44, 30)
BULBS = [(255, 72, 60), (84, 232, 96), (255, 222, 76), (86, 156, 255)]
HAT = [(120, 24, 26), (168, 38, 36), (204, 62, 52), (232, 96, 80)]
FUR = [(176, 182, 190), (214, 218, 222), (244, 244, 240)]
STEEL = [(50, 50, 56), (74, 74, 82), (100, 100, 108), (130, 130, 138), (162, 162, 170), (194, 194, 200)]   # neutral, so it stands off the blue-black mane
EDGE = (22, 22, 26)
GOLD = [(132, 98, 40), (184, 146, 64)]
RED = [(74, 16, 18), (120, 24, 26), (168, 38, 36)]


def is_red(c):
    return int(c[0]) >= 2 * int(c[1]) and int(c[0]) >= 60


def put(a, x, y, c):
    if 0 <= x < 64 and 0 <= y < 64:
        a[y, x] = (*c, 255)


def outline(a, base):
    """a dark line round whatever the skin added outside the horse"""
    op = a[..., 3] > 0
    was = base[..., 3] > 0
    new = op & ~was
    pd = np.pad(new, 1)
    for y, x in zip(*np.nonzero(~op)):
        if pd[y + 1, x] or pd[y + 1, x + 2] or pd[y, x + 1] or pd[y + 2, x + 1]:
            a[y, x] = (*LINE, 255)


# ------------------------------------------------------------------ Midwinter
def wire_paths(base):
    """the wire's pixels in order: along the breast strap and reins, and round the saddle cloth"""
    red = np.zeros((64, 64), bool)
    for y, x in zip(*np.nonzero(base[..., 3])):
        red[y, x] = is_red(base[y, x])
    strap = sorted({(x, y) for y, x in zip(*np.nonzero(red)) if 38 <= x <= 56 and 37 <= y <= 42})
    line = {}
    for x, y in strap:                                             # one pixel per column: the strap's upper edge
        line.setdefault(x, y)
    for x in range(33, 45):                                        # the dark stretch of the rein, back to the saddle
        line.setdefault(x, 39 if x < 40 else 40)
    rein = [(x, line[x]) for x in sorted(line)]
    cloth = np.zeros((64, 64), bool)
    cloth[32:49, 19:39] = (base[32:49, 19:39, 3] > 0)
    for y in range(32, 49):                                        # the cloth with its saddle: from its first to its last red or leather pixel
        xs = [x for x in range(19, 39) if red[y, x]]
        cloth[y, :] = False
        if xs:
            cloth[y, min(xs):max(xs) + 1] = True
    edge = [(x, y) for y, x in zip(*np.nonzero(cloth))
            if not (cloth[y - 1, x] and cloth[y + 1, x] and cloth[y, x - 1] and cloth[y, x + 1])]
    cy, cx = np.mean([p[1] for p in edge]), np.mean([p[0] for p in edge])
    edge.sort(key=lambda p: math.atan2(p[1] - cy, p[0] - cx))
    return rein, edge


def santa_hat(a):
    rows = {19: (45, 51), 18: (44, 50), 17: (43, 48), 16: (42, 46), 15: (41, 44), 14: (40, 42)}   # the cone, flopping back
    for y, (x0, x1) in rows.items():
        for x in range(x0, x1 + 1):
            t = 3 if x == x1 and y <= 17 else 2 if (x - x0) >= (x1 - x0) / 2 else 1
            put(a, x, y, HAT[t if y < 19 else max(0, t - 1)])
    for x in range(45, 53):                                        # the fur band, on the brow behind the ear
        y = 20 + (1 if x >= 49 else 0)
        put(a, x, y, FUR[2 if x % 2 else 1])
        put(a, x, y + 1, FUR[0] if a[y + 1, x, 3] else FUR[1])
    for x, y, c in ((38, 14, FUR[1]), (39, 13, FUR[2]), (39, 14, FUR[2]), (38, 15, FUR[0]), (39, 15, FUR[1]), (40, 13, FUR[1])):
        put(a, x, y, c)                                            # the bobble


def midwinter(base, f):
    a = base.copy()
    rein, edge = wire_paths(base)
    santa_hat(a)
    for path, start in ((rein, 0), (edge, 1)):
        for x, y in path:
            put(a, x, y, WIRE)
        for n, (x, y) in enumerate(path[1::3]):
            c = BULBS[(n + start + f) % 4]
            dim = (n + f) % 2 == 1 and f % 2 == 1                  # every other bulb dims on every other beat
            if dim:
                c = tuple(int(v * 0.45 + w * 0.55) for v, w in zip(c, WIRE))
            put(a, x, y, c)
            if not dim:                                            # the soft pixel beside it
                for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                    xx, yy = x + dx, y + dy
                    if base[yy, xx, 3] and (xx, yy) not in path and tuple(base[yy, xx, :3]) != (0, 0, 0):
                        a[yy, xx, :3] = [int(u * 0.55 + v * 0.45) for u, v in zip(a[yy, xx, :3], c)]
                        break
    outline(a, base)
    return a


# ------------------------------------------------------------------ War armour
PLATES = {                                                             # polygons on the approved east picture
    "face": [(50, 23), (56, 21), (62, 26), (62, 29), (58, 28), (55, 27), (51, 27)],
    "neck": [(39, 25), (48, 23), (51, 30), (50, 36), (43, 38), (37, 34)],
    "breast": [(44, 37), (56, 35), (59, 40), (58, 48), (50, 48), (44, 43)],
    "rump": [(11, 36), (18, 32), (19, 47), (15, 49), (10, 47), (9, 40)],
}


def plate_masks(base):
    out = {}
    for name, poly in PLATES.items():
        im = Image.new("L", (64, 64), 0)
        ImageDraw.Draw(im).polygon(poly, fill=255)
        m = (np.array(im) > 0) & (base[..., 3] > 0)
        for y, x in zip(*np.nonzero(m)):                           # the horse's own outline, its eye and its tack stay
            c = base[y, x, :3]
            s = int(c[0]) + int(c[1]) + int(c[2])
            if s < 40 or s > 560 or (is_red(c) and name != "face"):
                m[y, x] = False
        out[name] = m
    return out


def depth(m, base):
    """how many pixels each plate pixel lies in from the plate's edge on the coat (1 = the edge itself)"""
    d = np.zeros(m.shape, int)
    inside = lambda q: 0 <= q[0] < 64 and 0 <= q[1] < 64
    ring = [(y, x) for y, x in zip(*np.nonzero(m))
            if any(inside(q) and base[q][3] and not m[q] and int(base[q][:3].astype(int).sum()) >= 40
                   for q in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)))]
    n = 1
    while ring:
        for q in ring:
            d[q] = n
        n += 1
        ring = [(y, x) for y, x in zip(*np.nonzero(m & (d == 0)))
                if any(inside(q) and d[q] == n - 1 for q in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)))]
    d[m & (d == 0)] = 9                                            # nowhere near a coat edge: the plate's middle
    return d


def armour(base, glint=None):
    a = base.copy()
    masks = plate_masks(base)
    every = np.zeros((64, 64), bool)
    for name, m in masks.items():
        every |= m
        ss = [int(base[y, x, :3].astype(int).sum()) for y, x in zip(*np.nonzero(m))]
        lo, hi = min(ss), max(ss)
        rows = np.nonzero(m.any(1))[0]
        top, bot = rows.min(), rows.max()
        d = depth(m, base)
        for y, x in zip(*np.nonzero(m)):
            s = int(base[y, x, :3].astype(int).sum())
            t = 0.35 * (s - lo) / max(1, hi - lo) + 0.65 * (1 - (y - top) / max(1, bot - top))   # the horse's own shading under it, and light from above
            if name == "neck":                                     # lames: bands across the neck, each with a lit edge and a dark seam
                k = (x - y) % 4
                t = 0.0 if k == 0 else min(1.0, t + 0.3) if k == 1 else t
            c = STEEL[min(len(STEEL) - 1, int(t * len(STEEL)))]
            if name == "face":                                     # too small for three rings: a gold edge and bright steel
                c = GOLD[1] if d[y, x] == 1 else STEEL[min(len(STEEL) - 1, 3 + int(t * 3))]
            elif d[y, x] == 1:
                c = EDGE                                           # the plate's own dark edge on the coat
            elif d[y, x] == 2 and name != "neck":
                c = GOLD[1 if (x + y) % 3 else 0]                  # a thin gold line inside it
            elif d[y, x] == 3 and name in ("breast", "rump"):
                c = RED[2 if t > 0.5 else 1]                       # and our red band inside that
            a[y, x, :3] = c
    if glint is not None:                                          # one quiet glint: a short slanting line, one tone up
        m = masks["breast"]
        for y, x in zip(*np.nonzero(m)):
            if x + y == 88 + glint * 3 and tuple(a[y, x, :3]) in STEEL:
                i = STEEL.index(tuple(a[y, x, :3]))
                a[y, x, :3] = (222, 224, 228) if i >= len(STEEL) - 1 else STEEL[i + 1]
    return a, every


# ------------------------------------------------------------------ sheets
def cell(f, z):
    c = Image.new("RGBA", (64, 64), GREY)
    c.alpha_composite(Image.fromarray(f))
    return c.resize((64 * z, 64 * z), Image.NEAREST)


def panel(base, f, title):
    im = Image.new("RGBA", (2 * 196 + 12, 22 + 68 + 196 + 8), GREY)
    ImageDraw.Draw(im).text((6, 4), title, fill=(255, 255, 255))
    im.alpha_composite(cell(base, 1), (4, 22))
    im.alpha_composite(cell(f, 1), (4 + 68, 22))
    im.alpha_composite(cell(base, 3), (4, 22 + 68))
    im.alpha_composite(cell(f, 3), (4 + 200, 22 + 68))
    return im.convert("RGB")


def save(name, base, frames, durations, title, skin):
    out = OUT / name
    (out / "frames").mkdir(parents=True, exist_ok=True)
    Image.fromarray(frames[0]).save(out / "E_0.png")
    for i, f in enumerate(frames):
        Image.fromarray(f).save(out / "frames" / f"E_0_{i}.png")
    film = [panel(base, f, title).quantize(colors=255, dither=Image.Dither.NONE) for f in frames]
    film[0].save(out / "loop.gif", save_all=True, append_images=film[1:], duration=durations, loop=0, disposal=1)
    Z = 6
    sheet = Image.new("RGB", (len(frames[:4]) * (64 * Z + 4) + 4, 64 * Z + 8), (128, 128, 128))
    for i, f in enumerate(frames[:4]):
        sheet.paste(cell(f, Z).convert("RGB"), (4 + i * (64 * Z + 4), 4))
    sheet.save(out / "sheet.png")
    worst = max(int(((f != base).any(-1) & ~skin).sum()) for f in frames)
    box = np.nonzero(skin)
    print(f"{name}: pixels that differ from the approved horse outside the skin's own pixels, worst frame: {worst}; the skin covers {int(skin.sum())} pixels, "
          f"box x {box[1].min()} to {box[1].max()}, y {box[0].min()} to {box[0].max()}; the horse has {int((base[..., 3] > 0).sum())}")
    return out


def main():
    base = np.array(Image.open(BASE).convert("RGBA"))
    frames = [midwinter(base, f) for f in range(8)]
    skin = np.zeros((64, 64), bool)
    for f in frames:
        skin |= (f != base).any(-1)
    save("midwinter", base, frames, 260, "Left: the approved horse. Right: Midwinter lights. Game size, then 3x.", skin)
    still, every = armour(base)
    frames = [still] + [armour(base, g)[0] for g in range(4)]
    edge = (still != base).any(-1)
    save("war_armour", base, frames, [16000, 110, 110, 110, 110], "Left: the approved horse. Right: war armour (one glint in 16 s). Game size, then 3x.", edge | every)
    print("the armour's plates:", {k: int(m.sum()) for k, m in plate_masks(base).items()})


if __name__ == "__main__":
    main()
