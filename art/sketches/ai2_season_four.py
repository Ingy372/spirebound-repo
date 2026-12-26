#!/usr/bin/env python3
"""AI2i2, the once-a-season monsters: Thimble the Hedge Queen, Mattock the Old Digger, the Walking Cairn and the
Unrelieved Watchman, ONE picture each facing east. All four are drawn by hand in flat tones with no Tibia figure
under them (so they read at game size: JAY_SAID, scattered single pixels read as noise).

  python art/sketches/ai2_season_four.py      # -> .local/review/season2/<name>/sheet.png
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "workbench"))
from pl4_cousins_finish import LINE, font, spike  # noqa: E402
from pl4_drowned_east import cell  # noqa: E402
from hl9_hornguard_human import flat  # noqa: E402

OUT = ROOT / ".local" / "review" / "season2"
SPINE = [(38, 26, 18), (70, 48, 30), (110, 78, 46), (156, 118, 72), (214, 186, 132), (246, 232, 196)]
FACE = [(120, 84, 56), (176, 132, 92), (222, 184, 140), (244, 220, 184)]
STEEL = [(60, 66, 78), (110, 118, 132), (168, 176, 188), (222, 228, 236), (252, 254, 255)]
FUR = [(34, 34, 40), (62, 62, 70), (96, 96, 104), (136, 136, 142), (180, 180, 184)]
PALE = [(128, 128, 134), (184, 184, 188), (226, 226, 228), (250, 250, 250)]
BRASS = [(110, 72, 20), (176, 124, 36), (232, 184, 70)]
GLOW = [(255, 170, 50), (255, 222, 120), (255, 250, 220)]
STONE = [(52, 48, 46), (86, 80, 74), (124, 116, 106), (160, 152, 138), (196, 188, 172), (226, 220, 206)]
SPEC = [(22, 52, 62), (44, 96, 108), (84, 148, 156), (136, 196, 198), (192, 232, 228), (236, 252, 248)]
DARK = [(14, 16, 22), (30, 34, 44), (52, 58, 70)]


def edge(a):
    op = a[..., 3] > 0
    pd = np.pad(op, 1)
    near = pd[:-2, 1:-1] | pd[2:, 1:-1] | pd[1:-1, :-2] | pd[1:-1, 2:]
    a[near & ~op] = (*LINE, 255)
    return a


def box(a, x0, y0, x1, y1, c):
    a[y0:y1 + 1, x0:x1 + 1] = (*c, 255)


def thimble():
    """A hedgehog the size of a pony, a silver thimble worn as a crown."""
    a = np.zeros((64, 64, 4), np.uint8)
    for x0, y0 in ((27, 56), (36, 57), (47, 57), (53, 55)):
        flat(a, [(x0, y0), (x0 + 5, y0), (x0 + 6, y0 + 5), (x0 - 1, y0 + 5)], FACE, (1, 0))
    body = [(19, 52), (21, 42), (27, 34), (37, 29), (47, 30), (54, 36), (57, 44), (56, 54), (49, 58), (29, 58), (21, 56)]
    tips = (SPINE[5], SPINE[4], SPINE[2])
    cx, cy = 40, 50
    for k in range(13):                                              # the spines along its back, drawn first so the body covers their roots
        t = math.radians(188 + k * 12.5)
        bx, by = cx + 17 * math.cos(t), cy + 19 * math.sin(t)
        spike(a, [(bx, by), (bx + 5 * math.cos(t), by + 5 * math.sin(t)), (bx + 9 * math.cos(t) - 1, by + 9 * math.sin(t))], 3.0, 1.0, tips)
    flat(a, body, SPINE, (3, 2, 1))
    for row, (r, n) in enumerate(((12, 7), (6, 5))):                 # two inner rows of spines as short strokes
        for k in range(n):
            t = math.radians(200 + k * (140 / (n - 1)))
            x, y = int(cx + r * math.cos(t)), int(cy - 2 + (r + 1) * math.sin(t))
            for i in range(3):
                a[y - i, x - i, :3] = SPINE[4 if i else 5]
            a[y + 1, x + 1, :3] = SPINE[0]
    flat(a, [(50, 41), (56, 40), (61, 46), (61, 50), (56, 53), (50, 52)], FACE, (3, 2, 1))   # the face
    box(a, 60, 46, 61, 47, DARK[0])                                  # nose
    box(a, 55, 44, 56, 45, DARK[0])                                  # eye
    a[44, 55, :3] = (255, 255, 255)
    flat(a, [(50, 38), (53, 37), (54, 41), (51, 42)], FACE, (2, 0))  # ear
    flat(a, [(50, 37), (51, 29), (57, 29), (59, 37)], STEEL, (4, 3, 2), lit=(1, 0))   # the thimble
    for y in (31, 33):
        for x in range(52, 58, 2):
            a[y, x + (y // 2) % 2, :3] = STEEL[1]                    # its dimples
    a[36:38, 50:60] = (*STEEL[4], 255)                               # its rim
    a[37, 50:60, :3] = STEEL[2]
    return edge(a)


def mattock():
    """A grey-muzzled badger with iron claws and a miner's lamp tangled in its fur."""
    a = np.zeros((64, 64, 4), np.uint8)
    flat(a, [(21, 54), (28, 54), (29, 61), (20, 61)], FUR, (1, 0))   # hind leg
    flat(a, [(45, 53), (52, 53), (53, 60), (45, 60)], FUR, (1, 0))   # foreleg
    flat(a, [(16, 51), (20, 43), (30, 38), (43, 38), (51, 42), (54, 50), (51, 57), (23, 58)], FUR, (4, 3, 2))   # the body
    for x in range(22, 52, 4):                                       # a shaggy belly, not a straight edge
        flat(a, [(x, 55), (x + 4, 55), (x + 2, 59)], FUR, (1, 0))
    for x, y in ((21, 42), (26, 39), (32, 37), (38, 37), (44, 38)):  # fur tufts standing off its back
        spike(a, [(x, y + 1), (x - 2, y - 1), (x - 4, y - 2)], 2.4, 1.0, (FUR[4], FUR[3], FUR[1]))
    spike(a, [(17, 50), (13, 49), (10, 50)], 3.0, 1.2, (FUR[3], FUR[2], FUR[0]))   # a stub of a tail
    for x, y in ((24, 46), (30, 48), (46, 47), (27, 51), (47, 51)):
        a[y:y + 3, x, :3] = FUR[1]                                   # strokes of coarse fur
        a[y + 1:y + 4, x + 1, :3] = FUR[1]
    flat(a, [(49, 41), (55, 39), (61, 45), (61, 49), (56, 52), (49, 51)], PALE, (3, 2, 1))   # the head, white
    flat(a, [(49, 42), (54, 41), (60, 46), (58, 48), (53, 45), (49, 46)], DARK, (1, 0))      # the black stripe through the eye
    a[44, 54] = (255, 220, 120, 255)                                 # eye
    box(a, 60, 46, 61, 47, DARK[0])                                  # nose
    box(a, 57, 49, 60, 50, FUR[4])                                   # the grey muzzle
    flat(a, [(49, 38), (52, 37), (53, 41), (50, 42)], DARK, (1, 0))  # ear
    a[37, 50:52] = (*PALE[3], 255)
    claw = (STEEL[3], STEEL[2], STEEL[0])
    for pts in ([(51, 59), (55, 59), (59, 58)], [(51, 60), (56, 61), (60, 61)], [(50, 61), (54, 62), (58, 62)]):
        spike(a, pts, 1.6, 1.0, claw)                                # iron claws
    for pts in ([(26, 60), (30, 61), (33, 61)], [(25, 61), (29, 62), (32, 62)]):
        spike(a, pts, 1.8, 1.0, claw)
    flat(a, [(31, 38), (34, 38), (36, 44), (33, 44)], BRASS, (1, 0))      # the lamp's strap, tangled over its back
    flat(a, [(42, 38), (45, 38), (43, 44), (40, 44)], BRASS, (1, 0))
    flat(a, [(34, 44), (42, 44), (43, 53), (33, 53)], BRASS, (2, 1, 0))   # the miner's lamp, hanging at its side
    box(a, 36, 46, 40, 51, GLOW[1])
    box(a, 37, 47, 39, 50, GLOW[2])
    flat(a, [(26, 39), (40, 37), (48, 39), (48, 41), (40, 39), (27, 41)], PALE, (2, 1))   # the pale stripe down its back
    return edge(a)


def cairn():
    """A pile of quarry stones that stands up, with a cracked foreman's lantern for a heart."""
    a = np.zeros((64, 64, 4), np.uint8)
    stones = [
        ([(22, 31), (30, 29), (32, 40), (26, 43), (21, 38)], (3, 2, 1)),          # far shoulder
        ([(20, 43), (27, 42), (29, 52), (22, 54)], (2, 1, 0)),                    # far fist
        ([(33, 55), (42, 53), (45, 60), (38, 63), (32, 61)], (3, 2, 1)),          # feet
        ([(47, 55), (56, 54), (59, 60), (52, 63), (46, 61)], (2, 1, 0)),
        ([(33, 44), (46, 41), (58, 44), (59, 54), (46, 57), (34, 55)], (4, 3, 2)),   # the lower body
        ([(31, 30), (44, 26), (57, 29), (60, 42), (46, 45), (32, 43)], (5, 4, 2)),   # the chest
        ([(39, 16), (48, 14), (55, 19), (54, 26), (44, 28), (38, 23)], (5, 3, 2)),   # the head
        ([(43, 10), (49, 9), (51, 14), (45, 15)], (4, 3, 2)),                        # the top stone
        ([(55, 31), (61, 32), (62, 42), (56, 43)], (4, 3, 1)),                       # near shoulder
        ([(56, 43), (62, 42), (62, 53), (56, 54)], (3, 2, 1)),                       # near fist
    ]
    for poly, tones in stones:
        flat(a, poly, STONE, tones)
    box(a, 41, 31, 50, 41, BRASS[0])                                 # the lantern in its chest
    box(a, 42, 32, 49, 40, GLOW[0])
    box(a, 43, 33, 48, 39, GLOW[1])
    box(a, 44, 34, 46, 37, GLOW[2])
    for x, y in ((48, 32), (47, 33), (47, 34), (46, 35), (47, 36), (46, 37), (45, 38), (45, 39), (44, 40)):
        a[y, x, :3] = DARK[0]                                        # the crack across its glass
    box(a, 44, 20, 45, 21, GLOW[1])                                  # two lit eye cracks
    box(a, 50, 20, 51, 21, GLOW[1])
    for x, y in ((35, 47), (36, 48), (52, 46), (53, 47), (38, 34), (37, 35), (55, 36), (56, 37)):
        a[y, x, :3] = STONE[1]                                       # a few chisel marks, two pixels each
    return edge(a)


def watchman():
    """A ghost guard still on his last watch, his lantern long out."""
    a = np.zeros((64, 64, 4), np.uint8)
    flat(a, [(37, 39), (45, 34), (52, 35), (55, 41), (55, 52), (53, 59), (50, 55), (47, 62), (44, 56), (41, 61), (38, 54), (36, 47)],
         SPEC, (3, 2, 1))                                            # the cloak, its hem in rags, no feet under it
    for x, y in ((40, 43), (44, 45), (49, 43), (46, 50), (51, 49)):
        a[y:y + 3, x, :3] = SPEC[1]                                  # folds
    flat(a, [(40, 27), (46, 25), (51, 27), (52, 32), (48, 36), (42, 36), (39, 32)], DARK, (1, 0))   # the empty face
    box(a, 46, 30, 47, 31, SPEC[5])                                  # two cold eyes
    box(a, 50, 30, 51, 31, SPEC[5])
    flat(a, [(41, 23), (46, 18), (51, 21), (52, 26), (45, 24)], SPEC, (5, 4, 3))                    # the kettle helm's dome
    flat(a, [(36, 28), (45, 23), (55, 25), (55, 28), (45, 27), (38, 31)], SPEC, (5, 4, 2))          # its brim
    flat(a, [(37, 40), (41, 39), (41, 49), (37, 50)], SPEC, (3, 2))                                 # the arm that hangs
    box(a, 37, 49, 40, 51, SPEC[4])                                  # its hand
    flat(a, [(34, 53), (42, 53), (42, 61), (34, 61)], DARK, (2, 1, 0))                              # the dead lantern
    box(a, 36, 55, 40, 59, DARK[0])
    a[55:60, 38, :3] = DARK[2]
    box(a, 37, 52, 39, 52, DARK[2])
    box(a, 57, 8, 58, 62, SPEC[2])                                   # the halberd's shaft
    a[8:63, 58, :3] = SPEC[1]
    spike(a, [(57.5, 9), (57.5, 5), (57.5, 2)], 2.4, 1.0, (SPEC[5], SPEC[4], SPEC[2]))              # its spike
    flat(a, [(59, 9), (62, 11), (62, 20), (59, 22)], SPEC, (5, 4, 3))                               # its blade
    flat(a, [(56, 12), (52, 15), (56, 18)], SPEC, (5, 3))                                           # its hook
    flat(a, [(50, 38), (54, 37), (58, 41), (57, 44), (52, 43)], SPEC, (4, 3))                       # the arm that holds it
    box(a, 55, 41, 60, 44, SPEC[5])                                  # the fist closed round the shaft
    a[44, 55:61, :3] = SPEC[2]
    return edge(a)


FIGS = (("thimble", "Thimble, the Hedge Queen", thimble), ("mattock", "Mattock, the Old Digger", mattock),
        ("walking_cairn", "The Walking Cairn", cairn), ("watchman", "The Unrelieved Watchman", watchman))


def main():
    for name, title, fn in FIGS:
        f = fn()
        (OUT / name).mkdir(parents=True, exist_ok=True)
        Image.fromarray(f).save(OUT / name / "E_0.png")
        im = Image.new("RGBA", (700, 470), (50, 50, 54, 255))
        d = ImageDraw.Draw(im)
        d.text((16, 8), title + ", facing east", fill="white", font=font(19))
        d.text((16, 40), "GAME SIZE", fill="white", font=font(12))
        im.alpha_composite(cell(f, 1), (16, 58))
        im.alpha_composite(cell(f, 2), (100, 58))
        d.text((270, 40), "enlarged", fill="white", font=font(12))
        im.alpha_composite(cell(f, 6), (270, 58))
        im.convert("RGB").save(OUT / name / "sheet.png")
    al = Image.new("RGB", (700 * 2, 470 * 2))
    for i, (name, _, _) in enumerate(FIGS):
        al.paste(Image.open(OUT / name / "sheet.png"), ((i % 2) * 700, (i // 2) * 470))
    al.save(OUT / "four_working.png")
    print(OUT / "four_working.png")


if __name__ == "__main__":
    main()
