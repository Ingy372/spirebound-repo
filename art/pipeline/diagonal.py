#!/usr/bin/env python3
"""DIAGONAL_VIEWS, after the hand touch-ups: rebuild north and south from the finished west and east frames.

    python art/pipeline/diagonal.py <name>        (render.sh runs it; does nothing unless the model asks for it)

Tibia's south sprite is its east sprite turned about the diagonal and north is west turned the same way, in every
frame (art/QUADRUPED_RULES.md "How Tibia builds a horse"). pixelize.py already writes the turned frames, but the
workbench touch-ups are applied after it, so a hand edit on an east or west frame would be missing from south and
north. Running this after `bench.py apply` carries every hand edit across: only east and west are ever edited.
"""
import json
import sys
from pathlib import Path

from PIL import Image

name = sys.argv[1]
out = Path(__file__).resolve().parent.parent / "output" / name
meta = json.loads((out / "meta.json").read_text())
if meta.get("diagonal_views"):
    n = meta["walk_frames"] + 1
    for d, src in (("S", "E"), ("N", "W")):
        for f in range(n):
            Image.open(out / "frames" / f"{src}_{f}.png").transpose(Image.Transpose.TRANSPOSE).save(out / "frames" / f"{d}_{f}.png")
    print(f"diagonal: {name} north and south rebuilt from the touched-up west and east frames")
