#!/usr/bin/env python3
"""PL4, the thirteen Floor 1 cousins (creatures that wear another of our own monsters' looks): three rough sketch
directions each. Sketch stage only (CLAUDE.md "Sketch first"): south and east at 3x and at game size, on plain grey,
three ideas that differ in shape and not in colour. Jay picks through the lead; only his pick is finished.

  python art/sketches/pl4_cousins.py [name ...]     # sheets -> .local/review/pl4/cousins/ (local only)

Each cousin is sketched on the approved figure it wears today, used as the mannequin (recoloured, and made larger for
the two rats), with the new parts blocked in on top: in figure space for the two-legged ones (art/sketches/figkit.py)
and by hand in each view for the animals. Everything here is our own drawing; no Tibia pixel or colour is read.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import figkit as F  # noqa: E402
from figkit import R, Fig, anything, hue  # noqa: E402

OUT = F.ROOT / ".local" / "review" / "pl4" / "cousins"
BG = (150, 150, 150)

# ---- our colours
STEEL = R((26, 30, 40), (236, 242, 250), (140, 150, 168))
IRON = R((14, 14, 20), (150, 156, 170), (62, 66, 78))
RUST = R((40, 14, 6), (230, 150, 90), (150, 70, 30))
WOOD = R((36, 20, 10), (200, 150, 96), (116, 74, 40))
LEATHER = R((30, 18, 12), (176, 128, 86), (100, 66, 42))
LINEN = R((70, 62, 50), (250, 244, 226), (196, 184, 158))
SKIN = R((70, 36, 26), (250, 206, 170), (206, 140, 104))
GOLD = R((70, 40, 4), (255, 244, 170), (226, 170, 44))
BONE = R((90, 80, 60), (255, 252, 236), (226, 214, 184))
BLACK = R((6, 6, 10), (96, 96, 112), (30, 30, 40))
STONE = R((30, 32, 34), (214, 216, 206), (120, 124, 120))
DUSK = R((12, 12, 38), (186, 194, 240), (62, 72, 146))           # the dusk wolves' blue
PALE = R((96, 96, 120), (252, 252, 255), (206, 210, 236))
MIST = R((40, 30, 90), (226, 214, 255), (128, 112, 200))
VIOLET = R((24, 6, 46), (226, 176, 255), (118, 54, 186))
PLUM = R((18, 6, 22), (150, 72, 132), (74, 28, 70))
POD = R((12, 6, 28), (150, 112, 204), (58, 34, 108))
SILT = R((40, 34, 26), (204, 192, 164), (122, 108, 86))
REED = R((28, 46, 14), (190, 212, 112), (96, 130, 50))
REEDHEAD = R((50, 26, 10), (204, 144, 84), (122, 72, 36))
SMOKE = R((8, 8, 14), (120, 120, 152), (42, 42, 60))
LIGHT = R((90, 160, 220), (255, 255, 255), (212, 240, 255))
EARTH = R((30, 18, 8), (172, 122, 72), (96, 62, 34))
PINK = R((120, 50, 60), (255, 204, 204), (232, 132, 142))
UMBER = R((16, 10, 14), (152, 122, 122), (70, 50, 56))            # the Undermother's dark coat
PUP = R((44, 32, 38), (206, 176, 176), (124, 98, 104))
BELLY = R((120, 100, 90), (252, 238, 222), (216, 192, 172))
STRAW = R((96, 64, 10), (255, 242, 164), (224, 184, 72))
CHEESE = R((150, 90, 0), (255, 238, 124), (246, 192, 40))
PENRAT = R((50, 34, 20), (222, 192, 152), (152, 118, 82))
SOOT = R((10, 10, 12), (132, 132, 142), (56, 56, 64))
COIN = R((90, 56, 6), (255, 250, 196), (240, 190, 60))
SAUSAGE = R((70, 20, 14), (232, 132, 102), (162, 66, 50))
SORREL = R((50, 10, 4), (242, 122, 72), (162, 50, 24))
BANNER = R((16, 20, 56), (150, 170, 232), (48, 64, 140))
MANE = R((90, 10, 0), (255, 172, 62), (232, 72, 20))

CREATURES = {}     # key -> dict(title, where, wears, ideas={letter: (fn, text)}, pick)


class Cous(Fig):
    """A figkit figure whose mannequin can be made larger (about its lower right corner, where a creature stands) and
    moved, with hand-placed parts given in the mannequin's own pixel coordinates."""

    def __init__(self, man=None, zoom=1.0, shift=(0, 0), body="man", scale=1.0):
        super().__init__(man, body, scale)
        self.zoom, self.shift, self.piv = zoom, shift, {}
        if man:
            for v in "SE":
                bb = Image.open(F.ROOT / "art" / "output" / man / "frames" / f"{v}_0.png").convert("RGBA").getbbox()
                self.piv[v] = (bb[2], bb[3])

    def T(self, view, pt):
        px, py = self.piv.get(view, (0, 0))
        return (px + (pt[0] - px) * self.zoom + self.shift[0], py + (pt[1] - py) * self.zoom + self.shift[1])

    def _mannequin(self, view):
        m = super()._mannequin(view)
        if m is None or (self.zoom == 1.0 and self.shift == (0, 0)):
            return m
        w = round(64 * self.zoom)
        bigger = m.resize((w, w), Image.Resampling.NEAREST)
        ox, oy = self.T(view, (0, 0))
        out = Image.new("RGBA", (64, 64))
        out.paste(bigger, (round(ox), round(oy)), bigger)
        return out

    def ops(self, view, items, front=True):
        """Hand-placed parts for one view, in the mannequin's pixel coordinates:
        ("L", points, width, ramp[, opts])  a thick line        ("P", points, ramp[, opts])  a filled shape
        ("O", (cx, cy, rx, ry), ramp[, opts])  an ellipse        ("X", points, ramp, tone)   single pixels"""
        z = self.zoom

        def fn(sk):
            for it in items:
                kind, o = it[0], (it[-1] if isinstance(it[-1], dict) else {})
                if kind == "L":
                    w = it[2]
                    w = tuple(v * z for v in w) if isinstance(w, tuple) else w * z
                    sk.line([self.T(view, q) for q in it[1]], w, it[3], **o)
                elif kind == "P":
                    sk.poly([self.T(view, q) for q in it[1]], it[2], **o)
                elif kind == "O":
                    cx, cy = self.T(view, it[1][:2])
                    sk.ell(cx, cy, it[1][2] * z, it[1][3] * z, it[2], **o)
                elif kind == "X":
                    sk.px([tuple(round(v) for v in self.T(view, q)) for q in it[1]], it[2], tone=it[3])
        return self.screen(view, fn, front)


def creature(key, **k):
    CREATURES[key] = dict(k, ideas={})


def idea(key, letter, text):
    def deco(fn):
        CREATURES[key]["ideas"][letter] = (fn, text)
        return fn
    return deco


D = dict           # short for the option dictionaries below


# =====================================================================================================================
# 1. Pen Rat: the yard's rat (12 health, a new player's first fight)
creature("pen_rat", title="Pen Rat", where="the training yard's rat: a new player's first fight", wears="rat",
         pick="A: one glance says 'fat yard rat with a prize', and it stays a rat among rats.")


def pen_rat(**k):
    f = Cous("rat", zoom=1.3, shift=(-5, -2), **k)
    f.tint(anything, PENRAT, lo=1, hi=6)
    return f


@idea("pen_rat", "A", "The cheese thief: fat, straw in its coat, a chewed ear and a stolen cheese rind in its mouth")
def _():
    f = pen_rat()
    f.ops("E", [("O", (48, 50, 6.6, 4.4), PENRAT), ("O", (55, 45.4, 1.6, 1.6), PINK, D(lo=3, hi=6)),
                ("P", [(60, 47.6), (64.4, 47), (64.4, 51.4), (61, 51)], CHEESE, D(lo=4, hi=7)),
                ("X", [(45, 47), (50, 46), (52, 50), (47, 52), (43, 49)], STRAW, 7), ("X", [(55, 44)], BLACK, 1)])
    f.ops("S", [("O", (46.6, 47.6, 5.0, 4.4), PENRAT), ("O", (43.6, 54.6, 1.5, 1.5), PINK, D(lo=3, hi=6)),
                ("O", (49.6, 54.6, 1.5, 1.5), PINK, D(lo=3, hi=6)),
                ("P", [(44.6, 59), (49, 59), (49, 62.4), (44.6, 62.4)], CHEESE, D(lo=4, hi=7)),
                ("X", [(45, 47), (48, 49), (46, 52), (49, 53), (44, 50)], STRAW, 7), ("X", [(43, 54)], BLACK, 1)])
    return f


@idea("pen_rat", "B", "The larder raider: dragging a string of stolen sausages behind it")
def _():
    f = pen_rat()
    f.ops("E", [("O", (x, y, 2.6, 1.6), SAUSAGE) for x, y in ((38, 52), (33, 53.4), (28, 52.4), (23, 53.6), (18, 52.6))],
          front=False)
    f.ops("E", [("O", (60.6, 50.6, 2.4, 1.5), SAUSAGE)])
    f.ops("S", [("O", (x, y, 1.6, 2.6), SAUSAGE) for x, y in ((52, 44), (53.4, 39), (52.4, 34), (53.6, 29), (52.6, 24))],
          front=False)
    f.ops("S", [("O", (46.6, 60.6, 2.4, 1.5), SAUSAGE)])
    return f


@idea("pen_rat", "C", "The beggar: up on its hind legs with the cheese held in both paws")
def _():
    f = Cous()
    f.ops("E", [("L", [(43, 55), (36, 57), (32, 53)], (1.6, 1.0), PINK, D(lo=3, hi=6)),
                ("O", (47, 52, 6, 4.5), PENRAT), ("O", (48, 45, 5, 7.6), PENRAT), ("O", (47.6, 32.6, 2.2, 2.2), PINK, D(lo=3, hi=6)),
                ("O", (51, 36, 4.6, 3.6), PENRAT), ("P", [(54, 34.6), (59.4, 37), (54, 39.4)], PENRAT),
                ("L", [(50, 42), (55, 43)], 1.8, PENRAT), ("P", [(54.4, 40), (60, 39.4), (60, 45), (55, 45)], CHEESE, D(lo=4, hi=7)),
                ("X", [(53, 35)], BLACK, 0), ("X", [(59, 37)], PINK, 5), ("X", [(46, 46), (49, 50), (45, 51)], STRAW, 7)])
    f.ops("S", [("L", [(51, 55), (56, 57), (58.6, 52)], (1.6, 1.0), PINK, D(lo=3, hi=6)),
                ("O", (46, 53, 7, 4.2), PENRAT), ("O", (46, 46, 5.8, 7.6), PENRAT),
                ("O", (42, 32.6, 2.3, 2.3), PINK, D(lo=3, hi=6)), ("O", (50, 32.6, 2.3, 2.3), PINK, D(lo=3, hi=6)),
                ("O", (46, 36.4, 4.6, 4.2), PENRAT), ("L", [(41.6, 43), (43.6, 44.6)], 1.8, PENRAT),
                ("L", [(50.4, 43), (48.6, 44.6)], 1.8, PENRAT),
                ("P", [(43, 42), (49.2, 42), (49.2, 47), (43, 47)], CHEESE, D(lo=4, hi=7)),
                ("X", [(44, 36), (48, 36)], BLACK, 0), ("X", [(46, 39)], PINK, 5), ("X", [(43, 50), (49, 51)], STRAW, 7)])
    return f


# =====================================================================================================================
# 2. Vault Rat: the Underkeep's rat (600 health: a big rat, so drawn larger)
creature("vault_rat", title="Vault Rat", where="the Underkeep's big rat, among the vault's coin", wears="rat",
         pick="A: the coin in its teeth is the whole joke of a vault rat, and the tail ring shows in every view.")


def vault_rat():
    f = Cous("rat", zoom=1.6, shift=(-4, 0))
    f.tint(anything, SOOT, lo=1, hi=5)
    return f


@idea("vault_rat", "A", "The coin biter: lean and soot-grey, a gold coin in its teeth, a rusted ring round its tail")
def _():
    f = vault_rat()
    f.ops("E", [("O", (61.6, 49.6, 1.7, 1.7), COIN, D(lo=4, hi=7)), ("O", (40.4, 48.4, 0.9, 1.5), RUST, D(lo=3, hi=6))])
    f.ops("S", [("O", (46.6, 60.4, 1.7, 1.7), COIN, D(lo=4, hi=7)), ("O", (50, 42.6, 1.5, 0.9), RUST, D(lo=3, hi=6))])
    return f


@idea("vault_rat", "B", "The escaped pet: a broken shackle for a collar, dragging its chain and the padlock")
def _():
    f = vault_rat()
    f.ops("E", [("L", [(54.6, 44.6), (54.6, 53)], 1.5, IRON, D(lo=3, hi=6)),
                ("X", [(53, 54), (51, 55), (49, 55), (47, 56), (45, 56), (43, 55), (41, 56)], IRON, 5),
                ("O", (38.6, 55.6, 1.7, 1.7), RUST, D(lo=3, hi=6))])
    f.ops("S", [("L", [(43.2, 54), (50, 54)], 1.5, IRON, D(lo=3, hi=6)),
                ("X", [(51, 55), (52, 53), (53, 51), (53, 49), (54, 47), (54, 45)], IRON, 5),
                ("O", (54.6, 42.6, 1.7, 1.7), RUST, D(lo=3, hi=6))])
    return f


@idea("vault_rat", "C", "The hoarder: coins and a key stuck fast along its back like a ridge of spines")
def _():
    f = vault_rat()
    f.ops("E", [("O", (x, y, 1.4, 1.4), COIN, D(lo=4, hi=7)) for x, y in ((45, 44.4), (48, 43.4), (51, 43.4), (54, 44.4))]
          + [("L", [(49.4, 43), (48.4, 39.4)], 0.9, COIN, D(lo=4, hi=7)), ("O", (48.2, 38.4, 1.3, 1.3), COIN, D(lo=4, hi=7))])
    f.ops("S", [("O", (x, y, 1.4, 1.4), COIN, D(lo=4, hi=7)) for x, y in ((46.4, 45.4), (47.6, 48.4), (46.4, 51.4), (47.6, 54))]
          + [("L", [(47, 47), (51, 44)], 0.9, COIN, D(lo=4, hi=7)), ("O", (52, 43.2, 1.3, 1.3), COIN, D(lo=4, hi=7))])
    return f


# =====================================================================================================================
# 3. Frenzied Boar: the rare roaming boar (wears the Bristle Boar's look)
creature("frenzied_boar", title="Frenzied Boar", where="the rare roaming boar of the Boar Meadow (a money monster)",
         wears="boar",
         pick="B: the great tusks and the standing mane change its outline most, so hunters know it from across the meadow.")


@idea("frenzied_boar", "A", "The hunted: broken spears standing in its back, one tusk snapped, foam at the mouth")
def _():
    f = Cous("boar")
    f.ops("E", [("L", [(30, 37), (22, 14)], 1.3, WOOD), ("L", [(39, 36), (43, 15)], 1.3, WOOD), ("L", [(24, 39), (15, 26)], 1.3, WOOD),
                ("P", [(22, 14), (20, 9), (24.6, 11)], STEEL), ("P", [(43, 15), (42.4, 9), (46, 12)], STEEL),
                ("X", [(60, 50), (61, 51), (59, 52), (62, 49), (62, 52), (60, 53)], PALE, 7)])
    f.ops("S", [("L", [(42, 27), (30, 8)], 1.3, WOOD), ("L", [(45, 31), (54, 10)], 1.3, WOOD), ("L", [(38, 35), (26, 25)], 1.3, WOOD),
                ("P", [(30, 8), (27, 4), (32.6, 4.6)], STEEL), ("P", [(54, 10), (53, 4), (57.4, 6)], STEEL),
                ("X", [(38, 60), (40, 62), (42, 61), (37, 62), (41, 60), (43, 62)], PALE, 7)])
    return f


@idea("frenzied_boar", "B", "The old king: great tusks curling up past its eyes, the crest grown into a standing mane of fire-red bristle")
def _():
    f = Cous("boar")
    f.ops("E", [("P", [(x - 2.4, 36), (x + 3, 36), (x - 3.6, 21 + (i % 3) * 2)], MANE, D(lo=2, hi=6))
                for i, x in enumerate((19, 24, 29, 34, 39, 44, 49))], front=False)
    f.ops("E", [("L", [(56, 48.6), (62.6, 45), (62, 35)], (2.6, 1.0), BONE, D(lo=3, hi=7)),
                ("L", [(54, 51), (58.6, 53.4), (63, 50)], (2.2, 1.0), BONE, D(lo=3, hi=7))])
    f.ops("S", [("P", [(px - 3.4, py + 2), (px + 3, py + 2), (px + 2, py - 9)], MANE, D(lo=2, hi=6))
                for px, py in ((45, 15), (44, 21), (43, 27), (42, 33), (41, 39))])
    f.ops("S", [("L", [(36, 57), (30, 60), (27, 52)], (2.0, 0.8), BONE, D(lo=3, hi=7)),
                ("L", [(46, 59), (52, 61), (55, 53)], (2.0, 0.8), BONE, D(lo=3, hi=7))])
    return f


@idea("frenzied_boar", "C", "The runaway: an iron collar, the chain and the torn-up stake still dragging, old scars on its flank")
def _():
    f = Cous("boar")
    f.ops("E", [("L", [(47, 38), (49, 52)], 2.2, IRON, D(lo=3, hi=6)),
                ("X", [(47, 55), (45, 57), (42, 59), (39, 60), (36, 61), (33, 61), (30, 62), (27, 62), (24, 61)], IRON, 5),
                ("L", [(23, 61.4), (14, 57)], 2.2, WOOD),
                ("X", [(30, 42), (31, 43), (32, 44), (33, 45), (36, 40), (37, 41), (38, 42), (27, 46), (28, 47)], PINK, 5)])
    f.ops("S", [("L", [(35, 46), (47, 48.4)], 2.2, IRON, D(lo=3, hi=6)),
                ("X", [(33, 49), (31, 51), (28, 52), (25, 54), (22, 55), (19, 55), (16, 54)], IRON, 5),
                ("L", [(15, 54.4), (7, 50)], 2.2, WOOD),
                ("X", [(38, 24), (39, 25), (40, 26), (44, 30), (45, 31), (46, 32), (37, 34), (38, 35)], PINK, 5)])
    return f


# =====================================================================================================================
# 4. The Undermother: the Dusk moles' mother
creature("undermother", title="The Undermother", where="the Dusk moles' mother (a Dusk boss of the Burrow Hills)",
         wears="mole",
         pick="A: the long claws and the collar of loose earth make her a digger first, which is what her Undermine does.")


def undermother():
    f = Cous("mole")
    f.tint(lambda h, s, v: s < 0.3 and v < 0.8, UMBER, lo=1, hi=6)
    return f


@idea("undermother", "A", "The digger: a pale belly, claws twice as long, a ruff of loose earth round her neck")
def _():
    f = undermother()
    f.ops("E", [("O", (37, 49.6, 8, 2.4), BELLY, D(lo=3, hi=6)),
                ("L", [(46, 29), (50, 20)], (2.0, 0.9), BONE, D(lo=4, hi=7)), ("L", [(48, 30), (55, 22)], (2.0, 0.9), BONE, D(lo=4, hi=7)),
                ("L", [(49, 31), (58, 27)], (2.0, 0.9), BONE, D(lo=4, hi=7)),
                ("L", [(48, 56), (57, 55)], (2.0, 0.9), BONE, D(lo=4, hi=7)), ("L", [(48, 58), (58, 60)], (2.0, 0.9), BONE, D(lo=4, hi=7)),
                ("L", [(47, 60), (55, 63.4)], (2.0, 0.9), BONE, D(lo=4, hi=7))]
          + [("O", (x, y, r, r), EARTH) for x, y, r in ((41, 29.6, 2.4), (45.6, 33, 3.2), (48.6, 38.6, 2.0), (47.6, 44.6, 3.0), (43, 49, 2.2))]
          + [("X", [(40, 27), (49, 41), (50, 47), (42, 52)], EARTH, 4)])
    f.ops("S", [("L", [(22, 44), (14, 41.4)], (2.0, 0.9), BONE, D(lo=4, hi=7)), ("L", [(22, 46), (14, 47)], (2.0, 0.9), BONE, D(lo=4, hi=7)),
                ("L", [(24, 47.6), (17, 52)], (2.0, 0.9), BONE, D(lo=4, hi=7)),
                ("L", [(44, 54), (42, 62)], (2.0, 0.9), BONE, D(lo=4, hi=7)), ("L", [(46, 55), (47.6, 63)], (2.0, 0.9), BONE, D(lo=4, hi=7)),
                ("L", [(47.6, 53.6), (53, 60)], (2.0, 0.9), BONE, D(lo=4, hi=7))]
          + [("O", (x, y, r, r), EARTH) for x, y, r in ((26.6, 39, 2.6), (30, 36.4, 3), (34.6, 35.6, 2.6), (39, 37, 3), (42.6, 40.6, 2.6))]
          + [("X", [(24, 36), (37, 33), (45, 38)], EARTH, 4)])
    return f


@idea("undermother", "B", "The mother: three pups riding on her back, pink noses up")
def _():
    f = undermother()
    f.ops("E", [("O", (x, y, 4.2, 3.2), PUP, D(lo=3, hi=6)) for x, y in ((26, 29.6), (33.6, 27.6), (41, 29.6))]
          + [("X", [(30, 29), (38, 27), (45, 29)], PINK, 6), ("X", [(28, 28), (36, 26), (43, 28)], BLACK, 0)])
    f.ops("S", [("O", (x, y, 3.4, 4), PUP, D(lo=3, hi=6)) for x, y in ((35, 17.6), (41, 23.6), (32, 26))]
          + [("X", [(35, 22), (41, 28), (32, 30)], PINK, 6), ("X", [(34, 20), (40, 26), (31, 28)], BLACK, 0)])
    return f


@idea("undermother", "C", "The star-nose: half out of her mound of thrown-up earth, a pink star of feelers on her snout")
def _():
    f = undermother()
    f.ops("E", [("O", (22, 46, 15, 12), EARTH, D(lo=1, hi=5))], front=False)
    f.ops("E", [("P", [(8, 52), (20, 46), (32, 54), (36, 62.4), (6, 62.4)], EARTH, D(lo=1, hi=5)),
                ("L", [(12, 40), (6, 33), (8, 28)], (1.4, 0.8), WOOD), ("L", [(22, 36), (20, 28)], (1.4, 0.8), WOOD),
                ("L", [(60, 39), (63.4, 35)], 1.0, PINK, D(lo=4, hi=7)), ("L", [(60, 40), (63.6, 40)], 1.0, PINK, D(lo=4, hi=7)),
                ("L", [(60, 41), (63.4, 45)], 1.0, PINK, D(lo=4, hi=7)), ("L", [(59, 38), (60, 33.6)], 1.0, PINK, D(lo=4, hi=7)),
                ("L", [(59, 42), (60, 46.4)], 1.0, PINK, D(lo=4, hi=7))])
    f.ops("S", [("O", (40, 18, 17, 11), EARTH, D(lo=1, hi=5))], front=False)
    f.ops("S", [("P", [(25, 22), (38, 16), (53, 19), (55, 29), (30, 31)], EARTH, D(lo=1, hi=5)),
                ("L", [(28, 14), (24, 8)], (1.4, 0.8), WOOD), ("L", [(50, 10), (54, 4)], (1.4, 0.8), WOOD),
                ("L", [(35, 50), (30, 53.4)], 1.0, PINK, D(lo=4, hi=7)), ("L", [(35, 51), (32.6, 56)], 1.0, PINK, D(lo=4, hi=7)),
                ("L", [(36, 51), (36.4, 57)], 1.0, PINK, D(lo=4, hi=7)), ("L", [(37, 51), (40, 55.4)], 1.0, PINK, D(lo=4, hi=7)),
                ("L", [(35, 49), (29.6, 48.6)], 1.0, PINK, D(lo=4, hi=7))])
    return f


# =====================================================================================================================
# 5. Duskfang: the Dusk wolves' leader
creature("duskfang", title="Duskfang", where="the Dusk wolves' leader (a Dusk boss of the Wolf Copse)", wears="moonhowl",
         pick="A: the raised hackles give a new outline along the whole back, which reads at game size where a mark does not.")


def duskfang():
    f = Cous("moonhowl")
    f.tint(anything, DUSK, lo=1, hi=6)
    f.tint(hue(30, 62, 0.3), PALE, lo=5, hi=7)
    return f


@idea("duskfang", "A", "The bristling leader: hackles raised in a ridge from neck to tail, a pale moon mark on the shoulder")
def _():
    f = duskfang()
    f.ops("E", [("P", [(x - 1, 36), (x + 3.4, 36), (x - 3.6, t)], DUSK, D(lo=1, hi=4))
                for x, t in ((24, 29), (29, 28), (34, 27), (39, 26), (44, 24), (48.6, 25))], front=False)
    f.ops("E", [("X", [(45, 36), (44, 37), (44, 38), (44, 39), (45, 40), (46, 41), (47, 41)], PALE, 7), ("X", [(56, 40)], MIST, 7)])
    f.ops("S", [("P", [(px - 2.6, py + 2), (px + 2.4, py + 2), (px + 1.4, py - 7)], DUSK, D(lo=1, hi=4))
                for px, py in ((51, 21), (49, 26), (47.6, 31), (46, 36), (44.6, 40))])
    f.ops("S", [("X", [(47, 45)], MIST, 7)])
    return f


@idea("duskfang", "B", "The long-fang: two sabre fangs past the jaw, a heavy pale ruff round the neck, one ear torn")
def _():
    f = duskfang()
    f.ops("E", [("P", [(43, 30), (46, 33), (49, 29), (50, 34), (53, 32), (51, 38), (54, 42), (50, 43), (50, 48.6), (46, 45),
                       (43, 49.6), (43, 43), (40, 41), (43, 37)], PALE, D(lo=2, hi=6)),
                ("L", [(59, 42), (58, 48)], (1.6, 0.8), BONE, D(lo=5, hi=7)), ("L", [(61.4, 42), (61.4, 47)], (1.6, 0.8), BONE, D(lo=5, hi=7))])
    f.ops("S", [("P", [(35, 39), (39, 36), (42, 32), (45, 36), (49, 34), (50, 39), (54, 42), (50, 44), (44, 41), (37, 43)], PALE,
                 D(lo=2, hi=6)),
                ("L", [(40, 54), (40, 60)], (1.6, 0.8), BONE, D(lo=5, hi=7)), ("L", [(45, 55), (45, 61)], (1.6, 0.8), BONE, D(lo=5, hi=7))])
    return f


@idea("duskfang", "C", "The dusk-walker: its tail streams away in three tongues of evening mist, eyes lit violet")
def _():
    f = duskfang()
    f.ops("E", [("L", [(15, 34), (8, 29), (4, 20)], (4.0, 1.0), MIST, D(lo=3, hi=6)),
                ("L", [(15, 35), (7, 34.6), (1.6, 29)], (3.6, 1.0), MIST, D(lo=3, hi=6)),
                ("L", [(15, 36), (8, 40), (3, 45)], (3.6, 1.0), MIST, D(lo=3, hi=6))], front=False)
    f.ops("E", [("X", [(56, 40), (55, 40)], VIOLET, 7)])
    f.ops("S", [("L", [(55, 13), (58, 7), (62, 2)], (4.0, 1.0), MIST, D(lo=3, hi=6)),
                ("L", [(54, 12), (51, 6), (46, 2)], (3.6, 1.0), MIST, D(lo=3, hi=6)),
                ("L", [(56, 14), (61, 13), (63, 8.6)], (3.6, 1.0), MIST, D(lo=3, hi=6))], front=False)
    f.ops("S", [("X", [(47, 45), (41, 44)], VIOLET, 7)])
    return f


# =====================================================================================================================
# 6. Gloamthorn: the Dusk thornsnap
creature("gloamthorn", title="Gloamthorn", where="the Dusk thornsnap (a Dusk boss of Thornsnap Hollow)", wears="blackthorn",
         pick="A: the hanging pods are what Seed burst throws, so the player sees the attack before it comes.")


def gloamthorn():
    f = Cous("blackthorn")
    f.tint(hue(60, 160), VIOLET, lo=2, hi=7)
    f.tint(hue(300, 20), PLUM, lo=1, hi=6)
    return f


def pod(x, y, r=3.0):
    return [("O", (x, y, r, r * 1.3), POD, D(lo=2, hi=6)), ("X", [(round(x), round(y + r * 1.3 + 1)), (round(x), round(y + r * 1.3 + 3))], VIOLET, 7)]


@idea("gloamthorn", "A", "The heavy one: dark seed pods hanging all round it, split and dripping violet")
def _():
    f = gloamthorn()
    e = []
    for x, y in ((23, 37), (33, 29), (17, 50), (36, 56), (48, 56)):
        e += pod(x, y)
    f.ops("E", e)
    s = []
    for x, y in ((21, 30), (49, 25), (53, 41), (17, 44), (45, 57)):
        s += pod(x, y)
    f.ops("S", s)
    return f


@idea("gloamthorn", "B", "The lantern stalk: one tall stem holding a single great pod above the maw, splitting down the middle")
def _():
    f = gloamthorn()
    f.ops("E", [("L", [(30, 40), (26, 26), (30, 14)], (4.0, 2.4), PLUM, D(lo=1, hi=5))], front=False)
    f.ops("E", [("O", (31, 9.4, 6, 7), POD, D(lo=2, hi=6)), ("L", [(31, 4), (30, 9), (32, 15)], 1.2, VIOLET, D(tone=7)),
                ("X", [(31, 18), (31, 21), (30, 24)], VIOLET, 7)])
    f.ops("S", [("L", [(44, 28), (48, 18), (44, 12)], (4.0, 2.4), PLUM, D(lo=1, hi=5))], front=False)
    f.ops("S", [("O", (43, 8.6, 6, 7), POD, D(lo=2, hi=6)), ("L", [(43, 3), (42, 8), (44, 14)], 1.2, VIOLET, D(tone=7)),
                ("X", [(43, 17), (43, 20), (42, 23)], VIOLET, 7)])
    return f


@idea("gloamthorn", "C", "The creeper: long runners spread over the ground, a small pod at the end of each")
def _():
    f = gloamthorn()
    f.ops("E", [("L", [(20, 56), (10, 58), (4, 53)], (2.6, 1.2), PLUM, D(lo=1, hi=5)), ("L", [(24, 60), (14, 62), (6, 61.6)], (2.6, 1.2), PLUM, D(lo=1, hi=5)),
                ("L", [(50, 54), (57, 58), (61, 61.6)], (2.6, 1.2), PLUM, D(lo=1, hi=5)), ("L", [(22, 44), (12, 42), (6, 36)], (2.6, 1.2), PLUM, D(lo=1, hi=5)),
                ("L", [(34, 26), (30, 16), (22, 12)], (2.6, 1.2), PLUM, D(lo=1, hi=5))], front=False)
    f.ops("E", [("O", (x, y, 2.6, 2.6), POD, D(lo=3, hi=7)) for x, y in ((4, 52), (5, 61), (61, 61), (5, 35), (21, 11))])
    f.ops("S", [("L", [(24, 52), (14, 56), (6, 52)], (2.6, 1.2), PLUM, D(lo=1, hi=5)), ("L", [(22, 40), (12, 38), (5, 42)], (2.6, 1.2), PLUM, D(lo=1, hi=5)),
                ("L", [(48, 44), (56, 48), (61.6, 46)], (2.6, 1.2), PLUM, D(lo=1, hi=5)), ("L", [(44, 54), (52, 60), (60, 60)], (2.6, 1.2), PLUM, D(lo=1, hi=5)),
                ("L", [(40, 24), (44, 14), (52, 10)], (2.6, 1.2), PLUM, D(lo=1, hi=5))], front=False)
    f.ops("S", [("O", (x, y, 2.6, 2.6), POD, D(lo=3, hi=7)) for x, y in ((5, 51), (4, 43), (61, 45), (60, 60), (53, 9))])
    return f


# =====================================================================================================================
# 7. Old Siltjaw: the Dusk snapper
creature("old_siltjaw", title="Old Siltjaw", where="the Dusk snapper (a Dusk boss of the Reed Marsh)", wears="mossback",
         pick="A: the tall reeds trailing from the shell make it a piece of the marsh that stood up, and the hooked jaw names it.")


def siltjaw():
    f = Cous("mossback")
    f.tint(hue(46, 150), SILT, lo=2, hi=6)
    f.tint(hue(14, 45, 0.5), REEDHEAD, lo=2, hi=6)
    return f


@idea("old_siltjaw", "A", "The reed-back: caked in silt, tall river reeds trailing from its shell, a hooked beak")
def _():
    f = siltjaw()
    e, s = [], []
    for a, b, c in (((22, 29), (18, 17), (12, 9)), ((28, 27), (25, 15), (20, 6)), ((34, 27), (33, 13), (29, 5)), ((40, 29), (41, 17), (38, 9))):
        e += [("L", [a, b, c], 1.3, REED, D(lo=2, hi=6)), ("O", (c[0], c[1] - 1, 1.6, 3.2), REEDHEAD)]
    f.ops("E", e, front=False)
    f.ops("E", [("P", [(57, 36.6), (63.4, 38), (63.4, 43), (61, 47), (60, 42), (56.6, 41)], SILT, D(lo=4, hi=7))])
    for a, b, c in (((24, 19), (20, 10), (16, 5)), ((30, 15), (29, 8), (26, 4)), ((36, 16), (38, 8), (37, 4)), ((40, 22), (46, 14), (49, 8))):
        s += [("L", [a, b, c], 1.3, REED, D(lo=2, hi=6)), ("O", (c[0], c[1] - 1, 1.6, 3.2), REEDHEAD)]
    f.ops("S", s, front=False)
    f.ops("S", [("P", [(30.6, 56), (38.4, 56), (37, 61), (34.6, 63.6), (32.6, 61)], SILT, D(lo=4, hi=7))])
    return f


@idea("old_siltjaw", "B", "The wreck-back: a sunk rowing boat's ribs and snapped mast grown into its shell, a rag of sail")
def _():
    f = siltjaw()
    f.ops("E", [("P", [(16, 31), (40, 26), (47, 30), (41, 37), (20, 39)], WOOD, D(lo=1, hi=5)),
                ("L", [(22, 31), (22, 38)], 1.0, WOOD, D(tone=1)), ("L", [(29, 29.6), (29, 38)], 1.0, WOOD, D(tone=1)),
                ("L", [(36, 28), (36, 37.6)], 1.0, WOOD, D(tone=1)),
                ("L", [(31, 32), (27, 8)], 2.0, WOOD), ("P", [(27, 9), (15, 15), (19, 24), (28.6, 21)], LINEN, D(lo=2, hi=6))])
    f.ops("S", [("P", [(20, 23), (30, 14), (42, 20), (40, 33), (24, 35)], WOOD, D(lo=1, hi=5)),
                ("L", [(24, 22), (27, 33)], 1.0, WOOD, D(tone=1)), ("L", [(30, 17), (32, 33)], 1.0, WOOD, D(tone=1)),
                ("L", [(36, 18), (37, 32)], 1.0, WOOD, D(tone=1)),
                ("L", [(31, 26), (27, 3)], 2.0, WOOD), ("P", [(27, 4), (15, 10), (19, 19), (28.6, 16)], LINEN, D(lo=2, hi=6))])
    return f


@idea("old_siltjaw", "C", "The mudbank: river stones for a shell, a skirt of silt spreading round it, the jaw gaping wide")
def _():
    f = siltjaw()
    f.ops("E", [("O", (32, 56, 28, 6.4), SILT, D(lo=1, hi=4))], front=False)
    f.ops("E", [("O", (22, 31, 5, 4.4), STONE), ("O", (31, 26, 6, 5), STONE), ("O", (40, 31, 5, 4.4), STONE), ("O", (30, 36, 4, 3.4), STONE),
                ("P", [(53, 37), (63.4, 31), (63.4, 36.6), (56, 40.4)], SILT, D(lo=4, hi=7)),
                ("P", [(53, 43), (56, 41.6), (63.4, 44), (63.4, 48.6)], SILT, D(lo=3, hi=6)),
                ("X", [(58, 39), (60, 38), (62, 37), (58, 43), (60, 44), (62, 45)], BONE, 7)])
    f.ops("S", [("O", (33, 48, 26, 9), SILT, D(lo=1, hi=4))], front=False)
    f.ops("S", [("O", (24, 27, 5, 4.4), STONE), ("O", (32, 20, 6, 5), STONE), ("O", (40, 27, 5, 4.4), STONE), ("O", (32, 32, 4, 3.4), STONE),
                ("P", [(28, 55), (41, 55), (42.4, 63.4), (27, 63.4)], SILT, D(lo=4, hi=7)),
                ("P", [(30.6, 58), (39, 58), (39.6, 62), (30, 62)], BLACK, D(tone=1)),
                ("X", [(31, 58), (33, 58), (35, 58), (37, 58), (32, 62), (34, 62), (36, 62), (38, 62)], BONE, 7)])
    return f


# =====================================================================================================================
# 8. The Dimming Prism: the Dusk shardling
creature("dimming_prism", title="The Dimming Prism", where="the Dusk shardling (a Dusk boss of the Shard Fields)",
         wears="prism_shardling",
         pick="A: every shard gone dark but one tells the player which facet throws the light back (its Refract), and it keeps the shardling family.")


def facet(pts):
    return ("P", pts, LIGHT, D(lo=5, hi=7))


@idea("dimming_prism", "A", "Gone dark: every shard smoky and unlit, the heart dim, one bright facet that throws the light back")
def _():
    f = Cous("prism_shardling")
    f.tint(hue(0, 360, 0.3), SMOKE, lo=1, hi=5)
    f.tint(lambda h, s, v: s < 0.3 and v > 0.5, SMOKE, lo=2, hi=6)
    f.ops("E", [facet([(56, 31), (58.4, 37), (57.4, 48), (54, 50.4), (54, 38)]), ("X", [(44, 40), (45, 40), (44, 41)], LIGHT, 7)])
    f.ops("S", [facet([(55, 13), (58.4, 22), (56.4, 33), (53, 30), (53, 20)]), ("X", [(42, 40), (43, 40), (42, 41)], LIGHT, 7)])
    return f


@idea("dimming_prism", "B", "The dark spire: the shards fused into one tall leaning monolith, its small light adrift in front")
def _():
    f = Cous()
    for v, m in (("E", 1), ("S", -1)):
        cx = 42
        X = lambda x: cx + (x - cx) * m                        # noqa: E731
        f.ops(v, [("P", [(X(40), 3), (X(47), 10), (X(50), 40), (X(44), 59), (X(36), 44), (X(35), 14)], SMOKE, D(lo=1, hi=5)),
                  ("P", [(X(40), 3), (X(42), 30), (X(44), 59), (X(36), 44), (X(35), 14)], SMOKE, D(lo=2, hi=6)),
                  ("P", [(X(27), 46), (X(31), 50), (X(29), 57), (X(25), 52)], SMOKE, D(lo=1, hi=5)),
                  ("P", [(X(54), 48), (X(58), 52), (X(56), 58), (X(52), 54)], SMOKE, D(lo=1, hi=5)),
                  ("O", ((X(55), 33, 3.2, 3.6) if v == "E" else (43, 47, 3.4, 3.4)), LIGHT, D(lo=5, hi=7))])
    return f


@idea("dimming_prism", "C", "The broken ring: the shards locked in a dark ring round a pin of light, two pieces falling away")
def _():
    f = Cous()
    for v, rx in (("E", 6.0), ("S", 17.0)):
        items = []
        for k in range(8):
            a = math.radians(-90 + k * 45)
            if k in (3, 4):                                    # the gap: these two hang lower, dropping out
                c = (42 + rx * math.cos(a) * 1.15, 30 + 17 * math.sin(a) + 4 + (k - 3) * 3)
            else:
                c = (42 + rx * math.cos(a), 30 + 17 * math.sin(a))
            tx, ty = -math.sin(a) * rx / 17.0, math.cos(a)     # along the ring
            L, Wd = 6.4, 2.6
            nx, ny = math.cos(a) * (rx / 17.0), math.sin(a)
            items.append(("P", [(c[0] - tx * L, c[1] - ty * L), (c[0] + nx * Wd, c[1] + ny * Wd), (c[0] + tx * L, c[1] + ty * L),
                                (c[0] - nx * Wd, c[1] - ny * Wd)], SMOKE, D(lo=1, hi=6)))
        items.append(("O", (42, 30, 2.6, 2.6), LIGHT, D(lo=5, hi=7)))
        f.ops(v, items)
    return f


# =====================================================================================================================
# 9. The Grey Foreman: the quarry's Dusk boss
creature("grey_foreman", title="The Grey Foreman", where="the quarry's foreman turned to stone (a Dusk boss of the Old Quarry)",
         wears="granite_warden",
         pick="A: the maul and the hanging chain of rubble are his Rockfall in one picture, and the maul shows from both sides.")


def foreman():
    f = Cous("granite_warden", zoom=1.12, scale=1.12)
    f.tint(hue(28, 62, 0.3), IRON, lo=2, hi=6)
    f.cut("S", [(8, 30), (22, 30), (27, 40), (27, 46), (8, 42)])           # the warden's mace
    return f


@idea("grey_foreman", "A", "The maul: a stonecutter's great maul over the shoulder, a chain of rubble hanging from its head")
def _():
    f = foreman()
    f.rod((-9, 6, 14), (-7, -8, 40), 2.0, WOOD, front=True)
    f.ball((-7, -9, 41), 5.6, IRON, front=True, ry=4.4, lo=2, hi=6)
    f.curve([(-7, -10, 38), (-10, -14, 27), (-9, -13, 13)], 1.0, IRON, front=True, lo=3, hi=5)
    f.ball((-10, -14, 29), 2.6, STONE, front=True)
    f.ball((-9, -13, 21), 3.2, STONE, front=True)
    f.ball((-9, -13, 12), 2.6, STONE, front=True)
    return f


@idea("grey_foreman", "B", "The load-bearer: a cut quarry block roped to his back, a pick in his hand")
def _():
    f = foreman()
    f.plate([(-12, -6, 41), (12, -6, 41), (12, -6, 14), (-12, -6, 14)], STONE, front=False)
    f.rod((0, -12, 37), (0, -12, 18), 11.0, STONE, front=False)
    f.rod((-8, 5, 27), (8, 5, 17), 1.4, LINEN, front=True, lo=3, hi=6)
    f.rod((8, 5, 27), (-8, 5, 17), 1.4, LINEN, front=True, lo=3, hi=6)
    f.rod((-10, 7, 2), (-10, 10, 27), 1.6, WOOD, front=True)
    f.curve([(-10, 3, 25), (-10, 10, 28.6), (-10, 17, 24)], (2.2, 1.0), IRON, front=True, lo=3, hi=6)
    return f


@idea("grey_foreman", "C", "The rockslide: rubble grown over his shoulders like a ridge, one arm a boulder, an iron lamp helmet")
def _():
    f = foreman()
    f.ball((-10, -1, 30), 5.4, STONE, front=True)
    f.ball((10, -1, 30), 6.0, STONE, front=True)
    f.ball((0, -4, 37), 4.6, STONE, front=False)
    f.ball((-13, 7, 13), 7.0, STONE, front=True)
    f.ball((0, 0, 33.4), 5.0, IRON, front=True, lo=2, hi=6)
    f.dots([(0, 5.4, 34), (1, 5.4, 34), (0, 5.4, 35)], GOLD, tone=7, front=2)
    return f


# =====================================================================================================================
# 10. Lanternless Kett: the Bandit Road's Dusk boss
creature("lanternless_kett", title="Lanternless Kett", where="the bandit who hunts at dusk (a Dusk boss of the Bandit Road)",
         wears="captain",
         pick="A: hood and two hooked knives turn the captain into an ambusher; the dead lantern on the belt is the name.")


def kett(hat=False):
    f = Cous("captain")
    f.tint(hue(335, 22), BLACK, lo=1, hi=5)
    f.tint(hue(28, 62, 0.3), IRON, lo=2, hi=6)
    f.cut("S", [(10, 47), (29, 47), (29, 54.6), (10, 54.6)])                # the captain's sword
    if not hat:
        f.cut("S", [(25, 21), (37, 21), (37, 29), (25, 29)])
        f.cut("E", [(18, 24), (27, 24), (27, 33), (18, 33)])
    return f


def hood(f, tail=False):
    f.ball((0, 0, 33), 6.6, BLACK, front=True, lo=1, hi=4)
    f.ball((0.4, 5.6, 30.6), 3.0, SKIN, front=True, lo=1, hi=4)
    f.dots([(-1.4, 7, 31), (1.6, 7, 31)], BLACK, tone=0, front=2)
    if tail:
        f.curve([(0, -3, 37), (0, -10, 35), (0, -16, 26)], (3.4, 1.0), BLACK, front=True, lo=1, hi=4)
    else:
        f.rod((0, -2, 37), (0, -6, 35), 3.0, BLACK, front=True, lo=1, hi=4)


@idea("lanternless_kett", "A", "The ambusher: a black hood, a hooked knife low in each hand, the broken unlit lantern on his belt")
def _():
    f = kett()
    hood(f)
    f.curve([(-10, 5, 13), (-15, 10, 9), (-13, 14, 13)], (2.0, 1.0), STEEL, front=True, lo=3, hi=7)
    f.curve([(10, 5, 13), (15, 10, 9), (13, 14, 13)], (2.0, 1.0), STEEL, front=True, lo=3, hi=7)
    f.ball((5, 4.6, 14.6), 2.8, IRON, front=True, lo=2, hi=5)
    f.dots([(5, 6, 14), (5, 6, 15), (6, 6, 15)], BLACK, tone=0, front=2)
    return f


@idea("lanternless_kett", "B", "The night-wing: a ragged cloak spread wide, a long-tailed cowl, a sickle swung on a chain")
def _():
    f = kett()
    f.plate([(-16, -4, 27), (16, -4, 27), (21, -10, 6), (12, -8, 11), (6, -11, 3), (0, -8, 10), (-7, -11, 2), (-13, -8, 10),
             (-21, -10, 5)], BLACK, front=False, lo=1, hi=4)
    f.rod((0, -5, 26), (0, -11, 5), 3.4, BLACK, front=False, lo=1, hi=4)
    hood(f, tail=True)
    f.curve([(-9, 5, 14), (-12, 10, 8), (-14, 15, 5)], 1.0, IRON, front=True, lo=3, hi=5)
    f.curve([(-14, 15, 5), (-19, 18, 9), (-15, 22, 14)], (2.2, 1.0), STEEL, front=True, lo=3, hi=7)
    return f


@idea("lanternless_kett", "C", "The lamp-hook: his hat kept, a mask, the snuffed lantern carried on a lamplighter's long hooked pole")
def _():
    f = kett(hat=True)
    f.rod((7, 9, 9), (5, -10, 45), 1.5, WOOD, front=True)
    f.curve([(5, -10, 45), (5, -14, 47), (5, -16, 43)], 1.2, IRON, front=True, lo=3, hi=6)
    f.ball((5, -16, 39), 3.2, IRON, front=True, lo=2, hi=5)
    f.dots([(5, -15, 39), (5, -15, 40)], BLACK, tone=0, front=2)
    f.plate([(-9, -4, 27), (9, -4, 27), (10, -8, 15), (-10, -8, 15)], BLACK, front=False, lo=1, hi=4)
    f.rod((0, -5, 26), (0, -8, 15), 3.0, BLACK, front=False, lo=1, hi=4)
    f.plate([(-3, 6.6, 31.6), (3, 6.6, 31.6), (3, 6.6, 29), (-3, 6.6, 29)], BLACK, front=True, lo=1, hi=3)
    return f


# =====================================================================================================================
# 11. Vigil-Captain Ossery: the garrison's dead captain
creature("vigil_captain_ossery", title="Vigil-Captain Ossery", where="the garrison's dead captain, still on watch (a Dusk boss of the Fallen Bastion)",
         wears="stairwarden",
         pick="A: the tall banner changes his outline from any side and is what his Rally calls to; the lamp is the vigil.")


@idea("vigil_captain_ossery", "A", "The standard: a tall tattered banner on his back, the cracked vigil lamp held out, burning cold")
def _():
    f = Cous("stairwarden")
    f.rod((3, -6, 10), (3, -6, 57), 1.4, WOOD, front=False)
    f.plate([(3, -6, 56), (-10, -22, 55), (-9, -20, 47), (-13, -25, 41), (-8, -18, 37), (-11, -22, 30), (3, -6, 33)], BANNER,
            front=False)
    f.ball((-8, 8, 16), 2.8, IRON, front=True, lo=2, hi=5)
    f.flame((-8, 8, 17.6), 0.5, front=True, cold=True)
    return f


@idea("vigil_captain_ossery", "B", "The lamp-bearer: the vigil lamp on a tall iron staff, a captain's plume, a half cape")
def _():
    f = Cous("stairwarden")
    f.plate([(-9, -4, 27), (5, -4, 27), (7, -9, 12), (-12, -9, 14)], BANNER, front=False)
    f.rod((0, -5, 26), (0, -9, 13), 3.0, BANNER, front=False)
    f.rod((-9, 7, 0), (-9, 7, 46), 1.4, IRON, front=True, lo=3, hi=6)
    f.ball((-9, 7, 49.6), 3.4, IRON, front=True, lo=2, hi=5)
    f.flame((-9, 7, 51), 0.6, front=True, cold=True)
    f.curve([(0, 0, 37), (0, -4, 45), (0, -10, 41)], (3.4, 1.4), BANNER, front=True, lo=3, hi=7)
    return f


@idea("vigil_captain_ossery", "C", "The shrouded: the banner worn as a heavy mantle, the lamp burning inside his open breastplate, a snapped sword")
def _():
    f = Cous("stairwarden")
    f.plate([(-15, -3, 30), (15, -3, 30), (17, -8, 8), (8, -7, 13), (0, -9, 6), (-8, -7, 13), (-17, -8, 8)], BANNER,
            front=False, lo=1, hi=4)
    f.rod((0, -5, 28), (0, -10, 8), 4.0, BANNER, front=False, lo=1, hi=4)
    f.plate([(-12, 2, 29.6), (-4, 4, 28), (-6, 5, 21), (-14, 3, 19)], BANNER, front=True, lo=2, hi=5)
    f.plate([(12, 2, 29.6), (4, 4, 28), (6, 5, 21), (14, 3, 19)], BANNER, front=True, lo=2, hi=5)
    f.ball((0, 5.4, 21), 3.0, LIGHT, front=True, lo=5, hi=7)
    f.flame((0, 6, 22), 0.45, front=True, cold=True)
    f.rod((-10, 6, 14), (-13, 15, 21), 1.8, STEEL, front=True, lo=3, hi=7)
    return f


# =====================================================================================================================
# 12. The Page-Thief: the Ember Gauntlets' quarry
creature("page_thief", title="The Page-Thief", where="the thief the Ember Gauntlets quest hunts down", wears="hexer",
         pick="A: stolen pages at the belt and embers at the fingertips, with no staff: a thief playing at magic, not a hexer.")


def thief():
    f = Cous("hexer")
    f.tint(hue(262, 334), BLACK, lo=1, hi=5)
    f.cut("S", [(10, 36), (18, 36), (34, 46), (34, 52.6), (10, 42)])        # the hexer's staff
    f.cut("S", [(43, 45), (49.6, 45), (49.6, 51), (43, 51)])                # and its green light
    f.cut("E", [(42, 27), (50.6, 27), (50.6, 34.6), (42, 34.6)])
    return f


@idea("page_thief", "A", "The fumbler: torn spell pages stuffed in his belt, a small ember alight at the fingertips of each hand")
def _():
    f = thief()
    f.plate([(-6, 5, 19.6), (-2, 5.6, 19), (-2.6, 6, 13), (-6.6, 5.6, 14)], LINEN, front=True, lo=4, hi=7)
    f.plate([(2, 5.6, 19), (6, 5, 19.6), (7, 5.6, 13), (3, 6, 14.6)], LINEN, front=True, lo=4, hi=7)
    f.plate([(-7, 0, 19), (-7, 5, 19.6), (-7, 6, 13), (-7, -1, 14)], LINEN, front=True, lo=4, hi=7)
    f.flame((-9.6, 7, 15), 0.45, front=True)
    f.flame((9.6, 7, 15), 0.45, front=True)
    return f


@idea("page_thief", "B", "The runner: the stolen grimoire strapped to his back, loose pages flying out behind him, one hand burning")
def _():
    f = thief()
    f.plate([(-6, -5, 30), (6, -5, 30), (6, -5, 17), (-6, -5, 17)], LEATHER, front=False)
    f.rod((0, -8, 28.6), (0, -8, 18.6), 5.6, LEATHER, front=False)
    f.rod((0, -11, 28.6), (0, -11, 18.6), 1.4, LINEN, front=False, lo=5, hi=7)
    for s, w, h in ((-11, -13, 36), (4, -17, 30), (-4, -21, 43), (10, -11, 45), (-14, -18, 26)):
        f.plate([(s, w, h), (s + 3.4, w - 1, h + 0.6), (s + 3, w - 2, h - 3), (s - 0.6, w - 1, h - 2.6)], LINEN, front=True, lo=5, hi=7)
    f.flame((-9.6, 7, 15), 0.75, front=True)
    return f


@idea("page_thief", "C", "The scroll-runner: a bundle of scroll cases over the shoulder, one long page unrolled like a whip, its end alight")
def _():
    f = thief()
    f.rod((4, -5, 22), (9, -7, 41), 2.8, LEATHER, front=False)
    f.rod((1, -6, 22), (3, -8, 42.6), 2.8, LEATHER, front=False)
    f.rod((-2, -5, 23), (-4, -7, 40), 2.8, LEATHER, front=False)
    f.dots([(9, -7, 42), (3, -8, 44), (-4, -7, 41)], LINEN, tone=7, front=2)
    f.curve([(-9, 6, 15), (-13, 12, 22), (-10, 18, 14), (-14, 24, 20)], 2.2, LINEN, front=True, lo=4, hi=7)
    f.flame((-14, 25, 21), 0.42, front=True)
    return f


# =====================================================================================================================
# 13. Deadeye Sorrel: the addon hunt's marksman
creature("deadeye_sorrel", title="Deadeye Sorrel", where="the marksman of the addon hunt", wears="crossbowman",
         pick="A: the sorrel-red cloak names him and the long crossbow reaches well past the figure, so he reads as the one who out-ranges you.")


def sorrel(hooded=True):
    f = Cous("crossbowman")
    f.tint(hue(56, 150), SORREL, lo=1, hi=6)
    return f


def eyepatch(f):
    f.dots([(-2.4, 6.8, 31), (-1.4, 6.8, 31), (-2.4, 6.8, 30), (-1.4, 6.8, 30)], BLACK, tone=0, front=2)
    f.dots([(-4, 5.8, 32), (0, 6.8, 32), (2, 6.4, 32.6)], BLACK, tone=1, front=2)


@idea("deadeye_sorrel", "A", "The long shot: a sorrel-red cloak, one eye patched, a long crossbow with a brass sight held level")
def _():
    f = sorrel()
    f.plate([(-10, -4, 27), (10, -4, 27), (12, -9, 8), (-12, -9, 8)], SORREL, front=False, lo=1, hi=5)
    f.rod((0, -5, 26), (0, -9, 8), 3.0, SORREL, front=False, lo=1, hi=5)
    f.rod((-6, 3, 17), (-6, 22, 19), 2.0, WOOD, front=True)
    f.curve([(-14, 18, 18.6), (-6, 21, 19), (2, 18, 18.6)], 1.4, STEEL, front=True, lo=3, hi=7)
    f.curve([(-6, 18, 23), (-6, 21, 19), (-6, 18, 15)], 1.2, STEEL, front=True, lo=3, hi=7)
    f.dots([(-6, 12, 21), (-6, 13, 21)], GOLD, tone=7, front=2)
    eyepatch(f)
    return f


@idea("deadeye_sorrel", "B", "The trophy hunter: a wide feathered hat, a heavy arbalest carried upright on the shoulder, a belt of bolts")
def _():
    f = sorrel()
    f.ball((0, 0, 35.6), 8.6, LEATHER, front=True, ry=3.0, lo=2, hi=5)
    f.ball((0, 0, 38), 4.4, LEATHER, front=True, ry=3.0, lo=2, hi=6)
    f.curve([(3, -2, 39), (5, -8, 46), (4, -13, 43)], (2.4, 1.0), SORREL, front=True, lo=3, hi=7)
    f.rod((6, 2, 20), (8, -6, 49), 2.2, WOOD, front=True)
    f.curve([(0, -5, 45), (8, -6, 49), (16, -4, 44)], 1.4, STEEL, front=True, lo=3, hi=7)
    f.curve([(8, -12, 45), (8, -6, 49), (8, 0, 46)], 1.2, STEEL, front=True, lo=3, hi=7)
    f.rod((-7, 5, 27), (7, 5, 17), 1.6, LEATHER, front=True, lo=2, hi=5)
    f.dots([(-4, 5.6, 25), (-1, 5.6, 23), (2, 5.6, 21), (5, 5.6, 19)], STEEL, tone=7, front=2)
    eyepatch(f)
    return f


@idea("deadeye_sorrel", "C", "The siege shot: a tall wooden shield planted in front of him, the crossbow resting across its top")
def _():
    f = sorrel()
    f.plate([(-10, 12, 25), (8, 12, 25), (9, 12, 0), (-11, 12, 0)], WOOD, front=True, lo=1, hi=5)
    f.rod((0, 13.6, 24), (0, 13.6, 1), 2.8, WOOD, front=True, lo=1, hi=5)
    f.rod((-1, 12.4, 23), (-1, 12.4, 2), 3.0, SORREL, front=True, lo=2, hi=6)
    f.rod((-2, 3, 25.6), (-2, 20, 26.6), 2.0, WOOD, front=True)
    f.curve([(-10, 17, 26), (-2, 19.6, 26.6), (6, 17, 26)], 1.4, STEEL, front=True, lo=3, hi=7)
    f.curve([(-2, 17, 30), (-2, 19.6, 26.6), (-2, 17, 23)], 1.2, STEEL, front=True, lo=3, hi=7)
    eyepatch(f)
    return f


# =====================================================================================================================
SHEETS = [("cousins_1_small_and_wild", ["pen_rat", "vault_rat", "frenzied_boar", "undermother", "duskfang"]),
          ("cousins_2_dusk_bosses", ["gloamthorn", "old_siltjaw", "dimming_prism", "grey_foreman"]),
          ("cousins_3_people", ["lanternless_kett", "vigil_captain_ossery", "page_thief", "deadeye_sorrel"])]


def font(size):
    for name in ("arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def wrap(d, text, fnt, width):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=fnt) <= width:
            cur = t
        else:
            lines.append(cur)
            cur = w
    return lines + [cur]


ROW, REF, CW, Z = 330, 300, 2 * 64 * 3 + 30, 3


def row(im, d, key, y0):
    """One creature across the sheet: the look it wears today, then A, B and C (south and east, 3x and game size)."""
    m = CREATURES[key]
    f_t, f_b, f_s = font(20), font(14), font(12)
    d.text((16, y0 + 6), m["title"], fill=(0, 0, 0), font=f_t)
    for i, ln in enumerate(wrap(d, m["where"], f_s, REF - 30)):
        d.text((16, y0 + 32 + i * 15), ln, fill=(40, 40, 40), font=f_s)
    fr = F.ROOT / "art" / "output" / m["wears"] / "frames"
    for k, v in enumerate("SE"):
        im.alpha_composite(F.big(Image.open(fr / f"{v}_0.png").convert("RGBA"), 2), (16 + k * 132, y0 + 70))
    d.text((16, y0 + 202), f"wears today: our {m['wears'].replace('_', ' ')} (south, east)", fill=(40, 40, 40), font=f_s)
    for i, ln in enumerate(wrap(d, "Recommended: " + m["pick"], f_s, REF - 30)):
        d.text((16, y0 + 224 + i * 15), ln, fill=(0, 0, 0), font=f_s)
    for c, (letter, (fn, text)) in enumerate(sorted(m["ideas"].items())):
        fig = fn()
        x0 = REF + c * CW
        d.text((x0, y0 + 6), letter, fill=(0, 0, 0), font=f_t)
        for k, v in enumerate("SE"):
            frame = fig.render(v)
            im.alpha_composite(F.big(frame, Z), (x0 + k * 64 * Z, y0 + 26))
            im.alpha_composite(frame, (x0 + 80 + k * 70, y0 + 222))
            frame.save(OUT / "frames" / f"{key}_{letter}_{v}.png")
        d.text((x0 + 22, y0 + 28), "south", fill=(70, 70, 70), font=f_s)
        d.text((x0 + 22 + 64 * Z, y0 + 28), "east", fill=(70, 70, 70), font=f_s)
        d.text((x0, y0 + 246), "game size:", fill=(60, 60, 60), font=f_s)
        for i, ln in enumerate(wrap(d, text, f_b, CW - 26)):
            d.text((x0, y0 + 288 + i * 17), ln, fill=(0, 0, 0), font=f_b)
    d.line([(10, y0 + ROW - 2), (REF + 3 * CW, y0 + ROW - 2)], fill=(110, 110, 110))


def sheet(name, keys):
    W, H = REF + 3 * CW + 10, 44 + ROW * len(keys)
    im = Image.new("RGBA", (W, H), BG + (255,))
    d = ImageDraw.Draw(im)
    d.text((16, 10), "PL4, Floor 1's cousins: three rough sketch directions each (shape and idea only; nothing here is finished art)",
           fill=(0, 0, 0), font=font(18))
    for i, key in enumerate(keys):
        row(im, d, key, 40 + i * ROW)
    im.convert("RGB").save(OUT / f"{name}.png")
    print(f"wrote {OUT / (name + '.png')}")


if __name__ == "__main__":
    (OUT / "frames").mkdir(parents=True, exist_ok=True)
    want = sys.argv[1:]
    for name, keys in SHEETS:
        keys = [k for k in keys if not want or k in want]
        if keys:
            sheet(name if not want else name + "_part", keys)
