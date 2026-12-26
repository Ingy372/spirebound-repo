#!/usr/bin/env python3
"""AI2i2: the Glass Fox and Mattock drawn again, by hand and larger, after a fresh helper twice failed to name the
first versions (the fox read as ice shards, the badger as a turtle or a boar). No Tibia figure under either; these
replace the pictures made by ai2_glass_fox.py and the mattock() of ai2_season_four.py.

  python art/sketches/ai2_redraws.py      # -> .local/review/season2/{glass_fox,mattock}/{E_0.png,sheet.png}
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sh5_mounts import box, edge, flat, limb, shopkit  # noqa: E402  (hand-drawing helpers; they read no Tibia file)

OUT = HERE.parent.parent / ".local" / "review" / "season2"
ICE = [(28, 52, 92), (52, 96, 150), (92, 150, 204), (150, 204, 236), (208, 238, 250), (250, 254, 255)]
GLOW = [(255, 170, 50), (255, 222, 120), (255, 250, 220)]
FUR = [(34, 34, 40), (62, 62, 70), (96, 96, 104), (136, 136, 142), (180, 180, 184)]
PALE = [(128, 128, 134), (184, 184, 188), (226, 226, 228), (250, 250, 250)]
DARK = [(14, 16, 22), (30, 34, 44)]
BRASS = [(110, 72, 20), (176, 124, 36), (232, 184, 70)]
IRON = [(60, 66, 78), (110, 118, 132), (168, 176, 188)]


def fox():
    """A fox grown out of shard crystal, light moving inside it."""
    a = np.zeros((64, 64, 4), np.uint8)
    far = (ICE[1], ICE[0], ICE[0])
    limb(a, [(46, 48), (47, 55), (46, 61)], 2.4, 1.6, far)
    limb(a, [(27, 48), (25, 54), (27, 61)], 2.4, 1.6, far)
    flat(a, [(21, 42), (14, 38), (7, 32), (3, 33), (4, 40), (9, 46), (16, 48), (21, 46)], ICE, (5, 4, 3, 2))   # the brush
    flat(a, [(8, 32), (3, 33), (4, 38), (9, 36)], ICE, (5, 5), line=ICE[3])                                   # its white tip
    limb(a, [(5, 34), (3, 31), (2, 29)], 2.4, 1.0, (ICE[5], ICE[4], ICE[2]), line=None)                        # a blade off the tip
    for pts in ([(30, 39), (29, 35), (27, 32)], [(36, 39), (36, 34), (35, 31)], [(42, 38), (43, 34), (43, 31)]):
        limb(a, pts, 2.6, 1.0, (ICE[5], ICE[4], ICE[2]), line=None)                                           # three shards on its back
    flat(a, [(19, 44), (22, 39), (30, 37), (40, 38), (47, 36), (51, 40), (51, 46), (47, 50), (38, 51), (28, 50), (21, 48)], ICE, (4, 3, 2, 1), line=ICE[0])
    flat(a, [(45, 37), (49, 31), (54, 32), (55, 40), (52, 47), (48, 45)], ICE, (5, 4, 3), line=ICE[2])        # the chest
    flat(a, [(51, 27), (53, 19), (56, 26)], ICE, (3, 1))                                                       # far ear
    flat(a, [(47, 29), (52, 26), (57, 28), (62, 33), (62, 35), (57, 36), (51, 36), (47, 33)], ICE, (5, 4, 3), line=ICE[2])   # the head
    flat(a, [(46, 29), (48, 20), (52, 27)], ICE, (5, 3), line=ICE[2])                                          # near ear
    box(a, 49, 24, 49, 26, ICE[1])
    box(a, 61, 33, 62, 34, DARK[0])                                                                           # nose
    box(a, 55, 30, 56, 31, GLOW[1])                                                                           # a lit eye
    a[31, 56, :3] = DARK[0]
    for x, y in ((26, 47), (33, 46), (44, 45)):                                                               # cut faces catching the light
        for i in range(4):
            a[y - i, x + i, :3] = ICE[5]
    box(a, 37, 41, 41, 45, GLOW[0])                                                                           # the light at its heart
    box(a, 38, 42, 40, 44, GLOW[1])
    a[43, 39, :3] = GLOW[2]
    limb(a, [(48, 46), (49, 54), (48, 60)], 3.0, 2.0, (ICE[4], ICE[3], ICE[1]), line=ICE[1])
    limb(a, [(24, 47), (21, 53), (24, 60)], 3.4, 2.0, (ICE[4], ICE[3], ICE[1]), line=ICE[1])
    for x in (47, 23, 45, 26):
        box(a, x, 61, x + 2, 62, ICE[0])                                                                      # dark glass paws
    return edge(a)


def mattock():
    """A grey-muzzled badger with iron claws and a miner's lamp tangled in its fur."""
    a = np.zeros((64, 64, 4), np.uint8)
    far = (FUR[1], FUR[0], FUR[0])
    limb(a, [(44, 52), (45, 58), (44, 61)], 4.0, 3.0, far)
    limb(a, [(21, 52), (20, 58), (21, 61)], 4.0, 3.0, far)
    limb(a, [(13, 46), (9, 46), (7, 48)], 4.0, 2.0, (FUR[3], FUR[2], FUR[1]))                                   # a stub of a tail
    for tri in ([(18, 36), (16, 31), (22, 33)], [(28, 32), (28, 27), (33, 31)], [(38, 31), (40, 27), (43, 32)]):
        flat(a, tri, FUR, (4, 3), line=None)                                                                  # fur standing off its back
    flat(a, [(12, 48), (15, 38), (24, 32), (38, 31), (47, 34), (51, 42), (50, 52), (40, 56), (24, 56), (14, 54)], FUR, (4, 3, 2, 1), line=FUR[1])
    for x, y in ((20, 42), (26, 38), (30, 46), (24, 50), (46, 48)):
        a[y:y + 3, x, :3] = FUR[1]                                                                            # strokes of coarse fur
        a[y + 1:y + 4, x + 1, :3] = FUR[1]
    flat(a, [(35, 33), (38, 33), (39, 40), (36, 40)], BRASS, (1, 0), line=None)                                # the lamp's strap
    flat(a, [(42, 34), (45, 34), (43, 40), (40, 40)], BRASS, (1, 0), line=None)
    flat(a, [(36, 40), (43, 40), (44, 49), (35, 49)], BRASS, (2, 1, 0))                                        # the miner's lamp
    box(a, 37, 42, 42, 47, GLOW[1])
    box(a, 38, 43, 41, 46, GLOW[2])
    flat(a, [(45, 35), (46, 29), (50, 33)], DARK, (1, 0))                                                      # a black ear
    box(a, 46, 30, 47, 31, PALE[3])                                                                           # its white tip
    flat(a, [(44, 36), (50, 32), (56, 34), (62, 41), (62, 45), (57, 47), (49, 47), (44, 43)], PALE, (3, 2, 1), line=FUR[1])   # the white head
    flat(a, [(46, 35), (51, 33), (58, 38), (61, 42), (58, 42), (52, 39), (46, 38)], DARK, (1, 0), line=None)   # the black stripe, ear to nose
    flat(a, [(46, 42), (51, 43), (56, 46), (50, 47), (45, 44)], DARK, (1, 0), line=None)                       # the black cheek
    box(a, 54, 37, 55, 38, GLOW[1])                                                                           # eye
    box(a, 61, 42, 62, 43, DARK[0])                                                                           # nose
    box(a, 58, 44, 61, 45, FUR[4])                                                                            # the grey muzzle
    near = (FUR[2], FUR[1], FUR[0])
    limb(a, [(47, 50), (49, 56), (48, 59)], 5.0, 4.0, near)                                                    # short black legs
    limb(a, [(17, 50), (15, 56), (17, 59)], 5.0, 4.0, near)
    for x0 in (47, 16):                                                                                       # three iron claws on each near paw
        for i in range(3):
            limb(a, [(x0 + i * 2, 60), (x0 + 2 + i * 2, 62)], 1.6, 1.0, (IRON[2], IRON[1], IRON[0]), line=None)
    return edge(a)


def main():
    for name, title, fn in (("glass_fox", "The Glass Fox, facing east", fox), ("mattock", "Mattock, the Old Digger, facing east", mattock)):
        f = fn()
        Image.fromarray(f).save(OUT / name / "E_0.png")
        shopkit.sheet(f, title, OUT / name / "sheet.png")
        print(name, "lint:", shopkit.lint(f, glow=GLOW + [ICE[5]])[:6])
    al = Image.new("RGB", (1400, 560), (46, 46, 52))
    for i, n in enumerate(("glass_fox", "mattock")):
        al.paste(Image.open(OUT / n / "sheet.png"), (i * 700, 0))
    al.save(OUT / "two_working.png")


if __name__ == "__main__":
    main()
