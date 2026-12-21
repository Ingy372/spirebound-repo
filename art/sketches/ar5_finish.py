#!/usr/bin/env python3
"""AR5: the nine picked directions, finished as 32x32 item icons (hand-drawn through the sketch kit's finishing pass).

  python art/sketches/ar5_finish.py            # icons -> art/output/item_<name>/icon.png, sheets -> .local/review/armoury/
  python art/sketches/ar5_finish.py bows       # one group's sheets

Picks (lead, 2026-12-20, after Jay saw the sketch sheets: "it looks cool to me from what im seeing"):
ashwood longbow C, hawkline recurve B, ironbrace crossbow A, galewind arbalest A, ranger's hood A, ranger's cloak A,
starweave hat A, silkweave skirt B, ember-bound grimoire A.
Sheets (local only): <group>_finished.png (finished at 6x and 1x, the rough beside it) and <group>_finished_lead.png
(the same with Tibia's neighbours and a backpack row at real size; comparison only, never committed).
Not installed anywhere: installing is its own step after approval (ITEM_RULES I11).
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ar5_sketches as SK  # noqa: E402
from ar5_sketches import (AMBER, ASH, BONE, CHAR, COPPER, CREAM, EMBER, GOLD, IRON, JADE, LEATHER, MOSS, NIGHT,  # noqa: E402
                          OXBLOOD, PAGE, PINE, RUSSET, RUST, SILVER, SLATE, STAR, STEEL, TEAL, sw, zig)
from sketchkit import ROOT, Fine, R, bez, big, bres, circle, path, thick  # noqa: E402

OUT = ROOT / ".local" / "review" / "armoury"
ICONS = ROOT / "art" / "output"
BG = (150, 150, 150)
SLOT = (46, 44, 44)

PICK = {"ashwood longbow": "C", "hawkline recurve": "B", "ironbrace crossbow": "A", "galewind arbalest": "A",
        "ranger's hood": "A", "ranger's cloak": "A", "starweave hat": "A", "silkweave skirt": "B",
        "ember-bound grimoire": "A"}
FIN = {}

BIRCH = R((60, 58, 60), (246, 240, 226), (170, 162, 150))        # the arbalest's pale stock
VIOLET = R((24, 18, 46), (176, 160, 214), (76, 62, 122))         # its lacquered grip
INK = R((8, 8, 22), (96, 104, 168), (28, 32, 78))                # the star-map's night


def fin(name):
    def deco(fn):
        FIN[name] = fn
        return fn
    return deco


def across(p, d, half):
    """A short line through p at right angles to direction d."""
    L = (d[0] ** 2 + d[1] ** 2) ** .5
    nx, ny = -d[1] / L, d[0] / L
    return [(p[0] - nx * half, p[1] - ny * half), (p[0] + nx * half, p[1] + ny * half)]


# =====================================================================================================================
WARM_ASH = R((78, 48, 22), (255, 238, 196), (212, 168, 108))     # oiled ash: warmer than the first pass, still paler than Tibia's bows


@fin("ashwood longbow")
def _(s):
    """Silhouette: an angular bow, two straight limbs meeting at an obvious bend, the string standing well clear.
    Colours: warm pale ash, moss cord, bone tips. Detail: lit edge, grain, a tight cord binding at the knee."""
    st = bres((3, 29), (29, 3))
    s.pix(st, CREAM, tone=5).o(ol=False)                                               # string
    s.tone(st[1::3], -1.5)
    low, up = path([(3, 28), (9, 9)]), path([(9, 9), (28, 3)])
    s.pix(thick(low, 3, 5), WARM_ASH, lo=3, hi=6)
    s.pix(thick(up, 3, 5), WARM_ASH, lo=3, hi=6)
    s.tone([(x - 1, y) for x, y in low[5:-1]], 1.2)                                    # lit edge
    s.tone([(x, y - 1) for x, y in up[1:-5]], 1.2)
    s.tone(low[3::4] + up[2::4], -1.2)                                                 # grain
    s.tone([(x + 1, y) for x, y in low[6:-2:5]] + [(x, y + 1) for x, y in up[4:-6:5]], -0.8)
    s.pix(thick(low[:3], 2) + [(2, 29), (1, 28), (1, 27)], BONE, lo=5, hi=7)           # bone tips, bent back
    s.pix(thick(up[-3:], 2) + [(29, 2), (28, 1), (27, 1)], BONE, lo=5, hi=7)
    s.tone([(2, 29), (29, 2)], -3)                                                     # nocks
    knee = low[-4:] + up[1:5]
    s.pix(thick(knee, 3) + [(8, 8), (8, 9), (9, 8)], MOSS, lo=4, hi=6)                 # the cord binding
    for i, q in enumerate(knee):
        if i % 2 == 1:
            s.tone(thick([q], 3), -2.4)                                                # every other turn in shadow
    s.tone([(8, 8), (8, 9)], 1.0)
    s.pix([(11, 11), (11, 12), (12, 13)], MOSS, tone=3)                                # the cord's loose end
    s.pix([(12, 14)], BONE, tone=6)                                                    # a bone bead on it


@fin("hawkline recurve")
def _(s):
    """Silhouette: a recurve whose grip is a hawk's head looking out and whose tips are talons.
    Colours: blue-black lacquer, copper, bone. Detail: lacquer glint, copper rings, brow, eye, hooked beak."""
    st = bres((6, 27), (27, 6))
    s.pix(st, CREAM, tone=6).o(ol=False)
    s.tone(st[1::3], -1.5)
    up = path(bez((14, 12), (19.5, 3), (27, 5), 40))
    lo_ = [(y, x) for x, y in up]
    s.pix(thick(up, 3, 9), SLATE, lo=1, hi=4)
    s.pix(thick(lo_, 3, 9), SLATE, lo=0, hi=3)
    s.tone(up[3:11], 1.6)                                                              # lacquer glint down the lit limb
    s.tone([(y, x) for x, y in up[5:9]], 1.0)
    s.pix(thick(up[-5:-3], 2), COPPER, lo=4, hi=7)                                     # copper rings
    s.pix(thick([(y, x) for x, y in up[-5:-3]], 2), COPPER, lo=4, hi=7)
    tal = path(bez((27, 5), (30, 6), (29, 10), 12))
    s.pix(thick(tal[:3], 2) + tal[3:], BONE, lo=5, hi=7)                               # talons
    s.pix(thick([(y, x) for x, y in tal[:3]], 2) + [(y, x) for x, y in tal[3:]], BONE, lo=4, hi=7)
    s.tone([tal[-1], (tal[-1][1], tal[-1][0])], -3)
    # the hawk's head, in profile looking out: flat crown, brow ridge over a dark eye, hooked beak, neck feathers
    rows = {7: (8, 13), 8: (7, 14), 9: (7, 15), 10: (7, 15), 11: (6, 15), 12: (7, 15), 13: (9, 15), 14: (11, 15), 15: (12, 14)}
    s.pix([(x, y) for y, (a, b) in rows.items() for x in range(a, b + 1)], COPPER, lo=2, hi=6)
    s.tone([(8, 7), (9, 7), (10, 7), (11, 7), (12, 7), (13, 7)], 1.2)                  # flat crown, lit
    s.px([(7, 8), (8, 8), (9, 8), (10, 8), (11, 8)], CREAM, 7)                         # brow ridge
    s.px([(9, 9)], CHAR, 0)                                                            # eye
    s.px([(10, 9)], AMBER, 6)
    s.tone([(10, 10), (11, 10), (12, 11)], -2.2)                                       # eye stripe
    s.px([(7, 12), (8, 12), (9, 12), (6, 11)], CREAM, 6)                               # pale throat
    s.pix([(4, 9), (5, 9), (6, 9), (3, 10), (4, 10), (5, 10), (6, 10), (3, 11), (4, 11)], GOLD, lo=5, hi=7)   # beak
    s.px([(5, 11)], GOLD, 3)                                                           # lower mandible
    s.px([(3, 12)], CHAR, 1)                                                           # hook tip
    s.tone([(10, 13), (12, 13), (14, 13), (11, 14), (13, 14), (12, 15), (14, 15), (13, 12), (15, 12)], -2)    # neck feathers stepping down
    s.tone([(11, 13), (13, 13), (12, 14), (14, 14)], 0.8)


@fin("ironbrace crossbow")
def _(s):
    """Silhouette: points up-right, an iron brace plate tying prod to stock, a stirrup ring at the nose.
    Colours: grey iron on pale ash, rust cord. Detail: grain, bolt groove, rivets, windings, trigger, butt plate."""
    s.px(bres((13, 6), (26, 19)), RUST, 5).o(ol=False)                                 # string
    s.line([(11, 22.4), (13.4, 24.6)], 1.0, IRON, tone=3, thresh=0.3)                  # trigger
    s.line([(4.8, 27.2), (22.6, 9.4)], (3.2, 2.3), ASH, lo=2, hi=6).o(tex=0.4, grain=(0.7, -0.7))
    s.stroke([(12, 19.4), (21.6, 9.8)], -1.6, w=0.6)                                   # bolt groove
    s.poly([(2.6, 26.6), (5.4, 29.4), (7.2, 27.6), (4.4, 24.8)], IRON, lo=1, hi=5)     # butt plate
    s.tone([(4, 26)], 2)
    s.line([(8.4, 23.6), (11, 21)], 3.2, RUST, lo=2, hi=5)                             # cord grip
    for p in ((8.6, 23.4), (9.8, 22.2), (11, 21)):
        s.stroke(across(p, (0.7, -0.7), 2), -1.8, w=0.6)
    s.line(circle(25.6, 6.4, 2.2), 1.0, IRON, tone=4, thresh=0.3)                      # stirrup
    s.tone([(24, 5), (25, 4)], 2)
    s.poly([(17.6, 8.4), (23.6, 14.4), (15.8, 16.2)], IRON, lo=1, hi=5).o(tex=0.4)     # the brace plate
    s.px([(18, 10), (21, 13), (17, 14)], STEEL, 7)                                     # rivets
    prod = bez((13, 6), (24.2, 7.8), (26, 19))
    s.line(prod, (1.3, 1.3), IRON, lo=2, hi=6)
    s.line(prod[6:19], 2.0, IRON, lo=2, hi=6)                                          # thicker at the middle
    s.stroke([(x - .4, y - .4) for x, y in prod[4:12]], 1.8, w=0.6)                    # glint
    s.tone([(13, 6), (26, 19)], -2)


@fin("galewind arbalest")
def _(s):
    """Silhouette: two silver blade limbs swept hard back like a swallow, pennons streaming from the tips.
    Colours: silver, pale birch, teal. Detail: a stock with a lock, trigger and butt so it reads as a crossbow first."""
    s.px(bres((10, 8), (24, 22)), CREAM, 6).o(ol=False)                                # string
    lp = path(bez((9, 8), (5.4, 8.6), (3, 13), 16))                                    # pennons: clean ribbons streaming back
    rp = path(bez((24, 23), (23.4, 26.6), (19, 29), 16))
    s.pix(thick(lp, 2, 0)[:-4] + lp[-2:], TEAL, lo=4, hi=7)
    s.pix(thick(rp, 2, 0)[:-4] + rp[-2:], TEAL, lo=3, hi=6)
    s.line([(11.4, 22), (14, 24.4), (13, 26)], 1.0, STEEL, tone=4, thresh=0.3)         # trigger guard
    s.line([(6.4, 25.6), (23.4, 8.6)], (3.4, 2.4), BIRCH, lo=2, hi=6).o(tex=0.5, grain=(0.7, -0.7))  # stock
    s.poly([(2.4, 27.4), (4.4, 23.6), (8.6, 27.4), (4.8, 29.6)], BIRCH, lo=1, hi=5)    # flared butt
    s.line([(3, 27.6), (4.8, 29.2)], 1.2, STEEL, tone=5)                               # butt cap
    s.stroke([(12, 19.6), (21.6, 10)], -1.6, w=0.6)                                    # bolt groove
    s.line([(8, 24), (10.4, 21.6)], 3.4, VIOLET, lo=2, hi=6)                           # lacquered grip
    s.stroke(across((8.6, 23.4), (0.7, -0.7), 2), 1.6, w=0.6)
    s.stroke(across((10, 22), (0.7, -0.7), 2), 1.6, w=0.6)
    s.ell(13.5, 18.5, 1.9, 1.9, STEEL, lo=3, hi=7)                                     # the lock's nut
    s.px([(13, 18)], CHAR, 1)
    s.poly([(27.4, 4.6), (21, 7.2), (9.6, 6.6), (9.2, 8.6), (20.6, 10.6)], SILVER, lo=3, hi=7)      # left wing limb
    s.poly([(27.4, 4.6), (24.8, 11), (25.4, 22.4), (23.4, 22.8), (21.4, 11.4)], SILVER, lo=1, hi=5)  # right wing limb
    s.stroke([(12.4, 7), (20.4, 8)], -1.8, w=0.6)                                      # blade lines
    s.stroke([(24.4, 12), (24.6, 20)], -1.4, w=0.6)
    s.tone([(23, 6), (24, 6), (25, 5)], 2)
    s.ell(22.5, 9.5, 1.7, 1.7, TEAL, lo=4, hi=7)                                       # wind stone at the root
    s.px([(22, 9)], STAR, 7)


# =====================================================================================================================
FEATHER = (RUSSET, CREAM)        # the hood's feather and the cloak's feather rows: one set (lead: "same feather colours")


@fin("ranger's hood")
def _(s):
    """Silhouette: a hood with a leather beak-peak over the brow and a hawk feather standing at one side.
    Colours: moss cloth, leather, russet and cream feather, one gold pin. Detail: folds, centre seam, stitched peak."""
    s.poly([(4, 22), (6, 19), (26, 19), (28, 22)] + zig(28, 4, 25, 4, 5), MOSS, lo=1, hi=4).o(tex=0.3)                    # dagged collar
    s.stroke([(5, 24.4), (27, 24.4)], 1.6, w=0.6)                                                                        # collar trim
    s.poly([(7, 21), (6.4, 13), (9, 7), (13.5, 4), (18.5, 4), (23, 7), (25.6, 13), (25, 21)], MOSS, lo=2, hi=6).o(tex=0.3)   # hood
    s.stroke(bez((16, 4.6), (15.4, 7.6), (16, 11)), -1.4, w=0.6)                                                         # centre seam
    s.stroke(bez((11, 6.4), (8.4, 10.4), (8.2, 16.4)), -1.3, w=0.6)                                                      # folds
    s.stroke(bez((9.4, 7.4), (7.4, 11), (7.4, 15)), 1.2, w=0.6)
    s.stroke(bez((21, 6.6), (23.4, 10.6), (23.4, 17)), -1.6, w=0.6)
    s.stroke(bez((8.4, 18), (8, 20), (9.4, 21)), -1.2, w=0.6)
    s.ell(16, 16.5, 5.6, 5.2, CHAR, lo=0, hi=2)                                                                          # face
    s.stroke(bez((10.6, 15), (11, 20), (16, 21.6)), 1.0, w=0.6)
    s.poly([(9.6, 11.4), (22.4, 11.4), (19.6, 14), (16, 19.6), (12.4, 14)], LEATHER, lo=3, hi=7).o(tex=0.3)              # beak-peak
    s.stroke([(16, 12), (16, 18)], 1.4, w=0.6)                                                                           # its ridge
    s.tone([(11, 12), (13, 12), (15, 12), (17, 12), (19, 12), (21, 12)], -1.8)                                           # stitching
    s.px([(16, 18)], CHAR, 1)
    s.poly([(22.6, 13), (25.6, 2), (28.6, 4.4), (25.4, 13.6)], FEATHER[0], lo=3, hi=6)                                   # feather
    s.px(bres((24, 12), (27, 3)), FEATHER[1], 6)                                                                         # quill
    s.px([(26, 5), (27, 6), (25, 9), (26, 8)], FEATHER[1], 7)                                                            # cream bars
    s.tone([(27, 3), (26, 2)], -2.5)                                                                                     # dark tip
    s.ell(23.6, 13.6, 1.7, 1.7, GOLD, lo=4, hi=7)                                                                        # pin
    s.px([(23, 13)], STAR, 7)


@fin("ranger's cloak")
def _(s):
    """Silhouette: a cloak that flares and ends in three rows of hawk feathers, open down the front.
    Colours and feathers match the hood. Detail: shoulder folds, quills on every feather, studded shoulder guard, clasp."""
    def edge(y):
        k = (y - 10) / 16
        return 6 - 3.4 * k, 26 + 3.4 * k
    for k in (2, 1, 0):                                                                # bottom row first
        y = 16 + 4.2 * k
        (xl, xr), (bl, br) = edge(y - 3), edge(y + 1)
        s.poly([(xl, y - 3), (xr, y - 3)] + zig(br, bl, y + 1, 3.6, 6), FEATHER[k % 2], lo=3, hi=7)
        w = (br - bl) / 6
        for i in range(6):                                                             # a quill down every feather
            cx = bl + (i + .5) * w
            s.stroke([(cx, y - 2), (cx, y + 3.4)], -1.4 if k % 2 else 1.3, w=0.55)
            s.tone([(round(cx - .5), round(y + 3.4))], -2)                             # dark feather tips
    s.poly([(10, 4.6), (22, 4.6), (26, 10), (27.2, 15), (4.8, 15), (6, 10)], MOSS, lo=2, hi=6).o(tex=0.3)                # shoulders
    s.stroke(bez((21, 6), (24.4, 10), (25, 14.4)), -1.5, w=0.6)                                                          # folds
    s.stroke(bez((19.6, 6), (22.6, 10), (22.8, 14.4)), 1.0, w=0.6)
    s.stroke(bez((12, 10.4), (11, 12.4), (11.4, 14.6)), -1.3, w=0.6)
    s.stroke([(5.4, 14.4), (26.6, 14.4)], -1.6, w=0.6)                                                                   # hem of the cloth over the feathers
    s.poly([(16, 7), (17.6, 15), (19, 30), (13, 30), (14.4, 15)], PINE, lo=0, hi=2)                                      # open front
    s.stroke([(14.6, 9), (13.6, 29)], 1.6, w=0.55)                                                                       # the cloak's turned edge
    s.ell(16, 5.4, 3.4, 1.7, CHAR, lo=0, hi=1)                                                                           # neck
    s.stroke(bez((12.4, 5.4), (16, 8), (19.6, 5.4)), 1.4, w=0.6)                                                         # collar edge
    s.ell(9.2, 8.4, 4.2, 3.2, LEATHER, lo=2, hi=6).o(tex=0.3)                                                            # shoulder guard
    s.stroke(bez((5.6, 9.6), (9, 12), (13, 9.6)), -1.4, w=0.6)
    s.px([(7, 7), (9, 6), (11, 8)], GOLD, 7)                                                                             # studs
    s.ell(16, 8.6, 1.7, 1.7, GOLD, lo=4, hi=7)                                                                           # clasp
    s.px([(15, 8)], STAR, 7)


@fin("starweave hat")
def _(s):
    """Silhouette: a wide flat disc worn tilted over a low band (nothing like a pointed hat), a charm hanging from the rim.
    Colours: night ink, silver thread, one gold star. Detail: the constellation and the silver rim carry it at 1x."""
    s.px(bres((28, 16), (28, 23)), SILVER, 4).o(ol=False)                                                                # charm thread
    s.poly([(9, 18), (23, 18), (22, 26.4), (16, 27.6), (10, 26.4)], INK, lo=1, hi=4)                                     # head band
    s.stroke(bez((10, 24), (16, 26.6), (22, 24)), 3.2, w=0.9)                                                            # silver braid
    s.tone([(12, 25), (16, 26), (20, 25)], -2)
    s.ell(16, 13.4, 14.2, 8.0, INK, lo=0, hi=2)                                                                          # the disc's thick edge
    s.ell(16, 12.2, 14.2, 7.6, INK, lo=2, hi=5).o(tex=0.25)                                                              # its top
    rim = [(round(x), round(y)) for x, y in circle(16, 12.2, 13.2, 60, 8, 172)]
    s.px([(x, int(12.2 + (y - 12.2) * 6.8 / 13.2)) for x, y in rim], SILVER, 6)                                          # silver rim
    stars = [(6, 12), (10, 9), (15, 8), (18, 12), (23, 10), (25, 14)]
    for a, b in zip(stars, stars[1:]):
        s.px(bres(a, b)[1:-1], SILVER, 3)                                                                                # thread between the stars
    s.px(stars, STAR, 7)
    for x, y in (stars[2], stars[4]):                                                                                    # two bright ones
        s.px([(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)], STAR, 5)
    s.px([(12, 14), (21, 15), (8, 15)], SILVER, 6)                                                                       # loose stars
    s.px([(11, 5), (12, 4), (13, 4), (11, 6)], SILVER, 7)                                                                # a sliver of moon
    s.px([(28, 25)], STAR, 7)                                                                                            # the star charm
    s.px([(27, 25), (29, 25), (28, 24), (28, 26), (28, 27)], GOLD, 6)


@fin("silkweave skirt")
def _(s):
    """Silhouette: a long skirt wrapped across the front with a slanting edge and tassels at the hip (Tibia's legs are all trousers).
    Colours: pale jade silk over dark pine, teal band, gold cord. Detail: long falling folds, a patterned band, fringe."""
    s.poly([(10, 5), (22, 5), (27.5, 29.5), (4.5, 29.5)], PINE, lo=1, hi=4)                                              # under layer
    s.stroke([(6, 27.6), (11, 27.6)], 1.4, w=0.6)
    s.poly([(10, 5), (22, 5), (27.5, 29.5), (11, 29.5), (20.5, 8)], JADE, lo=2, hi=6).o(tex=0.2)                         # right fall
    s.poly([(10, 5), (20.5, 5.4), (12.4, 26), (6, 24)], JADE, lo=3, hi=7).o(tex=0.2)                                     # front wrap
    for a, c, b, d in (((21.6, 9), (22.6, 18), (24.4, 28.6), -1.5), ((22.8, 9), (23.8, 18), (25.6, 28.6), 1.0),
                       ((18.6, 14), (17.6, 21), (17.4, 28.6), -1.3), ((19.8, 15), (19, 22), (19, 28.6), 0.9),
                       ((12, 8), (10, 15), (8.4, 23.6), -1.2), ((13.4, 8), (11.6, 15), (10, 24), 1.0),
                       ((16, 8), (14.4, 14), (13, 19), -0.9)):
        s.stroke(bez(a, c, b), d, w=0.55)                                                                                # folds
    s.stroke([(11.4, 28.6), (27, 28.6)], 1.5, w=0.6)                                                                     # hem trim
    band = bres((20, 7), (12, 26))
    s.pix(thick(band, 2), TEAL, lo=2, hi=5)                                                                              # woven edge band
    s.px(band[1::4], STAR, 6)
    s.px([(x, y + 1) for x, y in band[3::4]], GOLD, 5)
    s.poly([(9.6, 4), (22.4, 4), (22.8, 7.2), (9.2, 7.2)], TEAL, lo=1, hi=4)                                             # waistband
    s.px([(11, 5), (13, 6), (15, 5), (17, 6), (19, 5), (21, 6)], GOLD, 6)
    s.px(bres((21, 7), (23, 12)), GOLD, 5)                                                                               # cord
    s.px(bres((22, 7), (26, 10)), GOLD, 4)
    s.poly([(22.6, 12.6), (24.6, 12.6), (24.8, 16.6), (22.4, 16.6)], GOLD, lo=3, hi=7)                                   # tassels
    s.poly([(25.4, 10.6), (27.4, 10.6), (27.8, 14.2), (25.2, 14.2)], GOLD, lo=3, hi=7)
    s.tone([(23, 13), (26, 11)], -2.5)                                                                                   # tassel ties
    s.tone([(23, 16), (26, 14)], -1.5)


@fin("ember-bound grimoire")
def _(s):
    """Silhouette: a thick book lying askew with a flame at one corner, crossed by two chains and a lock.
    Colours: charred black, oxblood spine, pale pages, ember orange. Detail: fire through the cracks, crisp chain links."""
    s.poly([(21, 5), (24, 0.6), (25, 4.4), (28.4, 2.6), (27, 7.4), (29.6, 8.4), (25, 10.5)], EMBER, lo=3, hi=7)          # flame
    s.px([(24, 5), (25, 6), (25, 7), (26, 6)], STAR, 7)                                                                  # its hot core
    s.poly([(12, 27), (27, 20), (28.4, 22.6), (13.4, 30)], PAGE, lo=3, hi=7)                                             # page edge
    s.stroke([(13, 28.6), (28, 21.6)], -1.6, w=0.5)                                                                      # page lines
    s.poly([(6, 10), (12, 27), (10.2, 28.2), (4.2, 11.2)], OXBLOOD, lo=1, hi=4)                                          # spine
    s.tone([(6, 14), (7, 17), (8, 20), (9, 23)], 2)                                                                      # spine ribs
    s.poly([(6, 10), (21, 4), (27, 20), (12, 27)], CHAR, lo=1, hi=4).o(tex=0.12)                                         # cover
    s.stroke([(7.4, 10.8), (20.4, 5.6)], 1.4, w=0.55)                                                                    # lit top edge
    for c in ([(8, 12), (10, 13), (10, 15), (12, 17)], [(20, 6), (21, 8), (23, 9), (23, 11)], [(15, 22), (17, 23), (20, 22), (21, 24)]):
        p = path(c)                                                                    # three bold cracks, the glow inside
        s.px(p + [(x, y + 1) for x, y in p], EMBER, 2)
        s.px(p, EMBER, 5)
        s.px(p[1::2], EMBER, 7)
    for a, b in (((8, 19), (25, 12)), ((14, 7), (20, 24))):                            # two chains, each a row of clear links
        p = bres(a, b)
        s.px(p + [(x, y + 1) for x, y in p], IRON, 0)
        for i, (x, y) in enumerate(p):
            if i % 3 != 2:
                s.px([(x, y)], STEEL, 7 if i % 3 == 0 else 5)
                s.px([(x, y + 1)], STEEL, 3)
    s.poly([(14.2, 13), (18.8, 13), (18.8, 17.8), (14.2, 17.8)], GOLD, lo=3, hi=7)                                       # lock
    s.px([(15, 12), (16, 11), (17, 11), (18, 12)], STEEL, 5)                                                             # shackle
    s.px([(16, 15), (16, 16)], CHAR, 0)                                                                                  # keyhole
    s.px([(21, 5), (26, 19), (12, 26), (7, 11)], GOLD, 5)                                                                # corner caps


# =====================================================================================================================
GROUPS = {
    "bows": ("Bows", ["ashwood longbow", "hawkline recurve"], [3350, 7438, 8027], [3350, 7438, "ashwood longbow", "hawkline recurve", 8027]),
    "crossbows": ("Crossbows", ["ironbrace crossbow", "galewind arbalest"], [3349, 8021, 8022],
                  [3349, "ironbrace crossbow", "galewind arbalest", 8021, 8022]),
    "ranger": ("Ranger hood and cloak", ["ranger's hood", "ranger's cloak"], [3376, 3367, 3377, 3399, 3565, 8042],
               [3376, 3367, "ranger's hood", 3378, 3377, "ranger's cloak", 3399]),
    "mage": ("Mage hat and skirt", ["starweave hat", "silkweave skirt"], [3573, 3574, 3210, 3559, 3362, 3401, 645],
             [3573, 3574, "starweave hat", 3210, 3559, "silkweave skirt", 645, 7991, 8042]),
    "grimoire": ("Grimoire", ["ember-bound grimoire"], [3059, 8072, 8073], [3059, "ember-bound grimoire", 8072, 8073, 3071, 3066]),
}


def slug(name):
    return "item_" + name.replace("'", "").replace("-", "_").replace(" ", "_")


def draw(name):
    s = Fine()
    FIN[name](s)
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


def sheet(group, lead):
    title, names, tib_ids, row = GROUPS[group]
    names = [n for n in names if n in FIN]
    Z = 6
    rh = 32 * Z + 60
    refs = tibia(set(tib_ids) | {i for i in row if isinstance(i, int)}) if lead else {}
    W = 20 + 2 * (32 * Z + 40) + (len(tib_ids) * (32 * 4 + 12) + 30 if lead else 0)
    H = 34 + len(names) * rh + (150 if lead else 0)
    img = Image.new("RGB", (max(W, 640), H), BG)
    d = ImageDraw.Draw(img)
    d.text((10, 8), f"AR5 finished: {title}. Left: finished (6x, real size under). Right: the rough it came from."
           + ("  LEAD ONLY: Tibia's neighbours, and a backpack row." if lead else ""), fill=(20, 20, 20))
    for r, name in enumerate(names):
        y = 30 + r * rh
        d.text((10, y), f"{name}  ({SK.INFO[name]})", fill=(10, 10, 60))
        for c, im in enumerate((draw(name), SK.draw(name, PICK[name]))):
            x = 10 + c * (32 * Z + 40)
            img.paste(big(im, Z), (x, y + 16), big(im, Z))
            img.paste(im, (x + 2, y + 20 + 32 * Z), im)
            d.text((x + 40, y + 24 + 32 * Z), ("finished", "rough " + PICK[name])[c], fill=(0, 0, 0))
        if lead:
            x0 = 20 + 2 * (32 * Z + 40) + 10
            for k, i in enumerate(tib_ids):
                if i in refs:
                    x = x0 + k * (32 * 4 + 12)
                    img.paste(big(refs[i][1], 4), (x, y + 16), big(refs[i][1], 4))
                    img.paste(refs[i][1], (x, y + 20 + 32 * 4), refs[i][1])
                    d.text((x + 36, y + 22 + 32 * 4), refs[i][0][:18], fill=(90, 30, 20))
    if lead:
        y = 34 + len(names) * rh
        d.text((10, y), "As a backpack shows them (real size, then 3x): ours in ladder order among Tibia's", fill=(20, 20, 20))
        cells = [(draw(i) if isinstance(i, str) else refs.get(i, (None, None))[1]) for i in row if not isinstance(i, str) or i in FIN]
        for z, yy in ((1, y + 16), (3, y + 16 + 38)):
            for k, im in enumerate(c for c in cells if c is not None):
                x = 10 + k * (34 * z + 2)
                img.paste(Image.new("RGB", (34 * z, 34 * z), SLOT), (x, yy))
                img.paste(big(im, z), (x + z, yy + z), big(im, z))
    OUT.mkdir(parents=True, exist_ok=True)
    f = OUT / (f"{group}_finished_lead.png" if lead else f"{group}_finished.png")
    img.save(f)
    print("wrote", f.relative_to(ROOT))


def main():
    for name in FIN:
        d = ICONS / slug(name)
        d.mkdir(parents=True, exist_ok=True)
        im = draw(name)
        im.save(d / "icon.png")
        big(im, 4).save(d / "icon_4x.png")
    for g in (sys.argv[1:] or GROUPS):
        if any(n in FIN for n in GROUPS[g][1]):
            sheet(g, False)
            sheet(g, True)


if __name__ == "__main__":
    main()
