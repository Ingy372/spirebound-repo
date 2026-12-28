#!/usr/bin/env python3
"""The Starweaver standing, facing east, alive and turned up (the lead, 2026-12-27, on the first loop: "right idea,
too quiet ... side by side the frames look nearly the same"; Jay asked for "more flashy/showy"). Face, hair, robe
shape and the still design stay frozen: every frame is the first loop's frame (starweaver_live2.py, laid on the
approved picture) with more starlight laid on the robe's own cloth and in the empty air round her.

  constellation  six stars joined by fine lines draw themselves in the air behind her shoulder (frames 0 to 7), hold
                 and twinkle (8 to 12), and fall apart into sparks (13 to 17)
  orbit          two stars go round her, in front of the robe on one half of the turn and behind it on the other
  hem            a star leaves the hem every frame and lives eight: seven or eight in the air
  shooting star  crosses the open air in front of her (frames 8 to 13), nine pixels of tail
  wave           the robe goes near dark for two frames (18, 19), then a wave of light runs up it from hem to collar
                 (20 to 23, ending on 0), every star on it flaring as the wave passes

  python art/shop/starweaver_live3.py   -> art/shop/out/starweaver_live3/{f_NN.png, E_N.png, film.png, sheet.png}
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
import starweaver_live2 as L  # noqa: E402

D = L.HERE / "out" / "starweaver_live3"
N, MS = L.N, 170
WHITE, PALE, BLUE, DEEP = L.WHITE, L.PALE, L.BLUE, L.DEEP
CON = [(4, 37), (10, 31), (16, 36), (12, 43), (19, 47), (7, 50)]             # the constellation, in the order it is drawn
JOIN = [(0, 1), (1, 2), (2, 3), (3, 4), (3, 5)]
UP = [(0x4d, 0x60, 0xbb), (0x78, 0x92, 0xec), PALE]                            # the steps above the cloth's lightest navy


def air(base, a, x, y, c):
    """Light in the air: only on an empty pixel that is clear of her by a pixel, so nothing is shut in at her edge."""
    if 1 <= x < 63 and 1 <= y < 63 and not base[y - 1:y + 2, x - 1:x + 2, 3].any():
        a[y, x] = (*c, 255)


def glint(base, a, x, y, size, core=WHITE, arm=PALE, on_her=False):
    put = (lambda px, py, c: L.put(a, px, py, c) if (0 <= px < 64 and 0 <= py < 64 and base[py, px, 3] and L.col(base, px, py) in L.CLOTH | {WHITE}) else None) if on_her else (lambda px, py, c: air(base, a, px, py, c))
    for k in range(1, size + 1):
        for dx, dy in ((k, 0), (-k, 0), (0, k), (0, -k)):
            put(x + dx, y + dy, arm if k == size and size > 1 else core)
    put(x, y, core)


def lift(c, steps):
    ladder = L.LIFT + UP
    if c in ladder:
        return ladder[max(0, min(len(ladder) - 1, ladder.index(c) + steps))]
    return None


def frame(base, a, f, S, con=True, shoot=True, die=False):
    """con, shoot: draw the constellation and the shooting star. die: Jay's correction of 2026-12-28 (art/shop/jay28.py):
    the two orbiting stars fall apart into sparks at frame 13, as the constellation used to, and are away until the loop
    starts over."""
    cloth = np.array([[bool(base[y, x, 3]) and L.col(base, x, y) in L.CLOTH and y >= 36 for x in range(64)] for y in range(64)])
    star = np.array([[bool(base[y, x, 3]) and L.col(base, x, y) == WHITE and y >= 36 and any(abs(x - sx) <= 2 and abs(y - sy) <= 2 for sx, sy in S) for x in range(64)] for y in range(64)])
    # ---- the beat of near dark, then the wave of light up the robe
    if f in (18, 19):
        for y, x in zip(*np.nonzero(cloth)):
            c = lift(L.col(a, x, y), -1 if f == 18 else -2)
            if c:
                a[y, x] = (*c, 255)
            elif L.col(a, x, y) in (PALE, BLUE, (0x78, 0x92, 0xec), (0x4d, 0x60, 0xbb)):
                a[y, x] = (*L.LIFT[3], 255)
        for y, x in zip(*np.nonzero(star)):
            a[y, x] = (*(BLUE if f == 18 else DEEP), 255)
    j = {20: 0, 21: 1, 22: 2, 23: 3, 0: 4}.get(f)
    if j is not None:
        front = 111 - j * 13                                           # x + y of the wave's upper edge: the hem is at 124, the collar at 72
        for y, x in zip(*np.nonzero(cloth)):
            d = (x + y) - front
            if 0 <= d < 13:
                c = PALE if d < 3 else UP[1] if d < 6 else lift(L.col(a, x, y), 3 if d < 10 else 2)     # a bright bar, and its glow behind it
                if c:
                    a[y, x] = (*c, 255)
            elif d < 0 and j < 4:                                      # the robe above the wave is still dark
                c = lift(L.col(a, x, y), -1)
                if c:
                    a[y, x] = (*c, 255)
        for sx, sy in S:
            d = (sx + sy) - front
            if 0 <= d < 13:
                for k in (1, 2, 3):
                    for dx, dy in ((k, 0), (-k, 0), (0, k), (0, -k)):
                        L.put(a, sx + dx, sy + dy, WHITE if k < 3 else PALE, L.CLOTH | {WHITE} | set(UP))
                L.put(a, sx, sy, WHITE)
    # ---- the constellation behind her shoulder
    if not con:
        pass
    elif f <= 12:
        shown = min(len(CON), f * 0.8 + 1)                            # a new star every frame and a bit
        for (i, k) in JOIN:
            if k < int(shown):
                for q in L.line(CON[i], CON[k])[1:-1]:
                    air(base, a, *q, BLUE if (q[0] + q[1] + f) % 3 else DEEP)
            elif i < int(shown) and k == int(shown):                  # the line reaching for the next star
                way = L.line(CON[i], CON[k])
                for q in way[1:max(1, int(len(way) * (shown % 1)))]:
                    air(base, a, *q, PALE)
        for i, (x, y) in enumerate(CON[:int(shown)]):
            new = int(shown) - 1 == i and f <= 7
            glint(base, a, x, y, 3 if new else 2 if (i + f) % 3 == 0 else 1, arm=PALE if new or (i + f) % 3 == 0 else BLUE)
    elif f <= 17:
        age = f - 12                                                  # 1..5: it falls apart
        for i, (x, y) in enumerate(CON):
            for s, (vx, vy) in enumerate(((-0.9, 1.2), (0.8, 1.5), (0.1, 2.0))):
                if age <= 5 - (i + s) % 2:
                    air(base, a, int(round(x + vx * age)), int(round(y + vy * age + 0.25 * age * age)), WHITE if age <= 1 else PALE if age <= 3 else BLUE)
    # ---- two stars going round her
    for o in (0, 1):
        if die and f >= 13:
            if f <= 17:                                               # the star falls apart where it was: three sparks dropping away
                t_ = 2 * math.pi * (12.5 / N + o / 2)
                u, v = 19 * math.cos(t_), 6.5 * math.sin(t_)
                x0, y0 = 40 + 0.707 * u + 0.707 * v, 42 - 0.707 * u + 0.707 * v
                age = f - 12
                for s_, (vx, vy) in enumerate(((-0.9, 1.2), (0.8, 1.5), (0.1, 2.0), (-0.2, 0.6))):
                    if age <= 5 - (o + s_) % 2:
                        air(base, a, int(round(x0 + vx * age)), int(round(y0 + vy * age + 0.25 * age * age)), WHITE if age <= 1 else PALE if age <= 3 else BLUE)
            continue
        th = 2 * math.pi * (f / N + o / 2)
        tail = []
        for back in range(4):
            t_ = th - back * 0.24
            u, v = 19 * math.cos(t_), 6.5 * math.sin(t_)             # across her, and along her
            tail.append((int(round(40 + 0.707 * u + 0.707 * v)), int(round(42 - 0.707 * u + 0.707 * v)), math.sin(t_) > 0))
        for back in (3, 2, 1):
            x, y, front = tail[back]
            tone = PALE if back == 1 else BLUE if back == 2 else DEEP
            if front:
                L.put(a, x, y, tone, L.CLOTH | {WHITE} | set(UP)) if base[y, x, 3] else air(base, a, x, y, tone)
            else:
                air(base, a, x, y, tone)
        x, y, front = tail[0]
        if front and base[y, x, 3] and L.col(base, x, y) in L.CLOTH | {WHITE}:
            glint(base, a, x, y, 1, on_her=True)                      # crossing in front of the robe
        elif not base[y, x, 3]:
            glint(base, a, x, y, 2)                                   # out in the air; behind her it is simply hidden
    # ---- the shooting star, through the open air in front of her
    if shoot and 8 <= f <= 13:
        way = L.line((62, 3), (44, 27))
        i = int((f - 8) / 5 * (len(way) - 1))
        for back, tone in enumerate((WHITE, WHITE, WHITE, PALE, PALE, PALE, BLUE, BLUE, BLUE, DEEP, DEEP)):
            if 0 <= i - back < len(way):
                air(base, a, *way[i - back], tone)
        if i < len(way) - 2:
            glint(base, a, *way[i], 2)
        else:                                                         # it bursts where it ends
            glint(base, a, *way[-3], 3)
    return a


def main():
    D.mkdir(parents=True, exist_ok=True)
    base = np.array(Image.open(L.SRC / "E_0.png").convert("RGBA"))
    S = L.stars(base)
    path = []
    for p, q in zip(S, S[1:]):
        path += L.line(p, q)[:-1]
    path.append(S[-1])
    rng = np.random.default_rng(11)
    edge = [(x, y) for y in range(55, 62) for x in range(42, 58) if base[y, x, 3] and not base[y, x - 1, 3]] + [(x, 60) for x in range(48, 57) if base[59, x, 3]]
    hem = []
    for j in range(N):                                                  # one is born every frame and lives nine
        x, y = edge[int(rng.integers(len(edge)))]
        hem.append((x - 1, y, -rng.uniform(0.8, 1.6), -rng.uniform(0.4, 1.2), j))
    frames = [frame(base, L.frame(base, f, S, path, hem), f, S) for f in range(N)]
    import holes
    for a in frames:                                                    # a spark that shuts one empty pixel in against her edge fills it
        for patch in holes.enclosed(a):
            if len(patch) == 1:
                (x, y), = patch
                a[y, x] = (*BLUE, 255)
    for old in D.glob("[fE]_*.png"):
        old.unlink()
    for f, a in enumerate(frames):
        Image.fromarray(a).save(D / f"f_{f:02d}.png")
        Image.fromarray(a).save(D / f"E_{f}.png")
    for v in "SNW":
        Image.open(L.SRC / f"{v}_0.png").save(D / f"{v}_0.png")         # only so the face check has four directions
    solid = base[..., 3] > 0
    notcloth = solid & ~np.array([[bool(base[y, x, 3]) and (L.col(base, x, y) in L.CLOTH | {WHITE}) and y >= 36 for x in range(64)] for y in range(64)])
    upper = notcloth.copy()
    upper[55:] = False
    first = [L.frame(base, f, S, path, hem) for f in range(N)]
    print("pixels of face, hair, crescent, trim, clasp, staff and outline above the hem that differ from the first loop's frame:", [int(((a != b).any(-1) & upper).sum()) for a, b in zip(frames, first)])
    print("pixels that differ from the frame before:", [int((frames[f] != frames[f - 1]).any(-1).sum()) for f in range(N)])
    r = np.random.default_rng(5)
    pairs = [tuple(int(v) for v in r.choice(N, 2, replace=False)) for _ in range(8)]
    print("eight pairs of frames picked at random, pixels that differ:", [(p, int((frames[p[0]] != frames[p[1]]).any(-1).sum())) for p in pairs])
    print("the first loop, same pairs:", [int((first[p[0]] != first[p[1]]).any(-1).sum()) for p in pairs])
    print("lit pixels in the air in each frame:", [int(((a[..., 3] > 0) & ~solid).sum()) for a in frames])
    print("touches the square's edge:", any(a[0, :, 3].any() or a[:, 0, 3].any() or a[:, 63, 3].any() for a in frames))
    GREY, DARK = (128, 128, 128, 255), (34, 40, 34, 255)
    film = []
    for a in frames:
        im = Image.new("RGBA", (12 + 4 * 76 + 4 * 204, 26 + 192 + 12), (60, 60, 66, 255))
        ImageDraw.Draw(im).text((12, 6), "game size: still, moving on grey; still, moving on dark ground   |   then three times the size", fill=(235, 235, 235, 255))
        for i, (pic, bg) in enumerate([(base, GREY), (a, GREY), (base, DARK), (a, DARK)]):
            t = Image.new("RGBA", (64, 64), bg)
            t.alpha_composite(Image.fromarray(pic))
            im.alpha_composite(t, (12 + i * 76, 26))
            im.alpha_composite(t.resize((192, 192), Image.NEAREST), (12 + 4 * 76 + i * 204, 26))
        film.append(im)
    film[0].save(D / "film.png", save_all=True, append_images=film[1:], duration=MS, loop=0)
    sh = Image.new("RGBA", (12 + 8 * 198, 12 + 3 * 198 + 76), DARK)
    for f, a in enumerate(frames):
        t = Image.new("RGBA", (64, 64), DARK if (f + f // 8) % 2 else GREY)
        t.alpha_composite(Image.fromarray(a))
        sh.alpha_composite(t.resize((192, 192), Image.NEAREST), (12 + (f % 8) * 198, 12 + (f // 8) * 198))
        sh.alpha_composite(t, (12 + f * 66, 12 + 3 * 198 + 4))        # and every frame at game size
    sh.save(D / "sheet.png")
    print(D)


if __name__ == "__main__":
    main()
