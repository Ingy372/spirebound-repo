#!/usr/bin/env python3
"""The Frostpelt Hunter's south, north and west views, with their live motion (roadmap SH5; his east is approved:
Jay, 2026-12-27, "approve"). Every pixel is ours: the model's own frames with a hand pass, as his east had.

  python art/shop/frostpelt_views.py   -> art/shop/out/frostpelt_views/{E,S,N,W}_0.png, {E,S,N,W}/f_NN.png,
                                           sheet.png, film_four.png

East is the approved picture, copied and not touched (its live loop too). What the hand pass does in the others:
  south  the model wore the wolf's head as a mask hung in front of him with his face beside it. Now the wolf's head
         lies on top of his own, pointing at us: two ears, two ice-blue eyes, a snout over his brow with a dark nose
         and two fangs; his face under it in the east face's skin, two eyes, a mouth;
  west   the head is the approved east head turned the other way (ears behind, snout over his brow, one ice eye,
         his profile under it with one eye);
  north  the model showed the wolf's eyes and his skin from behind. Now the back of the hood: two ears and fur;
  all    tufts of fur in blue-grey on the pelt, as in the east.
The live motion is the east's: icy light running down the pelt's edge, the hood's eyes swelling and fading (not
facing north, where no eye shows), one small breath at his mouth (south and west).
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SRC = ROOT / "art" / "output" / "shop_frostpelt_hunter" / "frames"
EAST = HERE / "out" / "frostpelt_hunter2" / "E_0.png"
EAST_LIVE = HERE / "out" / "frostpelt_hunter_live"
OUT = HERE / "out" / "frostpelt_views"
N = 8
P = {"K": (30, 20, 17, 255), "W": (246, 248, 251, 255), "w": (236, 241, 248, 255), "e": (227, 234, 244, 255), "c": (202, 211, 225, 255),
     "a": (163, 173, 191, 255), "g": (123, 134, 156, 255), "d": (84, 96, 122, 255), "I": (120, 220, 255, 255), "n": (14, 15, 23, 255),
     "F": (255, 255, 255, 255), "l": (226, 176, 140, 255), "m": (199, 137, 105, 255), "s": (150, 92, 70, 255), "E": (40, 24, 30, 255),
     "h": (56, 59, 77, 255), "_": (0, 0, 0, 0)}

# rows of letters from (x0, y0); "." leaves the pixel as the model has it, "_" empties it
SOUTH = (23, 24, ["...._K______K____",        # the wolf's head leans up and to the left, as he does facing east
                  "....KwK____KwK___",
                  "____KwcK__KcwK___",
                  "____KwwcKKcwwK_..",
                  "____KwwWWWWWWwcK.",
                  "____KwIhWWWWhIcK.",        # the hood's two ice eyes
                  "_____KeeWWWWWWcaK",
                  "______KecWnnWcaK.",        # its nose
                  "______KKaFccFaKK.",        # two fangs
                  "______KdKKKKKKdK.",        # the dark under the hood, over his brow
                  "______KwssmmssaK.",
                  "______KwmlllllaK.",
                  "______KwlEllElaK.",        # his eyes
                  "______KwmllllmaK.",
                  "______Kwwmssmwc..",        # his mouth
                  "_______Kwwmmwc...",
                  "_______KwwWWwc...",        # the ruff under his chin
                  "_______KwWWwac..."])
NORTH = (22, 23, ["..____K_____K____",        # the back of the wolf's pelt: one piece from the ears down over his shoulders,
                  "..___KwK___KwK___",        # plain white with one darker line down the middle (the wolf's spine), so it
                  "..___KwcK_KcwK___",        # cannot be read as a face
                  "..___KwwcKcwwK___",
                  "..__KwwwwawwwcK__",
                  "..__KwWWWaWWwcK__",
                  "..._KwWWWWaWWwcaK",
                  "..._KwWWWWaWWwcaK",
                  "...KwWWWWWaWWwcaK",
                  "...KwWWWWWWaWWcaK",
                  "...KewWWWWWaWwcagK",
                  "...KwecwWWWaWwcadK",       # no pinch at the neck: the hood runs on into the shoulders
                  "..............agd"])
SDX, SDY = 77, -2                                                 # and facing south
WDX, WDY = 75, -5                                                 # where the east weapon lands facing west: x -> WDX - x, y -> y + WDY
TUFT = ((0, 0, "a"), (1, 1, "a"), (2, 1, "c"), (-1, 1, "c"), (1, 2, "g"))
EDGE = {"S": lambda xx, yy: yy > 42, "N": lambda xx, yy: (yy > 36) & (yy < 58), "W": lambda xx, yy: (xx > 38) & (yy > 38)}
BREATH = {"S": [(-1, 1), (-2, 2), (-3, 2), (-3, 3), (-4, 4)], "W": [(-1, 0), (-2, -1), (-3, -1), (-4, -2), (-5, -3)]}
MOUTH = {"S": (31, 41), "W": (27, 40)}


def put(a, block):
    x0, y0, rows = block
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch != ".":
                a[y0 + j, x0 + i] = P[ch]


def tufts(a, keep_out):
    """Tufts of fur where the pelt is one flat white: a short shadow under a lock, as in the east."""
    pale = (a[..., 3] > 0) & (a[..., 0] > 195) & (a[..., 1] > 200) & (a[..., 2] > 215)
    done = []
    for y in range(6, 60, 4):
        for x in range(6 + (y // 4 % 2) * 3, 60, 6):
            if keep_out(x, y) or not pale[y - 1:y + 4, x - 2:x + 4].all():
                continue
            for dx, dy, ch in TUFT:
                a[y + dy, x + dx] = P[ch]
            done.append((x, y))
    grey = (a[..., 3] > 0) & (a[..., 0] > 150) & (a[..., 0] <= 195) & (a[..., 2] > a[..., 0])      # fur in shadow gets darker tufts
    for y in range(8, 60, 5):
        for x in range(8 + (y // 5 % 2) * 3, 60, 6):
            if keep_out(x, y) or not grey[y - 1:y + 4, x - 2:x + 4].all():
                continue
            for dx, dy, ch in ((0, 0, "g"), (1, 1, "g"), (2, 1, "c"), (-1, 1, "c"), (1, 2, "d")):
                a[y + dy, x + dx] = P[ch]
            done.append((x, y))
    return done


def south():
    a = np.array(Image.open(SRC / "S_0.png").convert("RGBA"))
    put(a, SOUTH)
    # the weapon is the approved east one (the same blade, binding and shaft), held out to his right in the hand that
    # held the model's long spear, which is gone
    a[50:64, 27:37] = 0
    e = np.array(Image.open(EAST).convert("RGBA"))
    brown = {(0x95, 0x67, 0x3d), (0x81, 0x57, 0x32), (0x5a, 0x39, 0x1f), (0x49, 0x2e, 0x19)}
    for y in range(42, 56):
        for x in range(44, 64):
            if e[y, x, 3] and ((x >= 53 and y <= 50) or tuple(int(q) for q in e[y, x][:3]) in brown):
                a[y + SDY, SDX - x] = e[y, x]
    for y in range(1, 63):                                          # an outline where the weapon and his arm stand over empty space
        for x in range(1, 38):
            if a[y, x, 3] == 0 and any(a[y + dy, x + dx, 3] and tuple(a[y + dy, x + dx][:3]) != P["K"][:3] for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0))):
                a[y, x] = P["K"]
    tufts(a, lambda x, y: y < 43 and x < 41)
    return a


BLADE = {(0xcb, 0xd3, 0xdf), (0xaa, 0xb3, 0xc4), (0x89, 0x94, 0xa9), (0x6c, 0x77, 0x8d), (0x53, 0x5c, 0x6f), (0x3b, 0x41, 0x52), (0x22, 0x26, 0x34)}
NP = dict(P, N=(0x34, 0x42, 0x62, 255), M=(0x24, 0x2e, 0x46, 255), D=(0x16, 0x1c, 0x2c, 255), B=(0x7a, 0x55, 0x34, 255), b=(0x5a, 0x3c, 0x24, 255),
          o=(0x30, 0x1e, 0x12, 255), T=(0x95, 0x67, 0x3d, 255), t=(0x5a, 0x39, 0x1f, 255), R=(0xdb, 0x3a, 0x3d, 255))


def north():
    """Drawn by hand on the proportions of Tibia's own north views (2026-12-27; the model's north frame hid the man
    under his pelt, and a second render with a shorter pelt still did not read): an upright back view, 28 wide and
    40 tall, then leaned up and to the left as every figure is. From behind a man reads by a head, shoulders wider
    than the head, an arm each side with a hand, and two legs; so the hood is the head, the fur mantle the
    shoulders, the pelt a strip down his spine narrower than his coat, and the spear stands in his right hand."""
    W_, H_ = 28, 40
    up = np.full((H_, W_), "_", dtype="<U1")

    def box(r0, r1, c0, c1, tone):
        for r in range(r0, r1 + 1):
            for c in range(c0, c1 + 1):
                up[r, c] = tone(r, c) if callable(tone) else tone

    navy = lambda r, c: "M" if c < 9 else "D"                                    # noqa: E731
    fur = lambda r, c: "W" if c < 9 else "w" if c < 13 else "c" if c < 17 else "a"                  # noqa: E731
    # legs and boots
    for c0 in (6, 14):
        box(32, 35, c0, c0 + 4, lambda r, c, c0=c0: "N" if c == c0 else "M" if c < c0 + 3 else "D")
        box(36, 36, c0 - 1, c0 + 5, lambda r, c, c0=c0: "w" if c < c0 + 2 else "c" if c < c0 + 4 else "a")       # the boots' fur tops
        box(37, 38, c0 - 1, c0 + 5, lambda r, c, c0=c0: "B" if c < c0 + 1 else "b")
        box(39, 39, c0 - 1, c0 + 5, "o")
    box(32, 35, 11, 13, "K")
    # the coat: its skirt, a fur hem, the belt
    box(17, 30, 5, 19, navy)
    box(26, 30, 4, 20, navy)
    for c in (7, 16):                                                # two folds in the skirt
        box(27, 30, c, c, "D")
    box(31, 32, 4, 20, lambda r, c: ("w" if c < 9 else "c" if c < 15 else "a") if r == 31 else ("c" if c < 9 else "a" if c < 15 else "g"))
    box(24, 24, 6, 18, "T")
    box(25, 25, 6, 18, "t")
    # the pelt down his spine, narrower than his coat, ending in the wolf's tail at his thighs
    for r in range(17, 31):
        hw = 5 if r < 20 else 4 if r < 24 else 3 if r < 27 else 2 if r < 30 else 1      # wide over his shoulders, as east and west show it
        box(r, r, 12 - hw, 12 + hw, lambda r, c: "W" if c < 9 else "w" if c < 11 else "g" if c == 12 else "c" if c < 15 else "a")
        up[r, 12 - hw - 1] = "D"
        up[r, 12 + hw + 1] = "K"                                     # its shadow on the coat
    box(31, 34, 11, 13, lambda r, c: "c" if c == 11 else "g" if c == 12 else "a")      # the tail hangs below the hem
    box(35, 35, 12, 12, "d")
    up[34, 11] = up[34, 13] = "d"
    for r, c in ((19, 10), (22, 14), (25, 10), (20, 15), (27, 11), (18, 8), (21, 9), (18, 16), (23, 8)):  # locks of fur
        up[r, c] = "g"
    # arms: the left hangs, the right is bent to the spear
    box(15, 23, 1, 4, lambda r, c: "N" if c < 4 else "M")
    box(15, 23, 5, 5, "K")
    box(24, 25, 0, 4, lambda r, c: "w" if c < 3 else "c")            # fur cuff
    box(26, 26, 1, 3, lambda r, c: "m" if c < 3 else "s")
    box(15, 20, 20, 23, lambda r, c: "N" if c < 22 else "M")
    box(15, 20, 19, 19, "K")
    box(21, 22, 20, 23, lambda r, c: "c" if c < 22 else "a")
    # the fur mantle over his shoulders, wider than the hood, ragged along its lower edge
    box(12, 12, 5, 19, fur)
    box(13, 16, 5, 19, fur)
    for c in range(5, 20):
        up[16, c] = "a" if c % 3 else "g"
        if c % 4 == 1:
            up[17, c] = "a"
    for r, c in ((14, 6), (15, 8), (14, 18), (15, 14)):
        up[r, c] = "a"
    # his own shoulders show either side of the mantle, in the coat's navy: a man's back, wider than the hood
    box(13, 14, 1, 4, lambda r, c: "_" if (r, c) == (13, 1) else "N")
    box(13, 14, 20, 23, lambda r, c: "_" if (r, c) == (13, 23) else "N" if c < 22 else "M")
    up[13, 2] = up[13, 3] = "c"                                      # a rim of light on the near shoulder
    # the hood: the back of the wolf's head, its ears, a darker line down the middle, its shadow on the mantle
    for r, (c0, c1) in {3: (9, 15), 4: (8, 16), 5: (7, 17), 6: (6, 18), 7: (6, 18), 8: (6, 18), 9: (6, 18), 10: (7, 17), 11: (8, 16), 12: (8, 16)}.items():
        box(r, r, c0, c1, lambda r, c: ("W" if c < 9 else "w" if c < 11 else "c" if c < 14 else "a" if c < 16 else "g") if r < 9 else ("c" if c < 10 else "a" if c < 14 else "g"))
        up[r, c1] = "g"
        if r > 5:
            up[r, c1 - 1] = "a" if r < 10 else "g"
    for c0, tip in ((6, 0), (14, 4)):                                # two pricked ears, leaning apart
        for r, cs in ((0, (tip,)), (1, (1, 2, 3) if tip else (0, 1, 2)), (2, (0, 1, 2, 3, 4)), (3, (0, 1, 2, 3, 4)), (4, (1, 2, 3))):
            for i in cs:
                up[r, c0 + i] = "W" if i < 2 else "e" if i < 4 else "a"
        for r, i in ((2, 2), (3, 2), (3, 1 if tip else 3), (4, 2)):  # the ear's dark hollow
            up[r, c0 + i] = "g"
        up[1, c0 + (3 if tip else 1)] = "a"
    for r, c in ((7, 5), (9, 5), (8, 19), (10, 18), (11, 7), (11, 17)):   # the ruff sticks out round the hood
        up[r, c] = "c" if c < 12 else "a"
    for r in range(4, 17):                                           # the wolf's dark back stripe, from the crown down to the tail
        up[r, 12] = "g" if r % 4 else "a"
        up[r, 11 if r % 2 else 13] = "a"
    for r in range(5, 11):                                           # rows of short fur
        for c in range(6 + r % 3, 19, 3):
            if up[r, c] in "Wwe":
                up[r, c] = "c"
    for r, c in ((6, 9), (8, 15), (9, 8), (5, 14), (10, 11)):
        up[r, c] = "c" if c < 12 else "a"
    box(12, 12, 7, 17, "g")
    box(13, 13, 8, 16, lambda r, c: "a" if c % 2 else "c")
    # the spear: the approved east one, stood upright in his right hand
    box(10, 31, 24, 24, "T")
    box(10, 31, 25, 25, "t")
    box(9, 10, 24, 25, "R")
    box(21, 23, 23, 25, lambda r, c: "l" if r == 21 and c < 25 else "m" if c < 25 else "s")       # his fist closed round the shaft
    # lean it: each row slides left the higher it is, about three pixels in every five
    a = np.zeros((64, 64, 4), np.uint8)
    X0, Y0, K_ = 37, 22, 0.62                                        # the lean of the approved east view
    sh = lambda r: int(round((H_ - 1 - max(r, 8)) * K_))             # noqa: E731  (the top of the hood is not leaned: a head stays round)
    for r in range(H_):
        for c in range(W_):
            if up[r, c] != "_":
                a[Y0 + r, X0 + c - sh(r)] = NP[up[r, c]]
    e = np.array(Image.open(EAST).convert("RGBA"))                   # the blade is the east view's own, turned to point up
    ys, xs = np.nonzero(np.array([[bool(e[y, x, 3]) and tuple(int(q) for q in e[y, x][:3]) in BLADE for x in range(64)] for y in range(64)]))
    blade = np.rot90(e[ys.min():ys.max() + 1, xs.min():xs.max() + 1], 1)
    keep = np.array([[tuple(int(q) for q in px[:3]) in BLADE and px[3] > 0 for px in row] for row in blade])
    bh, bw = keep.shape
    bx, by = X0 + 25 - sh(9) - bw // 2, Y0 + 9 - bh
    for j in range(bh):
        for i in range(bw):
            if keep[j, i]:
                a[by + j, bx + i] = blade[j, i]
    solid = a[..., 3] > 0                                            # the outline goes on last, round the whole figure
    out = np.zeros_like(solid)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        out |= np.roll(np.roll(solid, dy, 0), dx, 1)
    out[0], out[-1], out[:, 0], out[:, -1] = False, False, False, False
    a[out & ~solid] = P["K"]
    import holes                                                     # slivers shut in between shaft, arm and coat are shadow
    for patch in holes.enclosed(a):
        for x, y in patch:
            a[y, x] = P["K"]
    return a


def west():
    """The approved east head, turned the other way, on the model's west body."""
    a = np.array(Image.open(SRC / "W_0.png").convert("RGBA"))
    e = np.array(Image.open(EAST).convert("RGBA"))
    a[26:39, :27] = 0                                               # the model's spear, held at head height on his far side
    a[26:37, 27:41] = 0                                             # the model's head (a dome and a strip of ice)
    a[37:42, 27:34] = 0                                             # and his face under it
    for y in range(26, 42):
        for x in (range(24, 46) if y < 36 else range(24, 42) if y == 36 else range(34, 41)):   # the head, then the face under it
            if e[y, x, 3]:
                a[y, 67 - x] = e[y, x]
    tufts(a, lambda x, y: y < 42 and x < 44)
    a[43, 28] = P["K"]                                              # one empty pixel shut in between chin and arm
    # the weapon is the approved east one (the same blade, binding and shaft), turned the other way and held at chest
    # height in his near hand, clear of the head
    brown = {(0x95, 0x67, 0x3d), (0x81, 0x57, 0x32), (0x5a, 0x39, 0x1f), (0x49, 0x2e, 0x19)}
    hand = {(0xc7, 0x89, 0x69), (0xd8, 0xa2, 0x82), (0x72, 0x43, 0x33)}
    for y in range(42, 56):
        for x in range(36, 64):
            c = tuple(int(q) for q in e[y, x][:3])
            if not e[y, x, 3]:
                continue
            blade = x >= 53 and y <= 50
            if blade or c in brown or (c in hand and 43 <= x <= 47 and 49 <= y <= 51):
                a[y + WDY, WDX - x] = e[y, x]
    for y in range(1, 63):                                          # an outline round the weapon where it stands over empty space
        for x in range(1, 30):
            if a[y, x, 3] == 0 and any(a[y + dy, x + dx, 3] and tuple(a[y + dy, x + dx][:3]) != P["K"][:3] for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0))):
                if y < 50:
                    a[y, x] = P["K"]
    return a


def live(base, v):
    r, g, b = (base[..., i].astype(int) for i in range(3))
    solid = base[..., 3] > 0
    yy, xx = np.indices(base.shape[:2])
    ice = solid & (r < 160) & (g > 190) & (b > 230)               # the wolf hood's eyes
    dark = solid & (r + g + b < 150)
    pale = solid & (r > 190) & (g > 200) & (b > 215)
    near = np.zeros_like(solid)                                   # pale fur lying against the outline
    for dy, dx in ((0, -1), (1, 0), (1, -1), (0, 1)):
        near |= np.roll(np.roll(dark, -dy, 0), -dx, 1)
    edge = pale & near & EDGE[v](xx, yy)
    ICE = np.array([120, 220, 255])
    frames = []
    for f in range(N):
        a = base.copy()
        for y, x in zip(*np.nonzero(edge)):                       # icy light swells and fades along the pelt's edge, running down it
            t = 0.5 + 0.5 * math.sin(2 * math.pi * (f / N - (y - 38) / 26.0))
            a[y, x, :3] = (base[y, x, :3] * (1 - 0.85 * t) + ICE * 0.85 * t).astype(np.uint8)
        k = 0.5 + 0.5 * math.sin(2 * math.pi * f / N)             # and in the hood's eyes
        for y, x in zip(*np.nonzero(ice)):
            a[y, x, :3] = (np.array([40, 120, 200]) * (1 - k) + np.array([230, 250, 255]) * k).astype(np.uint8)
        if v in BREATH and 3 <= f <= 7:                           # one small breath at his mouth
            mx, my = MOUTH[v]
            dx, dy = BREATH[v][f - 3]
            if a[my + dy, mx + dx, 3] == 0:
                a[my + dy, mx + dx] = (236, 244, 252, 255) if f < 6 else (190, 206, 230, 255)
        frames.append(a)
    return frames


def main():
    sys.path.insert(0, str(HERE))
    import motion as M
    OUT.mkdir(parents=True, exist_ok=True)
    views = {"E": np.array(Image.open(EAST).convert("RGBA")), "S": south(), "N": north(), "W": west()}
    loops = {"E": [np.array(Image.open(p).convert("RGBA")) for p in sorted(EAST_LIVE.glob("f_*.png"))]}
    for v in "SNW":
        loops[v] = live(views[v], v)
    for v in "ESNW":
        Image.fromarray(views[v]).save(OUT / f"{v}_0.png")
        (OUT / v).mkdir(exist_ok=True)
        for i, fr in enumerate(loops[v]):
            Image.fromarray(fr).save(OUT / v / f"f_{i:02d}.png")
    four = []
    for f in range(N):
        row = np.zeros((64, 4 * 70, 4), np.uint8)
        for i, v in enumerate("ESNW"):
            row[:, i * 70:i * 70 + 64] = loops[v][f]
        four.append(row)
    M.film(four, OUT / "film_four.png", 130, z=3, title="The Frostpelt Hunter, live: east (approved), south, north, west")
    z = 5
    sh = Image.new("RGBA", (4 * (64 * z + 12) + 12, 24 + 64 + 12 + 64 * z + 12), M.GREY)
    dr = ImageDraw.Draw(sh)
    for i, v in enumerate("ESNW"):
        x = 12 + i * (64 * z + 12)
        im = Image.fromarray(views[v])
        dr.text((x, 6), {"E": "east (approved, untouched)", "S": "south", "N": "north", "W": "west"}[v] + ": game size, then large", fill=(20, 20, 20, 255))
        sh.alpha_composite(im, (x, 24))
        sh.alpha_composite(im.resize((64 * z, 64 * z), Image.NEAREST), (x, 24 + 64 + 12))
    sh.save(OUT / "sheet.png")
    print("wrote", OUT / "sheet.png")


if __name__ == "__main__":
    main()
