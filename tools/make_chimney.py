#!/usr/bin/env python3
"""HB14: the chimney with its smoke, a house-set piece (art/HOUSE_SET.md). Finished from sketch A, the lead's pick
(2026-12-22): a fieldstone stack with a slate cap and a soot ring round the flue, and smoke as uneven lobed puffs that
roll up and to the left on one path, in three greys, thinning to nothing at the top. 64 x 64, 8 frames, the stack on
the bottom-right tile (rule H4). Drawn pixel by pixel; no Tibia sprite is copied or traced.

    python tools/make_chimney.py            writes art/output/item_house_chimney/frames/E_1.png ... E_8.png
    python tools/make_chimney.py --review   also the 3x review sheet on Tibia roofs in .local/review/hb14/ (local only)

tools/make_house_set.py --sheet packs the frames into the house set; tools/mapgen.py puts it over every hearth.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "art" / "pipeline"))
sys.path.insert(0, str(ROOT / "tools"))
from outfit_palette import ramp  # noqa: E402

OUT = ROOT / "art" / "output" / "item_house_chimney" / "frames"

STONE = ramp((44, 42, 40), (220, 214, 200), (128, 122, 112))
STONE2 = ramp((52, 46, 40), (210, 196, 176), (138, 124, 106))
SLATE = ramp((24, 28, 36), (150, 160, 176), (70, 78, 92))
OUTL = (26, 22, 20, 255)
FLUE = (12, 9, 9, 255)
SOOT = [(56, 48, 44, 255), (84, 80, 80, 255)]           # inner ring, outer speckle
SM_LIGHT, SM_MID, SM_SHADE, SM_SOOT = (234, 233, 229), (188, 187, 185), (140, 140, 143), (112, 108, 106)
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
N = 8                       # frames
K = 7                       # puffs alive at once


def h2(x, y, s=0):
    n = (x * 374761393 + y * 668265263 + s * 2147483647) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) / 0xFFFFFFFF


def px(im, x, y, c):
    x, y = int(x), int(y)
    if 0 <= x < 64 and 0 <= y < 64:
        im.putpixel((x, y), tuple(c) + (255,) if len(c) == 3 else c)


def box(im, x0, y0, w, d, h, top, south, east):
    """Tibia box: footprint x0..x0+w-1, y0..y0+d-1, h px tall, drawn shifted up-left by h; faces top, south, east."""
    for x in range(x0, x0 + w):
        for k in range(h + 1):
            px(im, x - k, y0 + d - 1 - k, south(x, k))
    for y in range(y0, y0 + d):
        for k in range(h + 1):
            px(im, x0 + w - 1 - k, y - k, east(y, k))
    for x in range(x0, x0 + w):
        for y in range(y0, y0 + d):
            px(im, x - h, y - h, top(x, y))
    for x in range(x0 - h, x0 + w - h):
        px(im, x, y0 - h - 1, OUTL)
    for y in range(y0 - h, y0 + d - h):
        px(im, x0 - h - 1, y, OUTL)
    for x in range(x0, x0 + w):
        px(im, x, y0 + d, OUTL)
    for y in range(y0, y0 + d):
        px(im, x0 + w, y, OUTL)
    for k in range(h + 1):
        px(im, x0 - k - 1, y0 + d - 1 - k, OUTL)
        px(im, x0 + w - k, y0 - k - 1, OUTL)


def fieldstone(light, seed):
    """Coursed fieldstone: rows of 4 px, stones 4-7 px long, each with its own tone, a lit top row and dark mortar."""
    def f(a, k):
        row = k // 4
        if k % 4 == 0:
            return STONE[max(0, light - 3)]                          # mortar course
        # stone joints: staggered per row, lengths 4..7 from the hash
        pos, j = 0, 0
        while True:
            ln = 4 + int(h2(row, j, seed) * 4)
            if pos + ln > a + row * 3 + 40:
                break
            pos += ln; j += 1
        start = pos
        if a + row * 3 + 40 == start:
            return STONE[max(0, light - 3)]                          # vertical joint
        ramp_ = STONE if h2(row, j, seed + 7) < 0.55 else STONE2
        t = light + (1 if k % 4 == 3 else 0) + (-1 if h2(row, j, seed + 3) < 0.25 else 0)
        if h2(a, k, seed + 11) < 0.06:
            t -= 1                                                   # pitting
        return ramp_[max(0, min(7, t))]
    return f


def stack(im):
    x0, y0, w, d, h = 47, 47, 12, 12, 13
    box(im, x0, y0, w, d, h, lambda x, y: STONE[3], fieldstone(4, 1), fieldstone(2, 2))
    # slate cap, one px wider all round, 2 px thick, sitting on the top
    cx0, cy0, cw, cd, ch = x0 - h - 1 + 2, y0 - h - 1 + 2, w + 2, d + 2, 2
    def ctop(x, y):
        return SLATE[5] if (x + 2 * y) % 5 == 0 else SLATE[4]
    box(im, cx0, cy0, cw, cd, ch, ctop, lambda a, k: SLATE[3 if k else 2], lambda a, k: SLATE[2 if k else 1])
    tx, ty = cx0 - ch, cy0 - ch                                     # the cap's top face on the canvas
    # flue opening, a soot ring round it, then soot speckle on the slate
    fx0, fy0, fx1, fy1 = tx + 4, ty + 4, tx + cw - 4, ty + cd - 4
    for x in range(tx + 1, tx + cw - 1):
        for y in range(ty + 1, ty + cd - 1):
            inside = fx0 <= x < fx1 and fy0 <= y < fy1
            ring = fx0 - 1 <= x < fx1 + 1 and fy0 - 1 <= y < fy1 + 1
            if inside:
                px(im, x, y, FLUE if not (y == fy0 and x > fx0) else SOOT[0])   # back lip catches a little
            elif ring:
                px(im, x, y, SOOT[0])
            elif h2(x, y, 5) < 0.35 and (fx0 - 2 <= x < fx1 + 2 and fy0 - 2 <= y < fy1 + 2):
                px(im, x, y, SOOT[1])
    return (fx0 + fx1) / 2 - 0.5, (fy0 + fy1) / 2 - 0.5


def smoke(im, fx, fy, t):
    """K puffs on one path; puff k sits at u = (k + t) / K, so frame 8 hands on to frame 1 without a jump.
    Each puff is a lobed mask; light where the pixel up-left of it is outside the puff, shade where the pixel
    down-right is outside; newer (lower) puffs are drawn over older ones; the top thins by a clumpy dither."""
    puffs = []
    for k in range(K):
        u = (k + t) / K
        cx = fx - 21 * u - 7 * u * u + 1.8 * math.sin(u * 7.0)
        cy = fy - 1 - 34 * u + 1.0 * math.cos(u * 5.5)
        R = 2.2 + 7.6 * u
        puffs.append((u, cx, cy, R))
    puffs.sort(key=lambda p: -p[0])
    owner = {}                                   # pixel -> (u, kept); newer puffs overwrite older ones
    for u, cx, cy, R in puffs:
        p1, p2 = 1.7 + 5.0 * u, 4.1 - 3.0 * u
        dens = 1.0 if u < 0.34 else max(0.0, 1 - (u - 0.34) / 0.6)
        for y in range(int(cy - R * 1.3) - 1, int(cy + R * 1.3) + 2):
            for x in range(int(cx - R * 1.3) - 1, int(cx + R * 1.3) + 2):
                dx, dy = x - cx, y - cy
                th = math.atan2(dy, dx)
                rr = R * (1 + 0.17 * math.sin(3 * th + p1) + 0.08 * math.sin(5 * th + p2))
                if math.hypot(dx, dy) > rr:
                    continue
                kept = dens >= 1 or 0.5 * h2(x // 2, y // 2, 31) + 0.5 * BAYER[y % 4][x % 4] / 16 < dens
                owner[(x, y)] = (u, kept)
    full = {q for q, (u, kept) in owner.items() if u < 0.5}          # the solid body, for the column's light edge
    for (x, y), (u, kept) in owner.items():
        if not kept:
            continue
        def out(qx, qy):
            return (qx, qy) not in owner
        lit = out(x - 1, y - 1) or out(x - 2, y - 2) or out(x - 1, y - 2) or out(x - 3, y - 2) or out(x - 2, y - 3)
        shade = out(x + 1, y + 1) or out(x + 1, y + 2)
        dn = owner.get((x + 1, y + 1))
        crease = dn is not None and dn[0] > u + 0.05 and (x, y) in full     # this puff's lower edge over an older one
        if u < 0.1:
            c = SM_SOOT if not lit else SM_MID
        elif shade and u < 0.65:
            c = SM_SHADE
        elif lit:
            c = SM_LIGHT
        elif crease:
            c = SM_SHADE if u < 0.45 else SM_MID
        else:
            c = SM_MID if u < 0.6 else SM_LIGHT
        px(im, x, y, c)


def frame(t, with_smoke=True):
    im = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    fx, fy = stack(im)
    if with_smoke:
        smoke(im, fx, fy, t)
    return im


def review():
    """The frames on a Tibia shingle and straw roof at 3x (the roof sprites are Tibia's: local only)."""
    import maprender as MR
    import spriteview as sv
    pat = MR.load_patterns(); spr = sv.Sprites()
    out = ROOT / ".local" / "review" / "hb14"; out.mkdir(parents=True, exist_ok=True)
    frames = [frame(k / N) for k in range(N)]
    for item, name in ((1197, "shingle"), (1152, "straw")):
        g = spr.get(pat[item]["sprites"][0]).convert("RGBA")
        r = Image.new("RGBA", (96, 96))
        for x in (0, 32, 64):
            for y in (0, 32, 64):
                r.paste(g, (x, y), g)
        gif = []
        for f in frames:
            on = r.copy(); on.alpha_composite(f, (32, 32)); gif.append(on.resize((288, 288), Image.NEAREST))
        gif[0].save(out / f"chimney_on_{name}_3x.gif", save_all=True, append_images=gif[1:], duration=180, loop=0)
    print(f"make_chimney: review gifs in {out.relative_to(ROOT)}")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for k in range(N):
        frame(k / N).save(OUT / f"E_{k + 1}.png")
    print(f"make_chimney: {N} frames in {OUT.relative_to(ROOT)}")
    if "--review" in sys.argv:
        review()


if __name__ == "__main__":
    main()
