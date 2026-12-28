#!/usr/bin/env python3
"""The Starweaver standing, facing east, alive (Jay, 2026-12-27: "beautiful job with the face ... i love the design we
currently have, but can we animate it so its more flashy/showy"). The design and the face are frozen: every frame
starts from the approved picture (art/shop/out/starweaver_noble/E_0.png) and only light and a little cloth are laid on.

One idea, starlight (white, pale blue, deep blue; gold stays on the clasp and the crescent only):
  spark      a bright point runs down the joined stars from collar to hem every 8 frames; each star flares to a
             four-armed glint as it passes and the line behind it glows and fades
  shooting   once a loop a shooting star crosses the robe on the other diagonal, with a tail
  hem        small stars break off the ragged hem, drift up and back and go out: three to five in the air
  orb        the light in her hand swells twice a loop and lights her sleeve and chin one step
  crescent   a shine passes along its curve once a loop and its tip glints
  cloth      a lock of hair and the hem lift and settle by a pixel

FRAMES: the client's file keeps the number of standing frames in one byte (tools/otformats.py), so 255 at most; of
Tibia's own 1,399 looks the most any carries standing is 17 (13 on a coloured outfit). This loop is 24 frames of
190 ms (4.6 s); it can be cut to 16 by dropping one of the three spark runs.

  python art/shop/starweaver_live2.py   -> art/shop/out/starweaver_live2/{f_NN.png, E_NN.png, film.png, sheet.png}
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
SRC = HERE / "out" / "starweaver_noble"
D = HERE / "out" / "starweaver_live2"
N, MS = 24, 190
WHITE, PALE, BLUE, DEEP, MID = (255, 255, 255), (0xbc, 0xd0, 0xff), (0x70, 0x8c, 0xe2), (0x37, 0x47, 0xa2), (0x2c, 0x3a, 0x96)
CLOTH = {(0x0a, 0x0c, 0x34), (0x14, 0x19, 0x50), (0x1d, 0x26, 0x6c), (0x0b, 0x0e, 0x35), (0x2c, 0x3a, 0x96), (0x37, 0x47, 0xa2), (0x27, 0x33, 0x88),
         (0x4d, 0x60, 0xbb), (0x25, 0x31, 0x80), (0x14, 0x1b, 0x57), (0x78, 0x92, 0xec), BLUE, PALE}        # the star-cloth and its starlight
LIFT = [(0x0a, 0x0c, 0x34), (0x14, 0x19, 0x50), (0x1d, 0x26, 0x6c), (0x2c, 0x3a, 0x96), (0x37, 0x47, 0xa2)]   # the cloth's navies, dark to light
SKIN = [(0x72, 0x43, 0x33), (0x91, 0x5a, 0x43), (0xaf, 0x71, 0x54), (0xc7, 0x89, 0x69)]
GOLD = {(0xff, 0xfc, 0xe2), (0xd6, 0xc4, 0x84)}
ORB = (42, 42)                                 # the light in her hand
CHIN = ((34, 33), (35, 33))                    # the two skin pixels of her chin nearest the light


def col(a, x, y):
    return tuple(int(v) for v in a[y, x][:3])


def put(a, x, y, c, on=None):
    """Light laid on a pixel: only inside the square and, when `on` is given, only on that kind of pixel."""
    if 0 <= x < 64 and 0 <= y < 64 and (on is None or (a[y, x, 3] and col(a, x, y) in on)):
        a[y, x] = (*c, 255)


def line(p, q):
    (x0, y0), (x1, y1) = p, q
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    return [(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)) for i in range(n + 1)]


def stars(a):
    """Her own stars: each group of white pixels on the cloth below the collar, but for the orb; collar to hem."""
    seen, out = set(), []
    for y in range(36, 64):
        for x in range(64):
            if (x, y) in seen or not a[y, x, 3] or col(a, x, y) != WHITE or (abs(x - ORB[0]) <= 2 and abs(y - ORB[1]) <= 2):
                continue
            grp, todo = [], [(x, y)]
            while todo:
                q = todo.pop()
                if q in seen or not (0 <= q[0] < 64 and 0 <= q[1] < 64) or not a[q[1], q[0], 3] or col(a, *q) != WHITE:
                    continue
                seen.add(q)
                grp.append(q)
                todo += [(q[0] + 1, q[1]), (q[0] - 1, q[1]), (q[0], q[1] + 1), (q[0], q[1] - 1)]
            if any(col(a, gx + dx, gy + dy) in CLOTH for gx, gy in grp for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if a[gy + dy, gx + dx, 3]):
                out.append((round(sum(g[0] for g in grp) / len(grp)), round(sum(g[1] for g in grp) / len(grp))))
    return sorted(out, key=lambda s: s[0] + s[1])


def frame(base, f, S, path, hem):
    a = base.copy()
    # ---- the orb: swells twice a loop, a step of light on sleeve and chin
    swell = max(0.0, math.cos(2 * math.pi * (f - 5) / 12))            # 1 at frames 5 and 17
    if swell > 0.5:
        r = 4 if swell > 0.85 else 3
        for y in range(ORB[1] - r, ORB[1] + r + 1):
            for x in range(ORB[0] - r, ORB[0] + r + 1):
                if (x - ORB[0]) ** 2 + (y - ORB[1]) ** 2 <= r * r + 1 and a[y, x, 3] and col(a, x, y) in LIFT[:4]:
                    put(a, x, y, LIFT[LIFT.index(col(a, x, y)) + 1])
        for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2)):
            put(a, ORB[0] + dx, ORB[1] + dy, PALE)                     # the orb's own rim brightens
        if swell > 0.85:
            for dx, dy in ((3, 0), (-3, 0), (0, 3), (0, -3)):
                put(a, ORB[0] + dx, ORB[1] + dy, PALE, CLOTH)
            for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2)):
                put(a, ORB[0] + dx, ORB[1] + dy, WHITE)
            for x, y in CHIN:
                if col(a, x, y) in SKIN[:3]:
                    put(a, x, y, SKIN[SKIN.index(col(a, x, y)) + 1])
    # ---- the spark down the joined stars, every 8 frames
    t = (f % 8) / 7 * (len(path) - 1)
    head = int(round(t))
    for back in range(1, 13):                                          # the line behind it glows and fades
        i = head - back
        if 0 <= i < len(path):
            put(a, *path[i], PALE if back <= 3 else BLUE if back <= 8 else DEEP, CLOTH)
    for s in S:
        d = min(abs(path.index(s) - head), 99) if s in path else 99
        if d <= 2:                                                     # a star flares as the spark passes
            for k, tone in ((1, WHITE), (2, WHITE), (3, PALE)) if d == 0 else ((1, WHITE), (2, PALE)) if d == 1 else ((1, PALE),):
                for dx, dy in ((k, 0), (-k, 0), (0, k), (0, -k)):
                    put(a, s[0] + dx, s[1] + dy, tone, CLOTH | {WHITE})
            put(a, *s, WHITE, CLOTH | {WHITE})
    put(a, *path[head], WHITE, CLOTH | {WHITE})
    # ---- once a loop a shooting star crosses the robe on the other diagonal
    if 11 <= f <= 15:
        way = line((57, 44), (40, 58))
        i = int((f - 11) / 4 * (len(way) - 1))
        for back, tone in ((0, WHITE), (1, WHITE), (2, PALE), (3, PALE), (4, BLUE), (5, BLUE), (6, DEEP)):
            if 0 <= i - back < len(way):
                put(a, *way[i - back], tone, CLOTH | {WHITE})
    # ---- the crescent: a shine along its curve, a glint at its tip
    gold = sorted(((x, y) for y in range(14, 24) for x in range(20, 32) if a[y, x, 3] and col(a, x, y) in GOLD), key=lambda q: -q[1])
    if 18 <= f <= 22:
        lo = 22 - (f - 18) * 1.6
        for x, y in gold:
            if lo - 1.2 <= y <= lo + 0.4:
                put(a, x, y, WHITE)
    if f in (23, 0, 1):
        tx, ty = min(gold, key=lambda q: q[1])
        for dx, dy in ((0, 0),) + (((1, 0), (-1, 0), (0, 1), (0, -1)) if f == 0 else ()):
            put(a, tx + dx, ty + dy, WHITE if (dx, dy) == (0, 0) or a[ty + dy, tx + dx, 3] else PALE)
    # ---- cloth: the hem and one lock of hair lift and settle
    lift = math.sin(2 * math.pi * f / N)
    if lift > 0.35:
        b = a.copy()
        for y in range(56, 62):
            n = 1 if (y < 59 or lift < 0.8) else 2
            b[y] = 0
            b[y, :64 - n] = a[y, n:]
        a = b
        a[35, 25] = 0                                                   # the lock's end, one pixel shorter
        a[35, 26] = base[35, 25]
    # ---- the hem dissolves into starlight: small stars drift up and back and go out
    for j, (hx, hy, vx, vy, born) in enumerate(hem):
        age = (f - born) % N
        if age >= 9:
            continue
        x, y = int(round(hx + vx * age)), int(round(hy + vy * age))
        tone = WHITE if age <= 2 else PALE if age <= 5 else BLUE
        if 0 <= x < 64 and 0 <= y < 64 and not a[y, x, 3]:
            put(a, x, y, tone)
            if age in (1, 2, 3):                                       # a little cross while it is young
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if 1 <= x + dx < 63 and 1 <= y + dy < 63 and not a[y + dy - 1:y + dy + 2, x + dx - 1:x + dx + 2, 3].any():   # clear of her edge, so no
                        put(a, x + dx, y + dy, PALE if age < 3 else BLUE)                                                    # empty pixel is shut in
    return a


def main():
    D.mkdir(parents=True, exist_ok=True)
    base = np.array(Image.open(SRC / "E_0.png").convert("RGBA"))
    S = stars(base)
    path = []
    for p, q in zip(S, S[1:]):
        path += line(p, q)[:-1]
    path.append(S[-1])
    rng = np.random.default_rng(11)
    edge = [(x, y) for y in range(55, 62) for x in range(42, 58) if base[y, x, 3] and not base[y, x - 1, 3]] + \
           [(x, 60) for x in range(48, 57) if base[59, x, 3]]
    hem = []
    for j in range(12):                                                 # one is born every second frame and lives nine
        x, y = edge[int(rng.integers(len(edge)))]
        hem.append((x - 1, y, -rng.uniform(0.7, 1.3), -rng.uniform(0.5, 1.1), j * 2))
    frames = [frame(base, f, S, path, hem) for f in range(N)]
    for old in D.glob("[fE]_*.png"):
        old.unlink()
    for f, a in enumerate(frames):
        Image.fromarray(a).save(D / f"f_{f:02d}.png")
        Image.fromarray(a).save(D / f"E_{f}.png")                       # the same, named for the face check
    for v in "SNW":
        Image.open(SRC / f"{v}_0.png").save(D / f"{v}_0.png")           # only so the face check has four directions
    # ---- what changed, by kind
    face = np.zeros((64, 64), bool)
    face[28:35, 31:37] = True
    skin = np.array([[bool(base[y, x, 3]) and col(base, x, y) in set(SKIN) | {(0x14, 0x0c, 0x0a)} for x in range(64)] for y in range(64)]) & face
    trim = np.array([[bool(base[y, x, 3]) and col(base, x, y) not in CLOTH | {WHITE} | GOLD | set(SKIN) and y < 55 for x in range(64)] for y in range(64)])
    ch = [(f != base).any(-1) for f in frames]
    print("stars on her robe:", len(S), "; the spark's road:", len(path), "pixels")
    print("face pixels changed in each frame (the chin's step of light):", [int((c & skin).sum()) for c in ch])
    print("hair, crescent's outline, trim, clasp, staff and outline pixels changed above the hem:", [int((c & trim & ~skin).sum()) for c in ch])
    print("hem stars in the air in each frame:", [sum(1 for (_, _, _, _, b) in hem if (f - b) % N < 9) for f in range(N)])
    print("pixels of the picture that differ from the frame before:", [int((frames[f] != frames[f - 1]).any(-1).sum()) for f in range(N)])
    # ---- the picture: still beside moving, on grey and on dark ground, game size first, then 3x
    GREY, DARK = (128, 128, 128, 255), (34, 40, 34, 255)
    film = []
    for a in frames:
        im = Image.new("RGBA", (12 + 4 * 76 + 4 * 204, 26 + 192 + 12), (60, 60, 66, 255))
        dr = ImageDraw.Draw(im)
        dr.text((12, 6), "game size: still, moving on grey; still, moving on dark ground   |   then three times the size", fill=(235, 235, 235, 255))
        cells = [(base, GREY), (a, GREY), (base, DARK), (a, DARK)]
        for i, (pic, bg) in enumerate(cells):
            t = Image.new("RGBA", (64, 64), bg)
            t.alpha_composite(Image.fromarray(pic))
            im.alpha_composite(t, (12 + i * 76, 26))
            im.alpha_composite(t.resize((192, 192), Image.NEAREST), (12 + 4 * 76 + i * 204, 26))
        film.append(im)
    film[0].save(D / "film.png", save_all=True, append_images=film[1:], duration=MS, loop=0)
    sh = Image.new("RGBA", (12 + 8 * 198, 12 + 3 * 198), DARK)
    for f, a in enumerate(frames):
        t = Image.new("RGBA", (64, 64), DARK if f % 2 else GREY)
        t.alpha_composite(Image.fromarray(a))
        sh.alpha_composite(t.resize((192, 192), Image.NEAREST), (12 + (f % 8) * 198, 12 + (f // 8) * 198))
    sh.save(D / "sheet.png")
    print(D)


if __name__ == "__main__":
    main()
