#!/usr/bin/env python3
"""The Starweaver with the approved noble face (art/FACE_RULES.md; Jay, 2026-12-27: "once we have the face 100% add the
starweaver and other outfits back in. make sure they are detailed").

Two drawings only, as the face rules say: east is her approved east figure (art/shop/out/starweaver_approved/E_0.png)
with the noble head stamped from art/heads/face.py in her lilac hair and her own brown skin one step lighter, and
dressed up on top of the approved shape; south is that picture flipped corner to corner by the computer. Her
outline, her colours and her crescent are the approved ones.

  python art/shop/starweaver_noble.py   -> art/shop/out/starweaver_noble/{E_0,S_0}.png, sheet.png
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
A = HERE / "out" / "starweaver_approved"
D = HERE / "out" / "starweaver_noble"
sys.path.insert(0, str(ROOT / "art" / "heads"))
sys.path.insert(0, str(ROOT / "art" / "workbench"))
from face import HEADS, EYE, OUTLINE          # noqa: E402

HEAD_AT = (26, 29)                             # where the 16 by 16 head square sits on her east picture
SKIN = [(0x72, 0x43, 0x33), (0x91, 0x5a, 0x43), (0xaf, 0x71, 0x54), (0xc7, 0x89, 0x69)]     # her approved browns, one step lighter
HAIR = [(0x62, 0x54, 0x86), (0x7c, 0x6e, 0x9f), (0x97, 0x89, 0xb8), (0xc6, 0xb9, 0xe3), (0xe5, 0xdc, 0xf6)]   # her approved lilacs
SILVER = (0xc9, 0xd0, 0xe3)


def rgba(c):
    return (*c, 255)


def head(a, approved):
    pal = {"#": OUTLINE, "e": EYE}
    pal.update(zip("abcd", SKIN))
    pal.update(zip("12345", HAIR))
    ox, oy = HEAD_AT
    for y, row in enumerate(HEADS["noble"]["E"]):
        for x, ch in enumerate(row):
            if ch != ".":
                a[oy + y, ox + x] = rgba(pal[ch])
    for y in range(30, 33):                    # the silver mount of her crescent sits on the hair as it did
        for x in range(28, 36):
            if tuple(approved[y, x][:3]) == SILVER and tuple(a[y, x][:3]) != OUTLINE:
                a[y, x] = approved[y, x]
    return a


NAVY = {(0x0a, 0x0c, 0x34), (0x14, 0x19, 0x50), (0x1d, 0x26, 0x6c), (0x0b, 0x0e, 0x35)}       # the star-cloth's own blues
SPECK = {(0xbc, 0xd0, 0xff), (0xff, 0xff, 0xff), (0x70, 0x8c, 0xe2), (0x2c, 0x3a, 0x96), (0x37, 0x47, 0xa2), (0x27, 0x33, 0x88), (0x4d, 0x60, 0xbb),
         (0x25, 0x31, 0x80), (0x14, 0x1b, 0x57), (0x78, 0x92, 0xec), (0xf6, 0xf8, 0xff)}             # her old stars' blues and whites
LILAC = {(0xc6, 0xb9, 0xe3), (0x97, 0x89, 0xb8), (0xe5, 0xdc, 0xf6), (0x62, 0x54, 0x86), (0x7c, 0x6e, 0x9f), (0xd5, 0xcb, 0xec), (0xf4, 0xee, 0xff),
         (0xb1, 0xa3, 0xd1), (0x56, 0x4d, 0x6f)}
DEEP, MID, LIGHT, DIM, STAR, WHITE = (0x0a, 0x0c, 0x34), (0x14, 0x19, 0x50), (0x2c, 0x3a, 0x96), (0x70, 0x8c, 0xe2), (0xbc, 0xd0, 0xff), (0xff, 0xff, 0xff)
SILV = [(0x50, 0x58, 0x74), (0x82, 0x8b, 0xa7), (0xc9, 0xd0, 0xe3), (0xf6, 0xf8, 0xff)]              # her sash's silvers, dark to light
GOLD = [(0xd6, 0xc4, 0x84), (0xff, 0xfc, 0xe2)]                                                       # her crescent's golds
MOVE = (-4, -7)                                # the whole figure goes up and left so her hem closes inside the square


def hair(a, approved):
    """Her long shaggy lilac hair comes back round the noble face (rule R10: hair may differ, the face may not): the
    approved picture's own hair wherever it does not lie on the face, locks over the cap, and one lock down past
    her cheek to the lock she already had on her chest."""
    ox, oy = HEAD_AT
    rows = HEADS["noble"]["E"]
    for y in range(30, 46):
        for x in range(24, 40):
            ch = rows[y - oy][x - ox] if 0 <= y - oy < 16 and 0 <= x - ox < 16 else "."
            if tuple(int(q) for q in approved[y, x][:3]) in LILAC and approved[y, x, 3] and (ch in ".12345" or (ch == "#" and x - ox < 9)):
                a[y, x] = approved[y, x]
    for x, y, t in ((29, 31, 1), (30, 32, 1), (31, 33, 2), (32, 31, 2), (33, 32, 1), (34, 33, 1), (28, 33, 0), (29, 34, 1),      # locks over the cap
                    (31, 35, 1), (32, 36, 0), (33, 35, 2), (28, 36, 1), (30, 37, 0), (33, 38, 1), (31, 39, 0)):
        a[y, x] = rgba(HAIR[t])
    for x, y, t in ((35, 42, 2), (36, 42, 3), (34, 42, 1)):         # past her cheek, down to her chest
        a[y, x] = rgba(HAIR[t])
    return a


def dress(a):
    """Detail that shows at game size, on top of the approved shape and in colours she already wears: three folds in
    the star-cloth, each with a light and a dark side; six stars in two sizes in place of the specks; a silver band
    two pixels wide with a lighter edge at collar, cuff and hem; a gold clasp three by three."""
    col = lambda x, y: tuple(int(q) for q in a[y, x][:3])           # noqa: E731
    solid = a[..., 3] > 0
    inside = lambda x, y: all(0 <= y + dy < 64 and 0 <= x + dx < 64 and solid[y + dy, x + dx] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))   # noqa: E731
    robe = []
    for y in range(42, 64):
        for x in range(30, 64):
            if not solid[y, x] or (43 <= x <= 49 and 46 <= y <= 53):
                continue                                            # her hand and the light in it stay
            c = col(x, y)
            if c in NAVY or c in SPECK or (c == OUTLINE and y >= 59 and (inside(x, y) or y == 63) and x > 47):
                robe.append((x, y))
    cs = [(26 * x - 16 * y) / 30.5 for x, y in robe]
    ts = [(16 * x + 26 * y) / 30.5 for x, y in robe]
    c0, c1, t0, t1 = min(cs), max(cs), min(ts), max(ts)
    for (x, y), c in zip(robe, cs):
        rel = (c - c0) / (c1 - c0)
        tone = MID
        for f in (0.22, 0.50, 0.78):                                # a fold: its lit side, then its shadow
            d = (rel - f) * (c1 - c0)
            if -0.6 <= d < 0.5:
                tone = LIGHT
            elif 0.5 <= d < 1.6:
                tone = DEEP
        a[y, x] = rgba(tone)
    where = lambda ft, fc: min(robe, key=lambda q: abs((16 * q[0] + 26 * q[1]) / 30.5 - (t0 + ft * (t1 - t0))) + abs((26 * q[0] - 16 * q[1]) / 30.5 - (c0 + fc * (c1 - c0))))   # noqa: E731
    rset = set(robe)
    for ft, fc, big in ((0.30, 0.36, True), (0.78, 0.64, True), (0.12, 0.64, False), (0.52, 0.10, False), (0.56, 0.90, False), (0.92, 0.30, False)):
        x, y = where(ft, fc)
        a[y, x] = rgba(WHITE)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + dx, y + dy) in rset:
                a[y + dy, x + dx] = rgba(STAR if big else DIM)
        if big:
            for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2)):
                if (x + dx, y + dy) in rset:
                    a[y + dy, x + dx] = rgba(DIM)
    for x, y in robe:                                               # where an old star stood on her edge the outline now closes
        if y < 63 and not inside(x, y):
            a[y, x] = rgba(OUTLINE)
    for x in (38, 39, 40, 41):                                      # collar: a silver band, lighter along its upper edge
        for y, c in ((42, SILV[3]), (43, SILV[2])):
            if solid[y, x] and col(x, y) != OUTLINE:
                a[y, x] = rgba(c)
    for j, row in enumerate(((1, 1, 0), (1, 0, 0), (0, 0, 0))):     # the clasp
        for i, g in enumerate(row):
            if solid[44 + j, 38 + i]:
                a[44 + j, 38 + i] = rgba(GOLD[g])
    for x, c in ((44, SILV[2]), (45, SILV[3])):                     # cuff
        for y in (52, 53):
            if solid[y, x]:
                a[y, x] = rgba(c)
    return a


def close(a):
    """Her figure ran off the bottom of the square. It is moved up and left, and the robe is carried on four rows to a
    hem: the silver band, its lighter edge, and the outline under it."""
    dx, dy = MOVE
    b = np.zeros_like(a)
    b[:64 + dy, :64 + dx] = a[-dy:, -dx:]
    y0 = 63 + dy
    xs = np.nonzero(b[y0, :, 3])[0]
    xa, xb = int(xs.min()), int(xs.max())
    for i in range(1, 6):
        sh = (i * 3 + 2) // 5
        y = y0 + i
        for x in range(xa + sh, xb + sh + 1):
            edge = x in (xa + sh, xb + sh) or i == 5
            src = b[y0, min(max(x - sh, xa + 1), xb - 1)]
            b[y, x] = rgba(OUTLINE) if edge else rgba(SILV[2]) if i == 3 else rgba(SILV[3]) if i == 4 else src
    for x in range(xa, xb + 1):                                     # the cut row itself was all outline: it becomes cloth
        if tuple(int(q) for q in b[y0, x][:3]) == OUTLINE and xa < x < xb:
            b[y0, x] = rgba(MID)
    return b


def crescent_up(s, approved_s):
    """Facing south the crescent stands upright on her crown, points up, as in the south Jay saw before (rule R11:
    what must differ is changed on the flipped picture, and said). Its pixels are that picture's own."""
    cres = {GOLD[0], GOLD[1]}
    ys, xs = np.nonzero(np.array([[bool(approved_s[y, x, 3]) and tuple(int(q) for q in approved_s[y, x][:3]) in cres and y < 34 for x in range(64)] for y in range(64)]))
    y0, y1, x0, x1 = ys.min() - 1, ys.max() + 1, xs.min() - 1, xs.max() + 1
    hy, hx = np.nonzero(s[..., 3])
    top = hy.min()
    cx = int(round(hx[hy <= top + 2].mean()))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            c = tuple(int(q) for q in approved_s[y, x][:3])
            if approved_s[y, x, 3] and (c in cres or (y, x) in zip(ys, xs)) or (approved_s[y, x, 3] and y <= ys.max() and c == (0x10, 0x0c, 0x18)):
                Y, X = top - 1 - (y1 - 1 - y), cx + (x - (x0 + x1) // 2)
                if 0 <= Y < 64 and 0 <= X < 64:
                    s[Y, X] = approved_s[y, x]
    return s


def east(crescent=True):
    approved = np.array(Image.open(A / "E_0.png").convert("RGBA"))
    a = dress(hair(head(approved.copy(), approved), approved))
    if not crescent:
        a[:30] = 0
    return close(a)


def main():
    D.mkdir(parents=True, exist_ok=True)
    e = east()
    s = np.ascontiguousarray(east(crescent=False).transpose(1, 0, 2))      # south is east flipped corner to corner
    s = crescent_up(s, np.array(Image.open(A / "S_0.png").convert("RGBA")))
    Image.fromarray(e).save(D / "E_0.png")
    Image.fromarray(s).save(D / "S_0.png")
    print("wrote", D)


if __name__ == "__main__":
    main()
