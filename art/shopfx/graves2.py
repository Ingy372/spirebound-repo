"""Nine more gravestones (Jay, 2026-12-28: "add a few more tough looking ones, some pretty ones, and some silly ones
too"), 32 x 32 each, lit from the left like the approved three, which stay as they are.
  python art/shopfx/graves2.py"""
from __future__ import annotations

import math

import small
from small import layer, GRANITE, MARBLE, WHITE, GILT, MOSS
from kit import hsh, pal, seg

BASALT = pal("0c0c12 22232c 3c3e4a 5a5e6c 80869a")
IRON = pal("0e1016 2a2e3a 525a6c 8a94a8 c8d0de")
STEEL = pal("1a2030 465068 7c8aa4 b4c2d8 ffffff")
ROSE = pal("5a0a1a a81830 e03c50 ff8a94")
LEAF = pal("163a14 2e6a24 54a03c")
PINKM = pal("7a5a6a b890a4 e4c4d0 f8e4ec ffffff")
SKY = pal("44587c 7c94bc b4c8e4 e0ecfa ffffff")
CRYS = pal("3a2a7a 6a50c8 a088f0 d4c8ff ffffff")
DIRT = pal("2a1a0c 4e3418 74522a 9a7440")
BOOT = pal("1e120a 3e2614 6a4424 94683a")
WOODP = pal("2a1808 5a3a16 8a6028 b88a44 dcb870")
DUCKY = pal("7a5a08 d8a418 ffd83a fff08a ffffff")
BONE = pal("5a5040 a89c80 dcd4bc fffaea")


def rows(lay, rr, p, speck=0.0, seed=1):
    """Fill rows (y, x0, x1) with stone: lit on the left, shaded on the right, the first row its lit top."""
    for n, (y, x0, x1) in enumerate(rr):
        for x in range(x0, x1 + 1):
            t = 3 if x <= x0 + 1 else 1 if x >= x1 - 2 else 2
            if n == 0:
                t = 4
            h = hsh(x, y, seed)
            if speck and h > 1 - speck:
                t = min(4, t + 1)
            elif speck and h < speck:
                t = max(0, t - 1)
            lay.px(x, y, p[t])


def oval(lay, cx, cy, rx, ry, p, speck=0.0, seed=1):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            e = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if e <= 1:
                d = (x - cx) / rx * 0.7 + (y - cy) / ry * 0.7
                t = 4 if d < -0.75 else 3 if d < -0.25 else 2 if d < 0.4 else 1
                h = hsh(x, y, seed)
                if speck and h < speck:
                    t = max(0, t - 1)
                lay.px(x, y, p[min(len(p) - 1, t)])


def tough_sword(f):
    """A rough dark boulder with a greatsword driven into it point first: the hilt is the marker."""
    lay = layer()
    oval(lay, 16, 23, 11, 6.5, BASALT, 0.2, 3)
    for (x, y) in ((9, 20), (10, 19), (21, 21), (22, 22), (14, 26)):
        lay.px(x, y, BASALT[0])
    for y in range(6, 21):                                         # the blade
        lay.px(15, y, STEEL[4] if y % 7 else STEEL[3]); lay.px(16, y, STEEL[2]); lay.px(17, y, STEEL[1])
    for x in range(10, 23):                                        # the guard
        lay.px(x, 6, GILT[3] if x < 16 else GILT[2]); lay.px(x, 7, GILT[1])
    lay.px(10, 8, GILT[2]); lay.px(22, 8, GILT[1])
    for y in range(1, 6):
        lay.px(15, y, BOOT[3] if y % 2 else BOOT[2]); lay.px(16, y, BOOT[2] if y % 2 else BOOT[1]); lay.px(17, y, BOOT[1])
    for (x, y, c) in ((15, 0, 3), (16, 0, 2), (17, 0, 1), (16, -1, 3)):
        lay.px(x, y + 1, GILT[c]) if y >= 0 else None
    if f % 8 in (2, 3):
        lay.px(13, 10, STEEL[4]); lay.px(14, 9, STEEL[4]); lay.px(14, 11, STEEL[4])   # a glint on the blade
    return lay.rim(BASALT[0]).a


def tough_iron(f):
    """A black basalt slab bound with two iron bands and rivets, an iron spike at each shoulder, a round shield boss."""
    lay = layer()
    rr = [(5, 11, 20), (6, 9, 22)] + [(y, 8, 23) for y in range(7, 27)] + [(27, 6, 25), (28, 6, 25), (29, 5, 26)]
    rows(lay, rr, BASALT, 0.12, 7)
    for by in (10, 23):                                            # the bands
        for x in range(8, 24):
            lay.px(x, by, IRON[3] if x < 14 else IRON[2]); lay.px(x, by + 1, IRON[1])
            if x % 4 == 1:
                lay.px(x, by, IRON[4])
    for sx in (9, 22):                                             # the spikes
        for k in range(4):
            lay.px(sx, 5 - k, IRON[4] if sx < 16 else IRON[2]); lay.px(sx + (1 if sx < 16 else -1), 5 - k, IRON[2]) if k < 2 else None
    for dy in range(-3, 4):                                        # the boss
        for dx in range(-3, 4):
            if dx * dx + dy * dy <= 10:
                lay.px(16 + dx, 17 + dy, IRON[4] if dx + dy < -2 else IRON[3] if dx + dy < 1 else IRON[2] if dx * dx + dy * dy < 9 else IRON[1])
    lay.px(16, 17, IRON[0])
    return lay.rim(BASALT[0]).a


def tough_cairn(f):
    """A cairn of piled stones with a horned war helm set on top."""
    lay = layer()
    for (cx, cy, rx, ry, s) in ((10, 27, 5, 3, 1), (21, 27, 6, 3, 2), (15, 26, 5, 3.5, 3), (12, 22, 5, 3, 4), (20, 22, 5, 3.2, 5), (16, 18, 5, 3, 6)):
        part = layer(); oval(part, cx, cy, rx, ry, GRANITE, 0.15, s); lay.a = small.over(lay.a, part.rim(GRANITE[0]).a)
    helm = layer()
    oval(helm, 16, 11, 5, 4.5, IRON)
    for x in range(11, 22):
        helm.px(x, 14, IRON[3] if x < 16 else IRON[1])
    helm.px(16, 12, IRON[0]); helm.px(16, 13, IRON[0]); helm.px(15, 13, IRON[0]); helm.px(17, 13, IRON[0])     # the eye slit
    for s in (-1, 1):                                              # the horns
        for k, (dx, dy) in enumerate(((5, 0), (6, -1), (7, -2), (7, -3), (7, -4), (6, -5))):
            helm.px(16 + s * dx, 9 + dy, BONE[3] if s < 0 else BONE[2]); helm.px(16 + s * dx, 10 + dy, BONE[1]) if k < 3 else None
    lay.a = small.over(lay.a, helm.rim(IRON[0]).a)
    return lay.a


def pretty_heart(f):
    """A heart of pale rose marble on a plinth, a red rose with its leaves laid across the foot."""
    lay = layer()
    for y in range(4, 24):
        for x in range(5, 27):
            u, v = (x - 16) / 10.0, (13 - y) / 10.0 + 0.15
            if (u * u + v * v - 0.55) ** 3 - u * u * v ** 3 * 1.2 <= 0:
                d = u * 0.8 - v * 0.6
                t = 4 if d < -0.75 else 3 if d < -0.2 else 2 if d < 0.45 else 1
                lay.px(x, y, PINKM[t])
    for (x, y) in ((11, 8), (12, 7), (10, 9)):
        lay.px(x, y, PINKM[4])                                     # the shine
    for li, (x0, y0, n) in enumerate(((12, 12, 9), (13, 15, 7), (14, 18, 5))):
        for i in range(n):
            if i % 4 != 3:
                lay.px(x0 + i, y0, GILT[3] if (f // 2 + i + li) % 9 else GILT[4])
    rows(lay, [(24, 8, 24), (25, 8, 24), (26, 7, 25), (27, 7, 25)], PINKM)
    lay.rim(PINKM[0])
    rose = layer()
    for (x, y, c) in ((9, 26, 2), (10, 25, 3), (10, 26, 2), (11, 26, 1), (10, 27, 1), (9, 25, 2), (11, 25, 1), (9, 27, 0)):
        rose.px(x, y, ROSE[c])
    for i in range(9):
        rose.px(12 + i, 27 - (i // 4), LEAF[1])
    for (x, y) in ((14, 25), (15, 25), (17, 27), (18, 27)):
        rose.px(x, y, LEAF[2])
    return small.over(lay.a, rose.rim(LEAF[0]).a)


def pretty_wings(f):
    """A slender pale blue stone between two small white wings, a gold star at its head that twinkles."""
    lay = layer()
    rr = [(6, 14, 17), (7, 13, 18)] + [(y, 12, 19) for y in range(8, 26)] + [(26, 10, 21), (27, 10, 21), (28, 9, 22)]
    rows(lay, rr, SKY)
    for li, (x0, y0, n) in enumerate(((14, 14, 4), (13, 17, 6), (14, 20, 4))):
        for i in range(n):
            lay.px(x0 + i, y0, SKY[0])
    lay.rim(SKY[0])
    wings = layer()
    for s in (-1, 1):
        for k in range(5):                                         # five feathers, the highest longest
            L = 9 - k * 1.5
            for q in range(int(L)):
                x = 16 + s * (4 + q)
                y = 9 + k * 3 - int(q * (0.9 - k * 0.15))
                wings.px(x, y, WHITE[4] if s < 0 else WHITE[3]); wings.px(x, y + 1, WHITE[2] if s < 0 else WHITE[1])
    wings.rim(WHITE[0])
    star = layer()
    tw = f % 8 in (0, 1, 2)
    for (dx, dy) in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)) + (((2, 0), (-2, 0), (0, 2), (0, -2)) if tw else ()):
        star.px(15 + dx, 10 + dy, GILT[4] if dx == 0 and dy == 0 else GILT[3])
    return small.over(wings.a, lay.a, star.a)


def pretty_crystal(f):
    """A cluster of lavender crystal growing from a low stone, a glint passing from point to point."""
    lay = layer()
    rows(lay, [(26, 8, 24), (27, 7, 25), (28, 6, 26), (29, 6, 26)], GRANITE, 0.12, 2)
    lay.rim(GRANITE[0])
    cr = layer()
    for (cx, top, hw, base) in ((11, 13, 2, 27), (21, 11, 2, 27), (16, 3, 3, 27)):
        for y in range(top, base):
            w = min(hw, (y - top) // 2)
            for x in range(cx - w, cx + w + 1):
                t = 4 if x == cx - w and y > top + 2 else 3 if x < cx else 2 if x < cx + w else 1
                cr.px(x, y, CRYS[t])
        if (f // 2) % 4 == (cx % 3):
            for d in ((0, -2), (-2, 0), (2, 0), (0, 2)):
                cr.px(cx + d[0], top + 1 + d[1], CRYS[4])
    return small.over(lay.a, cr.rim(CRYS[0]).a)


def silly_boots(f):
    """Someone went in head first: a mound of earth with two boots sticking out of it, soles up, one twitching."""
    lay = layer()
    oval(lay, 16, 25, 12, 5, DIRT, 0.2, 4)
    lay.rim(DIRT[0])
    b = layer()
    kick = 1 if f % 8 in (3, 4) else 0
    TROU = pal("1a2450 30448a 4c68b8")
    for (x0, s_, lean) in ((11, -1, 0), (19, 1, kick)):
        for y in range(16, 23):                                    # a trouser leg out of the earth
            for x in range(3):
                b.px(x0 + x, y, TROU[2] if x == 0 else TROU[1] if x == 1 else TROU[0])
        for y in range(10, 16):                                    # the boot's shaft, its cuff turned down
            for x in range(-1 if y > 13 else 0, 4):
                b.px(x0 + x + (lean if y < 13 else 0), y, BOOT[3] if x <= 0 else BOOT[2] if x < 3 else BOOT[1])
        for x in range(4):
            b.px(x0 - 1 + x + (1 if x0 > 15 else 0), 15, BOOT[3] if x < 2 else BOOT[1])
        for k in range(6):                                         # the foot, pointing outward, sole to the sky
            x = x0 + 1 + s_ * k + lean
            b.px(x, 9, BOOT[2] if k < 5 else BOOT[1]); b.px(x, 8, BOOT[3] if k < 5 else BOOT[2])
            b.px(x, 7, (150, 140, 120, 255) if k % 2 else (112, 104, 90, 255))        # the sole and its studs
        b.px(x0 + 1 - s_ + lean, 8, BOOT[1]); b.px(x0 + 1 - s_ + lean, 9, BOOT[1])     # the heel
    return small.over(lay.a, b.rim(BOOT[0]).a)


def silly_brb(f):
    """A crooked wooden board on a stake, three letters painted on it: BRB."""
    lay = layer()
    for y in range(12, 30):
        lay.px(15, y, WOODP[3]); lay.px(16, y, WOODP[2]); lay.px(17, y, WOODP[1])
    for y in range(0, 10):
        for x in range(0, 23):
            yy = 5 + y + (x - 11) // 6                             # it hangs a little askew
            lay.px(5 + x, yy, WOODP[4] if y == 0 else WOODP[3] if (y % 3) else WOODP[2])
            if x in (0, 22) or y == 9:
                lay.px(5 + x, yy, WOODP[1])
    font = {"B": ["###.", "#..#", "###.", "#..#", "###."], "R": ["###.", "#..#", "###.", "#.#.", "#..#"]}
    for i, ch in enumerate("BRB"):
        skew = (9 + i * 6 - 11) // 6                               # each letter keeps its shape and sits on the board's slant
        for r, row in enumerate(font[ch]):
            for c, v in enumerate(row):
                if v == "#":
                    lay.px(8 + i * 6 + c, 7 + r + skew, (24, 14, 8, 255))
    lay.px(6, 5, IRON[4]); lay.px(26, 8, IRON[4])                  # the nails
    for (x, y, t) in ((13, 29, 1), (14, 29, 2), (18, 29, 1), (19, 29, 2), (12, 29, 0)):
        lay.px(x, y, MOSS[t])
    return lay.rim(WOODP[0]).a


def silly_duck(f):
    """A stone plinth with a rubber duck set on it in place of an urn; it rocks."""
    lay = layer()
    rows(lay, [(17, 9, 22), (18, 9, 22)] + [(y, 11, 20) for y in range(19, 26)] + [(26, 9, 22), (27, 9, 22), (28, 8, 23)], GRANITE, 0.12, 5)
    for i in range(6):
        if i != 3:
            lay.px(13 + i, 22, GRANITE[0])
    lay.rim(GRANITE[0])
    d = layer()
    rock = (0, 0, 1, 1, 0, 0, -1, -1)[f % 8]
    oval(d, 15, 13, 5.5, 3.6, DUCKY)
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if dx * dx + dy * dy <= 5:
                d.px(19 + dx + rock, 8 + dy, DUCKY[4] if dx + dy < -2 else DUCKY[3] if dx + dy < 1 else DUCKY[2])
    d.px(20 + rock, 7, (20, 16, 12, 255))
    d.px(22 + rock, 8, (255, 140, 40, 255)); d.px(23 + rock, 8, (220, 100, 20, 255)); d.px(22 + rock, 9, (220, 100, 20, 255))
    d.px(10, 11, DUCKY[3]); d.px(9, 10, DUCKY[3])                  # the tail
    return small.over(lay.a, d.rim(DUCKY[0]).a)


def graves2(f):
    return {"tough_sword_in_stone": tough_sword(f), "tough_iron_bound": tough_iron(f), "tough_helm_cairn": tough_cairn(f),
            "pretty_rose_heart": pretty_heart(f), "pretty_winged": pretty_wings(f), "pretty_crystal": pretty_crystal(f),
            "silly_boots": silly_boots(f), "silly_brb_sign": silly_brb(f), "silly_duck_plinth": silly_duck(f)}


small.GROUPS["graves2"] = ("Nine more gravestones: three tough, three pretty, three silly", graves2, 8, 140)

if __name__ == "__main__":
    small.build("graves2")
