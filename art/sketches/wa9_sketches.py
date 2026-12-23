"""WA9: the ascended weapon icons, sketches first (Jay, 2026-12-08: three rough ideas, he picks, only the pick is
finished). An ascended weapon is the awakened weapon's own icon improved on top, same outline, so it is known at a
glance (ART_REQUESTS.md, Batch WA9). Three ways of marking it, each shown on four of the twelve Floor 1 weapons:

  A  Carved     a thin pale-gold line carved along the blade or haft (the climber's name, too small to read) and one
                blue-white glint at the tip
  B  Gilded     gold bands bound round the weapon, a gold cap on the tip and a blue stone set at the foot
  C  Star-metal the whole weapon turned pale moon-silver, its warm fittings kept, small sparks trailing from the tip

  python art/sketches/wa9_sketches.py        # writes .local/review/items_wa9/wa9_sketches.png (for the lead)

Rough: marks are placed by hand per weapon on today's 32x32 icons (art/output/<icon>/icon.png); nothing is installed.
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sketchkit import ROOT, bres  # noqa: E402

OUT = ROOT / ".local" / "review" / "items_wa9"
GOLD = [(150, 96, 24), (226, 170, 60), (255, 226, 130)]
BLUE = [(70, 130, 220), (150, 210, 255), (255, 255, 255)]

# per weapon: line = the carved line's pixels; tip = where the glint sits; bands = short gold bands (pixel lists);
# stone = the blue stone's pixels; sparks = pixels trailing off the tip (C)
def diag(x, y, n=1):
    return [(x + i, y + i) for i in range(-n, n + 1)]

W = {
    "item_hearthguard_sword": dict(
        label="Hearthguard Sword (ascended: Stairlord's Edge)",
        line=bres((18, 14), (27, 5)), tip=(30, 2), bands=[diag(20, 12, 2), diag(26, 6, 2)],
        stone=[(6, 28), (7, 28), (6, 27)], sparks=[(31, 0), (28, 0), (31, 4)]),
    "item_trailwarden_bow": dict(
        label="Trailwarden Bow (ascended: Stair-Iron Longbow)",
        line=bres((5, 26), (5, 18)) + bres((14, 8), (19, 6)) + bres((20, 5), (25, 4)), tip=(28, 2),
        bands=[[(4, 21), (5, 21), (6, 21)], [(16, 6), (16, 7), (16, 8)], [(4, 27), (5, 27), (6, 27)], [(24, 3), (24, 4), (24, 5)]],
        stone=[(5, 29), (4, 29), (5, 28)], sparks=[(30, 0), (26, 0), (31, 3)]),
    "item_wand_of_hearth_sparks": dict(
        label="Wand of Hearth Sparks (ascended: Wand of the Long Stair)",
        line=bres((9, 24), (16, 16)), tip=(22, 3), bands=[diag(11, 22, 1), diag(16, 16, 1)],
        stone=[(4, 28), (5, 28), (4, 27)], sparks=[(25, 1), (20, 1), (26, 5)]),
    "item_reedroot_rod": dict(
        label="Reedroot Rod (ascended: Rod of the Long Stair)",
        line=bres((19, 10), (26, 3)), tip=(29, 1), bands=[diag(19, 10, 2), diag(25, 4, 2)],
        stone=[(7, 26), (8, 26), (7, 25)], sparks=[(31, 0), (27, 0), (31, 3)]),
}


def inside(im, x, y):
    return 0 <= x < 32 and 0 <= y < 32 and im.getpixel((x, y))[3] > 0


def edge(im, x, y):
    """an outline pixel: opaque with a transparent neighbour (never repainted, so the outline stays the weapon's own)"""
    return any(not inside(im, x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))


def put(im, pts, tones, keep_edge=True):
    for k, (x, y) in enumerate(pts):
        if inside(im, x, y) and not (keep_edge and edge(im, x, y)):
            im.putpixel((x, y), tones[k % len(tones)] + (255,))


def glint(im, x, y):
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        if 0 <= x + dx < 32 and 0 <= y + dy < 32:
            im.putpixel((x + dx, y + dy), BLUE[1] + (255,))
    im.putpixel((x, y), BLUE[2] + (255,))


def carved(im, w):
    put(im, w["line"], [GOLD[2], GOLD[1]])
    glint(im, *w["tip"])
    return im


def gilded(im, w):
    for b in w["bands"]:                                  # each band two pixels thick, lit on the upper row
        put(im, b, [GOLD[1], GOLD[0], GOLD[1], GOLD[0], GOLD[1]])
        put(im, [(x + 1, y - 1) for x, y in b], [GOLD[2], GOLD[1], GOLD[2], GOLD[1], GOLD[2]])
    tx, ty = w["tip"]                                     # a gold cap over the tip
    cap = [(x, y) for y in range(32) for x in range(32) if (x - tx) ** 2 + (y - ty) ** 2 <= 9]
    put(im, cap, [GOLD[2], GOLD[1]])
    put(im, w["stone"], [BLUE[1], BLUE[2], BLUE[0]], keep_edge=False)
    return im


def star_metal(im, w):
    for y in range(32):
        for x in range(32):
            r, g, b, a = im.getpixel((x, y))
            if not a or edge(im, x, y):
                continue
            if r > 110 and r - b > 60:      # warm fittings (gold, orange, red cord, flame) stay
                continue
            lum = (max(r, g, b) + min(r, g, b)) / 510
            lum = min(1.0, lum * 1.25 + 0.08)
            sr, sg, sb = 60 + 180 * lum, 76 + 172 * lum, 110 + 145 * lum
            t = 0.72
            im.putpixel((x, y), (int(r + (sr - r) * t), int(g + (sg - g) * t), int(b + (sb - b) * t), a))
    put(im, w["line"][: max(3, len(w["line"]) // 3)], [GOLD[2], GOLD[1]])
    for k, (x, y) in enumerate(w["sparks"]):
        im.putpixel((x, y), (BLUE[2] if k == 0 else BLUE[1]) + (255,))
    glint(im, *w["tip"])
    return im


IDEAS = [("today", None), ("A  Carved", carved), ("B  Gilded", gilded), ("C  Star-metal", star_metal)]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    Z, cw, rh = 6, 250, 250
    sheet = Image.new("RGB", (40 + cw * len(IDEAS), 70 + rh * len(W)), (128, 128, 128))
    d = ImageDraw.Draw(sheet)
    d.text((14, 10), "WA9 ascended weapon icons: three rough ideas on four of the twelve Floor 1 weapons. "
                     "Each: 6x, real size under it. LEAD ONLY.", fill=(20, 20, 20))
    d.text((14, 26), "A Carved: gold line cut along it + a blue glint at the tip.   B Gilded: gold bands, gold tip, a blue "
                     "stone at the foot.   C Star-metal: turned pale silver, sparks at the tip.", fill=(20, 20, 20))
    for r, (name, w) in enumerate(W.items()):
        src = Image.open(ROOT / "art" / "output" / name / "icon.png").convert("RGBA")
        y0 = 60 + r * rh
        d.text((14, y0), w["label"], fill=(20, 20, 70))
        for c, (title, fn) in enumerate(IDEAS):
            im = src.copy() if fn is None else fn(src.copy(), w)
            x0 = 20 + c * cw
            big = im.resize((32 * Z, 32 * Z), Image.NEAREST)
            sheet.paste(big, (x0, y0 + 18), big)
            sheet.paste(im, (x0 + 32 * Z + 8, y0 + 18 + 32 * Z - 32), im)
            d.rectangle([x0 + 32 * Z + 4, y0 + 32 * Z - 60, x0 + 32 * Z + 44, y0 + 32 * Z - 20], fill=(40, 40, 40))
            sheet.paste(im, (x0 + 32 * Z + 8, y0 + 32 * Z - 56), im)
            d.text((x0, y0 + 22 + 32 * Z), title, fill=(20, 20, 20))
    f = OUT / "wa9_sketches.png"
    sheet.save(f)
    print("wrote", f.relative_to(ROOT))


if __name__ == "__main__":
    main()
