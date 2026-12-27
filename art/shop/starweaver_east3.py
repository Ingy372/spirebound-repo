#!/usr/bin/env python3
"""The Starweaver's east picture, drawn again by hand and richer (2026-12-27; Jay: "face looks wrong. it also looks
like more time could be taken on this outfit and it could be detailed more"). No render underneath and no Tibia pixel:
every shape is laid here. Kept from what he approved: the crescent on her brow, the lilac hair, the star robe.
New: a face in our class outfits' skin with an eye, nose and mouth; hair in separate locks down her back; a silver
mantle with a scalloped edge; a wide sleeve with a silver cuff; a gold sash with a star clasp and hanging ends; folds
and a silver hem on the robe; one clear constellation; a pale staff with gold bands carrying a four-pointed star.

  python art/shop/starweaver_east3.py   -> art/shop/out/starweaver3/E_0.png and sheet.png
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
OUT = HERE / "out" / "starweaver3"


def pal(s):
    return [tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,) for h in s.split()]


LINE = (30, 20, 17, 255)
ROBE = pal("0c1038 161c58 222c7c 3140a0 4a5cc0 7088e0")           # midnight blue, dark to light
SILV = pal("4d5674 7a84a6 a9b3d0 d3daee f6f8ff")
GOLD = pal("6e4e12 a87e22 dcb544 fbe58a")
HAIR = pal("57497a 7c6e9f 9f91c4 c0b3e2 ddd3f4 f4eeff")
SKIN = pal("af7154 c78969 d8a282 e9bb9b")
MOON = pal("d6c484 fffce2")
WOOD = pal("6f7890 aab3c8 e4e9f4")                                 # the pale staff
STAR = pal("7088e0 bcd0ff ffffff")


class Pic:
    def __init__(self):
        self.im = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def poly(self, pts, c):
        self.d.polygon(pts, fill=c)

    def line(self, pts, c):
        self.d.line(pts, fill=c, width=1)

    def px(self, x, y, c):
        if 0 <= x < 64 and 0 <= y < 64:
            self.im.putpixel((x, y), c)

    def text(self, x0, y0, rows, key):
        """Rows of letters from (x0, y0); a dot leaves the pixel alone."""
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch != ".":
                    self.px(x0 + i, y0 + j, key[ch])

    def arr(self):
        return np.array(self.im)


def draw():
    p = Pic()
    R, S, G, H = ROBE, SILV, GOLD, HAIR

    # ---- the robe: a long bell leaning with her, in broad folds: each a lit band with a dark crease behind it
    robe = [(35, 44), (40, 40), (47, 40), (52, 45), (57, 50), (61, 55), (62, 59), (58, 62), (49, 62), (44, 58), (39, 51)]
    p.poly(robe, R[2])
    p.poly([(36, 45), (40, 45), (45, 52), (51, 62), (49, 62), (44, 58), (39, 51)], R[1])                # the back, in shadow
    p.line([(36, 46), (39, 51), (44, 58), (48, 62)], R[0])
    for x0, x1 in ((46, 51), (51, 57)):                              # two lit folds from the sash to the hem
        p.poly([(x0, 53), (x0 + 2, 53), (x1 + 2, 60), (x1, 60)], R[3])
        p.line([(x0 - 1, 53), (x1 - 1, 60)], R[1])
    p.poly([(53, 47), (55, 48), (61, 55), (61, 57), (58, 55)], R[3])  # the front panel, toward the light
    p.line([(54, 47), (61, 55)], R[5])
    p.line([(42, 42), (45, 42), (52, 46)], R[3])                     # her chest under the mantle
    # the silver hem, two lines following the bottom edge
    p.line([(50, 61), (57, 61), (61, 58)], S[3])
    p.line([(49, 60), (57, 60), (60, 57)], S[1])
    # the constellation on the skirt: four small stars and their thread (the star robe he approved, made clear)
    stars = [(45, 56), (49, 58), (53, 56), (57, 58)]
    for a, b in zip(stars, stars[1:]):
        p.line([a, b], STAR[0])
    for i, (x, y) in enumerate(stars):
        p.px(x, y, STAR[2])
        if i in (1, 2):                                              # two of them larger, with a short cross
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                p.px(x + dx, y + dy, STAR[1])
    # her boot's toe under the hem
    p.text(58, 61, ["bb.", "bBb"], {"b": LINE, "B": S[0]})

    # ---- the gold sash round her waist: two rows of gold over a dark line, a star clasp, one end hanging
    p.line([(42, 53), (48, 51), (56, 50)], G[3])
    p.line([(42, 54), (48, 52), (56, 51)], G[1])
    p.line([(43, 55), (48, 53), (56, 52)], R[0])
    p.text(49, 50, [".g.", "gWg", ".g."], {"g": G[3], "W": STAR[2]})  # the clasp
    p.line([(48, 53), (49, 56)], G[2]); p.px(49, 57, G[3])

    # ---- the silver mantle over her shoulders, scalloped edge with a dark line under it, a gold star at the throat
    p.poly([(36, 41), (40, 38), (46, 38), (50, 42), (49, 44), (45, 42), (41, 43), (38, 45)], S[2])
    p.line([(40, 39), (45, 39), (48, 42)], S[4])
    p.line([(37, 42), (40, 40)], S[3])
    for x, y in ((38, 45), (40, 44), (42, 43), (44, 43), (46, 43), (48, 44)):  # the scallops
        p.px(x, y, S[4]); p.px(x + 1, y, S[1]); p.px(x, y + 1, R[0]); p.px(x + 1, y + 1, R[0])
    p.px(46, 40, G[3]); p.px(47, 41, G[2])

    # ---- the long hair down her back in three locks, each with its own light, dark gaps between, tips apart
    p.poly([(30, 36), (33, 37), (38, 47), (39, 52), (37, 52), (33, 45), (30, 40)], H[2])
    p.poly([(33, 37), (36, 38), (41, 48), (42, 54), (40, 54), (38, 47)], H[3])
    p.poly([(36, 38), (38, 40), (42, 47), (43, 51), (41, 48)], H[2])
    p.line([(33, 38), (38, 47), (39, 51)], H[0])
    p.line([(36, 39), (41, 48), (42, 53)], H[0])
    p.line([(31, 38), (36, 49)], H[4])
    p.line([(35, 39), (40, 49)], H[5])
    p.px(38, 53, H[1]); p.px(41, 55, H[3]); p.px(43, 52, H[1])

    # ---- the near arm: a wide bell sleeve to the hand that holds the staff, silver cuff
    p.poly([(43, 42), (47, 42), (51, 46), (52, 49), (49, 50), (46, 48), (43, 45)], R[3])
    p.line([(44, 43), (48, 47), (50, 49)], R[5])
    p.line([(43, 45), (46, 48), (49, 50)], R[0])
    p.line([(45, 45), (48, 48)], R[2])
    p.line([(50, 46), (52, 48)], S[4]); p.line([(49, 49), (52, 49)], S[2]); p.px(49, 50, S[1])   # the cuff
    p.text(52, 47, ["Mm", "mD"], {"M": SKIN[3], "m": SKIN[2], "D": SKIN[0]})                     # her hand

    # ---- the staff: pale wood, held forward, gold bands, a crescent cradle and a four-pointed star
    sx = lambda y: 51 + (y - 30) * 7 // 32                           # leans a little, foot ahead of the head
    for y in range(31, 63):
        x = sx(y)
        p.px(x, y, WOOD[2]); p.px(x + 1, y, WOOD[0] if y % 7 else WOOD[1])
    for y in (33, 45, 58):
        p.px(sx(y), y, G[3]); p.px(sx(y) + 1, y, G[1])
    p.text(52, 47, ["Mm.", "mDd"], {"M": SKIN[3], "m": SKIN[2], "D": SKIN[1], "d": SKIN[0]})      # fingers over the staff
    p.text(48, 27, ["g...g", "G.w.G", ".GgG.", "..G.."], {"g": G[3], "G": G[1], "w": STAR[1]})                          # the cradle
    p.text(47, 21, ["...b...",
                    "...w...",
                    "..bwb..",
                    "bwwWwwb",
                    "..bwb..",
                    "...w...",
                    "...b..."], {"b": STAR[0], "w": STAR[1], "W": STAR[2]})
    p.text(49, 23, ["w.w", ".W.", "w.w"], {"w": STAR[1], "W": STAR[2]})

    # ---- her head: hair first, then the face in profile, then the crescent on her brow
    p.poly([(30, 33), (33, 30), (39, 29), (43, 31), (45, 34), (44, 36), (41, 35), (39, 39), (35, 40), (31, 38)], H[3])
    p.poly([(31, 33), (34, 31), (38, 30), (41, 31), (39, 33), (35, 34), (32, 35)], H[4])           # the crown in the light
    p.line([(33, 32), (37, 31)], H[5])
    p.line([(31, 37), (35, 37), (39, 38)], H[1])                     # where the crown ends and the long hair begins
    p.line([(32, 36), (36, 36)], H[2])
    p.text(40, 32, ["hHh..",                                        # the fringe over the brow
                    "HhHh."], {"h": H[2], "H": H[4]})
    face = {"L": SKIN[3], "M": SKIN[2], "m": SKIN[1], "D": SKIN[0], "e": (24, 18, 20, 255), "w": (246, 248, 255, 255),
            "r": (176, 84, 78, 255), "h": H[2], "H": H[1]}
    p.text(39, 34, ["hmMMLm.",
                    "HMLweL.",
                    "HMLLLLm",
                    "hmMLLr.",
                    ".HmMMD.",
                    "..HmD.."], face)
    p.text(26, 23, ["...XX..",                                      # the crescent, as approved
                    "..XX...",
                    ".XX....",
                    ".XX....",
                    ".XXX..X",
                    "..sXXXX",
                    "...sss."], {"X": MOON[1], "s": MOON[0]})
    p.text(31, 30, ["g", "G"], {"g": G[3], "G": G[1]})               # its little gold stem into the hair

    a = p.arr()
    # ---- one dark line round the whole figure, and round the staff and star where they stand clear of her
    op = a[..., 3] > 0
    out = a.copy()
    for y in range(64):
        for x in range(64):
            if not op[y, x] and any(0 <= y + dy < 64 and 0 <= x + dx < 64 and op[y + dy, x + dx] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                out[y, x] = LINE
    # the star's own outline is its darkest blue, not black: it glows
    for y in range(19, 30):
        for x in range(45, 56):
            if tuple(out[y, x]) == LINE and not op[y, x] and y < 27:
                out[y, x] = (38, 50, 130, 255)
    return out


def sheet(a, old):
    """Game size first, beside the picture it replaces, then both large, on plain grey."""
    Z = 6
    W = Image.new("RGB", (2 * 70 + 2 * (64 * Z + 8) + 16, 64 * Z + 8), (128, 128, 128))
    for i, im in enumerate((old, a)):
        g = Image.new("RGBA", (64, 64), (128, 128, 128, 255))
        g.alpha_composite(Image.fromarray(im))
        W.paste(g.convert("RGB"), (4 + i * 70, 4))
        W.paste(g.convert("RGB").resize((64 * Z, 64 * Z), 0), (150 + i * (64 * Z + 8), 4))
    return W


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    a = draw()
    Image.fromarray(a).save(OUT / "E_0.png")
    old = np.array(Image.open(HERE / "out" / "starweaver_views" / "E_0.png").convert("RGBA"))
    sheet(a, old).save(OUT / "sheet.png")
    print("wrote", OUT / "E_0.png", "and sheet.png (left: the old east, right: the new)")


if __name__ == "__main__":
    main()
