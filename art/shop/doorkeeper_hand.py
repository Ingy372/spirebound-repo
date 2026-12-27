#!/usr/bin/env python3
"""The hand pass on the Doorkeeper's east sample (house staff, roadmap SH5), night of 2026-12-26. Every pixel is ours.

  python art/shop/doorkeeper_hand.py   art/output/shop_doorkeeper/frames/E_0.png -> art/shop/out/doorkeeper/E_0.png

The frames: `sh art/shop/render.sh doorkeeper` renders all four views with the staff; the east frames in art/output are
the ones rendered with DOORKEEPER_NO_STAFF=1 and copied over them (the other three views keep the rendered staff).

The rendered face was lightest at the back of the head and dark at the front, with no eye (art/CLAUDE.md "East is not
south"). Now a profile facing east: grey hair behind, skin lightest at the front, one eye, a nose, a grey moustache.
Second round (the lead: "the checks you skipped, the coat finished by hand, a brim or badge on the plain green dome,
and the staff in his hand instead of lying on his back"). Facing east an upright staff falls along the line of his own
body, because height runs up and to the left; so the body is rendered without it (DOORKEEPER_NO_STAFF=1) and the staff
is drawn here by hand, planted in front of him and gripped in his near fist, its lantern beside his head. The cap has
a peak over the brow; the coat has two brass buttons and folds in its skirt.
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
P.update({"b": (214, 170, 60, 255), "B": (252, 226, 130, 255), "n": (150, 108, 30, 255), "w": (176, 124, 74, 255), "d": (98, 62, 34, 255),
          "h": (20, 76, 46, 255), "H": (60, 150, 96, 255), "c": (28, 104, 62, 255), "D": (8, 34, 22, 255)})
LAMP = {  # x from 44: the lantern at the staff's head
    23: ".KKK.",
    24: "KbBbK",
    25: "KfFfK",
    26: "KfFoK",
    27: "KfoBK",
    28: "KnbnK",
    29: ".KKK.",
}
PEAK = {31: ".....hhK", 32: "......hhK", 33: ".......K"}                # x from 33: the cap's peak over his brow
COAT = [((42, 44), "B"), ((42, 45), "n"), ((43, 47), "B"), ((43, 48), "n"),                         # two brass buttons
        ((49, 56), "H"), ((50, 57), "H"), ((51, 58), "c"), ((50, 56), "D"), ((51, 57), "D"),        # a fold in the skirt
        ((52, 53), "H"), ((53, 54), "H"), ((54, 55), "c"), ((53, 53), "D"), ((54, 54), "D"),        # and another
        ((41, 43), "H"), ((42, 43), "c")]                                                          # light on the near shoulder seam


def main():
    a = np.array(Image.open(SRC).convert("RGBA"))
    hand = a[50:53, 43:48].copy()                                  # his fist, kept in front of the staff
    for y in range(30, 62):                                        # the staff: planted in front of him, upright on the screen
        for x, ch in ((45, "K"), (46, "w"), (47, "d"), (48, "K")):
            a[y, x] = P[ch]
    a[62, 46] = a[62, 47] = P["K"]
    keep = hand[..., 3] > 0
    a[50:53, 43:48][keep] = hand[keep]
    for (x, y), ch in COAT:
        if a[y, x, 3]:
            a[y, x] = P[ch]
    for rows, x0 in ((FACE, 33), (LAMP, 44), (PEAK, 33)):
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
