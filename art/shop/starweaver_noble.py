#!/usr/bin/env python3
"""The Starweaver with the approved noble face (art/FACE_RULES.md; Jay, 2026-12-27: "once we have the face 100% add the
starweaver and other outfits back in. make sure they are detailed"). Approved art is kept: every step starts from
the east picture he approved (art/shop/out/starweaver_approved/E_0.png) and changes only what is named here.

  1 face    the noble face from art/heads/face.py inside her own hair (her brown skin one step lighter); the hair is
            the approved picture's, but for the few pixels of fringe that border the face
  2 clasp   a gold clasp at her throat, two by two, one pixel lit
  3 trim    a lighter silver edge, one pixel wide, along the trim she already wears
  4-6 stars three of her own stars grown to a bigger size with four arms
  7 bottom  the square used to cut her off: the robe's ragged star-lit edge is finished in three rows and outlined
  then she is moved up and left so she fits. South is that picture flipped corner to corner by the computer, with
  her crescent set upright on her crown (rule R11: what must differ is changed on the flipped picture, and said).

  python art/shop/starweaver_noble.py   -> art/shop/out/starweaver_noble/{E_0,S_0}.png, sheet.png, and the keep check
                                           of every step with the move taken out (.local/review/sh5/starweaver_steps)
"""
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
A = HERE / "out" / "starweaver_approved"
D = HERE / "out" / "starweaver_noble"
STEPS = ROOT / ".local" / "review" / "sh5" / "starweaver_steps"
sys.path.insert(0, str(ROOT / "art" / "heads"))
sys.path.insert(0, str(ROOT / "art" / "workbench"))
from face import HEADS, EYE, OUTLINE          # noqa: E402

HEAD_AT = (26, 29)                             # where the 16 by 16 head square sits on her east picture
SKIN = [(0x72, 0x43, 0x33), (0x91, 0x5a, 0x43), (0xaf, 0x71, 0x54), (0xc7, 0x89, 0x69)]     # her approved browns, one step lighter
HAIR = [(0x62, 0x54, 0x86), (0x7c, 0x6e, 0x9f), (0x97, 0x89, 0xb8), (0xc6, 0xb9, 0xe3), (0xe5, 0xdc, 0xf6)]   # her approved lilacs
NAVY = {(0x0a, 0x0c, 0x34), (0x14, 0x19, 0x50), (0x1d, 0x26, 0x6c), (0x0b, 0x0e, 0x35)}
BLUES = NAVY | {(0xbc, 0xd0, 0xff), (0x70, 0x8c, 0xe2), (0x2c, 0x3a, 0x96), (0x37, 0x47, 0xa2), (0x27, 0x33, 0x88), (0x4d, 0x60, 0xbb), (0x25, 0x31, 0x80),
                (0x14, 0x1b, 0x57), (0x78, 0x92, 0xec)}                                           # the star-cloth and its starlight
DIM, STAR, WHITE = (0x70, 0x8c, 0xe2), (0xbc, 0xd0, 0xff), (0xff, 0xff, 0xff)
SILVER, EDGE = (0xc9, 0xd0, 0xe3), (0xf6, 0xf8, 0xff)
GOLD = [(0xd6, 0xc4, 0x84), (0xff, 0xfc, 0xe2)]                                                   # her crescent's golds
GROW = ((38, 46), (47, 56), (52, 55))          # the three stars that grow
MOVE = (-4, -7)                                # she goes up and left so the whole of her fits
H = 72                                         # the steps are drawn on a taller sheet, so the finished bottom has room


def rgba(c):
    return (*c, 255)


def col(a, x, y):
    return tuple(int(q) for q in a[y, x][:3])


def face(a):
    pal = {"#": OUTLINE, "e": EYE}
    pal.update(zip("abcd", SKIN))
    pal.update(zip("12345", HAIR))
    ox, oy = HEAD_AT
    for y, row in enumerate(HEADS["noble"]["E"]):
        for x, ch in enumerate(row):
            if ch != "." and x >= 9 and y >= 4:                    # the face, its front outline and the fringe that borders it
                a[oy + y, ox + x] = rgba(pal[ch])
    return (35, 33, 41, 42)


def clasp(a):
    for x, y, g in ((39, 43, 1), (40, 43, 0), (39, 44, 0), (40, 44, 0)):
        a[y, x] = rgba(GOLD[g])
    return (39, 43, 40, 44)


def trim(a):
    for y in range(36, 48):
        xs = [x for x in range(40, 50) if a[y, x, 3] and col(a, x, y) == SILVER]
        if xs:
            a[y, xs[0]] = rgba(EDGE)
    return (40, 36, 49, 47)


def star(a, x, y):
    assert col(a, x, y) == WHITE, (x, y, col(a, x, y))
    for d, tone in ((1, STAR), (2, DIM)):
        for dx, dy in ((d, 0), (-d, 0), (0, d), (0, -d)):
            if a[y + dy, x + dx, 3] and col(a, x + dx, y + dy) in BLUES:
                a[y + dy, x + dx] = rgba(tone)
    return (x - 2, y - 2, x + 2, y + 2)


def bottom(a):
    """Rows 64 to 66: her robe carried on along her lean (each new pixel is the cloth three rows up and two to the
    left), narrowing raggedly, then the outline round it."""
    xs = np.nonzero(a[63, :, 3])[0]
    xa, xb = int(xs.min()), int(xs.max())
    for y, (x0, x1) in ((64, (xa + 1, xb + 1)), (65, (xa + 3, xb + 1)), (66, (xa + 6, xb - 1))):
        for x in range(x0, x1 + 1):
            src = a[y - 3, x - 2]
            a[y, x] = src if src[3] and col(a, x - 2, y - 3) in BLUES | {WHITE} else rgba((0x0a, 0x0c, 0x34))
    a[65, xa + 4] = a[66, xb - 2] = rgba(STAR)                      # two points of starlight on the ragged edge
    a[66, xa + 8] = a[66, xb - 4] = 0                               # and two nicks in it
    solid = a[..., 3] > 0
    for y in range(63, H - 1):
        for x in range(1, 63):
            if not solid[y, x] and any(solid[y + dy, x + dx] and y + dy >= 64 for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                a[y, x] = rgba(OUTLINE)
    for x in range(xa, xb + 1):                                     # the cut row's own outline pixels that now lie inside the cloth
        if col(a, x, 63) == OUTLINE and a[64, x, 3] and col(a, x, 64) != OUTLINE and xa < x < xb:
            a[63, x] = a[64, x]
    return (0, 63, 63, H - 1)


def crescent_up(s, approved_s):
    cres = {GOLD[0], GOLD[1]}
    m = np.array([[bool(approved_s[y, x, 3]) and col(approved_s, x, y) in cres and y < 34 for x in range(64)] for y in range(64)])
    ys, xs = np.nonzero(m)
    y0, y1, x0, x1 = ys.min() - 1, ys.max() + 1, xs.min() - 1, xs.max() + 1
    hy, hx = np.nonzero(s[..., 3])
    top = hy.min()
    cx = int(round(hx[hy <= top + 2].mean()))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if approved_s[y, x, 3] and (m[y, x] or (y <= ys.max() and col(approved_s, x, y) == (0x10, 0x0c, 0x18))):
                Y, X = top - 1 - (y1 - 1 - y), cx + (x - (x0 + x1) // 2)
                if 0 <= Y < 64 and 0 <= X < 64:
                    s[Y, X] = approved_s[y, x]
    return s


def south_edge(s):
    """Facing south only: where the crescent's post stood in the east picture the flip left a black stub, a notch and
    the post's silver on the hair's upper left edge. The stub goes, the notch is filled with her own hair tones and
    edged in her hair's dark lilac as the rest of her hair is, and the crescent gets a short post on her crown."""
    L = dict(zip("IHOEK", HAIR), J=(0xd5, 0xcb, 0xec), g=GOLD[0], B=(0x10, 0x0c, 0x18))
    for x, y, ch in ((26, 22, "I"), (25, 23, "I"), (26, 23, "E"), (24, 24, "I"), (25, 24, "J"), (26, 24, "K"),
                     (23, 25, "I"), (24, 25, "E"), (25, 25, "J"), (26, 25, "K"), (23, 26, "I"), (24, 26, "H"), (25, 26, "E"), (26, 26, "J"),
                     (23, 27, "I"), (24, 27, "E"), (24, 28, "J"), (25, 28, "E"),
                     (28, 22, "B"), (29, 22, "g"), (30, 22, "B"), (29, 23, "g")):
        s[y, x] = rgba(L[ch])
    return s


def build():
    """(the picture on the tall sheet before the move, the keep check's lines)."""
    STEPS.mkdir(parents=True, exist_ok=True)
    a = np.zeros((H, 64, 4), np.uint8)
    a[:64] = np.array(Image.open(A / "E_0.png").convert("RGBA"))
    Image.fromarray(a).save(STEPS / "0_approved.png")
    lines, last = [], STEPS / "0_approved.png"
    steps = [("face", face), ("clasp", clasp), ("trim edge", trim)] + [(f"star {i + 1}", lambda a, q=q: star(a, *q)) for i, q in enumerate(GROW)] + [("bottom", bottom)]
    for i, (name, fn) in enumerate(steps, 1):
        box = fn(a)
        now = STEPS / f"{i}_{name.replace(' ', '_')}.png"
        Image.fromarray(a).save(now)
        r = subprocess.run([sys.executable, str(ROOT / "art" / "workbench" / "keepcheck.py"), str(last), str(now), "--box", *map(str, box)], capture_output=True, text=True)
        lines.append(f"{name}: {r.stdout.strip()}")
        last = now
    return a, lines


def moved(a):
    dx, dy = MOVE
    b = np.zeros((64, 64, 4), np.uint8)
    b[:H + dy, :64 + dx] = a[-dy:, -dx:][:64, :]
    assert not a[:-dy].any() and not a[:, :-dx].any()
    return b


def main():
    D.mkdir(parents=True, exist_ok=True)
    a, lines = build()
    e = moved(a)
    back = np.zeros((H, 64, 4), np.uint8)                           # the move taken out again: must be the stepped picture
    back[-MOVE[1]:-MOVE[1] + 64, -MOVE[0]:] = e[:, :64 + MOVE[0]]
    lines.append(f"the moved picture, moved back, differs from the last step in {int((back != a).any(-1).sum())} pixels")
    nc = a.copy()
    nc[:30] = 0                                                     # south is east flipped corner to corner, the crescent set upright
    s = crescent_up(np.ascontiguousarray(moved(nc).transpose(1, 0, 2)), np.array(Image.open(A / "S_0.png").convert("RGBA")))
    s = south_edge(s)
    Image.fromarray(e).save(D / "E_0.png")
    Image.fromarray(s).save(D / "S_0.png")
    grey = (128, 128, 128, 255)
    cols = [("east, approved", A / "E_0.png"), ("east, new", D / "E_0.png"), ("south, approved", A / "S_0.png"), ("south, new (east flipped)", D / "S_0.png")]
    w = 64 + 12 + 192 + 12 + 448
    sh = Image.new("RGBA", (12 + 2 * (w + 24), 2 * (24 + 448 + 12)), grey)
    dr = ImageDraw.Draw(sh)
    for i, (name, path) in enumerate(cols):
        x, y = 12 + (i % 2) * (w + 24), (i // 2) * (24 + 448 + 12)
        im = Image.new("RGBA", (64, 64), grey)
        im.alpha_composite(Image.open(path).convert("RGBA"))
        dr.text((x, y + 6), name + ": game size, three times, large", fill=(20, 20, 20, 255))
        sh.paste(im, (x, y + 24))
        sh.paste(im.resize((192, 192), Image.NEAREST), (x + 76, y + 24))
        sh.paste(im.resize((448, 448), Image.NEAREST), (x + 280, y + 24))
    sh.save(D / "sheet.png")
    print(*lines, sep="\n")


if __name__ == "__main__":
    main()
