#!/usr/bin/env python3
"""The flat pieces of the first custom house set (art/HOUSE_SET.md): the honey parquet and its border, the pale stone
with the gold ring, the Spire rug in three colourways, and the house plate. Drawn pixel by pixel from 8-tone ramps
(art/pipeline/outfit_palette.ramp), because tiles must repeat without a seam (rule H1).

    python tools/make_house_set.py            writes art/output/house_set/*.png (32 x 32 pieces) and a 4x preview

Original art: no Tibia sprite is copied or traced.
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "art" / "pipeline"))
sys.path.insert(0, str(ROOT / "tools"))
from outfit_palette import ramp  # noqa: E402

OUT = ROOT / "art" / "output" / "house_set"
T = 32

HONEY = ramp((92, 52, 18), (250, 206, 128), (196, 138, 62))
WALNUT = ramp((24, 14, 8), (150, 98, 58), (70, 42, 22))
GOLD = ramp((70, 38, 6), (255, 246, 170), (214, 156, 34))
LIMESTONE = ramp((108, 104, 96), (252, 250, 242), (214, 208, 194))
BRASS = ramp((60, 36, 8), (255, 240, 170), (196, 146, 46))
DARKWOOD = ramp((22, 12, 6), (140, 90, 52), (66, 38, 20))
OUTLINE = (24, 16, 12)
RUGS = {   # colourway: (border band, field, motif, fringe)
    "garden": (ramp((18, 44, 20), (150, 196, 110), (60, 110, 48)), ramp((120, 108, 80), (250, 244, 214), (214, 204, 168)),
               ramp((18, 44, 20), (150, 196, 110), (60, 110, 48)), ramp((120, 108, 80), (250, 244, 214), (214, 204, 168))),
    "town": (ramp((48, 6, 14), (226, 120, 120), (128, 22, 36)), ramp((84, 20, 26), (220, 110, 96), (150, 40, 44)),
             GOLD, ramp((120, 84, 30), (250, 230, 160), (210, 176, 90))),
    "grand": (ramp((10, 14, 40), (110, 130, 210), (30, 40, 100)), ramp((14, 22, 56), (100, 120, 200), (34, 50, 112)),
              GOLD, ramp((120, 84, 30), (250, 230, 160), (210, 176, 90))),
}


def img(w=T, h=T):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def put(im, x, y, c):
    im.putpixel((x % im.width, y % im.height), tuple(c) + (255,) if len(c) == 3 else tuple(c))


# ------------------------------------------------------------------ honey parquet (basket weave) and its border
def parquet(seed=3):
    rng = random.Random(seed)
    im = img()
    for qy in range(2):
        for qx in range(2):
            vertical = (qx + qy) % 2 == 0
            for k in range(4):                        # four planks of 4 x 16 in each 16 x 16 square
                tone = rng.choice((3, 4, 4, 5))
                for a in range(16):
                    for b in range(4):
                        x, y = (qx * 16 + k * 4 + b, qy * 16 + a) if vertical else (qx * 16 + a, qy * 16 + k * 4 + b)
                        t = tone
                        if b == 3:
                            t = 1                     # the seam between planks
                        elif b == 0:
                            t = min(6, tone + 1)      # a lit edge
                        elif (a + 3 * k + seed) % 9 == 0:
                            t = max(2, tone - 1)      # grain
                        if a in (0, 15):
                            t = 1 if a == 15 else t   # the end of the plank
                        put(im, x, y, HONEY[t])
    return im


def border(side):
    """A dark walnut border with a thin gold line, laid over the floor along one side ('n', 'e', 's', 'w') or at a
    corner ('ne', ...). 5 px deep."""
    im = img()
    sides = set(side)
    for y in range(T):
        for x in range(T):
            d = min([y if "n" in sides else 99, T - 1 - x if "e" in sides else 99, T - 1 - y if "s" in sides else 99,
                     x if "w" in sides else 99])
            if d <= 4:
                c = GOLD[5] if d == 3 else (WALNUT[1] if d == 4 else WALNUT[2 + ((x + y) % 3 == 0)])
                put(im, x, y, c)
    return im


# ------------------------------------------------------------------ pale stone and the gold ring with the tower
def stone(seed=5):
    rng = random.Random(seed)
    im = img()
    for y in range(T):
        for x in range(T):
            slab = (x // 16, y // 16)
            t = 4 + ((slab[0] + slab[1]) % 2)
            if rng.random() < 0.10:
                t = max(3, t - 1)
            if x % 16 == 15 or y % 16 == 15:
                t = 2                                     # fine grey seams
            put(im, x, y, LIMESTONE[t])
    return im


def ring_block():
    """Four stone tiles (64 x 64) with a gold ring and a small tower in the middle: returns the four tiles nw, ne, sw, se."""
    big = Image.new("RGBA", (64, 64))
    base = stone()
    for oy in (0, 32):
        for ox in (0, 32):
            big.paste(base, (ox, oy))
    cx = cy = 31.5
    for y in range(64):
        for x in range(64):
            r = math.hypot(x - cx, y - cy)
            if 23.0 <= r <= 26.0:
                put(big, x, y, GOLD[6 if r < 24.2 else (4 if r < 25.2 else 2)])
    tower = ["   ##   ", "  ####  ", "  ####  ", "   ##   ", "   ##   ", "  ####  ", "  ####  ", "  ####  ", "  ####  ",
             " ###### ", " ###### ", "########", "########"]
    for j, row in enumerate(tower):                 # the Spire's mark, big enough to read (ITEM_RULES I7)
        for i, ch in enumerate(row):
            if ch == "#":
                put(big, 28 + i, 25 + j, GOLD[6 if i < 4 else 3])
                if j == len(tower) - 1 or tower[j + 1][i] != "#":
                    put(big, 28 + i, 26 + j, GOLD[1])
    return [big.crop((0, 0, 32, 32)), big.crop((32, 0, 64, 32)), big.crop((0, 32, 32, 64)), big.crop((32, 32, 64, 64))]


# ------------------------------------------------------------------ the Spire rug (nine pieces per colourway)
def rug_piece(way, sides):
    band, field, motif, fringe = RUGS[way]
    im = img()
    s = set(sides)
    for y in range(T):
        for x in range(T):
            d = min([y if "n" in s else 99, T - 1 - x if "e" in s else 99, T - 1 - y if "s" in s else 99, x if "w" in s else 99])
            if d <= 1:
                if (x + y) % 2 == 0:
                    put(im, x, y, fringe[4 if d == 0 else 3])   # the fringe: every other thread
                continue
            if d <= 7:
                c = band[3 if d in (2, 7) else 4]
                if d == 4 or d == 5:
                    c = motif[5] if (x + y) % 6 < 3 else band[5]   # a woven zigzag in the band
                put(im, x, y, c)
            else:                                           # a woven diamond lattice, quiet (H2)
                lattice = (x + y) % 8 == 0 or (x - y) % 8 == 0
                put(im, x, y, field[3 if lattice else (4 if (x * 7 + y * 3) % 11 else 5)])
    if not s:                                               # the middle piece: the tower in its ring
        for y in range(T):
            for x in range(T):
                r = math.hypot(x - 15.5, y - 15.5)
                if 9.2 <= r <= 10.8:
                    put(im, x, y, motif[5 if r < 10 else 3])
        for j, row in enumerate(["  ##  ", " #### ", "  ##  ", "  ##  ", " #### ", " #### ", "######"]):
            for i, ch in enumerate(row):
                if ch == "#":
                    put(im, 13 + i, 12 + j, motif[5 if i < 3 else 3])
    return im


RUG_SIDES = {"nw": "nw", "n": "n", "ne": "ne", "w": "w", "c": "", "e": "e", "sw": "sw", "s": "s", "se": "se"}


# ------------------------------------------------------------------ the house plate (hangs on a north wall)
def plate():
    im = img()
    cx, cy, rx, ry = 15.5, 13.0, 11.0, 8.5
    for y in range(T):
        for x in range(T):
            e = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if e <= 1.0:
                if e > 0.70:
                    put(im, x, y, BRASS[6 if y < cy - 2 else (4 if y < cy + 3 else 2)])     # the brass rim, lit from above
                else:
                    put(im, x, y, DARKWOOD[3 + ((x + 2 * y) % 5 == 0)])
            elif e <= 1.22:
                put(im, x, y, OUTLINE)
    for j, row in enumerate([" # ", "###", " # ", "###"]):          # the tower mark
        for i, ch in enumerate(row):
            if ch == "#":
                put(im, 14 + i, 7 + j, BRASS[5])
    for k, (x0, w) in enumerate(((10, 12), (9, 14), (11, 10))):        # three carved lines of a name
        for x in range(x0, x0 + w):
            if (x + k) % 4:
                put(im, x, 12 + 2 * k, DARKWOOD[0])
                put(im, x, 13 + 2 * k, DARKWOOD[5])
    return im


def pieces():
    out = {"floor_parquet": parquet()}
    for side in ("n", "e", "s", "w", "nw", "ne", "sw", "se"):
        out[f"floor_parquet_border_{side}"] = border(side)
    out["floor_stone"] = stone()
    for name, tile in zip(("nw", "ne", "sw", "se"), ring_block()):
        out[f"floor_stone_ring_{name}"] = tile
    for way in RUGS:
        for name, sides in RUG_SIDES.items():
            out[f"rug_{way}_{name}"] = rug_piece(way, sides)
    out["house_plate"] = plate()
    return out


# ------------------------------------------------------------------ the game: sprite sheets and the spare items
GAME = ROOT / "art" / "houseset" / "game"
RENAMES = ROOT / "data" / "item_renames_houseset.json"
STANDING = {   # model -> (frames used in the game, pixels to lift it: the chandelier hangs above its floor tile)
    "item_house_hearth": (["E_1", "E_2", "E_3", "E_4"], 0), "item_house_statue": (["E_0"], 0),
    "item_house_chandelier": (["E_1", "E_2", "E_3", "E_4"], 22), "item_house_songbird": (["E_1", "E_2", "E_3", "E_4"], 0),
    "item_house_chimney": ([f"E_{k}" for k in range(1, 9)], 0),     # HB14: tools/make_chimney.py
}
FRAME_MS = 180                 # each frame of a moving piece
# HB12 (Jay, 2026-12-24: "approve pl6-hb12-house-pieces"): ten still pieces that give estates and manors life, each
# drawn by hand at one tile (art/sketches/pl6_finish.py, batch hb12 -> art/output/item_<name>/icon.png). They block
# the way and can't be moved, like the statue; the map places them by name from SPARE.
STILL = ["house_kettle_stand", "house_pantry_shelf", "house_map_table", "house_wash_stand", "house_hound_bed",
         "house_bee_skep", "house_dovecote", "house_shard_chime", "house_herb_rack", "house_clothes_line"]

# piece -> the spare Tibia item drawn with it in the client (tools/install_effects.py) and placed on the map. Each is a
# Tibia item with no name that stands nowhere on our map, with the right behaviour on the server (HOUSE_SET H6):
# floors are grounds, the rug and border pieces and the plate are walkable and can't be moved, the hearth, statue and
# songbird block the way, the chandelier is walkable, drawn on top and gives light (as the hearth does).
WALK = [32996, 32997, 32998, 32999, 33000, 33001, 33091, 33092, 33131, 33132, 33133, 33134, 33135, 33136, 33137, 33138,
        33139, 33141, 33142, 33143, 33144, 33145, 33146, 33147, 33148, 33276, 33277, 33684, 33685, 33705, 33706, 33723,
        33727, 33728, 33729, 33730]
# 2026-12-23 (the FB4 NPC test: a house cat's spawn at 1265,1313,7 could not be stood on): 20012 to 20015, the first
# parquet, stone and two ring floors, are grounds Tibia marks as blocking, so ~540 tiles of furnished floor in nine houses
# and halls could not be walked. They are now 32859 to 32862: unnamed grounds that walk at normal speed, on no map.
# check_spares() refuses a floor that blocks or is slow, and a walk-over piece that blocks, whenever the set is built.
SPARE = {"floor_parquet": 32859, "floor_stone": 32860, "floor_stone_ring_nw": 32861, "floor_stone_ring_ne": 32862,
         "floor_stone_ring_sw": 20232, "floor_stone_ring_se": 20658,
         "house_hearth": 33296, "house_statue": 20661, "house_songbird": 20659, "house_chandelier": 32539,
         "house_chimney": 33297}         # HB14: blocks and can't be moved, like the hearth; stands on the roof over it
SPARE.update(dict(zip(STILL, range(27882, 27892))))   # unnamed Tibia items that block and can't be moved, on no map
_walkers = [f"floor_parquet_border_{s}" for s in ("n", "e", "s", "w", "nw", "ne", "sw", "se")]
_walkers += [f"rug_{way}_{n}" for way in RUGS for n in RUG_SIDES] + ["house_plate"]
SPARE.update(dict(zip(_walkers, WALK)))
# what a player sees on a look (the engine's item list has no names for these numbers): name, description
NAMES = {
    "floor_parquet": ("honey parquet", "Basket-woven boards, waxed to a warm shine."),
    "floor_parquet_border": ("parquet border", "Dark walnut inlaid with a thin gold line."),
    "floor_stone": ("pale stone floor", "Smooth limestone slabs."),
    "floor_stone_ring": ("gold-inlaid floor", "A gold ring set into the stone, with the Spire's mark at its heart."),
    "rug_garden": ("Spire rug", "A woven rug in moss and cream with the tower-and-ring pattern."),
    "rug_town": ("Spire rug", "A woven rug in wine red and gold with the tower-and-ring pattern."),
    "rug_grand": ("Spire rug", "A woven rug in midnight blue and gold with the tower-and-ring pattern."),
    "house_plate": ("house plate", "A carved name plate by the door."),
    "house_hearth": ("hearth", "A fieldstone fireplace with a crackling fire."),
    "house_statue": ("Keeper's statue", "A robed keeper holding the Spire in both hands."),
    "house_songbird": ("songbird stand", "A little songbird hops along its brass perch."),
    "house_chandelier": ("ring chandelier", "Eight candles burn on a wrought-iron ring."),
    "house_chimney": ("chimney", "Hearth smoke curls up from a fieldstone chimney."),
    "house_kettle_stand": ("kettle stand", "A copper kettle steams on its tripod over a ring of stones."),
    "house_pantry_shelf": ("pantry shelf", "Cheese, jars and a string of sausages: a kitchen that feeds people."),
    "house_map_table": ("map table", "A floor map pinned flat, a route stitched across it in red."),
    "house_wash_stand": ("wash stand", "A basin, a tall blue jug and a striped towel on its rail."),
    "house_hound_bed": ("hound bed", "A padded bed with a dented cushion and a well-chewed bone. The hound is out."),
    "house_bee_skep": ("bee skep", "A coiled straw hive on its stool. It hums."),
    "house_dovecote": ("dovecote", "A little white house on a post, with doves at its doors."),
    "house_shard_chime": ("shard chime", "Five Hearth Shards on threads. They ring when the door opens."),
    "house_herb_rack": ("herb rack", "Bunches of sage and lavender drying head-down over a stone mortar."),
    "house_clothes_line": ("clothes line", "A shirt, a sock and a cloth pegged out to dry."),
}
# Jay, 2026-11-28, after the review sheet: "the houses look great" - taken as approval of the set's direction (Q119, the
# design session's reading). Installs into the client and goes on the map.
APPROVED = True
# Pieces drawn after that approval wait for Jay's own yes (the approvals page): the installer leaves them out and the map
# build leaves them off the map, so no Tibia stand-in ever shows; SPIRE_HOUSESET_TEST=1 takes them in for a test copy.
PENDING: set[str] = set()         # HB14's chimney: Jay, 2026-12-22: "chimney and hawk cowl are approved"


def check_spares():
    """Each spare item must behave as its piece does (HOUSE_SET H6): a floor is a ground that does not block and walks
    at normal speed, a walk-over piece does not block. Reads the game's appearances file when it is on this PC; returns
    the faults (empty when the file is missing)."""
    sys.path.insert(0, str(ROOT / "maps"))
    try:
        import appearances
        import wilds
        path = wilds.appearances_file(ROOT)
        if path is None:
            return []
        app = appearances.load(str(path))
    except (ImportError, OSError, StopIteration):
        return []
    faults = []
    for name, iid in SPARE.items():
        flags = app.get(iid, ({}, ""))[0]
        if name.startswith("floor_stone") or name == "floor_parquet":
            if "bank" not in flags or flags.get("unpass") or flags.get("bank", 0) > 120:
                faults.append(f"{name} ({iid}) is not a walkable ground at normal speed: {flags}")
        elif name in _walkers and flags.get("unpass"):
            faults.append(f"{name} ({iid}) blocks the way but is a walk-over piece: {flags}")
        elif name in STILL and (not flags.get("unpass") or flags.get("take") or "bank" in flags):
            faults.append(f"{name} ({iid}) is not a standing piece that blocks and can't be carried: {flags}")
    return faults


def piece_ready(name: str) -> bool:
    import os
    return APPROVED and (name not in PENDING or os.environ.get("SPIRE_HOUSESET_TEST") == "1")


def name_of(piece):
    for k in sorted(NAMES, key=len, reverse=True):
        if piece.startswith(k):
            return NAMES[k]
    return (piece.replace("_", " "), "")


def game_sprites():
    """Every piece as a list of 64 x 64 game frames (one for a still piece, four for a moving one): flat pieces on the
    bottom-right tile (where a ground or a 1 x 1 item is drawn), standing pieces as rendered (HOUSE_SET H4)."""
    out = {}
    for name, im in pieces().items():
        c = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
        c.paste(im, (32, 32))
        out[name] = [c]
    for model, (frames, lift) in STANDING.items():
        ims = []
        for fr in frames:
            f = ROOT / "art" / "output" / model / "frames" / f"{fr}.png"
            if f.exists():
                im = Image.open(f).convert("RGBA")
                c = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
                c.paste(im, (0, -lift))
                ims.append(c)
        if ims:
            out[model.replace("item_", "")] = ims
    for name in STILL:                             # HB12: a one-tile hand-drawn piece, on the tile it stands on
        f = ROOT / "art" / "output" / f"item_{name}" / "icon.png"
        if f.exists():
            c = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
            c.paste(Image.open(f).convert("RGBA"), (32, 32))
            out[name] = [c]
    return out


def write_sheets():
    import json
    from make_creature_sheets import cip_sheet
    GAME.mkdir(parents=True, exist_ok=True)
    sprites = game_sprites()
    flat, entries = [], []
    for name, frames in sprites.items():
        first = len(flat)
        flat += frames
        entries.append({"name": name, "sprite": first, "frames": len(frames), "frame_ms": FRAME_MS, "item": SPARE.get(name),
                        **({"approved": False} if name in PENDING else {})})
    sheets = []
    for s in range(0, len(flat), 36):
        sheet = Image.new("RGBA", (384, 384), (0, 0, 0, 0))
        for k, im in enumerate(flat[s:s + 36]):
            sheet.paste(im, ((k % 6) * 64, (k // 6) * 64))
        file = f"house_set_{s // 36}.bmp.lzma"
        (GAME / file).write_bytes(cip_sheet(sheet))
        sheet.save(GAME / f"house_set_{s // 36}.png")
        sheets.append({"file": file, "count": min(36, len(flat) - s)})
    (GAME / "houseset.json").write_text(json.dumps({"approved": APPROVED, "sheets": sheets, "pieces": entries}, indent=1))
    renames = {}                                  # their names on the server (merged into items.xml by build_server.py)
    for name in sprites:
        if SPARE.get(name):
            n, d = name_of(name)
            renames[str(SPARE[name])] = {"name": n, "plural": n + "s", "description": d, "add": True}
    RENAMES.write_text(json.dumps(renames, indent=1) + "\n", encoding="utf-8")
    return len(flat), len(sheets)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    ps = pieces()
    for name, im in ps.items():
        im.save(OUT / f"{name}.png")
    print(f"make_house_set: {len(ps)} flat pieces in {OUT.relative_to(ROOT)}")
    faults = check_spares()
    if faults:
        sys.exit("make_house_set: spare items that do not behave as their pieces:\n  " + "\n  ".join(faults))
    if "--sheet" in sys.argv:
        n, s = write_sheets()
        print(f"make_house_set: {n} game sprites in {s} sheets in {GAME.relative_to(ROOT)} (approved: {APPROVED})")


if __name__ == "__main__":
    main()
