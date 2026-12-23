#!/usr/bin/env python3
"""HL18 proposal (nothing installed): the robed riders' east standing frame with the skirt panel redrawn as a seated
leg under cloth. The approved head, arms and torso are untouched; only the flat block below the hip is replaced: a
thigh lying forward along the saddle, a knee, the robe falling from it and narrowing to a trimmed hem, a boot under it.

  python art/sketches/hl18_seated.py        # picture -> .local/review/hl18/seated_upright.png (local: Tibia beside it)
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent.parent
OUT = ROOT / "art" / "output"
K = (30, 20, 17)
PALS = {
    "arcanist": {"c": (141, 23, 29), "b": (111, 18, 24), "a": (82, 13, 19), "g": (238, 198, 87), "t": (181, 130, 27)},
    "mystic": {"c": (224, 217, 199), "b": (199, 191, 172), "a": (150, 140, 118), "g": (89, 165, 69), "t": (50, 84, 50)},
}
BOOT = {"x": (56, 33, 20), "y": (120, 76, 44), "w": (36, 20, 12)}
# rows on the rider's own canvas as the client draws it: {row: (first column, letters)}; K outline, c b a robe light to
# dark, g t trim, x y w boot
LAP = {35: (33, "KKKKKKKK"),
       36: (32, "KccccbbbcK"),
       37: (31, "KcbbbbbbbccK"),
       38: (31, "KbbbbabbbbccK"),
       39: (32, "KaabbabbbbbK"),
       40: (33, "KKaababbbcK"),
       41: (35, "KabaabbcK"),
       42: (36, "KbabbbcK"),
       43: (36, "KbabbbcK"),
       44: (37, "KabbbcK"),
       45: (37, "KgggggK"),
       46: (37, "KtgtgtK"),
       47: (38, "KKxyyK"),
       48: (39, "KxyyK"),
       49: (39, "KxyyyK"),
       50: (39, "KxxyywK"),
       51: (39, "KKKKKKK")}
RISE = 4                               # how far the head rises, in pixels
LEAN = 6                               # how far the head and shoulders come forward, in pixels
OLD_BOX = (31, 34, 46, 54)             # where the old panel and boot are, below and right of the hip


def seated(name):
    a = np.array(Image.open(OUT / name / "ride" / "E_0.png").convert("RGBA"))
    pal = {**PALS[name.replace("_m", "")], **BOOT, "K": K}
    x0, y0, x1, y1 = OLD_BOX
    keep = a.copy()
    a[y0:y1 + 1, x0:x1 + 1] = 0
    # the upper body sat up (the lead, 2026-12-23: "redraw the upper body upright"): the head and shoulders move
    # forward whole, so no approved head pixel is redrawn, and the waist below them closes the distance a column a
    # row, which stands the back up from about 45 degrees to about 60 over the hip. A first pass for the direction:
    # the waist rows are moved, not yet redrawn by hand.
    up = np.zeros_like(a)
    for yt in range(64 - RISE):
        if yt <= 29 - RISE:
            ys, k = yt + RISE, LEAN                         # the head and hood: whole, up and forward
        elif yt <= 39:
            ys = 30 + round((yt - (30 - RISE)) * 9 / (9 + RISE))    # the chest and waist drawn out to a longer back
            k = min(LEAN, round((39 - yt) * LEAN / (9 + RISE) + 0.4))
        else:
            ys, k = yt, 0
        up[yt, k:] = a[ys, :64 - k]
    a = up
    for y in range(34, 40):                                 # the torso's own pixels left of the hip line stay
        for x in range(x0, 33 - (y - 34) // 3):
            pass
    for y, (xs, row) in LAP.items():
        for i, ch in enumerate(row):
            a[y, xs + i] = (*pal[ch], 255)
    # the torso's lower edge where it met the old panel: put back what is not under the new lap
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if a[y, x, 3] == 0 and keep[y, x, 3] and x <= 32 and y <= 35:
                a[y, x] = keep[y, x]
    return Image.fromarray(a)


CUT = 97                               # the standing frame is kept down to the belt: pixels with x + y <= CUT
SHEAR_FROM, SHEAR = 40, 0.5            # below the chin each row steps half a pixel back: the back stands steeper
MOVE = (-6, -14)                       # the belt brought to the top of the lap


def upright(name):
    """The upper body upright (the lead, 2026-12-23): the outfit's own approved standing frame from the head to the
    belt (head, shoulders, chest and arms, pixel for pixel; no row stretched or invented), stood a little steeper by
    stepping its rows below the chin, and set on the seated lap. The old riding frame's squashed chest is not used."""
    s = np.array(Image.open(OUT / name / "frames" / "E_0.png").convert("RGBA"))
    a = np.zeros_like(s)
    for y in range(64):
        k = -round(max(0, y - SHEAR_FROM) * SHEAR)
        for x in range(64):
            if s[y, x, 3] and x + y <= CUT:
                X, Y = x + k + MOVE[0], y + MOVE[1]
                if 0 <= X < 64 and 0 <= Y < 64:
                    a[Y, X] = s[y, x]
    pal = {**PALS[name.replace("_m", "")], **BOOT, "K": K}
    for y, (xs, row) in LAP.items():
        for i, ch in enumerate(row):
            a[y, xs + i] = (*pal[ch], 255)
    return Image.fromarray(a)


def main():
    sys.path.insert(0, str(ROOT / "art" / "workbench"))
    import construct as C
    Z = 6
    pony = Image.open(OUT / "fell_pony_c" / "frames" / "E_0.png").convert("RGBA")
    cells = []
    for name in ("arcanist", "arcanist_m", "mystic", "mystic_m"):
        old = Image.open(OUT / name / "ride" / "E_0.png").convert("RGBA")
        cells.append((f"{name}: now", old))
        cells.append((f"{name}: upright", upright(name)))
    im = Image.new("RGBA", (len(cells) * 64 * Z // 2 + 64 * Z, 2 * (64 * Z + 20) + 10), (150, 150, 150, 255))
    d = ImageDraw.Draw(im)
    for i, (label, r) in enumerate(cells):
        c = Image.new("RGBA", (64, 64))
        c.alpha_composite(pony)
        c.alpha_composite(r)
        x, y = (i // 2) * 64 * Z, (i % 2) * (64 * Z + 20)
        im.alpha_composite(c.resize((64 * Z, 64 * Z), Image.Resampling.NEAREST), (x, y + 16))
        d.text((x + 4, y + 2), label, fill=(0, 0, 0))
    try:                                                    # Tibia's horse and mage rider beside them (local only)
        m, r = C.tibia_look(435), C.tibia_look(138, mounted=True)
        c = Image.new("RGBA", (64, 64))
        c.alpha_composite(Image.fromarray(m.frames["E"][0]).crop((0, 0, 64, 64)))
        c.alpha_composite(Image.fromarray(r.frames["E"][0]).crop((0, 0, 64, 64)))
        im.alpha_composite(c.resize((64 * Z, 64 * Z), Image.Resampling.NEAREST), (4 * 64 * Z, 16))
        d.text((4 * 64 * Z + 4, 2), "Tibia 435 + outfit 138 riding", fill=(0, 0, 0))
    except Exception as e:
        print("no Tibia reference:", e)
    out = ROOT / ".local" / "review" / "hl18"
    out.mkdir(parents=True, exist_ok=True)
    im.convert("RGB").save(out / "seated_upright.png")
    print(out / "seated_upright.png")


if __name__ == "__main__":
    main()
