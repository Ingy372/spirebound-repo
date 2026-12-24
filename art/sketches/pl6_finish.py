#!/usr/bin/env python3
"""PL6: the custom item icons still owed, finished batch by batch as 32x32 icons (hand-drawn, the Armoury's way).

  python art/sketches/pl6_finish.py              # every batch: icons -> art/output/item_<slug>/, sheets -> .local/review/items_pl6/
  python art/sketches/pl6_finish.py batch15      # one batch

Each batch: the direction the lead session judged best of the three sketches (art/sketches/pl6_sketches.py), finished
with the sketch kit's finishing pass (half-tone steps, texture, folds and glints placed by hand, a tinted outline).
Sheets (local only, they hold Tibia sprites for comparison): <batch>_finished.png (ours at 4x and 1x beside the rough)
and <batch>_finished_lead.png (the same with the Tibia item each borrows today and a backpack row).
Nothing here installs an item: installing is its own step after the lead's look (ITEM_RULES I11).
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pl6_sketches as SK  # noqa: E402
from pl6_sketches import (ASHWHITE, BRASS, CHARCOAL, CLAY, CREST, DARKWOOD, FROST, GOLD, IRON, IVORY, LICHEN, LILY,  # noqa: E402
                          MASK, MUD, NEEDLE, NUGGET, OAK, POLE, ROPE, RUBY, SCORCH, STONE)
from sketchkit import ROOT, Fine, R, bez, big, bres, circle, path, thick  # noqa: E402

OUT = ROOT / ".local" / "review" / "items_pl6"
ICONS = ROOT / "art" / "output"
BG = (150, 150, 150)
SLOT = (46, 44, 44)
WHITE = R((200, 190, 150), (255, 255, 250), (255, 248, 220))      # glints

FIN = {}             # name -> (slug, picked sketch letter, draw function)


def fin(name, slug, letter):
    def deco(fn):
        FIN[name] = (slug, letter, fn)
        return fn
    return deco


# =====================================================================================================================
# Batch 15: the rare roamers' keepsakes and the dug treasure
# Picks (lead session, 2026-12-22): crown A, tusk A (B sat close to Tibia's tusk), antlers A, strongbox C (A was an
# open-lid chest like Tibia's), banner A, idol B, compass C (A sat close to Tibia's compass), tablet C.
# =====================================================================================================================
@fin("goldback's crown", "item_goldbacks_crown", "A")
def _(s):
    """Silhouette: a tiny crown whose four points end in round toad toe-pads, sitting on a lily pad.
    Colours: gold, one ruby, lily green. Tibia's crown is a tall red-capped king's crown: no likeness."""
    s.ell(16, 23.6, 12, 4.8, LILY, lo=2, hi=5).o(tex=0.25)                             # lily pad
    s.poly([(16, 23.6), (28, 21.4), (28, 24.6)], LILY, tone=0)                         # its notch
    for a, b in (((16, 23), (6, 22)), ((16, 23), (9, 26)), ((16, 23), (17, 27)), ((16, 23), (23, 26))):
        s.stroke([a, b], 1.2, w=0.5)                                                   # veins
    s.stroke(bez((5, 22), (10, 19.6), (16, 19.4)), 1.4, w=0.6)                         # lit rim
    s.ell(16, 21.4, 8, 1.7, GOLD, lo=1, hi=4)                                          # the band's lower curve
    s.poly([(8, 21.4), (24, 21.4), (24, 15.6), (8, 15.6)], GOLD, lo=3, hi=7)           # band
    s.stroke([(8.4, 20.2), (23.6, 20.2)], -1.6, w=0.55)                                # trim lines
    s.stroke([(8.4, 16.6), (23.6, 16.6)], 1.2, w=0.55)
    s.tone([(21, 18), (22, 18), (22, 19)], -2.2)                                       # the dent
    s.tone([(21, 17)], 1.6)
    for x in (8.6, 13.5, 18.5, 23.4):                                                  # toe points and pads
        s.poly([(x - 1.6, 15.8), (x + 1.6, 15.8), (x + 0.8, 10), (x - 0.8, 10)], GOLD, lo=3, hi=6)
        s.ell(x, 9.4, 2.1, 1.9, NUGGET, lo=3, hi=7)
        s.px([(int(x - 0.6), 8)], WHITE, 7)
    s.ell(16, 18.4, 2.5, 2.3, RUBY, lo=2, hi=6)                                        # ruby
    s.px([(15, 17)], WHITE, 6)
    s.px([(10, 18), (12, 19)], NUGGET, 7)                                              # studs


@fin("frenzied tusk", "item_frenzied_tusk", "A")
def _(s):
    """Silhouette: one great tusk across a dark shield plaque, a tuft of the boar's red crest bound at its root.
    Tibia's tusk is a bare white crescent; ours is a mounted wall trophy."""
    s.poly([(6, 3.6), (26, 3.6), (26, 18), (16, 29.4), (6, 18)], DARKWOOD, lo=1, hi=4)                 # plaque rim
    s.poly([(8, 5.6), (24, 5.6), (24, 17.2), (16, 26.6), (8, 17.2)], OAK, lo=2, hi=5).o(tex=0.5, grain=(0, 1))
    s.stroke([(8.6, 6.2), (23.4, 6.2)], 1.3, w=0.55)                                                   # bevel light
    s.px([(10, 8), (22, 8), (16, 24)], IRON, 6)                                                        # nails
    for a, b, d in (((12.4, 22), (15.4, 26), 0), ((11.6, 23), (12.6, 27.4), 1), ((10, 22.4), (9.6, 26.4), 0)):
        s.line([a, b], (1.8, 0.9), CREST, lo=3 - d, hi=6 - d)                                          # red crest tuft
    tusk = bez((11, 21.6), (6.4, 8.4), (22.4, 8))
    s.line(tusk, (4.4, 1.2), IVORY, lo=3, hi=7)
    s.stroke([(x + 1.0, y + 0.9) for x, y in tusk[2:16]], -1.5, w=0.6)                                 # under-shade
    s.stroke([(x - 0.8, y - 0.6) for x, y in tusk[3:12]], 1.0, w=0.5)
    s.tone([(9, 15), (10, 12), (13, 10)], -1.2)                                                        # age cracks
    s.ell(11.4, 21, 2.9, 2.3, SCORCH, lo=1, hi=5)                                                      # scorched root
    s.px([(11, 20), (12, 21)], CREST, 7)
    s.line([(8.8, 19.4), (13.8, 22.6)], 0.9, ROPE, tone=6, thresh=0.3)                                 # binding cord


def antler(s, base, sign):
    bx, by = base
    main = bez((bx, by), (bx + sign * 9, by - 6), (bx + sign * 6, by - 17))
    s.line(main, (2.5, 1.1), ASHWHITE, lo=3, hi=7)
    s.stroke([(x + 0.9, y + 0.6) for x, y in main[1:14]], -1.6, w=0.55)
    for t, ln in ((0.35, 6), (0.65, 5)):
        x, y = main[int(t * (len(main) - 1))]
        s.line([(x, y), (x - sign * 1.5, y - ln)], (1.4, 0.8), ASHWHITE, lo=4, hi=7)
        s.px([(int(x - sign * 1.5), int(y - ln)), (int(x - sign * 1.5), int(y - ln) + 1)], FROST, 5)
    x, y = main[-1]
    s.ell(x, y, 1.1, 1.5, FROST, lo=4, hi=7)


@fin("pale antlers", "item_pale_antlers", "A")
def _(s):
    """Silhouette: a wide white rack rising from a charcoal brow plate on a small dark shield, frost on every tip.
    Tibia's white deer antlers are a loose pair lying flat; ours is the mounted trophy."""
    s.poly([(8.6, 17.6), (23.4, 17.6), (23.4, 26), (16, 31), (8.6, 26)], DARKWOOD, lo=1, hi=4)
    s.poly([(10.4, 19.2), (21.6, 19.2), (21.6, 25.4), (16, 29), (10.4, 25.4)], OAK, lo=1, hi=4).o(tex=0.4, grain=(0, 1))
    antler(s, (14, 20.4), -1)
    antler(s, (18, 20.4), 1)
    s.ell(16, 21.6, 4.4, 3.2, CHARCOAL, lo=1, hi=5).o(tex=0.4)                         # brow plate of throat fur
    s.tone([(14, 20), (15, 20)], 1.5)
    s.px([(16, 27)], BRASS, 6)                                                         # nail


@fin("paymaster's strongbox", "item_paymasters_strongbox", "C")
def _(s):
    """Silhouette: a squat iron vault chest with a ROUND door hanging open on an empty inside, tally scratches within.
    Tibia's chests are wooden with a lifted lid; no lid here at all."""
    s.poly([(4, 10), (26, 8), (28, 11), (6, 13)], IRON, lo=4, hi=7)                    # top
    s.poly([(6, 13), (28, 11), (28, 28), (6, 30)], IRON, lo=1, hi=5).o(tex=0.3)        # front
    s.stroke([(6.4, 16), (27.6, 14)], -1.4, w=0.55)                                    # bands
    s.stroke([(6.4, 27), (27.6, 25)], -1.4, w=0.55)
    s.stroke([(6.4, 13.6), (27.6, 11.6)], 1.3, w=0.55)
    s.ell(18, 20.4, 6.8, 6.6, BRASS, lo=1, hi=4)                                       # the door frame
    s.ell(18, 20.4, 5.6, 5.4, CHARCOAL, tone=0)                                        # the empty inside
    s.px([(x, y) for x in (15, 17, 19, 21) for y in (18, 19, 20, 21, 22)], STONE, 5).o(ol=False)   # a tally of four, never finished
    s.ell(9.4, 21, 3.2, 7, BRASS, lo=2, hi=6)                                          # the round door, swung open
    s.ell(9.6, 21, 1.5, 2.6, GOLD, lo=3, hi=7)                                         # its dial
    s.px([(9, 20)], WHITE, 7)
    s.px([(9, 15), (9, 27)], IRON, 2)                                                  # door bolts
    s.px([(7, 15), (27, 13), (7, 28), (27, 26), (25, 9), (8, 11)], BRASS, 6)           # rivets


@fin("bandit banner", "item_bandit_banner", "A")
def _(s):
    """Silhouette: a ragged cloth hung flat from a crossbar on a cord (a wall hanging), the gang's red mask on it.
    Tibia's guard flag is a red pennant on a slanted pole; ours hangs square and is mud brown."""
    s.px(bres((7, 4), (16, 1)) + bres((16, 1), (25, 4)), ROPE, 5).o(ol=False)          # hanging cord
    s.line([(5, 4.6), (27, 4.6)], 1.9, POLE, lo=2, hi=6)                               # crossbar
    s.px([(4, 4), (4, 5), (27, 4), (27, 5)], POLE, 6)                                  # knobs
    s.poly([(7, 5.4), (25, 5.4), (25, 22), (21, 27.4), (18, 22), (14, 28.4), (11, 22), (7, 25.4)], MUD, lo=2, hi=6).o(tex=0.4)
    s.cut([(23, 8), (25.4, 7), (25.4, 11)])                                            # torn edge
    s.stroke([(7.6, 7), (24.4, 7)], -1.4, w=0.5)                                       # hem stitching
    for x, d in ((10, -1.2), (11.2, 0.9), (16.4, -1.0), (21.4, -1.3), (22.6, 0.8)):
        s.stroke([(x, 8), (x + 0.4, 24)], d, w=0.55)                                   # hanging folds
    s.poly([(9, 11), (23, 11), (22, 16), (18, 15), (16, 17.4), (14, 15), (10, 16)], MASK, lo=2, hi=6)   # the red mask
    s.ell(13, 13, 1.5, 1.1, CHARCOAL, tone=0)
    s.ell(19, 13, 1.5, 1.1, CHARCOAL, tone=0)
    s.tone([(10, 11), (11, 11), (12, 11)], 1.5)
    s.px([(11, 17), (11, 18), (21, 17)], MASK, 3)                                      # paint runs
    s.px([(9, 20), (10, 20), (9, 21), (10, 21)], POLE, 4)                              # a sewn patch
    s.tone([(9, 20), (10, 21)], 1.5)


@fin("ruin idol", "item_ruin_idol", "B")
def _(s):
    """Silhouette: a short stone stair climbing to a hooded head with no face.
    Tibia's oracle figurine is a pale reaching figure; ours is a block of steps, grey and lichened."""
    for x0, y0 in ((5, 24), (9, 19), (13, 14)):
        s.poly([(x0, y0), (27, y0), (27, y0 + 5.4), (x0, y0 + 5.4)], STONE, lo=1, hi=4).o(tex=0.45)   # riser
        s.poly([(x0, y0), (27, y0), (27, y0 + 1.4), (x0, y0 + 1.4)], STONE, lo=5, hi=7)               # lit tread
    s.cut([(5, 24), (7.4, 24), (5, 26.4)])                                             # a chipped corner
    s.ell(21, 9, 5.2, 5.6, STONE, lo=2, hi=6).o(tex=0.4)                               # hooded head
    s.ell(21, 10.2, 3.1, 3.6, CHARCOAL, tone=0)                                        # the empty hood
    s.stroke(bez((17.4, 7), (19, 4.6), (22, 4.4)), 1.4, w=0.55)
    s.px(path([(17, 15), (16, 19), (18, 23), (17, 26), (18, 29)]), CHARCOAL, 1)        # the crack
    s.px([(6, 27), (7, 28), (10, 22), (11, 22), (25, 17), (24, 26), (25, 27), (14, 16)], LICHEN, 4)
    s.px([(7, 27), (25, 26), (10, 21)], LICHEN, 6)
    s.tone([(22, 20), (23, 21), (12, 26), (13, 27)], -1.5)                             # weathering


@fin("old climber's compass", "item_climbers_compass", "C")
def _(s):
    """Silhouette: a standing ring on a little foot with the needle hung inside, pointing straight up.
    Tibia's compass is a flat glass-faced pocket compass; ours has no face and stands."""
    s.ell(16, 28.2, 7.2, 2.3, BRASS, lo=1, hi=5)                                       # foot
    s.stroke([(10, 27.4), (20, 27.4)], 1.4, w=0.5)
    s.line([(16, 26.4), (16, 24)], 2.2, BRASS, lo=2, hi=6)                             # stem
    s.line(circle(16, 14, 10, 40), 2.0, BRASS, lo=2, hi=7)                             # outer ring
    s.tone([(16, 4), (16, 24), (6, 14), (26, 14), (9, 7), (23, 7), (9, 21), (23, 21)], -2)   # engraved ticks
    s.stroke(circle(16, 14, 10.4, 20, 200, 260), 1.5, w=0.55)                          # glint
    s.line(circle(16, 14, 6.6, 30), 1.2, IRON, lo=2, hi=6)                             # inner ring
    s.px([(8, 14), (24, 14)], GOLD, 7)                                                 # gimbal pivots
    s.poly([(16, 5.6), (17.8, 14), (14.2, 14)], NEEDLE, lo=3, hi=7)                    # needle, pointing up
    s.poly([(14.2, 14), (17.8, 14), (16, 21.4)], IRON, lo=2, hi=5)
    s.stroke([(16.6, 7), (16.6, 13.4)], -1.4, w=0.5)
    s.ell(16, 14, 1.1, 1.1, GOLD, lo=5, hi=7)
    s.px([(15, 2), (16, 1), (17, 2), (16, 2)], BRASS, 6)                               # a tiny stair finial where north would be


GLYPH = {"c": [(0, 0), (1, 0), (2, 0), (2, 1), (2, 2)], "r": [(0, 0), (1, 0), (2, 0), (0, 1), (0, 2)],       # builders' marks:
         "E": [(0, 0), (1, 0), (2, 0), (0, 2), (1, 2), (2, 2)], "n": [(0, 0), (1, 0), (2, 0), (0, 1), (2, 1)],        # corners, bars,
         "Z": [(0, 0), (1, 0), (1, 1), (1, 2), (2, 2)], "d": [(0, 0), (2, 0), (0, 2), (2, 2)],                         # pegs and
         "A": [(1, 0), (0, 1), (2, 1), (0, 2), (2, 2)], "U": [(0, 0), (2, 0), (0, 1), (2, 1), (0, 2), (1, 2), (2, 2)]}  # gables, never letters


@fin("wardwright tablet", "item_wardwright_tablet", "C")
def _(s):
    """Silhouette: a wedge-shaped keystone, wider at the top, rows of angular builders' marks, a mason's square.
    Tibia's ritual tablet is a grey lumpy slab; ours is a cut clay arch-stone."""
    s.poly([(4, 5), (28, 5), (23, 29), (9, 29)], CLAY, lo=2, hi=6).o(tex=0.35)
    s.cut([(4, 5), (8.4, 5), (5, 9.4)])                                                # broken corner
    s.stroke([(8, 6.2), (27, 6.2)], 1.4, w=0.55)                                       # raised border
    s.stroke([(26.6, 7), (22.2, 28)], -1.5, w=0.55)
    s.stroke([(9.6, 28.2), (22.4, 28.2)], -1.6, w=0.55)
    rows = ((9, "rEcdn", (9, 13, 17, 21, 24)), (14, "AZUE", (9, 13, 17, 21)), (19, "dncr", (10, 14, 17, 20)))
    for y, glyphs, xs in rows:
        for g, x in zip(glyphs, xs):
            s.tone([(x + dx, y + dy) for dx, dy in GLYPH[g]], -3.2)                    # incised marks
            s.tone([(x + dx + 1, y + dy + 1) for dx, dy in GLYPH[g] if (dx + 1, dy + 1) not in GLYPH[g]], 0.9)
    s.tone([(13, 23), (13, 24), (13, 25), (13, 26), (14, 26), (15, 26), (16, 26), (17, 26)], -3.4)   # the mason's square
    s.tone([(14, 23), (14, 24), (14, 25), (18, 27)], 1.0)
    s.tone([(19, 24)], -3)                                                             # its plumb dot
    s.px(path([(24, 12), (22, 15), (23, 18)]), CLAY, 1)                                # hairline crack


# =====================================================================================================================
# Batch "crystals": the ten waycrystals (ART_REQUESTS Batch 12), the Hearth and Highland Shards (Batch 6) and the
# Beacon Ember (Batch 9). No sketches went before these: one design each, drawn finished, for the lead to send back.
# Ordinary things in the same requests keep their Tibia item (Q85): the Mastery Respec Scroll (28650, a scroll) and
# the Chronicle Cup (5805, a goblet).
# =====================================================================================================================
PEWTER = R((36, 40, 46), (236, 240, 244), (130, 138, 148))
SOOT = R((10, 8, 10), (110, 96, 100), (44, 36, 40))
FIRE = R((110, 14, 0), (255, 246, 170), (255, 120, 16))
FLOOR_GLASS = {            # one colour a floor (DESIGN.md 3.7), shared by that floor's waycrystal and its shards
    1: R((90, 30, 0), (255, 244, 180), (250, 150, 30)), 2: R((10, 50, 10), (220, 255, 170), (90, 190, 50)),
    3: R((10, 40, 100), (230, 248, 255), (80, 170, 250)), 4: R((30, 6, 70), (230, 200, 255), (120, 50, 200)),
    5: R((60, 0, 4), (255, 190, 170), (200, 16, 20)), 6: R((10, 70, 90), (240, 255, 255), (120, 230, 240)),
    7: R((100, 30, 60), (255, 236, 240), (250, 150, 180)), 8: R((80, 86, 100), (255, 255, 255), (206, 212, 224)),
    9: R((6, 4, 10), (190, 150, 230), (40, 30, 56)), 10: R((0, 30, 90), (200, 240, 255), (0, 120, 220)),
}
SAPPHIRE = R((4, 10, 70), (120, 160, 255), (20, 50, 170))


def waycrystal(s, n):
    """Silhouette: a long six-sided prism hanging point-down from a pewter cap and ring, like a mason's plumb.
    One pip on the cap for every floor. Tibia's crystals and orbs are loose stones and balls: none hangs from a cap."""
    g = FLOOR_GLASS[n]
    s.mute = 0.05
    s.line(circle(16, 3.3, 2.1), 1.0, PEWTER, tone=5, thresh=0.3)                      # ring
    s.poly([(12.5, 5.5), (19.5, 5.5), (22, 10.6), (10, 10.6)], PEWTER, lo=2, hi=6)     # cap
    s.stroke([(10.6, 9.8), (21.4, 9.8)], -1.6, w=0.5)
    s.px([(12 + 2 * (i % 5) + (i // 5), 6 + 2 * (i // 5)) for i in range(n)], g, 7)    # floor pips
    L, A, B, Rr, top, bot, tip = 10.6, 14.2, 18.2, 21.6, 10.6, 22.0, (16.2, 30.8)
    s.poly([(L, top), (A, top), (A, bot), (L, bot)], g, lo=5, hi=7)                    # lit face
    s.poly([(A, top), (B, top), (B, bot), (A, bot)], g, lo=3, hi=5)                    # middle face
    s.poly([(B, top), (Rr, top), (Rr, bot), (B, bot)], g, lo=0, hi=2)                  # shadow face
    s.poly([(L, bot), (A, bot), tip], g, lo=4, hi=6)                                   # the point's three faces
    s.poly([(A, bot), (B, bot), tip], g, lo=2, hi=4)
    s.poly([(B, bot), (Rr, bot), tip], g, lo=0, hi=1)
    s.tone([(x, 12) for x in range(11, 22)], -1.4)                                     # the shoulder bevel under the cap
    s.tone([(x, 11) for x in range(11, 22)], 1.0)
    s.tone([(14, y) for y in range(13, 22)], 1.2)                                      # facet edges catch the light
    s.tone([(18, y) for y in range(13, 22)], -1.2)
    if n == 10:                                                                         # the last floor's sapphire heart
        s.poly([(15, 13.4), (17.6, 13.4), (17.6, 21), (16.3, 26), (15, 21)], SAPPHIRE, lo=2, hi=6)
    s.px([(12, 14), (12, 15), (13, 14)], WHITE, 7)                                      # glint
    s.tone([(16, 16), (17, 17), (16, 20)], 1.3)                                         # light inside
    s.tone([(12, 20), (20, 15)], -1.0)                                                  # a flaw


for _n in range(1, 11):
    FIN[f"waycrystal, floor {_n}"] = (f"item_waycrystal_f{_n}", None, (lambda n: (lambda s: waycrystal(s, n)))(_n))


def shard(s, floor, grade):
    """Silhouette: a loose splinter lying on the weapon diagonal, never a round-cut gem (Tibia's gems are round or
    drop-shaped). rough = a crusted lump, cut = a clean three-faced splinter, flawless = a double point with a star."""
    g = FLOOR_GLASS[floor]
    if grade == "rough":
        s.mute = 0.16
        s.poly([(10, 17), (11.6, 6), (15.6, 16)], g, lo=2, hi=6)                                        # three dull points breaking out
        s.poly([(14.6, 17), (21.6, 4.6), (21, 18)], g, lo=1, hi=5)
        s.poly([(19.6, 19), (28, 11.6), (24, 21)], g, lo=0, hi=4)
        s.px(bres((12, 8), (13, 15)), g, 7).o(ol=False)
        s.px(bres((20, 7), (18, 15)), g, 6).o(ol=False)
        s.poly([(4.6, 21), (8.6, 15), (16, 14), (23, 17.6), (25.6, 23), (19, 28.6), (9, 27.6)], STONE, lo=1, hi=5).o(tex=0.5)   # the stone it grew in
        s.px(path([(9, 18), (13, 20), (14, 24)]), STONE, 0).o(ol=False)
        s.px(path([(18, 19), (20, 23)]), STONE, 0).o(ol=False)
        s.px([(11, 17), (16, 16), (21, 19), (15, 22)], g, 6).o(ol=False)                                # glass showing through the crust
        return
    s.mute = 0.05
    if grade == "cut":                                                                                  # a knapped flake
        tip, a, b, mid = (27.6, 4.4), (6, 19.6), (12.4, 26.6), (9.2, 23.2)
        s.poly([a, (4.4, 23), (9.4, 28.6), b, mid], g, lo=2, hi=4)                                      # the broken end
        s.poly([tip, a, mid], g, lo=5, hi=7)                                                            # lit face
        s.poly([tip, mid, b], g, lo=1, hi=4)                                                            # shadow face
        s.px(bres((10, 23), (26, 6)), g, 7)                                                             # the ridge
        s.stroke([(8, 19.6), (13, 16), (16, 16.4)], -1.0, w=0.5)                                        # a chip scar
        s.px([(20, 9), (19, 10)], WHITE, 7)
    else:                                                                                               # a whole kite-shaped crystal
        tip, lf, rt, tail, c = (28, 4), (9, 13.6), (18.4, 23), (4.6, 27.4), (14, 18)
        s.poly([tip, lf, c], g, lo=6, hi=7)
        s.poly([tip, c, rt], g, lo=2, hi=4)
        s.poly([lf, tail, c], g, lo=4, hi=6)
        s.poly([c, tail, rt], g, lo=0, hi=2)
        s.px(bres((6, 26), (27, 5)), g, 7)                                                              # ridges
        s.px(bres((10, 14), (17, 22)), g, 5)
        s.px([(14, 18), (13, 18), (15, 18), (14, 17), (14, 19)], WHITE, 7)                              # star at its heart
        s.px([(14, 16), (14, 20), (12, 18), (16, 18)], WHITE, 5)
        s.px([(7, 9), (24, 19), (19, 27), (3, 20)], g, 6).o(ol=False)                                   # motes of its light


for _fl, _nm in ((1, "hearth"), (2, "highland")):
    for _gr in ("rough", "cut", "flawless"):
        FIN[f"{_gr} {_nm.title()} Shard"] = (f"item_{_nm}_shard_{_gr}", None, (lambda f, gr: (lambda s: shard(s, f, gr)))(_fl, _gr))


@fin("beacon ember", "item_beacon_ember", None)
def _(s):
    """Silhouette: a walnut of black coal split by glowing cracks, one small flame standing on it.
    Tibia's fiery heart is a red heart shape; ours is a lump of coal."""
    s.mute = 0.06
    s.poly([(15, 14), (12.4, 9), (14.6, 9.6), (15.6, 4.4), (18.6, 9), (20.4, 7.6), (19.4, 14)], FIRE, lo=3, hi=7)        # flame
    s.px([(16, 9), (16, 10), (17, 11), (16, 11), (16, 12)], WHITE, 7)
    s.poly([(7, 21), (9, 15.4), (14, 12.6), (20, 13), (24.6, 17), (25, 23), (21, 27.4), (13, 28), (8.4, 25.4)], SOOT, lo=1, hi=4).o(tex=0.45)
    s.ell(16.6, 15.6, 3.6, 2.2, FIRE, lo=3, hi=7)                                                                        # the open, glowing top
    for c in ([(11, 17), (12, 20), (11, 23), (13, 25)], [(17, 18), (18, 21), (21, 22), (22, 25)], [(21, 16), (23, 18)], [(15, 22), (16, 25)]):
        pp = path(c)
        s.px(pp, FIRE, 3)
        s.px(pp[1::2], FIRE, 6)
    s.px([(12, 20), (18, 21)], WHITE, 6)
    s.px([(10, 8), (22, 5), (23, 11)], FIRE, 5).o(ol=False)                                                              # sparks


# =====================================================================================================================
BATCHES = {   # batch -> (title, [names], backpack row: names of ours and the Tibia ids they sit with)
    "batch15": ("Batch 15: the rare roamers' keepsakes and the dug treasure",
                ["goldback's crown", "frenzied tusk", "pale antlers", "paymaster's strongbox",
                 "bandit banner", "ruin idol", "old climber's compass", "wardwright tablet"],
                [3011, "goldback's crown", 3044, "frenzied tusk", 12544, "pale antlers", 35571, "paymaster's strongbox",
                 10415, "bandit banner", 8146, "ruin idol", 10302, "old climber's compass", 28538, "wardwright tablet"]),
}
BATCHES["crystals"] = ("Waycrystals, shards and the Beacon Ember (Batches 12, 6 and 9)",
                       [f"waycrystal, floor {n}" for n in range(1, 11)]
                       + [f"{g} {f} Shard" for f in ("Hearth", "Highland") for g in ("rough", "cut", "flawless")] + ["beacon ember"],
                       [3251, "waycrystal, floor 1", 11454, "waycrystal, floor 2", 9240, "waycrystal, floor 3", 5944, "waycrystal, floor 4",
                        8225, "waycrystal, floor 5", 9102, "waycrystal, floor 6", 9697, "waycrystal, floor 7", 942, "waycrystal, floor 8",
                        9237, "waycrystal, floor 9", 7281, "waycrystal, floor 10",
                        16124, "rough Hearth Shard", 16119, "cut Hearth Shard", 16120, "flawless Hearth Shard",
                        16122, "rough Highland Shard", 16121, "cut Highland Shard", 16127, "flawless Highland Shard", 9636, "beacon ember"])
BORROWS = {"goldback's crown": 5799, "frenzied tusk": 3044, "pale antlers": 12544, "paymaster's strongbox": 35571,
           "bandit banner": 10415, "ruin idol": 8146, "old climber's compass": 10302, "wardwright tablet": 28538,
           **{f"waycrystal, floor {n}": i for n, i in enumerate((3251, 11454, 9240, 5944, 8225, 9102, 9697, 942, 9237, 7281), 1)},
           "rough Hearth Shard": 16124, "cut Hearth Shard": 16119, "flawless Hearth Shard": 16120,
           "rough Highland Shard": 16122, "cut Highland Shard": 16121, "flawless Highland Shard": 16127, "beacon ember": 9636}


# --- Floor 1 rewards and keepsakes (Batches RW, FU and the First Climb) ------------------------------------------------
import math  # noqa: E402

HOUND = R((26, 6, 8), (190, 84, 64), (92, 28, 26))               # the Gate Hound's charcoal-red fur
WOLF = R((40, 42, 48), (226, 228, 232), (128, 132, 140))
COPPER = R((60, 22, 10), (255, 200, 150), (200, 104, 60))
PAPER = R((58, 52, 46), (234, 226, 208), (150, 140, 124))        # wasp paper
MOLE = R((18, 14, 16), (150, 128, 130), (68, 56, 60))
PINK = R((110, 40, 50), (255, 214, 210), (226, 140, 140))
BRONZE = R((54, 22, 6), (255, 214, 140), (190, 112, 46))
SHELL = R((20, 30, 50), (176, 200, 226), (78, 104, 140))         # slate-blue eggshell
STARIRON = R((6, 8, 18), (130, 140, 180), (36, 40, 62))
GLASSBLUE = R((10, 40, 110), (190, 236, 255), (50, 130, 230))
LEATHER = R((36, 18, 8), (214, 150, 96), (120, 68, 36))
PAGE = R((110, 100, 70), (250, 246, 222), (214, 204, 164))
SEAINK = R((4, 50, 50), (120, 220, 200), (20, 130, 120))
WHEAT = R((90, 54, 6), (255, 240, 160), (226, 176, 50))
RIBBON = R((10, 24, 80), (160, 196, 255), (44, 84, 190))
JADE = R((8, 50, 30), (200, 250, 200), (60, 160, 100))
TIN = R((50, 56, 60), (240, 244, 240), (150, 158, 160))
STEEL = R((40, 48, 62), (244, 248, 255), (140, 152, 172))
DULLGOLD = R((60, 40, 10), (240, 220, 150), (176, 136, 50))


def oval(cx, cy, rx, ry, rot=0, n=28):
    c, sn = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    return [(cx + rx * math.cos(a) * c - ry * math.sin(a) * sn, cy + rx * math.cos(a) * sn + ry * math.sin(a) * c)
            for a in (2 * math.pi * i / n for i in range(n + 1))]


def grow(pts, k, c=(16, 17)):
    return [(c[0] + (x - c[0]) * k, c[1] + (y - c[1]) * k) for x, y in pts]


PELT = [(13, 8), (19, 8), (26, 5.6), (28, 10), (22.4, 13), (23, 20), (28.6, 24), (26, 28.6), (20, 25.4), (16, 28),
        (12, 25.4), (6, 28.6), (3.4, 24), (9, 20), (9.6, 13), (4, 10), (6, 5.6)]


@fin("gate hound pelt", "item_gate_hound_pelt", None)
def _(s):
    """Silhouette: a hide laid flat with the broad head still on it, every edge glowing like a coal.
    Tibia's fur carpets are brown rectangles and bear rugs; ours is charcoal-red, singed all round, one eye burnt out."""
    s.mute = 0.06
    s.poly(PELT, FIRE, lo=3, hi=6)                                                     # the singed edge
    s.poly(grow(PELT, 0.84), HOUND, lo=1, hi=5).o(tex=0.6, grain=(0, 1), ol=False)
    s.stroke([(16, 10), (16, 26)], -1.4, w=0.8)                                        # the spine
    s.stroke([(13.4, 13), (12.6, 23)], 1.0, w=0.5)
    s.poly([(10.4, 6), (11, 1.4), (14, 3.4), (18, 3.4), (21, 1.4), (21.6, 6), (20, 10.6), (16, 12.4), (12, 10.6)], HOUND, lo=2, hi=6).o(tex=0.4)
    s.px([(11, 3), (20, 3)], FIRE, 5)                                                  # singed ear tips
    s.px([(13, 7)], FIRE, 7)                                                           # the one live eye
    s.px([(18, 7), (19, 7), (18, 6)], SOOT, 0)                                         # the burnt-out one
    s.px([(15, 10), (16, 10), (16, 11)], SOOT, 1)                                      # nose
    s.px([(5, 9), (27, 26), (4, 26)], FIRE, 7).o(ol=False)


@fin("pass chain link", "item_pass_chain_link", None)
def _(s):
    """Silhouette: one huge link standing on end, thick as a wrist, bright inside where it rubbed.
    Tibia's piece of iron is a flat grey bar; ours is a single soot-black ring with a stamped gate mark."""
    def link(cx, cy, L, r, rot):
        c, sn = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        pts = [(-L, -r), (L, -r)] + [(L + r * math.sin(a), -r * math.cos(a)) for a in (math.pi * i / 8 for i in range(1, 8))] \
            + [(L, r), (-L, r)] + [(-L - r * math.sin(a), r * math.cos(a)) for a in (math.pi * i / 8 for i in range(1, 8))] + [(-L, -r)]
        return [(cx + x * c - y * sn, cy + x * sn + y * c) for x, y in pts]
    s.line(link(25, 5.6, 3, 3.4, 40)[8:17], 2.6, SOOT, lo=1, hi=4)                     # the stub of the next link, sheared
    big_ = link(14.6, 17.6, 6.4, 6.2, -50)
    s.line(big_, 4.2, SOOT, lo=1, hi=7).o(tex=0.3)
    s.stroke(link(14.6, 17.6, 6.4, 4.6, -50)[9:19], 3.4, w=0.7)                        # worn bright inside
    s.stroke(link(14.6, 17.6, 6.4, 4.6, -50)[0:2], 2.0, w=0.6)
    s.stroke(link(14.6, 17.6, 6.4, 7.6, -50)[1:9], -1.4, w=0.7)
    s.px([(19, 23), (20, 23), (21, 23), (19, 24), (21, 24), (19, 25), (21, 25)], BRASS, 6)      # the gate mark
    s.px([(24, 8), (25, 9), (23, 9)], WHITE, 5)                                        # the bright shear
    s.tone([(7, 20), (8, 24), (12, 27)], -1.6)                                         # pits


@fin("vane's broken haft", "item_vanes_broken_haft", None)
def _(s):
    """Silhouette: a snapped axe haft on the slant, the split socket still on its top, splinters at the break.
    Tibia's broken sword is a blade; ours is all wood and pale brass, no axe head at all."""
    s.line([(8.4, 25), (22, 9)], 3.8, DARKWOOD, lo=2, hi=6).o(tex=0.6, grain=(1, -1))
    s.px([(6, 27), (7, 27), (7, 28), (5, 29), (8, 26), (9, 27), (6, 25)], DARKWOOD, 5)                 # splinters
    s.px([(7, 26), (8, 27)], IVORY, 5)                                                 # fresh wood in the break
    for t in (0.2, 0.42, 0.64):                                                         # brass bindings
        x, y = 8.4 + (22 - 8.4) * t, 25 + (9 - 25) * t
        s.line([(x - 2.2, y - 1.8), (x + 2.2, y + 1.8)], 1.5, BRASS, lo=3, hi=7)
    s.poly([(19, 11), (17.6, 6), (21, 2.6), (23, 5.4), (22.6, 7.4)], BRASS, lo=3, hi=7)                # the socket's two split cheeks
    s.poly([(23.6, 13), (27.6, 11), (29.6, 7.4), (26.6, 6.6), (24.6, 8.4)], BRASS, lo=1, hi=5)
    s.px([(22, 8), (23, 9), (23, 8)], SOOT, 0)                                         # the empty socket
    s.px([(20, 5), (27, 9)], IRON, 6)                                                  # rivets


@fin("vane's signet", "item_vanes_signet", None)
def _(s):
    """Silhouette: a thick band under a broad eight-sided bezel cut with a stair and a star.
    Tibia's rings are thin hoops with a round stone; ours has no stone, a flat engraved face."""
    s.line(oval(16, 19.6, 8.6, 7.6), 3.0, DULLGOLD, lo=1, hi=6)
    s.tone([(7, 17), (7, 21), (9, 25), (13, 27), (19, 27), (23, 25), (25, 21), (25, 17)], -1.8)       # notches round the band
    s.stroke(oval(16, 19.6, 7.2, 6.2)[3:10], -1.4, w=0.6)                              # the inside of the band
    s.poly([(12, 5), (20, 5), (23, 8), (23, 12), (20, 15), (12, 15), (9, 12), (9, 8)], DULLGOLD, lo=3, hi=7)
    s.poly([(12.6, 6.6), (19.4, 6.6), (21.4, 8.6), (21.4, 11.4), (19.4, 13.4), (12.6, 13.4), (10.6, 11.4), (10.6, 8.6)], SOOT, lo=1, hi=3).o(ol=False)
    s.px([(12, 12), (13, 12), (14, 12), (15, 12), (16, 12), (14, 11), (15, 11), (16, 11), (16, 10), (17, 12), (17, 11), (17, 10)], DULLGOLD, 7).o(ol=False)   # the stair
    s.px([(19, 8)], WHITE, 7).o(ol=False)                                              # the star
    s.px([(18, 8), (20, 8), (19, 7), (19, 9)], DULLGOLD, 6).o(ol=False)
    s.stroke([(12.4, 5.6), (19.6, 5.6)], 1.4, w=0.5)


@fin("rearguard shield", "item_rearguard_shield", None)
def _(s):
    """Silhouette: a round shield with bites out of its rim all the way round, a three-step stair in pale gold.
    Tibia's round shields have whole rims and a boss; ours has no boss, a crest, and a rim hacked to a saw edge."""
    s.ell(16, 16, 13, 13, STEEL, lo=1, hi=6)
    for a in (20, 75, 118, 160, 215, 262, 305, 340):                                    # the notches
        x, y = 16 + 13.4 * math.cos(math.radians(a)), 16 + 13.4 * math.sin(math.radians(a))
        s.cut([(x - 1.4, y - 1.4), (x + 1.4, y - 1.4), (x + 1.4, y + 1.4), (x - 1.4, y + 1.4)])
    s.ell(16, 16, 10.4, 10.4, OAK, lo=1, hi=4).o(tex=0.5, grain=(0, 1), ol=False)       # the oak under the steel rim
    s.ell(16, 16, 9.2, 9.2, IRON, lo=2, hi=6).o(tex=0.35, ol=False)                     # weathered steel face
    s.stroke(oval(16, 16, 11.8, 11.8)[15:24], 1.6, w=0.6)
    s.poly([(9.6, 21), (22.4, 21), (22.4, 9.6), (18.4, 9.6), (18.4, 13.4), (14, 13.4), (14, 17.2), (9.6, 17.2)], DULLGOLD, lo=3, hi=7)
    s.stroke([(10, 20.6), (22, 20.6)], -1.6, w=0.5)
    s.px([(6, 16), (26, 16), (16, 6), (16, 26)], STEEL, 7)                              # rivets
    s.stroke([(8, 24), (12, 20)], -1.4, w=0.5)                                          # an old cut
    s.tone([(22, 23), (23, 22), (10, 11)], -1.3)


@fin("millcross stew pot", "item_millcross_stew_pot", None)
def _(s):
    """Silhouette: a squat round-bellied pot with two ear handles and a wooden spoon standing in it.
    Tibia's bucket and vases are tall; ours is wide, copper, dented, sooty underneath."""
    s.line([(20, 12), (26.4, 2.6)], 1.7, POLE, lo=3, hi=6)                              # the spoon
    s.line([(3.6, 14), (5.6, 17.6)], 1.8, COPPER, lo=1, hi=4)                           # ear handles
    s.line([(28.4, 14), (26.4, 17.6)], 1.8, COPPER, lo=1, hi=4)
    s.ell(16, 19.6, 11, 9, COPPER, lo=1, hi=6)
    s.ell(16, 12.4, 10.4, 3.2, COPPER, lo=4, hi=7)                                      # rim
    s.ell(16, 12.6, 8.6, 2.1, SOOT, lo=0, hi=2).o(ol=False)                             # dark inside
    s.stroke(oval(16, 20, 10, 8)[4:11], -1.8, w=1.6)                                    # soot from the fire
    s.poly([(18, 18), (23, 17), (24, 21), (20, 23)], COPPER, lo=0, hi=2).o(ol=False)    # the dent
    s.stroke([(18, 17.6), (23, 16.6)], 1.6, w=0.5)
    s.px([(8, 16), (9, 15), (8, 17)], WHITE, 6)
    s.px([(20, 12), (21, 12)], POLE, 3)


@fin("empty wasp comb", "item_empty_wasp_comb", None)
def _(s):
    """Silhouette: a torn grey slab of paper cells, every cell an empty dark hole.
    Tibia's honeycomb is a gold dripping block; ours is ash-grey, dry and hollow."""
    s.poly([(5, 9), (11, 4.6), (19, 5.6), (27, 9), (28.4, 17), (24, 20.4), (25, 26), (16, 28.4), (9, 25), (4, 19)], PAPER, lo=2, hi=6).o(tex=0.35)
    cells = [(x + (2 if r % 2 else 0), 8 + r * 3) for r in range(7) for x in range(6, 27, 4)]
    cells = [(x, y) for x, y in cells if (x - 16) ** 2 / 110 + (y - 16.6) ** 2 / 100 < 1 and not (x > 23 and y > 20)]
    s.px([(x + dx, y + dy) for x, y in cells for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1))], CHARCOAL, 1).o(ol=False)
    s.px([(x, y) for x, y in cells], CHARCOAL, 0).o(ol=False)
    s.tone([(x + 2, y + 2) for x, y in cells], 1.2)                                     # each cell's lit lip
    s.px([(24, 21), (25, 22), (26, 21)], PAPER, 3)                                      # a torn flap
    s.stroke(bez((5.6, 9.4), (11, 5), (19, 6)), 1.2, w=0.5)


@fin("mole claw rivet", "item_mole_claw_rivet", None)
def _(s):
    """Silhouette: a hooked iron claw springing from a big domed rivet head.
    Tibia's nail is a straight pin; ours is a crescent, part claw and part smith's work."""
    claw = bez((12, 19), (22, 28), (27, 7), 26)
    s.line(claw, (5.2, 0.9), IRON, lo=2, hi=7)
    s.stroke([(x - 0.9, y - 0.4) for x, y in claw[4:22]], 1.6, w=0.5)                   # the ground edge
    s.stroke([(x + 1.1, y + 0.6) for x, y in claw[2:16]], -1.4, w=0.6)
    s.ell(10.4, 16.4, 6, 6, BRASS, lo=1, hi=7)                                          # rivet head
    s.ell(10.4, 16.4, 3.2, 3.2, BRASS, lo=4, hi=7).o(ol=False)
    s.px([(8, 14), (9, 13)], WHITE, 7)
    s.tone([(13, 20), (12, 21), (14, 19)], -1.6)                                        # hammer marks
    s.tone([(22, 20), (24, 15)], -1.2)


@fin("corwin's lucky float", "item_corwins_lucky_float", None)
def _(s):
    """Silhouette: a fat cork float on its quill, red over white, a curl of line and a hook.
    Tibia has no float; beside its fishing rod ours is round and bright."""
    s.line([(22.4, 3), (8.4, 28.6)], 1.3, POLE, lo=3, hi=6)                             # the quill
    s.line(oval(15.6, 15.6, 8.4, 5.6, -61), 0.1, ASHWHITE)                              # (shape guide, covered below)
    body = oval(15.6, 15.6, 8.6, 5.8, -61, 36)
    s.poly(body, ASHWHITE, lo=2, hi=7)
    s.poly([p for p in body if p[1] - 15.6 < (p[0] - 15.6) * 0.55 + 0.2], MASK, lo=2, hi=7).o(ol=False)    # red top half
    s.stroke([(11.6, 13.6), (19.6, 18)], -1.8, w=0.6)                                   # the painted band
    s.px([(17, 9), (18, 9), (17, 10)], WHITE, 7)
    s.tone([(12, 21), (13, 22), (10, 19)], -1.0)                                        # cork pits
    s.px(path([(8, 28), (5, 27), (3, 24), (4, 21), (6, 20)]), ROPE, 6).o(ol=False)      # line
    s.px([(6, 20), (7, 21), (7, 22), (6, 23), (5, 23)], IRON, 6)                        # hook


@fin("stuffed burrow mole", "item_stuffed_burrow_mole", None)
def _(s):
    """Silhouette: a round mole on a plank, both spade paws thrown up, eyes wide.
    Tibia's stuffed toad squats green on nothing; ours is black velvet, pink-nosed, mounted and startled."""
    s.poly([(3, 24.4), (29, 24.4), (29, 29), (3, 29)], OAK, lo=2, hi=6).o(tex=0.5, grain=(1, 0))        # the plank
    s.stroke([(3.4, 25), (28.6, 25)], 1.4, w=0.5)
    s.poly([(16, 5.6), (21, 8), (24.4, 14), (24.6, 20), (21.6, 24.6), (10.4, 24.6), (7.4, 20), (7.6, 14), (11, 8)], MOLE, lo=1, hi=6).o(tex=0.55, grain=(0, 1))
    for sx in (-1, 1):                                                                   # spade paws flung wide
        s.poly([(16 + sx * 7, 15), (16 + sx * 11.6, 12.6), (16 + sx * 13.4, 16.4), (16 + sx * 11.4, 20), (16 + sx * 7.4, 18.6)], PINK, lo=2, hi=6)
        s.px([(16 + sx * 13 - (sx < 0), 12), (16 + sx * 14 - (sx < 0), 15), (16 + sx * 14 - (sx < 0), 18), (16 + sx * 12 - (sx < 0), 21)], IVORY, 7)   # claws
    s.poly([(13.6, 12.6), (18.4, 12.6), (17.4, 17), (16, 18.6), (14.6, 17)], PINK, lo=3, hi=7)          # the long snout
    s.px([(15, 17), (16, 17)], NEEDLE, 3).o(ol=False)                                   # nose tip
    s.px([(12, 10), (19, 10)], WHITE, 7).o(ol=False)                                    # pin eyes, wide open
    s.px([(12, 9), (19, 9), (11, 10), (20, 10)], MOLE, 7).o(ol=False)
    s.px([(15, 20), (16, 20), (15, 21), (16, 21)], SOOT, 0).o(ol=False)                 # the open mouth
    s.px([(8, 26), (24, 26)], IRON, 6)                                                  # screws


@fin("alpha's grey pelt", "item_alphas_grey_pelt", None)
def _(s):
    """Silhouette: a wolf hide rolled and tied, the white blaze spiralling round the roll, the tail hanging out.
    Tibia's wolf trophy is a head on a plaque and its furs are flat squares; ours is a bound bedroll of grey fur."""
    s.line(bez((23, 21), (30, 24), (27, 30)), (4, 1.4), WOLF, lo=1, hi=5).o(tex=0.6)    # tail
    s.px([(27, 29), (27, 30), (28, 29)], ASHWHITE, 7)
    s.line([(7, 20), (22, 11)], 12.4, WOLF, lo=1, hi=6, thresh=0.5).o(tex=0.7, grain=(1, 1))
    s.line([(10.6, 11), (15.6, 22.4)], 2.6, ASHWHITE, lo=3, hi=7).o(tex=0.4, ol=False)  # the blaze, twice round
    s.line([(19.6, 6.6), (23.6, 16.4)], 2.2, ASHWHITE, lo=3, hi=7).o(tex=0.4, ol=False)
    s.ell(5.6, 20.6, 3.6, 5.6, WOLF, lo=0, hi=3).o(tex=0.3)                             # the roll's end
    s.px(path([(5, 18), (6, 19), (6, 21), (5, 22), (4, 21), (4, 20)]), WOLF, 5).o(ol=False)             # its spiral
    for x, y in ((13, 9.6), (18, 21.6)):                                                # leather ties
        pass
    s.line([(12.6, 9.4), (18.4, 21.4)], 1.3, LEATHER, lo=2, hi=5)
    s.px([(15, 15), (16, 16), (15, 16)], BRASS, 6)                                      # buckle


@fin("sluice keeper's seal", "item_sluice_keepers_seal", None)
def _(s):
    """Silhouette: a stamp seal on its side: a turned handle and a broad bronze face cut with three reeds.
    Tibia's seals are flat discs; ours is a tool with a grip, green in the cuts."""
    s.mute = 0.05
    s.line([(22, 10), (27, 5)], 4.4, DARKWOOD, lo=2, hi=6).o(tex=0.4)                   # turned handle
    s.ell(27.4, 4.6, 2.6, 2.6, DARKWOOD, lo=3, hi=7)
    s.line([(19.4, 12.6), (21.6, 10.4)], 6.4, BRONZE, lo=1, hi=5)                       # collar
    s.poly(oval(13, 19, 10.4, 9.2, -40), BRONZE, lo=1, hi=4)                            # the seal's thick rim
    s.poly(oval(12.4, 19.6, 8.6, 7.6, -40), BRONZE, lo=3, hi=7).o(ol=False)             # its face
    for x0, h in ((8, 5), (12, 8), (16, 5)):                                           # three reeds
        s.px([(x0, 24 - k) for k in range(h)], SOOT, 0).o(ol=False)
        s.px([(x0 + dx, 24 - h - k) for dx in (0, 1) for k in range(4)], SOOT, 0).o(ol=False)          # cattail heads, two wide
    s.px([(7, 25), (8, 25), (9, 25), (10, 25), (11, 25), (12, 25), (13, 25), (14, 25), (15, 25), (16, 25)], LICHEN, 3).o(ol=False)   # waterline
    s.stroke(oval(13, 19, 9.6, 8.4, -40)[14:22], 1.5, w=0.5)
    s.tone([(18, 24), (19, 23), (5, 16)], -1.4)


@fin("strange warm egg", "item_strange_warm_egg", None)
def _(s):
    """Silhouette: a tall egg in a nest of its own light, a crack up the shell with fire behind it.
    Tibia's eggs are plain or spotted; ours is slate-blue, mottled, and lit from inside."""
    s.mute = 0.06
    s.ell(16, 27.4, 9.6, 2.6, FIRE, lo=3, hi=5).o(ol=False)                             # the glow it sits in
    s.poly([(16, 3), (20.4, 6), (23.6, 12), (24.6, 19), (22.6, 25), (16, 28), (9.4, 25), (7.4, 19), (8.4, 12), (11.6, 6)], SHELL, lo=1, hi=6).o(tex=0.3)
    s.tone([(11, 10), (12, 10), (20, 9), (21, 15), (10, 19), (11, 20), (20, 22), (19, 23), (13, 24), (22, 18)], -1.5)   # mottle
    s.tone([(12, 7), (13, 7), (12, 8), (11, 13)], 1.6)
    crack = path([(15, 5), (14, 9), (16, 12), (14, 16), (17, 19), (15, 23), (16, 26)])
    s.px(crack, FIRE, 6).o(ol=False)
    s.px([(15, 12), (17, 12), (15, 19), (16, 19), (13, 16)], FIRE, 4).o(ol=False)       # side cracks
    s.px([(14, 16), (16, 12), (15, 23)], WHITE, 7).o(ol=False)
    s.tone([(x + 1, y) for x, y in crack[::2]], 1.4)                                    # light spilling on the shell
    s.stroke(oval(16, 22, 7, 5)[2:12], 1.0, w=0.8)                                      # warmth low on the shell


@fin("star iron", "item_star_iron", None)
def _(s):
    """Silhouette: a heavy night-black lump with a rim of blue glass where it melted, stars caught in it.
    Tibia's ores are grey rock with flecks of metal; ours is no rock at all, a piece of sky."""
    s.mute = 0.05
    lump = [(7, 12), (12, 6), (19, 5), (26, 9.4), (28.4, 17), (25, 24), (18, 27.6), (9, 26), (4, 20)]
    s.poly(lump, GLASSBLUE, lo=2, hi=7)                                                 # the glassy rim
    s.poly(grow(lump, 0.8, (16.6, 16)), STARIRON, lo=0, hi=5).o(tex=0.3, ol=False)
    s.poly([(12, 9), (18, 8.4), (16, 13), (10, 14)], STARIRON, lo=4, hi=6).o(ol=False)  # a struck facet
    s.px([(13, 17), (20, 12), (22, 19), (16, 22), (10, 20), (18, 16), (14, 11), (23, 15), (12, 23), (19, 23)], WHITE, 7).o(ol=False)   # stars
    s.px([(20, 11), (20, 13), (19, 12), (21, 12), (16, 21), (16, 23), (15, 22), (17, 22)], WHITE, 3).o(ol=False)                        # two bright ones
    s.tone([(7, 14), (6, 18), (25, 11), (26, 21)], 1.6)                                 # glints on the glass
    s.tone([(11, 25), (14, 26), (22, 25)], -1.4)


@fin("oversized bridle", "item_oversized_bridle", None)
def _(s):
    """Silhouette: a brass ring as wide as a shield boss, braided straps as thick as a thumb looping off it.
    Tibia's reins are a thin brown loop; ours is all ring and braid, built for something bigger than a horse."""
    strap = bez((13, 12), (14, 1), (26, 6), 22) + bez((26, 6), (31, 12), (22, 20), 18)[1:]
    s.line(strap, 3.2, LEATHER, lo=2, hi=6)
    s.tone([(int(x), int(y)) for i, (x, y) in enumerate(strap) if i % 3 == 0], -1.8)    # the braid
    s.tone([(int(x), int(y) - 1) for i, (x, y) in enumerate(strap) if i % 3 == 1], 1.2)
    s.line([(18, 21), (28, 28.6)], 2.8, LEATHER, lo=1, hi=5)                            # the rein
    s.tone([(20, 23), (23, 25), (26, 27)], -1.8)
    s.line(oval(12, 19.6, 7.6, 7.6), 2.9, BRASS, lo=1, hi=7)                            # the great ring
    s.stroke(oval(12, 19.6, 8.4, 8.4)[16:24], 1.8, w=0.5)
    s.line(oval(25.6, 6.4, 2.3, 2.3), 1.3, BRASS, lo=3, hi=7)                           # an ordinary ring, for scale
    s.px([(6, 15), (7, 14)], WHITE, 7)
    s.px([(18, 20), (19, 21), (19, 20)], IRON, 6)                                       # the stud that holds the rein


@fin("sea chart", "item_sea_chart", None)
def _(s):
    """Silhouette: a chart half unrolled from a fat scroll, islands and a compass rose in sea-green, a red seal on a tag.
    Tibia's maps are brown squares; ours is pale, green-inked, still mostly rolled."""
    s.poly([(6, 9), (25, 6.4), (28, 24), (10, 28.4)], PAGE, lo=3, hi=7).o(tex=0.2)      # the open half
    s.px([(11, 13), (12, 13), (13, 13), (12, 14), (13, 14), (14, 14), (13, 15), (17, 11), (18, 11), (18, 12),
          (12, 20), (13, 20), (14, 21), (13, 21), (12, 22), (13, 22), (16, 24), (17, 24)], SEAINK, 3).o(ol=False)      # islands
    s.px([(22, 17), (22, 15), (22, 16), (22, 18), (22, 19), (20, 17), (21, 17), (23, 17), (24, 17)], SEAINK, 2).o(ol=False)      # compass rose
    s.px([(21, 16), (23, 16), (21, 18), (23, 18)], SEAINK, 5).o(ol=False)
    s.px(path([(14, 16), (16, 17), (17, 19), (19, 20), (20, 22)])[::2], NEEDLE, 4).o(ol=False)          # a dotted course
    s.line([(4.6, 10.6), (24.6, 4.6)], 5, PAGE, lo=1, hi=6)                             # the rolled half
    s.stroke([(5, 9.4), (24, 3.8)], 1.6, w=0.5)
    s.ell(4.8, 10.6, 1.9, 2.6, PAGE, lo=0, hi=3)
    s.px([(4, 10), (5, 11)], SEAINK, 2).o(ol=False)
    s.px(path([(25, 23), (26, 26)]), ROPE, 5)                                           # the tag's cord
    s.ell(26.4, 27.6, 2.8, 2.8, MASK, lo=2, hi=7)                                       # the smuggler's seal
    s.px([(26, 27)], MASK, 1).o(ol=False)


@fin("agna's wreath", "item_agnas_wreath", None)
def _(s):
    """Silhouette: a ring of wheat ears all leaning the same way round, a blue ribbon's two tails below.
    Tibia's wreaths are leaves and flowers, its wheat a standing bunch; ours is a baker's ring of gold ears."""
    s.mute = 0.06
    s.line(oval(16, 14.6, 9.4, 9.4), 2.4, WHEAT, lo=1, hi=4)                            # the plaited stalks
    for k in range(12):                                                                 # the ears
        a = math.radians(k * 30 + 8)
        x, y = 16 + 10 * math.cos(a), 14.6 + 10 * math.sin(a)
        tx, ty = -math.sin(a), math.cos(a)
        s.line([(x, y), (x + tx * 3.4 + math.cos(a) * 1.4, y + ty * 3.4 + math.sin(a) * 1.4)], (2.6, 1.1), WHEAT, lo=3 + k % 2, hi=7)
    s.tone([(int(16 + 9.4 * math.cos(math.radians(a))), int(14.6 + 9.4 * math.sin(math.radians(a)))) for a in range(0, 360, 24)], -1.6)    # grain
    s.line([(14.6, 24), (10.6, 30)], (2.6, 1.6), RIBBON, lo=2, hi=6)                    # ribbon tails
    s.line([(17.4, 24), (21.4, 30)], (2.6, 1.6), RIBBON, lo=1, hi=5)
    s.ell(16, 23.6, 2.6, 2, RIBBON, lo=3, hi=7)                                         # the knot
    s.px([(16, 23)], WHITE, 6)


@fin("tam's pendant", "item_tams_pendant", None)
def _(s):
    """Silhouette: a long loop of knotted cord, a smooth green pebble hanging in a twist of it.
    Tibia's amulets are gold chains with cut gems; ours is leather and an uncut river stone."""
    cord = bez((13, 19), (2, 8), (15, 2.6), 18) + bez((15, 2.6), (30, 5), (19, 19), 18)[1:]
    s.px(path([(round(x), round(y)) for x, y in cord[::3]] + [(19, 19)]), LEATHER, 5)
    s.tone([(round(x), round(y)) for x, y in cord[2::6]], -1.6)                         # wear on the cord
    s.px([(15, 2), (16, 2), (15, 3), (16, 3)], LEATHER, 3)                              # its knot
    s.poly([(16, 17), (20.6, 18.6), (22, 23.6), (19.6, 28.4), (15.4, 29.4), (11.6, 26.4), (10.6, 21.4), (12.6, 18)], JADE, lo=1, hi=6)
    s.stroke(bez((12.6, 20.6), (13.6, 18.6), (16.6, 18.6)), 2.0, w=0.8)                 # the polish
    s.px([(13, 20), (14, 19)], WHITE, 7)
    s.stroke(bez((14, 27.4), (18, 27.6), (20, 23)), -1.2, w=0.6)                        # a vein in the stone
    s.px(path([(12, 19), (14, 17), (17, 16), (20, 18)]), LEATHER, 4)                    # the twist that holds it
    s.px([(16, 18), (16, 19)], LEATHER, 6)


@fin("lieutenant badge", "item_lieutenant_badge", None)
def _(s):
    """Silhouette: a dagger and a key crossed, cut from one sheet of tin, a pin bar across the back.
    Tibia's medals are discs on ribbons; ours is an openwork cut-out, grey, bent at one corner."""
    s.line([(4, 15.6), (28, 15.6)], 1.6, IRON, lo=1, hi=4)                              # the pin bar behind
    s.line([(7, 26), (22, 8)], (3.4, 1.0), TIN, lo=2, hi=7)                             # dagger blade, point up right
    s.line([(4.6, 21.6), (11.4, 27.4)], 1.9, TIN, lo=2, hi=6)                           # its guard
    s.line([(4.6, 28.4), (7, 25.6)], 2.4, TIN, lo=1, hi=5)                              # grip
    s.line([(25, 26), (12, 10)], 1.9, TIN, lo=2, hi=6)                                  # the key's shank
    s.line(oval(9.6, 7, 3.4, 3.4), 1.7, TIN, lo=3, hi=7)                                # its bow
    s.px([(24, 22), (25, 21), (26, 20), (22, 20), (23, 19), (24, 18)], TIN, 5)          # its teeth
    s.ell(16, 15.6, 2.6, 2.6, TIN, lo=3, hi=7)                                          # the rivet where they cross
    s.px([(15, 15)], WHITE, 7)
    s.tone([(19, 12), (20, 11), (10, 23)], -1.6)                                        # dents
    s.stroke([(21, 9.6), (23.6, 6.6)], -1.2, w=0.5)                                     # the bent tip


BATCHES["floor1"] = ("Floor 1 rewards, quest keepsakes, teasers and the First Climb (Batches RW, FU, FD-C)",
                     ["gate hound pelt", "pass chain link", "vane's broken haft", "vane's signet", "rearguard shield",
                      "millcross stew pot", "empty wasp comb", "mole claw rivet", "corwin's lucky float", "stuffed burrow mole",
                      "alpha's grey pelt", "sluice keeper's seal", "strange warm egg", "star iron", "oversized bridle", "sea chart",
                      "agna's wreath", "tam's pendant", "lieutenant badge"],
                     [24427, "gate hound pelt", 3110, "pass chain link", 3119, "vane's broken haft", 31592, "vane's signet",
                      3421, "rearguard shield", 2873, "millcross stew pot", 5902, "empty wasp comb", 953, "mole claw rivet",
                      3483, "corwin's lucky float", 10294, "stuffed burrow mole", 7394, "alpha's grey pelt", 34163, "sluice keeper's seal",
                      4839, "strange warm egg", 5888, "star iron", 12308, "oversized bridle", 24947, "sea chart",
                      9013, "agna's wreath", 3057, "tam's pendant", 9218, "lieutenant badge"])
BORROWS.update({"gate hound pelt": 24427, "pass chain link": 3110, "vane's broken haft": 3119, "vane's signet": 3039,
                "rearguard shield": 3421, "millcross stew pot": 2873, "empty wasp comb": 2879, "mole claw rivet": 3110,
                "corwin's lucky float": 2875, "stuffed burrow mole": 10294, "alpha's grey pelt": 7394, "sluice keeper's seal": 3039,
                "strange warm egg": 4839, "star iron": 5888, "oversized bridle": 12308, "sea chart": 24947,
                "agna's wreath": 3605, "tam's pendant": 3039, "lieutenant badge": 9218})


# --- Floor 2 trade materials and the roamers' keepsakes (Batch HL7) -----------------------------------------------------
HORN = R((30, 22, 16), (236, 220, 190), (140, 116, 90))
DARKHORN = R((14, 10, 10), (170, 150, 130), (70, 56, 48))
PLUME = R((80, 50, 40), (250, 226, 200), (200, 150, 120))        # the strider's dusty rose-tan
VENOM = R((6, 40, 10), (190, 255, 120), (60, 190, 40))
CHITIN = R((6, 14, 10), (110, 150, 110), (30, 54, 40))
SAND = R((90, 60, 20), (255, 236, 170), (220, 176, 96))
SUN = R((120, 60, 0), (255, 252, 200), (255, 200, 40))
HIDEGREY = R((40, 40, 44), (214, 212, 204), (124, 122, 120))
CORD = R((60, 30, 16), (240, 200, 150), (170, 110, 66))
SASH = R((70, 6, 10), (255, 130, 110), (190, 30, 34))


@fin("strider plume", "item_strider_plume", None)
def _(s):
    """Silhouette: one long plume bowed like a sickle, loose barbs trailing off its back, a dark eye near the tip.
    Tibia's feathers are small and straight; ours is as long as the slot and droops under its own weight."""
    spine = bez((6, 29), (10, 6), (27, 5), 30)
    for i in range(3, 30):                                                              # the vane, one soft mass behind the quill
        x, y = spine[i]
        k = 1.2 + 5.2 * math.sin((i - 3) / 27 * math.pi) ** 0.7
        s.line([(x, y), (x + k * 0.75, y + k * 0.75)], 1.7, PLUME, lo=2, hi=6).o(ol=(i % 2 == 0))
    for i in (9, 15, 21):                                                               # splits in the vane
        x, y = spine[i]
        s.cut([(x + 2.4, y + 2.2), (x + 6, y + 4.8), (x + 6, y + 6)])
    s.stroke([(x + 3.4, y + 3.6) for x, y in spine[6:26]], -1.2, w=0.6)                 # the vane's soft shadow edge
    s.line(spine, (1.1, 1.5), HORN, lo=4, hi=7)                                         # the quill
    s.stroke([(x + 4.4, y + 4.6) for x, y in spine[20:27]], -2.0, w=1.2)               # the dark band near its tip
    s.tone([(13, 19), (16, 15), (20, 12), (10, 24)], -1.2)                              # dust
    s.px([(6, 28), (6, 29), (5, 30)], HORN, 6)                                          # the bare quill


@fin("cutthroat's knife belt", "item_cutthroats_knife_belt", None)
def _(s):
    """Silhouette: a belt coiled once, three sheathed knives standing out of it like teeth, a red sash knotted on.
    Tibia's belts are flat buckled straps; ours bristles."""
    s.line(oval(16, 20, 11.4, 6.4), 3.6, LEATHER, lo=1, hi=5).o(tex=0.3)
    s.stroke(oval(16, 20, 11.4, 6.4)[15:27], 1.4, w=0.5)                                # the belt's top edge
    for x, h in ((9.6, 0), (15.6, 1.4), (21.6, 0)):                                     # three knives in their sheaths
        s.poly([(x - 1.9, 15.6 + h), (x + 1.9, 15.6 + h), (x + 1.3, 24.4 + h), (x, 27 + h), (x - 1.3, 24.4 + h)], DARKWOOD, lo=2, hi=5)
        s.line([(x - 2.6, 15 + h), (x + 2.6, 15 + h)], 1.3, STEEL, lo=4, hi=7)          # guard
        s.line([(x, 14 + h), (x, 8.6 + h)], 2.2, HORN, lo=3, hi=7)                      # bone grip
        s.px([(int(x), int(9 + h))], BRASS, 7)
        s.tone([(int(x), int(11 + h)), (int(x), int(13 + h))], -1.6)
    s.line([(25.4, 17), (29, 24), (27, 29)], (3, 1.6), SASH, lo=2, hi=6)                # the red sash
    s.ell(25.6, 16.6, 1.9, 1.9, SASH, lo=3, hi=7)
    s.px([(4, 19), (5, 18), (4, 20), (5, 21)], BRASS, 6)                                # buckle


@fin("blight stinger", "item_blight_stinger", None)
def _(s):
    """Silhouette: a barbed black needle with its poison sac still on, one bright drop hanging from the point.
    Tibia's scorpion tail is a jointed brown curl; ours is straight, green-black and wet."""
    s.mute = 0.05
    needle = bez((10, 9), (22, 12), (26, 27), 24)
    s.line(needle, (5.4, 0.8), CHITIN, lo=1, hi=6)
    s.ell(9, 8.6, 5.6, 4.9, CHITIN, lo=1, hi=5)                                         # the poison sac, black with a green window
    s.ell(8.6, 8.4, 2.6, 2.1, VENOM, lo=2, hi=6).o(ol=False)
    s.px([(8, 7)], WHITE, 7)
    s.stroke([(x + 0.9, y - 0.9) for x, y in needle[3:20]], 1.8, w=0.45)                # the wet edge
    for i in (8, 12, 16):                                                               # barbs
        x, y = needle[i]
        s.px([(round(x - 2), round(y + 1)), (round(x - 3), round(y))], CHITIN, 3)
    s.px([(26, 28), (26, 29), (27, 29), (26, 30), (27, 30)], VENOM, 6)                  # the drop
    s.px([(26, 29)], WHITE, 7)
    s.px([(15, 11), (19, 14), (22, 19)], VENOM, 6).o(ol=False)                          # poison running down the needle


@fin("stonehide plate", "item_stonehide_plate", None)
def _(s):
    """Silhouette: a thick six-sided slab with a ragged fringe of hide still hanging under it.
    Tibia's shells and furs are round and soft; ours is a paving stone that grew on an animal."""
    top = [(2.6, 15), (11, 8.4), (25, 8), (29.4, 14.6), (21, 21.6), (7, 21)]
    s.poly([(8.6, 23), (12, 29.6), (14, 25.4), (16.6, 30), (19.6, 25)], LEATHER, lo=1, hi=4).o(tex=0.4)          # a rag of hide still on its underside
    s.poly([(x, y + 4.2) for x, y in top], HIDEGREY, lo=0, hi=3)                        # the slab's thickness
    s.poly(top, HIDEGREY, lo=3, hi=7).o(tex=0.45)                                       # its top, a six-sided scute
    s.stroke([(5, 15), (16, 13), (27, 14.4)], 1.6, w=0.7)                             # the ridge down its middle
    s.stroke([(5.6, 16.2), (16, 14.4), (27, 15.6)], -1.3, w=0.6)
    s.px(path([(13, 9), (14, 11), (16, 13)]), HIDEGREY, 1).o(ol=False)                  # cracks like dry mud
    s.px(path([(16, 15), (15, 18), (18, 20)]), HIDEGREY, 1).o(ol=False)
    s.px(path([(22, 14), (24, 18)]), HIDEGREY, 1).o(ol=False)
    s.px(path([(10, 15), (9, 19)]), HIDEGREY, 1).o(ol=False)
    s.px([(9, 13), (21, 18), (19, 10), (12, 19)], LICHEN, 4).o(ol=False)                # lichen
    s.stroke([(11.4, 9), (24.6, 8.6)], 1.4, w=0.5)


@fin("wyrmling scale", "item_wyrmling_scale", None)
def _(s):
    """Silhouette: a long kite-shaped scale with a raised keel, sand-coloured and dull.
    Tibia's dragon scales are round, glossy and red or green; ours is matt, ridged and the colour of the mesa."""
    s.poly([(16, 2.6), (24.6, 12), (22, 24), (16, 29.6), (10, 24), (7.4, 12)], SAND, lo=1, hi=6).o(tex=0.3)
    s.poly([(16, 2.6), (24.6, 12), (22, 24), (16, 29.6)], SAND, lo=0, hi=3).o(tex=0.3, ol=False)               # the shadow side of the keel
    s.px(bres((16, 4), (16, 28)), SAND, 7).o(ol=False)                                  # the keel
    for y in (9, 13, 17, 21):                                                           # growth lines
        s.px(path([(16 - (25 - y) // 3 - 2, y + 2), (13, y), (16, y - 2)]), SAND, 2).o(ol=False)
        s.px(path([(16, y - 2), (19, y), (16 + (25 - y) // 3 + 2, y + 2)]), SAND, 0).o(ol=False)
    s.px([(15, 28), (16, 29), (17, 28)], DARKHORN, 3)                                   # the root it tore from
    s.px([(11, 11), (12, 10)], WHITE, 5)


@fin("hornguard's helm horn", "item_hornguards_helm_horn", None)
def _(s):
    """Silhouette: a short straight horn standing on its own riveted helm plate, a bronze cap on the tip.
    Tibia's horns are loose and curved; ours was plainly cut off a helmet."""
    horn = bez((8, 24), (12, 8), (28, 4), 26)
    s.poly([(2.6, 21), (8, 17.6), (14.6, 24), (12.6, 30), (8.6, 28), (5, 30), (3, 26)], BRONZE, lo=0, hi=4).o(tex=0.3)   # the torn strip of helm it stood on
    s.px([(5, 23), (11, 27), (6, 27)], BRASS, 7)                                        # rivets
    s.line(horn, (8.8, 1.2), HORN, lo=2, hi=7).o(tex=0.3, grain=(1, -1))
    s.stroke([(x - 1.8, y - 1.4) for x, y in horn[4:18]], 1.3, w=0.6)
    for i in (5, 9, 13):                                                                # horn rings
        x, y = horn[i]
        s.stroke([(x - 3, y - 2.4), (x + 3, y + 2.4)], -1.3, w=0.5)
    s.line(horn[:4], 9.6, BRASS, lo=1, hi=6)                                            # the riveted socket
    s.px([(7, 20), (10, 23), (12, 20)], WHITE, 6)
    s.stroke([(5.4, 19), (12.6, 25.4)], -1.6, w=0.5)
    s.line(horn[19:], (3.6, 1.0), BRONZE, lo=3, hi=7)                                   # the bronze cap on the tip
    s.px([(25, 5)], WHITE, 7)


@fin("slinger's woven cord", "item_slingers_woven_cord", None)
def _(s):
    """Silhouette: a sling laid in a loose S: a diamond cradle in the middle, a finger loop at one end, a knot at the other.
    Tibia's ropes are coils; ours is two braided cords and a woven pocket with a stone still in it."""
    a = bez((5, 6), (2, 16), (13, 15), 16)
    b = bez((19, 17), (30, 16), (26, 27), 16)
    for c in (a, b):
        s.px(thick(path([(round(x), round(y)) for x, y in c[::2]] + [(round(c[-1][0]), round(c[-1][1]))]), 2), CORD, 5)
        s.tone([(round(x), round(y)) for x, y in c[1::3]], -1.8)                        # the braid
    s.line(oval(6.4, 5, 2.4, 2.4), 1.3, CORD, lo=3, hi=7)                               # finger loop
    s.poly([(11, 15.6), (16, 11.6), (21, 16.4), (16, 20.4)], CORD, lo=2, hi=6).o(tex=0.6)        # the woven cradle
    s.px([(14, 15), (16, 14), (18, 16), (16, 18), (15, 17), (17, 15)], CORD, 1).o(ol=False)      # its weave
    s.ell(16, 16, 2.1, 1.9, STONE, lo=3, hi=7)                                          # a sling stone
    s.px([(25, 27), (26, 28), (27, 27), (26, 29), (25, 29)], CORD, 3)                   # the release knot
    s.px([(27, 30), (24, 30)], CORD, 6)


@fin("brute horn", "item_brute_horn", None)
def _(s):
    """Silhouette: a horn as thick as an arm, a deep bow from a torn root to a blunt chipped point.
    Tibia's horns are slim pale crescents; ours is dark, split and heavy enough to be a club."""
    horn = bez((7, 26), (10, 4), (27, 6), 30)
    s.line(horn, (10.4, 1.0), DARKHORN, lo=1, hi=6).o(tex=0.45, grain=(1, -1))
    s.stroke([(x - 2.4, y - 1.2) for x, y in horn[4:24]], 1.5, w=0.7)                   # the lit back of the curve
    for i in (5, 9, 13, 17):                                                            # growth rings
        x, y = horn[i]
        s.stroke([(x - 3.6, y + 0.4), (x + 3.6, y + 2.4)], -1.4, w=0.5)
    s.px([(26, 6), (27, 6)], HORN, 6)                                                  # the worn point
    s.cut([(13, 12), (15.6, 10.4), (16, 13)])                                           # a chip out of the inside
    s.px([(14, 13), (15, 13)], HORN, 5)
    s.ell(7, 26.4, 4.9, 3.1, HORN, lo=1, hi=5)                                          # the torn root
    s.ell(7, 26.4, 2.6, 1.5, DARKHORN, lo=0, hi=1).o(ol=False)
    s.px(path([(17, 8), (20, 9), (23, 8)]), DARKHORN, 0).o(ol=False)                    # a split


@fin("aurochs crown horn", "item_aurochs_crown_horn", None)
def _(s):
    """Silhouette: a tall horn standing point-up in an easy S, gold from the tip to a crown band of points and red stones.
    Tibia's horns are bare; ours is regalia, the Crowned Aurochs' own."""
    s.mute = 0.05
    horn = bez((12, 28), (9, 14), (17, 12), 16) + bez((17, 12), (24, 10), (22, 2), 14)[1:]
    s.line(horn, (8.4, 1.2), HORN, lo=2, hi=7).o(tex=0.25)
    s.line(horn[17:], (3.6, 1.2), GOLD, lo=3, hi=7)                                     # the gilded upper half
    s.stroke([(x - 1.6, y - 0.4) for x, y in horn[3:15]], 1.4, w=0.6)
    for i in (4, 8):                                                                    # rings on the bare horn
        x, y = horn[i]
        s.stroke([(x - 3.6, y), (x + 3.6, y + 0.6)], -1.2, w=0.5)
    s.poly([(7.4, 23), (17.6, 23), (17, 19), (15.4, 21), (14, 18), (12.4, 21), (11, 18), (9.6, 21), (8, 19)], GOLD, lo=3, hi=7)   # the crown band
    s.px([(11, 22), (14, 22)], RUBY, 5).o(ol=False)
    s.px([(8, 22), (17, 22)], RUBY, 3).o(ol=False)
    s.px([(11, 19), (14, 19)], WHITE, 7)
    s.ell(12.4, 28.6, 4.6, 2.2, HORN, lo=1, hi=4)                                       # the cut base
    s.px([(22, 3), (21, 5)], WHITE, 7).o(ol=False)


@fin("sunscale shard", "item_sunscale_shard", None)
def _(s):
    """Silhouette: a broken wedge of scale with a clean snapped edge, gold with a white-hot rim.
    Tibia's scales are whole; ours is a fragment, and brighter than any of them."""
    s.mute = 0.03
    s.poly([(6, 9), (17, 4), (27, 9.6), (22, 15), (24.6, 20), (15, 27.6), (11, 19), (13, 14)], SUN, lo=1, hi=6)
    s.poly([(6, 9), (17, 4), (27, 9.6), (22, 15), (16.6, 11)], SUN, lo=5, hi=7).o(ol=False)                    # the lit outer curve
    s.px(path([(22, 15), (24, 20), (15, 27)]), WHITE, 5).o(ol=False)                    # the snapped edge
    s.px(path([(8, 10), (16, 12), (21, 15)]), SUN, 2).o(ol=False)                       # a growth line
    s.px(path([(12, 17), (17, 18), (22, 21)]), SUN, 1).o(ol=False)
    s.px([(11, 7), (12, 6), (18, 6)], WHITE, 7)
    s.px([(27, 16), (9, 25), (4, 15)], SUN, 6).o(ol=False)                              # sparks


@fin("sunscale's golden scale", "item_sunscales_golden_scale", None)
def _(s):
    """Silhouette: one great round scale like a small sun, ribs fanning from its root, light leaving its edge.
    Tibia's dragon scales are thumb-sized and dull; ours fills the slot and shines by itself."""
    s.mute = 0.03
    scale = [(16, 30)] + [(16 + 12 * math.cos(math.radians(a)) * (1 if a < 340 or a > 20 else 1), 13.6 + 11 * math.sin(math.radians(a))) for a in range(140, 401, 10)]
    s.poly(scale, SUN, lo=1, hi=6)
    s.poly([(16, 26)] + [(16 + 9 * math.cos(math.radians(a)), 13 + 8 * math.sin(math.radians(a))) for a in range(150, 391, 12)], SUN, lo=4, hi=7).o(ol=False)   # the raised middle
    s.poly([(16, 22)] + [(16 + 5 * math.cos(math.radians(a)), 12 + 4.4 * math.sin(math.radians(a))) for a in range(150, 391, 15)], SUN, lo=6, hi=7).o(ol=False)  # its white-gold heart
    s.px(bres((16, 6), (16, 28)), SUN, 3).o(ol=False)                                   # the keel
    s.px(bres((17, 6), (17, 27)), WHITE, 6).o(ol=False)
    s.stroke([(16 + 11 * math.cos(math.radians(a)), 13.6 + 10 * math.sin(math.radians(a))) for a in range(20, 140, 10)], -1.6, w=0.7)    # the heavy lower rim
    s.px([(9, 8), (10, 7), (10, 8)], WHITE, 7)
    s.px([(15, 29), (16, 30), (17, 29)], DARKHORN, 3)                                   # the root
    s.px([(3, 6), (29, 5), (30, 22), (2, 20), (16, 0)], SUN, 6).o(ol=False)             # its light
    s.px([(4, 6), (3, 7), (28, 5)], SUN, 4).o(ol=False)


BATCHES["floor2"] = ("Floor 2 trade materials and the roamers' keepsakes (Batch HL7)",
                     ["strider plume", "cutthroat's knife belt", "blight stinger", "stonehide plate", "wyrmling scale",
                      "hornguard's helm horn", "slinger's woven cord", "brute horn", "aurochs crown horn", "sunscale shard",
                      "sunscale's golden scale"],
                     [11684, "strider plume", 17846, "cutthroat's knife belt", 9651, "blight stinger", 10452, "stonehide plate",
                      9665, "wyrmling scale", 15827, "hornguard's helm horn", 11492, "slinger's woven cord", 10321, "brute horn",
                      19359, "aurochs crown horn", 11550, "sunscale shard", 5920, "sunscale's golden scale", 12312, 5882])
BORROWS.update({"strider plume": 11684, "cutthroat's knife belt": 17846, "blight stinger": 9651, "stonehide plate": 10452,
                "wyrmling scale": 9665, "hornguard's helm horn": 15827, "slinger's woven cord": 11448, "brute horn": 10321,
                "aurochs crown horn": 19359, "sunscale shard": 11550, "sunscale's golden scale": 5920})


# --- the last two of ours: the roll-call wisp (Batch 14, the Arbiter's) and the Spire token (Batch SH1) ----------------
WISP = R((30, 70, 130), (255, 255, 255), (160, 216, 255))


@fin("roll-call wisp", "item_roll_call_wisp", None)
def _(s):
    """Silhouette: a mote of pale light with two trailing tails, a tiny ruled page floating inside it.
    Tibia's life crystal is a hard faceted gem; ours has no edge at all, only light thinning out."""
    s.mute = 0.02
    halo = [(x, y) for x in range(4, 29) for y in range(2, 25) if 49 < (x - 16) ** 2 + (y - 13) ** 2 <= 100 and (x + y) % 2 == 0]
    s.px(halo, WISP, 3).o(ol=False)
    s.px([(x, y) for x, y in halo if (x - 16) ** 2 + (y - 13) ** 2 <= 72 or (x * 3 + y) % 4 == 0], WISP, 4).o(ol=False)
    s.ell(16, 13, 7.4, 7.4, WISP, lo=4, hi=6).o(ol=False)
    s.ell(16, 13, 5, 5, WISP, lo=6, hi=7).o(ol=False)
    s.px([(x, y) for x in range(14, 19) for y in range(10, 17)], WHITE, 7).o(ol=False)                  # the ledger page
    s.px([(x, y) for x in range(15, 18) for y in (11, 13, 15)], WISP, 2).o(ol=False)                    # its ruled lines
    s.px([(18, 10)], WISP, 4).o(ol=False)                                                               # a turned corner
    s.px(path([(13, 21), (12, 24), (14, 27), (13, 30)]), WISP, 5).o(ol=False)                           # tails
    s.px(path([(19, 21), (20, 24), (19, 27)]), WISP, 4).o(ol=False)
    s.px([(16, 22), (16, 24)], WISP, 6).o(ol=False)
    s.px([(5, 5), (27, 8), (25, 22)], WHITE, 6).o(ol=False)                                             # sparks


@fin("spire token", "item_spire_token", None)
def _(s):
    """Silhouette: an eight-sided wafer of pale stone, the Spire in gold on it, a red ribbon sealed across one corner.
    Tibia's coins and tokens are round metal; ours is cut stone with a ribbon on it."""
    s.mute = 0.06
    w = [(11, 3), (21, 3), (27, 9), (27, 19), (21, 25), (11, 25), (5, 19), (5, 9)]
    s.poly([(x, y + 2.6) for x, y in w], STONE, lo=1, hi=3)                             # the wafer's edge
    s.poly(w, IVORY, lo=3, hi=7).o(tex=0.2)
    s.poly(grow(w, 0.8, (16, 14)), IVORY, lo=5, hi=7).o(ol=False)                       # a cut border
    s.px([(16, y) for y in range(6, 21)] + [(15, y) for y in range(10, 21)] + [(17, y) for y in range(10, 21)]
         + [(14, y) for y in range(15, 21)] + [(18, y) for y in range(15, 21)] + [(13, 20), (19, 20), (12, 21), (13, 21), (14, 21), (15, 21), (16, 21), (17, 21), (18, 21), (19, 21), (20, 21)], GOLD, 5).o(ol=False)   # the Spire, stepped
    s.px([(16, y) for y in range(6, 20)], GOLD, 7).o(ol=False)
    s.px([(17, y) for y in range(12, 21, 3)] + [(18, 17)], GOLD, 2).o(ol=False)
    s.line([(19, 28.6), (29, 18.6)], 3, MASK, lo=2, hi=6)                               # the ribbon
    s.line([(25, 26), (28, 30)], (2.4, 1.2), MASK, lo=1, hi=4)                          # its loose end
    s.ell(24, 23.6, 2.9, 2.9, MASK, lo=3, hi=7)                                         # the wax on it
    s.px([(23, 23)], WHITE, 7)


BATCHES["extras"] = ("The roll-call wisp and the Spire token (Batches 14 and SH1)", ["roll-call wisp", "spire token"],
                     [3061, "roll-call wisp", 6498, "spire token", 3031, 22516])
BORROWS.update({"roll-call wisp": 3061, "spire token": 6498})


# --- Batch 14's two sent back by the lead (2026-12-23): redrawn by hand in place of the Blender renders ----------------
DARKIRON = R((10, 12, 18), (150, 160, 178), (52, 58, 72))
BOOT = R((40, 22, 10), (226, 170, 110), (140, 88, 48))
CUFF = R((24, 40, 60), (190, 214, 232), (90, 124, 156))


@fin("warden's signet", "item_wardens_signet", None)
def _(s):
    """Silhouette: a heavy dark ring under a big SQUARE face, one pale key on it with a blue stone for its bow.
    Tibia's rings are thin gold hoops with round stones; ours is iron, square and carries a device."""
    s.line(oval(16, 20, 9.4, 8), 3.0, DARKIRON, lo=2, hi=7)                             # a wide band, lit like metal
    s.stroke(oval(16, 20, 10.6, 9.2)[14:22], 1.8, w=0.6)
    s.stroke(oval(16, 20, 8, 6.6)[2:10], -1.6, w=0.6)
    s.tone([(7, 19), (8, 24), (24, 24), (25, 19)], -1.4)                                # wear on the band
    s.poly([(11, 5), (21, 5), (22, 6), (22, 14), (21, 15), (11, 15), (10, 14), (10, 6)], DARKIRON, lo=4, hi=7)   # the square face, small enough to sit ON the band
    s.poly([(12, 7), (20, 7), (20, 13), (12, 13)], DARKIRON, lo=1, hi=3).o(ol=False)
    s.px(bres((15, 9), (19, 12)), WHITE, 7).o(ol=False)                                 # the key's shank
    s.px([(18, 12), (17, 12), (19, 11)], WHITE, 6).o(ol=False)                          # its teeth
    s.px([(12, 7), (13, 7), (14, 7), (12, 8), (14, 8), (12, 9), (13, 9), (14, 9)], WHITE, 6).o(ol=False)        # its bow
    s.px([(13, 8)], GLASSBLUE, 5).o(ol=False)                                           # the blue stone in the bow
    s.stroke([(11.4, 5.6), (20.6, 5.6)], 1.6, w=0.5)


def boot(s, dx, dy, d):
    s.poly([(11 + dx, 7 + dy), (18 + dx, 7 + dy), (18.6 + dx, 17 + dy), (25 + dx, 19.6 + dy), (26.6 + dx, 24 + dy),
            (25.6 + dx, 26.6 + dy), (11 + dx, 26.6 + dy), (10.4 + dx, 16 + dy)], BOOT, lo=2 - d, hi=6 - d)
    s.poly([(10.4 + dx, 5.6 + dy), (18.6 + dx, 5.6 + dy), (18.6 + dx, 9.6 + dy), (10.4 + dx, 9.6 + dy)], CUFF, lo=3 - d, hi=7 - d)   # the waterproofed cuff
    s.poly([(10.6 + dx, 24.4 + dy), (26.4 + dx, 24.4 + dy), (25.6 + dx, 26.8 + dy), (10.8 + dx, 26.8 + dy)], DARKWOOD, lo=0, hi=2).o(ol=False)   # the wet band at the sole
    s.stroke([(12 + dx, 11 + dy), (12.4 + dx, 22 + dy)], 1.2, w=0.6)                    # the sheen down the shaft
    s.stroke([(15 + dx, 18.6 + dy), (18.6 + dx, 17.6 + dy)], -1.4, w=0.5)               # the ankle crease
    s.px([(17 + dx, 19 + dy), (18 + dx, 19 + dy), (17 + dx, 20 + dy), (18 + dx, 20 + dy)], BRASS, 6)     # the millwheel buckle
    s.px([(17 + dx, 19 + dy)], WHITE, 7)


@fin("millrace boots", "item_millrace_boots", None)
def _(s):
    """Silhouette: two boots in step, seen from the side, a pale blue cuff on each and a dark wet band at the sole.
    Tibia's leather boots stand side by side from the front, all brown; ours walk, and are two-coloured."""
    boot(s, -6, -3, 1)
    boot(s, 2, 2, 0)
    s.px([(4, 29), (9, 30), (27, 30)], CUFF, 6).o(ol=False)                             # drops of the mill stream


BATCHES["batch14fix"] = ("Batch 14's Warden's signet and Millrace boots, redrawn by hand", ["warden's signet", "millrace boots"],
                         [3063, "warden's signet", 31592, 3552, "millrace boots", 3079])
BORROWS.update({"warden's signet": 3063, "millrace boots": 3552})


# --- Floor 2's class weapons, class armour and the keepsakes still on Tibia pictures (2026-12-23) ----------------------
MESA = R((70, 20, 10), (250, 176, 124), (186, 86, 50))            # the red rock of the Highlands' mesas
TURQ = R((0, 50, 60), (176, 250, 240), (30, 172, 170))
TAWNY = R((70, 40, 10), (250, 216, 150), (204, 142, 70))          # the ridge cat's coat
DUST = R((104, 80, 50), (252, 242, 212), (216, 190, 140))
BOLT = R((30, 60, 170), (255, 255, 255), (150, 214, 255))
GRASS = R((20, 50, 10), (204, 240, 130), (92, 152, 50))
FLEECE = R((90, 80, 70), (252, 248, 236), (196, 186, 170))
FADEDRED = R((60, 20, 26), (220, 150, 140), (150, 66, 66))
FADEDBLUE = R((24, 30, 60), (160, 176, 214), (74, 90, 140))
GOLDGLASS = R((110, 60, 0), (255, 250, 190), (250, 190, 50))


@fin("highland edge", "item_highland_edge", None)
def _(s):
    """Silhouette: a long broad blade cut off at a slant (no point), a horn guard curling forward like a grazer's.
    Tibia's swords taper to a point with a straight crossguard; ours is a cleaver-sword with horns."""
    s.poly([(11.4, 17.4), (24.4, 2.4), (29.6, 2.4), (29.6, 7), (15.6, 21.6)], STEEL, lo=2, hi=7)    # the blade, slant tip
    s.stroke([(14.4, 18.4), (28.2, 4.4)], -1.8, w=0.8)                                   # the fuller
    s.stroke([(12.4, 16.8), (24.8, 3.2)], 1.8, w=0.6)                                    # the lit back edge
    s.px([(28, 3), (29, 3), (29, 4)], WHITE, 7)
    s.line(bez((6.4, 13), (7.6, 19.4), (13, 20), 10), (1.0, 3.0), HORN, lo=3, hi=7)      # horn guard, upper curl
    s.line(bez((19.4, 26), (13.6, 25), (13.4, 20), 10), (1.0, 3.0), HORN, lo=2, hi=6)    # horn guard, lower curl
    s.px([(6, 13), (19, 26)], DARKHORN, 1)
    s.line([(12.4, 21.4), (7, 27)], 2.8, LEATHER, lo=1, hi=5)                            # the grip
    for k in range(2):
        s.stroke([(9.6 - 2 * k, 22.2 + 2 * k), (11.6 - 2 * k, 24.2 + 2 * k)], -1.6, w=0.5)
    s.ell(5.6, 28.2, 2.2, 2.2, BRONZE, lo=2, hi=7)                                       # the pommel
    s.px([(5, 27)], WHITE, 6)


@fin("hornbreaker axe", "item_hornbreaker_axe", None)
def _(s):
    """Silhouette: a single heavy bit like a quarter moon, and behind it a real horn tip for a back spike.
    Tibia's axes are symmetric or plain; ours is a hook of steel with a horn on its back."""
    s.line([(5, 28), (21.6, 8.4)], 2.6, DARKWOOD, lo=1, hi=5)                            # the haft
    s.stroke([(5.6, 26.4), (20, 9.4)], 1.2, w=0.5)
    s.line(bez((20.4, 9.4), (14, 6), (10.4, 9), 10), (3.4, 0.8), HORN, lo=2, hi=7)        # the horn back spike
    s.poly([(19, 6.6), (24, 2.4), (30, 4.4), (30.4, 12), (27, 18), (23.6, 13), (21.6, 11)], STEEL, lo=2, hi=7)   # the bit
    s.cut([(24.4, 3.6), (27, 7.4), (25, 12), (22, 9)])                                   # hollow of the moon
    s.poly([(22, 9), (24.4, 4.4), (26.4, 7.4), (24.8, 11.4)], STEEL, lo=1, hi=4)
    s.stroke([(29.4, 5), (29.6, 11.6), (27, 16.6)], 2.0, w=0.7)                          # the honed edge
    s.px([(29, 5), (30, 8)], WHITE, 7)
    s.line([(19.4, 11), (21.6, 8.4)], 3.6, BRONZE, lo=2, hi=6)                           # the socket band
    s.line([(7.4, 25.2), (9.6, 22.6)], 3.2, CORD, lo=2, hi=6)                            # cord at the hand
    s.px([(4, 28), (5, 29)], BRONZE, 5)


@fin("mesa warhammer", "item_mesa_warhammer", None)
def _(s):
    """Silhouette: a square block of banded red rock on a haft, bound in bronze, one corner knocked off.
    Tibia's hammers are iron; ours is a piece of the mesa itself."""
    s.line([(5, 28), (19, 12)], 2.6, DARKWOOD, lo=1, hi=5)
    s.stroke([(5.6, 26.4), (18, 12.6)], 1.2, w=0.5)
    s.poly([(13, 8.6), (20.6, 2.4), (29.6, 9.6), (28.6, 13.4), (22, 19), (13.4, 12.4)], MESA, lo=2, hi=7).o(tex=0.35, grain=(1, 1))
    s.stroke([(13.4, 10.6), (21.4, 17), (29, 11.4)], -1.8, w=0.8)                        # the dark underside
    s.stroke([(16, 6.6), (24.6, 13.6)], 1.4, w=0.5)                                      # a pale band in the rock
    s.stroke([(18.4, 4.6), (27, 11.6)], -1.2, w=0.5)                                     # a dark band
    s.cut([(27.6, 7.4), (30.4, 8.4), (30, 11)])                                          # the knocked corner
    s.line([(15.4, 13.6), (22.4, 7.6)], 1.6, BRONZE, lo=3, hi=7)                         # the binding strap
    s.px([(18, 10), (19, 10)], TURQ, 6)                                                  # a turquoise stud
    s.px([(18, 10)], WHITE, 7)
    s.line([(7.4, 25.2), (9.6, 22.6)], 3.2, LEATHER, lo=2, hi=6)


def bow(s, limb, lo, hi, w=(1.4, 3.0, 1.4)):
    top, ctrl, bot = (26.6, 3.6), (5.6, 5.6), (5.6, 27.6)
    pts = bez(top, ctrl, bot, 30)
    s.line([top, bot], 0.8, PAGE, lo=3, hi=6)                                            # the string
    s.line(pts[:16], (w[0], w[1]), limb, lo=lo, hi=hi)
    s.line(pts[15:], (w[1], w[2]), limb, lo=lo, hi=hi)
    return pts


@fin("ridgecat longbow", "item_ridgecat_longbow", None)
def _(s):
    """Silhouette: a tall tawny bow, spotted like the ridge cat, each tip a hooked claw, a ruff of fur at the grip.
    Tibia's bow is plain brown wood; ours wears a cat's coat and claws."""
    pts = bow(s, TAWNY, 1, 6, w=(1.8, 3.4, 1.8))
    s.stroke([(x + 1.0, y + 1.0) for x, y in pts[3:27]], -1.6, w=0.7)
    for i in (4, 7, 10, 20, 23, 26):                                                     # the spots
        x, y = pts[i]
        s.px([(round(x), round(y)), (round(x) - 1, round(y))], DARKHORN, 0).o(ol=False)
    s.line(bez((26.6, 3.6), (30.4, 1.6), (30, 7), 6), (2.0, 0.6), HORN, lo=4, hi=7)       # the claws
    s.line(bez((5.6, 27.6), (3.6, 31.4), (9, 30.6), 6), (2.0, 0.6), HORN, lo=4, hi=7)
    x, y = pts[15]
    s.ell(x + 0.6, y + 0.6, 3.0, 3.0, SOOT, lo=3, hi=6).o(tex=0.7, grain=(1, 1))          # the dark fur ruff
    s.px([(round(x), round(y) - 1), (round(x) - 1, round(y))], FLEECE, 6)


@fin("mesa recurve", "item_mesa_recurve", None)
def _(s):
    """Silhouette: a short bow whose tips curl hard away from the archer, red wood banded in sand and turquoise.
    Tibia has no recurve of this shape; the bands are the mesa's own layers."""
    s.line([(27, 7), (8.6, 26)], 0.8, PAGE, lo=3, hi=6)
    body = bez((24.6, 5.4), (9, 8), (7, 23.6), 24)
    s.line(body, (1.8, 3.2), MESA, lo=2, hi=7)
    s.line(body[12:], (3.2, 1.8), MESA, lo=2, hi=7)
    s.line(bez((24.6, 5.4), (27.6, 2), (29.6, 5.4), 8) + [(27, 7)], (1.8, 1.0), MESA, lo=2, hi=7)      # the curled tips
    s.line(bez((7, 23.6), (3.4, 26.6), (6.4, 29), 8) + [(8.6, 26)], (1.8, 1.0), MESA, lo=2, hi=7)
    for i, rmp in ((5, SAND), (8, TURQ), (16, TURQ), (19, SAND)):                        # the bands
        x, y = body[i]
        s.line([(x - 1.2, y - 1.2), (x + 1.4, y + 1.4)], 1.4, rmp, lo=4, hi=7).o(ol=False)
    x, y = body[12]
    s.line([(x - 1.4, y + 1.6), (x + 1.8, y - 1.4)], 3.6, LEATHER, lo=1, hi=5)            # the grip
    s.px([(29, 5), (6, 28)], WHITE, 6)


@fin("strider arbalest", "item_strider_arbalest", None)
def _(s):
    """Silhouette: a crossbow with a dark stock and pale bone limbs swept far back, its rose plume flying from the butt.
    Tibia's crossbows are squat brown wood; ours is long-limbed, two-coloured and feathered."""
    s.line(bez((23.6, 8.4), (13, 4.4), (7, 9.6), 12), (3.2, 1.2), HORN, lo=3, hi=7)       # the limbs, bone
    s.line(bez((23.6, 8.4), (27.6, 19), (22.4, 25), 12), (3.2, 1.2), HORN, lo=2, hi=6)
    s.line([(7, 9.6), (14.6, 17.4), (22.4, 25)], 0.9, PAGE, lo=4, hi=7)                   # the string, drawn back
    s.line([(7.4, 24.6), (23.6, 8.4)], 3.4, DARKWOOD, lo=1, hi=5)                         # the stock
    s.stroke([(8, 23), (22.6, 8.4)], 1.6, w=0.6)
    s.line([(16, 16), (21, 11)], 1.0, STEEL, lo=5, hi=7).o(ol=False)                      # the bolt in its groove
    s.px([(22, 10), (23, 9)], STEEL, 7).o(ol=False)
    s.ell(24.4, 7.6, 2.2, 2.2, BRONZE, lo=2, hi=7)                                        # the nose cap
    s.line(bez((7.6, 25), (1.6, 24), (2, 16.6), 10), (3.6, 1.0), PLUME, lo=2, hi=7)       # the plume
    s.line(bez((8.4, 26.4), (6.4, 31), (12.6, 30.4), 8), (3.0, 0.8), SASH, lo=2, hi=6)    # a second, red feather
    s.stroke(bez((6.6, 24), (3, 22.6), (2.6, 18), 8), 1.6, w=0.5)
    s.line([(6.6, 25.6), (9.2, 23)], 3.8, BRONZE, lo=2, hi=6)                             # the butt band
    s.px([(24, 7)], WHITE, 7)


@fin("wand of dust storms", "item_wand_of_dust_storms", None)
def _(s):
    """Silhouette: a dark wand tipped with a sand-gold bead, and two open curls of blowing dust hooking round the tip,
    one over and one under. Tibia's wands end in a gem or a claw; ours has the wind caught on it."""
    s.mute = 0.06
    s.line([(5, 28.4), (18.6, 14.4)], (2.8, 2.0), DARKWOOD, lo=1, hi=5)
    s.stroke([(5.6, 26.8), (17.8, 14.6)], 1.3, w=0.5)
    s.line([(6.6, 27.2), (8.8, 24.8)], 3.4, BRONZE, lo=2, hi=6)
    s.line([(14.6, 18.8), (16, 17.2)], 3.2, TURQ, lo=2, hi=6)                             # a turquoise band under the tip
    big_curl = [(8.6, 12.6)] + bez((8.6, 12.6), (14, 2), (25, 4.4), 10) + bez((25, 4.4), (30.6, 7.6), (26.4, 12.4), 6) + bez((26.4, 12.4), (23, 14.4), (22, 10.6), 5)
    s.line(big_curl, (1.2, 2.6), SAND, lo=3, hi=7)                                        # the curl over the tip
    small = bez((30, 17.6), (27.6, 23.6), (20.6, 21.4), 8) + bez((20.6, 21.4), (17.6, 19.6), (21, 17.6), 5)
    s.line(small, (1.0, 2.2), SAND, lo=2, hi=6)                                           # the curl under it
    s.stroke(bez((11, 9), (16, 3.6), (24.6, 5), 8), 1.6, w=0.5)
    s.ell(19.4, 13.6, 2.4, 2.4, SUN, lo=3, hi=7)                                          # the bead
    s.px([(19, 13)], WHITE, 7)
    s.px([(5, 15), (30, 13), (13, 22), (29, 26)], SAND, 5)                                # flying grains


@fin("wand of mesa lightning", "item_wand_of_mesa_lightning", None)
def _(s):
    """Silhouette: a red forked branch gripping a jagged bolt of blue-white glass that stabs up past the fork.
    Tibia's wands are straight rods; ours is a struck tree holding the lightning that struck it."""
    s.mute = 0.04
    s.poly([(17, 17), (21, 12), (19.6, 11.6), (25, 5), (23, 5.4), (29.4, 1), (27.6, 7.4), (29, 7.4), (23.4, 13.6), (24.6, 14), (19, 19)], BOLT, lo=3, hi=7)
    s.px([(22, 12), (24, 9), (26, 6), (27, 4)], WHITE, 7).o(ol=False)
    s.line([(5, 28), (15.6, 16.6)], (2.8, 2.2), MESA, lo=1, hi=5).o(tex=0.35, grain=(1, -1))   # the branch
    s.line(bez((15.6, 16.6), (15, 11), (18.6, 9.4), 8), (2.0, 0.9), MESA, lo=2, hi=6)     # the fork, left tine
    s.line(bez((15.6, 16.6), (21, 18), (23.6, 15.6), 8), (2.0, 0.9), MESA, lo=1, hi=5)    # the fork, right tine
    s.stroke([(5.6, 26.6), (14.6, 16.8)], 1.3, w=0.5)
    s.line([(7, 26), (9.2, 23.6)], 3.2, TURQ, lo=2, hi=6)                                 # a turquoise wrap
    s.px([(13, 11), (30, 12)], BOLT, 6)


@fin("highwind rod", "item_highwind_rod", None)
def _(s):
    """Silhouette: a straight pale rod crowned by an open ring, two long teal streamers blown sideways through it.
    Tibia's rods end in a crystal ball or a moon; ours is a wind-gauge."""
    s.line([(6, 28), (19.4, 12.6)], 2.2, PAGE, lo=2, hi=6)
    s.stroke([(6.6, 26.6), (18.6, 12.8)], 1.2, w=0.5)
    s.line(bez((20, 9.4), (13, 9), (5, 12.6), 12), (2.4, 0.8), SEAINK, lo=3, hi=7)        # the streamers
    s.line(bez((21, 11), (16, 15), (10, 15.6), 12), (2.2, 0.8), SEAINK, lo=2, hi=6)
    s.line(oval(22.6, 8.4, 4.4, 4.4), 1.8, DULLGOLD, lo=3, hi=7)                          # the ring
    s.stroke(oval(22.6, 8.4, 4.4, 4.4)[16:24], 1.6, w=0.5)
    s.px([(26, 5)], WHITE, 7)
    s.line([(7.4, 26.6), (9.4, 24.2)], 3.0, LEATHER, lo=2, hi=5)
    s.px([(3, 13), (8, 16)], SEAINK, 6)


@fin("grazer-bone rod", "item_grazer_bone_rod", None)
def _(s):
    """Silhouette: a long leg bone, knuckle at the top, a small dark horn curled from the knuckle and grass tied below it.
    Tibia's rods are wood and crystal; ours is plainly an animal's bone."""
    s.line([(6.4, 27.4), (20, 11.6)], (2.4, 2.8), HORN, lo=3, hi=7)                       # the shaft
    s.stroke([(7.6, 27), (20.4, 12.6)], -1.4, w=0.5)
    s.ell(20.2, 9.4, 2.6, 2.4, HORN, lo=3, hi=7)                                          # the two knuckles
    s.ell(23.2, 12.2, 2.4, 2.4, HORN, lo=2, hi=6)
    s.ell(5.4, 28.4, 2.2, 2.0, HORN, lo=2, hi=6)                                          # the foot of the bone
    s.line(bez((21.6, 8), (24, 1.6), (29.4, 4.6), 12), (2.6, 0.8), DARKHORN, lo=2, hi=7)   # the horn
    s.stroke(bez((22, 7), (24.4, 3), (28.4, 4.6), 8), 1.4, w=0.5)
    s.line([(15.4, 18.4), (17.6, 15.8)], 3.6, GRASS, lo=2, hi=6)                          # the grass binding
    s.line(bez((16, 18), (12, 20), (11.4, 24), 6), (1.2, 0.6), GRASS, lo=3, hi=7)         # its loose ends
    s.line(bez((17.6, 18), (19, 21), (17.4, 24), 6), (1.2, 0.6), GRASS, lo=2, hi=6)
    s.px([(20, 8)], WHITE, 7)


def torso(s, rmp, lo, hi, skirt=27.6, sleeve=True):
    s.poly([(10, 6), (13, 4.4), (16, 6.4), (19, 4.4), (22, 6), (23.4, 13), (22.6, skirt), (9.4, skirt), (8.6, 13)], rmp, lo=lo, hi=hi)
    if sleeve:
        s.poly([(10, 6), (5.4, 8.4), (3.6, 16), (7.4, 17), (8.8, 12.4)], rmp, lo=lo, hi=hi)
        s.poly([(22, 6), (26.6, 8.4), (28.4, 16), (24.6, 17), (23.2, 12.4)], rmp, lo=lo - 1, hi=hi - 1)


@fin("hornbreaker plate", "item_hornbreaker_plate", None)
def _(s):
    """Silhouette: a dark steel cuirass, narrow at the waist, with a great horn swept up and out from each shoulder
    and a bronze bull-boss on the chest. Tibia's plate armour has round pauldrons; ours carries a grazer's horns."""
    s.line(bez((7, 9.4), (0.6, 8), (2.4, 0.8), 10), (3.6, 0.8), HORN, lo=3, hi=7)         # the horns
    s.line(bez((25, 9.4), (31.4, 8), (29.6, 0.8), 10), (3.6, 0.8), HORN, lo=2, hi=6)
    s.poly([(9.6, 7), (13.4, 5.4), (16, 8), (18.6, 5.4), (22.4, 7), (24, 14), (21, 20), (22, 27.6), (10, 27.6), (11, 20), (8, 14)], PEWTER, lo=1, hi=6)
    s.poly([(10, 8.4), (15.4, 8.4), (15.4, 17), (11.6, 18.6), (9, 14)], PEWTER, lo=4, hi=7).o(ol=False)      # the lit left breast
    s.poly([(16.6, 8.4), (22, 8.4), (23, 14), (20.4, 18.6), (16.6, 17)], PEWTER, lo=2, hi=5).o(ol=False)     # the right breast
    s.stroke([(16, 8), (16, 20)], -2.0, w=0.6)                                           # the keel
    for y in (21.4, 24.4):                                                                # the lames of the belly
        s.stroke([(11, y), (21, y)], -1.8, w=0.5)
        s.stroke([(11, y + 1), (15, y + 1)], 1.4, w=0.5)
    s.line([(10.4, 27.4), (21.6, 27.4)], 1.5, BRONZE, lo=3, hi=7)                         # the hem band
    s.ell(7.4, 10, 3.4, 3.2, PEWTER, lo=3, hi=7)                                          # the pauldrons
    s.ell(24.6, 10, 3.4, 3.2, PEWTER, lo=1, hi=5)
    s.stroke([(5, 9), (8.6, 7.6)], 1.6, w=0.6)
    s.ell(16, 13, 2.6, 2.6, BRONZE, lo=3, hi=7)                                          # the boss
    s.px([(16, 13), (15, 14), (17, 14)], DARKWOOD, 1).o(ol=False)
    s.px([(15, 12), (11, 10)], WHITE, 7)


@fin("strider leggings", "item_strider_leggings", None)
def _(s):
    """Silhouette: long slim legs in brown scale leather, standing apart, a pale bone knee guard on each and a spray of
    plume feathers at the belt. Tibia's legs are plain tubes; ours are a running bird's."""
    s.poly([(9, 5.6), (23, 5.6), (24.4, 12), (23.4, 29), (18.6, 29), (16.6, 13.6), (15.4, 13.6), (13.4, 29), (8.6, 29), (7.6, 12)], LEATHER, lo=1, hi=6)
    s.stroke([(10, 9), (10.4, 28)], 1.6, w=0.9)                                          # the lit outside of the left leg
    s.stroke([(22.4, 9), (22, 28)], -1.6, w=1.0)
    s.stroke([(14, 14), (12.8, 28)], -1.4, w=0.6)
    s.stroke([(18, 14), (19.2, 28)], -1.4, w=0.6)
    for y in (10, 13, 24, 27):                                                            # rows of scales
        s.px([(9 + 2 * k, y + (k % 2)) for k in range(3)] + [(19 + 2 * k, y + (k % 2)) for k in range(3)], SAND, 6).o(ol=False)
    s.poly([(8.2, 16.6), (14.4, 16.6), (13.8, 20.6), (11.2, 22.4), (8.6, 20.6)], HORN, lo=3, hi=7)     # the bone knee guards
    s.poly([(17.6, 16.6), (23.8, 16.6), (23.4, 20.6), (20.8, 22.4), (18.2, 20.6)], HORN, lo=2, hi=6)
    s.line([(8.6, 5.8), (23.4, 5.8)], 2.6, DARKWOOD, lo=2, hi=5)                          # the belt
    s.px([(15, 5), (16, 5), (15, 6), (16, 6)], BRONZE, 7)
    s.line(bez((22, 6.4), (28, 6), (29.6, 14.6), 8), (3.0, 0.8), SASH, lo=2, hi=6)        # plume feathers at the hip
    s.line(bez((21.6, 7.6), (25.6, 10.6), (25.6, 17.6), 8), (2.6, 0.8), PLUME, lo=3, hi=7)
    s.px([(9, 9)], WHITE, 6)


@fin("mesa-weave coat", "item_mesa_weave_coat", None)
def _(s):
    """Silhouette: a wide-sleeved coat woven in level bands, red, sand and turquoise, like the layers of a mesa wall.
    Tibia's robes are one colour with a trim; ours is striped cloth, cut straight."""
    torso(s, MESA, 2, 6, skirt=28)
    for y, rmp, w in ((9.6, SAND, 1.6), (14, TURQ, 1.4), (18.6, SAND, 2.2), (23.6, TURQ, 1.4)):
        s.line([(9.2, y), (22.8, y)], w, rmp, lo=4, hi=7).o(ol=False)
    for y, rmp in ((11.6, SAND), (14.6, TURQ)):                                          # the bands carry onto the sleeves
        s.line([(4.6, y + 1), (8.2, y - 0.6)], 1.3, rmp, lo=4, hi=7).o(ol=False)
        s.line([(23.8, y - 0.6), (27.4, y + 1)], 1.3, rmp, lo=3, hi=6).o(ol=False)
    s.poly([(13, 4.4), (16, 6.4), (19, 4.4), (16.6, 12), (15.4, 12)], DARKWOOD, lo=1, hi=3).o(ol=False)   # the open collar
    s.stroke([(16, 12), (16, 28)], -1.6, w=0.6)                                           # the front seam
    s.stroke([(20.6, 7), (21.6, 27)], -1.2, w=1.4)                                        # the shaded side
    s.px([(16, 14), (16, 19), (16, 24)], DULLGOLD, 6).o(ol=False)                         # toggles


@fin("grazer-hide coat", "item_grazer_hide_coat", None)
def _(s):
    """Silhouette: a shaggy hide coat with a thick pale fleece collar and ragged hem, closed by two horn toggles.
    Tibia's robes are smooth cloth; ours is an animal's hide worn fur-side out."""
    torso(s, TAWNY, 1, 6, skirt=27)
    for x in range(9, 23, 2):                                                             # the ragged hem
        s.line([(x + 0.6, 26.6), (x + 0.4, 28.6 + (x % 4) * 0.5)], 1.6, TAWNY, lo=1, hi=5)
    for k in range(9):                                                                    # shag
        x, y = 10 + (k * 5) % 12, 11 + (k * 7) % 14
        s.stroke([(x, y), (x - 0.6, y + 2.2)], -1.3 if k % 2 else 1.2, w=0.5)
    s.stroke([(20.6, 8), (21.6, 26)], -1.2, w=1.4)
    s.line(bez((9.4, 7), (16, 12.6), (22.6, 7), 12), 3.6, FLEECE, lo=2, hi=7).o(tex=0.6, grain=(1, 1))   # the fleece collar
    s.line([(4.4, 16), (7.2, 16.8)], 2.0, FLEECE, lo=2, hi=6)                             # fleece cuffs
    s.line([(24.8, 16.8), (27.6, 16), ], 2.0, FLEECE, lo=1, hi=5)
    s.stroke([(16, 12), (16, 27)], -1.6, w=0.6)
    for y in (16, 21):                                                                    # horn toggles
        s.line([(14.4, y + 0.6), (17.6, y - 0.6)], 1.5, HORN, lo=4, hi=7)


@fin("bellwether's bell", "item_bellwethers_bell", None)
def _(s):
    """Silhouette: a fat flared bronze bell hung on a torn leather collar strap, split by one long crack, clapper showing.
    Tibia's bells are small gold handbells; ours is a beast's neck bell, dented and cracked."""
    s.line(bez((8, 9), (16, -1.4), (24, 9), 14), 2.6, LEATHER, lo=1, hi=5)                # the collar strap
    s.cut([(21, 3), (24.4, 4.4), (22.4, 6.4)])                                            # where it tore
    s.poly([(12, 9), (20, 9), (22, 14), (25.6, 24.4), (6.4, 24.4), (10, 14)], BRONZE, lo=2, hi=7)
    s.ell(16, 24.4, 9.6, 2.6, BRONZE, lo=1, hi=5)                                         # the flared mouth
    s.ell(16, 24.8, 7.0, 1.5, DARKWOOD, lo=0, hi=1).o(ol=False)
    s.ell(16, 27.2, 2.0, 2.0, DULLGOLD, lo=2, hi=7)                                       # the clapper
    s.stroke([(11.6, 11), (9, 22.6)], 1.8, w=0.9)                                         # the lit flank
    s.stroke([(20.4, 11), (23, 22.6)], -1.4, w=1.0)
    s.stroke([(10.4, 16), (21.6, 16)], -1.2, w=0.5)                                       # a cast band
    s.px(path([(18, 10), (17, 13), (19, 16), (18, 19), (20, 22), (19, 24)]), DARKWOOD, 0).o(ol=False)   # the crack
    s.ell(16, 8.6, 2.6, 1.6, DULLGOLD, lo=2, hi=6)                                        # the crown loop
    s.px([(11, 12), (10, 15)], WHITE, 7)


@fin("fallen colours", "item_fallen_colours", None)
def _(s):
    """Silhouette: a war banner furled round the broken stub of its pole and tied with cord, its swallow-tailed end
    hanging loose, a gold tassel at the finial. Tibia's flags fly open; ours is rolled up and put away."""
    s.line([(5, 27.6), (26.6, 5.4)], 1.8, DARKWOOD, lo=1, hi=5)                           # the pole
    s.poly([(3.6, 27), (6.6, 26), (5, 29.4), (3.4, 29.4)], DARKWOOD, lo=2, hi=6)          # its splintered break
    s.line([(8.6, 24.4), (23, 9.4)], 6.4, FADEDRED, lo=1, hi=6)                           # the furled cloth
    s.stroke([(7.4, 22), (21.4, 7.6)], 1.8, w=0.9)
    s.stroke([(10.4, 26.4), (24.6, 11.6)], -1.6, w=1.0)
    for k in range(4):                                                                    # the turns of the roll, blue lining
        x, y = 10.4 + 3.2 * k, 22.4 - 3.3 * k
        s.line([(x - 2.2, y - 2.6), (x + 2.6, y + 2.2)], 1.1, FADEDBLUE, lo=3, hi=6).o(ol=False)
    s.poly([(18, 15.6), (23.4, 12), (29.4, 22), (26, 21.6), (25.4, 26), (20.6, 20.6)], FADEDRED, lo=2, hi=6)   # the loose swallow tail
    s.stroke([(21, 14.6), (26.4, 21)], 1.4, w=0.6)
    s.poly([(21.4, 17.4), (23.4, 16.4), (25.4, 19.6), (23.6, 20.6)], DULLGOLD, lo=3, hi=6).o(ol=False)         # a faded gold device
    s.line([(12.4, 17.6), (16.4, 21.6)], 1.4, CORD, lo=4, hi=7)                           # the cord
    s.ell(27.4, 4.6, 2.2, 2.2, DULLGOLD, lo=3, hi=7)                                      # the finial
    s.line([(26, 6.6), (24.4, 3.4), (22.4, 5)], (1.4, 1.0), DULLGOLD, lo=2, hi=6)          # its tassel
    s.px([(27, 4)], WHITE, 7)


@fin("last blow shard", "item_last_blow_shard", None)
def _(s):
    """Silhouette: a tall leaning spike of gold glass, sharp at both ends, with a dark splinter of broken blade frozen
    inside it and a white crack running from the splinter to the tip. The Hearth Shards are orange and whole."""
    s.mute = 0.04
    s.poly([(20.6, 1), (25.4, 10), (22.6, 21), (13, 30.6), (8, 24), (10.4, 13.4)], GOLDGLASS, lo=2, hi=6)
    s.poly([(20.6, 1), (10.4, 13.4), (8, 24), (13, 30.6), (16.4, 13)], GOLDGLASS, lo=4, hi=7).o(ol=False)   # the lit left facets
    s.poly([(20.6, 1), (25.4, 10), (22.6, 21), (13, 30.6), (16.4, 13)], GOLDGLASS, lo=1, hi=4).o(ol=False)  # the shaded right
    s.stroke([(20.4, 2), (16.4, 13), (13, 30)], 2.0, w=0.5)                               # the ridge
    s.stroke([(10.6, 13.6), (16.4, 13), (25, 10.4)], -1.4, w=0.5)                         # the girdle facet line
    s.poly([(17.6, 12.6), (20.6, 13.6), (17.4, 23.4), (15.6, 22)], DARKIRON, lo=1, hi=4).o(ol=False)        # the blade splinter
    s.px([(18, 15), (17, 18), (17, 21)], STEEL, 6).o(ol=False)
    s.px(path([(19, 12), (20, 9), (19, 6), (20, 3)]), WHITE, 7).o(ol=False)               # the crack of light
    s.px([(11, 15), (10, 21)], WHITE, 7)
    s.px([(5, 10), (28, 20), (27, 3)], GOLDGLASS, 6)


BATCHES["floor2gear"] = ("Floor 2: the ten class weapons, the four class armours, Bellwether's Bell, the Fallen Colours and the Last Blow Shard",
                         ["highland edge", "hornbreaker axe", "mesa warhammer", "ridgecat longbow", "strider arbalest", "mesa recurve",
                          "wand of dust storms", "wand of mesa lightning", "highwind rod", "grazer-bone rod", "hornbreaker plate",
                          "strider leggings", "mesa-weave coat", "grazer-hide coat", "bellwether's bell", "fallen colours", "last blow shard"],
                         [3271, "highland edge", 3274, "hornbreaker axe", 3286, "mesa warhammer", 3350, "ridgecat longbow", "mesa recurve", 3349,
                          "strider arbalest", 3073, "wand of dust storms", "wand of mesa lightning", 3067, "highwind rod", "grazer-bone rod",
                          3357, "hornbreaker plate", 3362, "strider leggings", 3378, "mesa-weave coat", "grazer-hide coat", 21204,
                          "bellwether's bell", 24415, "fallen colours", 16123, "last blow shard"])
BORROWS.update({"highland edge": 3271, "hornbreaker axe": 3274, "mesa warhammer": 3286, "ridgecat longbow": 3350, "strider arbalest": 3349,
                "mesa recurve": 3350, "wand of dust storms": 3073, "wand of mesa lightning": 3073, "highwind rod": 3067,
                "grazer-bone rod": 3067, "hornbreaker plate": 3357, "strider leggings": 3362, "mesa-weave coat": 3378,
                "grazer-hide coat": 3378, "bellwether's bell": 21204, "fallen colours": 24415, "last blow shard": 16123})


# --- Floor 1's class weapons and class armour, the last custom gear on Tibia pictures (2026-12-23) ---------------------
MOSSG = R((14, 40, 20), (176, 216, 130), (64, 116, 60))           # the Trailwardens' green
THORN = R((6, 26, 16), (124, 172, 112), (30, 72, 46))
MAILGREY = R((30, 34, 42), (214, 220, 230), (112, 120, 134))
MILLBLUE = R((16, 28, 56), (170, 196, 232), (66, 96, 150))


def ember(s, x, y, r=1.6):
    s.ell(x, y, r, r, FIRE, lo=3, hi=7)
    s.px([(round(x - 0.5), round(y - 0.5))], WHITE, 7)


def marker(s, x, y, d=1):
    """The Trailwardens' yellow trail ribbon, tied on and blowing."""
    s.line(bez((x, y), (x - 3 * d, y + 1), (x - 4.6 * d, y + 5), 6), (2.0, 0.8), SUN, lo=3, hi=7)
    s.line(bez((x, y), (x - 1 * d, y + 3), (x - 1.6 * d, y + 6.4), 6), (1.8, 0.8), SUN, lo=2, hi=6)


@fin("hearthguard sword", "item_hearthguard_sword", None)
def _(s):
    """Silhouette: a straight guard's sword with a round ember set where blade meets guard, and a guard whose ends
    lick upward like two flames. Tibia's swords have plain bars; ours carries the town's hearth."""
    s.poly([(13, 17.4), (26.6, 2.6), (29.6, 2.4), (29.4, 5.4), (15.6, 20)], STEEL, lo=2, hi=7)
    s.stroke([(15, 18), (28, 4)], -1.6, w=0.6)
    s.stroke([(13.6, 17), (26.6, 3.2)], 1.6, w=0.5)
    s.line(bez((7.4, 14.6), (9, 19.6), (14, 20.4), 8), (0.9, 2.8), BRONZE, lo=3, hi=7)    # flame guard
    s.line(bez((17.6, 25), (13.6, 24), (13.6, 20), 8), (0.9, 2.8), BRONZE, lo=2, hi=6)
    ember(s, 14.6, 18.6, 2.0)
    s.line([(12.2, 21.6), (7, 27)], 2.8, SASH, lo=1, hi=5)                                # the red grip
    for k in range(2):
        s.stroke([(9.4 - 2 * k, 22.4 + 2 * k), (11.4 - 2 * k, 24.4 + 2 * k)], -1.6, w=0.5)
    s.ell(5.6, 28.2, 2.2, 2.2, BRONZE, lo=2, hi=7)
    s.px([(29, 3)], WHITE, 7)


@fin("hearthguard axe", "item_hearthguard_axe", None)
def _(s):
    """Silhouette: a bearded axe, the beard hanging long below the haft, with a flame-shaped hole cut clean through
    the blade. Tibia's axe is a solid wedge; ours is pierced."""
    s.line([(5, 28), (22, 8)], 2.6, DARKWOOD, lo=1, hi=5)
    s.stroke([(5.6, 26.4), (21, 8.4)], 1.2, w=0.5)
    s.poly([(18, 9.6), (22.6, 3), (29.6, 6), (30.4, 14), (27, 22), (23.4, 20.6), (25, 14.6), (22, 12.6)], STEEL, lo=2, hi=7)
    s.stroke([(29.4, 6.6), (30, 13.6), (27.4, 21)], 2.0, w=0.7)                           # the edge
    s.cut([(24.4, 6), (26.6, 8), (26.4, 11.4), (24.6, 12), (23.6, 9.4)])                  # the flame hole
    s.px([(25, 9), (25, 10)], FIRE, 5)
    s.line([(18.6, 12), (21.4, 8.8)], 3.6, BRONZE, lo=2, hi=6)
    s.line([(7.4, 25.2), (9.6, 22.6)], 3.2, SASH, lo=2, hi=6)
    s.px([(29, 7)], WHITE, 7)


@fin("hearthguard mace", "item_hearthguard_mace", None)
def _(s):
    """Silhouette: a mace whose head is an iron cage, four bars round a live ember, capped by a short spike.
    Tibia's mace is a solid flanged knob; ours is a brazier on a stick."""
    s.line([(5, 28), (18, 13)], 2.6, DARKWOOD, lo=1, hi=5)
    s.stroke([(5.6, 26.4), (17, 13.6)], 1.2, w=0.5)
    s.ell(22, 9, 6.2, 6.2, DARKIRON, lo=2, hi=7)
    s.ell(22, 9, 3.6, 3.6, FIRE, lo=3, hi=7).o(ol=False)                                  # the ember in the cage
    s.line([(17.4, 13.6), (26.6, 4.4)], 1.3, DARKIRON, lo=3, hi=6).o(ol=False)            # the bars
    s.line([(17.6, 4.6), (26.4, 13.4)], 1.3, DARKIRON, lo=2, hi=5).o(ol=False)
    s.px([(21, 8), (23, 10)], WHITE, 7).o(ol=False)
    s.line([(26, 5), (29.6, 1.4)], (2.2, 0.6), DARKIRON, lo=3, hi=7)                      # the spike
    s.line([(16.6, 14.6), (18.6, 12.4)], 3.6, BRONZE, lo=2, hi=6)
    s.line([(7.4, 25.2), (9.6, 22.6)], 3.2, SASH, lo=2, hi=6)
    s.px([(18, 5), (27, 13)], FIRE, 5)


@fin("trailwarden bow", "item_trailwarden_bow", None)
def _(s):
    """Silhouette: a green-stained bow with leaf-shaped tips and the wardens' yellow trail ribbon tied at the grip.
    Tibia's bow is bare brown; ours is a forester's, marked like a trail."""
    pts = bow(s, MOSSG, 1, 6, w=(1.8, 3.2, 1.8))
    s.stroke([(x + 1.0, y + 1.0) for x, y in pts[3:27]], -1.5, w=0.6)
    s.poly([(25, 5), (27.6, 1), (30.4, 2.6), (28.4, 6)], GRASS, lo=3, hi=7)               # leaf tips
    s.poly([(4, 26), (6.6, 29), (5.4, 31.4), (2.4, 29.6)], GRASS, lo=2, hi=6)
    x, y = pts[15]
    s.line([(x - 1.2, y + 1.6), (x + 1.8, y - 1.2)], 3.8, LEATHER, lo=1, hi=5)
    marker(s, x + 1.6, y + 1.6, -1)


@fin("trailwarden crossbow", "item_trailwarden_crossbow", None)
def _(s):
    """Silhouette: a short crossbow with a green stock, straight dark limbs and the yellow trail ribbon at the butt.
    Tibia's crossbow is all brown; ours is two-coloured and flagged."""
    s.line([(9, 8), (26, 25)], (1.2, 1.2), DARKWOOD, lo=2, hi=5)
    s.line(bez((23.6, 8.4), (14, 5), (8, 8.6), 12), (3.0, 1.2), DARKWOOD, lo=2, hi=6)     # limbs
    s.line(bez((23.6, 8.4), (27, 18), (25, 24.6), 12), (3.0, 1.2), DARKWOOD, lo=1, hi=5)
    s.cut([(9.6, 9.4), (25, 24.4), (24.4, 25), (9, 10)])
    s.line([(8, 8.6), (15.4, 16.6), (25, 24.6)], 0.9, PAGE, lo=4, hi=7)                   # the string
    s.line([(7.4, 24.6), (23.6, 8.4)], 3.4, MOSSG, lo=1, hi=6)                            # the green stock
    s.stroke([(8, 23), (22.6, 8.4)], 1.6, w=0.6)
    s.line([(16, 16), (21, 11)], 1.0, STEEL, lo=5, hi=7).o(ol=False)
    s.ell(24.4, 7.6, 2.2, 2.2, BRASS, lo=2, hi=7)
    s.line([(6.6, 25.6), (9.2, 23)], 3.8, LEATHER, lo=2, hi=6)
    marker(s, 7, 26, 1)
    s.px([(24, 7)], WHITE, 7)


@fin("trailwarden spear", "item_trailwarden_spear", None)
def _(s):
    """Silhouette: a long spear with a broad leaf blade, a green binding under it and the yellow trail ribbon flying.
    Tibia's spear is a bare stick with a small point; ours is a warden's way-marker with an edge."""
    s.line([(3.4, 29.6), (21, 10.6)], 2.0, OAK, lo=1, hi=5)
    s.stroke([(4, 28.4), (20.4, 10.8)], 1.2, w=0.4)
    s.poly([(19.4, 12), (20.6, 6.4), (29.6, 1.6), (25.6, 11), (20.6, 13)], STEEL, lo=2, hi=7)     # the leaf blade
    s.stroke([(21, 11.6), (28.6, 2.8)], -1.6, w=0.5)                                      # its rib
    s.stroke([(20.8, 7), (28.4, 2.4)], 1.6, w=0.5)
    s.line([(17.6, 14.6), (20.2, 11.6)], 3.4, MOSSG, lo=2, hi=6)
    marker(s, 18.4, 14.6, 1)
    s.px([(29, 2)], WHITE, 7)


@fin("wand of hearth sparks", "item_wand_of_hearth_sparks", None)
def _(s):
    """Silhouette: a blacksmith's fire poker, black iron with a hooked beak at the tip glowing orange, sparks jumping
    off it. Tibia's wands are jewelled sticks; ours came out of a hearth."""
    s.mute = 0.05
    s.line([(5, 28), (21, 10.6)], (2.6, 1.8), DARKIRON, lo=2, hi=6)
    s.stroke([(5.6, 26.6), (20.4, 10.8)], 1.4, w=0.5)
    s.line(bez((21, 10.6), (24.6, 6.4), (27, 8.6), 8), (1.8, 1.4), FIRE, lo=2, hi=6)      # the hot hooked beak
    s.line([(21, 10.6), (25.6, 3.6)], (1.8, 0.8), FIRE, lo=3, hi=7)                       # the hot point
    s.line([(18, 14), (20.2, 11.6)], 2.6, FIRE, lo=1, hi=4).o(ol=False)                   # the iron still red below it
    s.px([(25, 4), (24, 6)], WHITE, 7)
    s.line(oval(5.4, 27.6, 2.4, 2.4), 1.4, DARKIRON, lo=3, hi=7)                          # the ring handle
    s.line([(8.6, 24.4), (11, 21.8)], 3.2, LEATHER, lo=2, hi=5)
    s.px([(29, 2), (30, 7), (22, 2), (28, 12), (19, 5)], FIRE, 6)                         # sparks
    s.px([(29, 2), (22, 2)], WHITE, 6)


@fin("reedroot rod", "item_reedroot_rod", None)
def _(s):
    """Silhouette: a thick knotted shaft of root-wood with a gnarled root ball at the foot and, at the head, a sheaf
    of green reeds bound tight with cord and fanning out, one blue glass bead swinging from the binding. Tibia's
    snakebite rod is a thin stick with a snake on it."""
    s.ell(6.6, 25.6, 4.0, 3.6, DARKWOOD, lo=1, hi=5).o(tex=0.5)                             # the root ball
    s.px(path([(3, 27), (1, 30)]) + path([(6, 29), (6, 31)]) + path([(9, 28), (11, 30)]), DARKWOOD, 4)   # rootlets
    s.line([(7, 24), (20, 11)], 3.6, OAK, lo=1, hi=6).o(tex=0.4, grain=(1, -1))             # the shaft
    s.ell(13, 18.4, 2.4, 2.2, OAK, lo=2, hi=6)                                             # a knot
    s.px([(13, 18)], DARKWOOD, 1).o(ol=False)
    for tip, tone in (((30, 2), 5), ((27, 1), 6), ((31, 6), 4), ((24, 2), 5), ((30, 10), 4)):
        s.line([(20, 11), tip], (2.2, 0.9), HERB, lo=tone - 3, hi=tone + 1)                # the reeds
    s.px([(30, 1), (27, 0), (31, 5)], STRAW, 6)                                            # their seed tips
    s.line([(17.6, 9.6), (22.4, 13.4)], 2.4, STRAW, lo=3, hi=7)                            # the cord binding
    s.px([(19, 10), (21, 12)], STRAW, 1).o(ol=False)
    s.px(path([(22, 14), (23, 18)]), CORD, 5)                                              # the bead's thread
    s.ell(23.4, 20.4, 2.2, 2.2, SHARDGLOW, lo=2, hi=7)                                     # the bead
    s.px([(23, 19)], WHITE, 7).o(ol=False)


@fin("hearthward mail", "item_hearthward_mail", None)
def _(s):
    """Silhouette: a short-sleeved mail shirt under an orange tabard strip with a flame cut out of its middle.
    Tibia's chain armour is bare links; ours wears the town's colours."""
    torso(s, MAILGREY, 2, 6, skirt=27.6)
    for y in range(8, 27, 2):                                                             # the links
        s.px([(x, y) for x in range(9 + (y // 2) % 2, 23, 2)], MAILGREY, 1).o(ol=False)
    for y in (10, 12, 14):
        s.px([(5 + (y // 2) % 2, y), (7, y - 1), (25, y - 1), (27 - (y // 2) % 2, y)], MAILGREY, 1).o(ol=False)
    s.poly([(12.6, 5), (16, 7.4), (19.4, 5), (20.4, 28.6), (11.6, 28.6)], FIRE, lo=1, hi=4)       # the tabard
    s.stroke([(13, 7), (12.4, 28)], 1.4, w=0.6)
    s.poly([(16, 12), (18.4, 16), (17.6, 19.6), (16, 20.6), (14.4, 19.6), (13.6, 16)], SUN, lo=4, hi=7).o(ol=False)   # the flame
    s.px([(16, 17), (16, 18)], WHITE, 7).o(ol=False)
    s.line([(11.4, 22.6), (20.6, 22.6)], 1.5, DARKWOOD, lo=2, hi=5)                       # the belt
    s.px([(16, 22), (16, 23)], BRASS, 7)


@fin("trailwarden greaves", "item_trailwarden_greaves", None)
def _(s):
    """Silhouette: green wool legs with a long brown shin guard strapped on each by yellow ties.
    Tibia's legs are one piece and one colour; ours are a walker's, built for brush."""
    s.poly([(9, 5.6), (23, 5.6), (24.4, 12), (23.4, 29), (18.6, 29), (16.6, 13.6), (15.4, 13.6), (13.4, 29), (8.6, 29), (7.6, 12)], MOSSG, lo=1, hi=6)
    s.stroke([(10, 8), (10, 17)], 1.5, w=0.9)
    s.stroke([(22.4, 8), (22.4, 17)], -1.5, w=1.0)
    s.poly([(8.2, 16.6), (14.2, 16.6), (13.4, 29.4), (8.4, 29.4)], LEATHER, lo=2, hi=7)   # the shin guards
    s.poly([(17.8, 16.6), (23.8, 16.6), (23.6, 29.4), (18.6, 29.4)], LEATHER, lo=1, hi=6)
    s.stroke([(9.4, 18), (9.6, 28.6)], 1.5, w=0.6)
    for y in (19.6, 25):                                                                  # the yellow ties
        s.line([(8.4, y), (13.8, y)], 1.2, SUN, lo=4, hi=7).o(ol=False)
        s.line([(18.2, y), (23.6, y)], 1.2, SUN, lo=3, hi=6).o(ol=False)
    s.line([(8.6, 5.8), (23.4, 5.8)], 2.6, DARKWOOD, lo=2, hi=5)
    s.px([(15, 5), (16, 5), (15, 6), (16, 6)], BRASS, 7)


@fin("millward mantle", "item_millward_mantle", None)
def _(s):
    """Silhouette: a long dark-blue robe with sleeves, and over its shoulders a lighter cape cut to a point at the
    chest, pinned by a brass mill wheel. Tibia's robes have no cape; ours is a miller's hood thrown back."""
    torso(s, STARIRON, 2, 6, skirt=28.4)
    s.stroke([(16, 16), (16, 28)], -1.5, w=0.6)
    s.stroke([(10.4, 16), (10, 27.6)], 1.3, w=0.8)
    s.poly([(12.6, 4.4), (16, 6.4), (19.4, 4.4), (25.6, 8.4), (24.6, 13), (16, 19), (7.4, 13), (6.4, 8.4)], MILLBLUE, lo=2, hi=7)   # the cape
    s.stroke([(8, 9), (8.6, 12.6), (15.4, 17.4)], 1.6, w=0.8)
    s.stroke([(24, 9), (23.4, 12.6), (16.6, 17.4)], -1.5, w=0.8)
    s.line([(7.8, 13), (16, 18.4), (24.2, 13)], 0.9, DULLGOLD, lo=4, hi=7).o(ol=False)    # its gold hem
    s.ell(16, 9.6, 2.6, 2.6, BRASS, lo=3, hi=7)                                           # the mill wheel
    s.px([(16, 9), (16, 10), (15, 9), (17, 10)], DARKWOOD, 1).o(ol=False)
    s.px([(15, 8)], WHITE, 7)
    s.line([(9.6, 27.8), (22.4, 27.8)], 1.2, MILLBLUE, lo=4, hi=7).o(ol=False)
    s.line([(4, 15.6), (7.2, 16.4)], 1.4, MILLBLUE, lo=4, hi=7).o(ol=False)               # cuffs
    s.line([(24.8, 16.4), (28, 15.6)], 1.4, MILLBLUE, lo=3, hi=6).o(ol=False)


@fin("thornward robe", "item_thornward_robe", None)
def _(s):
    """Silhouette: a dark green robe with a bramble vine laid over both shoulders and across the chest, short pale
    thorns standing off it all the way. Tibia's robes are soft all over; ours bites."""
    torso(s, THORN, 2, 6, skirt=28.4)
    s.stroke([(16, 12), (16, 28)], -1.6, w=0.6)
    s.stroke([(10.4, 12), (10, 27)], 1.4, w=0.8)
    s.stroke([(20.6, 12), (21.6, 27)], -1.2, w=1.4)
    vine = bez((4.4, 12), (8, 3.6), (16, 9.6), 10) + bez((16, 9.6), (24, 3.6), (27.6, 12), 10)[1:]
    s.line(vine, 2.0, LEATHER, lo=2, hi=6)                                                # the bramble
    for i in (1, 4, 7, 12, 15, 18):                                                       # its thorns
        x, y = vine[i]
        s.line([(x, y - 0.6), (x + (-1.2 if i < 10 else 1.2), y - 3.4)], (1.4, 0.5), HORN, lo=4, hi=7)
    s.px([(16, 10), (16, 11), (15, 10), (17, 10)], SASH, 6)                               # a rose hip at the throat
    s.px([(15, 9)], WHITE, 6)
    s.line(bez((9.4, 20), (16, 23), (22.6, 19), 12), 1.4, LEATHER, lo=2, hi=6)            # a second strand for a belt
    for x, y in ((12, 20), (19, 21)):
        s.px([(x, y - 1)], HORN, 7)
    s.line([(9.6, 27.8), (22.4, 27.8)], 1.2, GRASS, lo=3, hi=6).o(ol=False)


BATCHES["floor1gear"] = ("Floor 1: the eight class weapons and the four class armours",
                         ["hearthguard sword", "hearthguard axe", "hearthguard mace", "trailwarden bow", "trailwarden crossbow",
                          "trailwarden spear", "wand of hearth sparks", "reedroot rod", "hearthward mail", "trailwarden greaves",
                          "millward mantle", "thornward robe"],
                         [3264, "hearthguard sword", 3274, "hearthguard axe", 3286, "hearthguard mace", 3350, "trailwarden bow", 3349,
                          "trailwarden crossbow", 3347, "trailwarden spear", 3074, "wand of hearth sparks", 3066, "reedroot rod", 3359,
                          "hearthward mail", 3372, "trailwarden greaves", 3361, "millward mantle", "thornward robe"])
BORROWS.update({"hearthguard sword": 3264, "hearthguard axe": 3274, "hearthguard mace": 3286, "trailwarden bow": 3350,
                "trailwarden crossbow": 3349, "trailwarden spear": 3347, "wand of hearth sparks": 3074, "reedroot rod": 3066,
                "hearthward mail": 3359, "trailwarden greaves": 3372, "millward mantle": 3361, "thornward robe": 3361})


# --- The Climber's set (the gold shop's plain gear): one family, slate and iron with the climbers' orange rope ---------
SLATE = R((22, 28, 36), (176, 190, 204), (84, 98, 114))
CLIMBROPE = R((120, 40, 0), (255, 214, 150), (240, 130, 40))


def rope(s, a, b, w=3.4, n=2):
    """The climbers' orange rope wound round a shaft from a to b, n pale strands across it."""
    s.line([a, b], w, CLIMBROPE, lo=2, hi=6)
    for k in range(n):
        t = (k + 0.5) / n
        x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        s.stroke([(x - 1.2, y - 1.2), (x + 1.2, y + 1.2)], 1.8, w=0.5)


def ring(s, x, y, r=2.2):
    s.line(oval(x, y, r, r), 1.3, PEWTER, lo=3, hi=7)


@fin("climber's sword", "item_climbers_sword", None)
def _(s):
    """Silhouette: a short plain blade with a flat chisel tip, an iron ring for a pommel and orange rope for a grip.
    Tibia's swords have leather grips and knob pommels; ours hangs from a belt ring."""
    s.poly([(13, 17.4), (25.6, 4), (28.6, 4.4), (28, 7.4), (15.6, 20)], STEEL, lo=2, hi=7)
    s.stroke([(15, 18), (27, 5.6)], -1.6, w=0.6)
    s.stroke([(13.6, 17), (25.8, 4.6)], 1.6, w=0.5)
    s.line([(10.6, 15.6), (17.4, 22.4)], 2.2, SLATE, lo=2, hi=6)                          # a plain bar guard
    rope(s, (12.4, 21.4), (8, 26), 3.0)
    ring(s, 5.6, 28.4, 2.4)
    s.px([(28, 5)], WHITE, 7)


@fin("climber's bow", "item_climbers_bow", None)
def _(s):
    """Silhouette: a plain slate-grey bow, rope-bound at the grip, an iron ring hanging from its lower tip."""
    pts = bow(s, SLATE, 2, 7, w=(1.8, 3.0, 1.8))
    s.stroke([(x + 1.0, y + 1.0) for x, y in pts[3:27]], -1.4, w=0.6)
    x, y = pts[15]
    rope(s, (x - 1.6, y + 2.2), (x + 2.2, y - 1.6), 3.8)
    ring(s, 4.4, 29.4, 2.0)
    s.px([(26, 4)], WHITE, 6)


@fin("climber's wand", "item_climbers_wand", None)
def _(s):
    """Silhouette: a short stout rod of slate-dark wood, its grip wrapped in orange climbing rope with a loop hanging
    from the butt, and at the tip a long steel piton spike: a flat tapered blade with a round eye punched through its
    base. Tibia's wand of vortex is a thin stick with a blue cube."""
    s.line(bez((8, 27), (2, 31), (3, 23), 10), 1.2, CLIMBROPE, lo=2, hi=6)                  # the rope loop
    s.line([(7, 25), (19, 13)], 3.8, SLATE, lo=1, hi=6)                                    # the rod
    for k in range(5):                                                                     # the rope wrap
        x, y = 8.6 + k * 1.9, 23.4 - k * 1.9
        s.line([(x - 1.9, y - 1.9), (x + 1.9, y + 1.9)], 1.5, CLIMBROPE, lo=2 + k % 2, hi=7)
    s.ell(19.4, 12.6, 3.3, 3.3, STEEL, lo=2, hi=7)                                         # the piton's eye plate
    s.ell(19.4, 12.6, 1.3, 1.3, FELT, lo=0, hi=1).o(ol=False)                              # the eye
    s.poly([(18, 9.6), (22.4, 14), (30.6, 1.4)], STEEL, lo=3, hi=7)                        # the spike
    s.stroke([(21, 11), (29, 3)], 1.8, w=0.6)
    s.px([(30, 1), (31, 0)], WHITE, 7)
    s.px([(6, 26), (5, 27)], DARKIRON, 3)                                                  # the butt cap


@fin("climber's rod", "item_climbers_rod", None)
def _(s):
    """Silhouette: a forked walking stick: an oak staff that splits into two short tines at the top, a green glow
    held between them, orange rope wound under the fork with one tail hanging, an iron foot. The fork is even on both
    sides of the shaft so it can never be read as a pick (lead, 2026-12-23); Tibia's rods are carved and jewelled."""
    s.line([(5, 28.6), (19, 12.3)], 2.2, OAK, lo=1, hi=5)
    s.stroke([(5.6, 27), (18.6, 11.8)], 1.2, w=0.5)
    s.line(bez((19, 12.3), (17.4, 8.4), (20.4, 3.6), 8), (2.0, 1.2), OAK, lo=1, hi=5)     # the left tine
    s.line(bez((19, 12.3), (23.4, 12.6), (27.6, 9.4), 8), (2.0, 1.2), OAK, lo=1, hi=4)    # the right tine
    s.ell(23.2, 7.6, 2.3, 2.3, MOSSG, lo=4, hi=7)                                         # the glow in the fork
    s.px([(22, 6), (23, 6)], WHITE, 7)
    s.px([(26, 4), (27, 6), (24, 3)], MOSSG, 6)
    rope(s, (14.6, 17.6), (17.8, 13.8), 3.4)
    s.line(bez((15, 18), (17.6, 20.6), (16.6, 24), 6), (1.4, 1.0), CLIMBROPE, lo=2, hi=6) # the rope's hanging tail
    s.ell(4.6, 29.2, 1.6, 1.6, SLATE, lo=3, hi=7)                                         # the iron foot


def harness(s, d=0):
    s.line([(11, 6.4), (20.6, 20)], 1.6, CLIMBROPE, lo=3 - d, hi=7 - d)                   # the rope coil worn across the chest
    s.line([(12.6, 6.4), (22, 19)], 1.2, CLIMBROPE, lo=2 - d, hi=5 - d)
    ring(s, 20.6, 20.6, 2.0)


@fin("climber's mail", "item_climbers_mail", None)
def _(s):
    """Silhouette: a plain grey mail shirt with a coil of orange rope slung shoulder to hip and an iron ring on it."""
    torso(s, MAILGREY, 2, 6, skirt=27.6)
    for y in range(8, 27, 2):
        s.px([(x, y) for x in range(9 + (y // 2) % 2, 23, 2)], MAILGREY, 1).o(ol=False)
    s.stroke([(20.6, 8), (21.6, 27)], -1.2, w=1.4)
    harness(s)
    s.line([(9.6, 27), (22.4, 27)], 1.4, SLATE, lo=2, hi=5).o(ol=False)


@fin("climber's greaves", "item_climbers_greaves", None)
def _(s):
    """Silhouette: slate trousers with a rope belt, its ends hanging, and an iron knee cup on each leg."""
    s.poly([(9, 5.6), (23, 5.6), (24.4, 12), (23.4, 29), (18.6, 29), (16.6, 13.6), (15.4, 13.6), (13.4, 29), (8.6, 29), (7.6, 12)], SLATE, lo=1, hi=6)
    s.stroke([(10, 8), (10.4, 28)], 1.5, w=0.9)
    s.stroke([(22.4, 8), (22, 28)], -1.5, w=1.0)
    s.ell(11.2, 19, 2.8, 2.6, PEWTER, lo=3, hi=7)
    s.ell(20.8, 19, 2.8, 2.6, PEWTER, lo=2, hi=6)
    s.line([(8.6, 6), (23.4, 6)], 2.4, CLIMBROPE, lo=2, hi=6)
    s.line(bez((19, 6.6), (21, 10), (19.6, 14), 6), (1.6, 1.0), CLIMBROPE, lo=3, hi=7)
    s.line(bez((18, 6.6), (17, 9.6), (17.6, 12.4), 6), (1.6, 1.0), CLIMBROPE, lo=2, hi=6)
    s.px([(10, 18)], WHITE, 7)


@fin("climber's mantle", "item_climbers_mantle", None)
def _(s):
    """Silhouette: a sleeveless cloth cloak hanging open: a rolled collar, a wide bell flaring to a ragged hem, a dark
    gap down the front between its two edges, a round brass clasp at the throat and orange rope stitched along both
    front edges and the hem. The Climber's Mail is a short-sleeved ringed shirt; this has no sleeves and no rings."""
    s.poly([(11, 5), (21, 5), (26, 11), (29.4, 27), (24, 29.6), (19, 27.6), (16, 29.6), (13, 27.6), (8, 29.6), (2.6, 27), (6, 11)],
           SLATE, lo=1, hi=6).o(tex=0.2)                                                   # the bell of cloth
    s.poly([(15.4, 9), (16.6, 9), (19.6, 28), (16, 29.8), (12.4, 28)], FELT, lo=0, hi=2).o(ol=False)   # the open front
    s.poly([(9.6, 4.6), (16, 2.6), (22.4, 4.6), (21.6, 8.6), (16, 10.4), (10.4, 8.6)], SLATE, lo=3, hi=7)   # the rolled collar
    for pts, v in (([(8, 12), (6, 26)], 1.6), ([(11, 13), (10, 27)], -1.2), ([(24, 12), (26, 26)], -1.6), ([(21, 13), (22, 27)], 1.0)):
        s.stroke(pts, v, w=0.8)                                                            # the folds
    s.px(path([(15, 10), (12, 28)]) + path([(17, 10), (20, 28)]), CLIMBROPE, 5).o(ol=False)   # rope along the front edges
    s.px([(x, 27 + (x % 3 == 0)) for x in range(4, 12)] + [(x, 27 + (x % 3 == 0)) for x in range(21, 29)], CLIMBROPE, 5).o(ol=False)   # and the hem
    s.ell(16, 9.6, 2.3, 2.3, BRASS, lo=3, hi=7)                                            # the clasp
    s.px([(16, 10)], FELT, 0).o(ol=False)
    s.px([(15, 9)], WHITE, 7).o(ol=False)


@fin("climber's robe", "item_climbers_robe", None)
def _(s):
    """Silhouette: a long slate robe hitched up at one side by a rope belt, an iron ring at the knot."""
    torso(s, SLATE, 1, 5, skirt=28.6)
    s.poly([(13, 4.4), (16, 6.4), (19, 4.4), (16.6, 12), (15.4, 12)], MAILGREY, lo=4, hi=7).o(ol=False)      # a pale undershirt at the neck
    s.stroke([(10.4, 9), (10, 28)], 1.3, w=0.8)
    s.stroke([(20.6, 9), (21.6, 28)], -1.2, w=1.4)
    s.cut([(17, 28.8), (23, 28.8), (23, 24), (20, 25.4)])                                 # the hitched hem
    s.stroke([(13, 19), (19.6, 25)], -1.4, w=0.6)                                         # the folds it pulls
    s.stroke([(11, 20), (15.6, 28)], -1.2, w=0.5)
    s.line([(9.4, 18), (22.6, 18)], 2.0, CLIMBROPE, lo=2, hi=6)
    s.line(bez((13, 18.6), (11.6, 22), (12.6, 25), 6), (1.6, 1.0), CLIMBROPE, lo=3, hi=7)
    ring(s, 13.4, 18.2, 2.0)


BATCHES["climbers"] = ("The Climber's set (the gold shop's gear): four weapons and four armours",
                       ["climber's sword", "climber's bow", "climber's wand", "climber's rod", "climber's mail", "climber's greaves",
                        "climber's mantle", "climber's robe"],
                       [3264, "climber's sword", 3350, "climber's bow", 3074, "climber's wand", 3066, "climber's rod", 3359,
                        "climber's mail", 3372, "climber's greaves", 3361, "climber's mantle", "climber's robe"])
BORROWS.update({"climber's sword": 3264, "climber's bow": 3350, "climber's wand": 3074, "climber's rod": 3066,
                "climber's mail": 3359, "climber's greaves": 3372, "climber's mantle": 3361, "climber's robe": 3361})


# --- Batch 16 (2026-12-23): the First Fall trophies, the keepsakes and shop house pieces still on Tibia pictures --------
BOTTLE, FELT = SK.BOTTLE, SK.FELT
PETAL = R((70, 30, 90), (250, 214, 255), (176, 110, 200))          # marsh-flower violet
BERRY = R((20, 6, 34), (190, 140, 230), (84, 36, 120))
CATFISH = R((14, 20, 22), (170, 190, 170), (58, 76, 70))
VELVET = R((50, 6, 20), (240, 120, 130), (150, 24, 50))
WATER = R((10, 50, 90), (200, 240, 255), (60, 140, 200))
LINEN = R((80, 66, 46), (250, 240, 214), (196, 176, 136))


def plinth(s, top=20):
    """The First Fall trophies' shared foot: three worn stone steps and a small gold plate, so the set reads as one."""
    s.poly([(3, 30.6), (29, 30.6), (29, 27), (3, 27)], STONE, lo=1, hi=5).o(tex=0.35)
    s.poly([(6, 27), (26, 27), (26, 23.6), (6, 23.6)], STONE, lo=2, hi=6).o(tex=0.35)
    s.poly([(9, 23.6), (23, 23.6), (23, top), (9, top)], STONE, lo=2, hi=7).o(tex=0.35)
    s.poly([(12.6, 29.8), (19.4, 29.8), (19.4, 27.8), (12.6, 27.8)], GOLD, lo=3, hi=7).o(ol=False)
    s.px([(14, 28), (16, 28), (18, 28)], GOLD, 1).o(ol=False)


@fin("first fall trophy, floor 1", "item_first_fall_trophy_f1", None)
def _(s):
    """Silhouette: the Axe-Lord's great axe planted haft-down in a stair of three stone steps: a tall haft, one wide
    crescent blade with a notch broken out of its edge, a back spike, a gold band. Tibia's trophies are cups and
    statuettes; ours is the weapon that lost, left standing where it fell."""
    s.mute = 0.06
    plinth(s)
    s.line([(14.6, 1.6), (15.6, 20)], 2.2, DARKWOOD, lo=2, hi=6)                          # the haft
    s.stroke([(14.2, 2), (15, 19)], 1.2, w=0.5)
    s.poly([(16, 3.6), (22, 1), (27.6, 4), (29.4, 9.6), (27, 15.4), (21.6, 17), (16.4, 13)], STEEL, lo=2, hi=7)   # the blade
    s.cut([(17.6, 6), (21, 8.4), (17.6, 10.6)])                                            # the hollow by the haft
    s.stroke([(22.6, 2.2), (27.6, 5), (28.6, 9.6), (26.4, 14.6), (22, 16)], 2.2, w=0.9)    # the bright edge
    s.stroke([(18, 4.6), (24, 8.6), (18.6, 12.6)], -1.6, w=0.8)
    s.cut([(30, 8), (26.6, 9.6), (30, 11.4)])                                              # the notch
    s.poly([(14, 4.6), (8.6, 7), (14, 9.4)], STEEL, lo=2, hi=6)                            # the back spike
    s.px([(14, 15), (15, 15), (16, 15), (14, 16), (15, 16), (16, 16)], GOLD, 6).o(ol=False)   # the gold band
    s.px([(14, 1), (15, 1)], GOLD, 5)
    s.px([(27, 5)], WHITE, 7).o(ol=False)


@fin("first fall trophy, floor 2", "item_first_fall_trophy_f2", None)
def _(s):
    """Silhouette: the Crowned Aurochs' two great horns rising from the same three steps, its gold crown ring hung
    between them. The same foot as Floor 1's trophy, a different fall on top."""
    s.mute = 0.06
    plinth(s)
    left = bez((12.6, 21), (5, 16), (6.6, 3), 16)
    right = bez((19.4, 21), (27, 16), (25.4, 3), 16)
    s.line(left, (5.4, 1.0), HORN, lo=2, hi=7).o(tex=0.25)
    s.line(right, (5.4, 1.0), HORN, lo=1, hi=6).o(tex=0.25)
    s.stroke([(x - 1.2, y) for x, y in left[2:13]], 1.4, w=0.6)
    for i in (4, 8):
        s.stroke([(left[i][0] - 2.4, left[i][1]), (left[i][0] + 2.4, left[i][1] + 1)], -1.2, w=0.5)
        s.stroke([(right[i][0] - 2.4, right[i][1] + 1), (right[i][0] + 2.4, right[i][1])], -1.2, w=0.5)
    s.poly([(11.6, 16.6), (20.4, 16.6), (21, 11), (18.6, 13.6), (16, 10), (13.4, 13.6), (11, 11)], GOLD, lo=3, hi=7)   # the crown
    s.px([(16, 15), (13, 15), (19, 15)], RUBY, 5).o(ol=False)
    s.px([(16, 11), (12, 12)], WHITE, 7).o(ol=False)


@fin("one-of-a-kind trophy", "item_one_of_a_kind_trophy", None)
def _(s):
    """Silhouette: one huge curved fang standing on a dark wood block with a brass name plate. Tibia's goblet says
    'a prize'; ours says 'I killed the only one of these'."""
    s.poly([(5, 30.4), (27, 30.4), (25, 24), (7, 24)], DARKWOOD, lo=1, hi=5).o(tex=0.4, grain=(1, 0))
    s.poly([(11, 29), (21, 29), (21, 26.4), (11, 26.4)], BRASS, lo=3, hi=7).o(ol=False)
    s.px([(13, 27), (15, 27), (17, 27), (19, 27)], BRASS, 1).o(ol=False)
    fang = bez((14, 24.4), (9, 10), (22.6, 3), 24)
    s.line(fang, (7.6, 1.0), IVORY, lo=2, hi=7)
    s.stroke([(x - 1.6, y) for x, y in fang[3:18]], 1.4, w=0.6)
    s.stroke([(x + 2.2, y + 0.6) for x, y in fang[2:14]], -1.4, w=0.6)
    s.px([(12, 22), (13, 20), (15, 23)], CREST, 3).o(ol=False)                             # old blood at the root
    s.px([(22, 3)], WHITE, 7)


@fin("pressed marsh flower", "item_pressed_marsh_flower", None)
def _(s):
    """Silhouette: a violet marsh flower pressed flat on a square of cream card, one corner of the card bent, a strip
    of paper holding the stem. Tibia's flowers stand in pots; ours has been kept in a book."""
    s.poly([(5, 4), (27, 6), (25.6, 29), (4, 27)], PAGE, lo=3, hi=7).o(tex=0.15)
    s.cut([(27, 6), (27, 10), (23, 6)])
    s.poly([(27, 10.4), (22.6, 6), (23.6, 10)], PAGE, lo=1, hi=4)                          # the bent corner
    s.px(path([(15, 25), (15, 19), (16, 15)]), LILY, 2).o(ol=False)                        # the stem
    s.px(path([(15, 21), (12, 19), (10, 20)]) + path([(15, 22), (18, 21), (20, 22)]), LILY, 3).o(ol=False)   # leaves
    for a in range(0, 360, 72):                                                            # five flat petals
        x, y = 16 + 4.4 * math.cos(math.radians(a - 90)), 11.6 + 4.4 * math.sin(math.radians(a - 90))
        s.ell(x, y, 2.5, 2.5, PETAL, lo=3, hi=7).o(ol=False)
    s.ell(16, 11.6, 1.5, 1.5, GOLD, lo=4, hi=7).o(ol=False)
    s.poly([(12, 23), (19, 23.6), (19, 25.4), (12, 24.8)], ASHWHITE, lo=4, hi=7).o(ol=False)   # the paper strip


@fin("fallen's rest flower", "item_fallens_rest_flower", None)
def _(s):
    """Silhouette: a single white bell-flower on a bowed stem, head hanging, a black mourning ribbon tied under it
    with two long tails. Not a bouquet and not a pot plant: one flower laid down for someone."""
    stem = bez((9, 30), (12, 14), (21, 8), 18)
    s.line(stem, 1.6, LILY, lo=1, hi=5)
    s.line(bez((11, 23), (5, 20), (4.6, 15), 8), (2.6, 0.8), LILY, lo=2, hi=6)             # a long leaf
    s.poly([(20, 7), (26.6, 8.6), (28.6, 14), (26.6, 18.6), (24.6, 15.6), (22.6, 18.6), (20.6, 15), (19, 11)], ASHWHITE, lo=3, hi=7)   # the bell
    s.stroke([(21, 9), (21.6, 15)], -1.2, w=0.6)
    s.px([(24, 18), (24, 19)], GOLD, 6)                                                    # the stamen
    s.line(bez((14.6, 16.6), (17, 22), (14, 27), 8), (2.0, 1.0), FELT, lo=2, hi=6)         # the ribbon's tails
    s.line(bez((14.6, 16.6), (20, 19), (21, 25), 8), (2.0, 1.0), FELT, lo=2, hi=6)
    s.ell(14.6, 16.4, 1.9, 1.7, FELT, lo=3, hi=7)                                          # the knot
    s.px([(26, 10)], WHITE, 7).o(ol=False)


@fin("token of the moot", "item_token_of_the_moot", None)
def _(s):
    """Silhouette: a thick round token of pale horn on a braided cord loop, a bull's head burned into its face, the
    rim notched. Tibia's certificate is paper; the herders' word is carried on horn."""
    s.line(bez((12, 9), (16, -1), (20, 9), 12), 1.4, CORD, lo=3, hi=7)                     # the cord loop
    s.ell(16, 19, 10.4, 10.4, HORN, lo=2, hi=7).o(tex=0.2)
    s.line(oval(16, 19, 8, 8), 0.9, HORN, lo=1, hi=3).o(ol=False)                          # the inner ring
    s.ell(16, 10.6, 1.3, 1.3, DARKHORN, lo=0, hi=1).o(ol=False)                            # the cord hole
    s.poly([(12.6, 17), (19.4, 17), (18.4, 23.6), (16, 25), (13.6, 23.6)], DARKHORN, lo=0, hi=2).o(ol=False)   # the bull's face
    s.px(path([(12, 17), (10, 15), (10, 13)]) + path([(20, 17), (22, 15), (22, 13)]), DARKHORN, 0).o(ol=False)   # its horns
    s.px([(14, 19), (18, 19)], HORN, 7).o(ol=False)
    for a in range(20, 360, 40):                                                           # the notched rim
        s.px([(round(16 + 10 * math.cos(math.radians(a))), round(19 + 10 * math.sin(math.radians(a))))], DARKHORN, 1).o(ol=False)


@fin("old whiskers", "item_old_whiskers", None)
def _(s):
    """Silhouette: a fat old catfish curled head-down in a C, a pale belly, four long whiskers trailing from a wide
    mouth, an old hook still in its lip. Tibia's fish lie straight; this one is the legend of Floor 1."""
    body = bez((24, 5), (30, 20), (12, 27), 20)
    s.line(body, (3.0, 9.6), CATFISH, lo=1, hi=6)
    s.stroke([(x - 1.6, y + 2.2) for x, y in body[8:19]], 2.0, w=1.0)                      # the pale belly
    s.poly([(22.6, 6.6), (20, 1.6), (27.6, 2.6), (26, 6.6)], CATFISH, lo=1, hi=5)          # the tail fin
    s.poly([(24.6, 14), (29.6, 12), (29, 17)], CATFISH, lo=1, hi=4)                        # the back fin
    s.ell(10.6, 25.6, 5.6, 4.6, CATFISH, lo=2, hi=6)                                       # the broad head
    s.px([(9, 24), (10, 24)], WHITE, 7).o(ol=False)
    s.px([(9, 25)], FELT, 0).o(ol=False)                                                   # the eye
    for end, mid in (((2, 20), (5, 24)), ((1, 26), (4, 26)), ((3, 31), (5, 28)), ((12, 31), (9, 30))):
        s.px(path([(7, 27), mid, end]), CATFISH, 5)                                        # the whiskers
    s.px(path([(6, 28), (5, 30), (7, 31)]), STEEL, 6)                                      # the old hook


@fin("bramble berry", "item_bramble_berry", None)
def _(s):
    """Silhouette: a bare arched sprig with long thorns and four round dark berries hanging apart under it, each on its
    own stalk, one small saw-edged leaf at the tip. Tibia's grapes hang in a bunch and its berries have no thorns;
    ours are few, nearly black, and armed."""
    sprig = bez((2, 13), (13, 1), (28, 8), 18)
    s.line(sprig, (2.2, 1.2), THORN, lo=1, hi=5)
    for i, (dx, dy) in ((2, (-2, -3)), (6, (-1, -3)), (10, (2, -3)), (14, (3, -2))):                  # the thorns
        x, y = sprig[i]
        s.px(path([(round(x), round(y)), (round(x + dx), round(y + dy))]), THORN, 6)
    s.poly([(26.6, 8.6), (27.6, 3.6), (31, 6), (30.6, 10.6), (28, 11.6)], MOSSG, lo=2, hi=6)          # the leaf
    s.px([(29, 5), (30, 9)], MOSSG, 1)
    for (i, cx, cy, r) in ((3, 6.6, 20.6, 3.7), (7, 14.6, 25.6, 3.9), (11, 20.6, 16.6, 3.6), (15, 26.6, 23.6, 3.4)):
        x, y = sprig[i]
        s.px(path([(round(x), round(y)), (round(cx), round(cy - r))]), THORN, 3)                      # its stalk
        s.ell(cx, cy, r, r, BERRY, lo=1, hi=6)
        s.px([(round(cx - 1.2), round(cy - 1.4))], WHITE, 7).o(ol=False)
        s.px([(round(cx + 1), round(cy + 1.4)), (round(cx - 1), round(cy + 1))], BERRY, 0).o(ol=False)


@fin("mounted fish plaque", "item_mounted_fish_plaque", None)
def _(s):
    """Silhouette: an oak shield-shaped plaque with a silver fish leaping across it in a bow, head left and low, forked
    tail high at the right, a back fin, and a small brass plate under it. For a house wall."""
    s.poly([(4, 5), (28, 5), (28, 20), (16, 30.6), (4, 20)], OAK, lo=1, hi=6).o(tex=0.4, grain=(1, 0))
    s.poly([(6, 7), (26, 7), (26, 19.4), (16, 28), (6, 19.4)], DARKWOOD, lo=2, hi=5).o(ol=False, tex=0.3, grain=(1, 0))
    fish = bez((7.6, 18), (13, 7), (22, 11), 16)
    s.line(fish, (5.8, 2.2), STEEL, lo=3, hi=7)
    s.poly([(21, 11.6), (26.6, 6.6), (24.6, 11.4), (26.6, 15.6)], STEEL, lo=2, hi=6)       # the forked tail
    s.poly([(13, 9.6), (16.6, 6.6), (18, 10)], STEEL, lo=2, hi=5)                          # the back fin
    s.stroke([(x + 0.6, y + 1.8) for x, y in fish[3:13]], 1.8, w=0.9)                      # the white belly
    s.stroke([(x - 0.4, y - 1.6) for x, y in fish[3:13]], -1.6, w=0.8)                     # the dark back
    s.px([(9, 16)], FELT, 0).o(ol=False)                                                   # the eye
    s.px([(11, 15), (11, 16)], STEEL, 1).o(ol=False)                                       # the gill
    s.poly([(12, 24.6), (20, 24.6), (20, 22.4), (12, 22.4)], BRASS, lo=3, hi=7).o(ol=False)


@fin("summit flag", "item_summit_flag", None)
def _(s):
    """Silhouette: a short pole wedged in a cairn of three stones, a swallow-tailed orange pennant snapping to the
    right with a white peak sewn on it. Tibia's flags are banners on walls; ours was planted at the top."""
    s.line([(9.6, 26), (11, 2.6)], 1.6, POLE, lo=2, hi=6)
    s.poly([(11.6, 3.6), (29, 6), (24, 9.6), (28.6, 13.6), (11.6, 14.6)], CLIMBROPE, lo=2, hi=7)   # the pennant
    s.stroke([(13, 5.6), (26, 7.4)], 1.4, w=0.6)
    s.stroke([(13, 13), (25, 12.6)], -1.6, w=0.7)
    s.poly([(14, 12), (17.6, 6.6), (20, 10), (21.6, 8.6), (23.6, 12)], ASHWHITE, lo=4, hi=7).o(ol=False)   # the peak
    s.ell(6.6, 27.6, 4.6, 3.2, STONE, lo=1, hi=5).o(tex=0.4)
    s.ell(14.6, 28, 5.2, 3.0, STONE, lo=2, hi=6).o(tex=0.4)
    s.ell(10.4, 24.6, 4.2, 2.8, STONE, lo=3, hi=7).o(tex=0.4)
    s.px([(11, 2)], GOLD, 6)


@fin("trophy stand", "item_trophy_stand", None)
def _(s):
    """Silhouette: an empty waist of dark wood, wide foot, narrow neck, wide top, with a red velvet cushion on it and
    a brass plate on the front. It is plainly waiting for something."""
    s.poly([(5, 30.6), (27, 30.6), (25, 26), (7, 26)], DARKWOOD, lo=1, hi=5).o(tex=0.35, grain=(1, 0))
    s.poly([(10.6, 26), (21.4, 26), (20, 16), (12, 16)], DARKWOOD, lo=2, hi=6).o(tex=0.35, grain=(0, 1))
    s.poly([(6, 16), (26, 16), (27, 12), (5, 12)], DARKWOOD, lo=2, hi=7).o(tex=0.35, grain=(1, 0))
    s.poly([(7, 12), (25, 12), (23, 7.6), (9, 7.6)], VELVET, lo=2, hi=7)                   # the cushion
    s.stroke([(10, 9), (22, 9)], 1.6, w=0.7)
    s.px([(6, 11), (26, 11)], GOLD, 6)                                                     # its tassels
    s.px([(6, 12), (26, 12)], GOLD, 4)
    s.poly([(13.4, 23), (18.6, 23), (18.6, 20), (13.4, 20)], BRASS, lo=3, hi=7).o(ol=False)
    s.px([(14, 21), (16, 21), (15, 22), (17, 22)], BRASS, 1).o(ol=False)


@fin("aquarium", "item_aquarium", None)
def _(s):
    """Silhouette: a low glass tank in an oak frame on four stub feet, water to the brim, weed on the left, one orange
    fish, a line of bubbles. Tibia's birdcage is its stand-in; this holds what you caught."""
    s.mute = 0.05
    s.poly([(3, 28), (29, 28), (29, 8), (3, 8)], OAK, lo=1, hi=6).o(tex=0.3, grain=(1, 0))
    s.poly([(5, 26), (27, 26), (27, 10), (5, 10)], WATER, lo=2, hi=6).o(ol=False)
    s.stroke([(6, 11), (26, 11)], 2.0, w=0.8)                                              # the water line
    s.px(path([(8, 25), (9, 20), (8, 16), (9, 13)]) + path([(11, 25), (11, 21), (12, 18)]), LILY, 4).o(ol=False)   # weed
    s.ell(19.6, 18.6, 3.6, 2.4, FIRE, lo=3, hi=7).o(ol=False)                              # the fish
    s.poly([(22.6, 18.6), (25.6, 16), (25.6, 21)], FIRE, lo=2, hi=5).o(ol=False)
    s.px([(18, 18)], FELT, 0).o(ol=False)
    s.px([(15, 15), (16, 13), (15, 11)], WHITE, 6).o(ol=False)                             # bubbles
    s.poly([(6, 25.6), (26, 25.6), (26, 24)], SAND, lo=3, hi=6).o(ol=False)                # sand
    s.px([(4, 29), (5, 29), (4, 30), (5, 30), (26, 29), (27, 29), (26, 30), (27, 30)], OAK, 2)   # feet
    s.stroke([(24, 12), (25.6, 20)], 1.2, w=0.5)                                           # the glass's shine


@fin("mannequin", "item_mannequin", None)
def _(s):
    """Silhouette: a tailor's dummy: a linen torso with no head or arms, a turned wooden knob for a neck, one pole and
    three splayed feet. Tibia has armour racks; ours is for showing an outfit off at home."""
    s.poly([(9, 7), (23, 7), (24.6, 11), (21.6, 17.6), (22.6, 21.6), (9.4, 21.6), (10.4, 17.6), (7.4, 11)], LINEN, lo=2, hi=7).o(tex=0.2)
    s.stroke([(11, 9), (12.4, 20)], 1.5, w=0.8)
    s.stroke([(21, 9), (20, 20)], -1.5, w=0.8)
    s.px(path([(16, 8), (16, 21)]), LINEN, 2).o(ol=False)                                  # the centre seam
    s.px([(14, 11), (14, 14), (14, 17)], BRASS, 6).o(ol=False)                             # pins
    s.ell(16, 5, 2.6, 2.2, OAK, lo=2, hi=6)                                                # the neck knob
    s.line([(16, 21.6), (16, 28)], 1.8, OAK, lo=2, hi=6)                                   # the pole
    s.line([(16, 27), (8, 30.4)], 1.6, OAK, lo=1, hi=5)
    s.line([(16, 27), (24, 30.4)], 1.6, OAK, lo=1, hi=5)
    s.line([(16, 27), (16, 30.8)], 1.6, OAK, lo=2, hi=6)


@fin("room style kit", "item_room_style_kit", None)
def _(s):
    """Silhouette: a tall roll of blue wall-cloth sewn with gold diamonds, standing, with a short stack of three square
    floor tiles at its foot, pale stone on dark wood on pale stone. Everything needed to redo one room."""
    s.poly([(5, 4), (17, 4), (17, 27), (5, 27)], FADEDBLUE, lo=2, hi=7)
    s.ell(11, 4.4, 6, 2.2, FADEDBLUE, lo=1, hi=4)
    s.ell(11, 4.4, 2.4, 0.9, FELT, lo=0, hi=2).o(ol=False)                                 # the roll's hollow
    s.stroke([(7, 7), (7, 26)], 1.8, w=1.0)
    s.stroke([(15.6, 7), (15.6, 26)], -1.6, w=0.9)
    for y in (9, 14, 19, 24):
        s.px([(9, y), (13, y)], GOLD, 6).o(ol=False)
        s.px([(11, y + 2)], GOLD, 5).o(ol=False)
    for k, rmp in enumerate((STONE, DARKWOOD, STONE)):                                     # the tile stack, bottom first
        y = 28.6 - k * 3.4
        s.poly([(13, y), (21, y + 2), (30, y - 1), (30, y - 3.4), (22, y - 5.6), (13, y - 2.6)], rmp, lo=2, hi=7).o(tex=0.3)
        s.stroke([(13.6, y - 2.4), (21, y - 0.4), (29.6, y - 3.2)], -1.8, w=0.5)           # the tile's front edge
    s.stroke([(16, 19.4), (22, 17.6), (27, 18.8)], 1.4, w=0.6)


@fin("climber's dirk", "item_climbers_dirk", None)
def _(s):
    """Silhouette: a short broad dirk, a leaf of slate-grey steel, a stub guard, the grip wound in orange climbing
    rope and an iron ring for a pommel: the Climber's set's own off-hand. Tibia's daggers are slim and jewelled."""
    s.mute = 0.06
    s.poly([(13.4, 17), (17.6, 21), (27.6, 8), (28.6, 3.4), (24, 4.4)], SLATE, lo=2, hi=7)   # the blade
    s.stroke([(15.6, 18), (27, 5)], 1.6, w=0.5)
    s.stroke([(17, 19.6), (27.6, 7)], -1.4, w=0.5)
    s.line([(11, 15.4), (19, 23.4)], 2.2, SLATE, lo=2, hi=6)                               # the guard
    rope(s, (8.6, 25.6), (13.6, 20.4), 3.8)
    ring(s, 5.6, 28.4, 2.4)
    s.px([(27, 4)], WHITE, 7).o(ol=False)


B16 = ["first fall trophy, floor 1", "first fall trophy, floor 2", "one-of-a-kind trophy",
       "pressed marsh flower", "fallen's rest flower", "token of the moot",
       "old whiskers", "bramble berry", "mounted fish plaque", "summit flag", "trophy stand", "aquarium", "mannequin",
       "room style kit", "climber's dirk"]
BORROWS.update({"first fall trophy, floor 1": 9212, "first fall trophy, floor 2": 9212, "one-of-a-kind trophy": 5806,
                "pressed marsh flower": 2981, "fallen's rest flower": 2981, "token of the moot": 2834, "old whiskers": 901,
                "bramble berry": 3588, "mounted fish plaque": 2656, "summit flag": 2656, "trophy stand": 2786,
                "aquarium": 2796, "mannequin": 2802, "room style kit": 2790, "climber's dirk": 3290})
BATCHES["batch16"] = ("Batch 16: the First Fall trophies, keepsakes, the legendary fish and the shop's house pieces", B16,
                      [x for n in B16 for x in (BORROWS[n], n)])


# --- HB12, second part (2026-12-23): ten house pieces that give estates and manors life. First pass for the lead's
# look; none is a Tibia piece of furniture redrawn. Each sits on one tile, seen from above and in front as furniture is.
COPPERPOT = R((70, 24, 10), (255, 190, 130), (196, 104, 54))
CHEESE = R((120, 80, 10), (255, 240, 150), (236, 190, 70))
SAUSAGE = R((60, 14, 10), (230, 130, 100), (150, 50, 36))
STRAW = R((90, 60, 14), (255, 236, 150), (214, 170, 70))
DOVE = R((90, 96, 110), (255, 255, 255), (214, 220, 230))
SHARDGLOW = R((20, 70, 120), (220, 255, 255), (90, 190, 240))
HERB = R((14, 44, 20), (170, 230, 130), (60, 130, 60))
LAVENDER = R((50, 30, 90), (220, 190, 255), (140, 100, 200))
WASHBLUE = R((30, 50, 100), (220, 236, 255), (110, 150, 220))


def legs(s, pts, bottom, rmp=DARKWOOD, w=1.8):
    for x, y in pts:
        s.line([(x, y), (x, bottom)], w, rmp, lo=1, hi=5)


@fin("house kettle stand", "item_house_kettle_stand", None)
def _(s):
    """Silhouette: three thin pale-iron legs meeting at a hook, wide open so the room shows between them, a round
    copper kettle hanging under it with a curl of steam, and a ring of stones with a bright fire on the floor."""
    s.mute = 0.06
    s.ell(16, 27.6, 11.4, 3.4, STONE, lo=2, hi=6).o(tex=0.4)                               # the stone ring
    s.ell(16, 27.2, 8.0, 2.0, SOOT, lo=0, hi=2).o(ol=False)
    for x, h in ((11.6, 4.6), (16, 6.6), (20.4, 4.6)):                                     # the flames
        s.poly([(x - 2, 27.6), (x, 27.6 - h), (x + 2, 27.6)], FIRE, lo=3, hi=7).o(ol=False)
    s.px([(16, 25), (12, 26), (20, 26)], WHITE, 7).o(ol=False)
    s.px(path([(3, 28), (15, 4)]), STEEL, 4)                                               # the legs, one pixel wide
    s.px(path([(29, 28), (17, 4)]), STEEL, 3)
    s.px(path([(16, 4), (16, 9)]), STEEL, 5)                                               # the hook and chain
    s.px([(15, 3), (16, 3), (17, 3), (16, 2)], STEEL, 6)
    s.ell(16, 16.6, 6.2, 5.4, COPPERPOT, lo=2, hi=7)
    s.line(bez((11.4, 13.6), (16, 7.6), (20.6, 13.6), 10), 1.1, STEEL, lo=2, hi=5)         # the bail
    s.poly([(21.4, 15), (26.6, 12.6), (26, 14.6), (22, 18)], COPPERPOT, lo=2, hi=6)        # the spout
    s.ell(16, 11.6, 2.6, 1.2, COPPERPOT, lo=1, hi=4)                                       # the lid
    s.px([(16, 10)], BRASS, 6)
    s.stroke([(12, 14.6), (12.6, 19)], 1.8, w=0.9)
    s.px(path([(27, 10), (28, 7), (26, 5), (28, 2)]), ASHWHITE, 6)                         # steam


@fin("house pantry shelf", "item_house_pantry_shelf", None)
def _(s):
    """Silhouette: a tall open shelf of pale wood, a cheese wheel with a wedge cut out on top, jars on the middle
    board, and a string of sausages and a plait of onions hanging from pegs on its side."""
    s.poly([(5, 4), (24, 4), (24, 30), (5, 30)], OAK, lo=1, hi=5).o(tex=0.35, grain=(0, 1))
    for y0, y1 in ((6, 12.6), (14.6, 20.6), (22.6, 28.6)):
        s.poly([(7, y0), (22, y0), (22, y1), (7, y1)], DARKWOOD, lo=0, hi=3).o(ol=False)
    s.ell(12.6, 10.6, 4.6, 2.2, CHEESE, lo=3, hi=7).o(ol=False)                            # the cheese
    s.cut([(12.6, 10.6), (17.6, 8.6), (17.6, 12.6)])
    s.px([(13, 11), (14, 10)], CHEESE, 2).o(ol=False)
    s.px([(19, 10), (20, 10), (19, 11), (20, 11), (19, 9)], LICHEN, 5).o(ol=False)         # a green bottle
    for x, rmp in ((9, CREST), (13, GOLD), (17, HERB), (20.4, CREST)):                     # jars
        s.poly([(x - 1.2, 20.4), (x + 1.4, 20.4), (x + 1.4, 16.6), (x - 1.2, 16.6)], rmp, lo=3, hi=7).o(ol=False)
        s.px([(round(x), 16)], PAPER, 6).o(ol=False)
    s.ell(11, 26.6, 3.2, 1.8, CLAY, lo=3, hi=7).o(ol=False)                                # a crock
    s.ell(18, 26.6, 3.0, 1.8, STRAW, lo=3, hi=7).o(ol=False)                               # a basket of eggs
    s.px([(17, 26), (19, 26), (18, 25)], ASHWHITE, 7).o(ol=False)
    for k in range(4):                                                                     # the sausages
        s.ell(26.6 + (k % 2) * 1.6, 8 + k * 4.2, 1.7, 2.3, SAUSAGE, lo=2, hi=7)
    s.px([(26, 5), (27, 5)], CORD, 5)
    s.ell(27.6, 26.6, 2.2, 2.4, STRAW, lo=3, hi=7)                                         # an onion
    s.px([(27, 23), (28, 22)], STRAW, 2)


@fin("house map table", "item_house_map_table", None)
def _(s):
    """Silhouette: a low square table with a floor map pinned flat on it: green land, a blue river, a red route in
    stitches, a dirk stuck upright in one corner and little flag pins."""
    legs(s, ((5, 22), (26, 22), (9, 26), (22, 26)), 30.4)
    s.poly([(2, 12), (16, 5), (30, 12), (16, 24)], OAK, lo=2, hi=6).o(tex=0.3, grain=(1, 0))
    s.poly([(2, 12), (16, 24), (16, 26.4), (2, 14.4)], OAK, lo=1, hi=3)
    s.poly([(30, 12), (16, 24), (16, 26.4), (30, 14.4)], OAK, lo=0, hi=2)
    s.poly([(6, 12), (16, 7), (26, 12), (16, 21)], PAGE, lo=3, hi=7).o(ol=False)
    s.px(path([(10, 12), (14, 11), (17, 13), (21, 12)]), GLASSBLUE, 4).o(ol=False)          # the river
    s.px([(12, 14), (13, 15), (15, 16), (16, 17), (18, 16)], CREST, 5).o(ol=False)         # the route
    s.px([(14, 9), (15, 9), (18, 10), (19, 10), (11, 11)], MOSSG, 4).o(ol=False)           # woods
    s.line([(23, 12.6), (25.6, 5)], 1.4, STEEL, lo=3, hi=7)                                # the dirk
    s.px([(26, 4), (26, 3), (25, 3)], CLIMBROPE, 5)
    s.px([(9, 12), (9, 11), (9, 10)], DARKIRON, 3).o(ol=False)                             # a flag pin
    s.px([(10, 10), (11, 10)], CREST, 6).o(ol=False)
    s.px([(17, 19), (17, 18)], DARKIRON, 3).o(ol=False)
    s.px([(18, 18)], GOLD, 6).o(ol=False)


@fin("house wash stand", "item_house_wash_stand", None)
def _(s):
    """Silhouette: a slim three-legged stand with a wide white basin, a tall blue jug standing in it and a striped
    towel over a rail at the side."""
    legs(s, ((9, 16), (21, 16), (15, 18)), 30.4, OAK)
    s.line([(8, 24), (22, 24)], 1.2, OAK, lo=1, hi=4)
    s.ell(15, 14.6, 10.4, 4.6, ASHWHITE, lo=2, hi=7)
    s.ell(15, 14, 8.2, 3.0, WASHBLUE, lo=3, hi=6).o(ol=False)                              # the water
    s.stroke([(9, 13.6), (14, 12.6)], 1.8, w=0.6)
    s.poly([(13.6, 13), (18.4, 13), (19, 6), (17.6, 3), (14.4, 3), (13, 6)], WASHBLUE, lo=2, hi=7)   # the jug
    s.line(bez((18.6, 5), (22.6, 6), (19, 11), 8), 1.2, WASHBLUE, lo=2, hi=6)
    s.px([(15, 2), (16, 2), (13, 3)], ASHWHITE, 7)
    s.stroke([(14.6, 5), (14.6, 12)], 1.8, w=0.7)
    s.line([(24, 12), (29, 12)], 1.2, OAK, lo=2, hi=5)                                     # the rail
    s.poly([(24.6, 12), (28.6, 12), (28.6, 24), (24.6, 24)], ASHWHITE, lo=3, hi=7)         # the towel
    for y in (15, 18, 21):
        s.px([(25, y), (26, y), (27, y), (28, y)], CREST, 5).o(ol=False)


@fin("house hound bed", "item_house_hound_bed", None)
def _(s):
    """Silhouette: an oval bed with a thick padded rim all the way round, lower at the front, a plump blue cushion
    inside with a dent where the hound lies, a red blanket thrown over the back rim, and a big bone on the floor in
    front."""
    s.ell(16, 16.6, 14.4, 9.6, LEATHER, lo=1, hi=6).o(tex=0.3)                             # the padded rim
    s.ell(16, 17.4, 10.6, 6.2, WASHBLUE, lo=2, hi=7).o(ol=False)                           # the cushion
    s.ell(15, 17.8, 5.4, 2.8, WASHBLUE, lo=1, hi=3).o(ol=False)                            # the dent
    s.stroke([(7, 15.6), (12, 13.4), (20, 13)], 1.6, w=0.7)
    for a in range(0, 360, 30):                                                            # the rim's stitching
        s.px([(round(16 + 12.6 * math.cos(math.radians(a))), round(16.6 + 8.0 * math.sin(math.radians(a))))], LEATHER, 7).o(ol=False)
    s.poly([(17, 6.6), (27, 8.6), (30, 13.6), (25.6, 15.6), (20, 12.6), (16, 10.6)], VELVET, lo=2, hi=7)   # the blanket
    s.stroke([(19, 8.6), (27, 11)], 1.6, w=0.7)
    s.px([(26, 15), (28, 14), (30, 13)], GOLD, 6)                                          # its fringe
    s.line([(8, 28.6), (20, 28.6)], 2.2, IVORY, lo=3, hi=7)                                # the bone
    for x in (7, 21):
        s.ell(x, 27.4, 1.7, 1.5, IVORY, lo=3, hi=7)
        s.ell(x, 29.8, 1.7, 1.5, IVORY, lo=2, hi=6)


@fin("house bee skep", "item_house_bee_skep", None)
def _(s):
    """Silhouette: a coiled straw beehive, a fat dome of rings with a small dark door, on a low three-legged stool,
    with three bees in the air around it."""
    legs(s, ((8, 25), (24, 25), (16, 27)), 30.6, OAK)
    s.poly([(4, 24), (28, 24), (27, 27), (5, 27)], OAK, lo=2, hi=6).o(tex=0.3, grain=(1, 0))
    s.poly([(6, 24.4), (26, 24.4), (26, 16), (23, 9), (18.6, 5.6), (13.4, 5.6), (9, 9), (6, 16)], STRAW, lo=2, hi=7)
    for y in (9, 12.4, 15.8, 19.2, 22.4):
        s.stroke([(6.4, y + 1), (16, y + 2.2), (25.6, y + 1)], -1.6, w=0.5)
    s.stroke([(10, 9), (9, 22)], 1.6, w=1.0)
    s.ell(16, 21.6, 2.4, 2.2, DARKWOOD, lo=0, hi=1).o(ol=False)                            # the door
    s.px([(16, 4), (15, 4), (16, 3)], STRAW, 3)                                            # the top knot
    for x, y in ((27, 8), (3, 12), (22, 2)):                                               # bees
        s.px([(x, y), (x + 1, y)], GOLD, 6)
        s.px([(x + 1, y - 1)], WHITE, 7)
        s.px([(x + 2, y)], FELT, 0)


@fin("house dovecote", "item_house_dovecote", None)
def _(s):
    """Silhouette: a little white house with a red cone roof on top of a tall post, three round dark doors, a perch
    rail, one white dove sitting on the rail and another landing."""
    s.line([(16, 18), (16, 30.6)], 2.4, OAK, lo=1, hi=5)
    s.line([(11, 30.4), (21, 30.4)], 1.6, OAK, lo=1, hi=4)
    s.poly([(7, 20), (25, 20), (25, 10), (7, 10)], ASHWHITE, lo=2, hi=7)
    s.poly([(4, 11), (16, 1.6), (28, 11)], CREST, lo=2, hi=6)
    s.stroke([(7, 9.6), (16, 3)], 1.6, w=0.7)
    s.px([(16, 1), (16, 0)], GOLD, 6)
    for x in (10.6, 16, 21.4):
        s.ell(x, 14.6, 1.8, 2.2, FELT, lo=0, hi=1).o(ol=False)
    s.line([(4, 20.6), (28, 20.6)], 1.4, OAK, lo=2, hi=6)                                  # the perch
    s.ell(8, 18.4, 2.6, 1.9, DOVE, lo=3, hi=7)                                             # a dove on the rail
    s.px([(5, 17), (6, 16)], DOVE, 7)
    s.px([(4, 17)], GOLD, 5)
    s.poly([(25, 5), (30.6, 2.6), (29, 6.6), (31, 8), (26.6, 8.6)], DOVE, lo=3, hi=7)      # one landing
    s.px([(25, 7)], GOLD, 5)


@fin("house shard chime", "item_house_shard_chime", None)
def _(s):
    """Silhouette: a wooden bracket arm with a hoop hanging from it and five blue shard crystals on threads of
    different lengths under the hoop, each with a white glint: a wind chime made of Hearth Shards."""
    s.mute = 0.05
    s.line([(4, 3), (4, 12)], 2.2, DARKWOOD, lo=1, hi=5)
    s.line([(4, 4), (20, 4)], 2.0, DARKWOOD, lo=2, hi=6)
    s.line([(5, 11), (12, 5)], 1.4, DARKWOOD, lo=1, hi=4)
    s.line([(18, 5), (18, 9)], 0.9, CORD, lo=3, hi=6)
    s.ell(18, 11, 8.4, 2.4, BRASS, lo=2, hi=7)
    s.ell(18, 11, 6.0, 1.2, FELT, lo=0, hi=1).o(ol=False)
    for x, ln, h in ((11, 17, 6), (14.6, 21, 7), (18, 16, 8), (21.6, 22, 6), (25, 18, 7)):
        s.px(path([(round(x), 13), (round(x), ln)]), CORD, 4).o(ol=False)
        s.poly([(x - 1.6, ln + 1), (x, ln - 0.6), (x + 1.6, ln + 1), (x + 1.0, ln + h - 1.6), (x, ln + h), (x - 1.0, ln + h - 1.6)], SHARDGLOW, lo=2, hi=7)
        s.px([(round(x - 0.6), round(ln + 1.4))], WHITE, 7).o(ol=False)
    s.px([(27, 14), (9, 15)], WHITE, 6)


@fin("house herb rack", "item_house_herb_rack", None)
def _(s):
    """Silhouette: two slim posts and a cross pole with five loose bunches of dried herbs hanging head-down: each a
    thin bound stalk at the top that fans into a ragged grey-green head, tied with pale string; one bunch is lavender.
    A stone mortar and pestle on the floor."""
    for x in (3, 29):
        s.px(path([(x, 5), (x, 30)]), OAK, 4)
        s.px(path([(x + (1 if x < 16 else -1), 6), (x + (1 if x < 16 else -1), 30)]), OAK, 2)
    s.line([(1.6, 5), (30.4, 5)], 1.6, OAK, lo=2, hi=6)
    SAGE = R((40, 52, 40), (206, 222, 190), (122, 144, 112))
    for x, rmp, h in ((7.6, SAGE, 14), (12, HERB, 11), (16.4, LAVENDER, 13), (20.8, SAGE, 10), (25, HERB, 13)):
        xi = round(x)
        s.px(path([(xi, 6), (xi, 10)]), STRAW, 3)                                          # the bound stalks
        s.px([(xi - 1, 8), (xi + 1, 8)], ASHWHITE, 7)                                      # the string
        head = [(x - 1, 10), (x + 1, 10), (x + 3, 10 + h * 0.5), (x + 2, 9 + h), (x + 0.6, 8 + h), (x - 0.6, 9.6 + h),
                (x - 2.2, 8.6 + h), (x - 3, 10 + h * 0.5)]
        s.poly(head, rmp, lo=1, hi=6).o(tex=0.8)
        s.px([(xi - 2, round(10 + h * 0.6)), (xi + 1, round(10 + h * 0.4)), (xi, round(9 + h * 0.8))], rmp, 7).o(ol=False)   # dry tips
        s.px([(xi - 1, round(10 + h * 0.3)), (xi + 2, round(10 + h * 0.7))], rmp, 0).o(ol=False)
    s.ell(16, 28.6, 4.4, 2.2, STONE, lo=2, hi=6)                                           # the mortar
    s.ell(16, 27.8, 3.0, 1.0, STONE, lo=0, hi=2).o(ol=False)
    s.line([(17, 28), (21, 24.6)], 1.4, STONE, lo=3, hi=7)                                 # the pestle


@fin("house clothes line", "item_house_clothes_line", None)
def _(s):
    """Silhouette: two forked poles with a sagging line between them and washing pegged on it: a white shirt with its
    arms out, a red sock, a blue cloth; a wicker basket at the foot of one pole."""
    for x in (3.6, 28.4):
        s.line([(x, 4), (x, 30.6)], 1.8, OAK, lo=1, hi=5)
        s.px([(round(x - 1), 3), (round(x + 1), 3)], OAK, 4)
    line = bez((3.6, 5), (16, 10), (28.4, 5), 14)
    s.line(line, 0.9, CORD, lo=3, hi=6)
    s.poly([(7, 8), (15, 9.6), (15, 13), (13.4, 13), (13.4, 20), (8.6, 20), (8.6, 12), (7, 11.6)], ASHWHITE, lo=3, hi=7)   # the shirt
    s.stroke([(9.6, 12), (9.6, 19)], -1.2, w=0.5)
    s.px([(11, 10), (11, 11), (11, 12)], PEWTER, 2).o(ol=False)
    s.poly([(17, 9.8), (19.6, 9.6), (19.6, 15.6), (21.6, 16.6), (21, 18.4), (17, 17.6)], CREST, lo=2, hi=7)   # the sock
    s.poly([(22.4, 9), (27, 7.6), (27, 17), (22.4, 18)], WASHBLUE, lo=2, hi=7)             # the cloth
    s.stroke([(23.4, 10), (23.4, 17)], 1.4, w=0.6)
    s.px([(8, 8), (14, 9), (18, 9), (23, 8), (26, 7)], OAK, 6)                             # pegs
    s.ell(8.6, 27.6, 4.6, 2.8, STRAW, lo=2, hi=6).o(tex=0.6)                               # the basket
    s.ell(8.6, 26.6, 3.2, 1.4, ASHWHITE, lo=4, hi=7).o(ol=False)


HB12 = ["house kettle stand", "house pantry shelf", "house map table", "house wash stand", "house hound bed",
        "house bee skep", "house dovecote", "house shard chime", "house herb rack", "house clothes line"]
BATCHES["hb12"] = ("HB12: ten house pieces that give estates and manors life (first pass, for the lead)", HB12, HB12)


# --- Batch 17 (2026-12-23): the First Climb's papers, the Seal of the Archive, the reward keepsakes and the sunken purse.
# Batch 18: Floor 1's six fish, Floor 2's two brews and the Mastery Respec Scroll. For the lead's look; not installed.
GLASS, INK = SK.GLASS, SK.INK
INKBLACK = R((10, 10, 20), (120, 120, 150), (40, 40, 60))
WAX = R((50, 6, 10), (240, 110, 100), (150, 24, 30))
BOOKHIDE = R((30, 16, 10), (190, 130, 90), (96, 56, 34))
RUB = R((60, 60, 64), (236, 236, 230), (150, 150, 150))
FLOUR = R((150, 140, 120), (255, 255, 250), (236, 230, 214))
WEED = R((10, 40, 20), (130, 200, 110), (40, 110, 60))
SOGGY = R((30, 24, 20), (170, 140, 110), (90, 70, 54))
MINNOW = R((60, 36, 20), (255, 214, 150), (214, 130, 70))
PERCH = R((30, 50, 20), (220, 230, 130), (120, 150, 60))
CARP = R((70, 76, 90), (250, 252, 255), (176, 186, 204))
MUDSKIP = R((40, 30, 20), (200, 180, 130), (120, 96, 66))
TROUT = R((110, 60, 6), (255, 244, 150), (240, 180, 40))
EEL = R((16, 20, 60), (190, 220, 255), (60, 80, 170))
BREWRED = R((70, 6, 10), (255, 140, 120), (200, 30, 36))
BREWBLUE = R((14, 20, 90), (170, 200, 255), (50, 80, 220))


@fin("first climb record page", "item_fc_record_page", None)
def _(s):
    """Silhouette: one journal page torn from its book: a ragged left edge with binding holes, a scorched and missing
    bottom corner, close lines of brown ink and a thumb smudge. Tibia's scroll is a clean roll; ours is a survivor."""
    s.poly([(8, 3), (26, 4.6), (27, 22), (21, 29), (7, 28), (8.6, 22), (7, 16), (8.6, 10)], PAGE, lo=3, hi=7).o(tex=0.15)
    s.cut([(27, 22), (21, 29), (27.6, 29.6)])
    s.px(path([(22, 28), (24, 25), (27, 23)]), SCORCH, 2).o(ol=False)                       # the burnt edge
    s.px([(23, 27), (25, 25), (26, 24)], SCORCH, 0).o(ol=False)
    for y in (7, 10, 13, 16, 19, 22):
        s.px([(x, y) for x in range(11, 24 if y < 20 else 20) if (x + y) % 5 != 0], INK, 2).o(ol=False)
    s.px([(9, 6), (9, 13), (9, 20), (9, 26)], FELT, 0).o(ol=False)                         # binding holes
    s.ell(21, 12, 2.0, 2.4, PAGE, lo=1, hi=3).o(ol=False)                                  # the thumb smudge


@fin("first climb unsent letter", "item_fc_unsent_letter", None)
def _(s):
    """Silhouette: a letter folded in three and never opened: a fat packet seen at an angle, a dark red wax seal in
    the middle with a cord under it, a name in two short ink lines. Tibia's document is a flat sheet with a ribbon."""
    s.poly([(3, 13), (18, 5), (29, 13), (15, 23)], PAGE, lo=3, hi=7)
    s.poly([(3, 13), (15, 23), (15, 26.4), (3, 16.4)], PAGE, lo=1, hi=4)
    s.poly([(29, 13), (15, 23), (15, 26.4), (29, 16.4)], PAGE, lo=0, hi=3)
    s.stroke([(9, 10), (21, 17)], -1.4, w=0.5)                                             # the fold
    s.px(path([(4, 14), (28, 14)]), CORD, 4).o(ol=False)                                   # the cord
    s.ell(16, 14, 3.4, 2.6, WAX, lo=2, hi=7)
    s.px([(15, 13), (17, 14), (16, 15)], WAX, 1).o(ol=False)                               # the stamp
    s.px([(15, 13)], WHITE, 6).o(ol=False)
    s.px([(19, 8), (20, 9), (21, 9), (23, 10), (24, 11)], INK, 2).o(ol=False)              # the name


@fin("first climb watch log", "item_fc_watch_log", None)
def _(s):
    """Silhouette: a thick battered log book lying at an angle, a wide leather strap and iron buckle round it, swollen
    pages, a red marker ribbon hanging out and a corner chewed away. Tibia's books are slim and neat."""
    s.poly([(4, 12), (19, 5), (29, 11), (14, 19)], BOOKHIDE, lo=2, hi=6).o(tex=0.35)       # the cover
    s.poly([(4, 12), (14, 19), (14, 26.6), (4, 19.6)], PAGE, lo=2, hi=6)                   # the page block
    s.poly([(29, 11), (14, 19), (14, 26.6), (29, 18.6)], PAGE, lo=1, hi=4)
    for k in (21, 23, 25):
        s.stroke([(5, k - 7), (14, k), (28.6, k - 8)], -1.2, w=0.4)                        # page edges
    s.poly([(4, 19.6), (14, 26.6), (14, 28.4), (4, 21.4)], BOOKHIDE, lo=1, hi=4)           # the back cover
    s.poly([(29, 18.6), (14, 26.6), (14, 28.4), (29, 20.4)], BOOKHIDE, lo=0, hi=3)
    s.poly([(10, 9.4), (13, 8), (23.6, 14), (23.6, 23.4), (20.6, 25), (20.6, 15.6)], LEATHER, lo=1, hi=5)   # the strap
    s.poly([(20.4, 18), (23.8, 16.4), (23.8, 19.6), (20.4, 21.2)], DARKIRON, lo=3, hi=7)   # the buckle
    s.px(path([(8, 22), (7, 26), (8, 30)]), WAX, 5)                                        # the marker ribbon
    s.px(path([(9, 23), (9, 29)]), WAX, 3)
    s.cut([(29, 11), (26, 9.2), (26.6, 12.6)])                                             # the chewed corner


@fin("seal of the archive", "item_archive_seal", None)
def _(s):
    """Silhouette: a big round disc of blue-black wax pressed with a tower, hanging from two parchment tails with a
    plaited cord through it. Tibia's document is a sheet; the Archive's word is the seal itself."""
    s.poly([(9, 2), (14, 2), (15, 12), (11, 12)], PAGE, lo=3, hi=7)                         # the parchment tails
    s.poly([(18, 2), (23, 2), (21, 12), (17, 12)], PAGE, lo=2, hi=6)
    s.px(path([(15, 2), (16, 10)]) + path([(17, 2), (16, 10)]), CORD, 5)                   # the cord
    s.ell(16, 20, 10.4, 9.6, INKBLACK, lo=2, hi=7)
    s.line(oval(16, 20, 7.6, 6.8), 0.9, INKBLACK, lo=0, hi=2).o(ol=False)                  # the pressed ring
    s.poly([(13.6, 25), (18.4, 25), (18.4, 17), (19.4, 17), (19.4, 15), (17.6, 15), (17.6, 16), (16.6, 16), (16.6, 15),
            (15.4, 15), (15.4, 16), (14.4, 16), (14.4, 15), (12.6, 15), (12.6, 17), (13.6, 17)], INKBLACK, lo=4, hi=7).o(ol=False)   # the tower
    s.px([(16, 22), (16, 23)], INKBLACK, 0).o(ol=False)                                    # its door
    s.stroke([(9, 15), (12, 12.6)], 1.8, w=0.8)
    s.px([(25, 26), (26, 24), (7, 26)], INKBLACK, 1)                                       # squeezed-out wax


@fin("teodric's watch whistle", "item_teodrics_whistle", None)
def _(s):
    """Silhouette: a long tin patrol whistle, a straight tube with a slanted mouthpiece and one square window, a ring
    at the end and a loop of faded red lanyard. Tibia's whistle is a small round pea-whistle."""
    s.line(bez((24, 22), (31, 30), (16, 31), 12) + bez((16, 31), (6, 30), (12, 22), 10)[1:], 1.2, FADEDRED, lo=2, hi=6)   # the lanyard
    s.line([(8, 20), (26, 8)], 5.2, TIN, lo=2, hi=7)
    s.poly([(24, 6), (30.6, 3), (30, 7.6), (27, 10.4)], TIN, lo=3, hi=7)                   # the mouthpiece
    s.stroke([(9, 17.4), (26, 6)], 1.8, w=0.6)
    s.poly([(19, 10), (22, 8.2), (23.4, 10.4), (20.4, 12.2)], FELT, lo=0, hi=1).o(ol=False)   # the window
    s.line([(11, 15.4), (13.6, 19.6)], 1.0, TIN, lo=0, hi=2).o(ol=False)                   # a seam
    ring(s, 7, 21.4, 2.6)
    s.px([(30, 3)], WHITE, 7).o(ol=False)


@fin("agna's flour scoop", "item_agnas_flour_scoop", None)
def _(s):
    """Silhouette: a deep wooden scoop carved from one piece, a short thick handle with a thumb groove and a heap of
    white flour in the bowl, a dusting on the floor. Tibia's spoon is a small metal one."""
    s.line([(4, 26), (12, 19)], 4.2, OAK, lo=2, hi=6).o(tex=0.3)                           # the handle
    s.poly([(10, 21), (15, 10), (26, 5), (29.6, 9), (24, 20), (14, 25)], OAK, lo=1, hi=6).o(tex=0.3, grain=(1, -1))
    s.poly([(14, 20.6), (17, 12), (25, 8), (27, 10.4), (22.6, 18.6), (15.6, 22)], FLOUR, lo=3, hi=7).o(ol=False)   # the flour
    s.ell(20, 14.6, 3.6, 2.6, FLOUR, lo=5, hi=7).o(ol=False)
    s.stroke([(15.6, 21), (23, 18)], -1.4, w=0.5)
    s.px([(6, 24), (7, 23)], OAK, 1).o(ol=False)                                           # the thumb groove
    s.px([(26, 22), (28, 24), (23, 25), (29, 20)], FLOUR, 6)                               # spilt flour
    s.ell(3.6, 26.6, 1.8, 1.8, OAK, lo=2, hi=5)


@fin("pay chest lock", "item_pay_chest_lock", None)
def _(s):
    """Silhouette: a heavy square padlock of black iron with a brass keyhole plate, its thick shackle sawn through and
    bent open, bright metal at the cut. Tibia's old lock is whole and round."""
    s.line(bez((10, 15), (9, 3), (20, 4), 12), 3.0, DARKIRON, lo=2, hi=6)                  # the shackle, left arm
    s.line([(22.6, 15), (23.6, 10)], 3.0, DARKIRON, lo=2, hi=6)                            # the sawn stub
    s.px([(22, 9), (23, 9), (24, 9), (20, 4), (21, 5)], WHITE, 7).o(ol=False)              # bright cuts
    s.poly([(5, 14), (27, 14), (28, 29.6), (4, 29.6)], DARKIRON, lo=1, hi=6).o(tex=0.3)
    s.stroke([(6.6, 16), (6, 28)], 1.6, w=0.9)
    for x, y in ((7, 16), (25, 16), (6, 27), (26, 27)):
        s.px([(x, y)], STEEL, 7).o(ol=False)                                               # rivets
    s.poly([(12, 17.6), (20, 17.6), (20, 27), (12, 27)], BRASS, lo=2, hi=7).o(ol=False)    # the keyhole plate
    s.ell(16, 20.8, 1.6, 1.6, FELT, lo=0, hi=1).o(ol=False)
    s.px([(16, 22), (16, 23), (16, 24)], FELT, 0).o(ol=False)


@fin("rearguard's inkwell", "item_rearguards_inkwell", None)
def _(s):
    """Silhouette: a squat eight-sided travelling inkwell of dark glass in a pewter collar, its hinged lid open, bone
    dry, with a snapped quill standing in it. Tibia's inkwell is a small round pot with a whole feather."""
    s.poly([(6, 17), (10, 14), (22, 14), (26, 17), (26, 26), (22, 29.6), (10, 29.6), (6, 26)], INKBLACK, lo=1, hi=6)
    s.stroke([(8, 18), (8, 26)], 1.8, w=1.0)
    s.stroke([(13, 16), (13, 28)], -1.2, w=0.5)
    s.stroke([(19, 16), (19, 28)], -1.2, w=0.5)
    s.poly([(10, 14), (22, 14), (21, 10.6), (11, 10.6)], PEWTER, lo=2, hi=7)               # the collar
    s.ell(16, 10.6, 4.4, 1.4, FELT, lo=0, hi=1).o(ol=False)                                # the dry mouth
    s.poly([(21, 10.6), (27.6, 6.6), (28.6, 9), (22, 13)], PEWTER, lo=3, hi=7)             # the lid, thrown open
    s.line([(16, 11), (13.6, 3.6)], 1.2, ASHWHITE, lo=3, hi=7)                             # the quill's shaft
    s.poly([(13.6, 6), (10.4, 3), (12, 1), (14.4, 3)], ASHWHITE, lo=3, hi=7)               # what is left of its vane
    s.px([(13, 3), (14, 2)], PEWTER, 2)                                                    # the snapped end


@fin("monument rubbing", "item_monument_rubbing", None)
def _(s):
    """Silhouette: a tall sheet rubbed grey with charcoal, pale ghost letters showing through in three rows where the
    stone was carved, curling at the foot, with the worn stub of charcoal lying on it."""
    s.poly([(7, 2.6), (25, 3.6), (26, 25), (22, 29), (6, 27.6)], PAGE, lo=3, hi=7)
    s.poly([(9, 5.6), (23, 6.4), (23.6, 23), (9, 22.6)], RUB, lo=1, hi=4).o(ol=False, tex=0.9)   # the rubbed field
    for y, xs in ((9, (11, 12, 14, 16, 17, 20)), (13, (11, 13, 14, 17, 19, 20, 21)), (17, (12, 13, 16, 18, 19))):
        s.px([(x, y) for x in xs] + [(x, y + 1) for x in xs[::2]], PAGE, 7).o(ol=False)    # the ghost letters
    s.poly([(26, 25), (22, 29), (22.6, 25.6)], PAGE, lo=1, hi=4)                           # the curl
    s.line([(12, 26.6), (18, 24.6)], 2.0, CHARCOAL, lo=1, hi=5)                            # the charcoal stub
    s.px([(19, 24), (20, 25), (21, 23)], CHARCOAL, 2).o(ol=False)                          # its dust


@fin("sunken purse", "item_sunken_purse", None)
def _(s):
    """Silhouette: a soggy drawstring purse slumped on its side, green weed trailing over it, a barnacle on its flank
    and two gold coins spilling from the loose mouth. Not Tibia's coins: what held them."""
    s.ell(14, 20.6, 10.6, 8.2, SOGGY, lo=1, hi=6).o(tex=0.35)
    s.poly([(20, 13), (27, 8), (30, 12), (25, 18)], SOGGY, lo=2, hi=6)                     # the gathered neck
    s.px(path([(22, 12), (26, 16)]), CORD, 5).o(ol=False)                                  # the drawstring
    s.px(path([(26, 16), (30, 18), (29, 22)]), CORD, 4)
    s.stroke([(7, 17), (12, 14.6)], 1.6, w=0.9)
    s.stroke([(8, 25), (18, 26.6)], -1.6, w=0.8)
    s.line(bez((6, 16), (12, 12), (17, 22), 10), (2.2, 1.0), WEED, lo=2, hi=6)             # the weed
    s.line(bez((10, 14), (14, 20), (10, 27), 8), (1.6, 0.8), WEED, lo=1, hi=5)
    s.ell(17.6, 22, 2.0, 1.6, ASHWHITE, lo=2, hi=6)                                        # the barnacle
    s.px([(18, 22)], FELT, 0).o(ol=False)
    s.ell(28, 26.6, 2.6, 1.6, GOLD, lo=3, hi=7)                                            # the coins
    s.ell(24.6, 28.6, 2.6, 1.6, GOLD, lo=2, hi=6)
    s.px([(27, 26)], WHITE, 7).o(ol=False)


def wline(s, pts, w, rmp, **k):
    """s.line with more than two widths along the curve: the curve is cut into equal runs, one per pair of widths."""
    if len(w) == 2:
        return s.line(pts, w, rmp, **k)
    n, runs = len(pts) - 1, len(w) - 1
    for r in range(runs):
        i0, i1 = r * n // runs, (r + 1) * n // runs
        s.line(pts[i0:i1 + 1], (w[r], w[r + 1]), rmp, **k)
    return s


def fishbody(s, rmp, head, tail, girth, bend=0.0, tl=4.0, tw=3.4, lo=2, hi=7):
    """A fish as one clean shape: a lens from the snout at `head` to the tail root at `tail`, `girth` its half depth,
    `bend` how far the middle bows off the line (minus bows up), and a forked tail of length tl and half-spread tw.
    Returns at(t, side): the point at t along the fish (0 snout, 1 tail root), side -1..1 across it, for fins and marks."""
    (x0, y0), (x1, y1) = head, tail
    L = math.hypot(x1 - x0, y1 - y0); dx, dy = (x1 - x0) / L, (y1 - y0) / L
    nx, ny = -dy, dx
    if ny < 0:
        nx, ny = -nx, -ny                                                                  # side +1 is always the belly

    def half(t):
        v = girth * math.sin(math.pi * (0.07 + 0.93 * t) ** 0.72) ** 0.85
        return max(v, girth * 0.24) if t > 0.5 else v

    def at(t, side=0.0):
        off = bend * math.sin(math.pi * t) + side * half(t)
        return (x0 + dx * L * t + nx * off, y0 + dy * L * t + ny * off)
    ts = [i / 14 for i in range(15)]
    s.poly([at(t, -1) for t in ts] + [at(t, 1) for t in reversed(ts)], rmp, lo=lo, hi=hi)
    ex, ey = at(1.0)
    s.poly([at(0.96, -1), (ex + dx * tl - nx * tw, ey + dy * tl - ny * tw), (ex + dx * tl * 0.45, ey + dy * tl * 0.45),
            (ex + dx * tl + nx * tw, ey + dy * tl + ny * tw), at(0.96, 1)], rmp, lo=max(0, lo - 1), hi=hi - 2)
    s.stroke([at(t, -0.55) for t in ts[2:12]], -1.4, w=0.7)                                # the dark back
    s.stroke([at(t, 0.6) for t in ts[2:11]], 1.8, w=0.7)                                   # the pale belly
    gx, gy = at(0.24, -0.6); hx, hy = at(0.26, 0.6)
    s.px(path([(round(gx), round(gy)), (round(hx), round(hy))]), rmp, max(0, lo - 1)).o(ol=False)   # the gill
    ex, ey = at(0.12, -0.3)
    s.px([(round(ex), round(ey))], FELT, 0).o(ol=False)                                    # the eye
    return at


def _rp(p):
    return (round(p[0]), round(p[1]))


def fishfinish(s, rmp, at, rows=(-0.5, -0.05, 0.4), t0=0.32, t1=0.86, scale=2, back=7, belly=None, eye=(0.12, -0.3),
               ring=None, tl=0, tw=0, gap=2.0):
    """The detail pass every fish gets (Jay, 2026-12-24: "it could use a little more detail"): rows of scales set
    brick-fashion, a lit line along the back and a shaded one under the belly, tail rays, and an eye with a pale ring
    and a highlight. belly = (ramp, tone) when the belly has its own colour."""
    (ax, ay), (bx, by) = at(0.0), at(1.0)
    L = math.hypot(bx - ax, by - ay)
    step = gap / L
    for i, row in enumerate(rows):                                                         # the scale rows
        t = t0 + (step / 2 if i % 2 else 0)
        while t <= t1:
            s.px([_rp(at(t, row))], rmp, scale).o(ol=False)
            t += step
    s.px(sorted({_rp(at(k / 40, -0.82)) for k in range(9, 28)}), rmp, back).o(ol=False)     # the lit back
    br, bt = belly or (rmp, 1)
    s.px(sorted({_rp(at(k / 40, 0.9)) for k in range(12, 32)}), br, bt).o(ol=False)         # the shaded belly
    if tl:                                                                                 # tail rays
        (px_, py_) = at(0.9)
        d = math.hypot(bx - px_, by - py_) or 1.0
        dx, dy = (bx - px_) / d, (by - py_) / d
        nx, ny = -dy, dx
        for f in (-0.62, -0.3, 0.3, 0.62):
            s.px(path([_rp((bx + dx * 1.2, by + dy * 1.2)), _rp((bx + dx * tl * 0.82 + nx * tw * f, by + dy * tl * 0.82 + ny * tw * f))]),
                 rmp, 1).o(ol=False)
    if eye:
        ex, ey = _rp(at(*eye))
        if ring:
            s.px([(ex - 1, ey), (ex + 1, ey), (ex, ey + 1), (ex, ey - 1)], ring[0], ring[1]).o(ol=False)
        s.px([(ex, ey)], FELT, 0).o(ol=False)
        s.px([(ex - 1, ey - 1)], WHITE, 7).o(ol=False)


def rayfin(s, rmp, a, apex, b, lo=1, hi=5, rays=3, tone=0):
    """A fin as a triangle a-apex-b with its rays drawn in."""
    s.poly([a, apex, b], rmp, lo=lo, hi=hi)
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    for k in range(rays):
        f = (k + 1) / (rays + 1)
        rx, ry = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
        tx, ty = apex[0] + (rx - mx) * 0.45, apex[1] + (ry - my) * 0.45
        s.px(path([_rp((rx, ry)), _rp((rx + (tx - rx) * 0.8, ry + (ty - ry) * 0.8))]), rmp, tone).o(ol=False)


def fish(s, rmp, a, c, b, w, tail=4.0, belly=1.8, fins=((0.45, -1, 3.0),), eye=True):
    """A fish lying along the curve a-c-b (head at a): body widths w along it, a forked tail, fins as (place 0..1,
    side -1 back / +1 belly, size), a pale belly stroke and an eye. Each fish gets its own curve, girth and fins."""
    body = bez(a, c, b, 22)
    wline(s, body, w, rmp, lo=2, hi=7)
    (x1, y1), (x0, y0) = body[-1], body[-4]
    dx, dy = x1 - x0, y1 - y0
    n = max(0.01, math.hypot(dx, dy)); dx, dy = dx / n, dy / n
    s.poly([(x1 - dx, y1 - dy), (x1 + dx * tail - dy * tail * 0.8, y1 + dy * tail + dx * tail * 0.8), (x1 + dx * tail * 0.4, y1 + dy * tail * 0.4),
            (x1 + dx * tail + dy * tail * 0.8, y1 + dy * tail - dx * tail * 0.8)], rmp, lo=1, hi=5)
    for t, side, size in fins:
        i = int(t * 21); x, y = body[i]; xa, ya = body[min(21, i + 3)]
        ux, uy = xa - x, ya - y; m = max(0.01, math.hypot(ux, uy)); ux, uy = ux / m, uy / m
        px_, py_ = -uy * side, ux * side
        if py_ > 0 and side < 0 or py_ < 0 and side > 0:
            px_, py_ = -px_, -py_
        s.poly([(x, y), (x + ux * size + px_ * size, y + uy * size + py_ * size), (x + ux * size * 1.6, y + uy * size * 1.6)], rmp, lo=1, hi=4)
    s.stroke([(x, y + belly) for x, y in body[3:17]], 1.8, w=0.8)
    s.stroke([(x, y - belly) for x, y in body[3:17]], -1.4, w=0.7)
    if eye:
        ex, ey = body[1]
        s.px([(round(ex), round(ey - 1))], FELT, 0).o(ol=False)
    return body


@fin("hearth minnow", "item_hearth_minnow", None)
def _(s):
    """Silhouette: three tiny copper minnows in a loose shoal, each a clear little fish with a forked tail, all nosing
    down-left. Tibia's fish is one grey fish; the commonest catch on Floor 1 comes by the handful."""
    for head, tail in (((4, 12), (17, 5)), ((9, 21), (23, 13)), ((6, 29), (19, 23))):
        at = fishbody(s, MINNOW, head, tail, 2.4, tl=3.6, tw=2.6)
        x, y = at(0.5, 0.2)
        s.px([(round(x), round(y)), (round(x + 2), round(y - 1))], WHITE, 7).o(ol=False)
    s.px([(26, 22), (28, 26), (24, 28)], GLASSBLUE, 6)                                      # drops


@fin("river perch", "item_river_perch", None)
def _(s):
    """Silhouette: a long olive perch in the same slanted side lie as the trout, nose down-left and tail up-right, a
    spiked back fin in two sails, four clear dark bars across its side and red lower fins and tail tip."""
    PERCHY = R((26, 44, 18), (232, 236, 150), (134, 158, 62))
    at = fishbody(s, PERCHY, (3, 24), (25, 10), 4.8, bend=-1.6, tl=5.4, tw=4.2)
    a, b, c, d = at(0.28, -1), at(0.52, -1), at(0.58, -1), at(0.8, -1)
    s.poly([a, (a[0] - 1.0, a[1] - 5.4), (a[0] + 2.4, a[1] - 4.4), (a[0] + 2.6, a[1] - 7.0), (b[0] - 0.4, b[1] - 4.6), b], PERCHY, lo=1, hi=4)   # the spiked sail
    s.poly([c, (c[0] + 0.6, c[1] - 3.6), (d[0], d[1] - 2.0), d], PERCHY, lo=1, hi=4)        # the soft sail
    for t in (0.34, 0.47, 0.6, 0.73):
        p, q = at(t, -0.95), at(t + 0.02, 0.1)
        s.px(path([(round(p[0]), round(p[1])), (round(q[0]), round(q[1]))]), FELT, 1).o(ol=False)   # the bars
    for t, size in ((0.34, 3.6), (0.56, 3.0)):
        x, y = at(t, 1)
        s.poly([(x, y), (x + 0.4, y + size), (x + 3.0, y + size * 0.4), (x + 2.6, y - 0.6)], CREST, lo=3, hi=7)   # red lower fins
    x, y = at(1.0)
    s.px([(round(x + 3), round(y + 1)), (round(x + 4), round(y + 2)), (round(x + 1), round(y - 4))], CREST, 6).o(ol=False)   # red in the tail
    s.px([(round(at(0.12, -0.3)[0]), round(at(0.12, -0.3)[1]) - 1)], GOLD, 7).o(ol=False)   # the gold eye ring


@fin("silver carp", "item_silver_carp", None)
def _(s):
    """Silhouette: a long heavy silver carp bowed upward, nose down-left and tail up-right, big scales picked out in
    two rows, a low back fin and a short barbel at the lip. Tibia's salmon is a pink cut of fish."""
    at = fishbody(s, CARP, (3, 25), (25, 9), 5.6, bend=-2.6, tl=5.6, tw=4.4)
    s.poly([at(0.36, -1), at(0.5, -1.9), at(0.7, -1)], CARP, lo=1, hi=4)                    # the back fin
    s.poly([at(0.4, 1), at(0.5, 1.8), at(0.58, 1)], CARP, lo=1, hi=4)
    for row in (-0.25, 0.25):
        for t in (0.34, 0.44, 0.54, 0.64, 0.74):
            x, y = at(t + (0.05 if row > 0 else 0), row)
            s.px([(round(x), round(y))], CARP, 1).o(ol=False)                              # the scales
            s.px([(round(x - 1), round(y))], WHITE, 7).o(ol=False)
    s.px([(2, 26), (2, 27)], PINK, 4)                                                      # the barbel


@fin("mudskipper", "item_mudskipper", None)
def _(s):
    """Silhouette: a low long wet-grey fish flat on its belly, a blunt head at the left with two bulging eyes standing
    on top, a tall sail fin raised on its back, two front fins planted like little arms, pale speckles all over."""
    WETMUD = R((34, 38, 40), (214, 222, 214), (112, 120, 116))
    s.poly([(2, 21), (3, 17.6), (7, 16), (14, 16.6), (22, 19), (27, 21.6), (27, 23.6), (20, 25), (10, 25.4), (4, 24.6)], WETMUD, lo=2, hi=7)   # the body
    s.poly([(26, 21), (31, 18), (30, 22.6), (31, 26.6), (26, 24)], WETMUD, lo=1, hi=5)       # the tail
    s.poly([(12, 16.6), (13, 7), (16, 9.6), (18, 7.6), (20, 11), (21.6, 18.6)], WETMUD, lo=1, hi=5)   # the raised sail
    s.px(path([(14, 9), (14, 15)]) + path([(17, 10), (18, 16)]), WETMUD, 0).o(ol=False)     # its rays
    s.px([(15, 11), (19, 12), (16, 14)], GLASSBLUE, 6).o(ol=False)                          # its blue flecks
    for x in (4, 10):                                                                       # the bulging eyes, a gap between
        s.ell(x, 13.6, 2.2, 2.4, WETMUD, lo=3, hi=6)
        s.px([(x - 1, 12), (x, 12), (x + 1, 12), (x - 1, 13)], ASHWHITE, 6).o(ol=False)        # the pale rim, lit from the left
        s.px([(x + 1, 13), (x - 1, 14), (x, 14), (x + 1, 14)], WETMUD, 3).o(ol=False)
        s.px([(x, 13)], FELT, 0).o(ol=False)                                               # the pupil
    s.px(path([(2, 21), (7, 22)]), WETMUD, 0).o(ol=False)                                   # the wide mouth
    s.poly([(8, 23), (12, 23.6), (9, 28.6), (4, 29.6), (5, 27.6)], WETMUD, lo=2, hi=6)      # the near arm
    s.px([(3, 30), (5, 30), (7, 29)], WETMUD, 7)                                            # its fingers
    s.poly([(14, 24.6), (17, 24.6), (17, 28.6), (13, 29.6)], WETMUD, lo=1, hi=4)            # the far arm
    s.stroke([(5, 18), (13, 18.6), (22, 21)], 1.8, w=0.7)                                   # the wet shine
    s.px([(10, 20), (13, 22), (16, 20), (19, 23), (22, 22), (7, 19), (24, 23)], WHITE, 6).o(ol=False)   # pale speckles
    s.px([(21, 29), (25, 30), (28, 29)], MUD, 4)


@fin("golden trout", "item_golden_trout", None)
def _(s):
    """Silhouette: a slim bright-gold trout leaping, nose up-left and tail down-right, bowed over its back, a rose
    stripe along its side, dark spots on the back and two drops flying off the tail. Tibia's trout lies flat."""
    s.mute = 0.05
    at = fishbody(s, TROUT, (4, 9), (25, 23), 4.4, bend=-3.0, tl=5.0, tw=4.0)
    s.poly([at(0.4, -1), at(0.5, -2.0), at(0.62, -1)], TROUT, lo=1, hi=5)                   # the back fin
    s.poly([at(0.45, 1), at(0.56, 1.9), at(0.6, 1)], TROUT, lo=1, hi=5)
    s.px([(round(x), round(y)) for x, y in (at(t / 20, 0.15) for t in range(6, 18))], PINK, 4).o(ol=False)   # the rose stripe
    s.px([(round(x), round(y)) for x, y in (at(t, -0.55) for t in (0.34, 0.46, 0.58, 0.7, 0.8))], DARKWOOD, 2).o(ol=False)
    s.px([(29, 18), (31, 22), (24, 30)], GLASSBLUE, 6)


@fin("moonscale eel", "item_moonscale_eel", None)
def _(s):
    """Silhouette: a long night-blue eel tied in one loose loop, a pale ribbon fin along its whole back and a line of
    moon-white scales shining down its side. Tibia's pike is a straight green fish."""
    s.mute = 0.05
    body = bez((4, 9), (16, 2), (25, 10), 12) + bez((25, 10), (31, 20), (17, 24), 12)[1:] + bez((17, 24), (6, 27), (9, 16), 10)[1:] + bez((9, 16), (12, 10), (20, 15), 8)[1:]
    wline(s, body, (4.6, 4.2, 3.2, 1.2), EEL, lo=2, hi=7)
    s.stroke([(x, y - 1.2) for x, y in body[2:30]], 1.2, w=0.5)                            # the ribbon fin
    for i in range(3, 34, 3):
        x, y = body[i]
        s.px([(round(x), round(y))], WHITE, 7).o(ol=False)                                 # the moon scales
    s.px([(5, 8)], GOLD, 7).o(ol=False)                                                    # the eye
    s.px([(3, 10), (2, 10)], EEL, 1)
    s.px([(20, 15), (21, 16)], EEL, 6)


@fin("horn brew", "item_horn_brew", None)
def _(s):
    """Silhouette: a drinking horn turned into a flask: a short curved horn, wide end up with a fat cork, bound with
    two leather bands, red brew showing through a worn-thin window in its side. Tibia's potions are glass vials."""
    horn = bez((23, 5), (25, 20), (8, 28), 20)
    wline(s, horn, (9.6, 8.0, 1.2), HORN, lo=2, hi=7)
    s.line(horn[3:11], (5.4, 4.4), BREWRED, lo=3, hi=7).o(ol=False)                        # the brew, through the thin horn
    s.stroke([(x - 2.4, y - 0.6) for x, y in horn[2:14]], 1.6, w=0.6)
    for i in (2, 12):
        x, y = horn[i]
        s.line([(x - 5, y + 1.2), (x + 5, y - 1.2)], 1.6, LEATHER, lo=1, hi=5)             # the bands
    s.ell(22.8, 4.6, 4.2, 2.6, OAK, lo=2, hi=6)                                            # the cork
    s.px([(21, 4), (23, 3)], OAK, 7).o(ol=False)
    s.px(path([(27, 8), (30, 14), (27, 20)]), CORD, 4)                                     # a carrying cord
    s.px([(21, 12)], WHITE, 7).o(ol=False)


@fin("crown draught", "item_crown_draught", None)
def _(s):
    """Silhouette: a low wide flask like an onion, deep blue draught to the shoulder, a short neck and a stopper cast
    as a small three-point gold crown. Tibia's mana potions are tall vials with corks."""
    s.mute = 0.05
    s.ell(16, 21, 10.6, 8.6, GLASS, lo=2, hi=7)
    s.ell(16, 22.4, 9.0, 6.6, BREWBLUE, lo=2, hi=7).o(ol=False)
    s.stroke([(8, 20.4), (24, 20.4)], 1.6, w=0.5)                                          # the draught's surface
    s.stroke([(9, 18), (11, 25)], 2.2, w=0.9)                                              # the glass's shine
    s.poly([(13, 13.6), (19, 13.6), (18.4, 8.6), (13.6, 8.6)], GLASS, lo=2, hi=6)          # the neck
    s.poly([(11.6, 9), (20.4, 9), (21.4, 2.6), (18.6, 5.6), (16, 1.6), (13.4, 5.6), (10.6, 2.6)], GOLD, lo=3, hi=7)   # the crown stopper
    s.px([(16, 7), (13, 7), (19, 7)], RUBY, 5).o(ol=False)
    s.px([(16, 2), (10, 19)], WHITE, 7).o(ol=False)
    s.px([(19, 24), (21, 22)], BREWBLUE, 7).o(ol=False)                                    # bubbles


@fin("mastery respec scroll", "item_mastery_respec_scroll", None)
def _(s):
    """Silhouette: a short fat scroll rolled from both ends towards the middle, the strip between them showing one
    path that forks into three, tied with a cord of two colours. Tibia's scrolls roll one way and show nothing."""
    s.poly([(8, 9), (24, 9), (24, 23), (8, 23)], PAGE, lo=4, hi=7)                         # the open strip
    s.px(path([(16, 21), (16, 16)]) + path([(16, 16), (11, 11)]) + path([(16, 16), (16, 11)]) + path([(16, 16), (21, 11)]), INK, 1).o(ol=False)
    s.px([(11, 11), (16, 11), (21, 11)], CREST, 5).o(ol=False)
    s.px([(10, 10), (15, 10), (22, 10)], CREST, 6).o(ol=False)
    for x, lo in ((6.4, 2), (25.6, 1)):                                                    # the two rolls
        s.poly([(x - 3.4, 6), (x + 3.4, 6), (x + 3.4, 26), (x - 3.4, 26)], PAGE, lo=lo, hi=6)
        s.ell(x, 6, 3.4, 1.6, PAGE, lo=1, hi=5)
        s.ell(x, 6, 1.4, 0.6, OAK, lo=1, hi=3).o(ol=False)
        s.ell(x, 26, 3.4, 1.6, PAGE, lo=0, hi=3)
        s.stroke([(x - 1.6, 8), (x - 1.6, 25)], 1.4, w=0.7)
    s.px(path([(2, 17), (30, 17)]), CREST, 5).o(ol=False)                                  # the two-colour cord
    s.px(path([(2, 18), (30, 18)]), GLASSBLUE, 5).o(ol=False)
    s.px([(15, 19), (17, 19), (14, 20), (18, 20), (16, 18)], CREST, 4)                     # its knot


B17 = ["first climb record page", "first climb unsent letter", "first climb watch log", "seal of the archive",
       "teodric's watch whistle", "agna's flour scoop", "pay chest lock", "rearguard's inkwell", "monument rubbing", "sunken purse"]
# The horn brew and crown draught are drawn but shown to nobody: they are recipe names for ordinary strong potions
# (the lead, 2026-12-24: no own item), so their pictures would never show.
B18 = ["hearth minnow", "river perch", "silver carp", "mudskipper", "golden trout", "moonscale eel", "mastery respec scroll"]
BORROWS.update({"first climb record page": 2815, "first climb unsent letter": 2818, "first climb watch log": 2821,
                "seal of the archive": 2834, "teodric's watch whistle": 12602, "agna's flour scoop": 3468, "pay chest lock": 29992,
                "rearguard's inkwell": 3509, "monument rubbing": 2815, "sunken purse": 3035, "hearth minnow": 3578,
                "river perch": 7159, "silver carp": 3579, "mudskipper": 3581, "golden trout": 7158, "moonscale eel": 3580,
                "horn brew": 236, "crown draught": 237, "mastery respec scroll": 28650})
BATCHES["batch17"] = ("Batch 17: the First Climb's papers, the Seal of the Archive, reward keepsakes and the sunken purse", B17,
                      [x for n in B17 for x in (BORROWS[n], n)])
BATCHES["batch18"] = ("Batch 18: Floor 1's six fish and the Mastery Respec Scroll", B18,
                      [x for n in B18 for x in (BORROWS[n], n)])


# --- Batch 19 (2026-12-24): Floor 2's seven named fish, each its own shape and lie. For the lead's look; not installed.
AMBER = R((110, 50, 6), (255, 226, 150), (240, 150, 50))
PEBBLEDARK = R((16, 14, 12), (96, 88, 76), (52, 48, 42))
HEATHER = R((40, 30, 70), (226, 214, 255), (120, 104, 176))
PEBBLE = R((50, 46, 40), (226, 218, 200), (136, 126, 108))
CHARGREEN = R((14, 36, 30), (170, 220, 180), (50, 104, 82))
CHARRED = R((90, 14, 10), (255, 170, 120), (222, 70, 40))
SKYFIN = R((60, 100, 140), (240, 252, 255), (160, 210, 240))
JAWTEAL = R((8, 36, 46), (150, 220, 220), (30, 104, 116))
DUSK = R((50, 20, 60), (255, 190, 150), (170, 80, 130))
HORNBACK = R((60, 34, 10), (255, 220, 140), (176, 116, 44))


@fin("highland trout", "item_highland_trout", None)
def _(s):
    """Silhouette: a stout trout rising nose up-right, heather-violet back over an orange belly, a line of red dots
    ringed pale along its side and a square-cut tail. Tibia's fish lies nose-left and is grey."""
    at = fishbody(s, HEATHER, (27, 7), (7, 23), 5.2, bend=1.6, tl=4.6, tw=4.4)
    rayfin(s, HEATHER, at(0.38, -1), at(0.5, -1.95), at(0.66, -1), lo=1, hi=5, rays=3)
    for side, tone in ((0.55, 6), (0.75, 5), (0.92, 3)):                                   # the orange belly, lit above, shaded below
        s.px(sorted({_rp(at(t / 40, side)) for t in range(9, 34)}), AMBER, tone).o(ol=False)
    fishfinish(s, HEATHER, at, rows=(-0.55, -0.22), belly=(AMBER, 2), tl=4.6, tw=4.4)
    for t in (0.32, 0.44, 0.56, 0.68, 0.8):
        x, y = _rp(at(t, 0.14))
        s.px([(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)], ASHWHITE, 6).o(ol=False)    # each red dot in a pale ring
        s.px([(x, y)], CREST, 5).o(ol=False)
    s.poly([at(0.4, 1), at(0.56, 1.75), at(0.6, 1)], AMBER, lo=2, hi=6)                      # swept-back belly fins
    s.poly([at(0.7, 1), at(0.82, 1.6), at(0.84, 1)], AMBER, lo=2, hi=6)


@fin("stone loach", "item_stone_loach", None)
def _(s):
    """Silhouette: a full-bodied bottom fish lying level, a big blunt head at the left with a wide mouth and four fine
    whiskers sweeping forward from the lips, a rounded back mottled like river stones in dark and pale blotches, a
    small rounded tail. Tibia's perch is deep, green and spiny; ours is a smooth stone-coloured whiskered thing."""
    at = fishbody(s, PEBBLE, (9, 16), (27, 18), 5.4, bend=0.8, tl=3.4, tw=3.6)
    s.ell(10.4, 16, 4.6, 5.0, PEBBLE, lo=2, hi=7)                                           # the big blunt head
    rayfin(s, PEBBLE, at(0.4, -1), at(0.54, -1.75), at(0.7, -1), lo=1, hi=4, rays=3)        # a low back fin
    fishfinish(s, PEBBLE, at, rows=(0.45,), t0=0.4, belly=(PEBBLEDARK, 4), eye=None, tl=3.4, tw=3.6)
    for x, y, w, h in ((15, 12, 3, 2), (20, 12, 3, 2), (24, 14, 2, 2), (17, 15, 3, 2), (22, 17, 2, 1), (13, 14, 1, 2)):
        s.px([(x + i, y + j) for i in range(w) for j in range(h)], PEBBLEDARK, 3).o(ol=False)   # dark stone blotches
        s.px([(x, y - 1), (x + 1, y - 1)], PEBBLE, 7).o(ol=False)                           # each lit along its top
    s.px([(19, 15), (21, 15), (25, 17), (15, 17)], PEBBLE, 7).o(ol=False)                   # pale flecks between
    s.px(path([(6, 18), (11, 19)]), PEBBLEDARK, 1).o(ol=False)                              # the wide mouth
    s.px(path([(6, 17), (10, 18)]), PEBBLE, 7).o(ol=False)                                  # its pale upper lip
    s.px([(8, 13), (9, 13), (10, 14), (8, 15), (9, 15), (7, 14)], PEBBLE, 7).o(ol=False)    # the eye: a pale ring
    s.px([(8, 14), (9, 14)], FELT, 0).o(ol=False)
    s.px([(8, 13)], WHITE, 7).o(ol=False)
    # the whiskers: three single dark threads curling forward and up from the lips, never under the body (legs)
    for pts in (bez((6, 16), (3, 15), (2, 11), 8), bez((5, 17), (2, 17), (0, 14), 8), bez((6, 19), (3, 20), (0, 19), 8)):
        s.px(sorted({_rp(q) for q in pts}), PEBBLEDARK, 2).o(ol=False)
    s.ell(14, 27.6, 2.6, 1.6, STONE, lo=2, hi=6)                                           # river stones beside it
    s.ell(22.6, 27.2, 1.8, 1.3, STONE, lo=2, hi=5)
    s.px([(13, 27), (22, 27)], WHITE, 7).o(ol=False)


@fin("ridge char", "item_ridge_char", None)
def _(s):
    """Silhouette: a deep char diving nose down-right, dark green back, a blazing red belly and lower fins edged in
    white. Tibia's salmon is a pink cut; this is a whole fish in its spawning colours."""
    at = fishbody(s, CHARGREEN, (26, 25), (8, 9), 5.8, bend=-1.4, tl=5.0, tw=4.6)
    for side, tone in ((0.45, 6), (0.62, 5), (0.8, 5), (0.94, 3)):                         # the red belly
        s.px(sorted({_rp(at(k / 40, side)) for k in range(7, 34)}), CHARRED, tone).o(ol=False)
    rayfin(s, CHARGREEN, at(0.38, -1), at(0.52, -1.85), at(0.66, -1), lo=1, hi=4, rays=3)
    fishfinish(s, CHARGREEN, at, rows=(-0.6, -0.2), belly=(CHARRED, 2), ring=(ASHWHITE, 6), tl=5.0, tw=4.6)
    for t, size in ((0.34, 3.6), (0.6, 3.2)):
        a, b = at(t, 1), at(t + 0.1, 1)
        apex = at(t + 0.08, 1.0 + size / 3.0)
        rayfin(s, CHARRED, a, apex, b, lo=3, hi=7, rays=1, tone=1)                          # red lower fins
        s.px(path([_rp(a), _rp(apex)]), WHITE, 7).o(ol=False)                               # their white leading edge
    for k, t in enumerate((0.32, 0.42, 0.52, 0.62, 0.72, 0.82)):
        x, y = _rp(at(t, -0.42 + 0.2 * (k % 2)))
        s.px([(x, y)], ASHWHITE, 7).o(ol=False)                                             # pale spots down the back, two rows


@fin("wind minnow", "item_wind_minnow", None)
def _(s):
    """Silhouette: two slender sky-pale minnows leaping the same way, nose up-right, one above the other, each with a
    long ribbon streaming back from its tail like a pennant in the wind. Floor 1's minnows swim down-left in a row."""
    for head, tail in (((27, 4), (13, 12)), ((22, 15), (8, 23))):
        at = fishbody(s, SKYFIN, head, tail, 2.6, bend=-0.8, tl=2.6, tw=2.4)
        e = at(1.0)
        ex, ey = round(e[0]), round(e[1])
        s.px(path([(ex - 2, ey + 1), (ex - 5, ey + 4)]) + path([(ex - 5, ey + 4), (ex - 9, ey + 4)]), SKYFIN, 6)   # the pennant ribbon
        s.px(path([(ex - 2, ey + 2), (ex - 5, ey + 5)]), SKYFIN, 3)
        s.px([(ex - 7, ey + 4), (ex - 4, ey + 3)], WHITE, 7).o(ol=False)                    # the ribbon's shine
        s.px(sorted({_rp(at(k / 30, 0.1)) for k in range(8, 27)}), STEEL, 7).o(ol=False)    # a silver stripe nose to tail
        s.px(sorted({_rp(at(k / 30, -0.75)) for k in range(7, 25)}), SKYFIN, 2).o(ol=False)   # a dark blue back
        for t in (0.4, 0.55, 0.7, 0.85):
            s.px([_rp(at(t, 0.55))], SKYFIN, 3).o(ol=False)                                 # belly scales
        rayfin(s, SKYFIN, at(0.45, -1), at(0.56, -2.0), at(0.66, -1), lo=2, hi=6, rays=1, tone=1)
        x, y = _rp(at(0.13, -0.25))
        s.px([(x, y)], FELT, 0).o(ol=False)
        s.px([(x + 1, y - 1)], WHITE, 7).o(ol=False)
    s.px([(4, 6), (8, 9), (29, 22), (26, 27)], WHITE, 7)                                   # wind flecks


@fin("silverjaw", "item_silverjaw", None)
def _(s):
    """Silhouette: a long lean hunter lying level, nose left, dark teal above, with a heavy bright-silver lower jaw
    that juts past the snout and shows a row of teeth, and a back fin set far back near the tail."""
    at = fishbody(s, JAWTEAL, (4, 14), (25, 15), 4.6, tl=5.0, tw=4.8)
    rayfin(s, JAWTEAL, at(0.68, -1), at(0.8, -2.1), at(0.92, -1), lo=1, hi=4, rays=3)       # the back fin, far back
    rayfin(s, JAWTEAL, at(0.7, 1), at(0.8, 2.0), at(0.9, 1), lo=1, hi=4, rays=2)
    rayfin(s, JAWTEAL, at(0.36, 1), at(0.44, 1.8), at(0.5, 1), lo=1, hi=5, rays=1)
    fishfinish(s, JAWTEAL, at, rows=(-0.5, -0.12), t0=0.34, eye=None, tl=5.0, tw=4.8)
    for side, tone in ((0.3, 7), (0.5, 6), (0.7, 5)):
        s.px(sorted({_rp(at(k / 40, side)) for k in range(14, 37)}), STEEL, tone).o(ol=False)   # the silver flank
    for k in range(15, 36, 3):
        s.px([_rp(at(k / 40, 0.5))], STEEL, 3).o(ol=False)                                  # its scale marks
    s.poly([(0.6, 16.4), (11, 17), (12.6, 20.4), (5, 21.4), (0.6, 19.6)], STEEL, lo=3, hi=7)   # the heavy silver jaw
    s.px(path([(2, 20), (10, 20)]), STEEL, 2).o(ol=False)                                   # its shaded underside
    s.px(path([(2, 16), (11, 16)]) + path([(2, 15), (9, 15)]), FELT, 0).o(ol=False)         # the open mouth
    s.px([(2, 16), (4, 16), (6, 16), (8, 16), (10, 16)], WHITE, 7).o(ol=False)              # lower teeth standing in it
    s.px([(3, 15), (5, 15), (7, 15)], WHITE, 7).o(ol=False)                                 # upper teeth
    x, y = _rp(at(0.2, -0.4))
    s.px([(x - 1, y - 1), (x, y - 1), (x - 1, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)], GOLD, 6).o(ol=False)   # a yellow eye
    s.px([(x, y)], FELT, 0).o(ol=False)
    s.px([(x - 1, y - 1)], WHITE, 7).o(ol=False)


@fin("dusk grayling", "item_dusk_grayling", None)
def _(s):
    """Silhouette: a slim violet fish rising nose up-left under a great sail of a back fin: a curved fan of five rays,
    dusk orange between violet ribs, scalloped along its top edge. No Tibia fish carries a sail."""
    s.mute = 0.05
    at = fishbody(s, DUSK, (4, 17), (25, 26), 3.8, bend=-0.6, tl=4.4, tw=3.8)
    roots = [at(0.24 + k * 0.135, -1) for k in range(5)]
    tips = [(r[0] + 2.2 + k * 0.5, r[1] - (7.0, 9.6, 10.2, 8.4, 5.2)[k]) for k, r in enumerate(roots)]
    scallop = []
    for k in range(4):
        (x0, y0), (x1, y1) = tips[k], tips[k + 1]
        scallop += [(x0, y0), ((x0 + x1) / 2, (y0 + y1) / 2 + 1.6)]
    s.poly([roots[0]] + scallop + [tips[4], roots[4]], AMBER, lo=3, hi=7)                   # the sail's skin
    for k in range(4):                                                                     # a band of dusk red and a row of dark eyes across it
        (r0, t0), (r1, t1) = (roots[k], tips[k]), (roots[k + 1], tips[k + 1])
        for f, rmp, tone in ((0.32, CREST, 5), (0.62, DUSK, 2)):
            x = (r0[0] + (t0[0] - r0[0]) * f + r1[0] + (t1[0] - r1[0]) * f) / 2
            y = (r0[1] + (t0[1] - r0[1]) * f + r1[1] + (t1[1] - r1[1]) * f) / 2
            s.px([_rp((x, y))] + ([_rp((x + 1, y))] if f < 0.5 else []), rmp, tone).o(ol=False)
    for r, t in zip(roots, tips):
        s.px(path([_rp(r), _rp(t)]), DUSK, 2)                                               # its ribs
        s.px([_rp(t)], ASHWHITE, 7).o(ol=False)                                             # each tipped pale
    fishfinish(s, DUSK, at, rows=(-0.45, 0.45), ring=(ASHWHITE, 6), tl=4.4, tw=3.8)
    s.px(sorted({_rp(at(t / 40, 0.05)) for t in range(11, 36)}), CREST, 5).o(ol=False)      # a rose stripe along the flank
    s.px([_rp(at(t / 20, 0.05)) for t in range(6, 18, 2)], ASHWHITE, 7).o(ol=False)         # set with pale pearls
    rayfin(s, AMBER, at(0.4, 1), at(0.48, 2.1), at(0.56, 1), lo=2, hi=6, rays=1, tone=1)
    rayfin(s, AMBER, at(0.68, 1), at(0.75, 1.9), at(0.8, 1), lo=2, hi=6, rays=1, tone=1)


@fin("old hornback", "item_old_hornback", None)
def _(s):
    """Silhouette: a huge old bronze fish that fills the tile, lying level nose-left, a row of five horn plates
    standing along its back like a ridge of thorns, a blunt horned snout, one scarred pale eye and a notched tail.
    Floor 2's legend: nothing in Tibia's waters is armoured."""
    at = fishbody(s, HORNBACK, (3, 18), (25, 18), 7.4, tl=5.4, tw=6.0)
    for t in (0.26, 0.4, 0.54, 0.68, 0.82):                                                # the horn plates
        a, b = at(t - 0.055, -1), at(t + 0.055, -1)
        apex = ((a[0] + b[0]) / 2 + 1, min(a[1], b[1]) - 4.8)
        s.poly([a, apex, b], HORN, lo=3, hi=7)
        s.px(path([_rp(((a[0] + b[0]) / 2, a[1])), _rp((apex[0], apex[1] + 1))]), HORN, 1).o(ol=False)   # each plate's ridge
        s.px([_rp((apex[0], apex[1] + 0.6))], WHITE, 7).o(ol=False)
    s.poly([(3, 16.6), (0.6, 12.6), (5.4, 15)], HORN, lo=3, hi=7)                           # the snout horn
    for i, row in enumerate((-0.62, -0.3, 0.02, 0.34, 0.62)):                               # armour scales: a dark arc under a lit edge
        for k in range(6):
            t = 0.3 + k * 0.1 + (0.05 if i % 2 else 0)
            if t > 0.86:
                continue
            x, y = _rp(at(t, row))
            s.px([(x, y + 1), (x + 1, y)], HORNBACK, 1).o(ol=False)
            s.px([(x, y)], HORNBACK, 7 if row < 0.3 else 5).o(ol=False)
    fishfinish(s, HORNBACK, at, rows=(), eye=None, tl=5.4, tw=6.0)
    s.px(sorted({_rp(at(k / 40, 0.78)) for k in range(10, 34)}), HORNBACK, 2).o(ol=False)   # the heavy shaded belly
    rayfin(s, HORNBACK, at(0.38, 1), at(0.5, 1.6), at(0.62, 1), lo=1, hi=4, rays=3)
    rayfin(s, HORNBACK, at(0.2, 0.5), at(0.3, 1.25), at(0.34, 0.3), lo=2, hi=6, rays=2)     # a side fin behind the gill
    s.px(path([(1, 20), (6, 21)]), HORNBACK, 0).o(ol=False)                                 # the grim down-turned mouth
    ex, ey = _rp(at(0.12, -0.3))
    s.px([(ex - 1, ey), (ex + 1, ey), (ex, ey - 1), (ex, ey + 1)], HORN, 6).o(ol=False)     # the pale old eye in its bony ring
    s.px([(ex, ey)], ASHWHITE, 7).o(ol=False)
    s.px(path([(ex - 2, ey - 3), (ex + 2, ey + 3)]), HORNBACK, 0).o(ol=False)               # the scar across it
    s.cut([(31, 17), (29, 18.2), (31, 19.4)])                                               # the notch in the tail


B19 = ["highland trout", "stone loach", "ridge char", "wind minnow", "silverjaw", "dusk grayling", "old hornback"]
BORROWS.update({"highland trout": 3578, "stone loach": 7159, "ridge char": 3579, "wind minnow": 3581, "silverjaw": 7158,
                "dusk grayling": 3580, "old hornback": 3580})
BATCHES["batch19"] = ("Batch 19: Floor 2's seven named fish", B19, [x for n in B19 for x in (BORROWS[n], n)])


# ---------------------------------------------------------------- Batch RW, second pass (2026-12-24)
# Three of Batch RW's keepsakes redrawn on the lead's own send-back: drawn under new names so the approved pictures
# stay in the game until Jay has seen these beside them.
@fin("empty wasp comb r2", "item_empty_wasp_comb_r2", None)
def _(s):
    """Silhouette: a paper wasp nest hanging from a snapped twig: a banded grey teardrop, torn open down one side to
    show tiers of empty six-sided cells, one dry leaf still on the twig. Tibia's honeycomb is a gold dripping block."""
    s.line([(3, 5), (29, 3.4)], 2.2, DARKWOOD, lo=1, hi=5).o(tex=0.4)                        # the twig
    s.poly([(24, 3), (29, 0.6), (30.6, 4)], HERB, lo=1, hi=4)                                # a dry leaf
    s.line([(15, 4), (15, 8)], 2.6, PAPER, lo=1, hi=4)                                       # the stalk
    body = [(15, 6.6), (21, 8.4), (25.6, 13), (26.6, 19), (24, 25), (18.6, 29.4), (13, 29.4), (7.6, 25), (5, 19), (6, 13), (10, 8.4)]
    s.poly(body, PAPER, lo=2, hi=7).o(tex=0.25)
    for k, y in enumerate((11, 14, 17, 20, 23, 26)):                                         # the paper bands, lapped like shingles
        w = (7, 9, 10, 9.6, 8, 5)[k]
        s.stroke(bez((15.6 - w, y), (15.6, y + 2.2), (15.6 + w, y), 12), -1.5 if k % 2 else -0.9, w=0.6)
        s.stroke(bez((15.6 - w, y - 1), (15.6, y + 1.2), (15.6 + w, y - 1), 12), 1.0, w=0.5)
    s.poly([(14, 12), (22, 11), (25, 15), (25, 21), (21.6, 26), (15, 27), (12.6, 22), (14.6, 17)], PAPER, lo=1, hi=3).o(ol=False)   # the torn side
    for y in range(13, 27, 2):                                                               # tiers of empty cells, brick-set
        for x in range(15 + ((y // 2) % 2), 25, 2):
            if (x - 19.2) ** 2 / 26 + (y - 19) ** 2 / 50 < 1:
                s.px([(x, y)], FELT, 0).o(ol=False)                                          # each cell's empty dark
                s.px([(x, y - 1)], PAPER, 6).o(ol=False)                                     # under its lit rim
    s.px(path([(14, 12), (14, 17)]) + path([(13, 22), (15, 27)]), PAPER, 7).o(ol=False)      # the torn paper's pale edge
    s.px([(12, 21), (11, 23), (13, 27)], PAPER, 3)                                           # curling scraps


@fin("mole claw rivet r2", "item_mole_claw_rivet_r2", None)
def _(s):
    """Silhouette: a broad ivory digging claw, curved like a sickle and dark at the point, its root sunk in a square
    iron plate with a domed brass rivet at each corner. Tibia's nail is a straight pin; ours is a claw in smith's work."""
    claw = bez((11, 17), (15, 2), (30, 6), 24)
    s.line(claw, (7.4, 1.0), HORN, lo=2, hi=7)                                               # the claw
    s.stroke([(x + 0.4, y + 1.7) for x, y in claw[3:20]], -1.6, w=0.7)                       # its shaded inner curve
    s.stroke([(x - 0.6, y - 1.4) for x, y in claw[2:17]], 1.8, w=0.6)                        # the lit ridge
    for k in (5, 8, 11):
        x, y = claw[k]
        s.px(path([_rp((x - 1.6, y + 1.4)), _rp((x + 1.0, y - 2.0))]), HORN, 3).o(ol=False)  # growth rings
    s.px([_rp(claw[-1]), _rp(claw[-2]), _rp(claw[-3])], DARKIRON, 2)                         # the dark point
    s.poly([(3, 14.6), (17, 13), (20, 26), (6, 29.4)], IRON, lo=1, hi=6).o(tex=0.3)          # the iron plate
    s.stroke([(4, 15.4), (16.4, 14)], 1.8, w=0.6)                                            # its lit top edge
    s.stroke([(7, 28.4), (19, 25.4)], -1.6, w=0.7)
    s.ell(11.2, 18.4, 4.0, 2.4, DARKIRON, lo=0, hi=3).o(ol=False)                            # the collar the claw is set in
    for x, y in ((5.6, 17), (15.6, 15.6), (8, 26.6), (17.4, 24)):
        s.ell(x, y, 1.5, 1.5, BRASS, lo=3, hi=7)                                             # the four rivets
        s.px([(round(x) - 1, round(y) - 1)], WHITE, 7).o(ol=False)
    s.px(path([(9, 22), (14, 21)]), DARKIRON, 2).o(ol=False)                                 # the armourer's stamp


@fin("alpha's grey pelt r2", "item_alphas_grey_pelt_r2", None)
def _(s):
    """Silhouette: a whole wolf pelt hung over a curing pole: the long-muzzled mask with two tall ears and empty eye
    slits folded over the front, the grey hide falling below it with a white blaze down the spine, the four legs
    hanging straight and the brush of the tail between the hind pair. Tibia's wolf trophy is a head on a plaque; the
    Gate Hound's pelt is a red rug laid flat."""
    s.line([(1, 6), (31, 6)], 2.6, DARKWOOD, lo=1, hi=5).o(tex=0.4)                          # the curing pole
    s.px([(1, 5), (1, 7), (30, 5), (30, 7)], DARKWOOD, 6)
    s.line(bez((16, 23), (17.6, 27), (15.6, 31.4), 8), (4.4, 1.8), WOLF, lo=1, hi=5).o(tex=0.6)   # the tail
    for sx in (-1, 1):
        s.line([(16 + sx * 7.4, 8), (16 + sx * 11.6, 20)], (4.2, 2.6), WOLF, lo=1, hi=5).o(tex=0.6)   # a foreleg hanging
        s.line([(16 + sx * 5.6, 21), (16 + sx * 8.6, 29)], (4.2, 2.4), WOLF, lo=1, hi=5).o(tex=0.6)   # a hind leg
        s.px([(round(16 + sx * 11.6), 20), (round(16 + sx * 11.6), 21), (round(16 + sx * 8.6), 29), (round(16 + sx * 8.6), 30)], WOLF, 0).o(ol=False)   # dark paws
    s.poly([(8.6, 6), (23.4, 6), (24.6, 15), (23, 24.6), (19, 26), (13, 26), (9, 24.6), (7.4, 15)], WOLF, lo=1, hi=6).o(tex=0.65, grain=(0, 1))   # the hide
    s.poly([(14.6, 15), (17.4, 15), (18, 25.6), (14, 25.6)], ASHWHITE, lo=3, hi=7).o(tex=0.4, ol=False)   # the white blaze
    for x in (10, 12, 20, 22):
        s.stroke([(x, 15), (x + (0.5 if x > 16 else -0.5), 24)], -1.2, w=0.6)                # the fall of the fur
    s.poly([(11.4, 5), (11, 0.4), (14.6, 4)], WOLF, lo=1, hi=5)                              # tall ears
    s.poly([(20.6, 5), (21, 0.4), (17.4, 4)], WOLF, lo=1, hi=5)
    s.px([(12, 2), (12, 3), (20, 2), (20, 3)], FELT, 0).o(ol=False)
    s.poly([(11, 4.4), (21, 4.4), (20.4, 9), (17.6, 16.6), (14.4, 16.6), (11.6, 9)], WOLF, lo=2, hi=7).o(tex=0.5)   # the mask, long in the muzzle
    s.px([(12, 7), (13, 8), (14, 8), (20, 7), (19, 8), (18, 8)], FELT, 0).o(ol=False)        # the empty eye slits, slanted
    s.poly([(15, 10), (17, 10), (17, 15), (15, 15)], ASHWHITE, lo=4, hi=7).o(ol=False)       # the pale muzzle
    s.px([(15, 15), (16, 15), (16, 16)], FELT, 0).o(ol=False)                                # the nose


BRW2 = ["empty wasp comb r2", "mole claw rivet r2", "alpha's grey pelt r2"]
BORROWS.update({"empty wasp comb r2": 2879, "mole claw rivet r2": 953, "alpha's grey pelt r2": 7394})
BATCHES["batchrw2"] = ("Batch RW second pass: three keepsakes redrawn", BRW2, [x for n in BRW2 for x in (BORROWS[n], n)])


def draw(name):
    s = Fine()
    FIN[name][2](s)
    return s.render()


def tibia(ids):
    try:
        sys.path.insert(0, str(ROOT / "tools"))
        from spriteview import Sprites, load_items
        items, spr = load_items(), Sprites()
        return {i: (items[i]["name"], spr.get(items[i]["sprites"][0]).convert("RGBA")) for i in ids if items.get(i)}
    except Exception as e:
        print(f"  (no Tibia reference items: {e})")
        return {}


def sheet(batch, lead):
    title, names, row = BATCHES[batch]
    Z, cols = 4, 4
    cw, rh = (3 if lead else 2) * (32 * Z + 12) + 40, 32 * Z + 64
    refs = tibia({i for i in row if isinstance(i, int)} | {BORROWS[n] for n in names if n in BORROWS}) if lead else {}
    nrows = (len(names) + cols - 1) // cols
    PER = 16                                             # backpack cells a line
    lines = (len(row) + PER - 1) // PER
    img = Image.new("RGB", (20 + cols * cw, 34 + nrows * rh + (20 + lines * 142 if lead else 0)), BG)
    d = ImageDraw.Draw(img)
    d.text((10, 8), f"PL6 finished, {title}. Each: finished (4x, real size under), the rough it came from"
           + (", the Tibia item it borrows today.  LEAD ONLY." if lead else "."), fill=(20, 20, 20))
    for n, name in enumerate(names):
        x, y = 10 + (n % cols) * cw, 30 + (n // cols) * rh
        slug, letter, _ = FIN[name]
        d.text((x, y), name, fill=(10, 10, 60))
        ims = [(draw(name), "finished", (0, 0, 0))]
        if letter:
            ims.append((SK.draw(name, letter), "rough " + letter, (0, 0, 0)))
        if lead and BORROWS.get(name) in refs:
            ims.append((refs[BORROWS[name]][1], "Tibia", (90, 30, 20)))
        for c, (im, label, col) in enumerate(ims):
            xx = x + c * (32 * Z + 12)
            img.paste(big(im, Z), (xx, y + 14), big(im, Z))
            img.paste(im, (xx + 2, y + 18 + 32 * Z), im)
            d.text((xx + 40, y + 22 + 32 * Z), label, fill=col)
    if lead:
        y = 34 + nrows * rh
        d.text((10, y), "As a backpack shows them (real size, then 3x): each of ours after the Tibia item it sits with", fill=(20, 20, 20))
        cells = [(draw(i) if isinstance(i, str) else refs.get(i, (None, None))[1]) for i in row]
        cells = [c for c in cells if c is not None]
        for k, im in enumerate(cells):
            ln, col = divmod(k, PER)
            for z, yy in ((1, y + 16 + ln * 142), (3, y + 16 + 38 + ln * 142)):
                xx = 10 + col * (34 * z + 2)
                img.paste(Image.new("RGB", (34 * z, 34 * z), SLOT), (xx, yy))
                img.paste(big(im, z), (xx + z, yy + z), big(im, z))
    OUT.mkdir(parents=True, exist_ok=True)
    f = OUT / (f"{batch}_finished_lead.png" if lead else f"{batch}_finished.png")
    img.save(f)
    print("wrote", f.relative_to(ROOT))


def main():
    for b in (sys.argv[1:] or BATCHES):
        for name in BATCHES[b][1]:
            d = ICONS / FIN[name][0]
            d.mkdir(parents=True, exist_ok=True)
            im = draw(name)
            im.save(d / "icon.png")
            big(im, 4).save(d / "icon_4x.png")
        sheet(b, False)
        sheet(b, True)


if __name__ == "__main__":
    main()
