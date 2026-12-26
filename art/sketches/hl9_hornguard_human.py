#!/usr/bin/env python3
"""HL9, the Hornguard, ONE picture facing east, human-sized (the lead, 2026-12-26: a common garrison soldier met in
groups in Floor 2's labyrinth, not a boss; Jay on the big tries: "i dont know what im looking at").

The base is a Tibia soldier who already carries a shield on one arm and a one-handed weapon in the other fist
(look 281); his anatomy and grip are left alone. Ours: the red helm turns bronze and grows two horns in place of its crest, the shield
turns ox-red with a bronze rim, the chest a bronze breastplate over ox-red, and the weapon's head becomes a mace's
on the same haft in the same fist. The base is read from the local Tibia files when this runs; nothing made from it is committed.

  python art/sketches/hl9_hornguard_human.py      # -> .local/review/hl9/east_human/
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
from pl4_cousins_finish import LINE, font, spike  # noqa: E402
from pl4_drowned_east import inside, tone, cell, outline  # noqa: E402
from hl9_hornguard_shield import BRONZE, OXRED, IRON, BONE  # noqa: E402

OUT = ROOT / ".local" / "review" / "hl9" / "east_human"


TORSO = [(44, 35), (56, 34), (60, 40), (58, 49), (47, 50), (43, 43)]
SHIELD = [(30, 38), (42, 37), (44, 44), (42, 50), (36, 53), (31, 49)]


def guard():
    import construct as C
    w = np.array(C.tibia_look(281).frames["E"][0]).copy()
    a = w.copy()
    kind = np.full((64, 64), "", "U5")
    lum = np.zeros((64, 64))
    for y, x in zip(*np.nonzero(w[..., 3] > 0)):
        r, g, b = (int(c) for c in w[y, x, :3])
        h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        h *= 360
        lum[y, x] = l = 0.299 * r + 0.587 * g + 0.114 * b
        gold = 30 <= h <= 60 and s > 0.5 and v > 0.6
        if gold and (y <= 29 or (x <= 36 and y <= 37)):
            kind[y, x] = "x"                                           # the old crest: gone, horns go there
        elif y >= 55 and x <= 46 and (s < 0.25 and v > 0.6):
            kind[y, x] = "x"                                           # the old weapon's head
        elif l < 30:
            kind[y, x] = "o"
        elif gold:
            kind[y, x] = "trim"
        elif 90 <= h <= 150 and s > 0.6:
            kind[y, x] = "eye"
        elif (h <= 10 or h >= 350) and s > 0.8 and v > 0.5 and y <= 41:
            kind[y, x] = "helm"                                        # the red helm: bronze
        elif inside(SHIELD, x + .5, y + .5):
            kind[y, x] = "field"
        elif y >= 54 and x <= 46:
            kind[y, x] = "haft"
        elif inside(TORSO, x + .5, y + .5):
            kind[y, x] = "plate"                                       # a bronze breastplate
        else:
            kind[y, x] = "red"                                         # the rest of his plate: ox-red cloth
    for k, ramp, lo, hi in (("helm", BRONZE, 3, 6), ("trim", BRONZE, 3, 6), ("plate", BRONZE, 1, 5), ("field", OXRED, 2, 4),
                            ("red", OXRED, 1, 4), ("haft", BRONZE, 2, 4)):
        m = kind == k
        if m.any():
            p0, p1 = np.percentile(lum[m], 4), np.percentile(lum[m], 96)
            for y, x in zip(*np.nonzero(m)):
                a[y, x, :3] = tone(ramp, (lum[y, x] - p0) / max(1.0, p1 - p0), lo, hi)
    legs = (kind == "red") & (np.arange(64)[:, None] >= 51)
    a[legs, :3] = np.clip(a[legs, :3].astype(int) + 34, 0, 255).astype(np.uint8)   # his legs stand lighter than his body
    a[kind == "o", :3] = LINE
    a[kind == "eye", :3] = (255, 220, 130)
    a[kind == "x"] = 0
    for y, x in zip(*np.nonzero(kind == "o")):                         # outline left hanging where crest and weapon head were
        if y <= 37 or (y >= 55 and x <= 47):
            if not any(kind[y + j, x + i] not in ("", "o", "x") for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= x + i < 64 and 0 <= y + j < 64):
                a[y, x] = 0
    before = a.copy()
    horn = (BONE[3], BONE[2], BONE[0])
    spike(a, [(38, 31), (35, 28), (35, 24), (37, 22)], 2.8, 1.0, horn)     # two horns on the helm
    spike(a, [(44, 30), (46, 27), (48, 24), (51, 23)], 2.8, 1.0, horn)
    for y in range(64):                                                    # the shield, drawn whole and plain on the near arm
        for x in range(64):
            if inside(SHIELD, x + .5, y + .5):
                edge_ = not all(inside(SHIELD, x + .5 + i, y + .5 + j) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                a[y, x] = (*(tone(BRONZE, 0.9 - (y - 37) * .03, 3, 6) if edge_ else tone(OXRED, 0.95 - (y - 38) * .04 - (x - 30) * .02, 2, 4)), 255)
    spike(a, [(46, 50), (43, 54), (41, 57)], 2.2, 2.2, (BRONZE[5], BRONZE[3], BRONZE[1]))   # the haft, from his fist
    for y in range(52, 64):                                                # a mace head on the haft below his fist
        for x in range(33, 47):
            dd = ((x - 39.5) ** 2 + (y - 58.5) ** 2) ** 0.5
            if dd <= 3.1:
                a[y, x] = (*tone(IRON, 0.95 - dd / 6 - ((x - 39.5) + (y - 58.5)) / 10, 1, 5), 255)
    for x, y in ((39, 55), (43, 58), (36, 58), (39, 62)):
        a[y, x] = (*IRON[5], 255)                                          # its studs
    mine = (a != before).any(2) & (a[..., 3] > 0)
    pd = np.pad(mine, 1)
    near = pd[:-2, 1:-1] | pd[2:, 1:-1] | pd[1:-1, :-2] | pd[1:-1, 2:]
    a[near & (a[..., 3] == 0)] = (*LINE, 255)
    for y in range(64):                                                    # a dark line where the shield crosses him
        for x in range(64):
            if not inside(SHIELD, x + .5, y + .5) and before[y, x, 3] and not mine[y, x]:
                if any(inside(SHIELD, x + .5 + i, y + .5 + j) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    a[y, x, :3] = LINE
    return a, w


def flat(a, poly, ramp, tones, lit=(1, 1)):
    """One part in two or three flat tones, lit from the upper left, with a dark line where it meets what is there."""
    xs, ys = [q[0] for q in poly], [q[1] for q in poly]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    had = a[..., 3] > 0
    ins = np.zeros((64, 64), bool)
    for y in range(max(0, y0), min(64, y1 + 1)):
        for x in range(max(0, x0), min(64, x1 + 1)):
            if inside(poly, x + .5, y + .5):
                ins[y, x] = True
                t = (lit[0] * (x - x0) + lit[1] * (y - y0)) / max(1, lit[0] * (x1 - x0) + lit[1] * (y1 - y0))
                a[y, x] = (*ramp[tones[min(len(tones) - 1, int(t * len(tones)))]], 255)
    pd = np.pad(ins, 1)
    near = pd[:-2, 1:-1] | pd[2:, 1:-1] | pd[1:-1, :-2] | pd[1:-1, 2:]
    a[near & ~ins & had, :3] = LINE


def guard2():
    """The lead, 2026-12-26: helm, size and shield stay; the body behind the shield was noise and the mace sat by
    his foot. So the body is drawn afresh in flat areas (one breastplate, one skirt, two legs with a gap, two
    boots), the weapon arm is one bronze shape in front of the chest with the mace upright from its fist at helm
    height, and the helm has a dark eye-slit pointing east."""
    a, w = guard()
    keep = np.zeros((64, 64), bool)
    for y in range(64):
        for x in range(64):
            keep[y, x] = (y <= 41 and x <= 47 and x + y <= 86) or inside(SHIELD, x + .5, y + .5)
    pd = np.pad(keep, 1)
    keep |= (pd[:-2, 1:-1] | pd[2:, 1:-1] | pd[1:-1, :-2] | pd[1:-1, 2:]) & (np.arange(64)[:, None] <= 41)
    a[~keep] = 0                                                           # the speckled body and the low mace: gone
    for y in range(41, 64):
        for x in range(29, 47):
            if not inside(SHIELD, x + .5, y + .5):
                a[y, x] = 0
    for y in range(32, 40):                                                # the helm's face plate, plain bronze, on the east side
        for x in range(41, 48):
            if a[y, x, 3] and x + y <= 85 and x + y >= 74:
                a[y, x, :3] = BRONZE[5 if y < 35 else 4]
    a[35, 43:48] = (20, 10, 8, 255)                                        # a dark eye-slit, pointing east
    a[36, 45:48] = (20, 10, 8, 255)
    a[35, 46] = (255, 220, 130, 255)
    flat(a, [(52, 53), (58, 52), (60, 58), (55, 60)], OXRED, (3, 2, 1))    # the far leg
    flat(a, [(55, 59), (61, 57), (63, 61), (56, 63)], BRONZE, (2, 1, 0))   # its boot
    flat(a, [(44, 55), (50, 54), (51, 60), (45, 61)], OXRED, (4, 3, 2))    # the near leg, a dark gap between the two
    flat(a, [(43, 60), (52, 60), (53, 64), (43, 64)], BRONZE, (2, 1, 0))   # its boot
    flat(a, [(43, 49), (58, 47), (60, 53), (44, 56)], OXRED, (4, 3, 2))    # one ox-red skirt
    flat(a, [(45, 38), (54, 36), (58, 41), (58, 48), (46, 50), (43, 44)], BRONZE, (6, 5, 3))   # one breastplate
    for x in range(45, 58):                                                # its belt
        if a[49, x, 3]:
            a[49, x, :3] = BRONZE[1]
    flat(a, [(52, 38), (56, 37), (59, 42), (58, 46), (54, 46), (52, 42)], BRONZE, (6, 4, 2))   # the weapon arm: shoulder and elbow
    flat(a, [(56, 41), (61, 39), (63, 42), (58, 45)], BRONZE, (5, 3))      # the forearm, forward
    a[39:42, 60:63] = (*BRONZE[6], 255)                                    # the fist
    a[41, 60:63, :3] = BRONZE[3]
    for y in range(31, 39):                                                # the haft, upright from the fist
        a[y, 61] = (*BRONZE[4], 255)
        a[y, 60] = (*BRONZE[2], 255)
    for y in range(24, 33):                                                # the mace's head, at helm height
        for x in range(56, 64):
            dd = ((x - 60.0) ** 2 + (y - 28.0) ** 2) ** 0.5
            if dd <= 3.3:
                a[y, x] = (*tone(IRON, 0.95 - dd / 6 - ((x - 60.0) + (y - 28.0)) / 10, 1, 5), 255)
    for y in range(64):                                                    # the shield again, on top, with its dark edge
        for x in range(64):
            if inside(SHIELD, x + .5, y + .5):
                continue
            if a[y, x, 3] and any(inside(SHIELD, x + .5 + i, y + .5 + j) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                a[y, x, :3] = LINE
    a[38:42, 59:63] = (232, 184, 142, 255)                                 # a bare fist round the haft, so the grip shows
    a[41, 59:63, :3] = (176, 122, 92)
    a[38:42, 58, :3] = LINE
    a[34:37, 42:48] = (20, 10, 8, 255)                                     # the eye-slit again, on top of everything
    a[35, 46] = (255, 220, 130, 255)
    op = a[..., 3] > 0
    pd = np.pad(op, 1)
    near = pd[:-2, 1:-1] | pd[2:, 1:-1] | pd[1:-1, :-2] | pd[1:-1, 2:]
    a[near & ~op] = (*LINE, 255)
    return a, w


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    f, w = guard2()
    Image.fromarray(f).save(OUT / "E_0.png")
    im = Image.new("RGBA", (720, 450), (50, 50, 54, 255))
    d = ImageDraw.Draw(im)
    d.text((16, 8), "The Hornguard, facing east", fill="white", font=font(19))
    d.text((16, 40), "GAME SIZE", fill="white", font=font(12))
    im.alpha_composite(cell(f, 1), (16, 58))
    im.alpha_composite(cell(f, 2), (100, 58))
    d.text((270, 40), "enlarged", fill="white", font=font(12))
    im.alpha_composite(cell(f, 9).crop((26 * 9, 21 * 9, 64 * 9, 64 * 9)), (270, 58))
    im.convert("RGB").save(OUT / "sheet.png")
    cell(f, 4).crop((96, 80, 256, 256)).convert("RGB").save(OUT / "naming_test.png")
    cell(f, 2).crop((48, 40, 128, 128)).convert("RGB").save(OUT / "naming_test_2x.png")
    wk = Image.new("RGBA", (2 * 260, 260), (128, 128, 128, 255))
    wk.alpha_composite(cell(outline(w), 4), (0, 0))
    wk.alpha_composite(cell(outline(f), 4), (260, 0))
    wk.convert("RGB").save(OUT / "outline_pair_working.png")
    p, q = w[..., 3] > 0, f[..., 3] > 0
    print("outline: %d px only in the base, %d only in ours, %d shared" % ((p & ~q).sum(), (q & ~p).sum(), (p & q).sum()))


if __name__ == "__main__":
    main()
