#!/usr/bin/env python3
"""The second pair of shop wings, one east sample (roadmap SH5; night of 2026-12-26). Drawn from nothing: every pixel
is ours. Jay's standard for wings: "i dont think i would pay for this" (the raven, ember and glass pairs, 7/10); the
Aurora pair he approved ("NICE", "this color is what i was going for").

  python art/shop/wings3.py      art/shop/out/wings_night/{f_NN.png, film.png, sheet.png}

Night-sky wings: not blades of light like the Aurora pair but feathered wings in three layers (long primaries, a
shorter row over them, small coverts along the arm), the colour of the sky at night. A band of nebula light (teal,
violet, rose) drifts through the feathers from root to tip, stars inside them light in turn, and a glint runs along
the leading edge. They open and close slowly on the same root pixel of the wearer's back as the Aurora pair, behind
him, and nothing falls from them.
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
import fx as F  # noqa: E402
import fx2 as X  # noqa: E402
import motion as M  # noqa: E402
import wings2 as A  # noqa: E402  (the stage and the root pixels only)

N = 12
NIGHT = (22, 26, 84)
NEB = [(40, 200, 214), (96, 120, 255), (168, 92, 255), (255, 110, 206), (96, 120, 255), (40, 200, 214)]
RIM = (12, 10, 40, 255)
STARS = [None, None, (150, 176, 255, 255), (206, 222, 255, 255), (255, 255, 255, 255)]


def neb(u):
    u = (u % 1.0) * (len(NEB) - 1)
    i = int(u)
    t = u - i
    return tuple(NEB[i][k] + (NEB[i + 1][k] - NEB[i][k]) * t for k in range(3))


def mix(a, b, k):
    return tuple(int(max(0, min(255, a[i] + (b[i] - a[i]) * k))) for i in range(3)) + (255,)


def feather(lay, b0, a, L, w, col, flip, vein):
    dx, dy = -math.cos(a) * flip, -math.sin(a)
    px, py = -dy, dx
    P = lambda s, o: (b0[0] + dx * L * s + px * w * o, b0[1] + dy * L * s + py * w * o)   # noqa: E731
    lay.poly([P(0, 0), P(0.35, 1), P(0.8, 0.85), P(1.0, 0.0), P(0.8, -0.85), P(0.35, -1)], col)          # a rounded vane
    lay.poly([P(0, 0), P(0.35, -flip), P(0.8, -0.85 * flip), P(1.0, 0.0)], A.shade(col, 0.66))          # its shaded half
    lay.line([P(0.08, 0), P(0.86, 0)], vein, 1)                                                          # the shaft
    return P


def wing(lay, root, f, far=False, flip=1, base=24.0, hang=80.0):
    beat = math.sin(2 * math.pi * f / N)
    arm_a = math.radians(base + 7 * beat)
    reach = 11 if not far else 9
    ax, ay = -math.cos(arm_a) * flip, -math.sin(arm_a)
    rnd = random.Random(3 if far else 8)
    dim = 0.6 if far else 1.0
    spots = []
    rows = ((9, 15, 24, 3.6, 0.0), (7, 9, 13, 3.2, 0.5), (6, 4, 6, 2.6, 0.9))      # feathers, shortest, extra length, width, how light
    for r, (n, l0, l1, w, light) in enumerate(rows):
        for i in range(n):
            t = i / (n - 1)
            b0 = (root[0] + ax * reach * t, root[1] + ay * reach * t)
            a = arm_a - math.radians((hang - (hang - 12) * t) * (0.88 + 0.12 * beat))
            L = (l0 + l1 * t ** 0.8) * (0.85 if far else 1.0)
            glow = 0.5 + 0.5 * math.sin(2 * math.pi * (t * 0.8 + r * 0.12 - f / N))       # the nebula band passing this feather
            col = mix(NIGHT, neb(t * 0.7 + r * 0.15 - f / N), (0.22 + 0.5 * glow + 0.12 * light))
            col = A.shade(col, dim * (1.0 + 0.25 * light))
            P = feather(lay, b0, a, L, w * (0.85 if far else 1.0), col, flip, A.shade(col, 1.55))
            if not far and r < 2:
                for _ in range(2 if r == 0 else 1):
                    spots.append((P(rnd.uniform(0.3, 0.85), rnd.uniform(-0.45, 0.45)), rnd.randrange(6)))
    for (x, y), ph in spots:                                      # stars inside the feathers light in turn
        s = (0, 1, 2, 3, 2, 1)[(f + ph) % 6]
        if s == 1:
            lay.px(x, y, STARS[3])
        elif s:
            X.star(lay, x, y, s, STARS)
    arm = [root, (root[0] + ax * reach, root[1] + ay * reach)]
    lay.line(arm, (196, 206, 255, 255) if not far else (96, 108, 190, 255), 2)                 # the leading edge
    if not far:
        g = (f / N) % 1.0                                         # a glint runs along it once a beat
        gx, gy = root[0] + ax * reach * g, root[1] + ay * reach * g
        lay.px(gx, gy, (255, 255, 255, 255)); lay.px(gx + ax, gy + ay, (255, 255, 255, 255))


def night():
    d = M.OUT / "wings_night"
    d.mkdir(parents=True, exist_ok=True)
    for old in d.glob("f_*.png"):
        old.unlink()
    r = A.ROOTS["E"]
    man = np.zeros((A.H_, A.W_, 4), np.uint8)
    man[A.OY:A.OY + 64, A.OX:A.OX + 64] = np.array(Image.open(X.VAN / "E_0.png").convert("RGBA"))
    frames = []
    for f in range(N):
        a, b = F.Layer(A.W_, A.H_), F.Layer(A.W_, A.H_)
        (xy, flip, base) = r["far"]
        wing(a, (A.OX + xy[0], A.OY + xy[1]), f, far=True, flip=flip, base=base)
        (xy, flip, base) = r["near"]
        wing(b, (A.OX + xy[0], A.OY + xy[1]), f, flip=flip, base=base)
        wings = F.over(a.rim(RIM).a, b.rim(RIM).a)
        Image.fromarray(wings[:, :118]).save(d / f"f_{f:02d}.png")
        frames.append(np.ascontiguousarray(F.over(wings, man)[:, :118]))
    M.film(frames, d / "film.png", 110, z=3, title="Night-sky wings, facing east (staged on grey)")
    M.strip(frames, d / "sheet.png", z=1, title="Night-sky wings, facing east")
    Image.fromarray(frames[3]).save(d / "E_still.png")
    return d


# ---------------------------------------------------------------------------------------------------------------
# Midnight wings (2026-12-27). Jay on the night-sky pair: "to close to the aurora wings. it needs to more of a midnight
# feel with smaller stars. i also agree that there are to many". So: another outline altogether (not a fan swept back
# from the shoulder, but a tall arch above the shoulder with long feathers hanging down behind him to his heels, a
# wing at rest), midnight blue going to black at the tips, no band of colour, one thin moonlit edge along the arch,
# and five stars of one pixel each. One east picture.
MID = [(5, 6, 16), (9, 11, 34), (14, 18, 58), (22, 28, 88), (36, 46, 124)]     # black to midnight blue
MOONLIT = [(70, 86, 168, 255), (132, 152, 226, 255), (214, 226, 255, 255)]
MRIM = (4, 4, 12, 255)


def mid_wing(lay, root, far=False):
    k = 0.82 if far else 1.0
    wrist = (root[0] - 10 * k, root[1] - 12 * k)                    # the arch stands above his shoulder (up is up and left here)
    tip = (root[0] - 19 * k, root[1] - 6 * k)                       # and turns down behind him
    def arm(t):                                                    # root -> wrist -> tip, t from 0 to 1
        if t < 0.6:
            u = t / 0.6
            return (root[0] + (wrist[0] - root[0]) * u + 1.5 * math.sin(u * math.pi), root[1] + (wrist[1] - root[1]) * u)
        u = (t - 0.6) / 0.4
        return (wrist[0] + (tip[0] - wrist[0]) * u, wrist[1] + (tip[1] - wrist[1]) * u - 1.5 * math.sin(u * math.pi))
    rows = ((12, 14, 12, 3.0, 0), (9, 8, 6, 2.8, 1), (7, 4, 3, 2.4, 2))  # feathers, shortest, extra length, width, row
    for n, l0, l1, w, r in rows:
        for i in range(n):
            t = i / (n - 1)
            b0 = arm(t)
            a = math.radians(-128 + 76 * t)                        # along his back near the root (height runs down and right on the screen), swinging out behind him toward the tip
            L = (l0 + l1 * math.sin(min(1.0, t * 1.15) * math.pi / 2)) * k
            L = min(L, (A.OY + 61 - r * 4 - b0[1]) / max(0.3, -math.sin(a)))   # the long feathers stop at his heels, each row shorter
            tone = MID[min(4, r + 1 + (1 if (i + r) % 3 == 0 else 0))] if not far else MID[min(4, r + (1 if i % 3 == 0 else 0))]
            col = tone + (255,)
            feather(lay, b0, a, L, w * k, col, 1, (30, 38, 104, 255) if far else (52, 66, 156, 255))   # the shaft catches a little light, so each feather reads
            if r == 0:                                             # the long feathers go to black at their ends
                dx, dy = -math.cos(a), -math.sin(a)
                for q in range(int(L * 0.78), int(L) + 1):
                    for o in (-1, 1):
                        x, y = b0[0] + dx * q + o * dy * 0.9, b0[1] + dy * q - o * dx * 0.9
                        if 0 <= int(round(y)) < A.H_ and 0 <= int(round(x)) < A.W_ and lay.a[int(round(y)), int(round(x)), 3]:
                            lay.px(x, y, MID[0 if q > L * 0.86 else 1] + (255,))
    pts = [arm(i / 14) for i in range(15)]
    lay.line(pts, MOONLIT[0] if not far else (40, 50, 110, 255), 2)   # the arm
    if not far:
        lay.line([arm(i / 14) for i in range(5, 13)], MOONLIT[1], 1)   # moonlight on the top of the arch
        x, y = arm(0.6)
        lay.px(x, y, MOONLIT[2]); lay.px(x - 1, y, MOONLIT[2])


def midnight():
    d = M.OUT / "wings_midnight"
    d.mkdir(parents=True, exist_ok=True)
    r = A.ROOTS["E"]
    man = np.zeros((A.H_, A.W_, 4), np.uint8)
    man[A.OY:A.OY + 64, A.OX:A.OX + 64] = np.array(Image.open(X.VAN / "E_0.png").convert("RGBA"))
    a, b = F.Layer(A.W_, A.H_), F.Layer(A.W_, A.H_)
    fx_, fy_ = r["far"][0]
    mid_wing(a, (A.OX + fx_ - 2, A.OY + fy_ - 1), far=True)
    nx, ny = r["near"][0]
    mid_wing(b, (A.OX + nx, A.OY + ny))
    for dx, dy, c in ((-8, 0, 2), (-14, -2, 1), (-11, 8, 1), (-18, 4, 0), (-5, 12, 1)):   # five stars, one pixel each, one of them bright
        x, y = A.OX + nx + dx, A.OY + ny + dy
        if b.a[y, x, 3]:
            b.px(x, y, MOONLIT[c])
    wings = F.over(a.rim(MRIM).a, b.rim(MRIM).a)
    st = F.over(wings, man)
    Image.fromarray(wings[:, :118]).save(d / "f_00.png")
    Image.fromarray(np.ascontiguousarray(st[:, :118])).save(d / "E_still.png")
    # the page picture: game size first, then large; the night-sky pair he sent back and the Aurora pair beside it
    z, tiles = 4, []
    for label, path in (("new: midnight wings", d / "E_still.png"), ("sent back: night-sky wings", M.OUT / "wings_night" / "E_still.png")):
        tiles.append((label, Image.open(path).convert("RGBA")))
    au = np.zeros((A.H_, A.W_, 4), np.uint8)
    tiles.append(("for the outline: Aurora wings", Image.fromarray(np.ascontiguousarray(A.view("E", 3)[1][:, :118]))))
    from PIL import ImageDraw
    c = (10, 20, 118, 108)
    w, h = c[2] - c[0], c[3] - c[1]
    sh = Image.new("RGBA", (len(tiles) * (w + w * z + 24) + 12, 28 + h * z + 12), M.GREY)
    dr = ImageDraw.Draw(sh)
    x = 12
    for label, im in tiles:
        im = im.crop(c)
        dr.text((x, 8), label + "  - game size, then large", fill=(20, 20, 20, 255))
        sh.alpha_composite(im, (x, 28))
        sh.alpha_composite(im.resize((w * z, h * z), Image.NEAREST), (x + w + 8, 28))
        x += w + w * z + 24
    sh.save(d / "sheet.png")
    return d


# ---------------------------------------------------------------------------------------------------------------
# Midnight wings, second drawing (2026-12-27). Jay on the first: "the color is right but the shape of the wings are
# off ... i would say make them more like the original shape, but i do like the dramatic flare you tried to give them.
# so if you could please mix it." So: the night-sky pair's shape (two wings, the far one raised behind, the near one
# spread, feather tips fanning out from an arm on his back), with the first midnight drawing's drama: a tall arched
# wrist, longer primaries, and outer feathers that curve and droop at their ends. Colours and the few one-pixel stars
# are the first midnight drawing's. One east picture.
def bent_feather(lay, b0, a, L, w, col, vein, droop, dark=None):
    """A feather whose shaft curves: it leaves the arm at angle a and has turned down by `droop` degrees at its tip."""
    n = 8
    pts, x, y = [], b0[0], b0[1]
    for i in range(n + 1):
        s = i / n
        ang = a - math.radians(droop) * s * s
        pts.append((x, y, ang, s))
        x += -math.cos(ang) * L / n
        y += -math.sin(ang) * L / n
    prof = lambda s: w * (min(1.0, s / 0.3) if s < 0.3 else (1.0 - 0.15 * (s - 0.3) / 0.5 if s < 0.8 else 0.85 * (1.0 - s) / 0.2))  # noqa: E731
    cl = lambda q: (max(1, min(A.W_ - 2, q[0])), max(1, min(A.H_ - 2, q[1])))                                                    # noqa: E731
    up = [cl((x + math.sin(g) * prof(s), y - math.cos(g) * prof(s))) for x, y, g, s in pts]
    dn = [cl((x - math.sin(g) * prof(s), y + math.cos(g) * prof(s))) for x, y, g, s in pts]
    mid = [cl((x, y)) for x, y, g, s in pts]
    lay.poly(up + dn[::-1], col)
    lay.poly(mid + dn[::-1], A.shade(col, 0.62))                    # the under half of each feather is in shadow
    if dark:                                                        # the long feathers go to black at their ends
        k = int(n * 0.72)
        lay.poly(up[k:] + dn[k:][::-1], dark)
    lay.line(mid[1:-1], vein, 1)


def mid_wing2(lay, root, far=False, base=24.0, size=1.0):
    k = (0.84 if far else 1.0) * size
    b = math.radians(base)
    wrist = (root[0] - math.cos(b + 0.6) * 12 * k, root[1] - math.sin(b + 0.6) * 12 * k)    # the arm climbs steeply to a wrist,
    tip = (wrist[0] - math.cos(b - 0.12) * 11 * k, wrist[1] - math.sin(b - 0.12) * 11 * k)    # then levels out: an arched shoulder
    def arm(t):
        if t < 0.55:
            u = t / 0.55
            return (root[0] + (wrist[0] - root[0]) * u, root[1] + (wrist[1] - root[1]) * u)
        u = (t - 0.55) / 0.45
        return (wrist[0] + (tip[0] - wrist[0]) * u, wrist[1] + (tip[1] - wrist[1]) * u)
    hang = 84.0
    rows = ((11, 15, 25, 3.4, 0), (9, 9, 12, 3.0, 1), (7, 4, 5, 2.4, 2))     # feathers, shortest, extra length, width, row
    for n, l0, l1, w, r in rows:
        w *= size
        for i in range(n):
            t = i / (n - 1)
            b0 = arm(t)
            a = b - math.radians(hang - (hang - 14) * t)            # by the body they hang down his back; at the end they stand out behind him
            L = (l0 + l1 * t ** 0.8) * k
            droop = (12 + 46 * t) if r == 0 else (8 + 24 * t if r == 1 else 6 * t)   # the outer feathers curve over and droop
            tone = MID[min(4, r + 1 + (1 if (i + r) % 3 == 0 else 0))] if not far else MID[min(4, r + (1 if i % 3 == 0 else 0))]
            bent_feather(lay, b0, a, L, w * k, tone + (255,), (20, 26, 76, 255) if far else (34, 44, 116, 255), droop,
                         dark=(MID[0] + (255,)) if r == 0 else None)
    pts = [arm(i / 14) for i in range(15)]
    lay.line(pts, MOONLIT[0] if not far else (40, 50, 110, 255), 2)                         # the arm
    if not far:
        for i in range(10, 34):                                                             # moonlight on the top of the arch
            x, y = arm(i / 36)
            lay.px(x, y - 1, MOONLIT[1])
        x, y = arm(0.55)
        lay.px(x, y, MOONLIT[2]); lay.px(x - 1, y, MOONLIT[2])
    # where the wing joins his back: a small dark shoulder with three short covert feathers over the root
    for j, (ox, oy) in enumerate(((-1, 1), (-2, 3), (0, 3))):
        lay.poly([(root[0] + ox + 1, root[1] + oy - 2), (root[0] + ox - 3, root[1] + oy), (root[0] + ox - 1, root[1] + oy + 3), (root[0] + ox + 2, root[1] + oy + 1)],
                 MID[3 if j == 0 else 2] + (255,) if not far else MID[1] + (255,))


def midnight2():
    from PIL import ImageDraw
    d = M.OUT / "wings_midnight2"
    d.mkdir(parents=True, exist_ok=True)
    r = A.ROOTS["E"]
    man = np.zeros((A.H_, A.W_, 4), np.uint8)
    man[A.OY:A.OY + 64, A.OX:A.OX + 64] = np.array(Image.open(X.VAN / "E_0.png").convert("RGBA"))
    a, b = F.Layer(A.W_, A.H_), F.Layer(A.W_, A.H_)
    (xy, flip, base) = r["far"]
    mid_wing2(a, (A.OX + xy[0], A.OY + xy[1]), far=True, base=base + 4)
    (nx, ny), flip, base = r["near"]
    mid_wing2(b, (A.OX + nx, A.OY + ny), base=base)
    for dx, dy, c in ((-10, 2, 2), (-19, -1, 1), (-15, 9, 1), (-27, 4, 0), (-7, 13, 1)):   # five stars, one pixel each, one of them bright
        x, y = A.OX + nx + dx, A.OY + ny + dy
        if b.a[y, x, 3]:
            b.px(x, y, MOONLIT[c])
    wings = F.over(a.rim(MRIM).a, b.rim(MRIM).a)
    import holes
    for patch in holes.enclosed(wings):                             # no empty pixel shut inside the feathers
        for (x, y) in patch:
            wings[y, x] = MID[1] + (255,)
    st = F.over(wings, man)
    Image.fromarray(wings[:, :118]).save(d / "f_00.png")
    Image.fromarray(np.ascontiguousarray(st[:, :118])).save(d / "E_still.png")
    z, tiles = 4, [("new: midnight wings, mixed shape", Image.open(d / "E_still.png").convert("RGBA")),
                   ("last: midnight wings (shape sent back)", Image.open(M.OUT / "wings_midnight" / "E_still.png").convert("RGBA")),
                   ("the original shape: night-sky wings", Image.open(M.OUT / "wings_night" / "E_still.png").convert("RGBA")),
                   ("for the outline: Aurora wings", Image.fromarray(np.ascontiguousarray(A.view("E", 3)[1][:, :118])))]
    c = (0, 14, 118, 108)
    w, h = c[2] - c[0], c[3] - c[1]
    sh = Image.new("RGBA", (2 * (w + w * z + 24) + 12, 2 * (28 + h * z + 12)), M.GREY)
    dr = ImageDraw.Draw(sh)
    for i, (label, im) in enumerate(tiles):
        x, y = 12 + (i % 2) * (w + w * z + 24), (i // 2) * (28 + h * z + 12)
        im = im.crop(c)
        dr.text((x, y + 8), label + "  - game size, then large", fill=(20, 20, 20, 255))
        sh.alpha_composite(im, (x, y + 28))
        sh.alpha_composite(im.resize((w * z, h * z), Image.NEAREST), (x + w + 8, y + 28))
    sh.save(d / "sheet.png")
    return d


STARS = ((-9, 2, 0), (-17, -1, 3), (-13, 8, 6), (-24, 4, 9), (-6, 12, 4), (-20, 10, 7), (-12, -3, 10), (-28, 9, 1))   # x, y from the root; where in the loop it is brightest


ONE_SIZE = (47, 43)      # THE ONE SIZE (Jay, 2026-12-27: "just make sure all wing sizes are uniform except for a few exceptions well make"):
                         # the Aurora pair standing, facing east, is 47 wide and 43 high (48 x 43 west, 89 x 35 south,
                         # 87 x 33 north). Every later pair, and Midnight's south, north and west, are measured against
                         # Aurora's same view and built to within a pixel or two of it; an exception is his to make.


def midnight3(size=0.9, name="wings_midnight3", last_dir="wings_midnight2", words="a tenth smaller", aurora=False):
    """Jay, 2026-12-27: "getting much better. take there size down just a little and can i see the gif with the stars
    sparkling on them. or what it would look like in game?" The same wings a tenth smaller, and a loop of twelve
    pictures on a player in which eight stars swell and fade one after another. The feathers do not move."""
    from PIL import ImageDraw
    import holes
    d = M.OUT / name
    d.mkdir(parents=True, exist_ok=True)
    r = A.ROOTS["E"]
    man = np.zeros((A.H_, A.W_, 4), np.uint8)
    man[A.OY:A.OY + 64, A.OX:A.OX + 64] = np.array(Image.open(X.VAN / "E_0.png").convert("RGBA"))
    a, b = F.Layer(A.W_, A.H_), F.Layer(A.W_, A.H_)
    (xy, flip, base) = r["far"]
    mid_wing2(a, (A.OX + xy[0], A.OY + xy[1]), far=True, base=base + 4, size=size)
    (nx, ny), flip, base = r["near"]
    mid_wing2(b, (A.OX + nx, A.OY + ny), base=base, size=size)
    wings = F.over(a.rim(MRIM).a, b.rim(MRIM).a)
    for patch in holes.enclosed(wings):                             # no empty pixel shut inside the feathers
        for (x, y) in patch:
            wings[y, x] = MID[1] + (255,)
    # ten stars over both wings (Jay: "can i see the gif with the stars sparkling"; the lead: they could not be seen at
    # game size). The six that showed stay; four more stand where they are furthest from the others, on the far wing
    # first. At its brightest a star is a white pixel with four pale blue arms; two or three are alight at any moment,
    # and at rest each is still a small blue point, so the wings are never all dark.
    rimc = tuple(MRIM[:3])
    on = lambda x, y: 0 <= x < 118 and 0 <= y < A.H_ and wings[y, x, 3] and tuple(wings[y, x][:3]) != rimc and not man[y, x, 3]      # noqa: E731
    whole = lambda x, y: on(x, y) and all(on(x + ox, y + oy) for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)))                           # noqa: E731
    sc = size / 0.9                                                 # the stars keep their places on the feathers as the pair shrinks
    spots = [(A.OX + nx + int(round(dx * sc)), A.OY + ny + int(round(dy * sc))) for dx, dy, _ in STARS]
    stars = [q for q in spots if on(*q)]
    kept = len(stars)
    cand = [(x, y) for y in range(A.H_) for x in range(118) if whole(x, y)]
    far_only = [q for q in cand if a.a[q[1], q[0], 3] and not b.a[q[1], q[0], 3]]
    while len(stars) < 10:
        pool = far_only if len(stars) < kept + 2 and far_only else cand
        stars.append(max(pool, key=lambda q: min((q[0] - sx) ** 2 + (q[1] - sy) ** 2 for sx, sy in stars)))
    n, frames, alight = 12, [], []
    WHITE, ARM, REST = (255, 255, 255, 255), MOONLIT[1], MOONLIT[0]
    for f in range(n):
        w = wings.copy()
        count = 0
        for i, (x, y) in enumerate(stars):
            peak = round(i * n / len(stars))
            away = min((f - peak) % n, (peak - f) % n)              # frames from this star's brightest
            if away == 0:
                w[y, x] = WHITE
                for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if on(x + ox, y + oy):
                        w[y + oy, x + ox] = ARM
            elif away == 1:
                w[y, x] = MOONLIT[2]
                for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if on(x + ox, y + oy):
                        w[y + oy, x + ox] = REST
            else:
                w[y, x] = REST
            count += away <= 1
        alight.append(count)
        Image.fromarray(w[:, :118]).save(d / f"f_{f:02d}.png")
        frames.append(np.ascontiguousarray(F.over(w, man)[14:, :118]))
    lit = len(stars)
    print("stars alight in each of the twelve pictures:", alight, "; on the far wing:", sum(1 for q in stars if a.a[q[1], q[0], 3] and not b.a[q[1], q[0], 3]))
    Image.fromarray(frames[0]).save(d / "E_still.png")
    M.film(frames, d / "film.png", 140, z=4, title=f"Midnight wings, {words}, stars twinkling")
    ys, xs = np.nonzero(wings[..., 3])
    print("wings", xs.max() - xs.min() + 1, "x", ys.max() - ys.min() + 1, "px", int((wings[..., 3] > 0).sum()), "; stars on the feathers", lit, "; holes", len(holes.enclosed(wings)))
    z, c = 4, (0, 14, 118, 108)
    last = Image.open(M.OUT / last_dir / "E_still.png").convert("RGBA").crop(c)
    new = Image.fromarray(frames[0])
    wd, h = c[2] - c[0], c[3] - c[1]
    cells = [("last time", last), ("new: " + words, new)]
    if aurora:
        cells.append(("Aurora, the one size", Image.fromarray(np.ascontiguousarray(A.view("E", 0)[1][14:, :118]))))
    sh = Image.new("RGBA", (len(cells) * (wd + wd * z + 24) + 12, 28 + h * z + 12), M.GREY)
    dr = ImageDraw.Draw(sh)
    for i, (label, im) in enumerate(cells):
        x = 12 + i * (wd + wd * z + 24)
        dr.text((x, 8), label + "  - game size, then large", fill=(20, 20, 20, 255))
        sh.alpha_composite(im, (x, 28))
        sh.alpha_composite(im.resize((wd * z, h * z), Image.NEAREST), (x + wd + 8, 28))
    sh.save(d / "sheet.png")
    return d


if __name__ == "__main__":
    arg = sys.argv[1:]
    print(midnight3(0.8, "wings_midnight4", "wings_midnight3", "at Aurora's size", aurora=True) if "midnight4" in arg else midnight3() if "midnight3" in arg else midnight2() if "midnight2" in arg else midnight() if "midnight" in arg else night())
