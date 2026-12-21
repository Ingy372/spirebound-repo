#!/usr/bin/env python3
"""AR5 (the Armoury's own pieces): three rough sketch directions for each of the nine pieces Tibia has no item for.

  python art/sketches/ar5_sketches.py            # every sheet -> .local/review/armoury/
  python art/sketches/ar5_sketches.py bows       # one group

Sketch stage only (CLAUDE.md "Sketch first"): shape, colours and idea at game size, on plain grey, A / B / C.
Jay picks one direction per piece through the lead; only the pick is finished (art/ITEM_RULES.md).
Two sheets per group, both under .local/review/armoury/ (local only):
  <group>_sketches.png        ours only, for Jay
  <group>_lead_compare.png    the same with the neighbouring Tibia items beside them (comparison only, never committed)
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sketchkit import ROOT, R, Sketch, bez, big, circle  # noqa: E402

OUT = ROOT / ".local" / "review" / "armoury"
BG = (150, 150, 150)

# ---- our own colours (none taken from a Tibia item) ----
ASH = R((74, 62, 48), (252, 242, 216), (200, 180, 140))          # pale ash wood
HONEY = R((70, 40, 14), (250, 214, 140), (190, 130, 60))         # warmer ash, oiled
SLATE = R((18, 28, 44), (176, 206, 232), (66, 98, 138))          # slate-blue cord and cloth
IRON = R((20, 22, 28), (176, 184, 196), (80, 86, 100))
STEEL = R((40, 48, 62), (244, 248, 255), (140, 152, 172))
SILVER = R((70, 84, 100), (255, 255, 255), (196, 208, 222))
RUST = R((60, 14, 8), (246, 150, 100), (170, 60, 30))            # rust-red cord
MOSS = R((16, 34, 14), (176, 206, 110), (66, 110, 46))
PINE = R((8, 26, 24), (120, 180, 150), (30, 84, 70))
BONE = R((90, 76, 56), (255, 250, 232), (220, 204, 170))
RUSSET = R((54, 20, 8), (240, 160, 96), (150, 70, 30))           # hawk-feather red-brown
CREAM = R((120, 96, 66), (255, 250, 230), (232, 212, 172))
GOLD = R((80, 44, 6), (255, 246, 170), (220, 160, 36))
COPPER = R((60, 22, 10), (255, 200, 150), (200, 104, 60))
AMBER = R((110, 40, 0), (255, 244, 160), (250, 160, 20))
NIGHT = R((10, 10, 34), (130, 140, 220), (40, 44, 120))          # midnight indigo
PLUM = R((36, 8, 30), (226, 140, 200), (120, 40, 100))
TEAL = R((4, 40, 46), (170, 250, 240), (30, 150, 150))
GALE = R((40, 110, 120), (240, 255, 255), (150, 232, 230))       # pale wind glow
ROSE = R((90, 30, 44), (255, 226, 226), (226, 130, 150))
JADE = R((20, 60, 50), (214, 250, 226), (110, 190, 160))
CHAR = R((10, 8, 10), (110, 96, 100), (44, 36, 40))              # charred cover
EMBER = R((110, 14, 0), (255, 246, 170), (255, 120, 16))
OXBLOOD = R((40, 6, 8), (220, 110, 90), (120, 28, 26))
PAGE = R((120, 96, 60), (255, 248, 220), (226, 204, 156))
LEATHER = R((36, 18, 8), (214, 150, 96), (120, 68, 36))
FUR = R((50, 44, 40), (236, 230, 220), (150, 140, 130))
STAR = R((200, 170, 60), (255, 255, 236), (255, 240, 150))

PIECES = {}          # name -> {"group":..., "A": (fn, text), ...}


def piece(name, group, letter, text):
    def deco(fn):
        PIECES.setdefault(name, {"group": group})[letter] = (fn, text)
        return fn
    return deco


def limb(s, pts, w, rmp, **k):
    s.line(pts, w, rmp, **k)


# =====================================================================================================================
# ASHWOOD LONGBOW  (Ranger bow, level 20, uncommon, found in hunting grounds)
# =====================================================================================================================
@piece("ashwood longbow", "bows", "A", "tall pale stave, grip set low, slate cord, two feathers at the top nock")
def _(s):
    s.line([(3, 29), (29, 3)], 0.9, SLATE, tone=5, thresh=0.3)                       # string
    low = bez((3, 29), (4.5, 22), (8.5, 18.5))
    up = bez((8.5, 18.5), (13, 7), (29, 3))
    limb(s, low, (1.2, 2.6), ASH)
    limb(s, up, (2.6, 1.2), ASH)
    s.line(bez((7.2, 21), (8, 19), (9.6, 16.4)), 3.4, SLATE, lo=2, hi=6)             # low grip wrap
    s.px([(8, 20), (9, 18)], SLATE, 7)
    s.poly([(26, 6), (29.5, 9), (30, 14), (27.5, 11)], CREAM)                         # feathers
    s.poly([(24.5, 6), (25, 10.5), (23, 14), (22.5, 9)], RUSSET)
    s.px([(29, 13), (23, 13)], IRON, 1)


@piece("ashwood longbow", "bows", "B", "split limbs: two thin ash laths a side with a slit between, iron bands, iron-shod grip")
def _(s):
    s.line([(4, 29), (29, 4)], 0.9, RUST, tone=5, thresh=0.3)
    arc = bez((2.6, 28.4), (3.2, 7.2), (28.4, 2.6), 40)
    for sgn in (1.25, -1.25):                                                         # two laths, a slit between
        pts = []
        for i in range(2, 39):
            (x0, y0), (x1, y1) = arc[i - 1], arc[i + 1]
            L = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** .5
            pts.append((arc[i][0] + sgn * (y1 - y0) / L, arc[i][1] - sgn * (x1 - x0) / L))
        s.line([arc[0]] + pts + [arc[40]], 1.0, HONEY if sgn > 0 else ASH, tone=5 if sgn > 0 else 6, thresh=0.3)
    for i in (7, 33):                                                                 # iron bands
        x, y = arc[i]
        s.line([(x - 1.6, y - 1.6), (x + 1.6, y + 1.6)], 1.5, IRON, lo=1, hi=5)
    s.line(arc[17:24], 3.8, IRON, lo=1, hi=6)                                         # iron-shod riser
    s.px([(int(arc[20][0]), int(arc[20][1]))], STEEL, 7)


@piece("ashwood longbow", "bows", "C", "angular bow: two straight ash limbs meeting at a moss-wrapped knee, bone tips")
def _(s):
    s.line([(3, 29), (29, 3)], 0.9, CREAM, tone=6, thresh=0.3)
    limb(s, [(3, 29), (10.5, 11.5)], (1.3, 3.0), ASH)
    limb(s, [(10.5, 11.5), (29, 3)], (3.0, 1.3), ASH)
    s.poly([(7.6, 14.5), (9.4, 8.2), (15.6, 7.2), (13.2, 12.6), (11.4, 15.6)], MOSS)  # knee wrap
    s.px([(9, 13), (11, 10), (13, 9)], MOSS, 7)
    s.line([(3, 29), (1.6, 26.4)], 1.5, BONE, tone=6)                                 # bone tips, bent back
    s.line([(29, 3), (26.2, 1.6)], 1.5, BONE, tone=6)
    s.poly([(12.5, 13), (17, 12.5), (15, 16)], MOSS, lo=4, hi=7)                      # leaf arrow rest


# =====================================================================================================================
# HAWKLINE RECURVE  (Ranger bow, level 28, rare, from elites)
# =====================================================================================================================
def recurve_pts(depth=1.0):
    c = 16 - 7.0 * depth
    low = bez((5, 27), (2.5, 20), (c, c + 2.5)) + []
    up = bez((c + 2.5, c), (20, 2.5), (27, 5))
    return low, up


def sw(pts):
    """Mirror across the bow's own axis (swap x and y), to draw one limb and get the other."""
    return [(y, x) for x, y in pts]


@piece("hawkline recurve", "bows", "A", "wing bow: each limb a hawk's wing, russet and cream flight feathers swept back, amber eye at the grip")
def _(s):
    s.line([(6, 29), (29, 6)], 0.9, CREAM, tone=7, thresh=0.3)
    up = bez((16.5, 13.5), (20.5, 8.5), (29, 6))
    wing = [(16, 13.5), (12.6, 8.4), (15.2, 7.2), (17, 9.6), (17, 4.4), (20, 3.6), (21.4, 7.6), (22.6, 2.6), (25.6, 2.4), (25.8, 6.4), (29.4, 4.6), (29, 6.5)]
    covert = [(16.5, 13.5), (15.4, 10), (17.8, 10.6), (18.6, 7.4), (21, 8.6), (22.6, 5.8), (24.6, 7.4), (28, 6)]
    for f in (lambda q: q, sw):
        s.poly(f(wing), CREAM, lo=4, hi=7)
        s.poly(f(covert), RUSSET, lo=3, hi=6)
    limb(s, up, (2.4, 1.3), RUSSET, lo=0, hi=4)
    limb(s, sw(up), (2.4, 1.3), RUSSET, lo=0, hi=4)
    s.ell(14.5, 14.5, 3.0, 3.0, GOLD)                                                 # grip boss, a hawk's eye
    s.px([(14, 14), (15, 14), (14, 15), (15, 15)], AMBER, 5)
    s.px([(14, 14)], AMBER, 7)
    s.px([(15, 15)], CHAR, 0)


@piece("hawkline recurve", "bows", "B", "talon bow: blue-black limbs ending in bone talons, a copper hawk's head with hooked beak for the grip")
def _(s):
    s.line([(7, 27), (27, 7)], 0.9, COPPER, tone=6, thresh=0.3)
    up = bez((14.5, 11), (20, 3.5), (27, 7))
    limb(s, up, (2.6, 1.5), SLATE, lo=0, hi=5)
    limb(s, sw(up), (2.6, 1.5), SLATE, lo=0, hi=5)
    tal = bez((27, 7), (30.4, 8), (29, 11.6))
    s.line(tal, (1.9, 0.8), BONE, tone=6)                                             # talons curl forward
    s.line(sw(tal), (1.9, 0.8), BONE, tone=6)
    # hawk head in profile, looking up-left: copper skull, cream brow, hooked gold beak
    s.poly([(15.5, 10), (16.4, 14), (13.6, 16.4), (10, 15), (7.6, 11.4), (9.4, 8), (12.8, 8)], COPPER)
    s.poly([(9.4, 8), (7.6, 11.4), (5.6, 10.6), (4.6, 13), (3.4, 9.4), (6, 6.2)], GOLD, lo=4, hi=7)
    s.px([(4, 12), (4, 11)], CHAR, 1)                                                 # the hook's dark tip
    s.px([(9, 9), (10, 8), (11, 8), (12, 8)], CREAM, 7)                               # brow
    s.px([(10, 10)], CHAR, 0)                                                         # eye
    s.px([(11, 10)], AMBER, 7)
    s.px([(13, 14), (14, 12), (12, 13)], COPPER, 1)                                   # neck feathers


@piece("hawkline recurve", "bows", "C", "falconer's bow: short double-curved plum bow, brass sight ring, two jesses with bells")
def _(s):
    s.line([(5, 26), (26, 5)], 0.9, TEAL, tone=6, thresh=0.3)
    low = bez((5, 26), (0.5, 15.5), (10.5, 15))
    limb(s, low, (1.3, 2.8), PLUM)
    limb(s, sw(low)[::-1], (2.8, 1.3), PLUM)
    limb(s, bez((10.5, 15), (11, 11), (15, 10.5)), 2.4, LEATHER)                       # set-back grip
    s.line(circle(15.2, 15.2, 2.6), 1.0, GOLD, tone=6, thresh=0.3)                     # sight ring on the string
    s.line([(5, 26), (3.6, 27.6)], 1.4, GOLD, tone=6)
    s.line([(26, 5), (27.6, 3.6)], 1.4, GOLD, tone=6)
    s.line([(6.5, 21), (10, 25.5), (10.5, 29)], 1.0, LEATHER, tone=5, thresh=0.3)      # jesses
    s.line([(7.5, 19.5), (13, 23), (15.5, 26.5)], 1.0, LEATHER, tone=5, thresh=0.3)
    s.ell(10.6, 29.6, 1.5, 1.5, GOLD, lo=4, hi=7)                                      # bells
    s.ell(16, 27.4, 1.5, 1.5, GOLD, lo=4, hi=7)


# =====================================================================================================================
# IRONBRACE CROSSBOW  (Ranger crossbow, level 20, uncommon, hunting grounds).  Ours point up-right (ITEM_RULES I2).
# =====================================================================================================================
@piece("ironbrace crossbow", "crossbows", "A", "ash stock, curved iron prod held by a riveted iron brace plate, stirrup ring at the nose, rust cord")
def _(s):
    s.line([(12.5, 5.5), (26.5, 19.5)], 0.9, RUST, tone=5, thresh=0.3)       # string drawn back to the nut
    s.line([(4.5, 27.5), (23, 9)], (3.6, 2.6), ASH)                                    # stock
    s.poly([(2.2, 26.6), (5.4, 29.8), (7.4, 27.8), (4.2, 24.6)], IRON, lo=1, hi=5)     # iron butt plate
    s.line([(8.5, 23.5), (11, 21)], 3.4, RUST)                                         # cord grip
    s.line(circle(26, 6, 2.3), 1.1, IRON, tone=4, thresh=0.3)                          # stirrup
    s.poly([(17.5, 8), (24, 14.5), (15.5, 16.5)], IRON, lo=1, hi=5)                    # the brace plate
    s.px([(18, 10), (21, 13), (17, 14)], STEEL, 7)                                     # rivets
    s.line(bez((12.5, 5.5), (24.5, 7.5), (26.5, 19.5)), (1.4, 1.4), IRON, lo=2, hi=6)  # prod
    s.line(bez((17, 6.6), (23.6, 8.4), (25.4, 15)), 2.2, IRON, lo=2, hi=6)


@piece("ironbrace crossbow", "crossbows", "B", "windlass crossbow: short iron-plated stock, straight steel prod, a big spoked crank wheel at the butt")
def _(s):
    s.line([(13, 6), (16, 16), (26, 19)], 0.9, RUST, tone=5, thresh=0.3)
    s.line([(9, 23), (23.5, 8.5)], 4.2, ASH)
    s.line([(12, 20), (21, 11)], 2.2, IRON, lo=1, hi=5)                                # top plate
    s.px([(13, 19), (16, 16), (19, 13)], STEEL, 7)
    s.line([(13, 6), (26, 19)], 2.2, STEEL)                                            # straight prod
    s.poly([(11.2, 5.6), (13.4, 3.6), (14.6, 6.2), (12.6, 7.6)], IRON, lo=1, hi=5)     # prod end caps
    s.poly([(24.4, 19.4), (25.8, 17.4), (28.4, 18.6), (26.4, 20.8)], IRON, lo=1, hi=5)
    s.line(circle(7.2, 24.8, 4.3), 1.6, IRON, lo=1, hi=6, thresh=0.3)                  # crank wheel
    s.line([(4.2, 21.8), (10.2, 27.8)], 0.9, IRON, tone=3, thresh=0.3)
    s.line([(4.2, 27.8), (10.2, 21.8)], 0.9, IRON, tone=3, thresh=0.3)
    s.ell(7.2, 24.8, 1.3, 1.3, RUST, lo=4, hi=7)                                       # hub
    s.line([(3.4, 28.6), (1.8, 30.2)], 1.8, ASH, tone=6)                               # crank handle


@piece("ironbrace crossbow", "crossbows", "C", "twin-prod crossbow: two steel prods one behind the other, iron cheek plates, a cocking lever along the stock")
def _(s):
    s.line([(14.5, 4.5), (27.5, 17.5)], 0.9, RUST, tone=5, thresh=0.3)
    s.line([(11.5, 11.5), (20.5, 20.5)], 0.9, RUST, tone=5, thresh=0.3)
    s.line([(4, 28), (24, 8)], (3.2, 2.8), HONEY)
    s.poly([(2.4, 27.4), (4.8, 30), (8, 28.6), (5.2, 24.4)], HONEY, lo=1, hi=4)        # flared butt
    s.line([(15, 17), (22, 10)], 3.6, IRON, lo=1, hi=5)                                # cheek plates
    s.px([(16, 16), (21, 11)], STEEL, 7)
    s.line(bez((14.5, 4.5), (25.5, 6.5), (27.5, 17.5)), 2.0, STEEL)                    # front prod
    s.line(bez((11.5, 11.5), (19, 13), (20.5, 20.5)), 1.6, STEEL, lo=1, hi=5)          # second prod
    s.line([(7.5, 21.5), (13.5, 15.5)], 1.0, IRON, tone=5, thresh=0.3)                 # cocking lever
    s.line([(7.5, 21.5), (6, 20)], 1.4, IRON, tone=4)


# =====================================================================================================================
# GALEWIND ARBALEST  (Ranger crossbow, level 28, rare, elites)
# =====================================================================================================================
@piece("galewind arbalest", "crossbows", "A", "swallow-wing arbalest: two silver blade limbs swept hard back, a teal pennon streaming from each tip")
def _(s):
    s.line([(9.5, 7.5), (24.5, 22.5)], 0.9, GALE, tone=6, thresh=0.3)
    s.poly([(9.4, 6), (10.4, 9.4), (3.5, 14.5), (6.4, 10.4), (3, 10)], TEAL, lo=3, hi=7)       # swallow-tail pennons, streaming back
    s.poly([(26, 22.6), (22.6, 21.6), (17.5, 28.5), (21.6, 25.6), (22, 29)], TEAL, lo=2, hi=6)
    s.line([(5, 27), (24, 8)], (2.6, 2.0), SILVER, lo=1, hi=6)                         # slim pale stock
    s.line([(7, 25), (9.5, 22.5)], 3.0, TEAL)                                          # grip wrap
    s.poly([(27.5, 4.5), (21, 7.2), (9.5, 6.6), (9, 8.6), (20.6, 10.6)], SILVER)       # left wing limb
    s.poly([(27.5, 4.5), (24.8, 11), (25.4, 22.5), (23.4, 23), (21.4, 11.4)], SILVER, lo=1, hi=5)
    s.px([(22, 9), (23, 10)], GALE, 7)
    s.ell(22.5, 9.5, 1.6, 1.6, TEAL, lo=4, hi=7)                                       # wind stone at the root


@piece("galewind arbalest", "crossbows", "B", "whirlwind arbalest: a glowing wind-wheel for the lock, silver limbs whose tips curl forward like horns")
def _(s):
    s.line([(12.5, 4.5), (27.5, 19.5)], 0.9, SILVER, tone=7, thresh=0.3)
    s.line([(4, 28), (22.5, 9.5)], (3.0, 2.4), NIGHT, lo=2, hi=6)                      # dark blue stock
    s.poly([(2.2, 27), (5, 29.8), (7.6, 28), (4.4, 24.4)], SILVER, lo=2, hi=6)
    mir = lambda pts: [(32 - y, 32 - x) for x, y in pts]                               # mirror across the stock
    left = bez((22.5, 9.5), (15, 10.5), (12.5, 4.5))
    curl = bez((12.5, 4.5), (11.6, 1.6), (14.6, 1.6))
    s.line(left, (2.6, 1.2), SILVER)
    s.line(mir(left), (2.6, 1.2), SILVER, lo=1, hi=5)
    s.line(curl, 1.1, SILVER, tone=7, thresh=0.3)                                      # tips curl forward
    s.line(mir(curl), 1.1, SILVER, tone=6, thresh=0.3)
    s.ell(13.5, 18.5, 4.4, 4.4, TEAL, lo=1, hi=4)                                      # wind-wheel
    s.ell(13.5, 18.5, 3.2, 3.2, GALE, lo=3, hi=7)
    s.line(bez((13.5, 18.5), (15.5, 16), (13.5, 15.2)), 0.9, TEAL, tone=2, thresh=0.3) # swirl
    s.line(bez((13.5, 18.5), (11.5, 21), (13.5, 21.8)), 0.9, TEAL, tone=2, thresh=0.3)
    s.line(bez((13.5, 18.5), (16, 20.5), (16.8, 18.5)), 0.9, TEAL, tone=2, thresh=0.3)
    s.line(bez((13.5, 18.5), (11, 16.5), (10.2, 18.5)), 0.9, TEAL, tone=2, thresh=0.3)


@piece("galewind arbalest", "crossbows", "C", "the bolt-bow: built like one great bolt, a silver head for a nose, three long pale feathers at the tail, a small steel prod")
def _(s):
    s.line([(14, 8), (24, 18)], 0.9, GALE, tone=6, thresh=0.3)
    s.poly([(1.5, 25), (6.5, 20), (11, 21), (4.5, 27.5)], GALE, lo=3, hi=7)            # tail feathers
    s.poly([(4.5, 27.5), (11, 21), (12, 25.5), (7, 30.5)], SILVER, lo=2, hi=6)
    s.px([(4, 24), (6, 22), (8, 27), (10, 25)], TEAL, 3)
    s.line([(6, 26), (23, 9)], 2.2, BONE, lo=2, hi=6)                                  # shaft
    s.line([(11, 21), (12.5, 19.5)], 2.8, TEAL)
    s.line([(18, 14), (19.5, 12.5)], 2.8, TEAL)
    s.poly([(30.5, 1.5), (21, 6), (24.4, 7.6), (26, 11)], SILVER)                      # bolt-head nose
    s.px([(27, 4), (26, 5)], STAR, 7)
    s.line(bez((14, 8), (21.5, 10.5), (24, 18)), 1.8, STEEL, lo=1, hi=6)               # small prod


# =====================================================================================================================
# RANGER'S HOOD  (Ranger helmet, level 26, rare, elites)
# =====================================================================================================================
def zig(x0, x1, y, depth, n):
    """A dagged (zigzag) hem from x0 to x1 at height y."""
    pts, w = [], (x1 - x0) / n
    for i in range(n):
        pts += [(x0 + i * w, y), (x0 + (i + .5) * w, y + depth)]
    return pts + [(x1, y)]


@piece("ranger's hood", "ranger", "A", "hawk cowl: moss hood with a leather beak-peak over the brow, a hawk feather pinned at the side, dagged collar")
def _(s):
    s.poly([(4, 22), (28, 22)][:1] + [(4, 22), (6, 19), (26, 19), (28, 22)] + zig(28, 4, 25, 4, 5), MOSS, lo=1, hi=4)   # collar
    s.poly([(7, 21), (6.4, 13), (9, 7), (13.5, 4), (18.5, 4), (23, 7), (25.6, 13), (25, 21)], MOSS)                      # hood
    s.ell(16, 16.5, 5.6, 5.2, CHAR, lo=0, hi=2)                                                                          # face
    s.poly([(9.6, 11.4), (22.4, 11.4), (19.6, 14), (16, 19.6), (12.4, 14)], LEATHER, lo=3, hi=7)                         # beak-peak
    s.px([(16, 18), (16, 17)], CHAR, 1)
    s.poly([(22.6, 13), (25.6, 2), (28.6, 4.4), (25.4, 13.6)], RUSSET, lo=3, hi=6)                                       # feather
    s.px([(26, 4), (27, 5), (26, 7), (25, 9)], CREAM, 7)
    s.ell(23.6, 13.6, 1.7, 1.7, GOLD, lo=4, hi=7)                                                                        # pin


@piece("ranger's hood", "ranger", "B", "trail hood: russet hood seen from the side with a long knotted tail behind and a collar of bronze scales")
def _(s):
    s.line(bez((22, 9), (29, 10), (27.5, 20)), (3.4, 1.6), RUSSET, lo=1, hi=5)                                           # tail
    s.ell(27.4, 21.6, 1.9, 1.9, RUSSET, lo=3, hi=6)                                                                      # knot
    s.line([(27.4, 23), (26.4, 27.6)], 1.2, RUSSET, tone=4)
    s.line([(27.8, 23), (29.4, 27)], 1.2, RUSSET, tone=3)
    s.poly([(4, 20), (5, 12), (8.5, 6.5), (14, 4), (19.5, 5), (23.5, 9.5), (24.5, 16), (23, 21)], RUSSET)                # hood
    s.poly([(4.4, 20.4), (5, 13), (8, 9.4), (11.6, 9.8), (13.4, 14), (12.6, 20.4)], CHAR, lo=0, hi=2)                    # face opening
    s.line([(8, 9.2), (12, 9.6), (14, 14), (13.2, 20.4)], 1.3, CREAM, tone=5, thresh=0.3)                                # stitched rim
    s.poly([(2.5, 20), (24.5, 20), (26.5, 24)] + zig(26.5, 1.5, 26.5, 2.6, 6) + [(1.5, 24)], COPPER, lo=2, hi=6)         # scale collar
    for x in range(3, 26, 4):
        s.px([(x, 22), (x + 2, 24)], GOLD, 7)
        s.px([(x + 1, 23), (x + 3, 25)], COPPER, 1)


@piece("ranger's hood", "ranger", "C", "leafcrest hood: dark pine hood with a crest of autumn leaves standing along the top, bone toggle at the throat")
def _(s):
    for x, h, col in ((9.5, 5, RUSSET), (13, 7.5, AMBER), (17, 9, RUSSET), (21, 7, AMBER), (24, 4.5, RUSSET)):           # crest leaves
        base = 10 + abs(x - 16.5) * .35
        s.poly([(x - .6, base), (x - 2.2, base - h * .55), (x, base - h), (x + 2.2, base - h * .55), (x + .6, base)], col, lo=3, hi=7)
        s.line([(x, base - 1), (x, base - h + 1.5)], 0.7, col, tone=1, thresh=0.3)
    s.poly([(4, 29), (5.4, 22), (7, 14), (10, 9.6), (14, 8), (19, 8), (23, 9.6), (26, 14), (27.6, 22), (29, 29), (22, 27), (16, 30), (10, 27)], PINE)
    s.poly([(11, 15), (13, 12.4), (16.5, 11.4), (20, 12.4), (22, 15), (21.6, 21), (16.5, 24.6), (11.4, 21)], CHAR, lo=0, hi=2)   # arched opening
    s.line([(11, 21), (10.6, 15), (13, 12), (16.5, 11), (20, 12), (22.4, 15), (22, 21)], 1.0, PINE, tone=6, thresh=0.3)
    s.line([(11.4, 21.4), (16.5, 25), (21.6, 21.4)], 1.3, LEATHER, lo=3, hi=6)                                           # throat strap
    s.ell(16.5, 25.4, 1.7, 1.5, BONE, lo=5, hi=7)


# =====================================================================================================================
# RANGER'S CLOAK  (Ranger body armour, level 26, rare, elites)
# =====================================================================================================================
@piece("ranger's cloak", "ranger", "A", "featherfall cloak: a moss cloak that flares out and ends in three rows of hawk feathers, open down the front, leather shoulder guard")
def _(s):
    def edge(y):                                    # the cloak's left and right edge at height y
        k = (y - 10) / 16
        return 6 - 3.4 * k, 26 + 3.4 * k
    for k, col in ((2, RUSSET), (1, CREAM), (0, RUSSET)):                              # bottom row first
        y = 16 + 4.2 * k
        (xl, xr), (bl, br) = edge(y - 3), edge(y + 1)
        s.poly([(xl, y - 3), (xr, y - 3)] + zig(br, bl, y + 1, 3.6, 6), col, lo=3, hi=7)
    s.poly([(10, 4.6), (22, 4.6), (26, 10), (27.2, 15), (4.8, 15), (6, 10)], MOSS)                                       # shoulders and back
    s.poly([(16, 7), (17.6, 15), (19, 30), (13, 30), (14.4, 15)], PINE, lo=0, hi=2)                                      # open front
    s.ell(16, 5.4, 3.4, 1.7, CHAR, lo=0, hi=1)                                                                           # neck
    s.ell(9.2, 8.4, 4.2, 3.2, LEATHER)                                                                                   # shoulder guard
    s.px([(8, 7), (10, 9)], GOLD, 7)
    s.ell(16, 8.6, 1.7, 1.7, GOLD, lo=4, hi=7)                                                                           # clasp


@piece("ranger's cloak", "ranger", "B", "leafmail mantle: a shoulder cape of green leather leaves over a laced brown jerkin, bronze leaf brooch")
def _(s):
    s.poly([(10, 12), (22, 12), (23.5, 29), (8.5, 29)], LEATHER)                                                         # jerkin
    s.line([(16, 15), (16, 28)], 1.0, CHAR, tone=1, thresh=0.3)
    s.px([(15, 18), (17, 20), (15, 22), (17, 24), (15, 26)], CREAM, 6)                                                   # lacing
    s.line([(9.4, 24), (22.6, 24)], 1.6, LEATHER, lo=0, hi=2)                                                            # belt
    s.px([(16, 24)], GOLD, 7)
    s.poly([(4.5, 9)] + zig(3, 29, 14.5, 4.2, 5)[::-1][::-1] + [(27.5, 9)], PINE, lo=2, hi=5)                            # lower leaves
    s.poly([(7, 6), (10, 4), (22, 4), (25, 6)] + zig(27.5, 4.5, 10, 3.6, 4), MOSS, lo=3, hi=7)                           # upper leaves
    for x in (7.4, 13, 19, 24.6):
        s.line([(x, 7), (x, 12)], 0.8, MOSS, tone=1, thresh=0.3)                                                         # leaf ribs
    s.ell(16, 4.8, 3.2, 1.5, CHAR, lo=0, hi=1)
    s.poly([(16, 6.4), (18.4, 9), (16, 12.4), (13.6, 9)], GOLD, lo=4, hi=7)                                              # brooch
    s.px([(16, 9)], COPPER, 1)


@piece("ranger's cloak", "ranger", "C", "wolfcollar poncho: a dark pine poncho hanging to a point, thick grey fur collar, orange stitched hem, bone toggles")
def _(s):
    s.poly([(16, 30.5), (2.5, 14), (7, 8), (25, 8), (29.5, 14)], PINE)
    s.line([(5.5, 15), (16, 27.6), (26.5, 15)], 1.0, AMBER, tone=4, thresh=0.3)                                          # stitched hem
    s.px([(8, 18), (11, 22), (14, 25), (18, 25), (21, 22), (24, 18)], AMBER, 7)
    s.line([(16, 12), (16, 24)], 0.8, PINE, tone=0, thresh=0.3)                                                          # front fold
    s.ell(16, 15.4, 1.5, 1.2, BONE, lo=5, hi=7)
    s.ell(16, 19.6, 1.5, 1.2, BONE, lo=5, hi=7)
    s.ell(16, 7.6, 9.2, 4.6, FUR)                                                                                        # fur collar
    s.px([(9, 6), (12, 4), (16, 4), (20, 4), (23, 6), (11, 10), (15, 11), (19, 11), (22, 10)], FUR, 7)
    s.px([(8, 9), (13, 8), (18, 8), (23, 9), (10, 5), (21, 5)], FUR, 1)
    s.ell(16, 6.8, 4.0, 1.7, CHAR, lo=0, hi=1)


# =====================================================================================================================
# STARWEAVE HAT  (Arcanist and Mystic helmet, level 26, rare, elites)
# =====================================================================================================================
def star(s, x, y, tone=7):
    s.px([(x, y)], STAR, 7)
    s.px([(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)], STAR, tone - 2)


@piece("starweave hat", "mage", "A", "star-map cap: a wide flat midnight disc worn tilted, a constellation stitched in silver across its top, a star charm hanging from the rim")
def _(s):
    s.line([(27.5, 16), (27.5, 24)], 0.8, SILVER, tone=5, thresh=0.3)                                                    # charm thread
    s.poly([(9, 17), (23, 17), (22, 26.4), (16, 27.6), (10, 26.4)], NIGHT, lo=0, hi=3)                                   # head band
    s.line(bez((10, 24), (16, 26.6), (22, 24)), 1.2, SILVER, tone=5, thresh=0.3)
    s.ell(16, 12.5, 14.2, 8.2, NIGHT, lo=1, hi=5)                                                                        # the disc
    s.line(circle(16, 12.5, 13.4, 30, 15, 165), 0.9, SILVER, tone=4, thresh=0.3)                                         # silver rim
    s.line([(6, 12), (10, 9), (15, 8), (18, 12), (23, 10), (25, 14)], 0.7, SILVER, tone=3, thresh=0.25)                  # constellation
    s.px([(6, 12), (10, 9), (15, 8), (18, 12), (23, 10), (25, 14), (12, 15), (20, 16)], STAR, 7)
    star(s, 27, 26)


@piece("starweave hat", "mage", "B", "moon cap: a round teal cap with a standing silver crescent at the brow and a sheer star-sewn veil falling behind")
def _(s):
    s.poly([(19, 11), (26, 13), (30, 20), (29.4, 29), (25, 26.4), (22.4, 29), (20, 21)], NIGHT, lo=4, hi=7)              # veil
    s.px([(24, 17), (27, 21), (23, 23), (26, 25), (22, 19)], STAR, 7)
    s.poly([(5, 21), (5.6, 15), (8.6, 11), (13, 9.4), (18, 10.4), (21.4, 14), (22, 21)], TEAL, lo=1, hi=5)               # cap
    s.poly([(4.4, 20), (22.6, 20), (22.6, 23.4), (4.4, 23.4)], SILVER, lo=3, hi=7)                                       # band
    s.px([(7, 22), (11, 22), (15, 22), (19, 22)], TEAL, 2)
    s.ell(11.5, 7.5, 5.2, 5.2, STAR, lo=4, hi=7)                                                                         # crescent
    s.cut(circle(13.4, 5.8, 4.2))
    s.poly([(10.4, 11.4), (12.6, 11.4), (12, 14), (11, 14)], SILVER, lo=3, hi=6)                                         # its mount


@piece("starweave hat", "mage", "C", "orrery crown: a low violet cloth band with two tall gold wire hoops arching over it, a star at the top and a small moon riding one wire")
def _(s):
    s.line(bez((6.4, 21), (6, 0), (25.6, 21)), 0.9, GOLD, tone=6, thresh=0.3)                                            # hoops
    s.line(bez((11, 21), (27, -2), (23, 21)), 0.9, GOLD, tone=4, thresh=0.3)
    s.poly([(5, 20), (27, 20), (26.4, 27), (16, 29.6), (5.6, 27)], PLUM, lo=2, hi=6)                                     # band
    s.ell(16, 20.2, 11, 2.2, PLUM, lo=0, hi=2)                                                                           # the opening
    s.line(bez((5.4, 25.4), (16, 28.8), (26.6, 25.4)), 1.2, GOLD, tone=5, thresh=0.3)                                    # hem braid
    s.px([(9, 23), (13, 24), (19, 24), (23, 23)], STAR, 7)
    star(s, 15, 9)
    s.px([(14, 8), (16, 8), (14, 10), (16, 10)], STAR, 4)
    s.ell(24, 8.4, 1.9, 1.9, SILVER, lo=4, hi=7)                                                                         # moon bead
    s.px([(25, 9)], NIGHT, 3)


# =====================================================================================================================
# SILKWEAVE SKIRT  (Arcanist and Mystic legs, level 18, uncommon, hunting grounds)
# =====================================================================================================================
def scallop(x0, x1, y, depth, n):
    pts, w = [], (x1 - x0) / n
    for i in range(n):
        a = x0 + i * w
        pts += [(a, y), (a + w * .2, y + depth * .8), (a + w * .5, y + depth), (a + w * .8, y + depth * .8)]
    return pts + [(x1, y)]


@piece("silkweave skirt", "mage", "A", "petal skirt: three tiers of rounded silk panels, rose over cream over rose, a knotted sash with long ends at the hip")
def _(s):
    s.poly([(4, 20)] + scallop(4, 28, 25, 4.4, 4) + [(28, 20)], ROSE, lo=1, hi=5)
    s.poly([(6, 13)] + scallop(5.6, 26.4, 19, 4, 3) + [(26, 13)], CREAM, lo=3, hi=7)
    s.poly([(9, 7)] + scallop(7.6, 24.4, 12.6, 3.6, 3)[::1] + [(23, 7)], ROSE, lo=3, hi=7)
    s.poly([(9, 4), (23, 4), (23.6, 8), (8.4, 8)], PLUM, lo=2, hi=6)                                                     # sash
    s.ell(9.4, 6.4, 2.1, 2.1, PLUM, lo=4, hi=7)                                                                          # knot
    s.line(bez((9, 8), (6, 12), (7, 18)), (1.8, 1.0), PLUM, lo=2, hi=5)
    s.line(bez((10, 8), (11, 12), (9.6, 15)), (1.6, 1.0), PLUM, lo=3, hi=6)


@piece("silkweave skirt", "mage", "B", "wrap skirt: long pale jade silk wrapped across the front, a woven band down the slanting edge, gold cord and tassels")
def _(s):
    s.poly([(10, 5), (22, 5), (27.5, 29.5), (4.5, 29.5)], PINE, lo=1, hi=4)                                              # under layer
    s.poly([(10, 5), (22, 5), (27.5, 29.5), (11, 29.5), (20.5, 8)], JADE)                                                # right fall
    s.poly([(10, 5), (20.5, 5.4), (12.4, 26), (6, 24)], JADE, lo=3, hi=7)                                                # front wrap
    s.line([(20.2, 6.6), (12.2, 26)], 1.7, TEAL, lo=2, hi=5)                                                             # woven edge band
    s.px([(19, 9), (17, 13), (16, 17), (14, 21), (13, 24)], STAR, 6)
    s.line([(23.4, 14), (25.6, 24)], 0.8, JADE, tone=2, thresh=0.3)                                                      # fold
    s.poly([(9.6, 4), (22.4, 4), (22.8, 7.2), (9.2, 7.2)], TEAL, lo=1, hi=4)                                             # waistband
    s.line([(21, 7), (23.4, 13)], 0.9, GOLD, tone=6, thresh=0.3)                                                         # cord
    s.line([(22, 7), (26, 11)], 0.9, GOLD, tone=5, thresh=0.3)
    s.poly([(22.6, 12.6), (24.6, 12.6), (24.8, 16.4), (22.4, 16.4)], GOLD, lo=3, hi=7)                                   # tassels
    s.poly([(25.4, 10.6), (27.4, 10.6), (27.8, 14), (25.2, 14)], GOLD, lo=3, hi=7)


@piece("silkweave skirt", "mage", "C", "pleated kilt: a short, flaring plum skirt in sharp pleats, a broad woven belt with a square silver plate")
def _(s):
    n = 7
    top = [(9 + 14 * i / n, 8) for i in range(n + 1)]
    bot = [(2.5 + 27 * i / n, 25.5) for i in range(n + 1)]
    for i in range(n):
        pts = [top[i], top[i + 1], bot[i + 1], ((bot[i][0] + bot[i + 1][0]) / 2, 28.6), bot[i]]
        s.poly(pts, PLUM, lo=(1 if i % 2 else 3), hi=(4 if i % 2 else 7))
    s.poly([(8.4, 3.6), (23.6, 3.6), (24, 8.6), (8, 8.6)], LEATHER, lo=2, hi=6)                                          # belt
    s.px([(10, 5), (12, 7), (20, 5), (22, 7), (10, 7), (22, 5)], GOLD, 7)
    s.poly([(13.4, 3), (18.6, 3), (18.6, 9.4), (13.4, 9.4)], SILVER, lo=3, hi=7)                                         # plate
    s.px([(16, 6), (15, 6), (16, 5), (16, 7), (17, 6)], PLUM, 3)


# =====================================================================================================================
# EMBER-BOUND GRIMOIRE  (Arcanist and Mystic spellbook, level 26, rare, elites)
# =====================================================================================================================
@piece("ember-bound grimoire", "grimoire", "A", "the chained book: a charred black tome lying askew, bound shut by two chains and a brass lock, fire glowing through cracks and licking from one corner")
def _(s):
    s.poly([(21, 5), (24, 0.6), (25, 4.4), (28.4, 2.6), (27, 7.4), (29.6, 8.4), (25, 10.5)], EMBER, lo=3, hi=7)          # flame
    s.poly([(12, 27), (27, 20), (28.4, 22.6), (13.4, 30)], PAGE, lo=3, hi=7)                                             # page edge
    s.poly([(6, 10), (12, 27), (10.2, 28.2), (4.2, 11.2)], OXBLOOD, lo=1, hi=4)                                          # spine
    s.poly([(6, 10), (21, 4), (27, 20), (12, 27)], CHAR, lo=1, hi=5)                                                     # cover
    s.px([(9, 13), (10, 14), (11, 14), (12, 15), (12, 16), (20, 8), (21, 9), (21, 10), (22, 11), (15, 22), (16, 23), (17, 23), (22, 17), (23, 17)], EMBER, 4)
    s.px([(10, 14), (21, 9), (16, 23)], EMBER, 7)
    s.line([(8.6, 18.4), (24.4, 12)], 1.5, IRON, lo=3, hi=7)                                                             # chains
    s.line([(13.6, 6.8), (19.6, 23.6)], 1.5, IRON, lo=3, hi=7)
    s.px([(10, 18), (13, 17), (20, 14), (23, 13), (14, 9), (15, 12), (18, 19), (19, 22)], IRON, 0)                       # links
    s.poly([(14.2, 13), (18.8, 13), (18.8, 17.8), (14.2, 17.8)], GOLD, lo=3, hi=7)                                       # lock
    s.px([(16, 15), (16, 16)], CHAR, 0)


@piece("ember-bound grimoire", "grimoire", "B", "the open book: lying open with lines of ember script glowing on its pages, a burning sigil, a red ribbon, a small flame standing over the fold")
def _(s):
    s.poly([(2, 12.4), (15.6, 7.4), (29.6, 10.6), (30.4, 27.6), (16.4, 25.2), (3, 29.4)], OXBLOOD, lo=1, hi=4)           # cover under
    s.poly([(3.4, 13), (15.4, 8.8), (16, 23.6), (4.2, 27.6)], PAGE, lo=4, hi=7)                                          # left page
    s.poly([(16.6, 8.8), (28.4, 11.6), (29, 26), (16.8, 23.6)], PAGE, lo=3, hi=6)                                        # right page
    for y, (a, b) in ((13, (6, 13)), (16, (6, 12)), (19, (6, 13)), (22, (7, 11))):
        s.px([(x, y - (x - 6) // 4) for x in range(a, b + 1) if x % 4 != 1], EMBER, 4)                                   # script
    s.line(circle(22.6, 17.4, 3.4), 1.0, EMBER, tone=4, thresh=0.3)                                                      # sigil
    s.px([(22, 17), (23, 17), (22, 18)], EMBER, 7)
    s.px([(19, 12), (21, 12), (23, 13), (25, 13)], EMBER, 3)
    s.line([(16, 23), (16.6, 27), (15, 30.4)], 1.6, R((70, 0, 6), (255, 150, 130), (200, 24, 30)), lo=3, hi=6)            # ribbon
    s.poly([(16, 9.6), (13.4, 6), (15.4, 4.4), (15.4, 1), (18.4, 4.4), (18.6, 7.4)], EMBER, lo=3, hi=7)                  # flame
    s.px([(16, 7), (16, 6)], STAR, 7)
    s.px([(2, 12), (29, 11), (30, 27), (3, 29)], GOLD, 6)                                                                # brass corners


@piece("ember-bound grimoire", "grimoire", "C", "the coal-heart book: a thick oxblood tome standing up, a round window in its cover holding a live coal in brass claws, two clasps")
def _(s):
    s.poly([(5, 7), (8, 4.6), (23, 2.6), (20.4, 5)], PAGE, lo=4, hi=7)                                                   # top of the pages
    s.poly([(5, 7), (8.4, 5), (9.4, 28), (6, 29.6)], OXBLOOD, lo=0, hi=3)                                                # spine
    s.px([(6, 11), (7, 10), (6, 18), (7, 17), (7, 24), (6, 25)], GOLD, 6)                                                # spine bands
    s.poly([(8.4, 5), (23, 3), (24.4, 26), (9.4, 28)], OXBLOOD, lo=2, hi=6)                                              # cover
    s.poly([(20, 3.4), (23, 3), (23.2, 6.4)], GOLD, lo=4, hi=7)                                                          # corner caps
    s.poly([(21.4, 26.4), (24.4, 26), (24.2, 22.8)], GOLD, lo=3, hi=6)
    s.line([(20.6, 9.4), (26, 8.8)], 1.7, LEATHER, lo=3, hi=6)                                                           # clasps
    s.line([(21, 21.4), (26.4, 20.8)], 1.7, LEATHER, lo=3, hi=6)
    s.px([(26, 9), (26, 21)], GOLD, 7)
    s.ell(16, 15.4, 5.6, 5.6, GOLD, lo=2, hi=7)                                                                          # window ring
    s.ell(16, 15.4, 4.0, 4.0, EMBER, lo=2, hi=7)                                                                         # the coal
    s.px([(15, 14), (14, 14), (15, 13)], STAR, 7)
    s.px([(17, 17), (18, 16), (16, 18)], EMBER, 0)
    s.px([(16, 10), (16, 20), (11, 15), (21, 15)], GOLD, 7)                                                              # claws


# =====================================================================================================================
# sheets
# =====================================================================================================================
GROUPS = {
    "bows": ("Bows", ["ashwood longbow", "hawkline recurve"], [3350, 7438, 8027]),
    "crossbows": ("Crossbows", ["ironbrace crossbow", "galewind arbalest"], [3349, 8021, 8022]),
    "ranger": ("Ranger hood and cloak", ["ranger's hood", "ranger's cloak"], [3376, 3367, 3377, 3399, 3565, 8042]),
    "mage": ("Mage hat and skirt", ["starweave hat", "silkweave skirt"], [3573, 3574, 3210, 3559, 3362, 3401, 645]),
    "grimoire": ("Grimoire", ["ember-bound grimoire"], [3059, 8072, 8073]),
}
INFO = {
    "ashwood longbow": "Ranger bow, level 20, uncommon (hunting grounds)",
    "hawkline recurve": "Ranger bow, level 28, rare (elites)",
    "ironbrace crossbow": "Ranger crossbow, level 20, uncommon (hunting grounds)",
    "galewind arbalest": "Ranger crossbow, level 28, rare (elites)",
    "ranger's hood": "Ranger helmet, level 26, rare (elites)",
    "ranger's cloak": "Ranger body armour, level 26, rare (elites)",
    "starweave hat": "Arcanist and Mystic hat, level 26, rare (elites)",
    "silkweave skirt": "Arcanist and Mystic legs, level 18, uncommon (hunting grounds)",
    "ember-bound grimoire": "Arcanist and Mystic spellbook, level 26, rare (elites)",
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
        return [(items[i]["name"], spr.get(items[i]["sprites"][0]).convert("RGBA")) for i in ids if items.get(i)]
    except Exception as e:                                        # no client files: sheet without them
        print(f"  (no Tibia reference items: {e})")
        return []


def wrap(d, xy, text, width, fill):
    words, line, y = text.split(), "", xy[1]
    for w in words:
        if d.textlength(line + " " + w) > width and line:
            d.text((xy[0], y), line, fill=fill)
            line, y = w, y + 12
        else:
            line = (line + " " + w).strip()
    d.text((xy[0], y), line, fill=fill)


def sheet(group, lead):
    title, names, tib_ids = GROUPS[group]
    names = [n for n in names if n in PIECES]
    Z = 6
    cw, rh = 32 * Z + 28, 32 * Z + 32 + 78
    refs = tibia(tib_ids) if lead else []
    W = 20 + 3 * cw + (len(refs) * (32 * 4 + 12) + 30 if refs else 0)
    img = Image.new("RGB", (max(W, 700), 34 + len(names) * rh), BG)
    d = ImageDraw.Draw(img)
    d.text((10, 8), f"AR5 sketches: {title}. Rough directions A / B / C at 6x, real size underneath."
           + ("  LEAD ONLY: Tibia's neighbours at the right, for comparison." if lead else ""), fill=(20, 20, 20))
    for r, name in enumerate(names):
        y = 30 + r * rh
        d.text((10, y), f"{name}  ({INFO[name]})", fill=(10, 10, 60))
        for c, letter in enumerate("ABC"):
            if letter not in PIECES[name]:
                continue
            im = draw(name, letter)
            x = 10 + c * cw
            img.paste(big(im, Z), (x, y + 16), big(im, Z))
            img.paste(im, (x + 2, y + 20 + 32 * Z), im)
            d.text((x + 40, y + 18 + 32 * Z), letter, fill=(0, 0, 0))
            wrap(d, (x + 52, y + 18 + 32 * Z), PIECES[name][letter][1], cw - 58, (30, 30, 30))
        if refs:
            x0 = 20 + 3 * cw + 20
            for k, (nm, sp) in enumerate(refs):
                x = x0 + k * (32 * 4 + 12)
                img.paste(big(sp, 4), (x, y + 16), big(sp, 4))
                img.paste(sp, (x, y + 20 + 32 * 4), sp)
                wrap(d, (x + 36, y + 20 + 32 * 4), nm, 32 * 4 - 30, (90, 30, 20))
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
