#!/usr/bin/env python3
"""The six once-a-season monsters (docs/design/once-a-season-monsters.md; Jay, Q187: "yes this sounds good to me"):
three rough sketches of each, south and east, for his pick through the lead. Sketch stage only: no sprite files.

  python art/sketches/season_sketches.py [name ...]    # sheets -> .local/review/season/<name>.png (local only)

The four animals are drawn once facing east and turned about the diagonal for the south (Tibia's rule); the Walking
Cairn and the Watchman stand upright and are drawn for each view. Each sheet shows the closest Tibia looks beside
ours (comparison only), so the sheets stay under .local/.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import figkit as F  # noqa: E402
import hl9_pix as X  # noqa: E402
import pixkit as K  # noqa: E402
import pl4_sketches as P  # noqa: E402
from pixkit import H, Pix  # noqa: E402

P.MONSTERS.clear()
P.OUT = F.ROOT / ".local" / "review" / "season"
monster, idea = P.monster, P.idea

QUILL = H("#140c08 #26180f #3b2617 #543822 #6e4c30 #8c6644 #b08c64 #dcc09a")
QTIP = H("#6e5e42 #8b7a5a #a99772 #c7b38a #dbc9a0 #e7d9b4 #f3e8c9 #fff8de")
FACE = H("#3a2414 #573820 #754e2e #93663e #b08052 #c89a6a #dcb486 #eed0a6")
SILVER = H("#22262e #3c424e #5a6270 #7c8494 #a0a8b6 #c2c8d4 #e0e4ec #fafcff")
BLACK = H("#050506 #0c0c0e #151517 #1f1f22 #2c2c30 #3c3c42 #4e4e56 #62626c")
WHITE = H("#5c5a54 #7c7a72 #9c9a90 #bab8ae #d2d0c6 #e4e2da #f2f0ea #fffffa")
GREY = H("#1a1c20 #2e3136 #44484e #5c6168 #777c84 #9499a0 #b2b6bc #d2d5d9")
LEAF = H("#0a2408 #123a0e #1c5216 #2a6c20 #3e882e #58a442 #7cc060 #a6dc88")
BERRY = H("#3c0408 #5c0a0e #801216 #a81c1e #cc302a #e4503e #f2765c #fca08a")
BRASSL = H("#2a1c04 #48300a #6a4a10 #8e6818 #b28a26 #d2aa40 #ecca66 #fce696")
LIGHT = H("#8a4a00 #b87000 #e09a10 #f8c030 #ffdc60 #ffec94 #fff6c4 #fffff0")
IRONC = H("#101216 #20242a #343a42 #4c545e #68727e #8892a0 #aab4c0 #d0d8e2")
HERON = H("#1c2026 #30363e #485058 #626c76 #808a94 #a0aab2 #c0c8ce #e2e6ea")
HERON_D = H("#0a0c10 #14181e #20262e #2e363e #3e4850 #505c66 #64707a #7a868e")
BEAK = H("#4a2c04 #6c440a #906012 #b47e1c #d29c2e #e6b84c #f4d274 #fde9a4")
REED = H("#1c2608 #2e3e0e #445816 #5c7420 #78902e #96aa44 #b4c466 #d2dc90")
CATTAIL = H("#1c0e06 #2e180a #442410 #5c3218 #744222 #8c5630 #a46c42 #bc8458")
GLASS = H("#0c2a4a #144670 #1e6698 #2e88be #4cace0 #80ccf2 #b8e6fa #eefaff")
GLASS_D = H("#06162c #0c2848 #143e68 #1e5688 #2c70a8 #4490c6 #68b0de #94ccee")
GLOWC = H("#2e88be #4cace0 #80ccf2 #a8e0fa #c8eefc #e0f6fe #f2fcff #ffffff")
STONE = H("#141617 #232627 #353a3a #4b5150 #646a68 #828884 #a2a7a0 #c4c8be")
STONE_W = H("#1e1812 #33291e #4a3c2c #63523c #7e6a50 #9a8468 #b6a084 #d2bea2")
MOSS = H("#0c1c08 #16300e #224616 #325e20 #46782e #5e9240 #7cac58 #a0c67a")
GHOST = H("#0e2630 #1a3e4c #2a5a6a #408090 #5ea4b0 #86c4cc #b4e0e4 #e4f8f8")
GHOST_D = H("#06141a #0c222c #143440 #1e4a58 #2c6474 #3e8090 #569caa #74b8c4")
RUSTI = H("#1a0c06 #2e160a #482410 #643418 #824824 #a06034 #bc7c4a #d69a66")


def dots(p, pts, rmp, tone):
    p.set([(round(x), round(y)) for x, y in pts], rmp, tone)


def glow(p, pts, rmp=LIGHT, tone=6):
    for x, y in pts:
        p.colour([(round(x), round(y))], rmp[tone])


# =====================================================================================================================
# 1. Thimble, the Hedge Queen
def thimble_crown(p, x, y, tilt=0):
    """A silver thimble worn as a crown: a small domed cup, a rolled rim, dimples."""
    pts = [(x - 2.6 + tilt, y - 6.4), (x + 2.6 + tilt, y - 6.4), (x + 3.4, y), (x - 3.4, y)]
    p.part("thimble", Pix.m_poly(pts, 0.4), SILVER, lo=2.5, hi=7, r=1)
    p.part("thimble_rim", Pix.m_tube([(x - 3.8, y + 0.6), (x + 3.8, y + 0.6)], 1.8, smooth=False), SILVER, lo=4, hi=7, r=1, sep=None)
    dots(p, [(x - 1 + tilt * 0.6, y - 4), (x + 1 + tilt * 0.6, y - 4), (x, y - 2), (x + 2, y - 2), (x - 2, y - 2)], SILVER, 1.5)
    return p


def hedgehog(kind="crown"):
    p = Pix()
    for nm, x in (("foot_hf", 20), ("foot_ff", 46)):
        p.part(nm, Pix.m_ell(x, 57.4, 3.4, 2.2), FACE, lo=0.6, hi=3, r=1)
    body = [(6, 48), (7, 37), (13, 26), (24, 19), (36, 18), (46, 23), (51, 32), (52, 44), (48, 54), (32, 57), (14, 56)]
    p.part("body", Pix.m_blob(body), QUILL, lo=1, hi=5, r=5, top=0.5)
    p.shade(Pix.m_blob([(8, 47), (22, 50), (38, 50), (50, 45), (50, 60), (8, 60)]), -1.0, on=["body"])       # the belly's shadow
    p.paint(Pix.m_blob([(18, 52), (32, 53.4), (46, 50), (47, 57), (20, 58)]), FACE, d=0.5, on=["body"])      # the soft belly
    big = kind == "pins"
    # quills: rows of spines standing back off the dome, pale at the tip
    if not big:
        p.fur(["body"], lambda x, y: 205 + (x - 30) * 0.9, gap=3, length=(3, 5), seed=4, dark=0.35, amp=1.3)
    ring = [(9, 40), (11, 33), (15, 27), (20, 23), (26, 20), (32, 18.6), (38, 19), (43, 21.6), (47.6, 26)]
    inner = [(14, 41), (18, 34), (23, 29), (29, 26), (35, 25), (41, 27), (19, 45), (25, 38), (31, 34), (37, 33), (43, 35),
             (27, 46), (33, 43), (39, 42)]
    for i, (x, y) in enumerate(ring):
        a = math.radians(200 + i * 11)
        X.spike(p, f"q{i}", x, y, 7.5 if big else 5.2, w=3.4 if big else 3.0, lean=(math.cos(a), math.sin(a) * 1.0 - 0.0),
                rmp=QTIP, along=(-math.sin(a), math.cos(a)))
    for i, (x, y) in enumerate(inner if not big else inner[::2]):
        X.spike(p, f"qi{i}", x, y, 6.5 if big else 4.6, w=3.0, lean=(-0.62, -0.78), rmp=QTIP)
    # the face: a long soft snout, a black nose, a bright eye, a round ear
    head = [(45, 35), (50, 33), (56, 37), (61.4, 44), (62, 48), (58, 51), (51, 51), (46, 47)]
    p.part("head", Pix.m_blob(head), FACE, lo=1.5, hi=6.4, r=2, top=0.3)
    p.part("ear", Pix.m_ell(48.6, 35.6, 2.4, 2.4), FACE, lo=1, hi=4.5, r=1)
    p.part("nose", Pix.m_ell(61.6, 46.4, 1.5, 1.5), BLACK, lo=0.5, hi=4, r=1, sep=None)
    dots(p, [(55, 42), (55, 43)], BLACK, 0)
    glow(p, [(55, 42)], WHITE, 7)
    for nm, x in (("foot_hn", 14), ("foot_fn", 42)):
        p.part(nm, Pix.m_ell(x, 58.6, 4, 2.4), FACE, lo=1.5, hi=5, r=1)
    if kind == "hedge":                       # she has walked through every hedge on the floor and kept a piece of each
        for i, (x, y, a) in enumerate(((16, 30, 0.5), (24, 24, 0.2), (33, 22, -0.2), (41, 26, 0.6), (21, 38, 0.3), (31, 31, 0.9), (38, 37, 0.1))):
            p.part(f"leaf{i}", Pix.m_tube([(x, y), (x + 4 * math.cos(a) - 2, y - 4 * math.sin(a) - 2.6)], (3.4, 1.2), smooth=False), LEAF,
                   lo=2, hi=7, r=1)
        for i, (x, y) in enumerate(((19, 27), (28, 27), (37, 24), (26, 35), (36, 31), (43, 31), (14, 37))):
            p.part(f"berry{i}", Pix.m_ell(x, y, 1.5, 1.5), BERRY, lo=3, hi=7, r=1)
        p.part("needle", Pix.m_tube([(29, 17), (41, 9)], 1.2, smooth=False), SILVER, lo=5, hi=7, r=1)
        thimble_crown(p, 50.6, 33, tilt=1)
    elif kind == "pins":                      # a pincushion: long white-tipped quills and dressmaker's pins among them
        for i, (x, y, c) in enumerate(((17, 22, BERRY), (27, 14, GLASS), (38, 13, LIGHT), (45, 18, BERRY))):
            p.part(f"pin{i}", Pix.m_tube([(x + 3, y + 8), (x, y)], 1.1, smooth=False), SILVER, lo=4, hi=7, r=1)
            p.part(f"pinhead{i}", Pix.m_ell(x, y, 1.8, 1.8), c, lo=3, hi=7, r=1)
        thimble_crown(p, 50.6, 33)
    else:
        thimble_crown(p, 50.6, 33)
    return p


monster("thimble", title="Thimble, the Hedge Queen (once a season, levels 6 to 11)",
        where="A hedgehog the size of a pony with a silver thimble for a crown. Tibia has no hedgehog: the nearest looks are beside it.",
        now=105, alikes=[(105, "Badger"), (106, "Skunk")], ours=None,
        pick="B. The leaves and berries make her the queen of the hedge and nothing in Tibia looks like it; A is the plainest read at game size.")
idea("thimble", "A", "The thimble crown: a round dome of short pale-tipped quills, a long soft snout, the silver thimble sitting on her brow")(lambda: hedgehog())
idea("thimble", "B", "The hedge on her back: leaves and red berries caught all through the quills, a threaded needle stuck among them, the thimble tipped forward")(lambda: hedgehog("hedge"))
idea("thimble", "C", "The pincushion: fewer, longer quills and four dressmaker's pins with coloured heads standing in her back")(lambda: hedgehog("pins"))

# =====================================================================================================================
# 2. Mattock, the Old Digger
def lamp(p, x, y, name="lamp", lit=True, s=1.0):
    """A miner's lamp: a brass cap and foot, a glass with the flame in it, a wire bail."""
    p.part(name + "_cap", Pix.m_tube([(x - 2.0 * s, y - 4.2 * s), (x + 2.0 * s, y - 4.2 * s)], 1.6, smooth=False), BRASSL, lo=2, hi=6.4, r=1)
    p.part(name + "_foot", Pix.m_tube([(x - 2.6 * s, y + 4.0 * s), (x + 2.6 * s, y + 4.0 * s)], 1.6, smooth=False), BRASSL, lo=1.5, hi=5.4, r=1)
    p.part(name + "_glass", Pix.m_ell(x, y, 3.0 * s, 3.6 * s), LIGHT if lit else IRONC, lo=3 if lit else 1, hi=7 if lit else 4, r=1)
    if lit:
        glow(p, [(x, y), (x, y - 1)], LIGHT, 7)
    return p


def badger(kind="lamp"):
    p = Pix()
    X.leg(p, "hind_far", [(19, 49), (18, 53), (18, 56)], (6, 4.6), BLACK, hoof=BLACK, lo=0.5, hi=3)
    X.leg(p, "fore_far", [(46, 48), (47, 53), (48, 56)], (6, 4.6), BLACK, hoof=BLACK, lo=0.5, hi=3)
    p.part("tail", Pix.m_tube([(8, 42), (4, 45), (3, 50)], (5, 2.4)), GREY, lo=1.5, hi=5, r=1)
    body = [(6, 47), (8, 37), (16, 30), (28, 27), (40, 28), (48, 33), (51, 41), (50, 50), (44, 55), (22, 56), (10, 53)]
    p.part("body", Pix.m_blob(body), GREY, lo=1.2, hi=6.4, r=5, top=0.6)
    p.shade(Pix.m_blob([(7, 45), (20, 47), (36, 47), (50, 43), (51, 60), (7, 60)]), -1.2, on=["body"])
    p.paint(Pix.m_blob([(9, 49), (24, 51), (40, 51), (49, 47), (49, 58), (10, 58)]), BLACK, d=1.0, on=["body"])            # the black belly
    p.fur(["body"], lambda x, y: 150 if y < 40 else 110, gap=3, length=(3, 6), seed=6, dark=0.5, deep=0.15)
    X.leg(p, "hind_near", [(13, 51), (12, 56), (12, 60)], (7.5, 5.6), BLACK, hoof=BLACK, lo=1, hi=4.4)
    X.leg(p, "fore_near", [(41, 51), (41, 56), (42, 60)], (7.5, 5.6), BLACK, hoof=BLACK, lo=1, hi=4.4)
    for i, (x0, y0) in enumerate(((44, 59.6), (46.4, 60.4), (20, 56.4), (50.4, 56.4))):                                    # iron claws, long and pale
        for k in range(3 if i < 2 else 2):
            p.part(f"claw{i}{k}", Pix.m_tube([(x0 + k * 1.2, y0 - 0.6 + k * 0.3), (x0 + 5 + k * 1.6, y0 + 1.2)], (1.8, 0.8), smooth=False), IRONC,
                   lo=4, hi=7, r=1, sep=None)
    # the head: a long white wedge carried low, a black stripe through each eye, a grey old muzzle
    head = [(45, 36), (50, 33), (56, 35), (61, 41), (62.6, 46), (60, 49.6), (53, 50), (47, 47)]
    p.part("head", Pix.m_blob(head), WHITE, lo=2, hi=7, r=2, top=0.3)
    stripe = Pix.m_tube([(46, 37.4), (52, 39.6), (57, 43.4), (60.6, 46)], (4.2, 2.0))
    p.paint(stripe, BLACK, d=-2.5, on=["head"])
    p.paint(Pix.m_ell(60.4, 47.4, 2.6, 2.2), GREY, d=0.5, on=["head"])                                                      # the grey muzzle
    p.part("nose", Pix.m_ell(62, 46.6, 1.4, 1.4), BLACK, lo=0.5, hi=3.4, r=1, sep=None)
    p.part("ear", Pix.m_ell(48.4, 34.4, 2.4, 2.0), BLACK, lo=1, hi=4, r=1)
    dots(p, [(49, 33)], WHITE, 6)
    glow(p, [(54, 41)], LIGHT, 5)                                                                                           # a lamp-lit eye
    if kind == "lamp":                        # the lamp tangled in the fur of the shoulders, its strap round the chest
        p.part("strap", Pix.m_tube([(36, 28), (38, 40), (37, 52)], 2.0), RUSTI, lo=2, hi=5.4, r=1)
        lamp(p, 35.4, 22.6, s=1.15)
    elif kind == "pick":                      # the head of a miner's pick still caught in his harness, the lamp at his throat
        p.part("strap", Pix.m_tube([(30, 27), (32, 40), (31, 53)], 2.0), RUSTI, lo=2, hi=5.4, r=1)
        p.part("haft", Pix.m_tube([(31, 27), (25, 12)], 2.2, smooth=False), STONE_W, lo=2, hi=6, r=1)
        p.part("pick", Pix.m_tube([(13, 17), (20, 11), (28, 10.4), (36, 14), (41, 20)], (1.4, 3.6)), IRONC, lo=2, hi=7, r=1)
        p.stroke([(16, 37), (22, 33), (27, 36)], -2.2, on=["body"])                                                         # an old scar
        lamp(p, 46.4, 52, s=0.8)
    else:                                     # a miner's helmet jammed on his head, the candle lamp at its front
        hx, hy = 51.4, 33.6
        p.part("helmet", Pix.m_blob([(45.6, hy + 1.6), (47, hy - 3.6), (51.6, hy - 5.6), (56, hy - 3.4), (57.6, hy + 2.4), (51, hy + 3)]),
               BRASSL, lo=2, hi=6.6, r=2)
        p.part("brim", Pix.m_tube([(45, hy + 2.6), (51, hy + 3.6), (59.6, hy + 3.4)], 1.8), BRASSL, lo=1.5, hi=5, r=1, sep=None)
        lamp(p, 57.6, hy - 1.4, s=0.75)
        p.part("rope", Pix.m_tube([(22, 30), (27, 40), (24, 52)], 2.6), STONE_W, lo=2.5, hi=6.4, r=1)
        p.part("rope2", Pix.m_tube([(26, 29), (31, 40), (28, 53)], 2.6), STONE_W, lo=2.5, hi=6.4, r=1)
    return p


monster("mattock", title="Mattock, the Old Digger (once a season, levels 11 to 16)",
        where="A grey-muzzled badger with iron claws and a miner's lamp tangled in its fur. Beside Tibia's Badger and Mole: ours is three times the size, carries the mine with it and its claws are iron.",
        now=105, alikes=[(105, "Badger"), (1048, "Mole")], ours=None,
        pick="A. The lit lamp on the shoulders is one bright point nobody will miss at game size; B tells the most story.")
idea("mattock", "A", "The lamp in the fur: the lit miner's lamp rides on his shoulders, its strap grown into the coat; long iron claws on every foot")(lambda: badger())
idea("mattock", "B", "The pick in his back: the head of a miner's pick still caught in his harness, an old scar down the flank, the lamp swinging at his throat")(lambda: badger("pick"))
idea("mattock", "C", "The foreman: a brass miner's helmet jammed on his head with the lamp at its front, coils of rope round his middle")(lambda: badger("helmet"))


# =====================================================================================================================
# 3. The Heron King
def reed_crown(p, x, y, cattails=False, n=5):
    for i in range(n):
        a = math.radians(-130 + i * (80 / max(1, n - 1)))
        h = (6.5, 8.5, 9.5, 8.5, 6.5, 7, 8)[i % 7]
        tip = (x - 2.4 + i * 1.3 + math.cos(a) * h, y + math.sin(a) * h)
        p.part(f"reed{i}", Pix.m_tube([(x - 2.4 + i * 1.3, y), tip], (1.6, 0.8), smooth=False), REED, lo=3, hi=7, r=1, sep=None)
        if cattails and i % 2 == 0:
            p.part(f"cat{i}", Pix.m_ell(tip[0], tip[1], 1.4, 2.2), CATTAIL, lo=2, hi=6, r=1)
    p.part("crown_band", Pix.m_tube([(x - 3.4, y + 0.4), (x + 3.4, y + 0.6)], 1.8, smooth=False), REED, lo=1, hi=4.4, r=1, sep=None)
    return p


def heron(kind="tall"):
    p = Pix()
    strike = kind == "strike"
    # long legs: the far one a tone down, knees that bend backward, three long toes
    for nm, x, rmp, lo, hi in (("leg_far", 31, BEAK, 0.5, 3), ("leg_near", 26, BEAK, 1.5, 5.4)):
        p.part(nm, Pix.m_tube([(x, 41), (x - 2, 50), (x + 0.6, 59)], (2.2, 1.6), smooth=False), rmp, lo=lo, hi=hi, r=1)
        p.part(nm + "_toes", Pix.m_tube([(x - 2.4, 60.4), (x + 5, 60.4)], 1.4, smooth=False), rmp, lo=lo, hi=hi, r=1, sep=None)
    p.part("tail", Pix.m_blob([(8, 36), (16, 33), (17, 41), (9, 46), (5, 44)]), HERON_D, lo=1, hi=5, r=2)
    body = [(12, 33), (20, 27), (30, 26), (37, 30), (38, 37), (33, 43), (22, 44), (14, 41)]
    p.part("body", Pix.m_blob(body), HERON, lo=1.5, hi=6.6, r=4, top=0.5)
    p.paint(Pix.m_blob([(24, 38), (34, 36), (37, 40), (32, 44), (24, 44)]), WHITE, d=0.5, on=["body"])                    # the pale breast
    if kind == "cloak":                       # the wings held half open like a king's cloak
        for nm, pts, rmp in (("wing_far", [(22, 28), (30, 14), (38, 8), (36, 22), (32, 32)], HERON_D),
                             ("wing", [(12, 31), (4, 22), (2, 36), (5, 50), (12, 56), (17, 47), (24, 38), (23, 30)], HERON)):
            p.part(nm, Pix.m_blob(pts), rmp, lo=1.5, hi=6.4, r=3)
        for i in range(5):                                                                                                 # black flight feathers
            p.stroke([(5 + i * 3, 36 + i * 1.5), (4 + i * 3, 52 - i * 2)], -2.4, on=["wing"])
        p.paint(Pix.m_blob([(2, 40), (5, 50), (12, 56), (15, 50), (8, 44)]), BLACK, d=1.0, on=["wing"])
    else:
        p.part("wing", Pix.m_blob([(12, 32), (22, 28), (31, 30), (29, 38), (19, 43), (9, 44), (6, 40)]), HERON_D, lo=1.5, hi=6, r=3)
        p.stroke([(13, 34), (22, 33), (29, 34)], 1.2, on=["wing"])
        p.stroke([(10, 39), (19, 38), (27, 37)], -1.6, on=["wing"])
        p.paint(Pix.m_blob([(6, 40), (12, 39), (19, 43), (9, 45)]), BLACK, d=1.0, on=["wing"])
    # the neck and head
    if strike:
        neck = [(35, 33), (41, 33), (46, 29), (50, 30)]
        hx, hy = 52.4, 30.4
    else:
        neck = [(35, 33), (40, 27), (37, 19), (38, 12)]
        hx, hy = 40, 9.6
    p.part("neck", Pix.m_tube(neck, (4.6, 3.0)), WHITE, lo=2, hi=7, r=1)
    p.stroke(neck[1:], -2.0, on=["neck"])                                                                                  # the dark streaks down the throat
    p.part("head", Pix.m_ell(hx, hy, 3.6, 3.0), WHITE, lo=2.5, hi=7, r=1)
    bx = 1 if not strike else 1
    p.part("beak", Pix.m_tube([(hx + 2.6, hy + 0.4), (hx + 12 * bx, hy + (3.4 if not strike else 2.0))], (2.6, 0.8), smooth=False), BEAK, lo=3, hi=7, r=1)
    p.paint(Pix.m_tube([(hx - 3.4, hy - 1.6), (hx + 2, hy - 1.4)], 1.8, smooth=False), BLACK, d=-2, on=["head"])           # the black brow
    p.part("plume", Pix.m_tube([(hx - 3, hy - 1), (hx - 8, hy + 1.4), (hx - 12, hy + 5)], (1.6, 0.8)), BLACK, lo=1, hi=4, r=1, sep=None)
    dots(p, [(hx + 1, hy)], BLACK, 0)
    glow(p, [(hx + 1, hy)], LIGHT, 5)
    if kind == "tall":
        reed_crown(p, hx - 0.4, hy - 2.6)
    elif kind == "cloak":
        reed_crown(p, hx - 0.4, hy - 2.6, cattails=True)
        for i, (x, y) in enumerate(((36, 37), (38, 34))):                                                                  # a chain of water lilies at the breast
            p.part(f"lily{i}", Pix.m_ell(x, y, 1.6, 1.6), WHITE, lo=5, hi=7, r=1)
    else:
        reed_crown(p, hx - 1.4, hy - 2.4, n=3)
        p.part("fish", Pix.m_blob([(59.6, 28.4), (62, 30), (62.4, 34), (60.4, 37), (58.6, 34), (58.4, 30.4)]), SILVER, lo=3, hi=7, r=1)
        p.part("fish_tail", Pix.m_poly([(60.4, 36.4), (58.4, 40), (62.6, 40)], 0.4), SILVER, lo=2, hi=6, r=1, sep=None)  # his breakfast, speared
    return p


def heron_south(kind="tall"):
    """The heron facing south, drawn for that view (the lead, 2026-12-23: the side view turned about the diagonal read
    as a bird lying down): a tall bird turned to face us still stands on its legs, the body seen from the front, the
    neck rising over it and the long beak pointing down toward us."""
    p = Pix()
    strike = kind == "strike"
    cx = 32
    for nm, x, lo, hi in (("leg_far", cx + 3.6, 1.0, 4.4), ("leg_near", cx - 3.4, 1.5, 5.4)):
        p.part(nm, Pix.m_tube([(x, 43), (x + 0.8, 51), (x - 0.4, 59)], (2.2, 1.6), smooth=False), BEAK, lo=lo, hi=hi, r=1)
        for i, dx in enumerate((-2.6, 0, 2.6)):                                                         # three toes toward us
            p.part(f"{nm}_toe{i}", Pix.m_tube([(x - 0.4, 59), (x - 0.4 + dx, 61.6)], 1.3, smooth=False), BEAK, lo=lo, hi=hi, r=1, sep=None)
    if kind == "cloak":                       # the wings held half open to both sides, black flight feathers for a hem
        for nm, sx in (("wing_far", 1), ("wing", -1)):
            pts = [(cx + sx * 6, 25), (cx + sx * 17, 21), (cx + sx * 25, 30), (cx + sx * 24, 43), (cx + sx * 18, 52), (cx + sx * 12, 47), (cx + sx * 7, 40)]
            p.part(nm, Pix.m_blob(pts), HERON if sx < 0 else HERON_D, lo=1.5, hi=6.4, r=3)
            for i in range(4):
                p.stroke([(cx + sx * (11 + i * 3.4), 27 + i), (cx + sx * (12 + i * 3.2), 48 - i * 2)], -2.4, on=[nm])
            p.paint(Pix.m_blob([(cx + sx * 25, 36), (cx + sx * 24, 43), (cx + sx * 18, 52), (cx + sx * 13, 47), (cx + sx * 19, 44)]), BLACK, d=1.0, on=[nm])
    body = [(cx - 8, 30), (cx - 4, 25), (cx + 4, 25), (cx + 8, 30), (cx + 8.6, 38), (cx + 5, 44.6), (cx - 5, 44.6), (cx - 8.6, 38)]
    p.part("body", Pix.m_blob(body), HERON, lo=1.5, hi=6.6, r=4, top=0.4)
    p.paint(Pix.m_blob([(cx - 4, 28), (cx + 4, 28), (cx + 5, 38), (cx + 2.6, 44.6), (cx - 2.6, 44.6), (cx - 5, 38)]), WHITE, d=0.5, on=["body"])   # the pale breast
    if kind != "cloak":                       # folded wings down both flanks, black at the tips
        for nm, sx, rmp in (("wing_far", 1, HERON_D), ("wing", -1, HERON_D)):
            p.part(nm, Pix.m_blob([(cx + sx * 6, 26.6), (cx + sx * 9.6, 30), (cx + sx * 10, 40), (cx + sx * 7, 47), (cx + sx * 5, 40), (cx + sx * 5.4, 31)]),
                   rmp, lo=1.5 if sx < 0 else 1, hi=6 if sx < 0 else 4.6, r=2)
            p.paint(Pix.m_blob([(cx + sx * 9.6, 40), (cx + sx * 7, 47.6), (cx + sx * 5.4, 42)]), BLACK, d=1.0, on=[nm])
    if strike:                                # the neck thrown down in front of the breast, the beak at the water
        neck = [(cx + 1, 27), (cx + 4, 34), (cx + 1, 41), (cx, 46)]
        hx, hy, tip = cx, 49, (cx - 0.6, 59.6)
    else:                                     # the neck in its S, seen from the front, the head high
        neck = [(cx, 27), (cx + 2.6, 21), (cx - 1.6, 15), (cx, 10)]
        hx, hy, tip = cx, 8.6, (cx - 0.6, 21)
    p.part("plume", Pix.m_tube([(hx + 2.6, hy - 1.6), (hx + 6.4, hy - 0.6), (hx + 8.6, hy + 3.4)], (1.6, 0.8)), BLACK, lo=1, hi=4, r=1, sep=None)
    p.part("neck", Pix.m_tube(neck, (4.6, 3.2)), WHITE, lo=2, hi=7, r=1)
    p.stroke(neck[:3], -2.0, on=["neck"])
    p.part("head", Pix.m_ell(hx, hy, 3.8, 3.2), WHITE, lo=2.5, hi=7, r=1, sep="all")
    p.part("beak", Pix.m_tube([(hx, hy + 1.6), tip], (3.0, 0.8), smooth=False), BEAK, lo=3, hi=7, r=1)                     # pointing down, toward us
    p.paint(Pix.m_tube([(hx - 3.6, hy - 1.4), (hx + 3.6, hy - 1.4)], 1.6, smooth=False), BLACK, d=-2, on=["head"])        # the black brow, both sides
    dots(p, [(hx - 2, hy), (hx + 2, hy)], BLACK, 0)
    glow(p, [(hx - 2, hy), (hx + 2, hy)], LIGHT, 5)
    if kind == "tall":
        reed_crown(p, hx, hy - 2.8)
    elif kind == "cloak":
        reed_crown(p, hx, hy - 2.8, cattails=True)
        for i, (x, y) in enumerate(((cx - 3, 30), (cx + 3, 30))):
            p.part(f"lily{i}", Pix.m_ell(x, y, 1.6, 1.6), WHITE, lo=5, hi=7, r=1)
    else:
        reed_crown(p, hx, hy - 2.8, n=3)
        p.part("fish", Pix.m_blob([(tip[0] - 4.6, tip[1] - 1), (tip[0] - 1, tip[1] - 2.4), (tip[0] + 3.6, tip[1] - 1), (tip[0] + 1, tip[1] + 2), (tip[0] - 3, tip[1] + 1.6)]),
               SILVER, lo=3, hi=7, r=1)
        p.part("fish_tail", Pix.m_poly([(tip[0] + 3, tip[1] - 0.4), (tip[0] + 6.4, tip[1] - 2.6), (tip[0] + 6.4, tip[1] + 2)], 0.4), SILVER, lo=2, hi=6, r=1, sep=None)
    return p


class HeronViews:
    def __init__(self, kind):
        self.f = {"S": heron_south(kind), "E": heron(kind)}

    def render(self, view):
        return self.f[view].render("E")


monster("heron_king", title="The Heron King (once a season, levels 15 to 20)",
        where="A tall grey heron in a crown of reeds, standing in the shallows of the Reedmarsh at dawn. Beside Tibia's Marsh Stalker and Terror Bird: ours is grey and white, crowned, and all spear.",
        now=530, alikes=[(530, "Marsh Stalker"), (218, "Terror Bird")], ours=None,
        pick="A. Tall, still and crowned is what a king of herons should be, and the long beak reads at game size; B is the grander picture if he may take more room.")
idea("heron_king", "A", "The still king: standing tall on two long legs, the neck in its S, a crown of green reed blades, a long black plume behind the head")(lambda: HeronViews("tall"))
idea("heron_king", "B", "The cloak: his wings held half open like a mantle, black flight feathers for its hem, cattails in the crown, water lilies at the breast")(lambda: HeronViews("cloak"))
idea("heron_king", "C", "The spear: the neck thrown forward and low for the strike, a silver fish on the point of the beak")(lambda: HeronViews("strike"))


# =====================================================================================================================
# 4. The Glass Fox
def facet(p, name, pts, tone, rmp=GLASS):
    p.part(name, Pix.m_poly(pts, 0.4), rmp, flat=tone, sep="all")
    return p


def fox(kind="facet"):
    """Round 2 (the lead: "more fox, less dog"): a narrow muzzle, tall ears, a deep chest and a tucked waist on long slim
    legs, and a brush as big as the body."""
    p = Pix()
    smooth = kind == "veins"
    R1, R2 = GLASS, GLASS_D

    def brush(name, pts, w=10.0):
        mid = len(pts) // 2
        p.part(name, Pix.m_tube(pts[:mid + 1], (3.4, w)) | Pix.m_tube(pts[mid:], (w, 1.4)), R1, lo=2, hi=7, r=3)
        tx, ty = pts[-1]
        tip = Pix.m_ell(tx, ty, 3.0, 3.0) & p.of(name)
        p.paint(tip, GLOWC, d=1.5, on=[name])                                  # the white tip of a fox's brush, as light

    if kind == "veins":                       # three tails, spread so each reads
        brush("tail0", [(20, 42), (14, 35), (11, 25), (14, 16)], 7.0)
        brush("tail2", [(20, 45), (13, 50), (6, 52), (2, 48)], 7.0)
        brush("tail1", [(20, 43), (12, 43), (5, 38), (2, 30)], 7.5)
    elif kind == "shards":
        p.part("tail0", Pix.m_tube([(20, 43), (13, 44), (8, 40)], (4, 6)), R1, lo=2, hi=7, r=2)
        for i, (x, y, a, h) in enumerate(((9, 41, 185, 9), (9, 39, 215, 12), (10, 38, 250, 11), (8, 43, 150, 8), (11, 37, 285, 7))):
            X.spike(p, f"ts{i}", x, y, h, w=4.0, lean=(math.cos(math.radians(a)), math.sin(math.radians(a))), rmp=GLOWC,
                    along=(-math.sin(math.radians(a)), math.cos(math.radians(a))))
    else:
        brush("tail0", [(20, 43), (12, 46), (6, 41), (4, 31)])
    # the far legs: slim, a tone down
    for nm, pts in (("leg_hf", [(27, 47), (25.6, 52), (27, 57.6)]), ("leg_ff", [(44, 47), (44.6, 52), (45.6, 57.6)])):
        p.part(nm, Pix.m_tube(pts, (3.0, 1.4), smooth=False), R2, lo=1, hi=4.4, r=1)
    body = [(17, 43), (19, 36), (26, 32.6), (35, 32.6), (42, 35), (46, 41), (44.4, 51), (36, 51.6), (27, 49.6), (20, 49.6)]
    if smooth:
        p.part("body", Pix.m_blob(body), R1, lo=1.5, hi=6, r=3, top=0.6)
    else:                                     # cut faces: a lit back, a mid flank, a bright shoulder, a dark belly
        p.part("body", Pix.m_poly(body, 0.4), R1, flat=3)
        facet(p, "f_back", [(19, 36), (26, 32.6), (35, 32.6), (42, 35), (37, 39.6), (25, 39.6)], 6)
        facet(p, "f_rump", [(17, 43), (19, 36), (25, 39.6), (22, 47)], 4.6)
        facet(p, "f_shoulder", [(37, 39.6), (42, 35), (46, 41), (44.4, 51), (37, 48)], 5)
        facet(p, "f_belly", [(20, 49.6), (22, 47), (37, 48), (36, 51.6), (27, 49.6)], 1.6)
    # the near legs: a hind leg with its hock, a straight fore leg, small feet
    p.part("leg_hn", Pix.m_tube([(22.6, 46), (20, 51.6), (22.4, 55), (22, 59.6)], (5.4, 1.8)), R1, lo=2, hi=6, r=1)
    p.part("leg_fn", Pix.m_tube([(40.6, 48), (41, 54), (41.8, 59.6)], (4.2, 1.8), smooth=False), R1, lo=2, hi=6, r=1)
    dots(p, [(23, 60), (43, 60)], GLOWC, 6)
    # the neck carries the head high
    p.part("neck", Pix.m_tube([(41, 41), (45, 35), (48, 30)], (12, 7.4)), R1, lo=2, hi=6.4, r=2)
    p.paint(Pix.m_tube([(44, 47), (47, 41), (50, 35)], 3.4), GLOWC, d=0.5, on=[n for n in ("neck", "body", "f_shoulder") if n in p.names])            # the white bib, as light
    # the head: a small skull, a long narrow muzzle, two tall ears
    p.part("ear_far", Pix.m_poly([(49.6, 27.4), (52.6, 15.6), (55, 27.6)], 0.4), R2, lo=2, hi=5, r=1)
    p.part("cheek", Pix.m_poly([(45, 29), (50, 31), (46.4, 36.6)], 0.4), R1, lo=3, hi=7, r=1)
    p.part("head", Pix.m_ell(49.8, 28.8, 5.4, 4.6), R1, lo=2, hi=6.6, r=2)
    p.part("muzzle", Pix.m_tube([(52.6, 30), (61.6, 33.6)], (4.4, 1.6), smooth=False), R1, lo=2.5, hi=7, r=1, sep=None)
    p.part("ear_near", Pix.m_poly([(45, 28.6), (46, 15), (51, 26.6)], 0.4), R1, lo=3, hi=7, r=1)
    p.paint(Pix.m_poly([(46.4, 26), (46.8, 19), (49, 25)], 0.4), GLASS_D, d=-1.5, on=["ear_near"])                            # the ear's dark inside
    dots(p, [(62, 34)], GLASS_D, 0)
    if not smooth:
        p.stroke([(46, 31), (50, 33.6), (55, 34.6)], -1.6, on=["head", "muzzle"])                                           # the cheek's cut edge
    dots(p, [(52, 29)], GLASS_D, 0)
    glow(p, [(53, 29)], GLOWC, 7)                                                                                           # the eye is a spark
    # the light inside
    if kind == "facet":
        p.part("heart", Pix.m_ell(39.6, 43, 2.8, 2.4), GLOWC, lo=5, hi=7, r=1, sep=None)
    elif kind == "shards":
        for i, (x, y, h) in enumerate(((21, 36, 6), (26, 33.6, 9), (31.6, 33.4, 11), (37, 34, 8), (41.6, 36, 5))):  # a ridge of crystal up the back
            X.spike(p, f"sp{i}", x, y, h, w=4.0, lean=(-0.3, -0.95), rmp=GLOWC, along=(1, 0))
        p.part("heart", Pix.m_ell(39.6, 43.4, 2.4, 2.0), GLOWC, lo=5, hi=7, r=1, sep=None)
    else:                                     # light runs through it in veins and leaves a track behind each foot
        for pts in ([(20, 42), (27, 40), (34, 41.6), (41, 41), (46, 35), (49, 31), (56, 33)], [(27, 40), (22, 50), (22, 58)], [(41, 41), (41, 52), (42, 58)]):
            p.stroke(pts, 0, on=["body", "head", "neck", "muzzle", "leg_hn", "leg_fn"], absolute=7)
        glow(p, [(12, 60), (15, 61), (31, 61), (34, 60)], GLOWC, 5)
    return p


monster("glass_fox", title="The Glass Fox (once a season, levels 19 to 24)",
        where="A fox grown out of shard crystal with light moving inside it, in the Shard Fields at night. Beside Tibia's Fox and Winter Wolf: ours is cut glass, blue, and lit from within.",
        now=1029, alikes=[(1029, "Fox"), (52, "Winter Wolf")], ours=None,
        pick="B. The ridge of crystal up the back and the shard tail give it a shape no Tibia fox has; C is the one that shows its trick (three tails for the three foxes, tracks of light).")
idea("glass_fox", "A", "Cut glass: the whole fox in flat faces like a cut gem, a lit back and a dark belly, one glowing heart in the chest, a spark at the tail's tip")(lambda: fox())
idea("glass_fox", "B", "Grown from the shards: a ridge of bright crystal up the spine and a tail that is a cluster of shards")(lambda: fox("shards"))
idea("glass_fox", "C", "Three tails: smooth clear glass with light running through it in veins, three tails for its three selves, tracks of light where it has stepped")(lambda: fox("veins"))


# =====================================================================================================================
# 5. The Walking Cairn (it stands upright: drawn for each view)
def stone(p, name, x, y, rx, ry, rmp=STONE, moss=False, lo=1.5, hi=6.4):
    k = (hash(name) % 5 - 2) * 0.12
    pts = [(x - rx, y + ry * 0.2), (x - rx * 0.7, y - ry * (0.8 + k)), (x + rx * 0.2, y - ry), (x + rx * (0.9 + k), y - ry * 0.5),
           (x + rx, y + ry * 0.4), (x + rx * 0.4, y + ry), (x - rx * 0.6, y + ry * (0.9 - k))]
    p.part(name, Pix.m_blob(pts), rmp, lo=lo, hi=hi, r=2, top=0.3)
    if moss:
        p.paint(Pix.m_ell(x - rx * 0.3, y - ry * 0.7, rx * 0.6, ry * 0.5), MOSS, d=0.5, on=[name])
    return p


def lantern(p, x, y, cracked=True):
    p.part("lan_frame", Pix.m_poly([(x - 3.4, y - 4), (x + 3.4, y - 4), (x + 3.4, y + 4.4), (x - 3.4, y + 4.4)], 0.4), IRONC, lo=1, hi=4, r=1)
    p.part("lan_glass", Pix.m_poly([(x - 2.2, y - 2.6), (x + 2.2, y - 2.6), (x + 2.2, y + 3), (x - 2.2, y + 3)], 0.4), LIGHT, lo=3, hi=7, r=1, sep=None)
    p.part("lan_top", Pix.m_poly([(x - 2.4, y - 4), (x, y - 6.6), (x + 2.4, y - 4)], 0.4), IRONC, lo=2, hi=5, r=1, sep=None)
    if cracked:
        p.stroke([(x - 2, y - 2), (x, y), (x - 1, y + 3)], 0, on=["lan_glass"], absolute=1)
    glow(p, [(x + 1, y), (x + 1, y - 1)], LIGHT, 7)
    return p


def cairn(view, kind="stack"):
    p = Pix()
    e = view == "E"
    c = 32 if not e else 30                    # the middle line; facing east the far side closes up behind the near
    sp = (lambda d: c + d) if not e else (lambda d: c + d * 0.45 + 2)
    if kind == "arch":                         # two legs of piled stone and a lintel: a doorway that walks
        for side, far in ((1, True), (-1, False)):
            x = sp(side * 13)
            for i in range(4):
                stone(p, f"leg{side}{i}", x + (i % 2) * 1.4 - (4 if (e and far) else 0) * 0, 57 - i * 7.4 - (3 if (e and far) else 0), 6.4 - i * 0.3, 4.4,
                      STONE if not (e and far) else STONE_W, moss=i == 2, lo=1 if (e and far) else 1.5, hi=5 if (e and far) else 6.4)
        stone(p, "lintel", c + (2 if e else 0), 25.6, 21 if not e else 13, 5.4, moss=True)
        p.part("chain", Pix.m_tube([(c + (5 if e else 0), 30), (c + (5 if e else 0), 36)], 1.2, smooth=False), IRONC, lo=3, hi=6, r=1)
        lantern(p, c + (5 if e else 0), 41.6)
        for i, (dx, dy, r) in enumerate(((-3, 17.6, 6.4), (2, 11, 4.6), (-1, 5.6, 3.2))):                                   # a small cairn for a head
            stone(p, f"head{i}", c + dx * (0.6 if e else 1) + (3 if e else 0), dy, r, 3.4, moss=i == 1)
        ex, ey = c + (5 if e else -3), 17
    else:
        squat = kind == "heap"
        w = 1.35 if squat else 1.0
        for side, far in ((1, True), (-1, False)):                                                                          # legs
            x = sp(side * 7.5 * w)
            for i in range(2 if squat else 3):
                stone(p, f"leg{side}{i}", x, 58 - i * 6.4 - (2 if (e and far) else 0), 5.6 * w - i * 0.3, 3.8,
                      STONE_W if (e and far) else STONE, lo=1 if (e and far) else 1.5, hi=5 if (e and far) else 6.4)
        top = 44 if squat else 40
        if not e or True:                                                                                                    # the far arm first
            x = sp(15 * w)
            for i in range(3):
                stone(p, f"armf{i}", x + (i * 1.6 if not e else i * 2.2 + 3), top - 12 + i * 6.6, 4.4 - i * 0.3, 3.6, STONE_W, lo=1, hi=5)
        stone(p, "hips", c + (2 if e else 0), top + 2, 12.4 * w * (0.8 if e else 1), 5.4, moss=True)
        stone(p, "chest", c + (2 if e else 0), top - 8.6, 14 * w * (0.78 if e else 1), 7.4)
        lx = c + (7.4 if e else 0)
        p.part("hollow", Pix.m_ell(lx, top - 8, 5.2, 6.2), BLACK, lo=0, hi=2, r=1)
        lantern(p, lx, top - 7.6)
        stone(p, "shoulders", c + (1.4 if e else 0), top - 18.6, 12 * w * (0.8 if e else 1), 4.6, moss=not squat)
        hy = top - 26
        stone(p, "head", c + (3 if e else 0), hy, 6.4, 4.4)
        if not squat:
            stone(p, "head2", c + (2 if e else -1), hy - 6.6, 4.4, 3.2, moss=True)
            stone(p, "head3", c + (3 if e else 0), hy - 11.6, 2.8, 2.4)
        x = sp(-15 * w)
        for i in range(3):                                                                                                   # the near arm, hanging
            stone(p, f"armn{i}", x - (i * 1.6 if not e else -i * 0.6 + 2), top - 12 + i * 6.8, 4.8 - i * 0.3, 3.8, moss=i == 0)
        if squat:                              # the foreman's things: his helmet on the top stone, his pick for a hand
            p.part("helmet", Pix.m_blob([(c - 6 + (3 if e else 0), hy - 2), (c - 4 + (3 if e else 0), hy - 7.4), (c + 1 + (3 if e else 0), hy - 9),
                                         (c + 6 + (3 if e else 0), hy - 6.6), (c + 7.4 + (3 if e else 0), hy - 1.6)]), BRASSL, lo=2, hi=6.6, r=2)
            hx_, hy_ = (x - 4, top + 4) if not e else (x + 1, top + 4)
            p.part("haft", Pix.m_tube([(hx_, hy_), (hx_ - 2, hy_ - 22)] if not e else [(hx_, hy_), (hx_ + 10, hy_ - 20)], 2.0, smooth=False), STONE_W, lo=2, hi=6, r=1)
            ax, ay = (hx_ - 2, hy_ - 22) if not e else (hx_ + 10, hy_ - 20)
            p.part("pick", Pix.m_tube([(ax - 7, ay + 3), (ax, ay - 1), (ax + 7, ay + 3)], (1.4, 3.2)), IRONC, lo=2, hi=7, r=1)
        ex, ey = c + (6 if e else -2), hy
    eyes = [(ex, ey)] if e else [(ex, ey), (ex + 4, ey)]
    for x, y in eyes:
        p.set([(round(x), round(y))], BLACK, 0)
        glow(p, [(x, y)], LIGHT, 5)
    return p


class Views:
    def __init__(self, fn):
        self.f = {v: fn(v) for v in "SE"}

    def render(self, view):
        return self.f[view].render("E")


monster("walking_cairn", title="The Walking Cairn (once a season, levels 24 to 30)",
        where="A pile of quarry stones that stands up, with a cracked foreman's lantern for a heart. Beside Tibia's Stone Golem: ours is loose stacked stones, not a carved body.",
        now=67, alikes=[(67, "Stone Golem")], ours=None,
        pick="A. A balanced stack with a light inside is what a cairn is, and the tall little pile on its head gives it a shape of its own; C is the strangest and the easiest to tell from a golem.")
idea("walking_cairn", "A", "The stack: flat stones balanced one on another, a small cairn for a head, the cracked lantern burning in a hollow of the chest, moss on the old stones")(
    lambda: Views(lambda v: cairn(v)))
idea("walking_cairn", "B", "The foreman's heap: wide and squat, his brass helmet sitting on the top stone, his pick grown into one arm")(
    lambda: Views(lambda v: cairn(v, "heap")))
idea("walking_cairn", "C", "The doorway: two legs of piled stone and a lintel across them, the lantern hanging on its chain in the opening, a small cairn on top")(
    lambda: Views(lambda v: cairn(v, "arch")))


# =====================================================================================================================
# 6. The Unrelieved Watchman (a ghost guard: upright, drawn for each view)
def watchman(view, kind="helm"):
    p = Pix()
    e = view == "E"
    c = 30 if not e else 28
    # the halberd first when it stands behind: a tall pole, an axe blade and a spike
    hx = c + (17 if not e else 16)
    low = kind == "skull" and e
    if not low:
        a, b = (hx, 60), (hx - (0 if not e else 1), 4)
    else:
        a, b = (c - 6, 44), (62, 30)                                           # lowered, pointing east
    p.part("pole", Pix.m_tube([a, b], 1.8, smooth=False), GHOST_D, lo=2, hi=5.4, r=1)
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dx, dy)
    ux, uy = dx / n, dy / n
    q = (b[0] - ux * 9, b[1] - uy * 9)
    side = (-uy, ux) if not low else (uy, -ux)
    p.part("blade", Pix.m_poly([(q[0] + ux * 4, q[1] + uy * 4), (q[0] + ux * 2 + side[0] * 7, q[1] + uy * 2 + side[1] * 7),
                                (q[0] - ux * 4 + side[0] * 6, q[1] - uy * 4 + side[1] * 6), (q[0] - ux * 3, q[1] - uy * 3)], 0.4), GHOST, lo=3, hi=7, r=1)
    p.part("spike", Pix.m_tube([q, b], (2.2, 0.8), smooth=False), GHOST, lo=4, hi=7, r=1, sep=None)
    # the body: a watch-coat that thins into mist and never reaches the ground
    w = 1.0 if not e else 0.74
    coat = [(c - 9 * w, 26), (c - 10.4 * w, 38), (c - 8 * w, 48), (c - 9.6 * w, 54), (c - 5 * w, 51), (c - 3 * w, 57.6), (c + 1 * w, 52),
            (c + 5 * w, 58.6), (c + 7 * w, 51), (c + 10 * w, 47), (c + 10.4 * w, 37), (c + 9 * w, 26), (c, 23)]
    p.part("coat", Pix.m_blob(coat), GHOST, lo=1, hi=5.6, r=4)
    p.shade(Pix.m_poly([(0, 44), (64, 44), (64, 64), (0, 64)]), -1.4, on=["coat"])                    # it darkens as it fades
    for i, (x, y) in enumerate(((c - 7 * w, 58), (c + 2 * w, 60), (c + 8 * w, 56), (c - 2 * w, 61.4))):   # loose wisps under it
        p.part(f"wisp{i}", Pix.m_ell(x, y, 1.2, 1.0), GHOST_D, lo=3, hi=5, r=1)
    if kind != "hood":                         # a tabard with the watch's bar across it
        tb = [(c - 4.6 * w + (3 if e else 0), 26), (c + 4.6 * w + (3 if e else 0), 26), (c + 5 * w + (3 if e else 0), 45), (c - 5 * w + (3 if e else 0), 45)]
        p.paint(Pix.m_poly(tb), GHOST_D, d=0.6, on=["coat"])
        p.stroke([(tb[0][0], 34), (tb[1][0], 34)], 0, on=["coat"], absolute=6.4)
    p.stroke([(c - 9 * w, 44), (c, 46), (c + 9 * w, 44)], -1.4, on=["coat"])                         # the belt
    # arms
    if e:
        p.part("arm_far", Pix.m_tube([(c + 5, 28), (c + 11, 33), (hx - 1, 36)] if not low else [(c + 5, 28), (c + 10, 34), (c + 12, 39)], (4.2, 3.2)), GHOST_D, lo=1.5, hi=5, r=1)
    else:
        p.part("arm_far", Pix.m_tube([(c + 9, 28), (c + 14, 33), (hx, 37)], (4.4, 3.4)), GHOST, lo=1.5, hi=5.6, r=1)
    # the head
    hy = 17
    hcx = c + (2.6 if e else 0)
    if kind == "hood":                         # a deep hood: nothing in it but two lights
        p.part("hood", Pix.m_blob([(hcx - 7, hy + 6), (hcx - 7.6, hy - 2), (hcx - 3, hy - 8), (hcx + 3, hy - 8.6), (hcx + 7.6, hy - 2), (hcx + 7, hy + 6), (hcx, hy + 9)]),
               GHOST, lo=1.5, hi=6.4, r=3)
        fx = hcx + (3 if e else 0)
        p.part("dark", Pix.m_ell(fx, hy + 1, 4.2 if not e else 3.0, 4.6), BLACK, lo=0, hi=2, r=1, sep=None)
        eyes = [(fx - 2, hy), (fx + 2, hy)] if not e else [(fx + 1, hy)]
        p.part("cape", Pix.m_blob([(c - 10 * w, 25), (c, 22), (c + 10 * w, 25), (c + 12 * w, 33), (c, 30), (c - 12 * w, 33)]), GHOST, lo=2, hi=6.4, r=2)
    else:
        skull = kind == "skull"
        p.part("face", Pix.m_ell(hcx, hy + 1.6, 4.8, 5.2), WHITE if skull else GHOST, lo=2.5, hi=7, r=2)
        fx = hcx + (2.4 if e else 0)
        if skull:
            sockets = [(fx - 2, hy + 1), (fx + 2, hy + 1)] if not e else [(fx + 1.4, hy + 1)]
            for x, y in sockets:
                p.set([(round(x), round(y)), (round(x), round(y) + 1), (round(x) + (0 if e else 0), round(y))], BLACK, 0)
            p.set([(round(fx + k), hy + 5) for k in ((-2, 0, 2) if not e else (0, 2))], BLACK, 0)   # teeth
            eyes = []
        else:
            eyes = [(fx - 2, hy + 3), (fx + 2, hy + 3)] if not e else [(fx - 1.4, hy + 3)]
        # the kettle helm: a dome and a wide brim
        p.part("helm", Pix.m_blob([(hcx - 5.4, hy - 2), (hcx - 4, hy - 7.6), (hcx, hy - 9.4), (hcx + 4, hy - 7.6), (hcx + 5.4, hy - 2)]), GHOST_D, lo=2, hi=6.6, r=2)
        p.part("brim", Pix.m_ell(hcx, hy - 1.6, 8.6, 1.9), GHOST_D, lo=2.5, hi=7, r=1, sep=None)
    for x, y in eyes:
        p.set([(round(x), round(y))], BLACK, 0)
        if kind == "hood":
            glow(p, [(x, y)], GLOWC, 7)            # lights in the dark of the hood; on a pale face the eyes are dark hollows
        else:
            p.set([(round(x), round(y) + 1)], BLACK, 0)
    # the near arm and the lantern that went out long ago
    lx, ly = (c - 14, 44) if not e else (c - 3, 46)
    if kind == "hood":
        lx, ly = (c - 15, 22) if not e else (c + 9, 22)                                               # held up, still looking
        arm = [(c - 9, 28), (c - 14, 26), (lx, ly - 4)] if not e else [(c + 2, 28), (c + 7, 24), (lx, ly - 5)]
    else:
        arm = [(c - 9, 28), (c - 13, 34), (lx, ly - 5)] if not e else [(c - 2, 28), (c - 4, 35), (lx, ly - 5)]
    p.part("arm_near", Pix.m_tube(arm, (4.4, 3.4)), GHOST, lo=2, hi=6.4, r=1)
    lamp(p, lx, ly, name="lantern", lit=False)
    p.part("bail", Pix.m_tube([(lx - 2, ly - 4.6), (lx, ly - 7), (lx + 2, ly - 4.6)], 1.0), IRONC, lo=3, hi=6, r=1, sep=None)
    if kind == "skull":                        # the horn he never blew, at his belt
        bx = c + (6 if not e else 1)
        p.part("horn", Pix.m_tube([(bx - 4, 47), (bx, 50.6), (bx + 5, 48)], (1.6, 3.6)), BEAK, lo=2, hi=7, r=1)
    return p


monster("watchman", title="The Unrelieved Watchman (once a season, levels 30 to 35)",
        where="A ghost guard still on his last watch on the Fallen Bastion's walls, his lantern long out. Beside Tibia's Ghost: ours is a man of the watch, with helm, halberd and a dead lantern, fading below the knee.",
        now=48, alikes=[(48, "Ghost"), (131, "Knight (outfit)")], ours=None,
        pick="A. The kettle helm and halberd say 'guard' at once and the dark lantern says the rest; B is the eeriest; C is the most frightening and suits a harder monster.")
idea("watchman", "A", "Still at his post: a pale watch-coat and tabard thinning to mist, a kettle helm, the halberd upright, the dead lantern hanging from his hand")(
    lambda: Views(lambda v: watchman(v)))
idea("watchman", "B", "Still looking: a deep hood with two lights in it, a short cape, the dark lantern held up as if it still gave light")(
    lambda: Views(lambda v: watchman(v, "hood")))
idea("watchman", "C", "The long watch: a skull under the helm, the halberd lowered at whoever comes, the horn he never blew at his belt")(
    lambda: Views(lambda v: watchman(v, "skull")))


SHEET_ORDER = ["thimble", "mattock", "heron_king", "glass_fox", "walking_cairn", "watchman"]

if __name__ == "__main__":
    for key in (sys.argv[1:] or SHEET_ORDER):
        P.sheet(key)
