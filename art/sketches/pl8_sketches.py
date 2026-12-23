"""PL8 interface art, first sketches (2026-12-23): the nine requested pieces three ways each, for a direction to be picked.

  python art/sketches/pl8_sketches.py        # writes .local/review/ui_pl8/pl8_sketches.png and the loose pieces beside it

The pieces (ART_REQUESTS.md, batch 2): four target cursors 11x11 (green, orange, red, black), the floor badge 96x32
(empty centre: the client writes "Floor 1" on it), two skill-slot frames 36x36 (plain, ready), two difficulty icons
12x12 (hardcore: a flame; death game: a skull over a blade).
Three directions: A "spire steel" (dark steel, a thin cyan lit edge), B "old bronze" (warm metal, rivets, a red jewel),
C "carved stone" (grey stone, gold inlay). Rough on purpose: nothing is finished before a direction is picked.
"""
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent.parent
OUT = ROOT / ".local" / "review" / "ui_pl8"

STYLES = {
    "A spire steel": dict(o=(12, 14, 20), d=(34, 40, 54), m=(62, 72, 92), l=(122, 136, 160), g=(70, 220, 240), g2=(190, 250, 255)),
    "B old bronze": dict(o=(24, 14, 8), d=(84, 52, 24), m=(140, 92, 40), l=(214, 164, 84), g=(214, 44, 36), g2=(255, 190, 150)),
    "C carved stone": dict(o=(20, 20, 22), d=(70, 70, 74), m=(112, 112, 116), l=(170, 170, 172), g=(232, 184, 60), g2=(255, 240, 170)),
}
CURSOR = {"green": ((20, 90, 30), (60, 190, 70), (180, 250, 170)), "orange": ((120, 60, 10), (240, 140, 30), (255, 220, 150)),
          "red": ((110, 14, 14), (226, 44, 40), (255, 170, 150)), "black": ((10, 10, 12), (58, 20, 24), (150, 60, 60))}


def new(w, h):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def cursor(style, colour):
    dk, md, lt = CURSOR[colour]
    k = (0, 0, 0)
    im, d = new(11, 11)
    if style.startswith("A"):                               # a cut diamond, pointing down
        d.polygon([(5, 0), (10, 4), (5, 10), (0, 4)], fill=k)
        d.polygon([(5, 1), (9, 4), (5, 9), (1, 4)], fill=md)
        d.polygon([(5, 4), (9, 4), (5, 9)], fill=dk)
        d.line([(2, 4), (5, 1)], fill=lt)
        d.point((4, 3), fill=(255, 255, 255))
    elif style.startswith("B"):                             # an arrowhead with a notch
        d.polygon([(0, 1), (10, 1), (5, 10)], fill=k)
        d.polygon([(2, 2), (8, 2), (5, 8)], fill=md)
        d.polygon([(5, 2), (8, 2), (5, 8)], fill=dk)
        d.line([(4, 1), (6, 1)], fill=(0, 0, 0, 0))
        d.point((5, 2), fill=k)
        d.line([(2, 2), (4, 6)], fill=lt)
    else:                                                   # a hanging drop under a small bar
        d.rectangle([2, 0, 8, 1], fill=k)
        d.line([(3, 0), (7, 0)], fill=lt)
        d.polygon([(5, 2), (9, 6), (5, 10), (1, 6)], fill=k)
        d.ellipse([2, 3, 8, 9], fill=k)
        d.ellipse([3, 4, 7, 8], fill=md)
        d.point((5, 9), fill=dk)
        d.point((4, 5), fill=lt)
        d.point((6, 7), fill=dk)
    return im


def badge(style, p):
    im, d = new(96, 32)
    if style.startswith("A"):                               # a plate with cut corners and a lit edge
        pts = [(6, 2), (89, 2), (93, 6), (93, 25), (89, 29), (6, 29), (2, 25), (2, 6)]
        d.polygon(pts, fill=p["d"], outline=p["o"])
        d.polygon([(8, 5), (87, 5), (90, 8), (90, 23), (87, 26), (8, 26), (5, 23), (5, 8)], fill=p["o"], outline=p["g"])
        d.line([(9, 6), (86, 6)], fill=p["g2"])
        for x in (4, 91):
            d.rectangle([x - 1, 14, x, 17], fill=p["g"])
    elif style.startswith("B"):                             # a riveted band with end caps and a jewel
        d.rectangle([4, 4, 91, 27], fill=p["m"], outline=p["o"])
        d.rectangle([9, 7, 86, 24], fill=p["o"])
        d.line([(5, 5), (90, 5)], fill=p["l"])
        d.line([(5, 26), (90, 26)], fill=p["d"])
        for x in (0, 85):
            d.polygon([(x, 16), (x + 5, 1), (x + 10, 16), (x + 5, 30)], fill=p["m"], outline=p["o"])
            d.ellipse([x + 3, 13, x + 7, 18], fill=p["g"], outline=p["o"])
            d.point((x + 4, 14), fill=p["g2"])
        for x in (16, 79):
            for y in (5, 26):
                d.point((x, y), fill=p["o"])
    else:                                                   # a stone tablet, chipped, with an inlaid line
        d.polygon([(3, 4), (40, 2), (92, 4), (94, 27), (60, 30), (2, 28)], fill=p["m"], outline=p["o"])
        d.polygon([(8, 8), (88, 8), (88, 24), (8, 24)], fill=p["d"], outline=p["o"])
        d.line([(4, 5), (40, 3), (91, 5)], fill=p["l"])
        d.rectangle([10, 10, 86, 22], outline=p["g"])
        d.polygon([(92, 4), (94, 10), (88, 5)], fill=(0, 0, 0, 0))
        d.line([(30, 2), (33, 7)], fill=p["o"])
        for x in (10, 86):
            d.point((x, 10), fill=p["g2"])
            d.point((x, 22), fill=p["g2"])
    return im


def frame(style, p, ready):
    im, d = new(36, 36)
    g = p["g"] if ready else p["d"]
    if style.startswith("A"):
        d.rectangle([0, 0, 35, 35], fill=p["o"])
        d.rectangle([1, 1, 34, 34], outline=p["m"])
        d.rectangle([2, 2, 33, 33], fill=(0, 0, 0, 0), outline=g)
        d.rectangle([3, 3, 32, 32], fill=(0, 0, 0, 0), outline=p["o"] if not ready else p["g2"])
        for x, y in ((0, 0), (35, 0), (0, 35), (35, 35)):
            d.point((x, y), fill=(0, 0, 0, 0))
        if ready:
            for x, y in ((2, 2), (33, 2), (2, 33), (33, 33)):
                d.point((x, y), fill=(255, 255, 255))
    elif style.startswith("B"):
        d.rectangle([0, 0, 35, 35], fill=p["m"], outline=p["o"])
        d.line([(1, 1), (34, 1)], fill=p["l"])
        d.line([(1, 1), (1, 34)], fill=p["l"])
        d.line([(1, 34), (34, 34)], fill=p["d"])
        d.line([(34, 1), (34, 34)], fill=p["d"])
        d.rectangle([3, 3, 32, 32], fill=(0, 0, 0, 0), outline=p["o"])
        for x, y in ((1, 1), (31, 1), (1, 31), (31, 31)):
            d.rectangle([x, y, x + 3, y + 3], fill=p["g"] if ready else p["d"], outline=p["o"])
            if ready:
                d.point((x + 1, y + 1), fill=p["g2"])
    else:
        d.rectangle([0, 0, 35, 35], fill=p["m"], outline=p["o"])
        d.rectangle([2, 2, 33, 33], outline=p["l"])
        d.rectangle([4, 4, 31, 31], fill=(0, 0, 0, 0), outline=p["o"])
        d.rectangle([3, 3, 32, 32], outline=p["g"] if ready else p["d"])
        d.line([(0, 9), (3, 12)], fill=p["o"])
        d.line([(30, 35), (34, 31)], fill=p["o"])
        if ready:
            for x, y in ((3, 17), (32, 17), (17, 3), (17, 32)):
                d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=p["g2"])
    return im


def flame(style, p):
    im, d = new(12, 12)
    k, r, a, y = (30, 8, 4), (206, 44, 16), (246, 130, 24), (255, 214, 80)
    if style.startswith("C"):                               # a flame cut in stone: flat, gold
        d.polygon([(6, 0), (10, 6), (8, 11), (3, 11), (1, 6), (4, 4)], fill=p["o"])
        d.polygon([(6, 2), (9, 6), (7, 10), (4, 10), (2, 6), (5, 5)], fill=p["g"])
        d.polygon([(6, 6), (7, 8), (6, 10), (5, 8)], fill=p["g2"])
    else:
        d.polygon([(7, 0), (11, 6), (9, 11), (2, 11), (0, 7), (3, 3), (4, 5)], fill=k)
        d.polygon([(7, 2), (10, 6), (8, 10), (3, 10), (1, 7), (3, 5), (5, 6)], fill=r)
        d.polygon([(6, 4), (8, 7), (7, 10), (4, 10), (3, 8)], fill=a)
        d.polygon([(6, 7), (7, 9), (5, 10), (4, 9)], fill=y)
        if style.startswith("A"):
            d.point((5, 9), fill=(255, 255, 255))
    return im


def skull(style, p):
    im, d = new(12, 12)
    k, bone, sh = (14, 12, 12), (232, 226, 206), (150, 142, 124)
    if style.startswith("C"):
        bone, sh = p["g2"], p["g"]
    d.line([(0, 11), (11, 0)], fill=k, width=3)             # the blade behind
    d.line([(1, 10), (10, 1)], fill=p["l"])
    d.line([(1, 11), (3, 9)], fill=p["g"])
    d.ellipse([2, 1, 9, 8], fill=k)
    d.rectangle([4, 7, 7, 10], fill=k)
    d.ellipse([3, 2, 8, 7], fill=bone)
    d.rectangle([4, 7, 7, 9], fill=sh)
    d.point((4, 5), fill=k)
    d.point((7, 5), fill=k)
    d.point((5, 9), fill=k)
    d.line([(3, 6), (3, 6)], fill=sh)
    if style.startswith("B"):
        d.point((4, 5), fill=p["g"])
        d.point((7, 5), fill=p["g"])
    return im


def sheet():
    OUT.mkdir(parents=True, exist_ok=True)
    Z = 4
    W, H = 1180, 40 + 3 * 250
    s = Image.new("RGB", (W, H), (150, 150, 150))
    d = ImageDraw.Draw(s)
    d.text((10, 8), "PL8 interface pieces: three directions (each piece at game size, then 4x). Left block on the client's dark panel, "
                    "cursors also on grass.", fill=(0, 0, 0))
    for r, (name, p) in enumerate(STYLES.items()):
        y0 = 40 + r * 250
        d.rectangle([6, y0, W - 6, y0 + 240], fill=(44, 44, 46))
        d.text((12, y0 + 4), name, fill=(240, 240, 240))
        pieces = [(f"cursor_{c}", cursor(name, c)) for c in CURSOR]
        pieces += [("floor_badge", badge(name, p)), ("skill_frame", frame(name, p, False)), ("skill_frame_ready", frame(name, p, True)),
                   ("difficulty_hardcore", flame(name, p)), ("difficulty_deathgame", skull(name, p))]
        d.rectangle([12, y0 + 150, 300, y0 + 232], fill=(74, 110, 52))            # grass, for the cursors
        x = 16
        for pname, im in pieces:
            im.save(OUT / f"{name[0]}_{pname}.png")
            s.paste(im, (x, y0 + 26), im)
            big = im.resize((im.width * Z, im.height * Z), Image.NEAREST)
            s.paste(big, (x, y0 + 26 + 16 + (24 if im.height > 20 else 0) + (0 if im.height < 30 else 14)), big)
            if pname.startswith("cursor"):
                s.paste(big, (x, y0 + 170), big)
                s.paste(im, (x + 50, y0 + 186), im)
            x += max(im.width * Z, 60) + 14
    s.save(OUT / "pl8_sketches.png")
    print(OUT / "pl8_sketches.png")


if __name__ == "__main__":
    sheet()
