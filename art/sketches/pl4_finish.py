#!/usr/bin/env python3
"""PL4, second step: Jay picked sketch A for all eight Floor 1 monsters ("lets go with artwork A", 2026-12-23).
Each A is finished here as ONE standing frame facing east, before any other view or walk is made.

  python art/sketches/pl4_finish.py [name ...]     # draws, writes the studio project art/studio/pl4_<name>/ and a
                                                   # numbered 12x picture to .local/review/pl4/finish/<name>.png
  python art/sketches/pl4_finish.py --sheet        # the eight on one sheet for the lead

Each figure is laid in part by part with the drawing kit (pixkit: outlined shapes, whole tone steps, a dark line where
one part lies over another), then finished by hand, pixel by pixel (the `fix` lists), and stored as a studio project
with one layer per part so the hand work goes on there.
"""
from __future__ import annotations

import math
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "art" / "workbench"))
from pixkit import H, Pix, big, path  # noqa: E402
from gridview import gridview  # noqa: E402

OUT = ROOT / ".local" / "review" / "pl4" / "finish"

IRON = H("#07070b #101118 #1a1c26 #272a37 #383c4c #4e5366 #6b7188 #9299b0")       # black plate
STEEL = H("#14171f #262b38 #3d4455 #596276 #7a8499 #9ea8ba #c4ccd9 #eef2f8")      # the door's bright steel
GOLD = H("#2c1803 #54300a #7f4e0e #ab7216 #d19a24 #eec044 #fbdf7c #fff6c4")
CRIMSON = H("#170406 #2c080b #450d11 #621318 #821c20 #a32a2a #c2443c #dc6a58")
GLOW = H("#5a2400 #8a3c00 #c05c04 #ea8a10 #ffb52c #ffd65c #ffee9c #fffbe0")
LEATHER = H("#150c07 #25160d #382215 #4e311f #66422b #80563a #9c6e4c #b98a64")
SKIN = H("#3a1c14 #5a2e20 #7e4530 #a46044 #c47f5e #dc9e7c #eebc9c #fad8be")
LINEN = H("#3c362c #5a5244 #7c7260 #a0957e #c2b79c #ddd4ba #efe8d4 #fbf8ec")
MUD = H("#110d09 #1f1811 #30261b #443627 #5a4835 #725d46 #8c755a #a88f72")
WOOD = H("#1a0e06 #2e1a0c #472a14 #63401f #80582e #9e7240 #bb8e58 #d6ac76")
WATCH = H("#1a0406 #32080a #500d0e #701514 #92201c #b33428 #cf5040 #e47860")
DROWN = H("#060d12 #0d1a22 #162a35 #23404d #345a68 #4a7784 #6898a2 #90bcc2")
WEED = H("#04140a #0a2612 #133c1c #1f5628 #307236 #489048 #6aae60 #94cc82")
RUST = H("#1a0904 #321208 #501e0c #722e12 #96441c #b8602c #d48246 #e8a66c")
COAL = H("#060505 #0e0c0c #1a1616 #282222 #383030 #4c4242 #645858 #807272")
VIOLET = H("#0c0418 #1a0a30 #2e1450 #482276 #68389e #8c58c2 #b282e0 #d8b6f6")
SPARK = H("#3a2c8c #5a48b8 #8070dc #a69cf0 #c8c2fa #e2defe #f4f2ff #ffffff")
STONE = H("#101213 #1e2122 #303435 #464b4a #5e6462 #7a807c #9a9f98 #bcc0b6")
CRYSTAL = H("#0a1c38 #12345e #1e5488 #3078b2 #4e9ed4 #7cc4ec #b0e2f8 #e4f8ff")
PLUM = H("#12060e #220c1a #38142a #501e3c #6c2c50 #8a4068 #a85c84 #c680a2")
GREEN = H("#04100a #0a1e12 #12301e #1c462c #2a5e3c #3c7a50 #569868 #78b684")
BRASS = H("#1c1404 #36280a #544010 #765c18 #9a7c24 #bc9e38 #d8be5a #eedc8a")


def ell_pts(cx, cy, rx, ry, n=24, a0=0, a1=360):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * k / n)))
            for k in range(n + 1)]


def ring(cx, cy, rx, ry, w=1.0):
    return Pix.m_ell(cx, cy, rx, ry) & ~Pix.m_ell(cx, cy, rx - w, ry - w)


def box(x0, y0, x1, y1):
    m = np.zeros((64, 64), bool)
    m[max(0, y0):y1 + 1, max(0, x0):x1 + 1] = True
    return m


FIGS = {}          # name -> (fn, layer groups: [(layer, [part names])])


def fig(name, groups):
    def deco(fn):
        FIGS[name] = (fn, groups)
        return fn
    return deco


# =====================================================================================================================
@fig("vault_warden", [("cape", ["cape"]), ("key", ["key_shaft", "key_bit", "key_bow", "arm_far", "hand_far"]),
                      ("legs", ["leg_far", "boot_far", "leg_near", "boot_near", "knee_near"]),
                      ("body", ["torso", "fauld", "gorget", "pauldron_far", "pauldron", "arm_near"]),
                      ("helm", ["helm", "helm_top"]), ("door", ["door_rim", "door_face", "door_hub", "hand_near"])])
def vault_warden():
    """The door bearer: a giant in black plate; his shield is the vault's round door, his sword its key; the helm's
    visor is a keyhole with gold light behind it."""
    p = Pix()
    p.part("cape", Pix.m_blob([(22, 17), (15, 24), (11, 36), (8, 50), (11, 57), (14, 53), (17, 58), (20, 54), (23, 57), (26, 40), (28, 22)]),
           CRIMSON, lo=1, hi=5, r=4)
    # far arm and the key sword, held upright in front of him
    p.part("key_bow", ring(54, 50, 4.4, 4.4, 1.7), GOLD, lo=2, hi=7, r=2)
    p.part("key_shaft", Pix.m_tube([(54, 46), (54, 6)], (2.4, 2.4)), GOLD, lo=3, hi=7, r=1)
    p.part("key_bit", Pix.m_poly([(55, 5), (61.6, 5), (61.6, 8.5), (58.5, 8.5), (58.5, 10.5), (61.6, 10.5), (61.6, 14.6), (55, 14.6)]),
           GOLD, lo=2, hi=6, r=2)
    p.part("arm_far", Pix.m_tube([(38, 23), (46, 27), (52, 33)], (6, 5)), IRON, lo=0.5, hi=4.5)
    p.part("hand_far", Pix.m_ell(54, 35, 3.4, 3.2), IRON, lo=2, hi=6.5, r=2)
    # legs
    p.part("leg_far", Pix.m_tube([(38, 44), (40, 50), (40, 55)], (8, 6.5)), IRON, lo=0.3, hi=3.6)
    p.part("boot_far", Pix.m_blob([(37, 54), (43, 53.4), (48.4, 56.4), (48.4, 59), (37, 59)]), IRON, lo=0.5, hi=4.4, r=2)
    p.part("leg_near", Pix.m_tube([(27, 44), (27, 51), (27, 57)], (9.5, 7.5)), IRON, lo=0.8, hi=5)
    p.part("knee_near", Pix.m_ell(28, 50.5, 3.4, 2.8), IRON, lo=2.5, hi=7, r=2)
    p.part("boot_near", Pix.m_blob([(23, 56), (30, 55.4), (34.6, 58.6), (34.6, 61.6), (23, 61.6)]), IRON, lo=1, hi=5.4, r=2)
    # the body
    p.part("pauldron_far", Pix.m_ell(38.5, 20.5, 5.5, 4.5), IRON, lo=1, hi=5, r=2)
    p.part("torso", Pix.m_blob([(22, 20), (30, 17), (39, 20), (41, 30), (39, 41), (31, 44), (23, 42), (20, 31)]), IRON, lo=0.5, hi=4.6, r=4)
    p.part("fauld", Pix.m_blob([(21, 41), (31, 44), (41, 41), (43, 47), (32, 50), (20, 47)]), IRON, lo=0.8, hi=4.6, r=2)
    p.part("gorget", Pix.m_ell(31.5, 19.4, 6.4, 2.2), IRON, lo=2, hi=5, r=2)
    # the helm: a flat-topped great helm, turned to the east
    p.part("helm", Pix.m_blob([(24, 5), (31, 3.4), (38.6, 5), (40, 12), (38.6, 18), (31.5, 20), (25, 18), (23.4, 12)]), IRON, lo=1.2, hi=6.4, r=3)
    p.part("helm_top", Pix.m_ell(31.2, 5.0, 6.8, 1.8), IRON, lo=4.5, hi=7, r=2)
    # the near shoulder and arm
    p.part("pauldron", Pix.m_blob([(15, 21), (20, 17), (26, 18), (29, 23), (27, 28), (20, 29), (15, 26)]), IRON, lo=2, hi=7, r=3)
    p.part("arm_near", Pix.m_tube([(21, 28), (21.5, 34), (25, 39)], (7, 6)), IRON, lo=1.2, hi=5.6)
    # the vault door on the near arm
    cx, cy, rx, ry = DOOR
    p.part("door_rim", Pix.m_ell(cx, cy, rx, ry), BRASS, lo=2, hi=6.6, r=3)
    p.part("door_face", Pix.m_ell(cx + 0.3, cy + 0.3, rx - 2.6, ry - 2.8), STEEL, lo=3, hi=6.4, r=5, sep="all")
    p.part("door_hub", Pix.m_ell(cx + 0.3, cy + 0.3, 2.3, 2.7), GOLD, lo=3, hi=7, r=1)
    p.part("hand_near", Pix.m_ell(cx - rx + 0.8, cy + 2, 2.6, 3.2), IRON, lo=2.5, hi=7, r=2)
    return p


DOOR = (38, 39, 12, 14)


def vault_warden_fix(p):
    cx, cy = DOOR[0] + 0.3, DOOR[1] + 0.3
    yy, xx = np.indices((64, 64))
    face = p.of("door_face")
    # the handwheel: a thin gold ring and four spokes
    r = ring(cx, cy, 6.6, 8.0, 1.3) & face
    spokes = np.zeros((64, 64), bool)
    for k in range(4):
        a = math.radians(90 * k)
        spokes |= Pix.m_px(path([(cx + 2.4 * math.cos(a), cy + 2.8 * math.sin(a)), (cx + 6.0 * math.cos(a), cy + 7.4 * math.sin(a))]))
    g = (r | spokes) & face
    p.paint(g, IRON)
    p.tone[g] = np.where((xx + yy)[g] < cx + cy, 2.6, 0.6)
    p.fixed |= g
    under = np.roll(g, 1, 0) & face & ~g                 # the wheel's shadow on the steel
    p.tone[under] -= 1.3
    p.fixed |= under
    # rivets round the iron rim
    for k in range(14):
        a = math.radians(360 / 14 * k + 6)
        x, y = round(cx - 0.3 + (DOOR[2] - 1.3) * math.cos(a)), round(cy - 0.3 + (DOOR[3] - 1.4) * math.sin(a))
        if p.owner[y, x] == p.names["door_rim"]:
            p.set([(x, y)], BRASS, 0.6)
    # the keyhole visor on the helm's east face, gold light inside
    p.shade(box(35, 6, 41, 19), -1.2, on=["helm"])                        # the face plane turns from the light
    p.stroke([(34, 7), (34, 18)], 1.4, on=["helm"])                       # the helm's front corner catches it
    dark = [(36, 8), (37, 8), (38, 8), (35, 9), (39, 9), (35, 10), (39, 10), (36, 11), (38, 11), (36, 12), (38, 12), (36, 13), (38, 13), (36, 14), (38, 14), (37, 15)]
    p.set(dark, IRON, 0)
    p.set([(36, 9), (37, 9), (38, 9), (36, 10), (37, 10), (38, 10), (37, 11), (37, 12), (37, 13), (37, 14)], GLOW, 4)
    p.set([(37, 9), (37, 10), (37, 11)], GLOW, 7)
    p.set([(36, 9), (37, 12)], GLOW, 6)
    p.set([(36, 17), (38, 17), (37, 18)], IRON, 0)                        # breathing holes
    # a gold band round the brow, a gold stud row down the helm's side
    band = [(x, 7 if 27 <= x <= 35 else 6) for x in range(24, 40)]
    p.paint(Pix.m_px(band), GOLD, on=["helm"])
    p.stroke(band, 0, on=["helm"], absolute=5)
    p.set([(25, 6), (26, 6), (27, 7), (28, 7), (29, 7)], GOLD, 7)
    p.set([(36, 7), (37, 6), (38, 6), (39, 6)], GOLD, 3.5)
    p.set([(27, 11), (27, 14), (28, 17)], GOLD, 6)
    p.stroke([(25, 9), (24, 13), (26, 18)], 1.0, on=["helm"])
    # the gorget: a gold collar edge
    q = path([(26, 20), (31, 21), (37, 20)])
    p.paint(Pix.m_px(q), GOLD, on=["gorget", "torso"])
    p.stroke(q, 0, on=["gorget", "torso"], absolute=4.5)
    # gold trim: pauldron rim, fauld edge, boot cuffs
    for pts, on, t in (([(15, 26), (17, 28), (20, 29), (24, 29), (27, 28)], ["pauldron"], 5),
                       ([(21, 46), (26, 48), (32, 49), (38, 48), (42, 46)], ["fauld"], 4.5),
                       ([(24, 56), (27, 55), (31, 56)], ["boot_near", "leg_near"], 5),
                       ([(38, 54), (41, 53), (44, 54)], ["boot_far", "leg_far"], 3.5)):
        q = path(pts)
        p.paint(Pix.m_px(q), GOLD, on=on)
        p.stroke(q, 0, on=on, absolute=t)
    # plate lines: lames on the shoulder, fauld lames, the knee
    p.stroke([(16, 22), (21, 20), (26, 21)], -1.8, on=["pauldron"])
    p.stroke([(15, 24), (21, 23), (27, 24)], -1.8, on=["pauldron"])
    p.set([(18, 20), (22, 19), (19, 25), (24, 26)], IRON, 7)
    p.stroke([(21, 43), (27, 45), (32, 46)], -1.4, on=["fauld"])
    p.stroke([(23, 59), (34, 59)], 1.2, on=["boot_near"])
    p.stroke([(38, 57), (48, 57)], 1.0, on=["boot_far"])
    p.set([(33, 60), (34, 60), (47, 58), (48, 58)], IRON, 6)              # toe caps toward the east
    # the gauntlets' knuckles
    p.set([(53, 33), (55, 33), (56, 35)], IRON, 7)
    p.set([(26, 38), (27, 40)], IRON, 7)
    # the key: a groove down the shaft, light on the bit's edge, the bow's inner shadow
    p.stroke([(55, 16), (55, 31)], -2, on=["key_shaft"])
    p.stroke([(55, 39), (55, 45)], -2, on=["key_shaft"])
    p.stroke([(56, 6), (61, 6)], 0, on=["key_bit"], absolute=7)
    p.stroke([(56, 13), (61, 13)], 0, on=["key_bit"], absolute=2.5)
    # cape folds
    for pts in ([(20, 24), (16, 36), (14, 51)], [(24, 30), (21, 42), (20, 53)]):
        p.stroke(pts, -1.4, on=["cape"])
    p.stroke([(17, 26), (13, 40), (10, 50)], 1.0, on=["cape"])
    return p



# =====================================================================================================================
# the other seven share one way of standing: the Vault Warden's, at their own size
def tr(s, ox, oy):
    """Vault Warden coordinates -> this figure's (feet stay on row 61)."""
    def T(*pts):
        q = [(ox + (x - 31) * s, oy + (y - 61) * s) for x, y in pts]
        return q if len(q) > 1 else q[0]
    return T


def about(k, ox):
    """Shrink screen points toward the feet (ox, 61): a figure drawn at one size, kept at another."""
    def U(*pts):
        q = [(ox + (x - ox) * k, 61 + (y - 61) * k) for x, y in pts]
        return q if len(q) > 1 else q[0]
    return U


BODY = ["leg_far", "boot_far", "leg_near", "knee_near", "boot_near", "pauldron_far", "torso", "fauld", "pauldron"]


def body(p, T, s, plate, leg=None, boot=None, torso=None, shoulder=None, lo=0.8, hi=5, knee=True, shoulders=True):
    leg, boot, torso, shoulder = leg or plate, boot or leg or plate, torso or plate, shoulder or plate
    p.part("leg_far", Pix.m_tube(T((38, 44), (40, 50), (40, 55)), (8 * s, 6.5 * s)), leg, lo=lo - 0.5, hi=hi - 1.4)
    p.part("boot_far", Pix.m_blob(T((37, 54), (43, 53.4), (48.4, 56.4), (48.4, 59), (37, 59))), boot, lo=lo - 0.3, hi=hi - 0.6, r=2)
    p.part("leg_near", Pix.m_tube(T((27, 44), (27, 51), (27, 57)), (9.5 * s, 7.5 * s)), leg, lo=lo, hi=hi)
    if knee:
        p.part("knee_near", Pix.m_ell(*T((28, 50.5)), 3.4 * s, 2.8 * s), leg, lo=lo + 1.7, hi=7, r=2)
    p.part("boot_near", Pix.m_blob(T((23, 56), (30, 55.4), (34.6, 58.6), (34.6, 61.6), (23, 61.6))), boot, lo=lo + 0.2, hi=hi + 0.4, r=2)
    if shoulders:
        p.part("pauldron_far", Pix.m_ell(*T((38.5, 20.5)), 5.5 * s, 4.5 * s), shoulder, lo=lo, hi=hi, r=2)
    p.part("torso", Pix.m_blob(T((22, 20), (30, 17), (39, 20), (41, 30), (39, 41), (31, 44), (23, 42), (20, 31))), torso, lo=lo - 0.3, hi=hi - 0.4, r=max(2, round(4 * s)))
    p.part("fauld", Pix.m_blob(T((21, 41), (31, 44), (41, 41), (43, 47), (32, 50), (20, 47))), torso, lo=lo, hi=hi - 0.4, r=2)
    if shoulders:
        p.part("pauldron", Pix.m_blob(T((15, 21), (20, 17), (26, 18), (29, 23), (27, 28), (20, 29), (15, 26))), shoulder, lo=lo + 1.2, hi=7, r=max(2, round(3 * s)))


def line(p, pts, rmp, tone, on=None):
    q = path([(round(x), round(y)) for x, y in pts])
    p.paint(Pix.m_px(q), rmp, on=on)
    p.stroke(q, 0, on=on, absolute=tone)


def head(p, T, s, hair, skin=SKIN, name="head"):
    """A bare head turned east: the hair cap over the back and top, the face a strip at the front, one eye."""
    cx, cy = T((31, 11.5))
    p.part(name, Pix.m_ell(cx, cy, 7.4 * s, 7.8 * s), hair, lo=1.5, hi=5.5, r=2)
    p.part("face", Pix.m_blob([(cx + 1.2 * s, cy - 2.5 * s), (cx + 7.2 * s, cy - 1.5 * s), (cx + 7.6 * s, cy + 3 * s), (cx + 5 * s, cy + 7.6 * s),
                               (cx + 0.5 * s, cy + 6.5 * s)]), skin, lo=3, hi=6.4, r=2, sep=None)
    return cx, cy


# ---------------------------------------------------------------------------------------------------------------------
@fig("teodric", [("cloak", ["cloak"]), ("crutch", ["shaft", "bar", "blade"]), ("legs", ["leg_far", "boot_far", "leg_near", "boot_near"]),
                 ("body", ["torso", "fauld", "arm_far", "arm_near", "sling", "hand"]), ("head", ["head", "face", "bandage"])])
def teodric():
    """The survivor: helmet lost, head bandaged, one arm in a sling, a broken halberd for a crutch, the watch's red
    faded and muddy, a torn patrol cloak."""
    p = Pix()
    s = 0.58
    T = tr(s, 30, 61)
    U = about(0.58 / 0.66, 30)
    p.part("cloak", Pix.m_blob(T((24, 17), (17, 24), (13, 38), (10, 52), (14, 57), (17, 52), (21, 57), (25, 42), (28, 22))), MUD, lo=1, hi=4.6, r=3)
    p.part("arm_far", Pix.m_tube(T((38, 23), (45, 30), (48, 37)), (5 * s, 4.4 * s)), WATCH, lo=0.6, hi=3.6)
    p.part("shaft", Pix.m_tube(U((40.8, 34), (42.6, 60.4)), (1.9, 1.9)), WOOD, lo=2, hi=6, r=1)
    p.part("blade", Pix.m_poly(U((42.6, 53), (48, 50.6), (50.6, 55), (47, 57.6), (49, 61), (43, 61))), STEEL, lo=2, hi=6.6, r=1)
    body(p, T, s, WATCH, leg=LEATHER, boot=MUD, lo=0.8, hi=4.6, knee=False, shoulders=False)
    p.part("bar", Pix.m_tube(U((37.6, 34.6), (43.6, 33.6)), (2.8, 2.8)), LEATHER, lo=2.4, hi=6, r=1)
    p.part("arm_near", Pix.m_tube(T((21, 22), (20, 31), (26, 37)), (6.4 * s, 5.4 * s)), WATCH, lo=1, hi=5)
    p.part("sling", Pix.m_poly(T((19, 21), (27, 19), (37, 35), (33, 41), (24, 40), (18, 33))), LINEN, lo=3, hi=6.6, r=2)
    p.part("hand", Pix.m_ell(*T((35, 37)), 2.0, 1.7), SKIN, lo=3, hi=6, r=1)
    cx, cy = head(p, T, s, LEATHER)
    p.part("bandage", Pix.m_tube([(cx - 4.4, cy - 1.4), (cx, cy - 2.2), (cx + 4.4, cy - 1.8)], (2.0, 2.0)), LINEN, lo=3.4, hi=7, r=1, sep=None)
    return p


def teodric_fix(p):
    T = tr(0.58, 30, 61)
    U = about(0.58 / 0.66, 30)
    cx, cy = (round(v) for v in T((31, 11.5)))
    p.set([(cx + 3, cy + 1)], LEATHER, 0)                                  # the eye
    p.set([(cx + 4, cy + 3)], SKIN, 2.5)                                   # the mouth's shadow
    p.set([(cx - 2, cy - 2), (cx - 1, cy - 3)], WATCH, 5)                  # blood through the bandage
    p.stroke([(cx - 4, cy + 1), (cx - 3, cy + 4)], -1.2, on=["head"])
    p.stroke([(cx - 2, cy - 5), (cx + 2, cy - 5)], 1.0, on=["head"])
    line(p, T((22, 42), (31, 45), (41, 42)), LEATHER, 2, on=["torso", "fauld"])          # the belt
    p.set([T((31, 45))], BRASS, 6)
    line(p, T((25, 26), (36, 24)), LINEN, 3, on=["sling"])                 # the sling's fold
    line(p, T((22, 30), (30, 38)), LINEN, 4, on=["sling"])
    for pts in (T((21, 26), (17, 40), (15, 52)), T((25, 30), (22, 44), (21, 54))):
        p.stroke(pts, -1.3, on=["cloak"])
    p.stroke(T((18, 28), (14, 44)), 1.0, on=["cloak"])
    p.set(U((44, 54), (45, 53)), STEEL, 7)
    p.stroke(U((44, 57), (47, 57)), -2, on=["blade"])                     # the nick in the broken blade
    p.stroke(T((24, 59), (34, 59)), 1.0, on=["boot_near"])
    line(p, T((23, 47), (32, 50), (42, 47)), WATCH, 6, on=["fauld"])       # the tabard's hem
    return p


# ---------------------------------------------------------------------------------------------------------------------
@fig("ironpurse", [("chest", ["chest", "lid"]), ("legs", ["leg_far", "boot_far", "leg_near", "boot_near"]),
                   ("body", ["torso", "fauld", "arm_far", "arm_near", "hand"]), ("head", ["head", "face", "mask"]),
                   ("flail", ["sack", "neck"])])
def ironpurse():
    """The strongbox: an iron-banded chest chained high on his back, a coin sack on a chain for a flail; a green coat,
    a plum hood, the face masked."""
    p = Pix()
    s = 0.62
    T = tr(s, 31, 61)
    U = about(0.62 / 0.7, 31)
    p.part("chest", Pix.m_poly(T((3, 18), (21, 13), (25, 31), (7, 37))), WOOD, lo=1.5, hi=5.4, r=2)
    p.part("lid", Pix.m_poly(T((2, 13), (20, 8), (21.6, 14), (3.4, 19))), WOOD, lo=3, hi=6.6, r=2)
    p.part("arm_far", Pix.m_tube(T((38, 23), (46, 28), (52, 30)), (5.4 * s, 4.6 * s)), GREEN, lo=0.6, hi=3.8)
    body(p, T, s, GREEN, leg=COAL, boot=LEATHER, lo=0.8, hi=5, knee=False, shoulders=False)
    p.part("arm_near", Pix.m_tube(T((21, 22), (25, 30), (36, 33)), (7 * s, 5.6 * s)), GREEN, lo=1.4, hi=6)
    p.part("hand", Pix.m_ell(*T((38, 33.4)), 2.2, 2.0), LEATHER, lo=3, hi=6.4, r=1)
    cx, cy = head(p, T, s, PLUM)
    p.part("mask", Pix.m_poly([(cx + 1, cy + 2.4), (cx + 6.4, cy + 2.4), (cx + 5.4, cy + 7), (cx + 0.6, cy + 6)]), PLUM, lo=1, hi=3.6, r=1, sep=None)
    p.part("neck", Pix.m_ell(*U((47.4, 46.6)), 1.8, 1.6), LEATHER, lo=2, hi=5, r=1)
    p.part("sack", Pix.m_blob(U((44, 48.6), (48, 47.6), (52.4, 50), (53.6, 55), (51, 59.4), (46, 59.6), (42.6, 56), (42.6, 51))), LINEN, lo=2, hi=6.8, r=3)
    return p


def ironpurse_fix(p):
    T = tr(0.62, 31, 61)
    U = about(0.62 / 0.7, 31)
    cx, cy = (round(v) for v in T((31, 11.5)))
    p.set([(cx + 3, cy)], PLUM, 0)
    p.set([(cx + 4, cy)], SKIN, 7)
    p.stroke([(cx - 5, cy - 2), (cx - 2, cy - 6), (cx + 3, cy - 6)], 1.2, on=["head"])
    p.stroke([(cx - 4, cy + 2), (cx - 2, cy + 6)], -1.2, on=["head"])
    # the chest: two iron bands, a gold lock, the lid's edge
    for x in (7, 17):
        line(p, T((x, 16.6), (x + 4, 35)), IRON, 2.5, on=["chest"])
        line(p, T((x - 0.8, 11.6), (x + 0.6, 17.4)), IRON, 4, on=["lid"])
    p.stroke(T((3.4, 19), (21.6, 14)), -2.2, on=["chest", "lid"])
    p.set([T((13.4, 20)), T((13.4, 21.6))], GOLD, 6)
    p.set([T((14.8, 20.4))], GOLD, 4)
    # the chains: over the shoulder holding the chest, and from the hand down to the sack
    for k, (x, y) in enumerate(path([(round(v[0]), round(v[1])) for v in T((20, 30), (28, 20), (37, 24))])):
        if p.owner[y, x] >= 0:
            p.set([(x, y)], STEEL, 6 if k % 2 else 2)
    chain = path(U((44, 39), (47, 45)))
    for k, (x, y) in enumerate(chain):
        p.colour([(x, y)], STEEL[6] if k % 2 else STEEL[2])
    # the sack: a tied neck, a coin mark, coins spilling
    p.stroke(U((45, 50), (51, 50)), -1.6, on=["sack"])
    p.set(U((47, 53), (48, 53), (49, 54), (47, 55), (48, 56), (49, 55)), GOLD, 5)
    p.set(U((48, 54), (48, 55)), GOLD, 7)
    p.stroke(U((50, 52), (52, 55), (51, 58)), -1.4, on=["sack"])
    for x, y in ((51, 60), (53, 61), (40, 61)):
        p.colour([(x, y)], GOLD[6])
        p.colour([(x + 1, y)], GOLD[3])
    line(p, T((22, 42), (31, 45), (41, 42)), LEATHER, 3, on=["torso", "fauld"])
    p.set([T((33, 45))], GOLD, 6)
    p.stroke(T((31, 21), (32, 43)), -1.4, on=["torso"])                    # the coat's front edge
    p.set([T((33, 26)), T((33.4, 32)), T((33.6, 38))], BRASS, 6)           # buttons
    p.stroke(T((24, 59), (34, 59)), 1.0, on=["boot_near"])
    return p


# ---------------------------------------------------------------------------------------------------------------------
@fig("drowned_warden", [("anchor", ["anchor_shaft", "fluke", "fluke_a", "fluke_b", "stock", "anchor_ring"]),
                        ("legs", ["leg_far", "boot_far", "leg_near", "knee_near", "boot_near"]),
                        ("body", ["torso", "fauld", "pauldron_far", "pauldron", "arm_far", "arm_near", "hand"]), ("helm", ["helm"]),
                        ("weed", ["weed_a", "weed_b", "weed_c"])])
def drowned_warden():
    """Weed and anchor: waterlogged plate gone green, hung with weed, a ship's anchor carried over the shoulder, one
    cold light in the helm."""
    p = Pix()
    s = 0.74
    T = tr(s, 33, 61)
    U = about(0.74 / 0.84, 33)
    # the anchor, over the far shoulder: the flukes high behind the head
    p.part("fluke", Pix.m_tube(spl(U((28, 9), (23, 4.6), (15, 4.4), (9.6, 9), (8.6, 17), (11, 23))), (3.2, 3.2)), RUST, lo=1, hi=5, r=2)
    p.part("fluke_a", Pix.m_poly(U((26, 5), (31.6, 8), (30, 13.6), (26, 11))), RUST, lo=1.5, hi=5.6, r=1)
    p.part("fluke_b", Pix.m_poly(U((6.4, 19), (10, 20), (14.6, 26.6), (8.6, 25.6))), RUST, lo=1.5, hi=5.6, r=1)
    p.part("anchor_shaft", Pix.m_tube(U((14, 7), (49, 43)), (3.0, 2.6)), RUST, lo=1, hi=5, r=1)
    p.part("arm_far", Pix.m_tube(T((38, 23), (47, 30), (51, 37)), (6 * s, 5 * s)), DROWN, lo=0.5, hi=4)
    body(p, T, s, DROWN, lo=0.8, hi=5)
    p.part("helm", Pix.m_blob(T((24, 6), (31, 3.4), (38, 5.4), (40.4, 12), (38.6, 18), (31.5, 20), (25, 18), (23.4, 12))), DROWN, lo=1.2, hi=6, r=3)
    p.part("arm_near", Pix.m_tube(T((21, 28), (23, 36), (33, 40)), (7 * s, 6 * s)), DROWN, lo=1.2, hi=5.4)
    p.part("hand", Pix.m_ell(*T((36, 40.4)), 3.0, 2.8), DROWN, lo=2.4, hi=6.4, r=1)
    p.part("stock", Pix.m_tube(U((44, 43.6), (52.4, 36.6)), (2.6, 2.6)), RUST, lo=1.5, hi=5.6, r=1)
    p.part("anchor_ring", ring(*U((51.4, 45.6)), 3.0, 3.0, 1.3), RUST, lo=2, hi=6, r=1)
    # weed: over the near shoulder, off the helm, off the anchor
    p.part("weed_a", Pix.m_tube(T((17, 19), (15, 28), (18, 37), (15, 46)), (3.2, 1.4)), WEED, lo=1.5, hi=5.6, r=1)
    p.part("weed_b", Pix.m_tube(T((26, 17), (24, 26), (27, 33)), (2.8, 1.2)), WEED, lo=1.5, hi=5.6, r=1)
    p.part("weed_c", Pix.m_tube(U((20, 13), (18, 19), (21, 25), (19, 31)), (2.6, 1.2)), WEED, lo=1.5, hi=5.6, r=1)
    return p


def spl(pts):
    from pixkit import spline
    return spline(pts, n=6)


def drowned_warden_fix(p):
    T = tr(0.74, 33, 61)
    U = about(0.74 / 0.84, 33)
    hx, hy = (round(v) for v in T((36, 11)))
    p.shade(box(hx - 2, hy - 6, hx + 6, hy + 8), -1.0, on=["helm"])
    slit = [(hx - 1, hy), (hx, hy), (hx + 1, hy), (hx + 2, hy), (hx + 3, hy)]
    p.set(slit, DROWN, 0)
    p.set([(hx + 1, hy)], CRYSTAL, 7)
    p.set([(hx, hy), (hx + 2, hy)], CRYSTAL, 4)
    p.set([(hx + 1, hy + 3), (hx + 2, hy + 5), (hx, hy + 5)], DROWN, 0)
    p.stroke(T((25, 8), (24, 13), (26, 18)), 1.0, on=["helm"])
    p.stroke(T((24, 6), (31, 4.6), (38, 6)), 1.2, on=["helm"])
    # rust and barnacles: pale dots in pairs, rust on the plate edges
    for x, y in (T((24, 25)), T((35, 31)), T((26, 53))):
        p.set([(round(x), round(y))], LINEN, 6)
        p.set([(round(x) + 1, round(y) + 1)], DROWN, 0.5)
    line(p, T((21, 46), (26, 48), (32, 49), (38, 48), (42, 46)), RUST, 4, on=["fauld"])
    line(p, T((15, 26), (17, 28), (20, 29), (24, 29), (27, 28)), RUST, 4.5, on=["pauldron"])
    line(p, T((24, 56), (27, 55), (31, 56)), RUST, 4, on=["boot_near", "leg_near"])
    p.stroke(T((16, 22), (21, 20), (26, 21)), -1.6, on=["pauldron"])
    p.stroke(T((22, 32), (30, 35), (39, 32)), -1.4, on=["torso"])
    p.stroke(T((21, 43), (27, 45), (32, 46)), -1.4, on=["fauld"])
    p.stroke(T((23, 59), (34, 59)), 1.0, on=["boot_near"])
    # the anchor: barbs on the flukes, a dark side down the shaft
    p.stroke(U((16, 10), (47, 43)), -1.6, on=["anchor_shaft"])
    p.stroke(U((27, 7), (30, 9)), 1.5, on=["fluke_a"])
    p.stroke(U((8, 21), (12, 25)), 1.5, on=["fluke_b"])
    p.set([(hx - 1, hy - 1), (hx, hy - 1), (hx + 1, hy - 1), (hx + 2, hy - 1), (hx + 3, hy - 1)], DROWN, 0)
    p.stroke(T((23, 14), (31, 16), (40, 14)), -1.6, on=["helm"])              # the helm's neck plate
    # water running off him
    for x, y in ((21, 61), (23, 62), (45, 60)):
        p.colour([(x, y)], DROWN[6])
    return p


# ---------------------------------------------------------------------------------------------------------------------
@fig("ember_sprite", [("shadow", ["shadow"]), ("flame", ["flame_out", "flame_mid", "flame_core"]), ("hands", ["hand_a", "hand_b"]),
                      ("cage", ["base", "cap", "handle", "bar_a", "bar_b", "bar_c"])])
def ember_sprite():
    """The caged flame: a little iron lantern cage that floats, the fire too big for it, two ember hands."""
    p = Pix()
    U = about(0.74, 32)
    p.part("shadow", Pix.m_ell(33, 60, 5.4, 1.8), COAL, flat=0, sep=None)
    p.part("handle", ring(32, 36.2, 3.2, 3.4, 1.3) & box(0, 0, 63, 36), IRON, lo=3, hi=7, r=1)
    p.part("flame_out", Pix.m_blob(U((26, 46), (24, 38), (26, 30), (23, 22), (22, 14), (27, 19), (29, 10), (33, 17), (37, 12), (37, 22), (41, 27),
                                      (40, 38), (38, 46), (32, 48))), GLOW, lo=1.5, hi=3.4, r=2)
    p.part("flame_mid", Pix.m_blob(U((28, 46), (27, 38), (29, 30), (27, 22), (30, 25), (31, 17), (34, 24), (36, 30), (37, 39), (35, 46))), GLOW, flat=4.6, sep=None)
    p.part("flame_core", Pix.m_blob(U((30, 46), (29.6, 40), (31, 33), (32, 29), (34, 35), (34.6, 41), (34, 46))), GLOW, flat=7, sep=None)
    p.part("cap", Pix.m_blob(U((24, 31), (32, 27.6), (40, 31), (40.6, 33), (23.4, 33))), IRON, lo=3, hi=7, r=2, sep=None)
    p.part("base", Pix.m_blob(U((23.4, 46), (40.6, 46), (39, 50.4), (32, 52), (25, 50.4))), IRON, lo=2, hi=6, r=2, sep=None)
    for nm, x in (("bar_a", 24.6), ("bar_b", 32), ("bar_c", 39.4)):
        p.part(nm, Pix.m_tube(U((x, 32), (x, 47)), (1.2, 1.2)), IRON, flat=5 if nm == "bar_a" else 3.4, sep=None)
    p.part("hand_a", Pix.m_ell(*U((15, 41)), 2.6, 2.6), GLOW, lo=2.4, hi=7, r=1)
    p.part("hand_b", Pix.m_ell(*U((49.4, 37)), 2.6, 2.6), GLOW, lo=2.4, hi=7, r=1)
    return p


def ember_sprite_fix(p):
    U = about(0.74, 32)
    p.set(U((30, 40), (34, 40)), COAL, 0)                                   # two coal eyes in the fire
    p.set(U((30, 39), (34, 39)), GLOW, 7)
    p.stroke(U((25, 32), (39, 32)), -1.8, on=["cap"])
    p.stroke(U((26, 30), (31, 28.4)), 1.0, on=["cap"])
    p.set(U((32, 51), (32, 52)), IRON, 2)
    p.colour(U((32, 53), (32, 54)), IRON[4])                                # the finial under the cage
    for x, y, c in ((20, 33, 5), (44, 30, 5), (19, 24, 4), (43, 20, 6), (27, 8, 5), (36, 7, 4)):
        p.colour([tuple(round(v) for v in U((x, y)))], GLOW[c])                                        # sparks
    p.set(U((15, 40), (47, 36)), GLOW, 7)
    p.set(U((18, 43), (50, 39)), GLOW, 1.5)
    return p


# ---------------------------------------------------------------------------------------------------------------------
@fig("iron_shade", [("legs", ["leg_far", "boot_far", "leg_near", "knee_near", "boot_near"]),
                    ("body", ["torso", "fauld", "pauldron_far", "pauldron", "arm_far", "arm_near", "hand_far", "hand_near", "collar"]),
                    ("fire", ["fire", "fire_core"]), ("helm", ["helm", "comb"])])
def iron_shade():
    """The empty armour: black plate with nobody inside; the helm floats a hand above the collar on violet fire,
    lightning between the gauntlets."""
    p = Pix()
    s = 0.66
    T = tr(s, 29, 61)
    p.part("arm_far", Pix.m_tube(T((38, 23), (47, 25), (55, 22)), (6 * s, 5 * s)), IRON, lo=0.3, hi=3.6)
    p.part("hand_far", Pix.m_ell(*T((57, 21)), 3.0, 2.8), IRON, lo=1.5, hi=5.4, r=1)
    body(p, T, s, IRON, lo=0.5, hi=4.4)
    p.part("collar", Pix.m_ell(*T((31, 18.6)), 6.4 * s, 2.6 * s), IRON, lo=0, hi=2.4, r=1)
    p.part("fire", Pix.m_blob(T((24, 19), (25, 12), (20, 6), (19, -2), (23, 3), (25, 8), (31, 12), (37, 8), (40, 2), (44, -4), (43, 5), (38, 13), (38, 19))),
           VIOLET, lo=1.6, hi=3.6, r=1, sep=None)
    p.part("fire_core", Pix.m_blob(T((29.6, 19), (30, 14.6), (31.4, 11), (33, 14.6), (33.2, 19))), VIOLET, flat=6, sep=None)
    p.part("helm", Pix.m_blob(T((24, -4), (30, -8.4), (37, -6), (41.6, 1), (43.6, 6), (38, 8), (31.5, 9.6), (25.4, 7), (23.4, 2))), IRON, lo=1, hi=6, r=3)
    p.part("comb", Pix.m_blob(T((21, -3), (26, -10), (33, -11.6), (38, -8), (32, -8.4), (26, -5))), IRON, lo=2, hi=6.6, r=1)
    p.part("arm_near", Pix.m_tube(T((21, 27), (26, 36), (38, 37)), (7 * s, 6 * s)), IRON, lo=1, hi=5.4)
    p.part("hand_near", Pix.m_ell(*T((41, 37)), 3.2, 3.0), IRON, lo=2, hi=6.6, r=1)
    return p


def iron_shade_fix(p):
    T = tr(0.66, 29, 61)
    hx, hy = (round(v) for v in T((36, 0)))
    p.shade(box(hx - 2, hy - 6, hx + 6, hy + 8), -1.0, on=["helm"])
    for dx in range(-2, 6):
        p.set([(hx + dx, hy - 1), (hx + dx, hy + 1)], IRON, 0)
    for x, y, t in ((hx - 1, hy, 4), (hx, hy, 6), (hx + 1, hy, 7), (hx + 2, hy, 7), (hx + 3, hy, 6), (hx + 4, hy, 4)):
        p.set([(x, y)], VIOLET, t)                                         # the visor: a slit of violet light
    p.set([(hx + 2, hy + 4), (hx + 4, hy + 4), (hx + 3, hy + 6)], IRON, 0)
    p.stroke(T((24, -4), (31, -6), (38, -4)), 1.2, on=["helm"])
    p.stroke(T((25, -2), (24, 3), (26, 7)), 1.0, on=["helm"])
    p.stroke(T((26, 19), (27, 15), (26, 12)), 1.6, on=["fire"])               # tongues of the fire
    p.stroke(T((36.6, 19), (36, 15), (37, 12)), 1.2, on=["fire"])
    p.set([T((31.4, 16)), T((31.4, 18))], VIOLET, 7)
    # the armour is empty: black inside the collar, the cuffs and the waist
    p.stroke(T((22, 42), (31, 44.6), (41, 42)), -3, on=["torso", "fauld"])
    p.stroke(T((16, 22), (21, 20), (26, 21)), -1.6, on=["pauldron"])
    p.stroke(T((15, 24), (21, 23), (27, 24)), -1.6, on=["pauldron"])
    line(p, T((15, 26), (17, 28), (20, 29), (24, 29), (27, 28)), VIOLET, 3, on=["pauldron"])
    line(p, T((21, 46), (26, 48), (32, 49), (38, 48), (42, 46)), VIOLET, 2.6, on=["fauld"])
    p.stroke(T((23, 59), (34, 59)), 1.0, on=["boot_near"])
    p.stroke(T((22, 32), (30, 35), (39, 32)), -1.2, on=["torso"])
    p.set([T((30, 27)), T((30, 31))], VIOLET, 5)
    # lightning between the gauntlets
    a, b = T((57, 21)), T((41, 37))
    bolt = path([a, (a[0] - 3, a[1] + 5), (a[0] - 1, a[1] + 7), (b[0] + 4, b[1] - 5), (b[0] + 6, b[1] - 3), b])
    for k, (x, y) in enumerate(bolt[2:-2]):
        p.colour([(x - 1, y)], SPARK[2])
    for k, (x, y) in enumerate(bolt[2:-2]):
        p.colour([(x, y)], SPARK[7])
    for x, y in ((a[0] + 3, a[1] - 3), (a[0] + 4, a[1] + 2), (b[0] + 4, b[1] + 3), (b[0] - 1, b[1] - 4), (a[0] - 6, a[1] + 3)):
        p.colour([(round(x), round(y))], SPARK[3])
    return p


# ---------------------------------------------------------------------------------------------------------------------
@fig("keep_warden", [("mace", ["mace_shaft", "mace_bit", "arm_far", "hand_far"]),
                     ("legs", ["leg_far", "boot_far", "leg_near", "knee_near", "boot_near"]),
                     ("body", ["torso", "fauld", "pauldron_far", "pauldron", "arm_near", "tabard"]), ("helm", ["helm", "crest"]),
                     ("gate", ["gate", "hand_near"])])
def keep_warden():
    """The gate: a living guard in bright heavy plate and the keep's blue; his shield is a length of portcullis, his
    mace a great iron key."""
    p = Pix()
    s = 0.86
    T = tr(s, 30, 61)
    p.part("mace_shaft", Pix.m_tube([(53, 44), (56, 10)], (2.6, 2.6)), IRON, lo=3, hi=7, r=1)
    p.part("mace_bit", Pix.m_poly([(57, 8), (62.6, 8.6), (62.2, 12), (60, 11.8), (59.8, 14), (62, 14.2), (61.6, 18.4), (56.4, 18)]), IRON, lo=2.4, hi=6.4, r=2)
    p.part("arm_far", Pix.m_tube(T((38, 23), (48, 27), (56, 33)), (6 * s, 5 * s)), STEEL, lo=1, hi=4.6)
    p.part("hand_far", Pix.m_ell(54.6, 37, 3.0, 2.8), STEEL, lo=2, hi=6, r=1)
    body(p, T, s, STEEL, lo=1.6, hi=6)
    p.part("tabard", Pix.m_blob(T((25, 21), (31, 20), (37, 21.6), (38.6, 34), (38, 46), (31.6, 48.6), (25, 46), (23.6, 33))), ROYAL, lo=1.5, hi=5.4, r=3, sep=None)
    p.part("helm", Pix.m_blob(T((24, 6), (31, 2.4), (38, 5.4), (40.4, 12), (38.6, 18), (31.5, 20), (25, 18), (23.4, 12))), STEEL, lo=2, hi=7, r=3)
    p.part("crest", Pix.m_blob(T((22, 4), (27, -1), (33, -1.6), (37, 2), (31, 1.6), (26, 4.6))), ROYAL, lo=2, hi=6, r=1)
    p.part("arm_near", Pix.m_tube(T((21, 28), (21.5, 34), (25, 39)), (7 * s, 6 * s)), STEEL, lo=1.6, hi=6)
    p.part("gate", Pix.m_poly([(29, 31), (47, 29), (47.6, 53), (44.6, 57.4), (41.6, 53.4), (38.6, 58), (35.6, 54), (32.6, 58.4), (29.4, 54)]), IRON, lo=1, hi=3, r=2)
    p.part("hand_near", Pix.m_ell(28.6, 41, 2.6, 3.0), STEEL, lo=3, hi=7, r=1)
    return p


ROYAL = H("#060a24 #0c1440 #14205e #1e3080 #2c46a4 #4464c4 #6a8ade #9cb6f2")


def keep_warden_fix(p):
    T = tr(0.86, 30, 61)
    hx, hy = (round(v) for v in T((36, 11)))
    p.shade(box(hx - 2, hy - 6, hx + 6, hy + 8), -1.0, on=["helm"])
    p.set([(hx - 1, hy), (hx, hy), (hx + 1, hy), (hx + 2, hy), (hx + 3, hy), (hx + 1, hy - 1), (hx + 1, hy + 1), (hx + 1, hy + 2), (hx + 1, hy + 3)], IRON, 0)   # a cross visor
    p.set([(hx + 3, hy + 5), (hx + 1, hy + 6)], IRON, 0)
    p.stroke(T((25, 9), (24, 13), (26, 18)), 1.0, on=["helm"])
    line(p, T((24, 17), (31, 19.4), (39, 17)), GOLD, 5, on=["helm"])
    # the portcullis: light bars with dark gaps between, three cross bars, rivets where they meet
    g = p.of("gate")
    yy, xx = np.indices((64, 64))
    for x in (30, 33, 36, 39, 42, 45):
        m = g & (xx == x)
        p.tone[m] = 5.4 if x < 38 else 4.4
        p.fixed |= m
        m2 = g & (xx == x + 1)
        p.tone[m2] = 3
    for y0 in (33, 41, 49):
        for x in range(29, 48):
            y = y0 - round((x - 29) / 9)
            if g[y, x]:
                p.tone[y, x] = 6 if (x - 30) % 3 == 0 else 4.6
                p.fixed[y, x] = True
                if y + 1 < 64 and g[y + 1, x] and (x - 30) % 3 != 0:
                    p.tone[y + 1, x] = 0.4
    for x in (30, 33, 36, 39, 42, 45):
        for y0 in (33, 41, 49):
            y = y0 - round((x - 29) / 9)
            p.set([(x, y)], STEEL, 7)
    # the tabard: a gold key down the front, a gold hem
    line(p, T((31.4, 26), (31.8, 40)), GOLD, 6, on=["tabard"])
    p.set([T((30.4, 25)), T((32.6, 25)), T((31.4, 24)), T((33, 38)), T((33, 40))], GOLD, 6)
    line(p, T((25, 46), (31.6, 48.6), (38, 46)), GOLD, 4.6, on=["tabard"])
    p.stroke(T((16, 22), (21, 20), (26, 21)), -1.6, on=["pauldron"])
    p.stroke(T((15, 24), (21, 23), (27, 24)), -1.6, on=["pauldron"])
    line(p, T((15, 26), (17, 28), (20, 29), (24, 29), (27, 28)), GOLD, 5, on=["pauldron"])
    line(p, T((24, 56), (27, 55), (31, 56)), GOLD, 5, on=["boot_near", "leg_near"])
    p.stroke(T((23, 59), (34, 59)), -1.4, on=["boot_near"])
    p.stroke([(57, 20), (55, 36)], -1.6, on=["mace_shaft"])
    p.set([(58, 9), (59, 9), (60, 9)], IRON, 7)
    return p


# ---------------------------------------------------------------------------------------------------------------------
@fig("deep_sentinel", [("club", ["club", "club_cap", "club_foot", "arm_far", "hand_far"]),
                       ("legs", ["leg_far", "boot_far", "leg_near", "knee_near", "boot_near"]),
                       ("body", ["torso", "fauld", "pauldron_far", "pauldron", "arm_near", "hand_near"]), ("head", ["helm"]),
                       ("crystals", ["cr_a", "cr_b", "cr_c", "cr_d", "cr_e"])])
def deep_sentinel():
    """Grown in the dark: a stone guard, pale crystals through its shoulders, one lamp eye, a pillar for a club."""
    p = Pix()
    s = 0.8
    T = tr(s, 29, 61)
    U = about(0.8 / 0.96, 29)
    for nm, a, b, w in (("cr_d", (40, 19), (48, 5), 4.4), ("cr_e", (37, 17), (40, 6), 3.4)):
        p.part(nm, Pix.m_tube([T(a), T(b)], (w, 0.6), smooth=False), CRYSTAL, lo=2, hi=6.6, r=1)
    p.part("club", Pix.m_tube(U((54, 30), (56, 56)), (6.4, 7)), STONE, lo=2, hi=6.4, r=2)
    p.part("club_cap", Pix.m_tube(U((50.4, 28.6), (57.6, 28)), (3.2, 3.2)), STONE, lo=3, hi=7, r=1)
    p.part("club_foot", Pix.m_tube(U((52, 58.6), (60, 58)), (3.4, 3.4)), STONE, lo=2, hi=6, r=1)
    p.part("arm_far", Pix.m_tube(T((38, 23), (48, 28), (55, 36)), (7 * s, 6 * s)), STONE, lo=0.8, hi=4.4)
    p.part("hand_far", Pix.m_ell(*U((54.6, 39)), 3.4, 3.0), STONE, lo=2, hi=6, r=1)
    body(p, T, s, STONE, lo=1, hi=5.2)
    p.part("helm", Pix.m_blob(T((25, 8), (31, 5.4), (37.6, 7.4), (39.4, 13), (37.6, 18.6), (31.5, 20), (25.6, 18.6), (24, 13))), STONE, lo=1.5, hi=6, r=3)
    p.part("arm_near", Pix.m_tube(T((20, 27), (19, 36), (22, 45)), (8 * s, 7 * s)), STONE, lo=1.4, hi=6)
    p.part("hand_near", Pix.m_ell(*T((22.6, 47.6)), 4.0, 3.6), STONE, lo=2, hi=6.6, r=2)
    for nm, a, b, w in (("cr_a", (19, 20), (9, 3), 5.4), ("cr_b", (23, 19), (21, 4), 4.4), ("cr_c", (16, 23), (5, 14), 4.0)):
        p.part(nm, Pix.m_tube([T(a), T(b)], (w, 0.6), smooth=False), CRYSTAL, lo=2.4, hi=7, r=1)
    return p


def deep_sentinel_fix(p):
    T = tr(0.8, 29, 61)
    U = about(0.8 / 0.96, 29)
    ex, ey = (round(v) for v in T((36, 12)))
    lamp = [(ex + dx, ey + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]
    p.set([(ex + dx, ey + dy) for dx in (-2, -1, 0, 1, 2) for dy in (-2, -1, 0, 1, 2) if abs(dx) + abs(dy) < 4], STONE, 0)
    p.set(lamp, CRYSTAL, 5)
    p.set([(ex, ey), (ex, ey - 1), (ex - 1, ey)], CRYSTAL, 7)
    p.stroke(T((26, 9), (25, 14), (27, 18)), 1.0, on=["helm"])
    # cracks in the stone, with the crystal's light in the deepest
    for pts in (T((27, 24), (30, 29), (28, 34), (31, 39)), T((36, 22), (34, 27), (36, 31)), T((24, 46), (27, 50), (26, 55)),
                T((18, 30), (20, 35), (18, 40))):
        p.stroke(pts, -2.2, on=["torso", "leg_near", "arm_near", "fauld"])
    p.set([T((30, 29)), T((34, 27)), T((27, 50))], CRYSTAL, 5)
    # block joints: the waist, the knee, the wrists
    p.stroke(T((21, 42), (31, 45), (41, 42)), -1.8, on=["torso", "fauld"])
    p.stroke(T((16, 22), (21, 20), (26, 21)), -1.4, on=["pauldron"])
    p.stroke(T((23, 59), (34, 59)), 1.0, on=["boot_near"])
    # the pillar: flutes down the shaft
    for x in (52, 55, 58):
        p.stroke(U((x, 31), (x + 2, 56)), -1.6 if x != 52 else 1.0, on=["club"])
    # facets on the crystals: a dark side
    for nm in ("cr_a", "cr_b", "cr_c", "cr_d", "cr_e"):
        m = p.of(nm)
        p.tone[m & np.roll(~m, -1, 1)] -= 1.5
    return p


FIX = {"vault_warden": vault_warden_fix, "teodric": teodric_fix, "ironpurse": ironpurse_fix, "drowned_warden": drowned_warden_fix,
       "ember_sprite": ember_sprite_fix, "iron_shade": iron_shade_fix, "keep_warden": keep_warden_fix, "deep_sentinel": deep_sentinel_fix}


# Tibia draws height up AND to the left (every outfit's head stands left of its feet; ours too: the watchguard by
# about 0.6 px a row, the tall Oathkeeper and Axe-Lord by about 0.3). Each figure is drawn upright, where a pose is
# easy to judge, and then leaned row by row by whole pixels, so no pixel is blended.
LEAN = {"vault_warden": 0.3, "keep_warden": 0.3, "deep_sentinel": 0.3, "drowned_warden": 0.4, "iron_shade": 0.5, "teodric": 0.6,
        "ironpurse": 0.55, "ember_sprite": 0.0}


RIGID = {"vault_warden": ["helm", "helm_top", "door_rim", "door_face", "door_hub", "key_bow", "key_bit"],
         "teodric": ["head", "face", "bandage"], "ironpurse": ["head", "face", "mask", "sack", "neck"],
         "drowned_warden": ["helm", "anchor_ring"], "iron_shade": ["helm", "comb"], "keep_warden": ["helm", "crest", "mace_bit"],
         "deep_sentinel": ["helm"]}


def lean(p, k, rigid=()):
    """Lean the drawing before its outline is made: every row moves left by k px for each row it stands above the
    feet. Round and stiff things (a head, a helm, a round door, a sack) move whole, by their middle row's share, so
    they keep their shape."""
    W = 192
    names = {i: n for n, i in p.names.items()}
    lay = {"owner": -np.ones((64, W), int), "tone": np.zeros((64, W), np.float32), "ramp": -np.ones((64, W), int), "fixed": np.zeros((64, W), bool)}
    src = {"owner": p.owner, "tone": p.tone, "ramp": p.ramp, "fixed": p.fixed}
    raw = {}
    stiff = np.isin(p.owner, [p.names[n] for n in rigid if n in p.names])
    for y in range(64):
        x0 = 64 - int(round(k * (61 - y)))
        m = (p.owner[y] >= 0) & ~stiff[y]
        for key in lay:
            lay[key][y, x0:x0 + 64][m] = src[key][y][m]
    for (x, y), c in p.raw.items():
        raw[(x + 64 - int(round(k * (61 - y))), y)] = c
    for n in rigid:
        if n not in p.names:
            continue
        m = p.owner == p.names[n]
        if not m.any():
            continue
        group = m
        ys = np.nonzero(group)[0]
        anchor = RIGID_WITH.get(n, n)
        ma = p.owner == p.names.get(anchor, p.names[n])
        cy = np.nonzero(ma)[0].mean() if ma.any() else ys.mean()
        x0 = 64 - int(round(k * (61 - cy)))
        for key in lay:
            lay[key][:, x0:x0 + 64][m] = src[key][m]
    cols = np.nonzero((lay["owner"] >= 0).any(0))[0]
    w = cols.max() - cols.min() + 1
    left = cols.min() - max(0, min(64 - w, (64 - w) // 2 + 4))          # a little right of centre, as ours stand
    p.owner, p.tone, p.ramp, p.fixed = (np.ascontiguousarray(lay[key][:, left:left + 64]) for key in ("owner", "tone", "ramp", "fixed"))
    p.raw = {(x - left, y): c for (x, y), c in raw.items()}
    return max(0, w - 64)


# stiff parts that must move together move by one part's middle row
RIGID_WITH = {"helm_top": "helm", "face": "head", "bandage": "head", "mask": "head", "comb": "helm", "crest": "helm",
              "door_face": "door_rim", "door_hub": "door_rim", "neck": "sack"}


def build(name):
    fn, groups = FIGS[name]
    p = fn()
    if name in FIX:
        p = FIX[name](p) or p
    over = lean(p, LEAN.get(name, 0), RIGID.get(name, ()))
    if over:
        print(f"  {name}: {over} px too wide for the canvas once leaned")
    img = np.array(p.render("E"))
    # ---- the studio project: one layer per group of parts, the outline its own layer
    import studio
    d = studio.STUDIO / f"pl4_{name}"
    if d.exists():
        shutil.rmtree(d)
    pr = studio.new_project(f"pl4_{name}", 64, ("E",), False)
    used = np.zeros((64, 64), bool)
    for z, (layer, parts) in enumerate(groups):
        m = np.zeros((64, 64), bool)
        for q in parts:
            if q in p.names:
                m |= p.owner == p.names[q]
        for (x, y) in p.raw:
            pass
        lay = np.zeros_like(img)
        lay[m] = img[m]
        used |= m
        pr.data["layers"].append({"name": layer, "tag": layer, "pivot": None, "z": z, "locked": False})
        pr.save_image("E", layer, lay)
    rest = (img[..., 3] > 0) & ~used
    lay = np.zeros_like(img)
    lay[rest] = img[rest]
    pr.data["layers"].append({"name": "outline", "tag": "outline", "pivot": None, "z": len(groups), "locked": False})
    pr.save_image("E", "outline", lay)
    pr.save()
    assert (studio.compose(pr, "E", 0) == img).all()
    OUT.mkdir(parents=True, exist_ok=True)
    gridview(Image.fromarray(img), 12).save(OUT / f"{name}.png")
    Image.fromarray(img).save(OUT / f"{name}_E.png")
    ys, xs = np.nonzero(img[..., 3])
    print(f"{name}: x {xs.min()}-{xs.max()}, y {ys.min()}-{ys.max()}; clipped {p.clipped}; {OUT / (name + '.png')}")
    return img


def beside(names, out, extra=()):
    """The frames at 4x and game size on plain grey, with our approved figures beside them."""
    ims = [(n, Image.open(OUT / f"{n}_E.png").convert("RGBA")) for n in names]
    ims += [("ours: " + n, Image.open(ROOT / "art" / "output" / n / "frames" / "E_0.png").convert("RGBA")) for n in extra]
    from PIL import ImageDraw
    Z = 4
    sh = Image.new("RGBA", (len(ims) * (64 * Z + 12) + 12, 64 * Z + 64 + 40), (150, 150, 150, 255))
    d = ImageDraw.Draw(sh)
    for i, (n, im) in enumerate(ims):
        x = 12 + i * (64 * Z + 12)
        d.text((x, 4), n, fill=(0, 0, 0))
        sh.alpha_composite(big(im, Z), (x, 18))
        sh.alpha_composite(im, (x + 96, 22 + 64 * Z))
    sh.convert("RGB").save(out)
    print("wrote", out)


ORDER = ["vault_warden", "teodric", "ironpurse", "drowned_warden", "ember_sprite", "iron_shade", "keep_warden", "deep_sentinel"]
TITLE = {"vault_warden": "The Vault Warden", "teodric": "Patrolman Teodric", "ironpurse": "Ironpurse", "drowned_warden": "The Drowned Warden",
         "ember_sprite": "Ember Sprite", "iron_shade": "Iron Shade", "keep_warden": "Keep Warden", "deep_sentinel": "Deep Sentinel"}
NOW = {"vault_warden": (131, "axe_lord"), "teodric": (134, "watchguard"), "ironpurse": (129, "paymaster"), "drowned_warden": (131, "stairwarden"),
       "ember_sprite": (49, None), "iron_shade": (129, "vault_wraith"), "keep_warden": (131, "oathkeeper"), "deep_sentinel": (131, "sentinel")}


def sheet():
    """The eight standing east frames on one sheet for the lead: 5x and game size, each with the Tibia look it wears
    today and our approved figure of its family beside it (local picture: it holds Tibia sprites)."""
    from PIL import ImageDraw, ImageFont
    import construct as C
    try:
        fnt, small = ImageFont.truetype("arial.ttf", 15), ImageFont.truetype("arial.ttf", 11)
    except OSError:
        fnt = small = ImageFont.load_default()
    Z, CW, CH = 5, 64 * 5 + 280, 64 * 5 + 44
    sh = Image.new("RGBA", (4 * CW + 20, 2 * CH + 40), (150, 150, 150, 255))
    d = ImageDraw.Draw(sh)
    d.text((10, 6), "PL4: sketch A finished, standing east frame only (5x and game size), beside today's Tibia look and our approved figure",
           fill=(0, 0, 0), font=fnt)
    for i, n in enumerate(ORDER):
        x, y = 10 + (i % 4) * CW, 34 + (i // 4) * CH
        im = Image.open(OUT / f"{n}_E.png").convert("RGBA")
        d.text((x, y), TITLE[n], fill=(0, 0, 0), font=fnt)
        sh.alpha_composite(big(im, Z), (x, y + 20))
        rx = x + 64 * Z + 6
        d.text((rx, y + 22), "game size", fill=(40, 40, 40), font=small)
        sh.alpha_composite(im, (rx, y + 34))
        lid, ours = NOW[n]
        yy = y + 104
        try:
            lk = C.tibia_look(lid)
            d.text((rx, yy), f"today: Tibia {lid}", fill=(40, 40, 40), font=small)
            sh.alpha_composite(big(Image.fromarray(lk.frames["E"][0]), 2), (rx, yy + 12))
            rx += 134
        except Exception as e:
            print("no Tibia reference:", e)
        if ours:
            o = Image.open(ROOT / "art" / "output" / ours / "frames" / "E_0.png").convert("RGBA")
            d.text((rx, yy), f"ours: {ours}", fill=(40, 40, 40), font=small)
            sh.alpha_composite(big(o, 2), (rx, yy + 12))
    sh.convert("RGB").save(OUT / "pl4_standing_east.png")
    print("wrote", OUT / "pl4_standing_east.png")


if __name__ == "__main__":
    if "--sheet" in sys.argv:
        sheet()
        sys.exit()
    if "--beside" in sys.argv:
        beside([n for n in FIGS if (OUT / f"{n}_E.png").exists()], OUT / "beside.png", ["axe_lord", "watchguard", "oathkeeper"])
        sys.exit()
    names = [a for a in sys.argv[1:] if not a.startswith("--")] or list(FIGS)
    for n in names:
        build(n)
