"""Ascension skins: one weapon first, the Hearthguard Sword, as a row (Jay, 2026-12-26: "with each ascension level
it should apply a "skin" to the weapon ... still same shape, but looks way cooler. each upgrade of ascension level
can be tied to a certain color scheme").

The outline never changes: every skin is painted inside today's icon (art/output/item_hearthguard_sword/icon.png,
our own drawing), pixel for pixel on the same shape. The light and dark of today's icon are kept as the shading, and
a pattern in two colours is laid over the whole weapon, blade and hilt.

  1  Verdigris    old bronze and sea-green: water-grain bands
  2  Crownfire    crimson and bright gold: stair chevrons climbing to the tip
  3  Stormvein    deep indigo and blue-white: a forked bolt down the blade
  4  Cinderseam   charcoal iron and molten orange: glowing cracks

FINAL ORDER (Jay, 2026-12-26, approving all twelve: "make 2nd tier the new 1st tier. and swap 3rd tier and 4th
tier. all weapons look good with the ascension skins. nothing needs rework."): 1 Verdigris, 2 Crownfire,
3 Stormvein, 4 Cinderseam. Only the order changed; not one pixel of any icon.

(Jay, 2026-12-26, on the first order with Crownfire last: "loving it up to the last upgrade, ascension 4. i feel
like that is much more basic look than the rest. it either needs to be upgrade or set it as the tier 1 upgrade."
The lead's call: Crownfire is level 1. The other eleven Floor 1 weapons are in asc_skins_all.py.)

  python art/sketches/asc_skins.py     # writes .local/review/asc_skins/{row.png, <skin>.png}

Nothing is installed; the star-metal icons (wa9) are left alone.
"""
from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "art" / "output" / "item_hearthguard_sword" / "icon.png"
OUT = ROOT / ".local" / "review" / "asc_skins"
GREY = (128, 128, 128, 255)
SLOT = (58, 58, 58, 255)

# the blade's axis, measured on today's icon: from the guard (15,16) to the tip (27.5,2)
AX = (0.666, -0.746)
PX = (0.746, 0.666)
O = (15.0, 16.5)


def ac(x, y):
    dx, dy = x - O[0], y - O[1]
    return dx * AX[0] + dy * AX[1], dx * PX[0] + dy * PX[1]


def lum(p):
    return (p[0] * 3 + p[1] * 6 + p[2]) / 10


def ramp(dark, light, n=5):
    return [tuple(round(dark[i] + (light[i] - dark[i]) * k / (n - 1)) for i in range(3)) for k in range(n)]


def parts(src):
    """outline, blade and hilt pixels of today's icon, with each inside pixel's light as 0..1 within its part"""
    kind, lig = {}, {}
    for y in range(32):
        for x in range(32):
            p = src.getpixel((x, y))
            if p[3] == 0:
                continue
            l = lum(p)
            if l < 70:
                kind[x, y] = "line"
            elif max(p[:3]) - min(p[:3]) < 45 and ac(x, y)[0] > 0.5:
                kind[x, y] = "blade"
            else:
                kind[x, y] = "hilt"
            lig[x, y] = l
    for k in ("blade", "hilt"):
        v = [lig[q] for q in kind if kind[q] == k]
        lo, hi = min(v), max(v)
        for q in kind:
            if kind[q] == k:
                lig[q] = (lig[q] - lo) / max(1, hi - lo)
    return kind, lig


def zig(a, pts):
    """the across-blade position of a bent line at distance a along the blade"""
    for (a0, c0), (a1, c1) in zip(pts, pts[1:]):
        if a0 <= a <= a1:
            return c0 + (c1 - c0) * (a - a0) / (a1 - a0)
    return None


# ---- the four skins: each returns (which colour, tone 0..4) for an inside pixel --------------------------------

def verdigris(x, y, k, t):
    a, c = ac(x, y)
    wave = math.sin(a * 1.05 + 1.6 * math.sin(c * 0.9 + a * 0.25))
    if k == "blade":
        return ("B" if wave > 0.15 else "A"), round(1 + t * 3)
    # hilt: bronze, with green in the wrap and the hollows
    if -9.5 < a < -2.5 and abs(c) < 1.3:
        return "B", round(1 + t * 3)          # the grip: green
    return ("B" if (t < 0.3) else "A"), round(1 + t * 3)


CRACK = [(0.5, 0.3), (3, -1.2), (5.5, 0.6), (8, -0.6), (10.5, 1.3), (13, -0.2), (15.5, 0.9), (19, 0.0)]
TWIGS = [[(3, -1.2), (4.5, -3.2)], [(5.5, 0.6), (7, 2.8)], [(10.5, 1.3), (12, 3.2)], [(13, -0.2), (14.5, -2.6)],
         [(8, -0.6), (9, -2.8)]]


def cinderseam(x, y, k, t):
    a, c = ac(x, y)
    if k == "blade":
        z = zig(a, CRACK)
        d = abs(c - z) if z is not None else 9
        for tw in TWIGS:
            (a0, c0), (a1, c1) = tw
            if a0 <= a <= a1:
                d = min(d, abs(c - (c0 + (c1 - c0) * (a - a0) / (a1 - a0))))
        if d < 0.5:
            return "B", 4
        if d < 0.95:
            return "B", 1
        return "A", round(1 + t * 3)
    # hilt: black iron, the gem and every bright point a live coal, the grip seamed
    if (-1.8 < a < 0.7 and abs(c) < 1.5) or a < -11.5 and t > 0.45:
        return "B", round(2 + t * 2)          # the gem and the pommel's face
    if int(a * 1.1) % 2 == 0 and -9.5 < a < -2.5 and abs(c) < 1.3:
        return "B", 2
    return "A", round(t * 4)


BOLT = [(0.0, 0.0), (2.5, 1.6), (4.5, -1.4), (7, 1.4), (9, -1.6), (11.5, 1.2), (13.5, -1.2), (16, 1.0), (19.5, 0.0)]
FORKS = [[(4.5, -1.4), (6.5, -3.0)], [(9, -1.6), (11, -3.0)], [(7, 1.4), (8.5, 3.0)], [(13.5, -1.2), (15, -2.8)]]


def stormvein(x, y, k, t):
    a, c = ac(x, y)
    if k == "blade":
        z = zig(a, BOLT)
        d = abs(c - z) if z is not None else 9
        for (a0, c0), (a1, c1) in FORKS:
            if a0 <= a <= a1:
                d = min(d, abs(c - (c0 + (c1 - c0) * (a - a0) / (a1 - a0))) + 0.2)
        if d < 0.6:
            return "B", 4
        if d < 1.3:
            return "B", 2
        return "A", round(0.5 + t * 2.5)
    if (-1.8 < a < 0.7 and abs(c) < 1.5) or a < -11.5 and t > 0.45:
        return "B", round(2 + t * 2)          # the gem and the pommel's face
    if int(a * 1.1) % 2 == 0 and -9.5 < a < -2.5 and abs(c) < 1.3:
        return "B", 3
    return "A", round(1 + t * 3)


def crownfire(x, y, k, t):
    a, c = ac(x, y)
    if k == "blade":
        v = (a - abs(c) * 1.0) % 4.2          # chevrons pointing at the tip
        if v < 1.7 or abs(c) > 2.9 and t > 0.55:
            return "B", round(2 + t * 2)
        return "A", round(1 + t * 3)
    # hilt: gold, crimson in the wrap and hollows
    if -9.5 < a < -2.5 and abs(c) < 1.3:
        return ("B" if int(a * 1.1) % 2 == 0 else "A"), round(2 + t * 2)
    return "B", round(t * 4)


SKINS = [
    ("Verdigris", "old bronze and sea-green", verdigris,
     dict(A=ramp((74, 46, 20), (232, 178, 96)), B=ramp((14, 74, 66), (130, 236, 196)), line=(26, 20, 14))),
    ("Crownfire", "crimson and bright gold", crownfire,
     dict(A=ramp((96, 0, 14), (255, 62, 56)), B=ramp((176, 104, 0), (255, 246, 150)), line=(40, 0, 8))),
    ("Stormvein", "deep indigo and blue-white", stormvein,
     dict(A=ramp((30, 16, 84), (120, 92, 232)), B=ramp((40, 130, 236), (236, 252, 255)), line=(10, 6, 34))),
    ("Cinderseam", "charcoal and molten orange", cinderseam,
     dict(A=ramp((30, 28, 34), (122, 116, 128)), B=ramp((150, 34, 0), (255, 232, 120)), line=(8, 6, 8))),
]


def skin(src, fn, cols):
    kind, lig = parts(src)
    out = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    for (x, y), k in kind.items():
        if k == "line":
            out.putpixel((x, y), cols["line"] + (255,))
            continue
        which, tone = fn(x, y, k, lig[x, y])
        out.putpixel((x, y), cols[which][max(0, min(4, tone))] + (255,))
    assert [p[3] > 0 for p in out.getdata()] == [p[3] > 0 for p in src.getdata()], "outline changed"
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    src = Image.open(SRC).convert("RGBA")
    row = [("Today", "", src)] + [(n, w, skin(src, fn, cols)) for n, w, fn, cols in SKINS]
    for n, _, im in row[1:]:
        im.save(OUT / f"{n.lower()}.png")
    Z, cw = 7, 250
    sheet = Image.new("RGBA", (cw * 5 + 20, 520), GREY)
    d = ImageDraw.Draw(sheet)
    d.text((14, 10), "Hearthguard Sword: today, then ascension 1 to 4. Backpack size first, on a backpack slot.",
           fill=(255, 255, 255))
    for i, (n, w, im) in enumerate(row):
        x = 10 + i * cw
        # game size, on a dark slot, twice so it can be seen (1x and 2x)
        d.rectangle((x + 20, 40, x + 20 + 35, 40 + 35), fill=SLOT, outline=(30, 30, 30))
        sheet.alpha_composite(im, (x + 22, 42))
        d.rectangle((x + 80, 40, x + 80 + 67, 40 + 67), fill=SLOT, outline=(30, 30, 30))
        sheet.alpha_composite(im.resize((64, 64), Image.NEAREST), (x + 82, 42))
        sheet.alpha_composite(im.resize((32 * Z, 32 * Z), Image.NEAREST), (x + 10, 130))
        d.text((x + 12, 372), ("Ascension %d: %s" % (i, n)) if i else "Today", fill=(255, 255, 255))
        d.text((x + 12, 388), w, fill=(230, 230, 230))
        d.rectangle((x + 20, 420, x + 20 + 35, 420 + 35), fill=(200, 200, 200), outline=(30, 30, 30))
        sheet.alpha_composite(im, (x + 22, 422))
    d.text((14, 470), "Bottom row: the same on a pale slot. The outline is the same pixel for pixel in all five.",
           fill=(255, 255, 255))
    sheet.save(OUT / "row.png")
    print("wrote", OUT / "row.png")


if __name__ == "__main__":
    main()
