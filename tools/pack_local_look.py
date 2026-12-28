#!/usr/bin/env python3
"""Packs one local-only look (Q165, Q199: a figure drawn on Tibia's frames, whose pictures stay on Jay's PC) into the
local pack, .local/creatures/, which tools/install_effects.py reads after the committed pack. Nothing it writes is
committed; the look's number goes in art/creatures/local_looks.json by hand, with its stand-in.

  python tools/pack_local_look.py <name> <look number> --shift 0 0  N=<folder> E=<folder> S=<folder> W=<folder>

Each folder holds <D>_0.png (standing) and <D>_1.png to <D>_8.png (the walk), 64x64. One folder for all four
directions may be given as  ALL=<folder>.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import make_creature_sheets as M  # noqa: E402

PACK = ROOT / ".local" / "creatures"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("name")
    ap.add_argument("look", type=int)
    ap.add_argument("--shift", type=int, nargs=2, default=[0, 0])
    ap.add_argument("folders", nargs="+")
    a = ap.parse_args()
    where = dict(f.split("=", 1) for f in a.folders)
    if "ALL" in where:
        where = {d: where["ALL"] for d in M.DIRS}
    missing = [d for d in M.DIRS if d not in where]
    if missing:
        sys.exit(f"pack_local_look: no folder given for {missing}")
    committed = json.loads((M.OUT / "creatures.json").read_text(encoding="utf-8"))["creatures"]
    if any(c.get("new_look") == a.look for c in committed):
        sys.exit(f"pack_local_look: look {a.look} is in the committed pack; take it out of tools/make_creature_sheets.py first")
    order = [f"{d}_0" for d in M.DIRS] + [f"{d}_{k}" for k in range(1, 9) for d in M.DIRS]
    sheet = Image.new("RGBA", (M.SHEET, M.SHEET), (0, 0, 0, 0))
    boxes = []
    for k, fid in enumerate(order):
        f = Image.open(Path(where[fid[0]]) / f"{fid}.png").convert("RGBA")
        if f.size != (64, 64):
            sys.exit(f"pack_local_look: {fid} is {f.size}, want 64x64")
        sheet.paste(f, ((k % 6) * 64, (k // 6) * 64))
        if fid.endswith("_0"):
            x0, y0, x1, y1 = f.getchannel("A").getbbox()
            boxes.append([x0, y0, x1 - x0, y1 - y0])
    PACK.mkdir(parents=True, exist_ok=True)
    (PACK / f"{a.name}.bmp.lzma").write_bytes(M.cip_sheet(sheet))
    mf = PACK / "creatures.json"
    pack = json.loads(mf.read_text(encoding="utf-8")) if mf.exists() else {"creatures": []}
    entry = {"name": a.name, "file": f"{a.name}.bmp.lzma", "count": 36, "looks": [], "new_look": a.look, "shift": list(a.shift),
             "boxes": boxes, "addons": 0, "size": max(max(b[2], b[3]) for b in boxes)}
    clash = [c["name"] for c in pack["creatures"] if c.get("new_look") == a.look and c["name"] != a.name]
    if clash:
        sys.exit(f"pack_local_look: look {a.look} is already {clash} in the local pack")
    pack["creatures"] = [c for c in pack["creatures"] if c["name"] != a.name] + [entry]
    mf.write_bytes((json.dumps(pack, indent=1) + "\n").encode("utf-8"))
    print(f"packed {a.name} as look {a.look} into the local pack: 36 frames, shift {a.shift}, size {entry['size']}")


if __name__ == "__main__":
    main()
