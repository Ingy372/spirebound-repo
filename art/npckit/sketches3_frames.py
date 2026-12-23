"""Round 3 sheets: per NPC, the Tibia look it wears today, our approved Watchguard, then options A, B, C (south and
east) at 3x with game size under, on plain grey; and an overview of all ten. Tibia sprites stay under .local/."""
import sys
import textwrap
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

KIT = Path(__file__).resolve().parent
WORK = KIT.parents[1] / ".local" / "review" / "pl5"   # frames, sheets and leg poses (local only)
ROOT = KIT.parents[1]
sys.path.insert(0, str(KIT))
sys.path.insert(0, str(ROOT / "art" / "workbench"))
import sketches  # noqa: E402
import construct as cs  # noqa: E402

FR, OUT = WORK / "frames", WORK / "sheets3"
OUT.mkdir(exist_ok=True)
GREY, WHITE, DIM = (128, 128, 128), (255, 255, 255), (220, 220, 220)
TIBIA = {"ketta": 139, "maren": 138, "hesta": 139, "tamsin": 137, "roan": 128, "osric": 129, "nell": 136, "rhen": 129,
         "halsey": 128, "gimble": 128}
_tib = {}


def frame(src, d):
    if src.startswith("tibia:"):
        n = int(src[6:])
        if n not in _tib:
            _tib[n] = cs.tibia_look(n)
        f = _tib[n].frames[d][0]
        return Image.fromarray(f[-64:, -64:])
    if src.startswith("ours:"):
        return Image.open(ROOT / "art" / "output" / src[5:] / "frames" / f"{d}_0.png").convert("RGBA")
    return Image.open(FR / src / f"{d}_0.png").convert("RGBA")


