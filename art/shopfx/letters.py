"""Writes the staged pieces (art/shopfx/stage, made by stage.py) as letter files in art/effects/hand, the form the
game's hand effects are installed from, and prints the rows for paints.HAND_ONLY.  python art/shopfx/letters.py"""
import json
import string
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
HAND = HERE.parent / "effects" / "hand"
FIRST = 553
ABOUT = {"fin_scythe": "the scythe finisher (Jay, 2026-12-28: approve)", "fin_anvil": "the falling anvil finisher (Jay, 2026-12-28: approve)",
         "aura_crystals": "the aura of snow crystals (Jay, 2026-12-28: approve), on the wearer's tile",
         "trail_flowers": "the flower footprints (Jay, 2026-12-28: approve)", "trail_molten": "the molten footprints (Jay, 2026-12-28: approve)",
         "trail_comet": "the comet's tail (Jay, 2026-12-28: approve)", "lvl_banners": "the level-up ring of banners (Jay, 2026-12-28: approve)"}

man = json.loads((HERE / "stage" / "manifest.json").read_text(encoding="utf8"))["pieces"]
eid = FIRST
for m in man:
    if "staging_id" not in m:
        continue
    name = m["name"]
    frames = [np.array(Image.open(f).convert("RGBA")) for f in sorted((HERE / "stage" / name).glob("frame_*.png"))]
    cols = sorted({tuple(int(v) for v in c) for a in frames for c in a[a[..., 3] > 0][:, :3]})
    key = {c: string.ascii_letters[i] for i, c in enumerate(cols)}
    base = next(k for k in ABOUT if name.startswith(k))
    out = [f"# {name}: {ABOUT[base]}; {m['where']}; drawn in art/shopfx, cut by art/shopfx/stage.py", "# picture",
           "# palette " + " ".join(f"{key[c]}={c[0]:02x}{c[1]:02x}{c[2]:02x}" for c in cols)]
    for i, a in enumerate(frames):
        out.append(f"# frame {i}")
        for y in range(64):
            out.append("".join(key[tuple(int(v) for v in a[y, x, :3])] if a[y, x, 3] else "." for x in range(64)))
    (HAND / f"{name}.txt").write_bytes(("\n".join(out) + "\n").encode("utf8"))
    print(f'    ("{name}", {eid}, {len(frames)}, {m["ms"]}, False),' + (f'  # tile {m["tile"][0]}, {m["tile"][1]}' if "tile" in m else ""))
    eid += 1
