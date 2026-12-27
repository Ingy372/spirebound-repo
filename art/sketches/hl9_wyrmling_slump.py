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


def ramp_of(live, keep, n=6):
    """n tones of the living animal's own colours, dark to light, from the pixels keep() accepts"""
    cs = sorted({tuple(int(v) for v in p[:3]) for p in live.reshape(-1, 4) if p[3] and keep(p)},
                key=lambda c: c[0] * 3 + c[1] * 4 + c[2])
    return [cs[int(i * (len(cs) - 1) / (n - 1))] for i in range(n)]


def scaled(t, pts, widths, ramp, deep, low=0.45):
    """a body part with weight: five bands of the animal's own tones from the lit top down, rows of scales breaking
    each band, and a deep shadow along the underside where it lies on the ground"""
    for (x0, y0), (x1, y1), w0, w1 in zip(pts, pts[1:], widths, widths[1:]):
        n = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
        for k in range(n + 1):
            u = k / n
            cx, cy, w = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, w0 + (w1 - w0) * u
            for y in range(int(cy - w) - 1, int(cy + w) + 2):
                for x in range(int(cx - w) - 1, int(cx + w) + 2):
                    if not (0 <= x < 64 and 0 <= y < 64) or (x + .5 - cx) ** 2 + (y + .5 - cy) ** 2 > w * w:
                        continue
                    v = (y + .5 - cy) / w
                    if v > low + 0.25:
                        c = deep
                    else:
                        i = 5 if v < -0.7 else 4 if v < -0.4 else 3 if v < -0.05 else 2 if v < 0.25 else 1 if v < low else 0
                        if (x + 2 * (y // 2)) % 4 == 0 and (y % 2 == 0):       # a scale's shaded edge
                            i = max(0, i - 1)
                        elif (x + 2 * (y // 2)) % 4 == 2 and (y % 2 == 1) and i < 5 and v < 0:
                            i += 1                                               # and its lit middle, on the upper side only
                        c = ramp[i]
                    t[y, x] = (*c, 255)


def fallen():
    live = np.array(Image.open(LIVE).convert("RGBA"))
    a = np.zeros_like(live)
    px = lambda x, y: tuple(int(v) for v in live[y, x, :3])
    warm = lambda p: int(p[0]) > int(p[1]) * 1.6
    lum = lambda p: (int(p[0]) * 3 + int(p[1]) * 4 + int(p[2])) / 8
    TAN = ramp_of(live, lambda p: not warm(p) and 60 < lum(p) < 215)
    RED = ramp_of(live, lambda p: warm(p) and lum(p) > 50, 4)
    DEEP = tuple(int(c * .5) for c in TAN[0])
    FAR = [tuple(int(c * .62) for c in t) for t in TAN]
    PALE = px(21, 36)

    def put(layer):
        layer = inked(layer)
        m = layer[..., 3] > 0
        a[m] = layer[m]

    # ---- the tail, limp on the ground with its end curled, the pale tip last
    t = np.zeros_like(a)
    scaled(t, [(26, 54), (19, 57.5), (12, 58.2), (8, 54.5)], [4.6, 3.6, 2.7, 1.9], TAN, DEEP)
    for y in range(50, 57):
        for x in range(5, 11):
            if t[y, x, 3] and y < 56:
                t[y, x] = (*PALE, 255)
    put(t)
    # ---- the far legs in the dark under the belly
    t = np.zeros_like(a)
    scaled(t, [(31, 57), (33, 61), (36.5, 62)], [2.3, 2.0, 1.5], FAR, DEEP)
    scaled(t, [(24, 57), (22, 60.5)], [2.2, 1.7], FAR, DEEP)
    put(t)
    # ---- the trunk: a heavy body from hip to shoulder, sunk on the ground
    t = np.zeros_like(a)
    scaled(t, [(27, 53.8), (34, 52.2), (41, 53.0)], [7.3, 8.9, 8.0], TAN, DEEP)
    for bx in (27, 31, 35, 39):                                       # the living animal's dark bands across the back
        for y in range(43, 50):
            for x in (bx + (y - 43) // 3, bx + 1 + (y - 43) // 3):
                if t[y, x, 3]:
                    t[y, x] = (*TAN[1 if y < 47 else 0], 255)
    put(t)
    # ---- the frill, torn and crushed flat under the neck: a low ragged fan with a split in it, its ribs bent
    t = np.zeros_like(a)
    for y in range(64):
        for x in range(64):
            dx, dy = (x + .5 - 44.5) / 7.6, (y + .5 - 52.6) / 7.2
            r = dx * dx + dy * dy
            ragged = 1.0 - 0.22 * ((x * 7 + y * 13) % 5 == 0) - 0.12 * ((x + y) % 3 == 0)
            if r <= ragged and not (abs((x - 44) + (y - 50) * 0.7) < 0.8 and y < 54):      # the tear
                ang = int((np.arctan2(dy, dx) + np.pi) * 10 / np.pi)
                i = 0 if ang % 3 == 0 and r > .12 else 3 if y < 51 and r < .6 else 2 if y < 55 else 1
                t[y, x] = (*RED[i], 255)
    put(t)
    # ---- the head on the ground in front of the frill, the jaw fallen open
    t = np.zeros_like(a)
    for y in range(42, 54):
        for x in range(49, 63):
            if live[y, x, 3]:
                jaw = y >= 50 and x >= 52                              # the lower jaw: two rows lower at the snout
                t[y + 7 + (2 if jaw else 0), x - 1] = live[y, x]
    for x in range(52, 61):                                           # the mouth's dark inside, and the tongue
        for y in (57, 58):
            if not t[y, x, 3] or True:
                t[y, x] = (*(BLOOD[0] if y == 57 else (36, 4, 6)), 255)
    for x, y in ((58, 58), (59, 58), (60, 59), (61, 59)):
        t[y, x] = (196, 84, 84, 255)
    put(t)
    # ---- the near legs, buckled out along the ground, claws at their ends
    t = np.zeros_like(a)
    scaled(t, [(29, 57.5), (25, 61), (20.5, 62.3)], [2.9, 2.4, 1.7], TAN, DEEP, low=0.6)
    scaled(t, [(38, 57.5), (41, 61), (45.5, 62.3)], [2.8, 2.3, 1.7], TAN, DEEP, low=0.6)
    put(t)
    for x, y in ((18, 62), (18, 63), (19, 63), (47, 62), (47, 63), (46, 63)):
        a[y, x] = (238, 232, 214, 255)
    op = a[..., 3] > 0
    ink = (a[..., :3] == np.array(LINE)).all(-1) & op
    # ---- dead: the eye a dark hollow, not a closed curve
    for y in range(47, 60):
        for x in range(48, 62):
            p = a[y, x]
            if p[3] and int(p[0]) + int(p[1]) + int(p[2]) < 110 and not ink[y, x] and y < 56:
                a[y, x] = (*px(56, 47), 255)
    for x, y in ((54, 52), (55, 52), (54, 53), (55, 53)):
        a[y, x] = (*LINE, 255)
    a[52, 56] = (*TAN[1], 255)
    for y in range(47, 62):
        for x in range(48, 63):
            if a[y, x, 3] and min(int(v) for v in a[y, x, :3]) > 200:
                a[y, x] = (*TAN[4], 255)                              # no bright glint left on a dead head
    # ---- the wound: a long torn gash along the flank, dark inside with a wet red lip, blood running down from it
    for n in range(11):
        x, y = 23 + n, 47 + (n * 3) // 10 + (1 if n in (3, 7) else 0)
        a[y, x] = (*BLOOD[2], 255)
        a[y + 1, x] = (36, 4, 6, 255)
        a[y + 2, x] = (*BLOOD[0 if n % 3 else 1], 255)
        if n in (2, 5, 6, 9):
            for d in range(3, 6 + n % 3):
                if a[y + d, x, 3]:
                    a[y + d, x] = (*BLOOD[1 if d % 2 else 0], 255)
    for x, y, t in ((27, 62, 0), (28, 62, 1), (29, 63, 0), (30, 63, 1), (31, 63, 0), (28, 63, 0), (32, 63, 0),
                    (59, 61, 1), (60, 61, 0), (61, 62, 1), (62, 62, 0), (60, 62, 2), (59, 62, 0), (63, 62, 0), (58, 62, 0), (61, 63, 0), (60, 63, 0)):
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
