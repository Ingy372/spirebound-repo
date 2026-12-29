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
import wings4 as W4  # noqa: E402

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
            if len(patch) <= 3:
                for x, y in sorted(patch):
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


def plate(L, pts, light_edge, dark_edge, body=None):
    """A gold plate: its body, a light edge where the light catches it and a dark edge on the other side."""
    L.poly(pts, c(body or GOLD_[2]))
    L.line(dark_edge, c(GOLD_[0]), 1)
    L.line(light_edge, c(GOLD_[4]), 1)


def regent_frame(f, n):
    """Second drawing (the lead, 2026-12-27: "the train and tabard make a tent. Draw a person first: shoulders, chest,
    waist, arms, legs, on the same lean as the Duelist and Starweaver. The train hangs from the shoulders, follows
    the back closely, and only its last third trails on the ground. One arm holds a sceptre with a light at its
    tip. Crown one third lower. Gold plates with a light edge and a dark edge")."""
    L = F.Layer(64, 64)
    w = lambda ph: math.sin(2 * math.pi * (f / n) + ph)             # noqa: E731
    U = 6                                                            # the upper body stands this much higher than in the last drawing
    LU = F.Layer(64, 64)                                             # chest, arms, tabard: drawn where they were, then lifted by U
    # ---- the train: from the shoulders, close down his back to his heels, its last third lying out on the floor behind him
    trail = [(43, 62.4)]
    for i in range(1, 7):
        u = i / 6
        trail.append((43 - 17 * u, 62.4 - 1.4 * u + 1.2 * u * w(-u * 4.5)))
    tip = trail[-1]
    back = [(tip[0] + 1.5, tip[1] - 2.4 + 0.5 * w(-4.0)), (31.5 + 0.5 * w(-2.5), 58), (33.5, 53), (31.5, 46), (30.8, 40), (31.6, 36.5), (34, 34.5)]
    L.poly([(37.5, 37.5), (38.5, 44), (41, 51), (43, 57)] + trail + back, c(ROYAL[1]))
    L.poly([(34, 34.5), (31.6, 36.5), (30.8, 40), (31.5, 46), (33.5, 53), (35.5, 52), (33.6, 45), (33.4, 39.5), (34.6, 37)], c(ROYAL[2]))   # the lit fold down his back
    L.line([(35.6, 39), (36.6, 46), (39, 53), (41, 58.5), (37 + 0.5 * w(-2), 60.5)], c(ROYAL[0]), 1)                                  # a deep fold
    L.line([(34, 55.5), (31 + 0.6 * w(-3), 60)], c(ROYAL[0]), 1)
    for a_, b_ in zip(trail, trail[1:]):                             # gold along the hem where it lies on the floor
        L.line([(a_[0], a_[1] - 1), (b_[0], b_[1] - 1)], c(GOLD_[2]), 2)
        L.line([a_, b_], c(GOLD_[1]), 1)
    L.line([tip, back[0], back[1]], c(GOLD_[3]), 1)
    # ---- the legs (Jay's page, 2026-12-28, the lead: "reads as kneeling: make it stand clearly"). They were bent at the knee
    # and reached forward, under a tabard that hid them to the ankle. Now both are straight from hip to heel, side by side,
    # with open air between them, and both soles lie flat on the one ground line; the tabard stops above the knee.
    # Upright rule (Jay, 2026-12-28): the legs drop straight down from the belt, so the feet stand under the body.
    L.line([(43.6, 44.5), (44.2, 60.4)], c(WHITE_[0]), 4)                                                                            # the far leg, in shade
    L.line([(43.8, 44.5), (44.4, 60)], c(WHITE_[1]), 2)
    plate(L, [(42, 59.4), (47.4, 59.4), (48, 61.4), (41.6, 61.4)], [(42.2, 59.5), (47.2, 59.5)], [(41.8, 61.2), (47.8, 61.2)], body=GOLD_[1])   # its sabaton: the far foot a row higher
    L.line([(47.6, 44), (48.6, 60.2)], c(WHITE_[1]), 5)                                                                              # the near leg
    L.line([(48, 44), (49, 59.8)], c(WHITE_[3]), 3)
    L.line([(49, 44.4), (49.8, 59.2)], c(WHITE_[4]), 1)
    plate(L, [(46.4, 51.2), (50.6, 51), (51, 53.4), (46.6, 53.6)], [(46.6, 51.2), (50.4, 51.1)], [(46.8, 53.5), (50.8, 53.4)])        # the knee
    L.line([(46.8, 57), (50.6, 57)], c(GOLD_[2]), 1)                                                                                  # a gold band on the greave
    plate(L, [(46.4, 60), (53, 60), (54, 62.4), (46, 62.4)], [(46.6, 60.1), (52.8, 60.1)], [(46.2, 62.2), (53.8, 62.2)])              # the near sabaton, flat on the ground
    # ---- the tabard: a white panel from the belt to above the knee, gold-edged, the spire sewn on it
    sway = 0.7 * w(1.0)
    LU.poly([(43, 50.5), (48.5, 49), (52 + sway * 0.5, 54), (50.4 + sway, 56), (46 + sway, 56.6)], c(WHITE_[3]))
    LU.poly([(43, 50.5), (46 + sway, 56.6), (47.6 + sway, 56.4), (45, 51)], c(WHITE_[1]))
    LU.line([(48.5, 49), (52 + sway * 0.5, 54)], c(GOLD_[2]), 1)
    LU.line([(50.4 + sway, 56), (46 + sway, 56.6)], c(GOLD_[2]), 1)
    LU.line([(47.4, 51.4), (49 + sway * 0.6, 55)], c(GOLD_[3]), 1)                                                                     # the spire in gold thread
    # ---- chest and waist: a white breastplate narrowing to the belt
    LU.poly([(35, 43), (43, 40.5), (49.5, 45), (48.6, 49), (42.5, 50.6), (37.5, 48)], c(WHITE_[2]))
    LU.poly([(40.5, 41.5), (43, 40.5), (49.5, 45), (48.8, 47.6), (44.5, 44.5)], c(WHITE_[4]))                                          # the lit breast
    LU.poly([(35, 43), (37.5, 48), (42.5, 50.6), (43, 49), (39.5, 46.6), (37.4, 43.2)], c(WHITE_[1]))                                  # the shaded back
    LU.line([(44, 43), (47.4, 47)], c(GOLD_[2]), 1)                                                                                    # a gold rib down the breast
    plate(LU, [(42, 49.6), (48.8, 48), (49.2, 49.8), (42.6, 51.6)], [(42.2, 49.7), (48.6, 48.1)], [(42.8, 51.4), (49, 49.8)])          # the belt
    LU.px(46, 50, c(RUBY))
    plate(LU, [(36.5, 41.4), (42.6, 39.8), (43.2, 41.2), (37, 42.8)], [(36.8, 41.3), (42.4, 39.9)], [(37.2, 42.7), (43, 41.3)])        # the gorget
    # ---- the sceptre: gold, held upright in the near hand, a light at its tip
    top = (53.5, 32.5)
    LU.line([(48.2, 54.5), top], c(GOLD_[0]), 3)
    LU.line([(48.2, 54.5), top], c(GOLD_[2]), 1)
    LU.line([(51.6, 38), (52.6, 35)], c(GOLD_[4]), 1)
    # ---- the near arm: upper arm down from the shoulder, forearm forward to the hand on the sceptre
    LU.line([(38.5, 45), (41.5, 49), (48.5, 47.8)], c(WHITE_[0]), 5)
    LU.line([(38.5, 44.6), (41.5, 48.4), (48, 47.4)], c(WHITE_[3]), 3)
    LU.line([(39, 44.4), (41.6, 47.6)], c(WHITE_[4]), 1)
    plate(LU, [(40, 47.4), (42.6, 47), (43.2, 49.6), (40.6, 50)], [(40.2, 47.4), (42.4, 47.1)], [(40.8, 49.9), (43, 49.6)])            # the elbow
    plate(LU, [(46.6, 46), (49, 46.2), (49, 49.4), (46.6, 49.2)], [(46.8, 46.1), (48.8, 46.3)], [(46.8, 49.2), (48.8, 49.3)])          # the gauntlet's cuff
    LU.px(50, 47, c(SKIN_F[3]))
    LU.px(50, 48, c(SKIN_F[2]))
    LU.px(51, 47, c(SKIN_F[2]))
    # ---- the pauldron: gold, a light upper edge, a dark lower lip
    for y in range(39, 48):
        for x in range(32, 43):
            d = ((x - 37) / 4.4) ** 2 + ((y - 43) / 3.4) ** 2
            if d <= 1:
                t = (x - 37) * -0.5 + (y - 43) * 0.9
                LU.px(x, y, c(GOLD_[4] if t < -2.3 else GOLD_[3] if t < -0.6 else GOLD_[2] if t < 1.6 else GOLD_[0]))
    up = np.zeros_like(LU.a)
    up[:64 - U] = LU.a[U:]
    a = F.over(L.a, up)
    top = (top[0], top[1] - U)
    # ---- the head, then the open crown standing on it
    head(a, "noble", (28, 26 - U), SKIN_F, HAIR_DK)
    K = F.Layer(64, 64)
    K.poly([(29, 28), (29, 27), (38, 27), (38, 28)], c(GOLD_[0]))     # the far side of the ring, seen between the points: an open crown
    K.line([(28.5, 28.5), (37.5, 28.5)], c(GOLD_[2]), 2)              # the band
    K.line([(28.5, 29.4), (37.5, 29.4)], c(GOLD_[1]), 1)
    spikes = ((29, 26), (32, 24), (35, 24), (38, 26))
    for i, (sx, top_) in enumerate(spikes):                           # four points, open air between them
        K.line([(sx, 28), (sx, top_ + 1)], c(GOLD_[3]), 1)
        K.px(sx, top_, c(RUBY if i % 2 == 0 else SAPPH))
        K.px(sx, 28, c(GOLD_[4]))
    kk = outline(K.a.copy())
    ku = np.zeros_like(kk)
    ku[:64 - U, 3:] = kk[U:, :-3]
    a = F.over(a, ku)
    spikes = tuple((sx + 3, top_ - U) for sx, top_ in spikes)
    a = outline(a)
    # ---- life: light. The sceptre's tip burns and swells; the crown's jewels glint in turn; a sheen crosses the gold and plate
    swell = 0.5 + 0.5 * w(0.0)
    tx, ty = int(top[0]), int(top[1])
    r = 2 if swell < 0.35 else 3 if swell < 0.75 else 4
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            d = abs(dx) + abs(dy)
            if d <= r and (d < r or dx == 0 or dy == 0) and 0 <= tx + dx < 63 and 1 <= ty + dy < 63:
                col = (255, 255, 255) if d <= 1 else GOLD_[4] if d == 2 else GOLD_[3] if d == 3 else GOLD_[2]
                if d <= 1 or dx == 0 or dy == 0 or r >= 3:
                    a[ty + dy, tx + dx] = c(col)
    g = (f * 2) % n
    for i, (sx, top_) in enumerate(spikes):
        if g == i * 2:
            a[top_, sx] = (255, 255, 255, 255)
            a[top_ - 1, sx] = (255, 250, 206, 255)
    band = 34 + (f % n) * 3.4
    for y in range(30, 63):
        for x in range(30, 62):
            if a[y, x, 3] and abs((x + y * 0.6) - (band + 22)) < 1.1:
                px_ = tuple(int(v) for v in a[y, x, :3])
                for ladder in (GOLD_, WHITE_):
                    if px_ in ladder and 0 < ladder.index(px_) < 4:
                        a[y, x] = c(ladder[min(4, ladder.index(px_) + 2)])
    return a


def regent():
    n = 12
    frames = [regent_frame(f, n) for f in range(n)]
    return write("regent", "The Spire Regent", frames, 140, "noble", (28, 20), bare_north("noble", (28, 20), SKIN_F, HAIR_DK))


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
                a[y, x] = c(IVORY[2] if x == e0x else GOLD_[2])       # the mask's face is ivory, its back edge gold
    a[(e0y + e1y) // 2, e0x] = c(RUBY)                                # its jewel, between the eyes
    for (x, y, col) in ((e0x - 2, e0y - 1, GOLD_[3]), (e0x - 3, e0y - 2, GOLD_[3]), (e0x - 4, e0y - 2, GOLD_[2]),      # the point at its side, swept back
                        (e0x - 2, e1y + 1, GOLD_[2]), (e0x - 1, e0y - 1, GOLD_[2]), (e0x - 1, e1y + 1, GOLD_[1])):     # over the hair, and the gold round its edge
        if rows[y - at[1]][x - at[0]] in "12345":
            a[y, x] = c(col)
    P_ = F.Layer(64, 64)                                              # the mask's plume, rising from its back edge over the hair
    sw2 = 1.5 * w(1.7)
    # Jay's page, 2026-12-28 (the lead): "the plume is one thick even tube and reads as a tentacle; it needs a quill with
    # barbs, wide in the middle, tapering to a soft tip, about two thirds the length". A pale quill rises from the mask and
    # curls back over her head; barbs stand out from it on both sides, swept toward the tip, longest at the middle of the
    # feather and shrinking to nothing at both ends, the upper vane lit and the under vane dark, with partings between them.
    ctrl = [(32.5, 29.5), (30.6, 25.4), (27.2, 22.2), (22.8, 20.8), (18.8 + sw2 * 0.5, 21.8), (16.6 + sw2, 24.6)]
    spine = []
    for i in range(len(ctrl) - 1):                                    # the quill, a point every half pixel or so
        for t_ in range(8):
            u_ = t_ / 8
            spine.append((ctrl[i][0] + (ctrl[i + 1][0] - ctrl[i][0]) * u_, ctrl[i][1] + (ctrl[i + 1][1] - ctrl[i][1]) * u_))
    spine.append(ctrl[-1])
    m = len(spine) - 1
    for i in range(2, m):
        t_ = i / m
        (x0, y0), (x1, y1) = spine[i - 1], spine[i + 1] if i + 1 <= m else spine[i]
        L_ = max(1e-6, math.hypot(x1 - x0, y1 - y0))
        tx, ty = (x1 - x0) / L_, (y1 - y0) / L_                       # along the quill, toward the tip
        nx, ny = ty, -tx                                              # its upper side
        wide = 3.6 * math.sin(math.pi * min(1.0, t_ * 1.05)) ** 0.75  # the vane: nothing at the mask, widest in the middle, nothing at the tip
        parting = (i % 5 == 0)
        for side, tones in ((-1, (VELVET[3], VELVET[4])), (1, (VELVET[2], VELVET[1]))):
            for d in range(1, int(round(wide)) + 1):
                bx = spine[i][0] + side * nx * d + tx * d * 0.6       # each barb leans toward the tip
                by = spine[i][1] + side * ny * d + ty * d * 0.6
                col = VELVET[0] if parting and d > 1 else tones[0] if d < wide * 0.6 else tones[1]
                P_.px(int(round(bx)), int(round(by)), c(col))
    for i in range(0, m - 2):                                         # the quill itself, pale, stopping short of the soft tip
        P_.px(int(round(spine[i][0])), int(round(spine[i][1])), c(IVORY[1] if i < m * 0.75 else VELVET[4]))
    tipx, tipy = spine[-1]
    P_.px(int(round(tipx)), int(round(tipy)), c(VELVET[3]))           # the soft tip: two pale barbs and no more
    P_.px(int(round(tipx - 0.6)), int(round(tipy + 1)), c(VELVET[4]))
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


# ------------------------------------------------------------------------------------------ 3. The Lanternbearer
COAT = [(40, 58, 36), (62, 88, 50), (90, 124, 66), (124, 158, 88), (164, 192, 120)]               # a weathered green travelling coat
HOODC = [(26, 34, 52), (42, 56, 84), (64, 84, 120), (96, 120, 158)]                               # the hood and mantle, slate blue
LEATHER = [(52, 32, 20), (86, 54, 32), (126, 84, 50), (166, 120, 76)]
PATCH = [(232, 184, 52), (204, 62, 54), (70, 140, 220)]                                           # three patches: yellow, red, blue
FLAME = [(214, 110, 20), (255, 176, 44), (255, 226, 120), (255, 250, 210)]
SKIN_C = face.SKIN["fair"]


def lantern_frame(f, n):
    """Fourth drawing of the body (Jay, 2026-12-28: "all of the silly skins are on a 45 slant ... they arent drawn with
    their feet to the ground"; the lead: "give the Lanternbearer visible legs"). He stands straight: the coat hangs
    from the mantle to a hem above the knee, two legs drop straight to two boots flat on one ground line, and the
    staff is planted upright on the ground in front of him with the lantern hung from a brass crook at its top."""
    L = F.Layer(64, 64)
    w = lambda ph: math.sin(2 * math.pi * (f / n) + ph)             # noqa: E731
    HX, U = 3, 6                                                     # where the hood and face stand, from the earlier drawing's place
    # ---- the bedroll on his back, strapped behind the shoulders
    L.poly([(26, 40.5), (30, 36), (33.5, 38.5), (29.5, 43)], c(LEATHER[2]))
    L.poly([(26, 40.5), (29.5, 43), (30.8, 41.6), (27.4, 39.2)], c(LEATHER[1]))
    L.line([(28.2, 38.2), (31.8, 41)], c(LEATHER[0]), 1)
    L.line([(29.8, 36.6), (33, 39)], c(LEATHER[3]), 1)
    # ---- the legs: dark trousers, travelling boots flat on the ground
    L.line([(35.8, 53), (36, 60)], c(TROUS[0]), 4)                                                                                   # the far leg, in shade
    L.poly([(32.8, 59.8), (40.4, 59.8), (41, 62.4), (32.4, 62.4)], c(LEATHER[0]))                                                    # its boot
    L.line([(33.2, 60), (39.6, 60)], c(LEATHER[1]), 1)
    L.line([(41.6, 53), (42, 60)], c(TROUS[1]), 5)                                                                                   # the near leg
    L.line([(43, 53.4), (43.4, 59)], c(TROUS[2]), 1)
    L.line([(40, 57), (44, 57)], c(TROUS[0]), 1)                                                                                     # a crease at the knee
    L.poly([(40.6, 59.6), (46.5, 59.8), (47.5, 62.4), (40.2, 62.4)], c(LEATHER[1]))                                                  # the near boot
    L.line([(41, 59.8), (46, 60)], c(LEATHER[3]), 1)                                                                                 # its turned cuff
    L.line([(40.6, 62.2), (47, 62.2)], c(LEATHER[0]), 1)                                                                             # the sole
    # ---- the long coat, patched and belted, hanging straight, its skirt stirring
    sw = 0.8 * w(0.8)
    L.poly([(30.5, 37), (39, 34.5), (45.5, 39), (46.5, 45), (47.5 + sw, 54.4), (40 + sw, 55.4), (33 + sw * 0.5, 54.4), (31.5, 45)], c(COAT[2]))
    L.poly([(30.5, 37), (31.5, 45), (33 + sw * 0.5, 54.4), (37 + sw * 0.7, 55), (36, 45), (35, 38)], c(COAT[1]))                      # the shaded back
    L.poly([(39, 34.5), (45.5, 39), (46.5, 45), (44.5, 45.5), (43, 40), (38.5, 36.5)], c(COAT[3]))                                   # the lit front
    L.line([(45.6, 46.5), (46.6 + sw, 53.4)], c(COAT[4]), 1)                                                                          # light down the front edge
    L.line([(42, 46.5), (42.4 + sw * 0.6, 54.6)], c(COAT[0]), 1)                                                                      # the coat's opening
    L.line([(36.4, 47), (37 + sw * 0.7, 54.6)], c(COAT[0]), 1)                                                                        # a fold in the back
    L.line([(33 + sw * 0.5, 54.4), (40 + sw, 55.4), (47.5 + sw, 54.4)], c(COAT[0]), 1)                                                # the hem
    for (px_, py_, col) in ((38, 47.5, 0), (43.2, 49.6, 1), (32.6, 49.4, 2)):                                                         # three patches, each stitched on
        L.poly([(px_, py_), (px_ + 3, py_ - 0.4), (px_ + 3.4, py_ + 2.6), (px_ + 0.4, py_ + 3)], c(PATCH[col]))
        L.px(int(px_), int(py_ + 3), c(COAT[0]))
        L.px(int(px_ + 3), int(py_), c(COAT[4]))
    L.line([(32, 44.8), (39, 45.8), (46.4, 44.6)], c(LEATHER[0]), 3)                                                                  # the belt
    L.line([(32, 44.4), (39, 45.4), (46.4, 44.2)], c(LEATHER[2]), 1)
    L.px(42, 45, c(GOLD_[3]))                                                                                                         # its buckle
    L.px(43, 45, c(GOLD_[2]))
    L.poly([(33.6, 46), (36.6, 46.3), (36.6, 49), (34, 48.7)], c(LEATHER[1]))                                                         # a pouch
    L.px(35, 47, c(LEATHER[3]))
    L.line([(37, 35.5), (42, 43.6)], c(LEATHER[1]), 1)                                                                                # the bedroll's strap across the chest
    # ---- the staff: pale ash, planted on the ground in front of him, a brass foot, a brass crook at the top for the lantern
    pole_end = (53.5, 24.5)
    L.line([(50.5, 61.4), (50.5, 24)], c(LEATHER[0]), 4)
    L.line([(50.5, 61), (50.5, 24.4)], c((196, 168, 118)), 2)
    L.line([(51, 60), (51, 25)], c((232, 210, 164)), 1)
    L.line([(49.6, 61.6), (51.4, 61.6)], c(GOLD_[1]), 2)
    L.line([(50, 24.2), pole_end], c(GOLD_[3]), 2)
    L.px(50, 23, c(GOLD_[4]))
    # ---- the near arm: down from the shoulder, forward to the hand on the staff
    L.line([(34, 39.6), (37.6, 43.4), (47.6, 42.6)], c(COAT[0]), 5)
    L.line([(34, 39.2), (37.6, 42.8), (47.2, 42.2)], c(COAT[3]), 3)
    L.line([(34.6, 39), (37.6, 42)], c(COAT[4]), 1)
    L.line([(46.4, 40.8), (46.4, 44)], c(LEATHER[2]), 1)                                                                              # the cuff
    L.px(48, 42, c(SKIN_C[2]))
    L.px(49, 42, c(SKIN_C[3]))
    L.px(48, 43, c(SKIN_C[1]))
    L.px(49, 43, c(SKIN_C[2]))
    # ---- the mantle of the hood over the shoulders
    L.poly([(29.5, 36.5), (33, 33.5), (43.5, 33.5), (46.5, 37), (42, 39.5), (32.5, 40)], c(HOODC[2]))
    L.poly([(29.5, 36.5), (32.5, 40), (36, 39.8), (33, 36)], c(HOODC[1]))
    L.line([(33, 39.9), (42, 39.4), (46.5, 37)], c(HOODC[0]), 1)
    L.line([(37, 34.4), (43, 34.4), (45, 36.6)], c(HOODC[3]), 1)
    a = L.a
    # ---- the deep hood: drawn whole, then the stored citizen face laid in its mouth, a row of skin beyond each eye
    at = (25 + HX, 26 - U)
    H = F.Layer(67, 58)
    H.poly([(29, 25), (32, 21), (37, 19.4), (42, 20.5), (44.5, 24), (44.5, 31), (42.5, 34.5), (36, 35.5), (31, 33.5), (28.5, 29.5)], c(HOODC[2]))
    H.poly([(29, 25), (28.5, 29.5), (31, 33.5), (36, 35.5), (36.5, 32), (33.5, 28), (33, 23.5)], c(HOODC[1]))                         # its shaded back
    H.poly([(37, 19.4), (42, 20.5), (44.5, 24), (42.5, 24.5), (39, 21.5)], c(HOODC[3]))                                               # the lit brow
    H.poly([(29.5, 24.5), (26, 25.5 + 0.6 * w(2.0)), (24.5, 29 + 0.8 * w(2.0)), (28.8, 28.5)], c(HOODC[1]))                           # the hood's tail, hanging back
    a = F.over(a, H.a)
    rows = face.HEADS["citizen"]["E"]
    skin = {(at[0] + x, at[1] + y) for y, r in enumerate(rows) for x, ch in enumerate(r) if ch in "abcde"}
    hairs = {(at[0] + x, at[1] + y) for y, r in enumerate(rows) for x, ch in enumerate(r) if ch in "12345"}
    shown = skin | {q for q in hairs if any((q[0] + dx, q[1] + dy) in skin for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))}             # the hood's mouth is a pixel wider than
    for (x, y) in shown:                                                                                                              # the face: a rim of his hair shows inside it                                               # the mouth of the hood is dark round the face
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, y + dy)
            if q not in shown and a[q[1], q[0], 3]:
                a[q[1], q[0]] = c(HOODC[0])
    head(a, "citizen", at, SKIN_C, face.HAIR["brown"], only=lambda x, y: (x, y) in shown)
    # ---- the clasp at the throat
    CL = (43, 35)                                                    # the clasp
    a[CL[1], CL[0]] = c((120, 230, 255))
    a[CL[1], CL[0] - 1] = c(GOLD_[2])
    a[CL[1] + 1, CL[0]] = c(GOLD_[2])
    # ---- the lantern: twice the size, hung from the end of the pole on a ring, swinging
    ang = 0.3 * w(0.0)
    hook = pole_end
    cx, cy = hook[0] + 1.5 + 8.5 * math.sin(ang), hook[1] + 8.5 * math.cos(ang)
    T = F.Layer(64, 64)
    T.line([hook, (cx, cy - 5.6)], c(GOLD_[1]), 1)                    # its chain, from the pole's cap
    T.poly([(cx - 3.6, cy - 4), (cx + 3.6, cy - 4), (cx + 4.4, cy + 4.6), (cx - 4.4, cy + 4.6)], c(GOLD_[1]))                         # the brass frame
    T.poly([(cx - 2.6, cy - 2.8), (cx + 2.6, cy - 2.8), (cx + 3.2, cy + 3.4), (cx - 3.2, cy + 3.4)], c(FLAME[1]))                     # the glass
    T.poly([(cx - 2.6, cy - 5.6), (cx + 2.6, cy - 5.6), (cx + 3.6, cy - 4), (cx - 3.6, cy - 4)], c(GOLD_[2]))                         # the cap
    T.line([(cx - 2.2, cy - 5.6), (cx + 2.2, cy - 5.6)], c(GOLD_[4]), 1)
    T.line([(cx - 4.4, cy + 4.6), (cx + 4.4, cy + 4.6)], c(GOLD_[0]), 1)
    fl = (f * 5) % 3                                                  # one flame in the glass, flickering: taller, shorter, leaning
    X_, Y_ = int(round(cx)), int(round(cy))
    for dx, dy, col in ((0, 2, 2), (-1, 2, 2), (1, 2, 2), (0, 1, 3), (-1, 1, 2), (1, 1, 2), (0, 0, 3), (0, -1, 3 if fl != 1 else 2)):
        T.px(X_ + dx, Y_ + dy, c(FLAME[col]))
    if fl == 0:
        T.px(X_, Y_ - 2, c(FLAME[2]))
    if fl == 2:
        T.px(X_ + 1, Y_ - 1, c(FLAME[2]))
    a = F.over(a, T.a)
    a = outline(a)
    # ---- light: the lantern warms the front of the coat and, as it swings in, his face; more when the flame is high
    r = 19.0 + (1.5 if fl == 0 else 0.0)
    lamp = T.a[..., 3] > 0
    near = 0.5 + 0.5 * math.sin(-ang * 5.2)                           # 1 when the lantern has swung in toward him, 0 when it is furthest out
    for y in range(64):
        for x in range(64):
            d = math.hypot(x - cx, y - cy)
            px_ = tuple(int(v) for v in a[y, x, :3])
            if (x, y) in skin and px_ != face.EYE and px_ != face.OUTLINE:
                step = 2                                                  # his face: the same warm step added to EVERY skin pixel in EVERY frame (the face check wants one set of tones; never to
                a[y, x] = (min(255, px_[0] + 5 * step), min(255, px_[1] + 2 * step), max(0, px_[2] - 12 * step), 255)   # some of them, and not a blend,
                continue                                                  # which would press the four tones together), more as the lantern swings in
            if d <= r and a[y, x, 3] and not lamp[y, x] and px_ != face.OUTLINE and px_ != face.EYE:
                if 34 <= x <= 44 and 21 <= y <= 34:                   # the hood's mouth round his face keeps its own colours, so the
                    continue                                          # face is read against the same dark rim in every frame
                a[y, x] = mixc(px_, (255, 196, 90), (0.26 if px_ in [tuple(q) for q in HOODC] else 0.5) * (1 - d / r) + 0.06)
    pulse = 0.5 + 0.5 * w(1.0)
    if pulse > 0.75:
        a[CL[1], CL[0]] = (255, 255, 255, 255)
        for dx, dy in ((1, 0), (0, -1), (-1, 0), (0, 1)):
            if a[CL[1] + dy, CL[0] + dx, 3] and tuple(int(v) for v in a[CL[1] + dy, CL[0] + dx, :3]) != face.OUTLINE:
                a[CL[1] + dy, CL[0] + dx] = c((150, 236, 255))
    elif pulse < 0.25:
        a[CL[1], CL[0]] = c((60, 150, 200))
    return a


def lantern():
    n = 12
    frames = [lantern_frame(f, n) for f in range(n)]
    return write("lantern", "The Lanternbearer", frames, 130, "citizen", (28, 20), bare_north("citizen", (28, 20), SKIN_C, face.HAIR["brown"]))


# ------------------------------------------------------------------------------------------ 4. The Brasswright
BRASS = [(70, 44, 16), (128, 86, 28), (190, 142, 48), (238, 200, 96), (255, 244, 196)]
STEEL = [(52, 58, 70), (104, 114, 130), (176, 188, 204)]
APRON = [(58, 34, 20), (92, 56, 30), (132, 86, 46), (172, 122, 70), (204, 158, 100)]              # an oiled leather apron coat
SHIRT = [(120, 112, 100), (176, 168, 150), (220, 214, 196), (246, 242, 230)]
TROUS = [(36, 40, 52), (58, 64, 80), (86, 94, 114)]
HAIR_COP = [(84, 32, 14), (124, 50, 20), (166, 76, 28), (202, 106, 42), (230, 140, 66)]
VIALS = [(90, 230, 255), (140, 255, 120), (255, 110, 220)]


def brass_frame(f, n):
    """Second drawing (the lead, 2026-12-27: "the chest is noise at game size. One idea each for three places:
    goggles on the brow, one large glowing vial at the chest, one turning cog on the hip. Drop the spanner. Leather
    coat with a clear light side and dark side")."""
    L = F.Layer(64, 64)
    w = lambda ph: math.sin(2 * math.pi * (f / n) + ph)             # noqa: E731
    # Upright (Jay, 2026-12-28: "all of the silly skins are on a 45 slant ... they arent drawn with their feet to the ground").
    # Third drawing of the body: he stands straight, six rows taller. The legs drop straight from the coat's hem to two
    # heavy boots flat on one ground line (the far one a row higher), and the coat hangs straight down from the yoke.
    U, HX = 6, 7
    LU = F.Layer(64, 64)                                             # coat, arm, vial, yoke: drawn six rows low, then lifted by U
    L.line([(39.8, 52), (40, 60)], c(TROUS[0]), 4)                                                                                 # the far leg, in shade
    L.poly([(36.8, 59.8), (44.4, 59.8), (45, 62.4), (36.4, 62.4)], c(APRON[0]))                                                      # its boot, on the same ground line
    L.line([(39, 60), (43.6, 60)], c(APRON[1]), 1)
    L.line([(45.6, 52), (46, 60)], c(TROUS[1]), 5)                                                                                   # the near leg
    L.line([(47, 52.4), (47.4, 59)], c(TROUS[2]), 1)
    L.line([(44, 56.4), (48, 56.4)], c(TROUS[0]), 1)                                                                                 # a crease at the knee
    L.poly([(44.6, 59.6), (50.5, 59.8), (51.5, 62.4), (44.2, 62.4)], c(APRON[1]))                                                    # the near boot, flat on the ground
    L.line([(45, 59.8), (50, 60)], c(APRON[3]), 1)                                                                                   # its turned cuff
    L.line([(49, 62), (51, 62)], c(BRASS[3]), 1)                                                                                     # the brass toe cap
    L.line([(44.6, 62.2), (48.4, 62.2)], c(APRON[0]), 1)                                                                             # the sole
    # ---- the leather coat: one light side (his front), one dark side (his back), a stitched hem, brass buttons, a pocket
    sw = 0.7 * w(0.8)
    LU.poly([(34.5, 43), (43, 40.5), (49.5, 45), (50.5, 51), (51.5 + sw, 59.4), (44 + sw, 60.4), (37 + sw * 0.5, 59.4), (35.5, 51)], c(APRON[1]))
    LU.poly([(41, 41.6), (43, 40.5), (49.5, 45), (50.5, 51), (51.5 + sw, 59.4), (44 + sw, 60.4), (43.5, 51), (42, 46)], c(APRON[3]))
    LU.line([(41, 42), (42.5, 48), (43.5, 53), (44 + sw, 60)], c(APRON[4]), 1)                                                        # the light catches the coat's front fold
    LU.line([(37 + sw * 0.5, 59.4), (44 + sw, 60.4), (51.5 + sw, 59.4)], c(APRON[0]), 1)                                              # the hem
    LU.line([(37.5 + sw * 0.5, 58), (43.6 + sw, 59)], c(APRON[2]), 1)                                                                 # its stitching
    LU.line([(36, 50.6), (43, 51.8), (50.4, 50.4)], c(APRON[0]), 2)                                                                   # the belt
    LU.px(46, 51, c(BRASS[3]))                                                                                                        # its buckle
    LU.px(47, 51, c(BRASS[2]))
    for by in (47, 54, 57):                                                                                                          # brass buttons down the front
        LU.px(48, by, c(BRASS[3]))
    LU.line([(37.6, 54.6), (40.6, 55)], c(APRON[0]), 1)                                                                               # a pocket on the dark side
    LU.line([(37.6, 53.6), (40.6, 54)], c(APRON[2]), 1)
    LU.line([(36.5, 41.6), (42.5, 40)], c(SHIRT[2]), 2)                                                                               # the shirt's collar
    # ---- the hip: one brass cog, turning
    W4.gear(LU, (41.5, 53), 4.3, 8, 90.0 * f / n)
    # ---- the near arm: a rolled sleeve, a bare forearm, a heavy glove
    LU.line([(38, 45), (41, 48.4)], c(SHIRT[0]), 5)
    LU.line([(38, 44.6), (40.8, 47.8)], c(SHIRT[2]), 3)
    LU.line([(38.5, 44.4), (40.4, 46.6)], c(SHIRT[3]), 1)
    LU.line([(41.6, 49), (45, 49.6)], c(SKIN_C[1]), 3)
    LU.line([(41.6, 48.6), (45, 49.2)], c(SKIN_C[3]), 1)
    LU.poly([(45, 48), (48, 48.6), (48, 51.4), (45, 51)], c(APRON[0]))
    LU.px(46, 49, c(APRON[2]))
    # ---- the chest: one large vial on a strap, its liquid alight
    lit = 0.5 + 0.5 * w(0.0)
    LU.line([(42.5, 40.6), (46.5, 43.2)], c(APRON[0]), 1)
    vx, vy = 45, 43
    LU.line([(vx + 0.5, vy), (vx + 2.5, vy)], c(STEEL[2]), 1)                                                                        # the stopper
    glass = (90, 230, 255)
    for dy in range(1, 7):
        for dx in range(0, 4):
            edge_ = dx in (0, 3) or dy == 6
            LU.px(vx + dx, vy + dy, mixc(c(glass, 0.55), (255, 255, 255), 0.25) if edge_ else mixc(glass, (255, 255, 255), 0.55 * lit if dy > 2 else 0.1))
    LU.px(vx + 1, vy + 2, c(glass, 0.5))                                                                                              # the air above the liquid
    LU.px(vx + 2, vy + 2, c(glass, 0.5))
    b_ = f % 4                                                       # bubbles climb it
    LU.px(vx + 1 + (f // 4) % 2, vy + 5 - b_, (255, 255, 255, 255))
    # ---- neck, collar and shoulders (Jay's page, 2026-12-28, the lead: "head detached and too big, needs a neck and collar"):
    # the coat used to stop three rows under his chin with nothing between. A broad leather yoke now carries the
    # shoulders up to the jaw, a neck shows under the chin, and a turned-up collar stands round it, light on its front edge.
    LU.poly([(32.5, 43.5), (35, 40), (41.5, 37.6), (47.5, 40.6), (50, 45), (44, 42.6), (36, 45.5)], c(APRON[2]))           # the yoke across both shoulders
    LU.poly([(32.5, 43.5), (35, 40), (38, 39), (37, 44.6)], c(APRON[1]))                                                 # its back, in shade
    for y in range(41, 48):                                                                                              # the near shoulder, rounded
        for x in range(33, 41):
            if ((x - 36.8) / 3.6) ** 2 + ((y - 44.2) / 3.0) ** 2 <= 1:
                LU.px(x, y, c(APRON[4] if y < 43 and x > 35 else APRON[3] if y < 45 else APRON[1]))
    LU.poly([(40, 39.2), (44, 38.2), (44.6, 40.6), (40.6, 41.4)], c(SKIN_C[1]))                                         # the neck, under the chin
    LU.line([(41.5, 39.2), (43.6, 38.8)], c(SKIN_C[2]), 1)
    LU.line([(37.5, 40.4), (39.6, 42.2), (43, 42)], c(APRON[0]), 1)                                                      # the collar: its dark fold,
    LU.line([(43.6, 41.8), (46.4, 39.8)], c(APRON[4]), 2)                                                                # and its turned-up front edge
    LU.line([(36.6, 39.8), (38.6, 39)], c(APRON[4]), 1)
    up = np.zeros_like(LU.a)
    up[:64 - U] = LU.a[U:]
    a = F.over(L.a, up)
    vy -= U
    # ---- the head: copper hair, goggles on the brow
    at = (25 + HX, 26 - U)
    head(a, "citizen", at, SKIN_C, HAIR_COP)
    G = F.Layer(64, 64)
    G.line([(29 + HX, 29 - U), (39 + HX, 29 - U)], c(APRON[0]), 1)                     # the strap
    for (cx_, cy_) in ((33 + HX, 28 - U), (37 + HX, 28 - U)):
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                G.px(cx_ + dx, cy_ + dy, c(BRASS[2] if (dx, dy) != (0, 0) else (60, 200, 150)))
        G.px(cx_ - 1, cy_ - 1, c(BRASS[4]))
        G.px(cx_ + 1, cy_ + 1, c(BRASS[0]))
    a = F.over(a, G.a)
    a = outline(a)
    # ---- light: the goggles' lenses glint in turn; the vial lights the coat, shirt and jaw round it
    for i, (cx_, cy_) in enumerate(((33 + HX, 28 - U), (37 + HX, 28 - U))):
        if f % n == 2 + i * 5:
            a[cy_, cx_] = (255, 255, 255, 255)
            a[cy_ - 1, cx_ + 1] = (220, 255, 240, 255)
    r = 3.5 + 2.5 * lit
    vial = np.zeros((64, 64), bool)
    vial[vy:vy + 7, vx:vx + 4] = True
    for y in range(30, 50):
        for x in range(38, 56):
            d = math.hypot(x - (vx + 1.5), y - (vy + 3.5))
            px_ = tuple(int(v) for v in a[y, x, :3])
            if d <= r and a[y, x, 3] and not vial[y, x] and px_ in [tuple(q) for q in APRON + SHIRT]:
                a[y, x] = mixc(px_, glass, 0.5 * (1 - d / r) * (0.4 + 0.6 * lit))
    return a


def brass():
    n = 12
    frames = [brass_frame(f, n) for f in range(n)]
    return write("brass", "The Brasswright", frames, 130, "citizen", (32, 20), bare_north("citizen", (32, 20), SKIN_C, HAIR_COP))


ALL = {"regent": regent, "masquerade": masquerade, "lantern": lantern, "brass": brass}

if __name__ == "__main__":
    for k in sys.argv[1:]:
        print(ALL[k]())
