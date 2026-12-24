"""WA9: the ascended weapon icons, sketches first (Jay, 2026-12-08: three rough ideas, he picks, only the pick is
finished). An ascended weapon is the awakened weapon's own icon improved on top, same outline, so it is known at a
glance (ART_REQUESTS.md, Batch WA9). Three ways of marking it, each shown on four of the twelve Floor 1 weapons:

  A  Carved     a thin pale-gold line carved along the blade or haft (the climber's name, too small to read) and one
                blue-white glint at the tip
  B  Gilded     gold bands bound round the weapon, a gold cap on the tip and a blue stone set at the foot
  C  Star-metal the whole weapon turned pale moon-silver, its warm fittings kept, small sparks trailing from the tip

  python art/sketches/wa9_sketches.py        # writes .local/review/items_wa9/wa9_sketches.png (for the lead)
  python art/sketches/wa9_sketches.py set    # the pick (C) on all twelve: art/output/<icon>_ascended/ and a sheet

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

# The lead's pick (2026-12-23): C, Star-metal. The other eight Floor 1 weapons, marks placed by hand the same way.
# warm = where warm colours are kept as fittings (default: everywhere); a weapon that is warm all over (the copper
# sabre, the parchment wand) keeps them only on its gem or its flame, so the body still turns to star-metal.
SET = dict(W)
SET.update({
    "item_hearthguard_axe": dict(label="Hearthguard Axe (ascended: Stairlord's Cleaver)",
        line=bres((14, 14), (18, 10)), tip=(24, 3), sparks=[(27, 1), (22, 1), (30, 4)]),
    "item_hearthguard_mace": dict(label="Hearthguard Mace (ascended: Stairlord's Maul)",
        line=bres((13, 17), (16, 14)), tip=(30, 1), sparks=[(31, 3), (27, 0), (28, 4)]),
    "item_trailwarden_crossbow": dict(label="Trailwarden Crossbow (ascended: Stair-Iron Crossbow)",
        line=bres((16, 16), (20, 12)), tip=(24, 5), sparks=[(27, 3), (22, 2), (28, 7)]),
    "item_trailwarden_spear": dict(label="Trailwarden Spear (ascended: Stair-Iron Spear)",
        line=bres((12, 18), (16, 14)), tip=(29, 1), sparks=[(31, 0), (26, 0), (31, 4)]),
    "item_briarguard_sabre": dict(label="Briarguard Sabre, Awakened (ascended)",
        line=bres((14, 18), (19, 13)), tip=(28, 2), sparks=[(30, 0), (26, 0), (31, 4)], warm=lambda x, y: y >= 26),
    "item_copsewood_bow": dict(label="Copsewood Bow, Awakened (ascended)",
        line=bres((11, 13), (13, 11)), tip=(30, 4), sparks=[(31, 2), (28, 2), (31, 7)]),
    "item_wand_of_ember_script": dict(label="Wand of Ember Script, Awakened (ascended)",
        line=bres((9, 25), (14, 20)), tip=(25, 3), sparks=[(22, 1), (29, 2), (28, 7)], warm=lambda x, y: y <= 9 or (x >= 20 and y <= 13)),
    "item_thornward_rod": dict(label="Thornward Rod, Awakened (ascended)",
        line=bres((9, 23), (13, 19)), tip=(26, 4), sparks=[(29, 2), (23, 1), (30, 7)]),
})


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
            if r > 110 and r - b > 60 and w.get("warm", lambda x, y: True)(x, y):      # warm fittings (gold, orange, red cord, flame) stay
                continue
            if "warm" in w and g > r + 20 and g > b + 20:       # its green binding stays (the sabre's briar)
                continue
            lum = (max(r, g, b) + min(r, g, b)) / 510
            lum = min(1.0, lum * 1.25 + 0.08)
            sr, sg, sb = 60 + 180 * lum, 76 + 172 * lum, 110 + 145 * lum
            t = 0.95 if "warm" in w else 0.72        # a weapon that was warm all over is turned fully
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


def finished():
    """The Star-metal set: every Floor 1 class weapon's ascended icon, written to art/output/<icon>_ascended/ (not
    installed), and one sheet for the lead: today's icon, the ascended one, both at real size on a dark slot."""
    OUT.mkdir(parents=True, exist_ok=True)
    Z, cw, rh, cols = 5, 400, 200, 3
    names = list(SET)
    sheet = Image.new("RGB", (30 + cw * cols, 50 + rh * ((len(names) + cols - 1) // cols)), (128, 128, 128))
    d = ImageDraw.Draw(sheet)
    d.text((14, 10), "WA9 ascended weapon icons, idea C (Star-metal), the whole Floor 1 set. Each: today's icon, then the "
                     "ascended one (5x), both at real size in a backpack slot. LEAD ONLY, not installed.", fill=(20, 20, 20))
    for k, name in enumerate(names):
        w = SET[name]
        src = Image.open(ROOT / "art" / "output" / name / "icon.png").convert("RGBA")
        asc = star_metal(src.copy(), w)
        folder = ROOT / "art" / "output" / (name + "_ascended")
        folder.mkdir(parents=True, exist_ok=True)
        asc.save(folder / "icon.png")
        asc.resize((128, 128), Image.NEAREST).save(folder / "icon_4x.png")
        x0, y0 = 16 + (k % cols) * cw, 36 + (k // cols) * rh
        d.text((x0, y0), w["label"], fill=(20, 20, 70))
        for c, im in enumerate((src, asc)):
            big = im.resize((32 * Z, 32 * Z), Image.NEAREST)
            sheet.paste(big, (x0 + c * (32 * Z + 6), y0 + 16), big)
            d.rectangle([x0 + 2 * (32 * Z + 6) + c * 40, y0 + 60, x0 + 2 * (32 * Z + 6) + c * 40 + 35, y0 + 95], fill=(40, 40, 40))
            sheet.paste(im, (x0 + 2 * (32 * Z + 6) + c * 40 + 2, y0 + 62), im)
    f = OUT / "wa9_starmetal_set.png"
    sheet.save(f)
    print("wrote", f.relative_to(ROOT), "and", len(names), "icons in art/output/*_ascended/")


if __name__ == "__main__":
    finished() if sys.argv[1:] == ["set"] else main()
