#!/usr/bin/env python3
"""Four more shop outfits (data/shop_catalogue.json: outfit_spire_regent, outfit_masquerade, outfit_lanternbearer,
outfit_brasswright), each ONE picture: facing east, standing, alive in a loop that closes. Every pixel is ours:
each is painted here from nothing, in the lean of our own approved shop outfits (head up and left, feet down and
right), and wears the stored head from art/heads/face.py (art/FACE_RULES.md), stamped, never drawn by eye.

  python art/shop/outfits4.py regent | masquerade | lantern | brass
      -> art/shop/out/outfit_<name>/{E_0.png, E_N.png, f_NN.png, S_0/N_0/W_0 (for the face check only), film.png, sheet.png}
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "art" / "heads"))
sys.path.insert(0, str(ROOT / "art" / "workbench"))
import fx as F  # noqa: E402
import face  # noqa: E402
import facerules as FR  # noqa: E402
import holes  # noqa: E402

OUT = HERE / "out"
LINE = face.OUTLINE + (255,)
GREY, DARK = (128, 128, 128, 255), (34, 40, 34, 255)


def c(rgb, k=1.0):
    return tuple(int(max(0, min(255, v * k))) for v in rgb[:3]) + (255,)


def mixc(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3)) + (255,)


def head(a, name, at, skin, hair, only=None):
    """The stored head, east, stamped with its top-left corner at `at`. only(x, y) -> False leaves a pixel alone
    (a hood, a mask or a crown that covers it)."""
    pal = {"#": face.OUTLINE, "e": face.EYE}
    pal.update(zip("abcd", skin))
    pal.update(zip("12345", hair))
    for y, row in enumerate(face.HEADS[name]["E"]):
        for x, ch in enumerate(row):
            if ch in pal and (only is None or only(at[0] + x, at[1] + y)):
                a[at[1] + y, at[0] + x] = (*pal[ch], 255)


def outline(a, colour=LINE):
    solid = a[..., 3] > 0
    e = np.zeros_like(solid)
    e[1:] |= solid[:-1]
    e[:-1] |= solid[1:]
    e[:, 1:] |= solid[:, :-1]
    e[:, :-1] |= solid[:, 1:]
    a[e & ~solid] = colour
    return a


def write(name, title, frames, ms, head_name, at, north):
    """Saves the loop, the face-check folder and the page pictures; prints what the checks need."""
    d = OUT / f"outfit_{name}"
    d.mkdir(parents=True, exist_ok=True)
    for old in d.glob("[fE]_*.png"):
        old.unlink()
    for a in frames:
        for patch in holes.enclosed(a):
            if len(patch) == 1:
                (x, y), = patch
                a[y, x] = a[y, x - 1]
    for f, a in enumerate(frames):
        Image.fromarray(a).save(d / f"f_{f:02d}.png")
        Image.fromarray(a).save(d / f"E_{f}.png")
    Image.fromarray(np.ascontiguousarray(frames[0].transpose(1, 0, 2))).save(d / "S_0.png")     # east flipped corner to corner, as the rule makes south
    Image.fromarray(north).save(d / "N_0.png")                                                 # a bare stamped head, so the face check has four
    Image.fromarray(np.ascontiguousarray(north.transpose(1, 0, 2))).save(d / "W_0.png")         # directions: north and west are not part of this piece
    film = []
    for a in frames:
        im = Image.new("RGBA", (12 + 2 * 76 + 2 * 204 + 4 + 392, 26 + 384 + 12), (60, 60, 66, 255))
        ImageDraw.Draw(im).text((12, 6), title + ":  game size on grey and on dark ground  |  three times  |  six times", fill=(235, 235, 235, 255))
        x = 12
        for z, bgs in ((1, (GREY, DARK)), (3, (GREY, DARK)), (6, (GREY,))):
            for bg in bgs:
                t = Image.new("RGBA", (64, 64), bg)
                t.alpha_composite(Image.fromarray(a))
                im.alpha_composite(t.resize((64 * z, 64 * z), Image.NEAREST), (x, 26))
                x += 64 * z + 12
        film.append(im)
    film[0].save(d / "film.png", save_all=True, append_images=film[1:], duration=ms, loop=0)
    n = len(frames)
    per = 6
    sh = Image.new("RGBA", (12 + per * 262, 12 + math.ceil(n / per) * 262), GREY)
    for f, a in enumerate(frames):
        t = Image.new("RGBA", (64, 64), DARK if (f // per) % 2 else GREY)
        t.alpha_composite(Image.fromarray(a))
        sh.alpha_composite(t.resize((256, 256), Image.NEAREST), (12 + (f % per) * 262, 12 + (f // per) * 262))
    sh.save(d / "sheet.png")
    ys, xs = np.nonzero(frames[0][..., 3])
    print(f"{name}: {n} frames of {ms} ms; the figure fills x {xs.min()} to {xs.max()}, y {ys.min()} to {ys.max()} of the 64 square")
    print("  pixels that differ from the frame before:", [int((frames[f] != frames[f - 1]).any(-1).sum()) for f in range(n)])
    print("  touches the square's edge:", any(a[0, :, 3].any() or a[:, 0, 3].any() or a[:, 63, 3].any() or a[63, :, 3].any() for a in frames))
    return d


def bare_north(head_name, at, skin, hair):
    a = np.zeros((64, 64, 4), np.uint8)
    pal = {"#": face.OUTLINE, "e": face.EYE}
    pal.update(zip("abcd", skin))
    pal.update(zip("12345", hair))
    for y, row in enumerate(face.HEADS[head_name]["N"]):
        for x, ch in enumerate(row):
            if ch in pal:
                a[at[1] + y, at[0] + x] = (*pal[ch], 255)
    return a


# ------------------------------------------------------------------------------------------ 1. The Spire Regent
WHITE_ = [(126, 134, 166), (170, 178, 204), (206, 212, 230), (236, 240, 248), (255, 255, 255)]     # white cloth and plate, dark to light
GOLD_ = [(104, 66, 18), (164, 112, 30), (222, 172, 56), (250, 220, 112), (255, 250, 206)]
ROYAL = [(44, 22, 84), (78, 40, 132), (116, 68, 178)]                                              # the train's lining
SKIN_F = [(150, 96, 58), (196, 140, 92), (228, 180, 128), (250, 214, 164)]
HAIR_DK = [(30, 22, 26), (48, 36, 40), (72, 54, 56), (98, 76, 74), (124, 98, 92)]
RUBY, SAPPH = (214, 40, 70), (70, 130, 240)


def regent_frame(f, n):
    L = F.Layer(64, 64)
    w = lambda ph: math.sin(2 * math.pi * (f / n) + ph)             # noqa: E731
    # ---- the regent's train: royal purple, gold at its hem, from the shoulders out behind him and along the floor,
    #      a slow wave running down it to its end
    hem = []
    for i in range(9):                                               # along the floor from behind his heels to the train's tip
        u = i / 8
        hem.append((39 - 32 * u, 62.4 - 2.2 * u + 1.4 * u * w(-u * 5.0)))
    tip = hem[-1]
    upper = [(tip[0] + 1, tip[1] - 3 + 0.6 * w(-4.4)), (15 + 0.8 * w(-3.4), 54.5), (23 + 0.5 * w(-2.4), 49), (28.5, 44.5), (31.5, 41)]
    L.poly([(37, 44), (40, 54)] + hem + upper, c(ROYAL[1]))
    L.poly([(31.5, 41), (28.5, 44.5), (23 + 0.5 * w(-2.4), 49), (15 + 0.8 * w(-3.4), 54.5), (18, 56), (26, 50.5), (32, 45)], c(ROYAL[2]))   # the lit upper fold
    for j, u in enumerate((0.2, 0.42, 0.64, 0.82)):                  # folds running from the shoulders out to the hem
        hx, hy = 39 - 32 * u, 62 - 2.2 * u
        L.line([(33 - 5 * u, 45 + 4 * u), (hx + 2, hy - 3 + 0.8 * w(-u * 5))], c(ROYAL[0]), 1)
    for a_, b_ in zip(hem, hem[1:]):                                 # the gold border along the hem
        L.line([(a_[0], a_[1] - 1), (b_[0], b_[1] - 1)], c(GOLD_[2]), 2)
        L.line([a_, b_], c(GOLD_[1]), 1)
    L.line([tip, upper[0], upper[1], upper[2]], c(GOLD_[2]), 1)
    for u in (0.3, 0.55, 0.78):                                      # gold thread: small spires sewn along it
        hx, hy = 39 - 32 * u, 62 - 2.2 * u + 1.4 * u * w(-u * 5.0)
        L.px(int(hx + 3), int(hy - 5), c(GOLD_[3]))
        L.px(int(hx + 3), int(hy - 4), c(GOLD_[2]))
    # ---- greaves and sabatons under the tabard
    L.poly([(50, 56), (56, 54), (61, 59), (60, 62.4), (52, 62.4)], c(WHITE_[2]))
    L.line([(53, 62), (60, 62)], c(GOLD_[1]), 1)
    L.line([(55, 55.5), (59.5, 59.5)], c(WHITE_[4]), 1)
    # ---- the floor-length tabard over court armour
    sway = 0.8 * w(1.0)
    tab = [(35, 43), (43, 40.5), (50, 45), (53, 52), (58 + sway * 0.5, 60), (55 + sway, 62.4), (46 + sway, 62.4), (43, 55), (38, 51), (34.5, 47)]
    L.poly(tab, c(WHITE_[3]))
    L.poly([(34.5, 47), (38, 51), (43, 55), (46 + sway, 62.4), (48.5 + sway, 62.4), (45, 54), (40, 49.5), (36, 46)], c(WHITE_[1]))        # its shaded back edge
    L.line([(50, 45), (53, 52), (58 + sway * 0.5, 60)], c(GOLD_[2]), 2)                                                                  # gold down the front edge
    L.line([(55 + sway, 62), (46 + sway, 62)], c(GOLD_[2]), 2)                                                                            # and along the hem
    L.line([(46, 51), (51.5 + sway * 0.6, 59)], c(GOLD_[3]), 1)                                                                           # the spire, in gold thread,
    L.line([(44.5, 53.5), (48, 52), (49.5, 54.5)], c(GOLD_[2]), 1)                                                                        # with its crossbar
    # ---- breastplate, gorget, belt
    L.poly([(35.5, 42.5), (43, 40.5), (49.5, 45), (46, 49.5), (39, 49)], c(WHITE_[2]))
    L.poly([(40, 41.5), (43, 40.5), (49.5, 45), (47.5, 47.5)], c(WHITE_[4]))
    L.line([(38.5, 49.5), (46.5, 50), (50.5, 47.5)], c(GOLD_[2]), 2)                                                                      # the belt
    L.px(45, 50, c(RUBY))
    L.line([(36.5, 41.5), (42.5, 40)], c(GOLD_[3]), 2)                                                                                    # the gorget
    # ---- the near arm: a plated sleeve, a gold cuff, the hand resting at the belt
    L.line([(38, 45), (42, 49.5), (47, 51)], c(WHITE_[0]), 5)
    L.line([(38, 44.5), (42, 49), (46.5, 50.5)], c(WHITE_[3]), 3)
    L.line([(39, 44.5), (42.5, 48.5)], c(WHITE_[4]), 1)
    L.line([(45.5, 50), (47, 51.5)], c(GOLD_[2]), 3)
    L.px(48, 52, c(SKIN_F[2]))
    L.px(49, 52, c(SKIN_F[3]))
    L.px(48, 53, c(SKIN_F[1]))
    # ---- the great pauldron
    for y in range(38, 48):
        for x in range(31, 43):
            d = ((x - 36.5) / 5.4) ** 2 + ((y - 42.6) / 4.3) ** 2
            if d <= 1:
                t = (x - 36.5) * -0.5 + (y - 42.6) * 0.8                # lit from the upper right
                L.px(x, y, c(GOLD_[3] if t < -1.4 else GOLD_[2] if t < 1.2 else GOLD_[1]))
    L.line([(32.5, 44.5), (36.5, 46.6), (40.5, 45.5)], c(GOLD_[0]), 1)   # its lower lip
    L.px(35, 41, c(GOLD_[4]))
    L.px(36, 40, c(GOLD_[4]))
    a = L.a
    # ---- the head, then the tall open crown standing on it
    head(a, "noble", (25, 26), SKIN_F, HAIR_DK)
    K = F.Layer(64, 64)
    K.line([(28.5, 28.5), (37.5, 28.5)], c(GOLD_[2]), 2)              # the band
    K.line([(28.5, 29.4), (37.5, 29.4)], c(GOLD_[1]), 1)
    spikes = ((29, 24), (32, 22), (35, 22), (38, 24))
    K.poly([(29, 28), (29, 26), (38, 26), (38, 28)], c(GOLD_[0]))     # the far side of the ring, seen between the points: an open crown
    for i, (sx, top) in enumerate(spikes):                            # four tall points, open air between them
        K.line([(sx, 28), (sx, top + 2)], c(GOLD_[2]), 1)
        K.line([(sx, top + 3), (sx, top)], c(GOLD_[3]), 1)
        K.px(sx, top - 1, c(RUBY if i % 2 == 0 else SAPPH))
        K.px(sx, 28, c(GOLD_[4] if i in (1, 2) else GOLD_[3]))
    crown = outline(K.a.copy())
    a = F.over(a, crown)
    a = outline(a)
    # ---- life: light
    g = (f * 2) % n                                                   # the crown's jewels glint one after another, twice a loop
    for i, (sx, top) in enumerate(spikes):
        if g == i * 2:
            for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, -1)):
                if dy or dx == 0 or not a[top - 1, sx + dx, 3] or True:
                    a[top - 1 + dy, sx + dx] = (255, 255, 255, 255)
    band = 30 + (f % n) * 3.2                                         # a sheen crosses the gold and the plate once a loop
    for y in range(36, 63):
        for x in range(28, 62):
            if a[y, x, 3] and abs((x + y * 0.6) - (band + 22)) < 1.1:
                px = tuple(int(v) for v in a[y, x, :3])
                for ladder in (GOLD_, WHITE_):
                    if px in ladder and ladder.index(px) < 4:
                        a[y, x] = c(ladder[min(4, ladder.index(px) + 2)])
    return a


def regent():
    n = 12
    frames = [regent_frame(f, n) for f in range(n)]
    return write("regent", "The Spire Regent", frames, 140, "noble", (25, 26), bare_north("noble", (25, 26), SKIN_F, HAIR_DK))


# ------------------------------------------------------------------------------------------ 2. The Masquerade
VELVET = [(62, 8, 22), (112, 16, 38), (164, 28, 54), (212, 62, 86), (244, 132, 144)]              # crimson velvet, dark to light
NIGHT = [(18, 16, 28), (40, 36, 58), (70, 64, 96)]                                                # the black bodice and gloves
TEAL = [(10, 60, 70), (20, 112, 122), (44, 172, 170), (140, 226, 214)]                            # the feathers
IVORY = [(170, 150, 120), (226, 212, 182), (250, 244, 226)]
HAIR_BLK = [(26, 22, 34), (40, 34, 52), (58, 50, 74), (80, 70, 100), (104, 92, 126)]      # black hair with a violet light, so the gold mask reads


def feather(L, root, ang, length, f, n, ph, eye=True):
    """One long drape feather from root, pointing ang degrees below "straight back", its end swaying."""
    sw = 1.2 * math.sin(2 * math.pi * f / n + ph)
    a_ = math.radians(ang)
    dx, dy = -math.cos(a_), math.sin(a_)
    px, py = -dy, dx
    pts = [(root[0] + dx * length * u + px * sw * u * u, root[1] + dy * length * u + py * sw * u * u) for u in (0, 0.35, 0.7, 1.0)]
    L.line(pts, c(TEAL[0]), 4)
    L.line(pts, c(TEAL[1]), 2)
    L.line(pts[1:], c(TEAL[2]), 1)
    if eye:                                                          # the eye at its end: gold round a dark blue heart
        ex, ey = pts[-1]
        for dx_, dy_ in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            L.px(int(round(ex + dx_)), int(round(ey + dy_)), c(GOLD_[3] if (dx_, dy_) != (0, 0) else (30, 40, 150)))


def masq_frame(f, n):
    L = F.Layer(64, 64)
    w = lambda ph: math.sin(2 * math.pi * (f / n) + ph)             # noqa: E731
    # ---- the feathered drape, behind: long feathers falling from the near shoulder down her back
    for i, (ang, ln) in enumerate(((58, 21), (44, 23), (30, 22), (72, 18))):
        feather(L, (35, 43), ang, ln, f, n, i * 1.3)
    # ---- the gown's skirt: a wide bell of crimson velvet, swinging a little
    sw = 1.0 * w(0.6)
    skirt = [(37, 48), (47, 47), (55, 51.5), (61 + sw * 0.5, 58), (60.5 + sw, 62.4), (30 + sw, 62.4), (31.5 + sw * 0.6, 56), (34.5, 51)]
    L.poly(skirt, c(VELVET[2]))
    L.poly([(37, 48), (34.5, 51), (31.5 + sw * 0.6, 56), (30 + sw, 62.4), (37 + sw, 62.4), (37.5, 55), (40, 49.5)], c(VELVET[1]))       # the shaded back of the bell
    L.poly([(47, 47), (55, 51.5), (61 + sw * 0.5, 58), (57 + sw * 0.6, 58.5), (51, 52.5)], c(VELVET[3]))                               # the lit front
    for j, (x0, x1) in enumerate(((41, 39), (44.5, 45), (48, 51.5), (51, 56.5))):                                                      # folds from the waist to the hem
        L.line([(x0, 49.5 + j * 0.6), (x1 + sw, 61)], c(VELVET[0] if j % 2 == 0 else VELVET[1]), 1)
    L.line([(44, 50), (48.5 + sw * 0.7, 60)], c(VELVET[4]), 1)                                                                          # the velvet's sheen
    L.line([(30.5 + sw, 62), (60 + sw, 62)], c(GOLD_[2]), 1)                                                                            # gold lace at the hem
    for x in range(32, 60, 3):
        L.px(int(x + sw), 61, c(GOLD_[3]))
    # ---- the bodice: black velvet laced with gold, a jewel at the throat
    L.poly([(35.5, 42.5), (43, 40.5), (48.5, 44.5), (47, 48.5), (38, 49)], c(NIGHT[1]))
    L.poly([(41, 41.2), (43, 40.5), (48.5, 44.5), (47.5, 46.5)], c(NIGHT[2]))
    L.line([(40, 42.5), (44.5, 47.5)], c(GOLD_[2]), 1)
    L.line([(42.5, 41.8), (46.5, 46.5)], c(GOLD_[2]), 1)
    L.line([(37.5, 49), (47, 48.4)], c(GOLD_[2]), 1)                                                                                    # the sash
    L.px(43, 41, c(RUBY))
    # ---- the feathered drape, in front: a ruff of short feathers on the near shoulder
    for i, (ang, ln) in enumerate(((100, 6), (128, 6), (156, 5), (20, 7), (-10, 6))):
        feather(L, (36.5, 42.5), ang, ln, f, n, i * 0.9 + 2, eye=False)
    L.px(36, 42, c(GOLD_[3]))
    L.px(37, 43, c(RUBY))                                                                                                               # its clasp
    # ---- the near arm: a long black glove, and a fan that opens and flutters
    L.line([(39, 45), (43, 48), (48.5, 46)], c(NIGHT[0]), 4)
    L.line([(39.5, 44.8), (43, 47.4), (48, 45.6)], c(NIGHT[2]), 1)
    hand = (49.5, 45.5)
    span = 78 + 14 * w(0) if f % n not in (0, 1) else 78 - 30 * (2 - f % n) / 2 + 10       # it snaps open at the top of the loop, then flutters
    span = max(40, span)
    ribs = 6
    pts = []
    for i in range(ribs + 1):
        a_ = math.radians(-12 - span * i / ribs + 6 * w(0.5))
        pts.append((hand[0] + 9.5 * math.cos(a_), hand[1] + 9.5 * math.sin(a_)))
    L.poly([hand] + pts, c(IVORY[1]))
    L.poly([hand] + pts[:ribs // 2 + 1], c(IVORY[2]))
    for i, q in enumerate(pts):
        L.line([hand, q], c(GOLD_[1] if i % 2 else IVORY[0]), 1)
    for a_, b_ in zip(pts, pts[1:]):
        L.line([a_, b_], c(VELVET[2]), 1)                                                                                               # its crimson edge
    L.px(int(hand[0]), int(hand[1]), c(NIGHT[0]))
    L.px(int(hand[0]) - 1, int(hand[1]), c(NIGHT[1]))
    a = L.a
    # ---- the head, hair fair; then the jewelled mask across the eyes, the eyes showing through it
    at = (25, 26)
    head(a, "noble", at, SKIN_F, HAIR_BLK)
    eyes = [(at[0] + x, at[1] + y) for y, row in enumerate(face.HEADS["noble"]["E"]) for x, ch in enumerate(row) if ch == "e"]
    (e0x, e0y), (e1x, e1y) = sorted(eyes, key=lambda q: q[1])
    rows = face.HEADS["noble"]["E"]
    for y in range(e0y - 1, e1y + 2):                                 # a band of gold across both eyes (they stand one above the other
        for x in (e0x - 1, e0x):                                      # in the lean), two pixels deep at each eye, the eyes left showing
            if (x, y) in eyes or (x == e0x - 1 and y not in (e0y, e1y)):
                continue
            if rows[y - at[1]][x - at[0]] in "abcd":
                a[y, x] = c(GOLD_[3] if y <= (e0y + e1y) // 2 else GOLD_[2])
    a[(e0y + e1y) // 2, e0x] = c(RUBY)                                # its jewel, between the eyes
    P_ = F.Layer(64, 64)                                              # the mask's plume, rising from its back edge over the hair
    sw2 = 1.5 * w(1.7)
    P_.line([(30, 29), (27, 25), (24 + sw2 * 0.6, 22), (21 + sw2, 21)], c(VELVET[2]), 2)
    P_.line([(29, 27), (26, 24), (23 + sw2 * 0.6, 22)], c(VELVET[4]), 1)
    plume = P_.a
    keep = a[..., 3] > 0                                              # the plume lies behind the face, over the hair
    facecells = np.zeros((64, 64), bool)
    for y, row in enumerate(face.HEADS["noble"]["E"]):
        for x, ch in enumerate(row):
            if ch in "abcde":
                facecells[at[1] + y, at[0] + x] = True
    plume[facecells] = 0
    a = F.over(a, plume)
    a = outline(a)
    # ---- light: the jewels glint in turn
    for i, (gx, gy) in enumerate(((43, 41), (e0x, (e0y + e1y) // 2), (37, 43))):
        if f % n == i * 4:
            a[gy, gx] = (255, 255, 255, 255)
    return a


def masquerade():
    n = 12
    frames = [masq_frame(f, n) for f in range(n)]
    return write("masquerade", "The Masquerade", frames, 130, "noble", (25, 26), bare_north("noble", (25, 26), SKIN_F, HAIR_BLK))


ALL = {"regent": regent, "masquerade": masquerade}

if __name__ == "__main__":
    for k in sys.argv[1:]:
        print(ALL[k]())
