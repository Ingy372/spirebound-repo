"""Small shop pieces drawn by hand at Tibia's item size (Fable, night of 2026-12-27): the three gravestones and the
candle ring; the two rod looks and two bobbers; the four chat emblems; the three title frames. One sheet a group, at
game size on grey and on dark ground and four times the size; the ones that glow or burn move.
  python art/shopfx/small.py [group ...]"""
from __future__ import annotations

import math
import sys

import numpy as np
from PIL import Image, ImageDraw

from kit import F, OUT, GREY, DARK, PANEL, hsh, over, pal, seg

T = (0, 0, 0, 0)


def layer(w=32, h=32):
    return F.Layer(w, h)


# ------------------------------------------------------------------------------------------------- the gravestones
GRANITE = pal("26262a 4e5058 787c86 a2a6ae c8ccd2")
MARBLE = pal("06060a 16161e 2c2c3a 50506a a8b0d0")
WHITE = pal("5a5a66 9c9ca8 c8c8d0 e8e8ee ffffff")
GILT = pal("5a3c08 a87818 e8b83a ffe27a ffffff")
MOSS = pal("1c3a14 3a6a24 5c9434")
SPIRE = [(2, 15, 16), (3, 14, 17), (4, 14, 17), (5, 12, 19), (6, 12, 19), (7, 10, 21)]   # our stones end in a stepped spire


def stone(lay, p, kind, f=0):
    """A gravestone of ours: a slab on a plinth whose head is cut as a stepped spire (no cross, no round head, which
    are Tibia's). kind: granite (weathered, its spire broken, mossed and cracked), marble (black, polished, veined,
    silver letters), gilt (white stone, gilt cap, emblem and letters, which glint)."""
    rows = list(SPIRE) + [(y, 9, 22) for y in range(8, 26)] + [(26, 7, 24), (27, 7, 24), (28, 6, 25)]
    if kind == "granite":
        rows = [(3, 16, 17), (4, 14, 17), (5, 12, 19), (6, 12, 19), (7, 10, 21)] + rows[6:]   # the spire's point has broken off, slantwise
    for (y, x0, x1) in rows:
        for x in range(x0, x1 + 1):
            t = 3 if x <= x0 + 1 else 1 if x >= x1 - 2 else 2      # lit from the left
            if y >= 26:
                t = 3 if y == 26 else 2 if x < x1 - 3 else 1
            if kind == "granite":
                h = hsh(x, y, 4)
                t = min(4, t + 1) if h > 0.86 else max(0, t - 1) if h < 0.16 else t
                if (x, y) in ((21, 9), (22, 9), (22, 10), (9, 24), (9, 25), (10, 25)):   # chipped corners
                    continue
            elif kind == "marble":
                if x == x0 + 3 and 9 <= y <= 24:
                    t = 4 if (y + f) % 16 < 5 else 3              # a streak of polish that slides down it
                if y > 8 and x > x0 + 4 and round(17 + math.sin(y / 2.3) * 2.2 + (y - 16) * 0.25) == x and hsh(x, y, 5) > 0.2:
                    t = 3                                          # one thin pale vein
            else:
                t = t + 1
            lay.px(x, y, p[t])
    for (y, x0, x1) in rows:                                       # the upper edge of every step catches the light
        if y in (2, 5, 7, 26) or (kind == "granite" and y == 3):
            for x in range(x0, x1 + 1):
                if kind == "granite" and hsh(x, y, 9) < 0.25:
                    continue
                lay.px(x, y, p[4] if kind != "marble" else p[3])
    if kind == "granite":
        for (x, y) in ((14, 9), (14, 10), (15, 11), (15, 12), (16, 13), (15, 14), (16, 15)):   # a crack down from the break
            lay.px(x, y, p[0])
        for (x0, y0, n) in ((11, 17, 8), (11, 20, 6), (12, 23, 7)):                       # worn lines of lettering
            for i in range(n):
                if hsh(x0 + i, y0, 2) > 0.3:
                    lay.px(x0 + i, y0, p[1])
        for (x, y, t) in ((7, 26, 1), (8, 26, 2), (8, 25, 1), (9, 26, 2), (10, 27, 1), (23, 27, 1), (24, 26, 2), (22, 25, 1), (9, 22, 1), (9, 23, 2), (20, 26, 2), (13, 28, 1), (17, 28, 0)):
            lay.px(x, y, MOSS[t])
    else:
        ink = GILT if kind == "gilt" else pal("3a3e52 8088a8 c8d0f0 ffffff ffffff")
        glint = (f // 2) % 6
        for (x, y) in ((15, 10), (16, 10), (14, 11), (17, 11), (15, 12), (16, 12), (15, 11), (16, 11)):   # the emblem: a small lozenge
            lay.px(x, y, ink[3] if (x + y) % 2 == 0 else ink[2])
        for li, (x0, y0, n) in enumerate(((11, 15, 10), (12, 18, 8), (11, 21, 10), (13, 24, 6))):
            for i in range(n):
                if i % 4 == 3:
                    continue                                       # words
                c = ink[2]
                if kind == "gilt" and (x0 + i - 9 + li * 2) // 3 == glint:
                    c = ink[4]                                     # a glint crossing the gilt
                lay.px(x0 + i, y0, c)
                if kind == "gilt":
                    lay.px(x0 + i, y0 + 1, ink[1])
        if kind == "gilt":
            for (x, y) in ((15, 2), (16, 2), (14, 3), (15, 3), (16, 3), (17, 3)):
                lay.px(x, y, GILT[3] if x < 16 else GILT[2])       # the gilt cap of the spire
            if glint == 0:
                lay.px(15, 1, GILT[4]); lay.px(13, 2, GILT[4]); lay.px(18, 2, GILT[4])
    lay.rim(p[0] if kind != "marble" else (60, 60, 84, 255))
    return lay


WAX = pal("6a5a3a b8a878 e8dcb4 fff8e0")
FLAME = pal("c84808 ff9a1c ffe26a ffffff")


def candles(f, part):
    """A ring of nine candles on the ground round the stone's foot (round: the ground is seen from above). part 0 =
    the ones behind the stone, 1 = the ones in front. Each flame flickers on its own beat."""
    lay = layer()
    for k in range(9):
        a = math.radians(-90 + k * 40 + 20)
        x, y = int(round(16 + 11 * math.cos(a))), int(round(22 + 8.5 * math.sin(a)))
        if (math.sin(a) > 0.05) != bool(part):
            continue
        hgt = 2 + (k * 7) % 3                                      # candles of three heights
        for q in range(hgt):
            lay.px(x, y - q, WAX[2]); lay.px(x + 1, y - q, WAX[1])
        lay.px(x - 1, y, WAX[1]); lay.px(x + 2, y, WAX[0])         # the pool of wax
        b = (f + k * 3) % 6
        top = y - hgt
        lay.px(x, top, FLAME[2]); lay.px(x + (1 if b in (2, 3) else 0), top - 1, FLAME[3] if b < 4 else FLAME[2])
        if b in (0, 1, 4):
            lay.px(x + (1 if b == 4 else 0), top - 2, FLAME[1])
        lay.px(x + 1, top, FLAME[1])
    lay.rim(WAX[0])
    return lay.a


def graves(f):
    out = {}
    for kind, p in (("granite", GRANITE), ("marble", MARBLE), ("gilt", WHITE)):
        out["grave_" + kind] = stone(layer(), p, kind, f).a
    out["candle_ring"] = over(candles(f, 0), candles(f, 1))
    out["candle_ring_on_a_stone"] = over(candles(f, 0), stone(layer(), WHITE, "gilt", f).a, candles(f, 1))
    return out


# ----------------------------------------------------------------------------------------- the rods and the bobbers
GLOW = pal("0c3a44 1c8a94 4cd8d8 b0fff4 ffffff")
PALE = pal("3a4458 7888a8 b4c4dc e4eefa ffffff")
CARV = pal("24100a 4e2414 7e4220 b06a34 dc9c5c")
BONE = pal("5a5040 a89c80 dcd4bc fffaea")


def rod(f, kind):
    """A rod look. Ours lies butt low left and tip high right (Tibia's own lies the other way), and it is a fishing
    rod at a glance: a wrapped grip, a reel under the shaft, a shaft that thins to a tip bending under the line's
    weight, and a line hanging from the tip with a hook. glowing: a pale rod whose line and hook are light, a pulse
    running up the shaft. carved: dark wood cut in a spiral, a plain fish's head for a butt, a bone reel and hook."""
    lay, line = layer(), layer()
    P0, C, P2 = (4, 28), (23, 5), (29, 9)
    wood = PALE if kind == "glowing" else CARV
    n = 70
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append(((1 - t) ** 2 * P0[0] + 2 * t * (1 - t) * C[0] + t * t * P2[0], (1 - t) ** 2 * P0[1] + 2 * t * (1 - t) * C[1] + t * t * P2[1], t))
    for (x, y, t) in pts:
        if t < 0.24:                                               # the grip: three wide, wrapped
            band = int(t * 40) % 2
            for d in (-1, 0, 1):
                lay.px(x + d, y + d, (wood[1] if band else wood[0]) if kind == "glowing" else (CARV[1] if band else CARV[0]))
            lay.px(x, y, wood[2] if band else wood[1])
        elif t < 0.62:                                             # the shaft: two wide
            if kind == "carved":
                band = int(t * 60) % 2
                lay.px(x, y, CARV[4] if band else CARV[2]); lay.px(x, y + 1, CARV[2] if band else CARV[1])
            else:
                lay.px(x, y, PALE[3]); lay.px(x, y + 1, PALE[1])
        else:                                                      # the tip: one wide
            lay.px(x, y, wood[3] if kind == "glowing" else CARV[3])
    rx, ry = pts[int(n * 0.30)][0] + 2, pts[int(n * 0.30)][1] + 3  # the reel, under the shaft
    reel = BONE if kind == "carved" else PALE
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if dx * dx + dy * dy <= 5:
                lay.px(rx + dx, ry + dy, reel[3] if dx + dy < 0 else reel[2] if dx + dy < 2 else reel[1])
    lay.px(rx, ry, reel[0]); lay.px(rx + 3, ry + 1, reel[1]); lay.px(rx + 4, ry + 2, reel[2])    # its hub and its crank
    for t in (0.45, 0.62, 0.8):                                    # line guides
        x, y, _ = pts[int(n * t)]
        lay.px(x + 1, y + 2, reel[2])
    if kind == "carved":                                           # the butt: a plain fish's head
        for dy in range(-2, 3):
            for dx in range(-3, 3):
                if (dx / 3.0) ** 2 + (dy / 2.4) ** 2 <= 1:
                    lay.px(P0[0] - 1 + dx, P0[1] + 1 + dy, CARV[4] if dx + dy < -2 else CARV[3] if dx + dy < 1 else CARV[2])
        lay.px(P0[0] - 2, P0[1], BONE[3]); lay.px(P0[0] - 3, P0[1] + 2, CARV[0]); lay.px(P0[0] - 2, P0[1] + 2, CARV[0])
    lay.rim(wood[0])
    tx, ty = int(round(P2[0])), int(round(P2[1]))                  # the line from the tip, swaying a little, and the hook
    sway = (0, 0, 1, 1, 0, 0, -1, -1)[f % 8]
    lc = GLOW if kind == "glowing" else pal("3a3a3a 8a8a80 c8c8b8 e8e8dc ffffff")
    hk = GLOW if kind == "glowing" else BONE + BONE[-1:]
    for q in range(1, 15):
        x = tx + round(sway * q / 14.0)
        c = lc[2]
        if kind == "glowing" and (q + f * 2) % 8 < 2:
            c = lc[4]                                              # light running down the line
        line.px(x, ty + q, c)
    hx, hy = tx + sway, ty + 15
    for (dx, dy) in ((0, 0), (0, 1), (0, 2), (-1, 3), (-2, 3), (-3, 2), (-3, 1)):
        line.px(hx + dx, hy + dy, hk[3])
    line.px(hx - 3, hy, hk[2])
    if kind == "glowing":
        if f % 8 in (2, 3, 4):
            for d in ((2, 2), (-5, 2), (-1, 6)):
                line.px(hx + d[0], hy + d[1], GLOW[3])
        for i, (x, y, t) in enumerate(pts):                        # the pulse running up the shaft
            if t > 0.26 and (i - f * 4) % 32 < 4:
                lay.px(x, y, GLOW[4] if (i - f * 4) % 32 in (1, 2) else GLOW[3])
        line.rim(GLOW[0])
    else:
        line.rim((40, 34, 26, 255))
    return over(line.a, lay.a)


WATER = pal("1c4a8a 3a7cc8 7cb8f0 c8e8ff")
IRONB = pal("14161c 3a3e4a 6a7080")
STARG = pal("7a5008 d8a018 ffd83a fff4a0 ffffff")


def bobber(f, kind):
    """A bobber on the water: it rides up and down, and rings spread from it. lantern: a tiny lantern afloat, its
    light breathing. star: a small star afloat, sparks dropping onto it from above."""
    lay, water = layer(), layer()
    bob = (0, 0, 1, 1, 1, 0, 0, -1)[f % 8]
    cx, wy = 16, 22
    for ring in range(2):                                          # the rings on the water
        r = 3 + ((f + ring * 4) % 8) * 1.4
        for k in range(48):
            a = k * math.pi / 24
            if (k + ring) % 3 == 0 or r > 12:
                continue
            water.px(cx + r * math.cos(a), wy + r * 0.42 * math.sin(a), WATER[3] if r < 7 else WATER[2] if r < 10 else WATER[1])
    y = wy + bob
    if kind == "lantern":
        for dx in (-1, 0, 1, 2):
            lay.px(cx + dx - 1, y - 9, IRONB[2])                   # the cap and its ring
        lay.px(cx, y - 11, IRONB[2]); lay.px(cx - 1, y - 10, IRONB[1]); lay.px(cx + 1, y - 10, IRONB[1])
        breath = (2, 3, 3, 2, 2, 1, 1, 2)[f % 8]
        for dy in range(-8, -2):
            for dx in range(-2, 3):
                c = FLAME[3] if abs(dx) < 1 and -7 <= dy <= -4 and breath > 1 else FLAME[2] if abs(dx) < 2 else FLAME[1]
                if abs(dx) == 2 and dy in (-8, -3):
                    continue
                lay.px(cx + dx, y + dy, c)
        for dy in range(-8, -2):
            lay.px(cx - 2, y + dy, IRONB[1]) if dy % 5 == 0 else None
        for dx in range(-3, 4):
            lay.px(cx + dx, y - 2, IRONB[2] if dx < 2 else IRONB[1]); lay.px(cx + dx, y - 1, IRONB[1])
        lay.rim(IRONB[0])
        glow = layer()
        for d in ((-5, -5), (5, -5), (0, -14), (-4, -10), (4, -10)):
            if breath >= 2:
                glow.px(cx + d[0], y + d[1], FLAME[2] if breath == 3 else FLAME[1])
        return over(water.a, lay.a, glow.a)
    for k in range(5):                                             # the star: five points
        a = -math.pi / 2 + k * 2 * math.pi / 5
        for q in range(0, 6):
            w = 1 if q < 3 else 0
            for d in range(-w, w + 1):
                lay.px(cx + q * math.cos(a) - d * math.sin(a), y - 5 + q * math.sin(a) + d * math.cos(a), STARG[3] if q < 2 else STARG[2] if q < 4 else STARG[1])
    lay.px(cx, y - 5, STARG[4]); lay.px(cx - 1, y - 6, STARG[4])
    lay.rim(STARG[0])
    sp = layer()
    for k in range(3):                                             # sparks dropping onto it
        t = (f + k * 3) % 8
        sx, sy = cx - 6 + k * 6 - t * (k - 1) * 0.6, y - 26 + t * 2.4
        if sy < y - 11:
            sp.px(sx, sy, STARG[4]); sp.px(sx, sy - 1, STARG[3]); sp.px(sx, sy - 2, STARG[2])
    if f % 8 in (3, 4):
        for d in ((-8, -5), (8, -5), (0, -13)):
            sp.px(cx + d[0], y + d[1], STARG[4])
    return over(water.a, lay.a, sp.a)


def fishing(f):
    return {"rod_glowing": rod(f, "glowing"), "rod_carved": rod(f, "carved"), "bobber_lantern": bobber(f, "lantern"), "bobber_star": bobber(f, "star")}


# ------------------------------------------------------------------------------------------------ the chat emblems
EMB = {
    "k": "2a1c10", "g": "a87818", "y": "e8a020", "Y": "ffd84a", "W": "fff8d0", "S": "8a98b4", "L": "e4ecfa", "b": "7a4a22",
    "r": "b02a2a", "R": "e05a4a", "s": "9a9ea8", "T": "c8ccd4", "d": "5e626e", "n": "1c2030",
}
EMBLEMS = {
    "emblem_lantern": ["....kkkk....", "...k....k...", "...kkkkkk...", "..kggggggk..", "..kgyYYygk..", "..kgYWWYgk..", "..kgYWWYgk..", "..kgyYYygk..", "..kggggggk..", "...kkkkkk...", "..kggggggk..", "..kkkkkkkk.."],
    "emblem_sword": ["..........kk", ".........kLk", "........kLSk", ".......kLSk.", "......kLSk..", ".....kLSk...", "kk..kLSk....", "kgkkLSk.....", ".kggSk......", ".kbggk......", "kbk.kgk.....", "kk...kk....."],
    "emblem_tower": [".....kk.....", "....kRrk....", "...kRrrrk...", "..kkkkkkkk..", "...kTssdk...", "...kTsYdk...", "...kTssdk...", "..kkTssdkk..", "..kTTssddk..", "..kTTnnsdk..", ".kTTTnnsddk.", ".kkkkkkkkkk."],
    "emblem_star": [".....kk.....", "....kWYk....", "....kWYk....", "kkkkWWYYkkkk", "kWWWWWYYYYyk", ".kWWWYYYYyk.", "..kWYYYYyk..", "..kWYYYyyk..", ".kWYYkkYyyk.", ".kWYk..kyyk.", "kYyk....kyyk", "kkk......kkk"],
}


def emblems(f):
    out = {}
    for name, rows in EMBLEMS.items():
        a = np.zeros((12, 12, 4), np.uint8)
        for y, row in enumerate(rows):
            for x, ch in enumerate(row):
                if ch != ".":
                    a[y, x] = pal(EMB[ch])[0]
        out[name] = a
    return out


# ------------------------------------------------------------------------------------------------ the title frames
SILV = pal("2a3040 5a6680 94a2bc d0dcee ffffff")
IVY = pal("163a14 2e6a24 54a03c 8cd060")
VINE = pal("3a2410 6a4a24")


def title_frame(kind, text="Wolfsbane"):
    """A border round a chosen title, 100 x 21. gilt: a doubled gold line, lozenge corners and a red stone at the head.
    silver: a steel bar above and below with pointed ends and rivets. ivy: a vine that winds round it, in leaf."""
    W, H = 100, 21
    lay = layer(W, H)
    if kind == "gilt":
        for x in range(4, W - 4):
            for y, c in ((1, 3), (2, 1), (H - 3, 2), (H - 2, 1)):
                lay.px(x, y, GILT[c])
        for y in range(4, H - 4):
            for x, c in ((1, 3), (2, 1), (W - 3, 2), (W - 2, 1)):
                lay.px(x, y, GILT[c])
        for (cx, cy) in ((3, 3), (W - 4, 3), (3, H - 4), (W - 4, H - 4)):         # lozenge corners
            for dy in range(-3, 4):
                for dx in range(-3, 4):
                    if abs(dx) + abs(dy) <= 3:
                        lay.px(cx + dx, cy + dy, GILT[4] if dx + dy < -1 else GILT[3] if dx + dy < 1 else GILT[2] if abs(dx) + abs(dy) < 3 else GILT[1])
        for dy in range(-2, 3):                                                    # the stone at the head
            for dx in range(-3, 4):
                if abs(dx) * 0.7 + abs(dy) <= 2.2:
                    lay.px(W // 2 + dx, 2 + dy, (255, 150, 140, 255) if dx + dy < -1 else (200, 40, 50, 255) if dx + dy < 2 else (120, 16, 30, 255))
        lay.rim(GILT[0])
    elif kind == "silver":
        for x in range(8, W - 8):
            for y, c in ((1, 4), (2, 3), (3, 1), (H - 4, 3), (H - 3, 2), (H - 2, 1)):
                lay.px(x, y, SILV[c])
            if x % 12 == 2:
                lay.px(x, 2, SILV[0]); lay.px(x, H - 3, SILV[0])                  # rivets
        for s, ex in ((-1, 8), (1, W - 9)):                                        # pointed ends that close the sides
            for k in range(0, 8):
                yy0, yy1 = 1 + k, H - 2 - k
                for y in (yy0, yy1):
                    lay.px(ex + s * k, y, SILV[3] if y < H // 2 else SILV[2]); lay.px(ex + s * k, y + (1 if y < H // 2 else -1), SILV[1])
            lay.px(ex + s * 8, H // 2, SILV[4])
        lay.rim(SILV[0])
    else:
        for x in range(2, W - 2):                                                  # the vine, above and below, winding
            for base, ph in ((2, 0.0), (H - 3, math.pi)):
                w_ = round(math.sin(x / 5.0 + ph) * 1.0)
                y = base + (min(0, w_) if base == 2 else max(0, w_))   # it winds outward only, away from the word
                lay.px(x, y, VINE[1]); lay.px(x, y + 1, VINE[0])
        for y in range(3, H - 3):
            lay.px(2 + round(math.sin(y / 2.0)), y, VINE[1]); lay.px(W - 3 + round(math.sin(y / 2.0 + 2)), y, VINE[1])
        k = 0
        for x in range(6, W - 8, 9):                                               # leaves lying along the vine, turn about, never reaching in
            for base, ph in ((2, 0.0), (H - 3, math.pi)):
                w_ = round(math.sin(x / 5.0 + ph))
                y = base + (min(0, w_) if base == 2 else max(0, w_))
                out_ = -1 if base == 2 else 1                                      # which way is away from the word
                yy = y + out_ if (k % 2 == 0) else y
                for (dx, c) in ((0, 1), (1, 2), (2, 3), (3, 2), (4, 1)):
                    lay.px(x + dx, yy, IVY[c])
                for (dx, c) in ((1, 2), (2, 2), (3, 1)):
                    lay.px(x + dx, yy + out_, IVY[c])
            k += 1
        lay.rim(IVY[0])
    word = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(word)
    tw = d.textlength(text)
    d.text(((W - tw) // 2, 5), text, fill=(240, 232, 208, 255))
    wa = np.array(word)
    ys, xs = np.nonzero(wa[..., 3])
    box = (xs.min() - 1, ys.min() - 1, xs.max() + 1, ys.max() + 1)                 # the word, and a clear pixel round it on every side
    a = lay.a.copy()
    TOUCH[kind] = int((a[box[1]:box[3] + 1, box[0]:box[2] + 1, 3] > 0).sum())
    a[box[1]:box[3] + 1, box[0]:box[2] + 1] = 0
    return np.array(Image.alpha_composite(Image.fromarray(a), word))


TOUCH = {}


def frames_(f):
    return {"frame_" + k: title_frame(k) for k in ("gilt", "silver", "ivy")}


GROUPS = {"graves": ("Gravestones and the candle ring", graves, 12, 130),
          "fishing": ("Rod looks and bobbers", fishing, 8, 130),
          "emblems": ("Chat emblems, 12 x 12", emblems, 1, 500),
          "frames": ("Title frames", frames_, 1, 500)}


def build(key):
    title, fn, n, ms = GROUPS[key]
    d = OUT / ("sh4_small_" + key)
    d.mkdir(parents=True, exist_ok=True)
    for old in d.glob("*.png"):
        old.unlink()
    sets = [fn(f) for f in range(n)]
    names = list(sets[0])
    hmax = max(a.shape[0] for a in sets[0].values())
    wmax = max(a.shape[1] for a in sets[0].values())
    z = 4 if wmax <= 32 else 3
    pad = 8
    cw = wmax + 2 * pad
    W = 150 + cw * 2 + cw * z + 40
    rowh = max(hmax * z + 2 * pad, 30)
    H = 28 + len(names) * (rowh + 6)
    films = []
    for f in range(n):
        im = Image.new("RGBA", (W, H), PANEL)
        dr = ImageDraw.Draw(im)
        dr.text((10, 8), f"{title}: game size on grey | on dark ground | {z} times", fill=(235, 235, 235, 255))
        for r, name in enumerate(names):
            a = sets[f][name]
            if f == 0 or n == 1:
                Image.fromarray(a).save(d / f"{name}.png")
            if n > 1:
                Image.fromarray(a).save(d / f"{name}_{f:02d}.png")
            y = 28 + r * (rowh + 6)
            dr.text((10, y + rowh // 2 - 5), name.replace("_", " "), fill=(210, 210, 210, 255))
            x = 150
            for s, bg in ((1, GREY), (1, DARK), (z, GREY)):
                tile = Image.new("RGBA", ((a.shape[1] + 2 * pad) * s if s == 1 else a.shape[1] * s + 2 * pad, a.shape[0] * s + 2 * pad if s > 1 else rowh), bg)
                pic = Image.fromarray(a).resize((a.shape[1] * s, a.shape[0] * s), Image.NEAREST)
                tile.alpha_composite(pic, ((tile.width - pic.width) // 2, (tile.height - pic.height) // 2))
                im.alpha_composite(tile, (x, y))
                x += (cw if s == 1 else 0) + 8
        films.append(im)
    if n > 1:
        films[0].save(d / "film.png", save_all=True, append_images=films[1:], duration=ms, loop=0, disposal=1)
    films[0].save(d / "sheet.png")
    if n > 1:
        ch = [int((np.array(films[i]) != np.array(films[(i + 1) % n])).any(axis=-1).sum()) for i in range(n)]
        note = f"loop: {n} frames of {ms} ms; pixels changed frame to frame {min(ch[:-1])} to {max(ch[:-1])}, last back to first {ch[-1]}"
    else:
        note = "still pictures"
    sizes = "; ".join(f"{k} {int((v[..., 3] > 0).any(axis=0).sum())} x {int((v[..., 3] > 0).any(axis=1).sum())} px" for k, v in sets[0].items())
    if key == "frames":
        sizes += "; frame pixels found inside the word's box with one clear pixel round it, before clearing: " + ", ".join(f"{k} {v}" for k, v in TOUCH.items())
    (d / "checks.txt").write_text(note + "\nsizes drawn: " + sizes + "\n", encoding="utf8")
    print(key + ": " + note + " | " + sizes)


if __name__ == "__main__":
    for key in (sys.argv[1:] or list(GROUPS)):
        build(key)
