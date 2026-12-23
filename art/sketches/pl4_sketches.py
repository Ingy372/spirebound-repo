#!/usr/bin/env python3
"""PL4 (Floor 1's creatures in their own looks), first step: three rough sketch directions for each of the eight
Floor 1 monsters still wearing a Tibia look. Sketch stage only (CLAUDE.md "Sketch first"): south and east at 3x and at
game size, on plain grey, three ideas that differ in shape and not in colour. Jay picks through the lead; only his pick
is finished.

  python art/sketches/pl4_sketches.py [name ...]      # sheets -> .local/review/pl4/<name>.png (local only)

All eight walk on two legs or float, so none needs the four-legged camera underlay; each is sketched on one of our
own approved figures as the mannequin (art/sketches/figkit.py). The sheets show the Tibia look each wears today and
its closest Tibia look-alikes for comparison, so they stay under .local/.
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import figkit as F  # noqa: E402
from figkit import R, Fig, anything, grey, hue  # noqa: E402

OUT = F.ROOT / ".local" / "review" / "pl4"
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
WATCH = R((40, 6, 8), (236, 96, 80), (150, 26, 26))            # the watch's red
MUD = R((26, 20, 14), (150, 126, 96), (84, 66, 48))
TEAL = R((4, 34, 40), (170, 250, 236), (36, 150, 150))
WEED = R((8, 36, 14), (150, 214, 110), (44, 116, 50))
DROWN = R((14, 30, 40), (170, 206, 214), (70, 110, 126))        # waterlogged steel
VIOLET = R((20, 6, 40), (220, 170, 255), (104, 50, 170))
SHADE = R((6, 4, 12), (90, 80, 120), (30, 24, 48))
SPARK = R((90, 60, 200), (255, 255, 255), (200, 190, 255))
COAL = R((10, 8, 8), (110, 96, 92), (44, 38, 38))
EMBER = R((110, 14, 0), (255, 246, 190), (255, 130, 24))
ASH = R((50, 46, 46), (236, 230, 222), (150, 142, 136))
STONE = R((30, 32, 34), (214, 216, 206), (120, 124, 120))
CRYSTAL = R((20, 50, 90), (236, 252, 255), (110, 200, 240))
COIN = R((90, 56, 6), (255, 250, 196), (240, 190, 60))
GREENCOAT = R((8, 30, 18), (130, 200, 140), (36, 100, 60))
BLACKCOAT = R((8, 8, 12), (110, 110, 130), (36, 36, 48))
ROYAL = R((10, 14, 50), (150, 170, 255), (40, 56, 150))
MOLTEN = R((120, 40, 0), (255, 255, 200), (255, 190, 40))

MONSTERS = {}      # name -> dict(title, where, now, alikes, ideas={letter: (fn, text)}, pick)


def monster(key, **k):
    MONSTERS[key] = dict(k, ideas={})


def idea(key, letter, text):
    def deco(fn):
        MONSTERS[key]["ideas"][letter] = (fn, text)
        return fn
    return deco


def no_mace(f):
    """The watchguard without his mace (south view; it does not show facing east)."""
    return f.cut("S", [(12, 34), (22, 34), (36, 52), (36, 58), (30, 56), (12, 40)])


# =====================================================================================================================
# 1. Patrolman Teodric: the Lost Patrol's survivor, walked home by the player (the first of the eight a new player meets)
monster("teodric", title="Patrolman Teodric", where="the Lost Patrol's survivor; you walk him home (an early quest)",
        now=134, alikes=[(134, "Warrior outfit"), (131, "Knight outfit")], ours="watchguard",
        pick="A: he reads as a survivor at a glance (bare bandaged head, crutch), and nobody else in the game limps home.")


@idea("teodric", "A", "The survivor: helmet lost, head bandaged, arm in a sling, a broken halberd for a crutch")
def _(f=None):
    f = no_mace(Fig("watchguard"))
    f.tint(hue(340, 20), R((30, 8, 8), (190, 90, 70), (110, 34, 28)))        # the watch's red, faded and muddy
    f.plate([(-11, -4, 27), (11, -4, 27), (13, -12, 9), (7, -10, 4), (2, -12, 10), (-5, -10, 3), (-13, -12, 8)], MUD,
            front=False, lo=1, hi=4)                                          # a torn patrol cloak
    f.rod((0, -5, 26), (0, -11, 6), 3.0, MUD, front=False, lo=1, hi=4)
    f.ball((0, 0, 32.5), 5.6, LEATHER, front=True, lo=1, hi=4)                # bare head: dark hair
    f.ball((0.5, 6, 30.5), 3.4, SKIN, front=True, lo=3, hi=6)                 # the face under it
    f.curve([(-5, 4, 33.5), (0, 7, 34.5), (5, 4, 33.5)], 2.2, LINEN, front=True, lo=5, hi=7)  # bandage round the brow
    f.plate([(-6, 5, 25), (-1, 6, 25), (6, 6, 16), (1, 6, 13)], LINEN, front=True, lo=4, hi=7)   # sling
    f.rod((12, 10, 0), (8, 2, 25), 1.7, WOOD, front=True)                     # the crutch: a halberd shaft
    f.rod((6, -3, 25), (10, 7, 25), 2.0, WOOD, front=True)                    # its padded crossbar
    f.plate([(12, 10, 0), (16, 14, 2), (14, 13, 7), (11, 9, 5)], STEEL, front=True)   # the axe head, down in the mud
    return f


@idea("teodric", "B", "The lamplighter: the patrol's storm lantern held out on a pole, a signal horn, helmet on")
def _(f=None):
    f = no_mace(Fig("watchguard"))
    f.tint(hue(340, 20), WATCH)
    f.plate([(-10, -4, 27), (10, -4, 27), (11, -9, 12), (-11, -9, 12)], BLACKCOAT, front=False, lo=1, hi=4)
    f.rod((0, -5, 26), (0, -9, 12), 3.0, BLACKCOAT, front=False, lo=1, hi=4)
    f.rod((9, 4, 2), (12, 18, 36), 1.5, WOOD, front=True)                     # the pole, leaning out ahead of him
    f.rod((12, 18, 36), (12, 22, 33), 1.2, IRON, front=True)
    f.ball((12, 22, 29), 3.6, IRON, front=True)                               # the lantern
    f.ball((12, 22, 29), 2.2, GOLD, front=True, lo=5, hi=7)
    f.curve([(-4, -4, 19), (-7, -9, 16), (-7, -11, 11)], (3.0, 1.2), GOLD, front=False)   # horn slung behind the hip
    return f


@idea("teodric", "C", "The shield-bearer: the patrol's tower shield on his back, spear in hand, helmet on")
def _(f=None):
    f = no_mace(Fig("watchguard"))
    f.tint(hue(340, 20), WATCH)
    f.plate([(-11, -5, 37), (11, -5, 37), (12, -5, 14), (0, -5, 6), (-12, -5, 14)], STEEL, front=False)
    f.plate([(-8.5, -4.9, 34), (8.5, -4.9, 34), (9, -4.9, 15), (0, -4.9, 10), (-9, -4.9, 15)], WATCH, front=False)
    f.rod((0, -6, 36), (0, -6, 8), 3.4, STEEL, front=False)                   # its thickness, seen from the side
    f.rod((0, -8, 33), (0, -8, 12), 1.4, WATCH, front=False)
    f.rod((10, 6, 0), (11, 14, 40), 1.5, WOOD, front=True)                    # spear, leaning ahead
    f.plate([(11, 14, 40), (13, 16, 45), (9.5, 15, 46), (9, 13, 41)], STEEL, front=True)
    return f


# =====================================================================================================================
# 2. Ironpurse: a hidden beast of the Bandit Road (AD5), a named bandit with a trophy
monster("ironpurse", title="Ironpurse", where="a hidden named bandit on the Bandit Road (levels 20 to 30); drops a trophy",
        now=129, alikes=[(129, "Hunter outfit"), (134, "Warrior outfit")], ours="paymaster",
        pick="A: the name drawn literally. The chained strongbox on his back and the coin-sack flail are his shape "
             "from any side, and no Tibia bandit carries either.")


@idea("ironpurse", "A", "The strongbox: an iron-banded chest chained high on his back, a coin sack on a chain for a flail")
def _(f=None):
    f = Fig("bandit_lieutenant")
    f.plate([(-10, -5, 42), (10, -5, 42), (10, -5, 22), (-10, -5, 22)], WOOD, front=False)       # the chest, from the front
    f.plate([(-10, -5, 34), (10, -5, 34), (10, -5, 31), (-10, -5, 31)], IRON, front=False)
    f.plate([(-1.5, -5, 42), (1.5, -5, 42), (1.5, -5, 22), (-1.5, -5, 22)], IRON, front=False)
    f.rod((0, -9, 39), (0, -9, 24), 8.0, WOOD, front=False)                                      # and from the side
    f.rod((0, -9, 41), (0, -9, 22), 1.8, IRON, front=False)
    f.curve([(-6, 3, 26), (0, 5, 22), (6, 3, 18)], 1.3, IRON, front=True, lo=4, hi=7)            # the chain across his chest
    f.curve([(8, 5, 15), (13, 9, 24), (17, 12, 22)], 1.2, IRON, front=True, lo=4, hi=7)          # the flail's chain
    f.ball((18, 13, 17), 5.0, LINEN, front=True, lo=2, hi=7)                                     # the coin sack
    f.dots([(18, 13, 22), (17, 14, 21), (20, 14, 21)], COIN, tone=7)
    return f


@idea("ironpurse", "B", "The coin coat: a fat fence in a long coat sewn with coins, wide hat, one great iron fist")
def _(f=None):
    f = Fig("paymaster")
    f.tint(hue(60, 180), COIN, lo=1, hi=5)
    f.plate([(-10, -3, 26), (10, -3, 26), (13, -8, 4), (-13, -8, 4)], COIN, front=False, lo=1, hi=4)   # the coat's skirts
    f.rod((0, -4, 26), (0, -10, 4), 4.0, COIN, front=False, lo=1, hi=4)
    f.ball((0, 1, 36), 9.5, BLACKCOAT, front=True, ry=3.2)                                       # the hat's brim
    f.ball((0, 0, 38.5), 4.2, BLACKCOAT, front=True)
    f.ball((10, 8, 14), 4.4, IRON, front=True)                                                   # the iron fist
    f.dots([(9, 9, 16), (11, 9, 15)], STEEL, tone=7)
    f.dots([(-4, 4, 22), (2, 4, 19), (-2, 4, 14), (4, 4, 23), (-6, -6, 10), (5, -6, 8)], COIN, tone=7)
    return f


@idea("ironpurse", "C", "The scale-master: a merchant's great balance across his shoulders, pans loaded, face masked")
def _(f=None):
    f = Fig("bandit_lieutenant")
    f.tint(hue(60, 180), GREENCOAT)
    f.rod((-15, -9, 29), (15, 9, 29), 1.6, IRON, front=True)                                     # the beam
    for sgn in (-1, 1):
        f.rod((15 * sgn, 9 * sgn, 29), (15 * sgn, 9 * sgn, 17), 1.0, IRON, front=sgn > 0)        # chains
        f.ball((15 * sgn, 9 * sgn, 15), 5.0, GOLD, front=sgn > 0, ry=2.4)                        # pans
        f.dots([(15 * sgn, 9 * sgn, 17.5), (14 * sgn, 9 * sgn, 17)], COIN, tone=7, front=sgn > 0)
    f.ball((0.5, 6, 29.5), 3.2, IRON, front=True, lo=1, hi=4)                                    # an iron half mask
    return f


# =====================================================================================================================
# 3. The Drowned Warden: a hidden mini-boss, undead and slow, woken by the player
monster("drowned_warden", title="The Drowned Warden", where="a hidden mini-boss woken by the player; undead, slow, hits hard",
        now=131, alikes=[(131, "Knight outfit"), (298, "Skeleton Warrior"), (48, "Ghost")], ours="stairwarden",
        pick="A: weed, barnacle-green plate and a dragged anchor say drowned from any side, and the anchor gives the "
             "slow, heavy swing his numbers already have.")


def drowned(body="stairwarden"):
    f = Fig(body)
    f.cut("S", [(12, 27), (27, 27), (27, 46), (12, 46)])                    # without the Stairwarden's claw
    f.tint(anything, DROWN)
    return f


@idea("drowned_warden", "A", "Weed and anchor: green waterlogged plate hung with weed, a ship's anchor carried over the shoulder")
def _(f=None):
    f = drowned()
    f.rod((9, 5, 14), (5, -8, 42), 2.2, RUST, front=True)                                        # the anchor's shank
    f.curve([(-7, -9, 37), (-3, -10, 45), (5, -10, 47), (13, -10, 45), (17, -9, 37)], 2.4, RUST, front=False)   # its arms
    f.plate([(-9, -9, 39), (-5, -9, 36), (-7, -9, 33)], RUST, front=False)
    f.plate([(19, -9, 39), (15, -9, 36), (17, -9, 33)], RUST, front=False)
    f.ball((9, 5, 13), 2.4, IRON, front=True)                                                    # ring and a length of chain
    f.curve([(9, 5, 12), (12, 6, 7), (10, 6, 3)], 1.2, IRON, front=True, lo=4, hi=7)
    for x, z, h0, h1 in ((-6, 5, 27, 13), (3, 6, 26, 10), (-1, -6, 37, 27)):
        f.curve([(x, z, h0), (x + 1.5, z, (h0 + h1) / 2), (x - 1, z, h1)], (2.2, 1.0), WEED, front=z > 0, lo=4, hi=7)
    f.dots([(-1.5, 6, 31), (1.5, 6, 31)], TEAL, tone=7)                                          # eyes in the visor
    return f


@idea("drowned_warden", "B", "The sluice keeper: a drowned jailer holding up a cold blue lamp, a great ring of keys, a weed cloak")
def _(f=None):
    f = drowned()
    f.plate([(-11, -4, 28), (11, -4, 28), (13, -10, 3), (5, -9, 6), (-3, -10, 2), (-13, -10, 5)], WEED, front=False, lo=1, hi=4)
    f.rod((0, -5, 27), (0, -11, 3), 3.4, WEED, front=False, lo=1, hi=4)
    f.rod((8, 6, 16), (9, 12, 33), 1.5, RUST, front=True)                                       # the arm's pole
    f.ball((9, 13, 36), 3.4, IRON, front=True)                                                  # lamp cage
    f.flame((9, 13, 35), 0.8, front=True, cold=True)
    f.ball((-7, 5, 13), 3.6, RUST, front=True)                                                  # key ring
    f.ball((-7, 5, 13), 2.0, DROWN, front=True, lo=1, hi=2)
    f.rod((-7, 5, 10), (-8, 6, 4), 1.2, GOLD, front=True)
    f.rod((-6, 5, 10), (-4, 6, 5), 1.2, GOLD, front=True)
    f.dots([(-1.5, 6, 31), (1.5, 6, 31)], TEAL, tone=7)
    return f


@idea("drowned_warden", "C", "Risen from the pool: no legs, he stands out of a spreading pool; coral crown, a sluice fork")
def _(f=None):
    f = drowned()
    f.cut("S", [(38, 50), (64, 40), (64, 64), (40, 64)])
    f.cut("E", [(38, 52), (64, 40), (64, 64), (42, 64)])
    f.ball((2, 0, 9), 12, DROWN, front=False, ry=5, lo=1, hi=4)                                  # the pool
    f.ball((2, 1, 10), 8, TEAL, front=True, ry=3, lo=3, hi=7)                                    # water climbing his legs
    f.dots([(-8, 2, 10), (11, -1, 9), (6, 3, 7)], TEAL, tone=7)
    for a in (-4, -1.5, 1.5, 4):                                                                 # coral crown
        f.rod((a, 0, 36), (a * 1.6, 0, 42), 1.5, R((90, 20, 30), (255, 190, 170), (230, 90, 90)), front=True)
    f.rod((10, 5, 10), (12, 9, 40), 1.6, RUST, front=True)                                       # the fork
    for a in (-3.5, 0, 3.5):
        f.rod((12 + a, 9, 40), (12 + a * 1.2, 10, 47), 1.3, RUST, front=True)
    f.dots([(-1.5, 6, 31), (1.5, 6, 31)], TEAL, tone=7)
    return f


# =====================================================================================================================
# 4. The Ember Sprite: the Arcanist's summoned helper (DESIGN.md 5.3b)
monster("ember_sprite", title="Ember Sprite", where="the Arcanist's summoned helper: small, quick, throws fire",
        now=49, alikes=[(49, "Fire Elemental"), (294, "Wisp"), (40, "Fire Devil")], ours=None,
        pick="A: fire bound in steel is the Arcanist's own idea (the Ember Gauntlets), so the caged flame belongs to "
             "the class, and a little iron cage is nothing like Tibia's fire elemental.")


def sprite():
    f = Fig(None, scale=1.5)
    f.b = dict(G=(44, 56), hx=0.3, hy=0.9)                                   # a small floating thing, nearly upright
    return f


@idea("ember_sprite", "A", "The caged flame: a little iron lantern cage that floats, the fire too big for it, two ember hands")
def _(f=None):
    f = sprite()
    f.round = True
    f.ball((0, 0, 0.5), 5, COAL, front=False, ry=1.6, tone=1)                                   # its shadow on the ground
    f.ball((0, 0, 9), 5.4, IRON, front=False, ry=1.8)                                           # the cage's foot
    f.rod((0, -1, 9), (0, -1, 20), 1.0, IRON, front=False)
    f.flame((0, 0, 10.5), 1.7, front=True)
    for a in (-4.8, 4.8):                                                                       # bars over the fire
        f.rod((a, 1, 9), (a * 0.85, 1, 20), 1.0, IRON, front=2)
    f.curve([(-4.2, 1, 20), (0, 1, 22.5), (4.2, 1, 20)], 1.3, IRON, front=2)                    # the cage's crown
    f.curve([(-5.2, 1, 9.5), (0, 1, 8), (5.2, 1, 9.5)], 1.3, IRON, front=2)
    f.ball((-9, 3, 11), 1.6, EMBER, front=2, lo=5, hi=7)                                        # hands
    f.ball((9, 3, 13), 1.6, EMBER, front=2, lo=5, hi=7)
    f.dots([(-2, 0, 6), (1.5, 0, 4.5), (0, 0, 3)], EMBER, tone=6)
    return f


@idea("ember_sprite", "B", "The cinder moth: a coal body on two ash-grey wings veined with fire, a flame for a tail")
def _(f=None):
    f = sprite()
    f.ball((0, 0, 0.5), 6, COAL, front=False, ry=1.6, tone=1)
    for sgn in (-1, 1):
        f.plate([(1 * sgn, -2, 15), (10 * sgn, -8, 22), (12 * sgn, -8, 14), (7 * sgn, -5, 7), (1 * sgn, -2, 10)], ASH, front=False)
        f.curve([(2 * sgn, -2, 13), (6 * sgn, -5, 16), (10 * sgn, -8, 19)], 0.8, EMBER, front=False, lo=5, hi=7)
        f.curve([(2 * sgn, -2, 12), (7 * sgn, -5, 11)], 0.8, EMBER, front=False, lo=5, hi=7)
    f.flame((0, -4, 7.5), 0.9, front=False)
    f.ball((0, 0, 12.5), 2.6, COAL, front=True, ry=3.6)
    f.dots([(-1.4, 3, 14.5), (1.4, 3, 14.5)], EMBER, tone=7)
    f.curve([(-1, 2, 16), (-3.5, 4, 20)], 0.6, COAL, front=True)
    f.curve([(1, 2, 16), (3.5, 4, 20)], 0.6, COAL, front=True)
    return f


@idea("ember_sprite", "C", "The kindling imp: a little walking lump of charcoal with cracks of fire, bright eyes, flame for hair")
def _(f=None):
    f = sprite()
    f.ball((0, 0, 6), 4.2, COAL, front=True, ry=4.6)                                            # body
    f.ball((0, 1, 12.5), 3.6, COAL, front=True)                                                 # head
    f.rod((-4, 1, 8), (-7.5, 4, 5.5), 1.6, COAL, front=True)                                    # arms
    f.rod((4, 1, 8), (7.5, 4, 10), 1.6, COAL, front=True)
    f.rod((-2.4, 1, 1.5), (-3, 3, 0), 2.0, COAL, front=True)                                    # feet
    f.rod((2.4, 1, 1.5), (3, 3, 0), 2.0, COAL, front=True)
    f.flame((0, 0, 15), 1.5, front=True)
    f.dots([(-1.6, 4, 13), (1.6, 4, 13), (-7.5, 4, 5.5), (7.5, 4, 10)], EMBER, tone=7, front=2)
    f.curve([(-1.6, 4, 9), (0, 4, 6.5), (1.6, 4, 3.5)], 0.6, EMBER, front=2, lo=5, hi=7)
    return f


# =====================================================================================================================
# 5. The Iron Shade: the Underkeep's deeper wing; undead, quick, throws lightning from a distance
monster("iron_shade", title="Iron Shade", where="the Underkeep, deeper wing: undead, quick, strikes with lightning from range",
        now=129, alikes=[(48, "Ghost"), (300, "Grim Reaper"), (129, "Hunter outfit")], ours="vault_wraith",
        pick="B: a man's shadow with nothing casting it, wearing only an iron mask and broken manacles. It is the name "
             "drawn exactly, it is black on a dark floor with two bright things to aim at, and Tibia has no flat shadow.")


@idea("iron_shade", "A", "The empty armour: black plate with nobody inside; the helm floats a hand above the collar on violet fire, lightning between the gauntlets")
def _(f=None):
    f = Fig("stairwarden")
    f.cut("S", [(12, 27), (27, 27), (27, 46), (12, 46)])
    f.cut("S", [(24, 24), (36, 24), (41, 34), (33, 43), (24, 40)])                               # the head comes off
    f.cut("E", [(24, 22), (40, 22), (42, 36), (34, 42), (24, 38)])
    f.tint(anything, IRON)
    f.flame((0, 1, 27), 0.9, front=True, cold=VIOLET)                                            # fire in the empty collar
    f.ball((0, 0, 38), 5.6, IRON, front=2, lo=2, hi=6)                                           # the helm, floating
    f.plate([(-4, 4, 38.5), (4, 4, 38.5), (4, 4, 36.5), (-4, 4, 36.5)], SHADE, front=2, tone=0)
    f.plate([(1, 7, 38.5), (4, 2, 38.5), (4, 2, 36.5), (1, 7, 36.5)], SHADE, front=2, tone=0)
    f.dots([(-1.6, 5, 37.5), (1.6, 5, 37.5), (3, 6, 37.5)], VIOLET, tone=7, front=2)
    f.plate([(-3, -1, 43), (3, -1, 43), (0, -4, 49)], IRON, front=2, lo=2, hi=6)                 # its crest
    f.ball((-13, 6, 20), 2.8, IRON, front=True)                                                  # gauntlets held apart
    f.ball((13, 6, 20), 2.8, IRON, front=True)
    f.ball((2, 16, 22), 2.8, IRON, front=True)
    f.curve([(-12, 6, 20), (-6, 8, 24), (-1, 9, 18), (5, 9, 23), (12, 6, 20)], 1.0, SPARK, front=2, lo=5, hi=7)
    f.curve([(2, 16, 22), (3, 20, 27), (1, 22, 25), (2, 25, 30)], 1.0, SPARK, front=2, lo=5, hi=7)
    return f


@idea("iron_shade", "B", "The cast shadow: a flat black shadow of a man standing up by itself, in an iron mask and broken manacles")
def _(f=None):
    f = Fig(None)
    f.ball((0, 0, 0.5), 9, SHADE, front=False, ry=2.4, tone=0)
    f.plate([(-7, 0, 26), (7, 0, 26), (5, 0, 14), (8, 0, 0), (3, 0, 0), (0, 0, 10), (-3, 0, 0), (-8, 0, 0), (-5, 0, 14)], SHADE, tone=1)
    f.plate([(0, -4, 26), (0, 4, 26), (0, 3, 14), (0, 6, 0), (0, 1, 0), (0, 0, 9), (0, -2, 0), (0, -6, 0), (0, -3, 14)], SHADE, tone=1)
    f.curve([(-7, 0, 25), (-12, 3, 16), (-13, 6, 6)], (3.0, 1.6), SHADE, tone=1)                 # long arms
    f.curve([(7, 0, 25), (13, 8, 24), (15, 14, 32)], (3.0, 1.6), SHADE, tone=1)
    f.ball((0, 0, 31), 5.0, SHADE, tone=1)                                                       # head
    f.ball((0, 4.5, 31), 3.7, STEEL, front=True, lo=3, hi=7, ry=4.3)                             # the iron mask
    f.plate([(-2.8, 5, 32.4), (2.8, 5, 32.4), (2.8, 5, 31), (-2.8, 5, 31)], SHADE, front=2, tone=0)
    f.plate([(0, 7.5, 32.4), (3, 4, 32.4), (3, 4, 31), (0, 7.5, 31)], SHADE, front=2, tone=0)
    f.dots([(-1.6, 5, 31.7), (1.6, 5, 31.7), (2, 7, 31.7)], VIOLET, tone=7, front=2)
    f.ball((-13, 6, 8), 2.6, STEEL, front=True)                                                  # manacles
    f.ball((15, 14, 30), 2.6, STEEL, front=True)
    f.curve([(-13, 6, 6), (-15, 7, 2), (-12, 8, 0)], 1.1, STEEL, front=True, lo=4, hi=7)         # broken chain
    f.curve([(15, 14, 33), (13, 16, 39), (17, 18, 41), (15, 19, 46)], 1.0, SPARK, front=2, lo=5, hi=7)   # lightning in the raised hand
    return f


@idea("iron_shade", "C", "The nailed wraith: a big hooded shade pinned through with three iron spikes, calling lightning down a rod")
def _(f=None):
    f = Fig("vault_wraith", body="big")
    f.tint(anything, SHADE, lo=1, hi=5)
    for x, z, h, dx, dz in ((-7, -3, 34, -11, -8), (7, -3, 36, 11, -8), (0, -5, 40, 0, -13)):
        f.rod((x, z, h), (x + dx, z + dz, h + 9), 2.2, STEEL, front=False, lo=4, hi=7)           # the spikes
        f.ball((x + dx, z + dz, h + 9), 2.0, STEEL, front=False, lo=4, hi=7)
    f.rod((13, 8, 4), (14, 12, 46), 1.6, STEEL, front=True, lo=3, hi=7)                          # the rod
    f.curve([(14, 12, 46), (12, 14, 51), (16, 15, 53), (14, 16, 58)], 1.0, SPARK, front=2, lo=5, hi=7)
    f.dots([(-2, 6, 40), (2, 6, 40)], VIOLET, tone=7, front=2)
    return f


# =====================================================================================================================
# 6. The Keep Warden: the Underkeep's deeper wing; a living guard in heavy plate who also strikes at four squares
KEEP = R((34, 12, 4), (250, 170, 90), (176, 84, 30))            # the keep's dull orange


def keep(shield=False):
    f = Fig("oathkeeper", body="big")
    f.tint(hue(200, 260), KEEP)
    f.tint(grey(0.2, 0.3), IRON, lo=2, hi=7)
    if not shield:
        f.cut("S", [(46, 28), (64, 28), (64, 50), (52, 50), (46, 44)])
        f.cut("E", [(46, 4), (64, 4), (64, 32), (56, 32), (46, 12)])
    return f


monster("keep_warden", title="Keep Warden", where="the Underkeep, deeper wing: a living guard in heavy plate; hits hard, reaches four squares",
        now=131, alikes=[(131, "Knight outfit"), (73, "Hero"), (306, "Undead Gladiator")], ours="oathkeeper",
        pick="A: a guard who carries the gate. The portcullis shield and the great key are a shape nobody mistakes, "
             "and they say what he is for.")


@idea("keep_warden", "A", "The gate: a shield made from a length of portcullis, a great key for a mace")
def _(f=None):
    f = keep()
    f.plate([(-18, 6, 34), (-6, 6, 34), (-6, 6, 4), (-9, 6, 0), (-12, 6, 4), (-15, 6, 0), (-18, 6, 4)], IRON, front=True, lo=1, hi=3)
    for x in (-18, -14, -10, -6):
        f.rod((x, 6.2, 34), (x, 6.2, 2), 1.3, STEEL, front=True, lo=3, hi=7)
    for h in (30, 20, 10):
        f.rod((-18, 6.2, h), (-6, 6.2, h), 1.3, STEEL, front=True, lo=3, hi=7)
    f.rod((0, 9, 33), (0, 9, 3), 4.0, IRON, front=True, lo=2, hi=6)                              # the same shield, edge on
    f.rod((12, 6, 12), (16, 10, 50), 2.0, GOLD, front=True)                                      # the key
    f.ball((16, 10, 53), 3.6, GOLD, front=True)
    f.ball((16, 10, 53), 1.6, IRON, front=True, tone=1)
    f.plate([(13, 7, 20), (19, 7, 20), (19, 7, 13), (16.5, 7, 13), (16.5, 7, 16), (13, 7, 16)], GOLD, front=True)
    return f


@idea("keep_warden", "B", "The halberdier: a tall crested helm, a long tabard, a hooked halberd he fights with at reach")
def _(f=None):
    f = keep()
    f.plate([(-1.5, -6, 52), (1.5, -6, 52), (1.5, 6, 60), (-1.5, 6, 60)], KEEP, front=True, lo=3, hi=7)    # the crest, side on
    f.plate([(-7, 0, 53), (0, 1, 61), (7, 0, 53)], KEEP, front=True, lo=3, hi=7)                            # and from the front
    f.plate([(-7, 5, 30), (7, 5, 30), (8, 6, 6), (0, 6, 2), (-8, 6, 6)], KEEP, front=True, lo=2, hi=6)       # the tabard
    f.rod((14, 4, 0), (17, 14, 58), 1.8, WOOD, front=True)
    f.plate([(17, 14, 58), (23, 14, 55), (25, 14, 46), (19, 14, 49), (17, 14, 46)], STEEL, front=True)       # the blade
    f.plate([(17, 13, 58), (16, 22, 55), (15, 24, 47), (16, 17, 50)], STEEL, front=True)
    f.curve([(16, 14, 50), (11, 14, 49), (11, 14, 44)], 1.6, STEEL, front=True)                             # the hook
    f.plate([(16, 13, 58), (18.5, 15, 64), (19, 15, 58)], STEEL, front=True)
    return f


@idea("keep_warden", "C", "The chain warden: plate wrapped in chain, a hook swung on a long chain, keys at the belt")
def _(f=None):
    f = keep()
    for h0, h1 in ((34, 26), (27, 19), (20, 12)):
        f.curve([(-8, 5, h0), (0, 7, (h0 + h1) / 2), (8, 5, h1)], 1.5, STEEL, front=True, lo=3, hi=7)
        f.curve([(0, -7, h0), (0, 0, (h0 + h1) / 2), (0, 8, h1)], 1.5, STEEL, front=True, lo=3, hi=7)
    f.curve([(13, 6, 20), (18, 8, 36), (14, 12, 52), (2, 14, 60), (-10, 12, 58)], 1.2, STEEL, front=True, lo=4, hi=7)
    f.curve([(-10, 12, 58), (-15, 12, 55), (-15, 12, 49), (-11, 12, 48)], 2.0, IRON, front=True, lo=3, hi=7)   # the hook
    f.ball((-8, 7, 14), 3.0, GOLD, front=True)
    f.ball((-8, 7, 14), 1.4, IRON, front=True, tone=1)
    f.rod((-8, 7, 11), (-9, 8, 5), 1.2, GOLD, front=True)
    return f


# =====================================================================================================================
# 7. The Deep Sentinel: the Underkeep's deepest wings; undead, the strongest thing there below the boss
def deep():
    f = Fig("oathkeeper", body="big")
    f.tint(anything, STONE)
    f.cut("S", [(46, 28), (64, 28), (64, 50), (52, 50), (46, 44)])
    f.cut("E", [(46, 4), (64, 4), (64, 32), (56, 32), (46, 12)])
    return f


monster("deep_sentinel", title="Deep Sentinel", where="the Underkeep, deepest wings: undead, the strongest guard below the boss",
        now=131, alikes=[(67, "Stone Golem"), (131, "Knight outfit"), (298, "Skeleton Warrior")], ours="sentinel",
        pick="A: it is our Floor 1 stone sentinel grown old in the dark: bigger, crystals through the stone, one lamp "
             "eye. Players who met the small one will know what they are looking at, and fear it.")


@idea("deep_sentinel", "A", "Grown in the dark: a stone guard twice the size of ours, pale crystals through its shoulders, one lamp eye, a pillar for a club")
def _(f=None):
    f = deep()
    for x, z, h, dx, dz, dh, w in ((-9, -3, 44, -7, -4, 12, 4.0), (-5, -4, 48, -2, -5, 13, 3.0), (8, -3, 44, 7, -5, 11, 4.0),
                                   (4, -5, 47, 3, -7, 10, 2.6), (-12, -2, 36, -6, -3, 6, 2.6)):
        f.plate([(x - w / 2, z, h), (x + w / 2, z, h), (x + dx, z + dz, h + dh)], CRYSTAL, front=False, lo=3, hi=7)
        f.rod((x, z, h), (x + dx, z + dz, h + dh), w * 0.5, CRYSTAL, front=False, lo=3, hi=7)
    f.ball((0, 6, 45), 2.6, CRYSTAL, front=2, lo=6, hi=7)                                        # the one lamp eye
    f.rod((13, 6, 22), (18, 16, 2), 5.5, STONE, front=True, lo=2, hi=6)                          # the pillar
    f.rod((13, 6, 22), (12, 4, 30), 4.0, STONE, front=True, lo=2, hi=6)
    f.dots([(17, 15, 6), (16, 12, 12), (15, 9, 17)], CRYSTAL, tone=7, front=2)
    return f


@idea("deep_sentinel", "B", "The lamp head: no head at all, an iron cage with a cold blue fire where it should be, a long glaive")
def _(f=None):
    f = deep()
    f.cut("S", [(26, 4), (42, 4), (42, 20), (26, 20)])
    f.cut("E", [(28, 4), (42, 4), (42, 22), (28, 22)])
    f.ball((0, 0, 39), 5.6, IRON, front=True, ry=2.0)
    f.flame((0, 0, 40), 1.7, front=True, cold=True)
    for a in (-5.5, 5.5):
        f.rod((a, 1, 39), (a * 0.85, 1, 53), 1.1, IRON, front=2)
        f.rod((1, a * 2, 39), (1, a * 1.7, 53), 1.1, IRON, front=2)
    f.curve([(-4.6, 1, 53), (0, 1, 56), (4.6, 1, 53)], 1.4, IRON, front=2)
    f.curve([(1, -9, 53), (1, 0, 56), (1, 9, 53)], 1.4, IRON, front=2)
    f.rod((13, 4, 0), (17, 12, 50), 1.8, IRON, front=True, lo=3, hi=6)
    f.plate([(17, 12, 50), (22, 13, 54), (21, 15, 66), (16, 13, 60)], STEEL, front=True)
    f.plate([(17, 11, 50), (17, 18, 53), (18, 20, 65), (17, 14, 60)], STEEL, front=True)
    return f


@idea("deep_sentinel", "C", "The two-faced: it watches both ways, a second face on the back of its head and four arms with two spears")
def _(f=None):
    f = deep()
    f.rod((-9, 0, 38), (-17, 4, 46), 4.0, STONE, front=True)                                     # the upper pair of arms
    f.rod((9, 0, 38), (17, 4, 46), 4.0, STONE, front=True)
    f.rod((0, -6, 38), (0, -15, 44), 4.0, STONE, front=False)                                    # the pair that guards its back
    f.rod((-17, 4, 30), (-17, 4, 64), 1.5, IRON, front=True, lo=3, hi=6)                         # spears
    f.plate([(-17, 4, 64), (-15, 4, 70), (-19, 4, 70)], STEEL, front=True)
    f.rod((17, 4, 30), (17, 4, 64), 1.5, IRON, front=True, lo=3, hi=6)
    f.plate([(17, 4, 64), (19, 4, 70), (15, 4, 70)], STEEL, front=True)
    f.rod((0, -15, 30), (0, -15, 62), 1.5, IRON, front=False, lo=3, hi=6)
    f.plate([(0, -17, 62), (0, -13, 62), (0, -15, 69)], STEEL, front=False)
    f.dots([(-2, 7, 45), (2, 7, 45), (-2, -7, 46), (2, -7, 46), (0, -8, 45), (0, -8, 47)], CRYSTAL, tone=7, front=2)
    return f


# =====================================================================================================================
# 8. The Vault Warden: the Underkeep's boss
monster("vault_warden", title="The Vault Warden", where="the Underkeep's boss: 60,000 life, a cleaving blow, the best loot on Floor 1",
        now=131, alikes=[(131, "Knight outfit"), (73, "Hero"), (35, "Demon")], ours="axe_lord",
        pick="B: the boss IS the vault: a walking strongroom with the round door in its chest. It fills the square, "
             "reads from across the room, and nothing in Tibia is built like it. (A is the safe choice.)")


@idea("vault_warden", "A", "The door bearer: a giant in black plate whose shield is the vault's round door, his sword its key")
def _(f=None):
    f = Fig("oathkeeper", body="big")
    f.tint(hue(200, 260), GOLD)
    f.tint(grey(0.2, 0.3), IRON, lo=2, hi=7)
    f.cut("S", [(46, 28), (64, 28), (64, 50), (52, 50), (46, 44)])
    f.cut("E", [(46, 4), (64, 4), (64, 32), (56, 32), (46, 12)])
    f.ball((-13, 6, 20), 11.5, IRON, front=True, lo=2, hi=6)                                     # the door
    f.ball((-13, 6.2, 20), 8.5, STEEL, front=True, lo=2, hi=5)
    for k in range(6):
        import math
        a = math.radians(k * 60)
        f.rod((-13, 6.4, 20), (-13 + 6.5 * math.cos(a), 6.4, 20 + 6.5 * math.sin(a)), 1.2, GOLD, front=True, lo=4, hi=7)
    f.ball((-13, 6.6, 20), 2.6, GOLD, front=True, lo=4, hi=7)
    f.rod((0, 10, 31), (0, 10, 9), 4.5, IRON, front=True, lo=2, hi=6)                            # the door, edge on
    f.rod((0, 13, 20), (0, 16, 20), 2.0, GOLD, front=True)
    f.rod((13, 6, 14), (17, 10, 58), 3.0, GOLD, front=True)                                      # the key sword
    f.plate([(15, 9, 52), (22, 9, 52), (22, 9, 46), (19, 9, 46), (19, 9, 42), (22, 9, 42), (22, 9, 36), (15, 9, 36)], GOLD, front=True)
    f.plate([(16, 9, 52), (16, 17, 52), (16, 17, 46), (16, 14, 46), (16, 14, 42), (16, 17, 42), (16, 17, 36), (16, 9, 36)], GOLD, front=True)
    return f


@idea("vault_warden", "B", "The living strongroom: the boss is the vault itself: an iron room on legs, the round door in its chest, gold light in the seams")
def _(f=None):
    f = Fig(None, body="big")
    f.rod((-8, 0, 12), (-9, 2, 0), 6.5, IRON, lo=1, hi=4)                                        # legs
    f.rod((8, 0, 12), (9, 2, 0), 6.5, IRON, lo=1, hi=4)
    f.plate([(-15, -6, 44), (15, -6, 44), (15, -6, 12), (-15, -6, 12)], IRON, front=False, lo=1, hi=4)      # the room, back wall
    f.plate([(-15, 6, 44), (15, 6, 44), (15, 6, 12), (-15, 6, 12)], IRON, front=True, lo=2, hi=6)           # front wall
    f.plate([(-15, -14, 44), (-15, 14, 44), (-15, 14, 12), (-15, -14, 12)], IRON, front=False, lo=1, hi=4)  # side walls
    f.plate([(15, -14, 44), (15, 14, 44), (15, 14, 12), (15, -14, 12)], IRON, front=True, lo=2, hi=6)
    for h in (44, 12):
        f.rod((-15, 6.2, h), (15, 6.2, h), 1.6, STEEL, front=True, lo=3, hi=7)
        f.rod((15.2, -14, h), (15.2, 14, h), 1.6, STEEL, front=True, lo=3, hi=7)
    f.ball((0, 6.4, 28), 10.5, GOLD, front=True, lo=5, hi=7)                                     # light round the door
    f.ball((0, 6.6, 28), 9.2, STEEL, front=True, lo=2, hi=6)                                     # the door
    f.ball((15.4, 0, 28), 9.2, STEEL, front=True, lo=2, hi=6, ry=9.2)
    import math
    for k in range(6):
        a = math.radians(k * 60)
        f.rod((0, 6.8, 28), (6 * math.cos(a), 6.8, 28 + 6 * math.sin(a)), 1.2, IRON, front=True, lo=2, hi=5)
    f.ball((0, 7, 28), 2.6, GOLD, front=True, lo=4, hi=7)
    f.rod((-17, 0, 40), (-23, 6, 22), 6.0, IRON, front=True, lo=2, hi=6)                         # arms
    f.rod((17, 0, 40), (23, 6, 22), 6.0, IRON, front=True, lo=2, hi=6)
    f.ball((-23, 6, 19), 4.6, STEEL, front=True)
    f.ball((23, 6, 19), 4.6, STEEL, front=True)
    f.ball((0, 0, 49), 4.6, STEEL, front=True)                                                   # a small helm on top
    f.dots([(-1.6, 4, 49), (1.6, 4, 49)], MOLTEN, tone=7, front=2)
    return f


@idea("vault_warden", "C", "The gilded: the guard the gold drowned: molten gold running down black plate, a crown fused to the helm, a great cleaver")
def _(f=None):
    f = Fig("axe_lord", body="big")
    f.tint(anything, IRON, lo=1, hi=6)
    f.plate([(-9, 4, 46), (9, 4, 46), (7, 5, 38), (2, 5, 40), (-3, 5, 34), (-8, 5, 39)], MOLTEN, front=True, lo=4, hi=7)   # gold over the shoulders
    for x, z, h0, h1 in ((-6, 5, 40, 24), (3, 6, 40, 18), (8, 4, 38, 28), (0, -6, 46, 28)):
        f.curve([(x, z, h0), (x + 1, z, (h0 + h1) / 2), (x, z, h1)], (3.0, 1.4), MOLTEN, front=True, lo=4, hi=7)
        f.ball((x, z, h1 - 1), 2.0, MOLTEN, front=True, lo=5, hi=7)
    for a in (-5, -2, 2, 5):                                                                     # the crown
        f.rod((a, 2, 51), (a * 1.3, 2, 58), 1.6, MOLTEN, front=True, lo=4, hi=7)
        f.rod((0, a * 1.4, 51), (0, a * 1.8, 58), 1.6, MOLTEN, front=True, lo=4, hi=7)
    f.ball((0, 0, 1), 13, MOLTEN, front=False, ry=3.5, lo=3, hi=6)                               # the pool he stands in
    return f


# =====================================================================================================================
SHEET_ORDER = ["teodric", "ironpurse", "drowned_warden", "ember_sprite", "iron_shade", "keep_warden", "deep_sentinel",
               "vault_warden"]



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


def references(m):
    """The Tibia look worn today and the closest look-alikes, and our own nearest approved figure (local pictures)."""
    out = []
    try:
        sys.path.insert(0, str(F.ROOT / "art" / "workbench"))
        import construct as C
        seen = []
        for lid, label in [(m["now"], "today")] + list(m["alikes"]):
            if lid in seen:
                continue
            seen.append(lid)
            lk = C.tibia_look(lid)
            out.append((f"Tibia {lid}: {label}" if label != "today" else f"today: Tibia look {lid}",
                        [Image.fromarray(lk.frames[v][0]) for v in "SE"]))
    except Exception as e:                                   # no Tibia files on this machine: ours only
        print(f"  (no Tibia reference: {e})")
    if m.get("ours"):
        fr = F.ROOT / "art" / "output" / m["ours"] / "frames"
        out.append((f"ours, approved: {m['ours']}", [Image.open(fr / f"{v}_0.png").convert("RGBA") for v in "SE"]))
    return out


def sheet(key):
    m = MONSTERS[key]
    Z, CW = 3, 2 * 64 * 3 + 40
    f_t, f_b, f_s = font(22), font(15), font(13)
    W, H = 3 * CW + 40, 660
    im = Image.new("RGBA", (W, H), BG + (255,))
    d = ImageDraw.Draw(im)
    d.text((20, 12), f"{m['title']}: three sketch directions", fill=(0, 0, 0), font=f_t)
    d.text((20, 42), m["where"], fill=(30, 30, 30), font=f_b)
    x = 20
    for label, frames in references(m):                      # the reference strip, game size x2
        for k, fr in enumerate(frames):
            im.alpha_composite(F.big(fr.crop((0, 0, 64, 64)), 2), (x + k * 128, 70))
        d.text((x, 200), label, fill=(30, 30, 30), font=f_s)
        x += 276
    d.line([(20, 222), (W - 20, 222)], fill=(110, 110, 110))
    for c, (letter, (fn, text)) in enumerate(sorted(m["ideas"].items())):
        fig = fn()
        x0 = 20 + c * CW
        d.text((x0, 232), letter, fill=(0, 0, 0), font=f_t)
        for k, v in enumerate("SE"):
            fr = fig.render(v)
            im.alpha_composite(F.big(fr, Z), (x0 + k * 64 * Z, 250))
            im.alpha_composite(fr, (x0 + 60 + k * 70, 450))          # game size
        d.text((x0, 470), "game size:", fill=(60, 60, 60), font=f_s)
        d.text((x0, 252), "south", fill=(70, 70, 70), font=f_s)
        d.text((x0 + 64 * Z, 252), "east", fill=(70, 70, 70), font=f_s)
        for i, ln in enumerate(wrap(d, text, f_b, CW - 24)):
            d.text((x0, 522 + i * 19), ln, fill=(0, 0, 0), font=f_b)
    for i, ln in enumerate(wrap(d, "Recommended: " + m["pick"], f_b, W - 40)):
        d.text((20, 608 + i * 19), ln, fill=(0, 0, 0), font=f_b)
    OUT.mkdir(parents=True, exist_ok=True)
    im.convert("RGB").save(OUT / f"{key}.png")
    print(f"wrote {OUT / (key + '.png')}")


if __name__ == "__main__":
    for key in (sys.argv[1:] or SHEET_ORDER):
        sheet(key)
