#!/usr/bin/env python3
"""PL6 (the custom item icons still owed), first batch: the keepsakes of the rare roamers and the dug treasure
(ART_REQUESTS.md Batch 15). Three rough sketch directions for each piece that is ours to draw.

  python art/sketches/pl6_sketches.py            # every sheet -> .local/review/items_pl6/
  python art/sketches/pl6_sketches.py trophies   # one group

Sketch stage only (CLAUDE.md "Sketch first", STYLE_BOOK A1): shape, colours and idea at game size, on plain grey,
A / B / C. The lead looks first; Jay picks one direction per piece through the lead; only the pick is finished.

Which of Batch 15 are drawn and which keep a Tibia item (ITEM_RULES I0, Q85: ordinary things keep Tibia's):
  drawn (ours, keepsakes players show off): Goldback's Crown, Frenzied Tusk, Pale Antlers, Paymaster's Strongbox,
    Bandit Banner, Ruin Idol, Old Climber's Compass, Wardwright Tablet;
  kept as the Tibia item (ordinary things, no icon of ours): the tattered map (5706), the vault key (9172), the stone
    rubbing (paper), the Smuggler's Lantern (10289) and the Captain's Sea Chest (8773).
Two sheets per group, both under .local/review/items_pl6/ (local only):
  <group>_sketches.png        ours only, for Jay
  <group>_lead_compare.png    the same with the Tibia item each one borrows today and its neighbours (comparison only)
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sketchkit import ROOT, R, Sketch, bez, big, circle  # noqa: E402

OUT = ROOT / ".local" / "review" / "items_pl6"
BG = (150, 150, 150)

# ---- our own colours (none read from a Tibia item) ----
GOLD = R((80, 44, 6), (255, 246, 170), (220, 160, 36))
NUGGET = R((70, 40, 4), (255, 236, 150), (200, 140, 30))
RUBY = R((60, 0, 12), (255, 170, 180), (200, 20, 44))
BOTTLE = R((6, 24, 14), (120, 180, 110), (30, 80, 46))          # the toad's bottle green
LILY = R((10, 40, 16), (170, 220, 120), (60, 130, 60))
IVORY = R((110, 92, 64), (255, 252, 236), (230, 216, 180))
SCORCH = R((20, 4, 4), (200, 70, 40), (100, 20, 14))
CREST = R((60, 6, 6), (255, 120, 90), (190, 34, 26))            # the Frenzied Boar's red crest
OAK = R((30, 16, 8), (190, 130, 80), (100, 60, 30))
DARKWOOD = R((16, 10, 8), (120, 84, 60), (60, 38, 26))
ASHWHITE = R((110, 110, 116), (255, 255, 255), (220, 222, 226))
FROST = R((20, 60, 110), (220, 246, 255), (110, 180, 230))
CHARCOAL = R((10, 10, 12), (110, 110, 116), (46, 46, 52))
IRON = R((20, 22, 28), (176, 184, 196), (80, 86, 100))
BRASS = R((70, 40, 10), (255, 230, 150), (200, 150, 60))
FELT = R((8, 8, 10), (90, 90, 100), (34, 34, 40))
COAT = R((10, 36, 20), (140, 200, 140), (40, 110, 60))          # the Paymaster's green coat
MUD = R((40, 26, 14), (200, 170, 120), (120, 90, 56))
MASK = R((60, 4, 8), (255, 130, 110), (180, 24, 28))
POLE = R((34, 20, 10), (190, 140, 90), (110, 70, 40))
STONE = R((44, 44, 46), (220, 220, 212), (130, 128, 122))
LICHEN = R((40, 60, 10), (220, 236, 120), (130, 160, 40))
GLASS = R((40, 70, 90), (240, 252, 255), (150, 200, 220))
NEEDLE = R((60, 0, 0), (255, 160, 140), (210, 40, 30))
CLAY = R((70, 34, 16), (250, 200, 150), (180, 110, 70))
INK = R((30, 14, 8), (120, 70, 40), (70, 36, 20))
ROPE = R((60, 44, 20), (240, 220, 160), (170, 140, 80))
BLUE = R((10, 20, 60), (150, 180, 255), (50, 80, 170))

PIECES = {}          # name -> {letter: (fn, text)}


def piece(name, letter, text):
    def deco(fn):
        PIECES.setdefault(name, {})[letter] = (fn, text)
        return fn
    return deco


# =====================================================================================================================
# GOLDBACK'S CROWN  (Goldback Toad keepsake, levels 5-12; borrows 5799 today)
# =====================================================================================================================
@piece("goldback's crown", "A", "toad-toe crown: a gold band whose points end in round toe-pads, ruby in front, on a lily-pad cushion")
def _(s):
    s.ell(16, 23, 11, 4.5, LILY)                                           # lily pad
    s.poly([(16, 23), (27, 21), (27, 24)], LILY, tone=1)                   # its notch
    s.poly([(8, 21), (24, 21), (24, 15), (8, 15)], GOLD)                   # band
    for x in (8.5, 13.5, 18.5, 23.5):                                      # four toe points with round pads
        s.poly([(x - 1.6, 15.5), (x + 1.6, 15.5), (x + 0.8, 10), (x - 0.8, 10)], GOLD)
        s.ell(x, 9.5, 2, 1.8, NUGGET)
    s.ell(16, 18, 2.4, 2.2, RUBY)
    s.px([(15, 17)], RUBY, 7)


@piece("goldback's crown", "B", "a dented one-point crown of rough nuggets, tipped over, a ruby at the base of its single tall spike")
def _(s):
    s.poly([(5, 24), (25, 27), (27, 20), (7, 17)], NUGGET)                 # tilted band
    s.poly([(13, 19), (19, 20), (17, 4)], GOLD)                            # one tall spike
    for x, y in ((8, 21), (12, 22.5), (20, 24), (24, 24.5)):               # nugget lumps
        s.ell(x, y, 2, 1.7, GOLD)
    s.ell(16, 21.5, 2.6, 2.3, RUBY)
    s.cut([(22, 17), (25, 19), (24, 20.5)])                                # the dent
    s.px([(15, 20), (17, 6)], RUBY, 7)


@piece("goldback's crown", "C", "a squat gold ring with two raised ruby 'eyes' like a toad's, and a back of studded nuggets")
def _(s):
    s.ell(16, 21, 12, 6.5, BOTTLE)                                         # green felt lining seen inside
    s.ell(16, 19, 12, 6.5, GOLD)
    s.ell(16, 18, 8.5, 3.6, BOTTLE, tone=1)                                # the hollow
    for x, y in ((6, 20), (9.5, 23), (16, 24.5), (22.5, 23), (26, 20)):
        s.ell(x, y, 1.6, 1.4, NUGGET)
    for x in (11, 21):                                                     # two eye bumps
        s.ell(x, 12.5, 3, 3, GOLD)
        s.ell(x, 12, 1.8, 1.8, RUBY)
        s.px([(int(x) - 1, 11)], RUBY, 7)


# =====================================================================================================================
# FRENZIED TUSK  (Frenzied Boar keepsake, levels 9-18, for a house wall; borrows 3044 today)
# =====================================================================================================================
@piece("frenzied tusk", "A", "one big curved tusk on a dark shield-shaped plaque, red scorch at its root")
def _(s):
    s.poly([(6, 4), (26, 4), (26, 18), (16, 29), (6, 18)], DARKWOOD)        # plaque
    s.poly([(8, 6), (24, 6), (24, 17), (16, 26), (8, 17)], OAK)
    tusk = bez((11, 22), (6, 8), (22, 7))
    s.line(tusk, (4.2, 1.2), IVORY)
    s.ell(11.5, 21.5, 2.8, 2.4, SCORCH)
    s.px([(13, 25), (19, 25)], IRON, 6)                                     # nails


@piece("frenzied tusk", "B", "a loose tusk lying across the tile, a tuft of the boar's red crest bound to its root with cord")
def _(s):
    tusk = bez((5, 26), (10, 8), (28, 5))
    s.line(tusk, (4.6, 1.2), IVORY)
    s.poly([(2, 30), (4, 21), (9, 22), (11, 28), (7, 31)], CREST)          # crest tuft
    s.px([(4, 23), (6, 22), (3, 27)], CREST, 7)
    s.line([(5.5, 22.5), (10, 26)], 1.4, ROPE, lo=3, hi=6)                  # cord turns
    s.line([(7.5, 21.5), (11, 24)], 1.2, ROPE, lo=3, hi=6)
    s.ell(7, 24, 1.6, 1.4, SCORCH)


@piece("frenzied tusk", "C", "two tusks crossed on a round plaque with a fringe of red crest bristles along its top")
def _(s):
    s.ell(16, 17, 12, 12, DARKWOOD)
    s.ell(16, 17, 10, 10, OAK)
    for i in range(9):                                                      # bristle fringe
        x = 7 + i * 2.2
        s.line([(x, 9), (x - 0.6, 4.5)], 1.2, CREST, lo=3, hi=7)
    s.line(bez((8, 25), (10, 12), (24, 9)), (3.2, 1), IVORY)
    s.line(bez((24, 25), (22, 12), (8, 9)), (3.2, 1), IVORY)
    s.ell(8.5, 24.5, 1.6, 1.5, SCORCH)
    s.ell(23.5, 24.5, 1.6, 1.5, SCORCH)


# =====================================================================================================================
# PALE ANTLERS  (Pale Stag keepsake, levels 14-24, mounted for a house wall; borrows 12544 today)
# =====================================================================================================================
def antler(s, base, sign, tips=True):
    bx, by = base
    main = bez((bx, by), (bx + sign * 9, by - 6), (bx + sign * 6, by - 17))
    s.line(main, (2.4, 1.1), ASHWHITE)
    for t, ln in ((0.35, 6), (0.65, 5)):
        x, y = main[int(t * (len(main) - 1))]
        s.line([(x, y), (x - sign * 1.5, y - ln)], (1.4, 0.8), ASHWHITE)
        if tips:
            s.px([(int(x - sign * 1.5), int(y - ln))], FROST, 5)
    if tips:
        x, y = main[-1]
        s.ell(x, y, 1.1, 1.3, FROST)


@piece("pale antlers", "A", "white antlers on a charcoal brow plate, frost-blue tips, the plate on a dark oak shield")
def _(s):
    s.poly([(9, 18), (23, 18), (23, 26), (16, 31), (9, 26)], DARKWOOD)
    antler(s, (14, 20), -1)
    antler(s, (18, 20), 1)
    s.ell(16, 21.5, 4.2, 3.2, CHARCOAL)


@piece("pale antlers", "B", "one shed antler lying across the tile, frost on every tip, a ring of charcoal throat-fur bound at its burr")
def _(s):
    main = bez((5, 27), (8, 12), (27, 4))
    s.line(main, (3, 1.2), ASHWHITE)
    for t, ln in ((0.3, 7), (0.55, 6), (0.8, 5)):
        x, y = main[int(t * (len(main) - 1))]
        s.line([(x, y), (x + 2.5, y + ln * 0.2 - ln)], (1.6, 0.8), ASHWHITE)
        s.px([(int(x + 2.5), int(y + ln * 0.2 - ln))], FROST, 5)
    s.ell(27, 4, 1.4, 1.4, FROST)
    s.ell(5.5, 26.5, 3.4, 2.8, CHARCOAL)


@piece("pale antlers", "C", "a wide frosted rack standing on a pale stag skull, no shield, charcoal around the eye holes")
def _(s):
    antler(s, (13, 18), -1)
    antler(s, (19, 18), 1)
    s.poly([(12, 17), (20, 17), (19, 25), (16, 30), (13, 25)], ASHWHITE)    # skull
    s.ell(13.8, 20.5, 1.4, 1.3, CHARCOAL, tone=1)
    s.ell(18.2, 20.5, 1.4, 1.3, CHARCOAL, tone=1)
    s.px([(15, 28), (16, 28)], CHARCOAL, 2)


# =====================================================================================================================
# PAYMASTER'S STRONGBOX  (The Paymaster's keepsake, levels 19-30, empty, the tally scratched in the lid; borrows 35571)
# =====================================================================================================================
@piece("paymaster's strongbox", "A", "a squat iron-banded box, lid thrown open to show the tally scratches inside, the felt hat's gold band round its middle")
def _(s):
    s.poly([(5, 17), (24, 14), (28, 18), (9, 22)], FELT)                    # top of the body
    s.poly([(9, 22), (28, 18), (28, 27), (9, 31)], FELT)                    # front
    s.poly([(5, 17), (9, 22), (9, 31), (5, 26)], FELT, lo=1, hi=4)          # side
    s.poly([(9, 25), (28, 21), (28, 23), (9, 27)], GOLD)                    # gold band
    s.poly([(5, 17), (24, 14), (22, 3), (4, 6)], OAK)                       # open lid, inside face
    for i in range(4):                                                      # tally scratches
        s.line([(8 + i * 2.5, 8.5), (8.6 + i * 2.5, 13.5)], 0.9, INK, tone=1, thresh=0.3)
    s.line([(7, 13), (17, 9)], 0.9, INK, tone=1, thresh=0.3)
    s.ell(18.5, 25.5, 1.8, 2, BRASS)                                       # lock


@piece("paymaster's strongbox", "B", "a tall payroll box with a coin slot and a ledger strapped to its side in green coat cloth")
def _(s):
    s.poly([(8, 9), (22, 7), (26, 10), (12, 12)], IRON)
    s.poly([(12, 12), (26, 10), (26, 28), (12, 30)], OAK)
    s.poly([(8, 9), (12, 12), (12, 30), (8, 27)], OAK, lo=1, hi=4)
    s.line([(14, 10.4), (21, 9.2)], 1, CHARCOAL, tone=0)                    # coin slot
    for y in (14, 24):
        s.poly([(12, y), (26, y - 2), (26, y), (12, y + 2)], IRON)          # bands
    s.poly([(3, 15), (9, 14), (9, 26), (3, 27)], COAT)                      # ledger in cloth
    s.px([(5, 18), (6, 18), (5, 21), (7, 21)], GOLD, 6)
    s.ell(19, 19, 1.8, 2, BRASS)


@piece("paymaster's strongbox", "C", "a little round-doored vault chest with a brass dial, door hanging open on an empty inside")
def _(s):
    s.poly([(4, 10), (26, 8), (28, 11), (6, 13)], IRON)
    s.poly([(6, 13), (28, 11), (28, 28), (6, 30)], IRON, lo=1, hi=5)
    s.ell(17, 20.5, 6.5, 6.5, CHARCOAL, tone=0)                             # empty hole
    s.ell(9.5, 21, 3, 6.8, BRASS)                                           # the round door, swung open
    s.ell(9.5, 21, 1.4, 2.4, GOLD)                                          # dial
    s.px([(6, 14), (27, 12), (6, 29), (27, 27)], BRASS, 6)                  # rivets


# =====================================================================================================================
# BANDIT BANNER  (dug treasure; the road gang's banner, for a house wall; borrows 10415)
# =====================================================================================================================
@piece("bandit banner", "A", "a tattered mud-brown banner hung from a crossbar, the gang's red mask painted on it, two rags of fringe")
def _(s):
    s.line([(5, 4), (27, 4)], 1.8, POLE)
    s.poly([(7, 5), (25, 5), (25, 22), (21, 27), (18, 22), (14, 28), (11, 22), (7, 25)], MUD)
    s.poly([(9, 11), (23, 11), (22, 16), (18, 15), (16, 17), (14, 15), (10, 16)], MASK)
    s.ell(13, 13, 1.4, 1, CHARCOAL, tone=0)
    s.ell(19, 13, 1.4, 1, CHARCOAL, tone=0)
    s.cut([(23, 7), (25, 6), (25, 10)])                                     # torn corner


@piece("bandit banner", "B", "a ragged forked pennant on a short spear, the red mask on it and a red scarf knotted under the head")
def _(s):
    s.line([(5, 29), (19, 3)], 1.6, POLE)
    s.poly([(18, 2), (21, 0.5), (20, 4)], IRON)
    s.poly([(17, 6), (29, 9), (24, 12), (29, 16), (14, 15)], MUD)           # forked pennant
    s.poly([(18, 9), (23, 10), (22, 12.5), (17, 12)], MASK)
    s.px([(19, 10), (21, 11)], CHARCOAL, 0)
    s.poly([(14, 15), (12, 21), (15, 19), (16, 22), (17, 16)], MASK)        # knotted scarf ends


@piece("bandit banner", "C", "a small square standard with the mask, two bandit daggers crossed through the cloth")
def _(s):
    s.poly([(7, 6), (25, 6), (25, 24), (7, 24)], MUD)
    s.poly([(10, 12), (22, 12), (21, 16), (16, 17), (11, 16)], MASK)
    s.ell(13, 13.5, 1.3, 1, CHARCOAL, tone=0)
    s.ell(19, 13.5, 1.3, 1, CHARCOAL, tone=0)
    s.line([(4, 29), (28, 3)], 1.4, IRON)
    s.line([(4, 3), (28, 29)], 1.4, IRON)
    s.line([(3, 30), (6, 27)], 2.4, POLE)
    s.line([(3, 2), (6, 5)], 2.4, POLE)


# =====================================================================================================================
# RUIN IDOL  (dug treasure; "from before the tower. Nobody knows who it was meant to be"; borrows 8146)
# =====================================================================================================================
@piece("ruin idol", "A", "a squat seated stone figure, hands on knees, the face worn to a smooth blank, lichen in the cracks")
def _(s):
    s.poly([(8, 29), (24, 29), (23, 24), (9, 24)], STONE, lo=1, hi=4)       # plinth
    s.poly([(10, 24), (22, 24), (21, 14), (11, 14)], STONE)                 # body and knees
    s.ell(16, 10, 4.4, 4.6, STONE)                                          # head
    s.line([(11, 18), (14, 22)], 1.4, STONE, lo=1, hi=4)                    # arms
    s.line([(21, 18), (18, 22)], 1.4, STONE, lo=1, hi=4)
    s.px([(11, 25), (12, 26), (20, 16), (21, 21), (14, 7)], LICHEN, 4)


@piece("ruin idol", "B", "an idol shaped like a short stair climbing to a hooded head, no face at all, a crack down its middle")
def _(s):
    for i, (x0, y0) in enumerate(((5, 24), (9, 19), (13, 14))):
        s.poly([(x0, y0), (27, y0), (27, y0 + 5), (x0, y0 + 5)], STONE)
    s.ell(21, 9, 5, 5.5, STONE)
    s.ell(21, 10, 3, 3.5, CHARCOAL, tone=1)                                 # empty hood
    s.line([(17, 14), (16, 20), (18, 25), (17, 29)], 0.8, CHARCOAL, tone=1, thresh=0.3)
    s.px([(6, 27), (10, 22), (25, 17)], LICHEN, 4)


@piece("ruin idol", "C", "a standing figure holding a little bowl to its chest, the face chiselled off, a blue stone in the bowl")
def _(s):
    s.poly([(11, 30), (21, 30), (20, 12), (12, 12)], STONE)
    s.ell(16, 9, 4, 4.4, STONE)
    s.poly([(13.5, 7), (18.5, 7), (18, 11), (14, 11)], STONE, lo=0, hi=2)   # chiselled face
    s.ell(16, 18, 4.4, 2.2, STONE, lo=1, hi=5)                              # bowl
    s.ell(16, 17, 1.6, 1.2, BLUE)
    s.px([(12, 26), (20, 22), (13, 14)], LICHEN, 4)


# =====================================================================================================================
# OLD CLIMBER'S COMPASS  (dug treasure; "a compass that points up, not north"; borrows 10302)
# =====================================================================================================================
@piece("old climber's compass", "A", "a round brass compass, cracked glass, its red needle pointing straight up, a tiny stair engraved where north should be")
def _(s):
    s.ell(16, 17, 11, 11, BRASS)
    s.ell(16, 17, 8.4, 8.4, GLASS)
    s.poly([(16, 9), (17.6, 17), (14.4, 17)], NEEDLE)
    s.poly([(14.4, 17), (17.6, 17), (16, 24)], IRON)
    s.line([(11, 12), (14, 15), (13, 19)], 0.7, ASHWHITE, tone=7, thresh=0.25)   # crack
    s.px([(15, 6), (16, 5), (17, 4)], INK, 1)                               # stair mark on the rim


@piece("old climber's compass", "B", "a lidded pocket compass lying open, the lid's inside showing the tower, needle up, a climbing rope loop")
def _(s):
    s.line(circle(25, 27, 4, 16, 180, 450), 1.2, ROPE, lo=3, hi=6)          # rope loop
    s.ell(12, 9, 8, 6, BRASS)                                               # open lid
    s.poly([(10.5, 13), (13.5, 13), (12, 5)], IRON, lo=2, hi=4)             # the tower on it
    s.ell(17, 21, 9, 7.5, BRASS)
    s.ell(17, 21, 6.5, 5.4, GLASS)
    s.poly([(17, 16), (18.4, 22), (15.6, 22)], NEEDLE)


@piece("old climber's compass", "C", "a standing gimbal compass: a brass ring on a little foot with the needle hung inside it pointing up")
def _(s):
    s.ell(16, 28, 7, 2.2, BRASS, lo=1, hi=5)                                # foot
    s.line([(16, 26), (16, 24)], 2, BRASS)
    s.line(circle(16, 14, 10, 30), 1.8, BRASS)                              # outer ring
    s.line(circle(16, 14, 6.6, 26), 1.2, IRON)                              # inner ring
    s.poly([(16, 6), (17.6, 14), (14.4, 14)], NEEDLE)
    s.poly([(14.4, 14), (17.6, 14), (16, 21)], IRON)
    s.ell(16, 14, 1, 1, GOLD)


# =====================================================================================================================
# WARDWRIGHT TABLET  (dug treasure; marked by the tower's builders; borrows 28538)
# =====================================================================================================================
@piece("wardwright tablet", "A", "a thick clay tablet in rows of neat angular builders' marks, one corner broken off")
def _(s):
    s.poly([(6, 6), (24, 4), (26, 8), (8, 10)], CLAY)
    s.poly([(8, 10), (26, 8), (27, 28), (9, 30)], CLAY)
    s.poly([(6, 6), (8, 10), (9, 30), (7, 27)], CLAY, lo=1, hi=3)
    s.cut([(21, 24), (28, 22), (28, 31), (20, 31)])                         # broken corner
    for r in range(5):
        y = 13 + r * 3
        for c in range(4 if r < 3 else 2):
            x = 11 + c * 3.6
            s.line([(x, y), (x + 1.6, y - 0.8), (x + 1.6, y + 0.8)], 0.7, INK, tone=2, thresh=0.25)


@piece("wardwright tablet", "B", "a round clay disc with the marks wound in a spiral to a stamped tower at its middle")
def _(s):
    s.ell(16, 17, 12, 11, CLAY)
    s.line([(16 + 8.5 * __import__('math').cos(t / 3) * (1 - t / 40), 17 + 7.5 * __import__('math').sin(t / 3) * (1 - t / 40))
            for t in range(0, 28)], 0.7, INK, tone=2, thresh=0.25)
    s.poly([(14.5, 20), (17.5, 20), (17, 13), (16, 11), (15, 13)], INK, lo=1, hi=3)


@piece("wardwright tablet", "C", "a wedge-shaped keystone tablet, wider at the top like an arch stone, marks in two columns and a mason's square cut deep")
def _(s):
    s.poly([(4, 5), (28, 5), (23, 29), (9, 29)], CLAY)
    s.line([(16, 7), (16, 27)], 0.6, INK, tone=2, thresh=0.3)
    for r in range(5):
        y = 9 + r * 3.6
        s.line([(8.5 + r * 0.6, y), (13.5, y)], 0.7, INK, tone=2, thresh=0.25)
        s.line([(18.5, y), (23.5 - r * 0.6, y)], 0.7, INK, tone=2, thresh=0.25)
    s.line([(12, 22), (12, 26), (16, 26)], 1.2, INK, tone=1, thresh=0.3)
    s.cut([(4, 5), (8, 5), (5, 9)])


# ---------------------------------------------------------------------------------------------------------- sheets
INFO = {
    "goldback's crown": "Goldback Toad keepsake (rare roamer, levels 5-12), for a house shelf; borrows 5799",
    "frenzied tusk": "Frenzied Boar keepsake (rare roamer, levels 9-18), for a house wall; borrows 3044",
    "pale antlers": "Pale Stag keepsake (rare roamer, levels 14-24), mounted for a house wall; borrows 12544",
    "paymaster's strongbox": "The Paymaster's keepsake (rare roamer, levels 19-30), empty, tally in the lid; borrows 35571",
    "bandit banner": "dug treasure keepsake, for a house wall; borrows 10415",
    "ruin idol": "dug treasure keepsake, from before the tower; borrows 8146",
    "old climber's compass": "dug treasure keepsake, points up, not north; borrows 10302",
    "wardwright tablet": "dug treasure keepsake, the tower builders' marks; borrows 28538",
}
GROUPS = {   # group -> (title, pieces, Tibia ids for the lead's sheet: the borrowed item and its neighbours)
    "trophies": ("the rare roamers' keepsakes",
                 ["goldback's crown", "frenzied tusk", "pale antlers", "paymaster's strongbox"],
                 [5799, 3044, 12544, 35571, 3011]),
    "treasure": ("the dug treasure keepsakes",
                 ["bandit banner", "ruin idol", "old climber's compass", "wardwright tablet"],
                 [10415, 8146, 10302, 28538]),
}


def draw(name, letter):
    fn, _ = PIECES[name][letter]
    s = Sketch()
    fn(s)
    return s.render()


def tibia(ids):
    try:
        sys.path.insert(0, str(ROOT / "tools"))
        from spriteview import Sprites, load_items
        items, spr = load_items(), Sprites()
        return [(f"{i} {items[i]['name']}", spr.get(items[i]["sprites"][0]).convert("RGBA")) for i in ids if items.get(i)]
    except Exception as e:                                        # no client files: sheet without them
        print(f"  (no Tibia reference items: {e})")
        return []


def wrap(d, xy, text, width, fill):
    line, y = "", xy[1]
    for w in text.split():
        if d.textlength(line + " " + w) > width and line:
            d.text((xy[0], y), line, fill=fill)
            line, y = w, y + 12
        else:
            line = (line + " " + w).strip()
    d.text((xy[0], y), line, fill=fill)


def sheet(group, lead):
    title, names, tib_ids = GROUPS[group]
    Z = 6
    cw, rh = 32 * Z + 28, 32 * Z + 32 + 78
    refs = tibia(tib_ids) if lead else []
    W = 20 + 3 * cw + (len(refs) * (32 * 3 + 12) + 30 if refs else 0)
    img = Image.new("RGB", (max(W, 700), 34 + len(names) * rh), BG)
    d = ImageDraw.Draw(img)
    d.text((10, 8), f"PL6 sketches: {title}. Rough directions A / B / C at 6x, real size underneath."
           + ("  LEAD ONLY: the Tibia items they borrow today, at the right." if lead else ""), fill=(20, 20, 20))
    for r, name in enumerate(names):
        y = 30 + r * rh
        d.text((10, y), f"{name}  ({INFO[name]})", fill=(10, 10, 60))
        for c, letter in enumerate("ABC"):
            im = draw(name, letter)
            x = 10 + c * cw
            img.paste(big(im, Z), (x, y + 16), big(im, Z))
            img.paste(im, (x + 2, y + 20 + 32 * Z), im)
            d.text((x + 40, y + 18 + 32 * Z), letter, fill=(0, 0, 0))
            wrap(d, (x + 52, y + 18 + 32 * Z), PIECES[name][letter][1], cw - 58, (30, 30, 30))
        if refs:
            x0 = 20 + 3 * cw + 20
            for k, (nm, sp) in enumerate(refs):
                x = x0 + k * (32 * 3 + 12)
                img.paste(big(sp, 3), (x, y + 16), big(sp, 3))
                img.paste(sp, (x, y + 20 + 32 * 3), sp)
                wrap(d, (x, y + 56 + 32 * 3), nm, 32 * 3, (90, 30, 20))
    OUT.mkdir(parents=True, exist_ok=True)
    f = OUT / (f"{group}_lead_compare.png" if lead else f"{group}_sketches.png")
    img.save(f)
    print("wrote", f.relative_to(ROOT))


def main():
    for g in (sys.argv[1:] or GROUPS):
        sheet(g, False)
        sheet(g, True)


if __name__ == "__main__":
    main()
