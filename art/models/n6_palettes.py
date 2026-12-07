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


# ---------------------------------------------------------------- Trap Mimic (the Underkeep's chest that bites)
# Cold grey-green damp oak, verdigris copper bands, a black iron lock, a deep red maw, bone teeth, a purple tongue,
# acid-yellow eyes, dark chitin legs with pale claw tips, gold coins, dull green moss. (Tibia's chests: brown oak and gold.)
PAL["trap_mimic"] = {
    "box": ramp((22, 16, 12), (164, 136, 98), (92, 70, 48)),        # damp dark oak
    "plank": flat((16, 18, 16)),
    "band": ramp((14, 40, 36), (176, 232, 200), (62, 136, 114)),
    "rivet": ramp((30, 60, 52), (230, 255, 240), (120, 190, 160)),
    "lock": ramp((12, 12, 16), (150, 150, 160), (56, 56, 64)),
    "maw": ramp((26, 2, 8), (180, 46, 52), (96, 12, 22)),
    "lip": ramp((90, 30, 40), (250, 170, 170), (190, 90, 100)),
    "teeth": ramp((96, 88, 70), (255, 250, 228), (214, 204, 172)),
    "tongue": ramp((44, 10, 36), (236, 140, 206), (150, 52, 118)),
    "eye": ramp((110, 100, 0), (255, 255, 200), (240, 226, 40)),
    "leg_a": ramp((12, 10, 16), (150, 128, 140), (62, 50, 60)),
    "leg_b": ramp((10, 8, 14), (120, 102, 112), (48, 38, 46)),
    "claw": ramp((90, 80, 70), (246, 236, 214), (180, 166, 140)),
    "coin": ramp((120, 70, 10), (255, 244, 160), (240, 186, 40)),
    "moss": ramp((20, 28, 14), (150, 170, 100), (70, 92, 46)),
}


# ---------------------------------------------------------------- Chain Ghoul (the Underkeep's chained dead)
# Grey-violet corpse skin, paler belly and jaw, ghost-green eyes, lank grey-white hair, black iron chains and bands,
# old-bone spine knobs, teeth and claws. (Tibia's Ghoul is mud-brown and upright.)
CORPSE = ((8, 6, 14), (238, 230, 228), (112, 98, 122))       # lit side two steps lighter, deep shadow
IRONC = ((6, 6, 10), (240, 246, 255), (34, 36, 46))           # dark iron, one cold highlight per link: reads on the pale hide
PAL["chain_ghoul"] = {
    "body": ramp(*CORPSE), "head": ramp(*CORPSE),
    "belly": ramp((50, 44, 54), (226, 220, 220), (150, 142, 150)),
    "snout": ramp((44, 38, 50), (214, 206, 206), (134, 124, 136)),
    "nose": flat((20, 14, 22)),
    "ear": ramp((50, 50, 56), (226, 226, 220), (140, 140, 140)), "hair": ramp((50, 50, 56), (226, 226, 220), (140, 140, 140)),
    "eye": ramp((60, 200, 90), (246, 255, 230), (160, 255, 170)),   # the brightest thing on it
    "leg_near": ramp((40, 34, 50), (226, 218, 224), (150, 140, 158)), "leg_far": ramp((30, 26, 38), (186, 178, 188), (116, 108, 126)),
    "paw_near": ramp((44, 38, 52), (230, 222, 224), (156, 146, 160)), "paw_far": ramp((32, 28, 40), (190, 182, 190), (120, 112, 128)),
    "tail_base": ramp(*IRONC), "tail_tip": ramp(*IRONC),
    # set by hand: five near-black tones for the link body, then three light ones, so the lit top of every link is
    # one crisp light pixel instead of a mid-grey that reads as more dark leg (the lead, round 5)
    "chain": [[6, 6, 10], [12, 12, 18], [20, 21, 28], [30, 32, 40], [46, 48, 58], [170, 176, 190], [214, 220, 232],
              [244, 248, 255]],
    "iron": [[6, 6, 10], [12, 12, 18], [20, 21, 28], [30, 32, 40], [46, 48, 58], [170, 176, 190], [214, 220, 232],
             [244, 248, 255]],                                   # collar and manacles: the chain's highlight
    "bone": ramp((90, 84, 70), (246, 240, 218), (184, 176, 150)),
    "rib": ramp((110, 100, 86), (240, 232, 206), (190, 180, 152)),   # ribs showing through: pale bone ridges
    "claw": ramp((70, 64, 50), (236, 226, 196), (160, 150, 120)),
    "teeth": ramp((100, 92, 70), (255, 248, 222), (214, 204, 170)),
    "socket": flat((6, 4, 10)),                                   # black eye sockets and mouth
}


def main():
    path = PIPE / "palette.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    data["ramps"].update(PAL)
    path.write_bytes((json.dumps(data, indent=1) + "\n").encode("utf-8"))
    print("wrote", ", ".join(PAL), "into", path.name)


if __name__ == "__main__":
    main()
