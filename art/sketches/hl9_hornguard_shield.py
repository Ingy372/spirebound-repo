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
SHIELD = [(45, 24), (48, 21), (54, 20), (59, 22), (61, 26), (61, 52), (58, 58), (53, 61), (48, 58), (45, 52)]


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
        club = x <= 33 and y <= 30 and not (55 <= h <= 150 and s > 0.25)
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
    for k, ramp, lo, hi in (("br", BRONZE, 0, 6), ("red", OXRED, 0, 4), ("ir", IRON, 1, 5), ("le", LEATH, 0, 3)):
        m = kind == k
        if not m.any():
            continue
        p0, p1 = np.percentile(lum[m], 4), np.percentile(lum[m], 96)
        for y, x in zip(*np.nonzero(m)):
            a[y, x, :3] = tone(ramp, (lum[y, x] - p0) / max(1.0, p1 - p0), lo, hi)
    a[kind == "o", :3] = LINE
    a[kind == "x"] = 0
    before = a.copy()
    # plate seams on the near arm and the thigh, so the bronze reads as armour, not skin
    for (x0, y0), (x1, y1) in (((23, 43), (35, 41)), ((25, 50), (38, 49)), ((27, 56), (40, 56))):
        for i in range(x1 - x0 + 1):
            x, y = x0 + i, round(y0 + (y1 - y0) * i / (x1 - x0))
            if a[y, x, 3] and kind[y, x] == "br":
                a[y, x, :3] = BRONZE[1]
                if a[y + 1, x, 3] and kind[y + 1, x] == "br":
                    a[y + 1, x, :3] = BRONZE[6]
    # the ox-red cloak over the back
    fill(a, CLOAK, lambda x, y: tone(OXRED, 0.75 - ((30 - x) * .035 + (y - 8) * .022) - (0.25 if (x + 2 * y) % 9 == 0 else 0), 0, 4))
    for i in range(14, 37):                                                      # its bronze hem
        y = round(40 - (i - 14) * 0.6)
        if 0 <= y < 64 and inside(CLOAK, i + .5, y - .5):
            a[y - 1, i, :3] = BRONZE[4]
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
    for pts in ([(15, 6), (15, 3)], [(10, 11), (7, 11)], [(20, 11), (23, 10)], [(11, 7), (9, 5)], [(19, 7), (21, 5)], [(11, 15), (9, 17)]):
        spike(a, pts, 2.6, 1.0, iron)                                            # the flanges
    # the tower shield, held in front of him
    def sh(x, y):
        rim = not all(inside(SHIELD, x + .5 + dx, y + .5 + dy) for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2)))
        if rim:
            return tone(BRONZE, 0.85 - (y - 20) * .012 - (x - 45) * .02, 2, 6)
        return tone(OXRED, 0.80 - (y - 22) * .014 - (x - 46) * .03, 0, 4)
    fill(a, SHIELD, sh)
    for pts in ([(53, 44), (50, 40), (49, 35), (50, 31)], [(53, 44), (56, 40), (57, 35), (56, 31)]):
        spike(a, pts, 2.6, 1.0, (BRONZE[6], BRONZE[5], BRONZE[3]))              # the horns blazoned on it
    a[45:47, 52:55, :3] = BRONZE[5]                                              # the boss
    for x, y in ((48, 25), (58, 25), (48, 54), (58, 54)):
        a[y, x, :3] = BRONZE[6]                                                  # rivets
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


def main():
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
