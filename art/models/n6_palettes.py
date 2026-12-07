#!/usr/bin/env python3
"""Palettes for the N6 "money monsters" that still wore borrowed looks (2026-12-06): The Unfinished and Glasswing.

  python art/models/n6_palettes.py

Like art/models/f1_palettes.py: the anchors live here, so palette.json can always be rebuilt. It only ADDS its own
ramp sets; it never changes another creature's. Each colour is (dark, light, mid) turned into an 8-tone ramp.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

PIPE = Path(__file__).resolve().parent.parent / "pipeline"
sys.path.insert(0, str(PIPE))
from outfit_palette import ramp  # noqa: E402

PAL = {}
flat = lambda c: [list(c)] * 8   # noqa: E731

# ---------------------------------------------------------------- The Unfinished (the Sealed Cut's hidden boss)
# A half-carved stone giant: the finished half is pale dressed limestone (cool grey-white), the unfinished half raw
# rust-ochre quarry sandstone, the legs rough-hewn grey-tan blocks. Mason's marks and the eyes glow molten amber.
# Tibia's Stone Golem is grey-brown lumps; the Granite Warden is pink-grey granite with gold; the Ruin Sentinel cold grey.
CARVED = ((58, 56, 66), (246, 244, 232), (188, 184, 172))
RAW = ((48, 26, 20), (226, 164, 112), (156, 92, 58))
HEWN = ((26, 22, 24), (176, 158, 136), (98, 86, 78))
GLOW = ((130, 46, 8), (255, 244, 180), (250, 162, 40))
IRON = ((20, 22, 26), (176, 182, 192), (78, 82, 92))
PAL["the_unfinished"] = {
    "skin": ramp((30, 30, 42), (236, 234, 224), (150, 148, 144)),   # the helm: deep shadow
    "hand": ramp(*CARVED), "torso": ramp(*CARVED), "arm_b": ramp(*CARVED),
    "nose": ramp((90, 80, 72), (255, 248, 228), (210, 196, 170)),
    "brow": ramp((34, 30, 30), (150, 136, 118), (90, 80, 72)),
    "eye": ramp(*GLOW), "mark": ramp(*GLOW),
    "arm_a": ramp(*RAW), "rough": ramp(*RAW), "hair": ramp(*RAW),
    "strand": flat((40, 30, 24)), "seam": flat((44, 36, 34)),
    "leg_a": ramp(*HEWN), "leg_b": ramp(*HEWN),
    "boot_a": ramp((28, 22, 18), (176, 144, 104), (100, 78, 56)), "boot_b": ramp((28, 22, 18), (176, 144, 104), (100, 78, 56)),
    "sole": flat((18, 14, 12)),
    "cuff": ramp((40, 34, 32), (214, 200, 174), (140, 126, 106)),
    "belt": ramp((44, 32, 18), (222, 196, 136), (146, 114, 68)),      # the hoisting rope
    "buckle": ramp(*IRON), "tool": ramp(*IRON),
    "haft": ramp((44, 28, 16), (226, 190, 130), (150, 108, 62)),        # pale new timber: the prop
    "plate": ramp((34, 34, 46), (232, 230, 220), (150, 148, 142)),      # the dressed plates: strong light and shadow
    "rim": ramp((150, 150, 150), (255, 255, 250), (232, 232, 226)),     # pale edge highlights on the plates
    "torso": ramp((40, 38, 48), (214, 210, 198), (140, 136, 128)),
}

# ---------------------------------------------------------------- Glasswing (the oldest shardling, Shard Fields)
# The Field Shardling is pale blue, the Prism Shardling rainbow: Glasswing is sea-glass green and frost white, its two
# pairs of glass wings framed in dark teal leading like a church window, with a warm rose-gold heart glowing through.
SEA = ((24, 60, 58), (226, 255, 240), (110, 190, 170))
PAL["glasswing"] = {
    "core": ramp((150, 60, 50), (255, 246, 226), (255, 170, 120)),
    "glow": ramp((120, 70, 70), (255, 226, 200), (240, 160, 140)),
    "body": ramp((30, 52, 64), (244, 252, 255), (150, 196, 210)),
    "crown": ramp((30, 50, 64), (236, 248, 252), (128, 170, 186)),
    "wing": ramp(*SEA), "wing2": ramp((34, 72, 76), (214, 250, 242), (112, 184, 176)),
    "rim": ramp((8, 22, 26), (60, 110, 110), (24, 56, 60)),
    "vein": flat((10, 30, 34)),
    "edge": ramp((170, 220, 214), (255, 255, 255), (232, 255, 250)),   # the bright leading edge of each pane
    "glint": flat((255, 255, 255)),
    "claw": ramp((14, 30, 36), (130, 170, 176), (48, 84, 92)),         # beak and talons: dark teal crystal
    "tail": ramp((28, 48, 60), (232, 246, 255), (130, 176, 196)),
    "chip": ramp((120, 150, 160), (255, 255, 255), (220, 240, 245)),
    "eye": ramp((120, 40, 30), (255, 250, 230), (255, 190, 120)),
}


def main():
    path = PIPE / "palette.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    data["ramps"].update(PAL)
    path.write_bytes((json.dumps(data, indent=1) + "\n").encode("utf-8"))
    print("wrote", ", ".join(PAL), "into", path.name)


if __name__ == "__main__":
    main()
