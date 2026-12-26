#!/usr/bin/env python3
"""HL9, the Hornguard, ONE picture facing east (Jay, 2026-12-25, on the recoloured brute: "to similar with just a
recolor"; he liked the colour and concept of sketch C: bronze plate, a horned helm with a face behind it, ox-red
cloth, tower shield and mace; a guard in a shield wall, more army than beast).

No big Tibia figure carries a shield, so the base (a heavy brute who walks with a club) lends only the stance, the
camera and the bulk. Ours: the tower shield held in front of him, the horned great helm, the ox-red cloak over the
back, the flanged mace in the near fist, bronze plate. The base is read from the local Tibia files when this runs and
nothing made from it is committed.

  python art/sketches/hl9_hornguard_shield.py      # -> .local/review/hl9/east/
"""
from __future__ import annotations

import colorsys
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "workbench"))
from pl4_cousins_finish import H, LINE, font, spike  # noqa: E402
from pl4_drowned_east import inside, tone, cell, outline  # noqa: E402

OUT = ROOT / ".local" / "review" / "hl9" / "east"
BASE = 1212
BRONZE = H("#2c1c0c #4a3214 #6e4c1c #94692a #b88a3c #d8ac58 #f0d088")
OXRED = H("#2a0808 #461010 #681818 #8c2420 #b03a2c")
LEATH = H("#140e0a #241810 #38261a #503826")
IRON = H("#16181c #2a2e36 #444a56 #666e7c #8e98a6 #c0c8d2")
BONE = H("#5a4c38 #8a7a5c #b8a888 #e0d4b8")
CLOAK = [(22, 12), (30, 7), (38, 8), (41, 14), (36, 22), (30, 30), (24, 37), (17, 40), (14, 30), (16, 18)]
HELM = [(35, 13), (38, 9), (44, 8), (49, 10), (51, 15), (51, 23), (48, 27), (39, 27), (35, 23)]
SHIELD = [(52, 17), (55, 14), (60, 14), (63, 17), (63, 36), (60, 41), (55, 41), (52, 37)]


def base():
    import construct as C
    return np.array(C.tibia_look(BASE).frames["E"][0]).copy()


def fill(a, poly, shade):
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    for y in range(max(0, min(ys)), min(64, max(ys) + 1)):
        for x in range(max(0, min(xs)), min(64, max(xs) + 1)):
            if inside(poly, x + .5, y + .5):
                a[y, x] = (*shade(x, y), 255)


def guard():
    w = base()
    a = w.copy()
    kind = np.full((64, 64), "", "U4")
    lum = np.zeros((64, 64))
    for y, x in zip(*np.nonzero(w[..., 3] > 0)):
        r, g, b = (int(c) for c in w[y, x, :3])
        h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        h *= 360
        lum[y, x] = l = 0.299 * r + 0.587 * g + 0.114 * b
        club = x <= 36 and y <= 31 and x + y <= 62      # the club and the hump behind the head
        if club:
            kind[y, x] = "x"                       # the club: gone, he carries a mace
        elif l < 26:
            kind[y, x] = "o"
        elif 55 <= h <= 150 and s > 0.2:
            kind[y, x] = "br"                      # hide: bronze plate
        elif h >= 280 or h < 12:
            kind[y, x] = "red"                     # wrappings: ox-red cloth
        elif s < 0.22:
            kind[y, x] = "ir"
        else:
            kind[y, x] = "le"
    for k, ramp, lo, hi in (("br", BRONZE, 2, 5), ("red", OXRED, 1, 4), ("ir", OXRED, 1, 4), ("le", OXRED, 0, 3)):
        m = kind == k
        if not m.any():
            continue
        p0, p1 = np.percentile(lum[m], 4), np.percentile(lum[m], 96)
        for y, x in zip(*np.nonzero(m)):
            a[y, x, :3] = tone(ramp, (lum[y, x] - p0) / max(1.0, p1 - p0), lo, hi)
    a[kind == "o", :3] = LINE
    a[kind == "x"] = 0
    before = a.copy()
    # the horned great helm, a face behind the eye-slot
    fill(a, HELM, lambda x, y: tone(BRONZE, 0.80 - ((x - 36) * .018 + (y - 9) * .040), 1, 6))
    for x in range(36, 51):
        a[14, x, :3] = BRONZE[2]                                                 # the brow band
    for y in range(17, 22):                                                      # the slot, and the face in it
        for x in range(43, 51):
            a[y, x, :3] = (22, 12, 10) if y in (17, 21) or x == 43 else (58, 34, 26)
    a[19, 46, :3] = a[19, 49, :3] = (255, 214, 120)                              # his eyes
    for y in range(22, 27):
        a[y, 47, :3] = BRONZE[1]                                                 # the breathing slits
        a[y, 49, :3] = BRONZE[1]
    horn = (BONE[3], BONE[2], BONE[0])
    spike(a, [(38, 12), (34, 10), (31, 6), (31, 1)], 4.2, 1.0, horn)             # the near horn
    spike(a, [(49, 11), (53, 9), (56, 5), (56, 1)], 3.6, 1.0, horn)              # the far horn
    # the mace in the near fist: haft up over the shoulder, a flanged iron head
    iron = (IRON[5], IRON[3], IRON[1])
    spike(a, [(30, 36), (25, 28), (20, 21), (17, 15)], 2.6, 2.6, (BRONZE[5], BRONZE[3], BRONZE[1]))
    for cx, cy, r in ((15, 11, 5.0),):
        for y in range(3, 20):
            for x in range(6, 25):
                d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
                if d <= r:
                    a[y, x] = (*tone(IRON, 0.85 - d / r * .5 - ((x - cx) + (y - cy)) / 14, 1, 5), 255)
    # the tower shield, held in front of him
    def sh(x, y):
        rim = not all(inside(SHIELD, x + .5 + dx, y + .5 + dy) for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2)))
        if rim:
            return tone(BRONZE, 0.85 - (y - 14) * .012, 3, 6)
        return tone(OXRED, 0.85 - (y - 14) * .02, 1, 4)
    fill(a, SHIELD, sh)
    a[26:29, 56:59, :3] = BRONZE[5]                                              # the boss, its only mark
    mine = (a != before).any(2) & (a[..., 3] > 0)
    pd = np.pad(mine, 1)
    near = pd[:-2, 1:-1] | pd[2:, 1:-1] | pd[1:-1, :-2] | pd[1:-1, 2:]
    a[near & (a[..., 3] == 0)] = (*LINE, 255)
    for poly in (SHIELD, HELM):                                                  # a dark line where shield and helm cross the body
        for y in range(64):
            for x in range(64):
                if not inside(poly, x + .5, y + .5) and before[y, x, 3] and not mine[y, x]:
                    if any(inside(poly, x + .5 + dx, y + .5 + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                        a[y, x, :3] = LINE
    return a


def simple():
    """Jay, 2026-12-25, on the first shield picture: "its to busy, i cant tell what im looking at." So: one glance at
    game size, a big horned soldier with a shield. Two colours in large areas, one helm with two clear horns, one
    plain shield on the far arm so body and legs show, one mace held clear, no cloak. Stance from a big upright
    Tibia biped (look 55)."""
    import construct as C
    w = np.array(C.tibia_look(55).frames["E"][0]).copy()
    a = w.copy()
    TAB = [(23, 27), (40, 22), (49, 29), (48, 42), (31, 46), (23, 38)]
    lum = np.zeros((64, 64))
    op = w[..., 3] > 0
    for y, x in zip(*np.nonzero(op)):
        r, g, b = (int(c) for c in w[y, x, :3])
        lum[y, x] = 0.299 * r + 0.587 * g + 0.114 * b
    p0, p1 = np.percentile(lum[op], 10), np.percentile(lum[op], 96)
    for y, x in zip(*np.nonzero(op)):
        t = (lum[y, x] - p0) / (p1 - p0)
        if lum[y, x] < 34:
            a[y, x, :3] = LINE
        elif inside(TAB, x + .5, y + .5):
            a[y, x, :3] = tone(OXRED, t, 1, 4)                      # the ox-red tabard: one large area
        else:
            a[y, x, :3] = tone(BRONZE, t, 1, 5)                     # bronze plate everywhere else
    before = a.copy()
    HELM = [(4, 9), (8, 5), (16, 4), (22, 7), (25, 13), (24, 21), (20, 26), (9, 26), (4, 20)]
    fill(a, HELM, lambda x, y: tone(BRONZE, 0.92 - ((x - 5) * .012 + (y - 4) * .030), 2, 6))
    for x in range(15, 25):                                         # one dark eye-slot, looking east
        for y in (15, 16):
            if inside(HELM, x + .5, y + .5):
                a[y, x, :3] = (20, 10, 8)
    a[15, 21, :3] = a[15, 23, :3] = (255, 220, 130)
    horn = (BONE[3], BONE[2], BONE[0])
    spike(a, [(7, 9), (3, 6), (1, 2), (2, 0)], 4.6, 1.2, horn)      # two clear horns
    spike(a, [(20, 6), (25, 4), (28, 1), (28, 0)], 4.6, 1.2, horn)
    SH = [(39, 5), (44, 2), (50, 3), (53, 7), (53, 21), (49, 27), (43, 26), (39, 21)]
    def sh(x, y):
        edge_ = not all(inside(SH, x + .5 + dx, y + .5 + dy) for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2)))
        return tone(BRONZE, 0.8 - (y - 2) * .02, 3, 6) if edge_ else tone(OXRED, 0.85 - (y - 4) * .03, 1, 4)
    fill(a, SH, sh)                                                 # one plain tower shield on the far arm
    a[13:16, 45:48, :3] = BRONZE[5]                                 # its boss, the only mark
    spike(a, [(57, 38), (59, 33), (60, 29)], 2.4, 2.4, (BRONZE[5], BRONZE[3], BRONZE[1]))   # a mace, held clear
    for y in range(22, 31):
        for x in range(56, 64):
            dd = ((x - 60) ** 2 + (y - 26) ** 2) ** 0.5
            if dd <= 3.2:
                a[y, x] = (*tone(IRON, 0.9 - dd / 5 - ((x - 60) + (y - 26)) / 12, 2, 5), 255)
    mine = (a != before).any(2) & (a[..., 3] > 0)
    pd = np.pad(mine, 1)
    near = pd[:-2, 1:-1] | pd[2:, 1:-1] | pd[1:-1, :-2] | pd[1:-1, 2:]
    a[near & (a[..., 3] == 0)] = (*LINE, 255)
    for poly in (SH, HELM):
        for y in range(64):
            for x in range(64):
                if not inside(poly, x + .5, y + .5) and before[y, x, 3] and not mine[y, x]:
                    if any(inside(poly, x + .5 + dx, y + .5 + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                        a[y, x, :3] = LINE
    return a, w


def main():
    OUT2 = OUT.parent / "east_simple"
    OUT2.mkdir(parents=True, exist_ok=True)
    f, w = guard(), base()
    Image.fromarray(f).save(OUT2 / "E_0.png")
    im = Image.new("RGBA", (720, 450), (50, 50, 54, 255))
    d = ImageDraw.Draw(im)
    d.text((16, 8), "The Hornguard, facing east", fill="white", font=font(19))
    d.text((16, 40), "GAME SIZE", fill="white", font=font(12))
    im.alpha_composite(cell(f, 1), (16, 58))
    im.alpha_composite(cell(f, 2), (100, 58))
    d.text((270, 40), "enlarged", fill="white", font=font(12))
    im.alpha_composite(cell(f, 6), (270, 58))
    im.convert("RGB").save(OUT2 / "sheet.png")
    wk = Image.new("RGBA", (2 * 260, 260), (128, 128, 128, 255))
    wk.alpha_composite(cell(outline(w), 4), (0, 0))
    wk.alpha_composite(cell(outline(f), 4), (260, 0))
    wk.convert("RGB").save(OUT2 / "outline_pair_working.png")
    p, q = w[..., 3] > 0, f[..., 3] > 0
    print("outline: %d px only in the base, %d px only in ours, %d shared" % ((p & ~q).sum(), (q & ~p).sum(), (p & q).sum()))
    print(OUT2 / "sheet.png")


def main_first():
    OUT.mkdir(parents=True, exist_ok=True)
    f, w = guard(), base()
    Image.fromarray(f).save(OUT / "E_0.png")
    im = Image.new("RGBA", (720, 450), (50, 50, 54, 255))
    d = ImageDraw.Draw(im)
    d.text((16, 8), "The Hornguard, facing east", fill="white", font=font(19))
    d.text((16, 40), "GAME SIZE", fill="white", font=font(12))
    im.alpha_composite(cell(f, 1), (16, 58))
    im.alpha_composite(cell(f, 2), (100, 58))
    d.text((270, 40), "enlarged", fill="white", font=font(12))
    im.alpha_composite(cell(f, 6), (270, 58))
    im.convert("RGB").save(OUT / "sheet.png")
    wk = Image.new("RGBA", (2 * 260, 260), (128, 128, 128, 255))
    wk.alpha_composite(cell(outline(w), 4), (0, 0))
    wk.alpha_composite(cell(outline(f), 4), (260, 0))
    wk.convert("RGB").save(OUT / "outline_pair_working.png")
    p, q = w[..., 3] > 0, f[..., 3] > 0
    print("outline: %d px only in the base, %d px only in ours, %d shared" % ((p & ~q).sum(), (q & ~p).sum(), (p & q).sum()))
    print(OUT / "sheet.png")


if __name__ == "__main__":
    main()
