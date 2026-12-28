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
DEEP, MID, FOLD, LINE, DIM, STAR, WHITE = (0x0a, 0x0c, 0x34), (0x14, 0x19, 0x50), (0x1d, 0x26, 0x6c), (0x2c, 0x3a, 0x96), (0x70, 0x8c, 0xe2), (0xbc, 0xd0, 0xff), (0xff, 0xff, 0xff)
SILV = [(0x50, 0x58, 0x74), (0x82, 0x8b, 0xa7), (0xc9, 0xd0, 0xe3), (0xf6, 0xf8, 0xff)]              # her sash's silvers, dark to light
GOLD = [(0xd6, 0xc4, 0x84), (0xff, 0xfc, 0xe2)]                                                       # her crescent's golds


def dress(a):
    """More detail on top of the approved shape: every change lands on a pixel inside her outline, in colours she
    already wears. Along her body t runs from collar to hem and w across it."""
    col = lambda x, y: tuple(int(q) for q in a[y, x][:3])           # noqa: E731
    navy = lambda x, y: a[y, x, 3] and col(x, y) in NAVY            # noqa: E731
    t = lambda x, y: 16 * x + 26 * y                                # noqa: E731
    w = lambda x, y: 26 * x - 16 * y                                # noqa: E731
    body = [(x, y) for y in range(42, 64) for x in range(34, 64) if navy(x, y)]
    # folds in the star-cloth: long soft lines running down the robe, lighter on the lit side of each fold
    for x, y in body:
        k = (w(x, y) // 26) % 5
        if k == 0 and col(x, y) == DEEP:
            a[y, x] = rgba(MID)
        elif k == 1 and col(x, y) == MID and (x + y) % 3:
            a[y, x] = rgba(FOLD)
    # a richer constellation: thin lines join the stars she already has, and small dim stars stand between them
    stars = [(x, y) for y in range(44, 64) for x in range(34, 64) if a[y, x, 3] and col(x, y) == WHITE and not (44 <= x <= 48 and 47 <= y <= 51)]
    cent, seen = [], set()
    for q in stars:
        if q in seen:
            continue
        grp, todo = [], [q]
        while todo:
            c = todo.pop()
            if c in seen or c not in stars:
                continue
            seen.add(c)
            grp.append(c)
            todo += [(c[0] + dx, c[1] + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]
        cent.append((round(sum(g[0] for g in grp) / len(grp)), round(sum(g[1] for g in grp) / len(grp))))
    cent.sort(key=lambda c: t(*c))
    for (x0, y0), (x1, y1) in zip(cent, cent[1:]):
        n = max(abs(x1 - x0), abs(y1 - y0))
        for i in range(1, n):
            x, y = round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)
            if navy(x, y) and i % 2:
                a[y, x] = rgba(LINE)
    for x, y in ((41, 45), (44, 53), (50, 53), (53, 58), (47, 57), (56, 60), (42, 49)):
        if navy(x, y):
            a[y, x] = rgba(DIM)
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if navy(x + dx, y + dy):
                    a[y + dy, x + dx] = rgba(LINE)
    # an embroidered silver hem: a band along the foot of the robe, light and dark stitches by turns, a bright thread above
    solid = a[..., 3] > 0
    tmax = max(t(x, y) for y in range(64) for x in range(64) if solid[y, x])
    for y in range(54, 64):
        for x in range(40, 64):
            if not solid[y, x] or col(x, y) == OUTLINE or col(x, y) == WHITE or col(x, y) == STAR:
                continue
            d = tmax - t(x, y)
            if 40 <= d < 110:
                a[y, x] = rgba(SILV[2] if (w(x, y) // 26) % 2 else SILV[1])
            elif 110 <= d < 140:
                a[y, x] = rgba(SILV[0] if (w(x, y) // 26) % 3 else SILV[3])
    # a silver cuff where her sleeve ends at the hand, and a gold clasp at her collar
    for x, y, c in ((43, 47, SILV[2]), (43, 48, SILV[3]), (44, 51, SILV[1]), (43, 50, SILV[1]), (45, 51, SILV[2])):
        if solid[y, x] and col(x, y) != OUTLINE:
            a[y, x] = rgba(c)
    for x, y, c in ((40, 42, GOLD[1]), (41, 42, GOLD[0]), (40, 43, GOLD[0])):
        if solid[y, x] and col(x, y) != OUTLINE:
            a[y, x] = rgba(c)
    return a


def east():
    approved = np.array(Image.open(A / "E_0.png").convert("RGBA"))
    a = dress(head(approved.copy(), approved))
    assert ((a[..., 3] > 0) == (approved[..., 3] > 0))[36:].all(), "her outline below the head must not change"
    return a


def main():
    D.mkdir(parents=True, exist_ok=True)
    e = east()
    s = np.ascontiguousarray(e.transpose(1, 0, 2))                 # south is east flipped corner to corner
    Image.fromarray(e).save(D / "E_0.png")
    Image.fromarray(s).save(D / "S_0.png")
    print("wrote", D)


if __name__ == "__main__":
    main()
