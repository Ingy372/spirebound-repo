#!/usr/bin/env python3
"""The Spire Shop page's backgrounds (Jay, 2026-12-26: "we should also do some kinda if native tibia background to it as
well"): our own map drawn as the game shows it. Hearthgate at night, lamps lit, for behind the page, and four real places
for the fitting room.

    python tools/shop_backdrop.py          # writes .local/shop_backdrop/*.webp; then python tools/shop_catalogue.py

The pictures hold Tibia's tiles, so they stay under .local/ and never go in git. tools/gen_site.py puts them on the page
when they are there; without them the page looks as it did. Nothing sold is drawn from them (Q165).
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageEnhance

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "maps")]
OUT = ROOT / ".local" / "shop_backdrop"
TOWN = (1178, 1244, 76, 56)                     # x y w h: the square, the temple, the pond and the streets round them
# name: the tile the climber stands on, and whether it is shown by night. No roofs, as a player indoors sees it.
PLACES = {"square": ((1233, 1291), True), "pond": ((1202, 1271), False), "temple": ((1233, 1258), True),
          "copse": ("gate_wolf_copse", False)}
PLACE_W, PLACE_H = 15, 11                       # the game window's own size in tiles
NIGHT = (74, 82, 150)                           # what night leaves of red, green and blue, of 255


def lamps(m, box, z):
    from lighting import LIGHT
    x0, y0, w, h = box
    for (x, y, lz), items in m.items.items():
        if lz == z and x0 - 8 <= x < x0 + w + 8 and y0 - 8 <= y < y0 + h + 8:
            for iid, _a in items:
                if iid in LIGHT:
                    yield x - x0, y - y0, LIGHT[iid]
                    break


def glow(size, spots):
    """A warm light map: soft discs added together, worked out at an eighth of the size (light has no fine detail)."""
    k = 8
    im = Image.new("L", (size[0] // k, size[1] // k), 0)
    for tx, ty, r in spots:
        rad = int(r * 32 * 0.62 / k)
        disc = Image.radial_gradient("L").resize((rad * 2, rad * 2))
        disc = ImageChops.invert(disc).point(lambda v: max(0, v - 74) * 255 // 181)
        lay = Image.new("L", im.size, 0)
        lay.paste(disc, (int((tx + .5) * 32 / k) - rad, int((ty + .5) * 32 / k) - rad))
        im = ImageChops.screen(im, lay)
    return im.resize(size, Image.BICUBIC)


def night(day, light):
    dark = ImageChops.multiply(day, Image.new("RGB", day.size, NIGHT))
    warm = ImageEnhance.Brightness(ImageChops.multiply(day, Image.new("RGB", day.size, (255, 214, 150)))).enhance(1.05)
    return Image.composite(warm, dark, light)


def main() -> int:
    sys.path.insert(0, str(ROOT / "tools" / "nightrun"))
    import head as HEAD
    import maprender as R
    m = R.build_map()
    r = R.Renderer()
    OUT.mkdir(parents=True, exist_ok=True)

    def shot(box, top, name, at_night=True):
        tmp = ROOT / ".local" / "scratch" / "shop_backdrop_day.png"   # written over each time
        r.render(m, *box, 7, str(tmp), 1.0, top)
        day = Image.open(tmp).convert("RGB")
        im = night(day, glow(day.size, list(lamps(m, box, 7)))) if at_night else day
        im.save(OUT / f"{name}.webp", quality=74, method=4)
        print(f"  {name}: {im.size[0]}x{im.size[1]}, {(OUT / (name + '.webp')).stat().st_size // 1024} KB")
    shot(TOWN, 7, "town")
    for name, (at, dark) in PLACES.items():
        x, y = at if isinstance(at, tuple) else HEAD.wp()[at][:2]
        shot((x - PLACE_W // 2, y - PLACE_H // 2 - 1, PLACE_W, PLACE_H), 7, name, at_night=dark)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
