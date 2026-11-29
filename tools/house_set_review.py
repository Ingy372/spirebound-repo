#!/usr/bin/env python3
"""The review sheet for the first custom house set (art/HOUSE_SET.md), for Jay: ART_FOR_JAY/house_set_review.png.

  python tools/make_house_set.py --sheet && python tools/house_set_review.py

On plain grey: every piece alone (real size and 3x), the animated ones frame by frame, the cat from four sides; then
Highcrest Estate's ground floor drawn with the real map renderer and dressed with the set (parquet floor and border,
the blue Spire rug, the hearth, the chandelier, the songbird, the cat, the house plate, the statue in the garden), so
Jay sees the pieces beside ordinary Tibia furniture. The room picture contains Tibia art from the client files on this
PC: it goes to ART_FOR_JAY/ (git-ignored, local only), never into the repo.
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "maps"))
import make_house_set as H  # noqa: E402

OUT_DIR = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "ART_FOR_JAY"
BG = (196, 194, 188, 255)
INK = (40, 36, 30)
FRAMES = ROOT / "art" / "output"


def frames(model, n):
    return [Image.open(FRAMES / model / "frames" / f"E_{i}.png").convert("RGBA") for i in range(1, n + 1)]


def cat_frames():
    return [Image.open(FRAMES / "house_cat" / "frames" / f"{d}_0.png").convert("RGBA") for d in "SENW"]


def zoom(im, k):
    return im.resize((im.width * k, im.height * k), Image.NEAREST)


def pieces_panel():
    ps = H.pieces()
    W = 1500
    panel = Image.new("RGBA", (W, 1180), BG)
    d = ImageDraw.Draw(panel)
    y = 10
    d.text((10, y), "THE FIRST CUSTOM HOUSE SET - for Jay's review (nothing is on the map until you approve it)", fill=INK)
    y += 24

    def floor_block(base, border_prefix, nx, ny, k):
        im = Image.new("RGBA", (nx * 32, ny * 32))
        for j in range(ny):
            for i in range(nx):
                im.alpha_composite(base, (i * 32, j * 32))
                side = ("n" if j == 0 else "s" if j == ny - 1 else "") + ("w" if i == 0 else "e" if i == nx - 1 else "")
                if border_prefix and side:
                    im.alpha_composite(ps[border_prefix + side], (i * 32, j * 32))
        return zoom(im, k)

    d.text((10, y), "Honey parquet with its dark border (estates)", fill=INK)
    d.text((420, y), "Pale stone with the gold ring (manor hall)", fill=INK)
    d.text((780, y), "House plate", fill=INK)
    y += 16
    panel.alpha_composite(floor_block(ps["floor_parquet"], "floor_parquet_border_", 5, 4, 2), (10, y))
    stone = Image.new("RGBA", (128, 128))
    for j in range(4):
        for i in range(4):
            stone.alpha_composite(ps["floor_stone"], (i * 32, j * 32))
    for k, n in enumerate(("nw", "ne", "sw", "se")):
        stone.alpha_composite(ps["floor_stone_ring_" + n], (32 + (k % 2) * 32, 32 + (k // 2) * 32))
    panel.alpha_composite(zoom(stone, 2), (420, y))
    panel.alpha_composite(zoom(ps["house_plate"], 4), (780, y))
    panel.alpha_composite(ps["house_plate"], (930, y + 40))
    y += 270
    d.text((10, y), "The Spire rug, three colourways: garden estates (green), town estates (red), grand estate and manor (blue)", fill=INK)
    y += 16
    for r, way in enumerate(("garden", "town", "grand")):
        rug = Image.new("RGBA", (128, 96))
        for j, row in enumerate((("nw", "n", "n", "ne"), ("w", "c", "c", "e"), ("sw", "s", "s", "se"))):
            for i, n in enumerate(row):
                rug.alpha_composite(ps[f"rug_{way}_{n}"], (i * 32, j * 32))
        panel.alpha_composite(zoom(rug, 2), (10 + r * 290, y))
    y += 210
    d.text((10, y), "Hearth (the fire moves: 4 frames)", fill=INK)
    d.text((620, y), "Keeper's statue", fill=INK)
    d.text((860, y), "House cat (4 sides; it walks)", fill=INK)
    y += 16
    for i, f in enumerate(frames("item_house_hearth", 4)):
        panel.alpha_composite(zoom(f, 2), (10 + i * 148, y))
    panel.alpha_composite(zoom(Image.open(FRAMES / "item_house_statue" / "frames" / "E_0.png").convert("RGBA"), 3), (600, y - 30))
    for i, f in enumerate(cat_frames()):
        panel.alpha_composite(zoom(f, 2), (860 + i * 140, y))
    y += 200
    d.text((10, y), "Ring chandelier (hangs; candles flicker)", fill=INK)
    d.text((620, y), "Songbird stand (the bird hops and turns)", fill=INK)
    y += 16
    for i, f in enumerate(frames("item_house_chandelier", 4)):
        panel.alpha_composite(zoom(f, 2), (10 + i * 148, y))
    for i, f in enumerate(frames("item_house_songbird", 4)):
        panel.alpha_composite(zoom(f, 2), (620 + i * 148, y))
    y += 160
    d.text((10, y), "Real size (1x), as in the game:", fill=INK)
    x = 260
    for im in [ps["floor_parquet"], ps["rug_grand_c"], ps["house_plate"], frames("item_house_hearth", 1)[0],
               Image.open(FRAMES / "item_house_statue" / "frames" / "E_0.png").convert("RGBA"), frames("item_house_chandelier", 1)[0],
               frames("item_house_songbird", 1)[0], cat_frames()[1]]:
        panel.alpha_composite(im, (x, y - 10))
        x += im.width + 16
    return panel


class Dressed:
    """The real map renderer with our pieces added as extra sprites (ids 900001+)."""

    def __init__(self):
        import maprender
        self.r = maprender.Renderer()
        self.extra = {}
        base = self.r.sprite

        def sprite(iid, x, y, z):
            return self.extra.get(iid) or base(iid, x, y, z)
        self.r.sprite = sprite

    def add(self, iid, im):
        self.extra[iid] = im


def room_panel():
    import maprender
    m = maprender.build_map()
    ps = H.pieces()
    gs = H.game_sprites()
    dr = Dressed()
    ids = {}
    for k, (name, im) in enumerate(ps.items()):
        ids[name] = 900001 + k
        dr.add(ids[name], im)
    for name in ("house_hearth", "house_statue", "house_chandelier", "house_songbird"):
        ids[name] = 900500 + len(ids)
        dr.add(ids[name], gs[name])
    ids["cat"] = 900900
    dr.add(ids["cat"], cat_frames()[2])
    x0, y0, w, h, z = m.houses[41]["rect"]            # Highcrest Estate, door on the west
    hall = (x0 + 1, y0 + 1, x0 + 6, y0 + 11)
    for yy in range(hall[1], hall[3] + 1):             # the parquet floor and its border round the hall
        for xx in range(hall[0], hall[2] + 1):
            m.ground[(xx, yy, z)] = ids["floor_parquet"]
            side = ("n" if yy == hall[1] else "s" if yy == hall[3] else "") + ("w" if xx == hall[0] else "e" if xx == hall[2] else "")
            if side:
                m.items.setdefault((xx, yy, z), []).insert(0, (ids["floor_parquet_border_" + side], b""))
    rx, ry = hall[0] + 1, hall[1] + 6                  # a 4 x 3 blue Spire rug in the middle of the hall
    for j, row in enumerate((("nw", "n", "n", "ne"), ("w", "c", "c", "e"), ("sw", "s", "s", "se"))):
        for i, n in enumerate(row):
            p = (rx + i, ry + j, z)
            m.items[p] = [(ids[f"rug_grand_{n}"], b"")] + [it for it in m.items.get(p, []) if it[0] < 900000][:0]
    def put(px, py, iid):
        m.items[(px, py, z)] = [it for it in m.items.get((px, py, z), []) if it[0] >= 900000 and it[0] < 900500] + [(iid, b"")]
    put(hall[0] + 3, hall[1], ids["house_hearth"])     # against the north wall
    put(hall[0] + 2, hall[1] + 3, ids["house_chandelier"])
    put(hall[2], hall[1] + 4, ids["house_songbird"])
    put(hall[0] + 3, hall[1] + 8, ids["cat"])
    put(x0, y0 + h // 2 - 1, ids["house_plate"])       # by the front door
    put(x0 - 3, y0 + 3, ids["house_statue"])           # in the garden
    path = OUT_DIR / "_room_tmp.png"
    dr.r.render(m, x0 - 5, y0 - 1, w + 6, h + 2, z, str(path), 1.0)
    im = Image.open(path).convert("RGBA")
    path.unlink()
    return im


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    a = pieces_panel()
    room = room_panel()
    sheet = Image.new("RGBA", (max(a.width, room.width * 2 + 20), a.height + room.height * 2 + 60), BG)
    sheet.alpha_composite(a, (0, 0))
    d = ImageDraw.Draw(sheet)
    d.text((10, a.height + 6), "Highcrest Estate's ground floor dressed with the set (2x): parquet and border, the blue rug, "
           "the hearth, the chandelier, the songbird, the cat, the house plate by the door, the statue in the garden.", fill=INK)
    sheet.alpha_composite(zoom(room, 2), (10, a.height + 30))
    out = OUT_DIR / "house_set_review.png"
    sheet.convert("RGB").save(out)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
