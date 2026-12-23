#!/usr/bin/env python3
"""Pack our own missiles (the thing that flies from caster to target) for the game.

  python art/effects/pack_missiles.py [pictures_folder] [game_folder]

pictures_folder (default art/effects/missiles/) holds one folder per missile, named <number>_<name> (101_lance_arrow),
with nine 32x32 PNGs whose names sort in the client's order: north-west, north, north-east, west, centre, east,
south-west, south, south-east (0_nw.png ... 8_se.png, as art/effects/hand/handfx.py stages them).
Writes <game_folder>/missiles.json and missiles_<n>.bmp.lzma (default art/effects/game/), which
tools/install_effects.py puts into the client and registers with the server. Numbers start at 101 (Tibia's own end
at 62); the names are SpireMissile in server/data-spirebound/lib/spirebound/spells.lua.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import make_fx  # noqa: E402  (the client's sheet format lives there)

PER_SHEET = (make_fx.SHEET // 32) ** 2          # 144 pictures of 32x32 to a sheet


def pack(src: Path, game: Path) -> list:
    game.mkdir(parents=True, exist_ok=True)
    for old in game.glob("missiles_*.bmp.lzma"):
        old.unlink()
    pictures, table = [], []
    for d in sorted(p for p in src.iterdir() if p.is_dir()) if src.exists() else []:
        m = re.fullmatch(r"(\d+)_(\w+)", d.name)
        if not m:
            raise SystemExit(f"{d}: a missile folder is named <number>_<name>")
        mid, name = int(m.group(1)), m.group(2)
        if mid < 101:
            raise SystemExit(f"{d.name}: our missiles start at 101 (Tibia's own end at 62)")
        nine = [Image.open(f).convert("RGBA") for f in sorted(d.glob("*.png"))]
        if len(nine) != 9 or any(f.size != (32, 32) for f in nine):
            raise SystemExit(f"{d.name}: nine 32x32 pictures wanted (one per direction), found {len(nine)}")
        soft = any(set(f.getchannel("A").tobytes()) - {0, 255} for f in nine)
        if soft:
            raise SystemExit(f"{d.name}: see-through pixels; a missile is drawn solid")
        boxes = []
        for f in nine:
            b = f.getbbox() or (0, 0, 32, 32)
            boxes.append([b[0], b[1], b[2] - b[0], b[3] - b[1]])
        table.append({"name": name, "id": mid, "first": len(pictures), "boxes": boxes})
        pictures += nine
    sheets = []
    cols = make_fx.SHEET // 32
    for s0 in range(0, len(pictures), PER_SHEET):
        img = Image.new("RGBA", (make_fx.SHEET, make_fx.SHEET), (0, 0, 0, 0))
        for k, f in enumerate(pictures[s0:s0 + PER_SHEET]):
            img.paste(f, ((k % cols) * 32, (k // cols) * 32))
        fname = f"missiles_{len(sheets)}.bmp.lzma"
        (game / fname).write_bytes(make_fx.cip_sheet(img))
        sheets.append({"file": fname, "count": min(PER_SHEET, len(pictures) - s0)})
    path = game / "missiles.json"
    if table:
        path.write_text(json.dumps({"about": "Spirebound missiles, packed by art/effects/pack_missiles.py; installed by "
                                             "tools/install_effects.py", "sheets": sheets, "missiles": table}, indent=1) + "\n")
    elif path.exists():
        path.unlink()
    print(f"packed {len(table)} missile(s), {len(pictures)} pictures, into {len(sheets)} sheet(s) in {game}")
    return table


if __name__ == "__main__":
    a = sys.argv[1:]
    pack(Path(a[0]) if a else HERE / "missiles", Path(a[1]) if len(a) > 1 else make_fx.GAME)
