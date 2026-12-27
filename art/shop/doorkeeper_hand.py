#!/usr/bin/env python3
"""The hand pass on the Doorkeeper's east sample (house staff, roadmap SH5), night of 2026-12-26. Every pixel is ours.

  python art/shop/doorkeeper_hand.py   art/output/shop_doorkeeper/frames/E_0.png -> art/shop/out/doorkeeper/E_0.png

The rendered face was lightest at the back of the head and dark at the front, with no eye (art/CLAUDE.md "East is not
south"). Now a profile facing east: grey hair behind, skin lightest at the front, one eye, a nose, a grey moustache.
The lantern on the staff was a plain brass knob; now it has a lit pane.
"""
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "art" / "output" / "shop_doorkeeper" / "frames" / "E_0.png"
DST = ROOT / "art" / "shop" / "out" / "doorkeeper"
P = {"K": (30, 20, 17, 255), "l": (232, 184, 148, 255), "m": (201, 141, 108, 255), "s": (150, 92, 70, 255), "E": (36, 22, 28, 255),
     "G": (196, 200, 210, 255), "g": (128, 132, 146, 255), "F": (255, 255, 255, 255), "f": (255, 236, 150, 255), "o": (240, 150, 40, 255)}
FACE = {  # x from 33; "." leaves the render
    33: ".Gmllm",
    34: "GGmlllK",
    35: "gGmlEllK",
    36: "gGmmllK",
    37: "gmmmGGK",
    38: ".smmlmK",
    39: "..smmK",
}
LAMP = {  # x from 32
    21: "..ff",
    22: ".fFFf",
    23: ".fFFo",
    24: "..fo",
}


def main():
    a = np.array(Image.open(SRC).convert("RGBA"))
    for rows, x0 in ((FACE, 33), (LAMP, 32)):
        for y, row in rows.items():
            for i, ch in enumerate(row):
                if ch != ".":
                    a[y, x0 + i] = P[ch]
    import sys
    sys.path.insert(0, str(Path(__file__).parent))
    import holes
    for comp in holes.enclosed(a):                                 # slivers of empty space shut in between the staff and his body
        for q in comp:
            x, y = q
            a[y, x] = P["K"]
    DST.mkdir(parents=True, exist_ok=True)
    im = Image.fromarray(a)
    im.save(DST / "E_0.png")
    z = 6
    sheet = Image.new("RGBA", (64 + 12 + 64 * z, 64 * z), (128, 128, 128, 255))
    sheet.alpha_composite(im, (4, 64 * z - 68))
    sheet.alpha_composite(im.resize((64 * z, 64 * z), Image.NEAREST), (76, 0))
    sheet.save(DST / "sheet.png")
    print(DST)


if __name__ == "__main__":
    main()
