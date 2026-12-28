#!/usr/bin/env python3
"""Pack approved creature sprites (art/output/<name>/frames, made by the Blender pipeline) into the client's sprite
sheet format, so tools/install_effects.py can show them in the game in place of the placeholder Tibia look
(roadmap R22 / 6.4: prove the art pipeline end to end).

    python tools/make_creature_sheets.py          writes art/creatures/game/<name>.bmp.lzma + creatures.json

Each creature: 4 directions (N, E, S, W) x (1 standing frame + 8 walk frames) = 36 sprites of 64 x 64, one 384 x 384
sheet. In the client's outfit the standing group lists N, E, S, W; the walking group lists them again for each of the
8 steps (sprite index = step * 4 + direction).
"""
from __future__ import annotations

import json
import lzma
import os
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "art" / "creatures" / "game"
SHEET = 384
DIRS = ("N", "E", "S", "W")

# approved sprite -> the placeholder looks it replaces in the client (server/data-spirebound/monster: Field Rat and
# Pen Rat wear look 56). Only sprites listed in art/APPROVED.txt may go in.
# (Floors 2-10 still borrow placeholder looks too, so a few of their stand-in monsters share these until their own art.)
CREATURES = {"rat": [56], "bristleback": [119], "mole": [26], "toad": [222], "wasp": [44], "snapper": [112], "thornsnap": [28],
             "shardling": [122], "wolf": [27], "alpha": [52], "ram": [607], "sproutling": [19], "azhrakkar": [61]}

# approved people (NPCs and player outfits) -> a NEW look number of their own (roadmap 6.5). Many NPCs share one borrowed
# Tibia look, so reskinning it would change every NPC wearing it; instead each gets a look Tibia never used.
# Rules (art/README.md "Own look numbers"): numbers start at 2001, above the client's highest outfit (1875), and only
# ever grow; the NPC and outfit files use these numbers (tools/gen_npcs.py, server/data-spirebound/npc/*.lua,
# lib/spirebound/class_outfits.lua). Never renumber one that is in use: saved characters keep their look number.
#   2001-2009 player class outfits, 2010-2099 NPCs, 2100-2199 shop outfits, 2200-2499 monsters on the humanoid body.
NEW_LOOKS = {"vanguard": 2001, "ranger": 2002, "arcanist": 2003, "mystic": 2004,
             "vesper": 2010, "priest": 2011, "registrar": 2012, "banker": 2013, "merchant": 2014, "bess": 2015,
             "corwin": 2016, "pell": 2017, "veyra": 2018, "warden": 2019,
             "guildwarden": 2020, "quartermaster": 2021, "brannoch": 2022,
             # monsters on the humanoid body (2201+): they shared borrowed look 129/131 with NPCs, so no reskin
             "bandit": 2201, "captain": 2202, "archer": 2203, "sentinel": 2204,
             # Floor 1 bosses (approved via the art-count session): placed like the animals, so no people shift
             "gate_hound": 2205, "axe_lord": 2206, "axe_lord_blade": 2207,
             # the other gender of each class outfit (Jay, 2026-11-26: "Approve all")
             "vanguard_f": 2005, "ranger_f": 2006, "arcanist_m": 2007, "mystic_m": 2008,
             "watchguard": 2023, "dorrow": 2024, "smith": 2025, "alchemist": 2026, "runewright": 2027, "bix": 2028,
             "crossbowman": 2208, "hexer": 2209, "cutthroat": 2210,
             # animals redrawn in the wrong-animal cleanup (2300+): placed like the animals, so no people shift
             "crawler": 2301, "blightwasp": 2302, "ridgecat": 2303, "bull": 2304, "stonebull": 2305, "grazer": 2306,
             "strider": 2307, "old_tusk": 2311, "hollowfang": 2312, "briar_mother": 2313,
             "underkeeper": 2323, "vault_wraith": 2324,
             # Floor 1 ground elites (Jay, 2026-11-26). Look 119 (the Bristle Boar) now wears the quill boar; the
             # ember-crested boar, redrawn a little grander, is Old Bristleback.
             "moonhowl": 2330, "old_bristleback": 2331, "mossback": 2332, "blackthorn": 2333, "prism_shardling": 2334,
             "granite_warden": 2335,
             # AD4 rare roamers (Jay, 2026-11-27: "approved, put them in the game"): the toad and stag are placed like the
             # animals (2340+); the Paymaster is built on the bandit's body, so he takes the people's shift (2211)
             "goldback_toad": 2340, "pale_stag": 2341, "paymaster": 2211,
             # Floor 1 creatures that wore borrowed looks (art session; Jay, 2026-11-27: "approved, put them in the game").
             # Own numbers, never a reskin: their borrowed looks (19, 27, 31, 44, 74, 111, 119, 222, 274...) are shared.
             # The Bandit Lieutenant is on the bandit's body (people's shift); the Oathkeeper is placed like a boss.
             "bandit_lieutenant": 2212, "oathkeeper": 2213,
             "meadow_hare": 2342, "dapple_fawn": 2343, "thistle_hen": 2344, "acorn_squirrel": 2345, "nest_queen": 2346,
             "elder_sproutling": 2347, "mire_toad": 2348, "sluice_warden": 2349, "drain_matron": 2350, "bramblejaw": 2351,
             "wolf_companion": 2352,
             # the house cat of the first custom house set (art/HOUSE_SET.md; Q119): placed like the animals
             "house_cat": 2353,
             # the Stairwarden, the labyrinth's own guard (RV5; Jay, 2026-11-27: "Approved"): on the humanoid body, placed like
             # people (CANVAS_OFFSET, no AUTO_PLACE), so it takes the people's shift
             "stairwarden": 2214,
             # Floor 2's Pass boss and the four N6 looks (Jay, 2026-12-08: "everything in approval is approved except for
             # the outfit addons for the 4 vocational classes"): all AUTO_PLACE bodies, placed like the animals (2354+)
             "horn_brute": 2354, "chain_ghoul": 2355, "glasswing": 2356, "the_unfinished": 2357, "trap_mimic": 2358,
             # the Fell Pony, Floor 2's first mount, tacked (Jay, 2026-12-11, on the east frame: "yes on the pony. lets
             # give it a shot, animated it and import it and see how it looks in game"): art/studio/fell_pony_c, placed
             # like the animals. tools/gen_mounts.py points the Dun Fell Pony at this look.
             # 2359 was fell_pony_c. Jay, 2026-12-27: "scrap our horse, recolor the tibia horse". The Dun Fell Pony keeps look
             # 2359, but its pictures are now Tibia's horse in our dun (art/sketches/hl20_tibia_horse.py), local-only like
             # the creatures below (art/creatures/local_looks.json "dun_horse"; packed by tools/pack_local_look.py).
             # art/output/fell_pony_c and art/creatures/game/fell_pony_c.bmp.lzma are kept, unused.
             # PL4, Floor 1's rare creatures in four views with their walks (Jay: approve pl4c-undermother, pl4c-gloamthorn,
             # pl4c-frenzied-boar, pl4c-dimming-prism): built on the mole, blackthorn, boar and prism shardling, placed like the animals
             "frenzied_boar": 2360, "undermother": 2361, "gloamthorn": 2362, "dimming_prism": 2363,
             # Old Siltjaw, with its reeds swaying through the walk (Jay: approve pl4c-old-siltjaw-2)
             "old_siltjaw": 2364,
             # six creatures drawn by hand in the studio, four views and walks (PL4 and HL9; Jay, 2026-12-25), placed like the animals
             "ember_sprite": 2365, "vault_rat": 2366, "sunscale": 2367, "mesa_wyrmling": 2368, "fell_wether": 2369,
             "crowned_aurochs": 2370,
             # 2371 to 2378 are taken by the local-only creatures (art/creatures/local_looks.json); the 2379 is the Unrelieved Watchman, local-only too; the next free one is 2380
             # PL5, the NPCs of Floors 1 and 2 in our own looks (Jay: approve pl5-first-ten-npcs-round2): people, placed like people (the 8 px shift)
             "npc_ketta": 2029, "npc_hesta": 2030, "npc_tamsin": 2031, "npc_roan": 2032, "npc_osric": 2033,
             "npc_rhen": 2034, "npc_halsey": 2035, "npc_gimble": 2036, "npc_nell": 2037, "npc_maren": 2038,
             "npc_teodric": 2039, "npc_lysa": 2040, "npc_corwin_minstrel": 2041, "npc_wenna": 2042, "npc_ansel": 2043,
             "npc_quill": 2044, "npc_ferro": 2045, "npc_hobb": 2046, "npc_odo": 2047, "npc_orla": 2048,
             "npc_brisa": 2049, "npc_hollis": 2050, "npc_odila": 2051, "npc_cadoc": 2052, "npc_morwen": 2053,
             "npc_gethin": 2054, "npc_rhosyn": 2055, "npc_anwen": 2056, "npc_tavish": 2057, "npc_iwan": 2058,
             "hired_shieldbearer": 2215, "hired_mender": 2216, "hired_striker": 2217, "npc_tesk": 2059, "npc_lowen": 2060,
             "npc_nessa": 2061, "npc_garrow": 2062, "npc_wyn": 2063, "npc_bryce": 2064, "npc_petrin": 2065,
             "npc_doral": 2066, "npc_ysolde": 2067, "npc_reyne": 2068, "npc_marrow": 2069, "npc_dara": 2070,
             "npc_mirelle": 2071, "npc_tansy": 2072, "npc_aldous": 2073, "npc_bramwell": 2074, "npc_roswyn": 2075,
             "npc_odran": 2076, "npc_brannagh": 2077, "npc_corlo": 2078, "npc_isla": 2079, "npc_odell": 2080,
             "staff_cook_m": 2081, "staff_cook_f": 2082, "staff_doorkeeper_m": 2083, "staff_doorkeeper_f": 2084, "staff_bard_m": 2085,
             "staff_bard_f": 2086, "staff_gardener_m": 2087, "staff_gardener_f": 2088}


# approved corpses (art/CORPSE_RULES.md) -> the spare Tibia corpse chain they reskin in the client: four items
# (fresh 10 s, 300 s, 300 s, 60 s), shown as our steps 1_fresh, 1_fresh, 2_rot, 3_end. No Spirebound monster or map
# uses these chains; the server keeps their decay times and containers (items.xml), data/item_renames.json renames them.
CORPSE_ITEMS = {"corpse_sentinel": [13865, 13866, 13867, 13868],       # was "dead crawler"
                "corpse_underkeeper": [12340, 12337, 12338, 12339],    # was "dead midnight panther"
                "corpse_vault_wraith": [10430, 10431, 10432, 10433],   # was "dead terramite"
                "corpse_gate_hound": [9001, 9002, 9003, 9004],         # was "dead nightstalker"
                # Floor 2 (Jay, 2026-12-27: bodies and both rotting stages approved; drawn by art/sketches/hl9_*.py)
                "corpse_mesa_wyrmling": [4239, 4321, 4322, 4323],      # was "dead lizard templar"
                "corpse_sunscale": [5984, 4062, 4063, 4064]}           # was "dead dragon" (the dragon lord's)
CORPSE_STEPS = ["1_fresh", "2_rot", "3_end"]
CORPSE_OF_ITEM = [0, 0, 1, 2]

# our own map objects rendered with the creature pipeline -> (the view used, the spare Tibia items drawn with it).
# The Climbers' Monument (Jay, 2026-11-27: "deserves to be its own custom object"): Tibia's item 2028 is already
# named "monument" and stands nowhere else on our map. Installed before Jay's OK so he can judge it in the game.
OBJECT_ITEMS = {"monument": ("E", [2028])}


def cip_sheet(img: Image.Image) -> bytes:
    """One 384x384 sheet in the client's file format (same writer as art/effects/make_fx.py): a 32-byte header, then
    LZMA ("alone" form, with its end marker) holding a 32-bit bottom-up BMP (BITMAPV4 header, BGRA)."""
    px = np.asarray(img.convert("RGBA"), np.uint8)[::-1]
    bgra = px[..., [2, 1, 0, 3]].tobytes()
    dib = struct.pack("<IiiHHIIiiII", 108, SHEET, SHEET, 1, 32, 3, len(bgra), 3780, 3780, 0, 0)
    dib += struct.pack("<IIII", 0x00FF0000, 0x0000FF00, 0x000000FF, 0xFF000000) + b"BGRs" + bytes(36) + bytes(12)
    bmp = b"BM" + struct.pack("<IHHI", 14 + len(dib) + len(bgra), 0, 0, 14 + len(dib)) + dib + bgra
    comp = lzma.compress(bmp, format=lzma.FORMAT_ALONE,
                         filters=[{"id": lzma.FILTER_LZMA1, "dict_size": 1 << 25, "lc": 3, "lp": 0, "pb": 2}])
    size, vb = len(comp), bytearray()
    while True:
        b = size & 0x7F
        size >>= 7
        vb.append(b | (0x80 if size else 0))
        if not size:
            break
    head = bytes([0x70, 0x0A, 0xFA, 0x80, 0x24]) + bytes(vb)
    return bytes(32 - len(head)) + head + comp


def frame_order() -> list[str]:
    """standing N E S W, then for each walk step 1-8: N E S W"""
    return [f"{d}_0" for d in DIRS] + [f"{d}_{k}" for k in range(1, 9) for d in DIRS]


def main() -> None:
    global OUT
    approved = {l.strip() for l in (ROOT / "art" / "APPROVED.txt").read_text(encoding="utf-8").splitlines()
                if l.strip() and not l.startswith("#")}
    # a throw-away staging pack (art/npckit/install.py dryrun): SPIRE_SHEETS_STAGE names a JSON file
    # {"out": folder, "frames": folder holding <name>/frames and <name>/meta.json, "looks": {name: new look}}. Only
    # those looks are packed, into that folder, for a dry-run install into a copy of the client; never the real pack.
    stage = os.environ.get("SPIRE_SHEETS_STAGE")
    output = ROOT / "art" / "output"
    if stage:
        cfg = json.loads(Path(stage).read_text(encoding="utf-8"))
        OUT, output = Path(cfg["out"]), Path(cfg["frames"])
    OUT.mkdir(parents=True, exist_ok=True)
    manifest = []
    jobs = [(n, l, None) for n, l in CREATURES.items()] + [(n, [], look) for n, look in NEW_LOOKS.items()]
    if stage:
        jobs = [(n, [], look) for n, look in cfg["looks"].items()]
    for name, looks, new_look in jobs:
        if name not in approved and not stage:
            sys.exit(f"make_creature_sheets: {name} is not approved (art/APPROVED.txt)")
        frames = output / name / "frames"
        # addons (Jay, 2026-11-25: base, addon 1, addon 2): approved overlays from art/pipeline/addon_overlay.py.
        # Addon 2 only goes in with addon 1 (the client ties pattern row 1 to addon 1 and row 2 to addon 2).
        layers = [frames]
        for k in (1, 2):
            ov = ROOT / "art" / "output" / f"{name}_a{k}" / "overlay"
            if new_look and f"{name}_a{k}" in approved and len(layers) == k and ov.exists():
                layers.append(ov)
        # client order: for each frame group / step, every addon row (base, addon 1, addon 2), each N E S W
        # the riding pose (art/OUTFIT_RULES.md "Riding"): art/output/<name>/ride holds the frames the client draws while
        # the outfit is mounted (its second "pattern z"); an addon's are in art/output/<name>_a<k>/ride
        ride = new_look and (frames.parent / "ride").is_dir()
        poses = [layers] + ([[l.parent / "ride" for l in layers]] if ride else [])
        for l in (poses[1] if ride else []):
            if not l.is_dir():
                sys.exit(f"make_creature_sheets: {name} has a riding pose but {l} is missing")
        # client order: for each frame group / step, each pose (on foot, riding), every addon row, each N E S W
        order = [(layer, fid) for group in ([f"{d}_0" for d in DIRS],) + tuple([f"{d}_{k}" for d in DIRS] for k in range(1, 9))
                 for pose in poses for layer in pose for fid in group]
        sheets, boxes = [], []
        for k, (layer, fid) in enumerate(order):
            if k % 36 == 0:
                sheets.append(Image.new("RGBA", (SHEET, SHEET), (0, 0, 0, 0)))
            f = Image.open(layer / f"{fid}.png").convert("RGBA")
            assert f.size == (64, 64), f"{name} {fid}: {f.size}, want 64x64"
            sheets[-1].paste(f, ((k % 36 % 6) * 64, (k % 36 // 6) * 64))
            if layer == frames and fid.endswith("_0"):     # standing N E S W: the drawn area, like Tibia's own entries
                x0, y0, x1, y1 = f.getchannel("A").getbbox()
                boxes.append([x0, y0, x1 - x0, y1 - y0])
        files = [f"{name}.bmp.lzma"] + [f"{name}_{i + 1}.bmp.lzma" for i in range(1, len(sheets))]
        for file, img in zip(files, sheets):
            (OUT / file).write_bytes(cip_sheet(img))
        for old in OUT.glob(f"{name}_*.bmp.lzma"):          # sheets from an earlier, bigger layout
            if old.name not in files:
                old.unlink()
        entry = {"name": name, "file": files[0], "count": 36, "looks": looks}
        if len(files) > 1:
            entry.update({"files": files, "count": len(order)})
        if new_look:
            # people are drawn 8 px low-right on the canvas like Tibia's own outfits (CANVAS_OFFSET), and Tibia's
            # people carry an 8 px shift up-left in the client: the new look gets the same shift
            # ...but only figures placed like people (humanoid CANVAS_OFFSET 8, 8); AUTO_PLACE creatures such as the
            # Floor 1 bosses sit like the animals and get no shift, or they would stand 8 px off their tile
            meta = json.loads((output / name / "meta.json").read_text(encoding="utf-8"))
            shift = [0, 0] if meta.get("auto_place") is not None else [8, 8]   # older renders keep the offset in "canvas_offset"
            if ride:
                entry["mounted"] = True
            entry.update({"new_look": new_look, "shift": shift, "boxes": boxes, "addons": len(layers) - 1,
                          "size": max(max(b[2], b[3]) for b in boxes)})
        manifest.append(entry)
    for name, items in ({} if stage else CORPSE_ITEMS).items():   # corpses: one 3-sprite sheet each, items point into it
        if name not in approved:
            sys.exit(f"make_creature_sheets: {name} is not approved (art/APPROVED.txt)")
        sheet = Image.new("RGBA", (SHEET, SHEET), (0, 0, 0, 0))
        for k, step in enumerate(CORPSE_STEPS):
            f = Image.open(ROOT / "art" / "output" / name / "item" / f"{step}.png").convert("RGBA")
            assert f.size == (64, 64), f"{name} {step}: {f.size}, want 64x64"
            sheet.paste(f, (k * 64, 0))
        file = f"{name}.bmp.lzma"
        (OUT / file).write_bytes(cip_sheet(sheet))
        manifest.append({"name": name, "file": file, "count": len(CORPSE_STEPS), "looks": [],
                         "items": {str(i): CORPSE_OF_ITEM[k] for k, i in enumerate(items)}})
    for name, (view, items) in ({} if stage else OBJECT_ITEMS).items():   # objects: one 1-sprite sheet each
        sheet = Image.new("RGBA", (SHEET, SHEET), (0, 0, 0, 0))
        f = Image.open(ROOT / "art" / "output" / name / "frames" / f"{view}_0.png").convert("RGBA")
        assert f.size == (64, 64), f"{name}: {f.size}, want 64x64"
        sheet.paste(f, (0, 0))
        file = f"{name}.bmp.lzma"
        (OUT / file).write_bytes(cip_sheet(sheet))
        manifest.append({"name": name, "file": file, "count": 1, "looks": [], "items": {str(i): 0 for i in items}})
    (OUT / "creatures.json").write_text(json.dumps({
        "about": "Spirebound creature sprites (Blender pipeline, approved by Jay); made by tools/make_creature_sheets.py, "
                 "installed in the client by tools/install_effects.py in place of the listed placeholder looks",
        "creatures": manifest}, indent=1))
    print(f"make_creature_sheets: {len(manifest)} creature sheet(s): " + ", ".join(m["name"] for m in manifest))


if __name__ == "__main__":
    main()
