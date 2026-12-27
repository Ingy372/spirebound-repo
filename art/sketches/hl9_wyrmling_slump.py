"""The Mesa Wyrmling's body, third try (Jay, 2026-12-27: "corpse art needs to be compared to tibia corpse art. this
isnt close"). The row of Tibia corpses laid out first: the dragon hatchlings (items 269, 270, 909), the wyvern
(6302), the draptor (12329) and the dragonling (16144). What they share: the animal lies slumped on its belly or
side, not on its back; it faces left; the legs buckle under it with the claws along the bottom; head and tail lie on
the ground; the colours are the living animal's; the blood is a few dark gashes on the flank and a little by the
head, never a pool the size of the body. Ours is drawn that way from the approved living Wyrmling's own pixels:
trunk sunk to the ground, frill fallen in, head down, tail limp, legs splayed, eye shut.

    python art/sketches/hl9_wyrmling_slump.py      -> .local/review/hl9/wyrmling_slump/{stage1.png,row.png}
(the row holds Tibia's sprites and stays local)"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
LIVE = ROOT / "art" / "output" / "mesa_wyrmling" / "frames" / "E_0.png"
OUT = ROOT / ".local" / "review" / "hl9" / "wyrmling_slump"
LINE = (24, 14, 8)
BLOOD = [(70, 6, 6), (120, 12, 10), (164, 26, 18)]
ROW = (269, 909, 6302, 12329, 16144)


def limb(a, pts, widths, tones):
    """a tapering limb through the points, lit on its upper side"""
    for (x0, y0), (x1, y1), w0, w1 in zip(pts, pts[1:], widths, widths[1:]):
        n = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
        for k in range(n + 1):
            t = k / n
            cx, cy, w = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, w0 + (w1 - w0) * t
            for y in range(int(cy - w), int(cy + w) + 2):
                for x in range(int(cx - w), int(cx + w) + 2):
                    if 0 <= x < 64 and 0 <= y < 64 and (x + .5 - cx) ** 2 + (y + .5 - cy) ** 2 <= w * w:
                        a[y, x] = (*(tones[2] if y + .5 < cy - w * .3 else tones[0] if y + .5 > cy + w * .45 else tones[1]), 255)


def inked(layer):
    """a part with its own dark line round it, as the living sprite's parts have"""
    op = layer[..., 3] > 0
    out = layer.copy()
    for y in range(64):
        for x in range(64):
            if op[y, x] and any(not (0 <= y + dy < 64 and 0 <= x + dx < 64) or not op[y + dy, x + dx]
                                for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0))):
                out[y, x] = (*LINE, 255)
    return out


def fallen():
    live = np.array(Image.open(LIVE).convert("RGBA"))
    a = np.zeros_like(live)
    px = lambda x, y: tuple(int(v) for v in live[y, x, :3])
    TAN = [px(41, 50), px(31, 46), px(27, 46)]          # the trunk's shade, coat and light
    PALE = [px(22, 49), px(20, 44), px(21, 36)]         # the tail's
    DARK = [tuple(int(c * .72) for c in t) for t in TAN]

    def put(layer):
        layer = inked(layer)
        m = layer[..., 3] > 0
        a[m] = layer[m]

    # ---- the tail, limp on the ground behind it with its end curled, the pale tip last
    t = np.zeros_like(a)
    limb(t, [(27, 53), (20, 57.5), (13, 58), (9, 54.5)], [4.0, 3.2, 2.5, 1.8], TAN)
    limb(t, [(10, 56), (8.5, 53)], [2.0, 1.7], PALE)
    put(t)
    # ---- the far legs, lying out from under the belly
    t = np.zeros_like(a)
    limb(t, [(31, 57), (33, 61), (36, 62)], [2.2, 1.9, 1.5], DARK)
    put(t)
    # ---- the trunk on its side, drawn new: one rounded body from hip to shoulder, the belly on the ground, lit
    # from above, with the living animal's dark bands across its back
    t = np.zeros_like(a)
    limb(t, [(27, 55.5), (33, 54.3), (40, 54.6)], [5.4, 6.6, 6.2], TAN)
    BAND = px(33, 44)
    for bx in (28, 32, 36):
        for y in range(47, 53):
            for x in (bx + (y - 47) // 3, bx + 1 + (y - 47) // 3):
                if t[y, x, 3]:
                    t[y, x] = (*(DARK[1] if y < 50 else DARK[2]), 255)
    put(t)
    # ---- the frill, fallen open behind the head: a round red fan with its ribs, in the living frill's reds
    RED = [px(47, 52), px(44, 49), px(41, 45)]
    t = np.zeros_like(a)
    for y in range(64):
        for x in range(64):
            dx, dy = (x + .5 - 44.5) / 6.2, (y + .5 - 53.5) / 7.6
            r = dx * dx + dy * dy
            if r <= 1:
                rib = int((np.arctan2(dy, dx) + np.pi) * 9 / np.pi) % 3 == 0
                t[y, x] = (*(RED[0] if rib and r > .15 else RED[2] if y < 51 and r < .8 else RED[1]), 255)
    put(t)
    # ---- the head, dropped to the ground in front of the frill
    t = np.zeros_like(a)
    for y in range(42, 54):
        for x in range(49, 63):
            if live[y, x, 3]:
                t[y + 8, x - 1] = live[y, x]
    put(t)
    # ---- the near legs, lying forward along the ground in front of the belly, claws at their ends
    t = np.zeros_like(a)
    limb(t, [(29, 57.5), (25, 61), (20.5, 62.3)], [2.7, 2.3, 1.7], TAN)
    limb(t, [(37, 57.5), (40, 61), (44.5, 62.3)], [2.6, 2.2, 1.7], TAN)
    put(t)
    for x, y in ((18, 62), (18, 63), (19, 63), (46, 62), (46, 63), (45, 63)):
        a[y, x] = (238, 232, 214, 255)
    op = a[..., 3] > 0
    ink = (a[..., :3] == np.array(LINE)).all(-1) & op
    # ---- dead: the eye shut, two gashes on the flank, a little blood by the mouth
    for y in range(48, 62):
        for x in range(48, 62):
            p = a[y, x]
            if p[3] and int(p[0]) + int(p[1]) + int(p[2]) < 110 and not ink[y, x]:
                a[y, x] = (*px(56, 47), 255)                          # the open eye is painted out
    for x in range(53, 56):
        a[53, x] = (*LINE, 255)
    for n in range(4):
        a[52 + n, 29 + n] = (*BLOOD[1 if n % 2 else 0], 255)
        a[53 + n, 34 + n // 2] = (*BLOOD[0], 255)
    a[53, 30] = a[55, 32] = (*BLOOD[2], 255)
    for x, y, t in ((60, 61, 1), (61, 61, 0), (61, 62, 1), (62, 62, 0), (59, 62, 2), (60, 62, 1), (63, 61, 0), (58, 62, 0)):
        if 0 <= x < 64:
            a[y, x] = (*BLOOD[t], 255)
    return np.ascontiguousarray(a[:, ::-1]), live      # facing left, as Tibia's corpses do


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    f, live = fallen()
    Image.fromarray(f).save(OUT / "stage1.png")
    sys.path.insert(0, str(ROOT / "tools"))
    import maprender as M
    R = M.Renderer()
    cells = [("NEW: the Mesa Wyrmling's body", Image.fromarray(f))]
    for iid in ROW:
        s = R.sprite(iid, 0, 0, 0).convert("RGBA")
        c = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
        c.alpha_composite(s, (64 - s.width, 64 - s.height))
        cells.append((f"Tibia's item {iid}", c))
    cells.insert(3, cells.pop(0))                                     # ours in the middle of the row
    cells.append(("the Wyrmling alive", Image.fromarray(live)))
    Z = 5
    im = Image.new("RGBA", (12 + len(cells) * (64 * Z + 8), 150 + 64 * Z), (128, 128, 128, 255))
    d = ImageDraw.Draw(im)
    d.text((12, 6), "The Mesa Wyrmling's body in a row of Tibia's own bodies. Game size first, then enlarged.", fill=(255, 255, 255))
    for i, (label, c) in enumerate(cells):
        x = 12 + i * (64 * Z + 8)
        im.alpha_composite(c, (x, 26))
        d.text((x, 100), label, fill=(255, 255, 255))
        im.alpha_composite(c.resize((64 * Z, 64 * Z), Image.NEAREST), (x, 124))
    im.convert("RGB").save(OUT / "row.png")
    print(OUT / "row.png")


if __name__ == "__main__":
    main()
