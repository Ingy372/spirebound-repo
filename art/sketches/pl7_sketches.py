#!/usr/bin/env python3
"""PL7 (spell art for the spell ladder), first step: three rough sketch directions for the icons of SP2's seven new
spells (ART_REQUESTS.md Batch SP2), in each class's own colours (Vanguard steel and red, Ranger green and gold,
Arcanist ember and violet, Mystic frost and leaf).

  python art/sketches/pl7_sketches.py           # both sheets -> .local/review/spells_pl7/

Sketch stage only (CLAUDE.md "Sketch first"): a spell icon is a full 32x32 square (the client's spell list and
action bar clip it from a sheet, `client/modules/gamelib/spells.lua` Spells.getImageClip), a lit picture with one
clear sign. The lead looks first, Jay picks one direction per spell through the lead, and only the pick is finished.
Installing waits for the sp2 session to release the spell files (the icon numbers in gamelib/spells.lua).
Sheets (local only): spells_sketches.png (ours) and spells_lead_compare.png (with the stock icon each one uses today).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sketchkit import ROOT, R, Sketch, bez, big, circle  # noqa: E402

OUT = ROOT / ".local" / "review" / "spells_pl7"
BG = (150, 150, 150)

# ---- class colours (ours) ----
STEEL = R((30, 36, 48), (246, 250, 255), (150, 162, 182))
VRED = R((40, 4, 6), (250, 120, 100), (150, 22, 24))            # Vanguard red
VSKY = R((14, 16, 24), (120, 128, 150), (50, 56, 72))           # Vanguard background
ROCK = R((30, 22, 16), (200, 170, 130), (110, 84, 60))
HOT = R((90, 10, 0), (255, 240, 170), (240, 100, 20))
RGREEN = R((6, 24, 10), (150, 210, 120), (40, 100, 44))        # Ranger
RGOLD = R((80, 50, 4), (255, 250, 190), (230, 180, 50))
WOOD = R((40, 22, 10), (200, 150, 90), (120, 76, 40))
AVIOLET = R((20, 4, 36), (220, 160, 255), (100, 40, 150))      # Arcanist
EMBER = R((100, 14, 0), (255, 248, 180), (255, 130, 20))
SPARK = R((120, 80, 200), (255, 255, 255), (220, 200, 255))
MFROST = R((8, 30, 60), (226, 248, 255), (90, 160, 220))       # Mystic
LEAF = R((10, 50, 20), (200, 250, 160), (70, 160, 70))
WATER = R((10, 50, 90), (230, 250, 255), (80, 170, 220))

PIECES = {}


def piece(name, letter, text):
    def deco(fn):
        PIECES.setdefault(name, {})[letter] = (fn, text)
        return fn
    return deco


def ground(s, rmp, lo=1, hi=5):
    s.poly([(0, 0), (32, 0), (32, 32), (0, 32)], rmp, lo=lo, hi=hi)


def rays(s, cx, cy, r0, r1, n, rmp, w=1.0, a0=0, tone=None):
    for i in range(n):
        a = math.radians(a0 + 360 * i / n)
        s.line([(cx + r0 * math.cos(a), cy + r0 * math.sin(a)), (cx + r1 * math.cos(a), cy + r1 * math.sin(a))],
               (w, 0.5), rmp, lo=3, hi=7, tone=tone, thresh=0.3)


# ---------------------------------------------------------------- CRESCENT CUT (Vanguard, level 12, area)
@piece("Crescent Cut", "A", "one wide steel half-moon sweep across a dark field, a red edge on its inner curve")
def _(s):
    ground(s, VSKY)
    s.line(circle(17, 19, 11, 24, 190, 350), (1.2, 4.2), STEEL)
    s.line(circle(17, 19, 8.6, 20, 200, 340), 1.0, VRED, lo=3, hi=7)


@piece("Crescent Cut", "B", "a sword seen edge-on at the end of its swing, the arc it cut trailing behind it in red light")
def _(s):
    ground(s, VSKY)
    s.line(circle(16, 18, 10, 24, 150, 330), (0.8, 3.2), VRED, lo=3, hi=7)
    s.line([(6, 27), (24, 7)], (2.6, 1.2), STEEL)
    s.line([(4, 29), (8, 25)], 2.2, ROCK)                                   # grip
    s.line([(5, 23), (10, 28)], 1.4, STEEL, lo=2, hi=5)                     # guard


@piece("Crescent Cut", "C", "two crescents crossing in an X, steel over red, sparks where they meet")
def _(s):
    ground(s, VRED, lo=0, hi=3)
    s.line(bez((3, 28), (6, 7), (29, 4)), (1.0, 3.4), STEEL)
    s.line(bez((3, 4), (25, 7), (28, 28)), (1.0, 3.4), STEEL)
    rays(s, 13, 10, 1, 4, 6, HOT, tone=7)


# ---------------------------------------------------------------- EARTHSPLITTER (Vanguard, level 32, area)
@piece("Earthsplitter", "A", "a blade driven point-down into the ground, red-hot cracks running out from it")
def _(s):
    ground(s, VSKY)
    s.poly([(0, 20), (32, 18), (32, 32), (0, 32)], ROCK)
    for p in ([(16, 24), (8, 27), (2, 31)], [(16, 24), (25, 28), (31, 30)], [(16, 24), (14, 31)]):
        s.line(p, (1.6, 0.6), HOT, lo=4, hi=7)
    s.line([(16, 2), (16, 23)], (1.6, 3.2), STEEL)
    s.line([(11, 8), (21, 8)], 1.6, STEEL, lo=2, hi=5)


@piece("Earthsplitter", "B", "the ground torn open in one jagged chasm from the bottom to the top, rock chunks thrown up")
def _(s):
    ground(s, ROCK, lo=2, hi=6)
    s.poly([(14, 32), (19, 32), (18, 24), (21, 16), (17, 8), (19, 0), (15, 0), (13, 8), (16, 16), (12, 24)], HOT, lo=4, hi=7)
    s.line([(16, 30), (17, 20), (15, 10), (17, 2)], 0.9, VRED, tone=1, thresh=0.3)
    for x, y in ((6, 8), (26, 12), (8, 18), (25, 22)):
        s.poly([(x - 2, y), (x, y - 2.4), (x + 2.2, y - 0.4), (x + 0.6, y + 2)], ROCK, lo=3, hi=7)


@piece("Earthsplitter", "C", "a red V of force slamming down into a split slab, the two halves tipping apart")
def _(s):
    ground(s, VSKY)
    s.poly([(2, 22), (15, 20), (14, 30), (2, 31)], ROCK)
    s.poly([(17, 20), (30, 22), (30, 31), (18, 30)], ROCK)
    s.poly([(6, 2), (16, 20), (26, 2), (21, 2), (16, 12), (11, 2)], VRED, lo=3, hi=7)


# ---------------------------------------------------------------- TREMOR STOMP (Vanguard, level 45, area, pushes)
@piece("Tremor Stomp", "A", "an armoured boot coming down, three shock rings spreading from under it")
def _(s):
    ground(s, VSKY)
    for r, t in ((13, 4), (9.5, 5), (6, 6)):
        s.line(circle(16, 26, r, 26, 180, 360), 1.0, VRED, tone=t, thresh=0.3)
    s.poly([(11, 4), (19, 4), (19, 16), (25, 19), (25, 24), (9, 24), (11, 16)], STEEL)


@piece("Tremor Stomp", "B", "a cracked slab with rocks hopping off it and red shock lines, seen low")
def _(s):
    ground(s, VSKY)
    s.poly([(0, 22), (32, 20), (32, 32), (0, 32)], ROCK)
    rays(s, 16, 23, 3, 9, 7, VRED, w=1.4, a0=200)
    for x, y in ((5, 13), (11, 9), (22, 10), (27, 15)):
        s.ell(x, y, 2, 1.6, ROCK, lo=3, hi=7)


@piece("Tremor Stomp", "C", "a big boot print pressed into stone from above, the stone shattered in rings round it")
def _(s):
    ground(s, ROCK, lo=2, hi=6)
    for r in (14, 10):
        s.line(circle(16, 16, r, 30), 0.9, VRED, tone=2, thresh=0.3)
    s.poly([(12, 5), (20, 5), (21, 16), (19, 18), (20, 27), (12, 27), (13, 18), (11, 16)], VSKY, lo=0, hi=2)


# ---------------------------------------------------------------- LANCE SHOT (Ranger, level 47, a line of seven)
@piece("Lance Shot", "A", "one long golden arrow streaking corner to corner across deep green, a bright trail behind")
def _(s):
    ground(s, RGREEN)
    s.line([(2, 30), (24, 8)], (0.6, 3.0), RGOLD, lo=4, hi=7)
    s.line([(9, 23), (28, 4)], 1.2, WOOD)
    s.poly([(27, 2), (31, 1), (30, 5)], RGOLD)
    s.poly([(7, 22), (10, 26), (12, 24), (9, 20)], LEAF)


@piece("Lance Shot", "B", "an arrow passing clean through three rings in a row, the line of seven squares")
def _(s):
    ground(s, RGREEN)
    for cx in (8, 16, 24):
        s.line(circle(cx, 16, 4, 18), 1.0, RGOLD, lo=3, hi=6)
    s.line([(1, 16), (29, 16)], 1.2, WOOD)
    s.poly([(28, 13.5), (32, 16), (28, 18.5)], STEEL)
    s.poly([(1, 13), (4, 16), (1, 19)], LEAF)


@piece("Lance Shot", "C", "a bow drawn to full with a gold-shining lance of an arrow nocked, pointing up-right")
def _(s):
    ground(s, RGREEN)
    s.line(bez((3, 22), (6, 4), (22, 2)), (1.4, 2.4), WOOD)
    s.line([(3, 22), (22, 2)], 0.7, LEAF, tone=7, thresh=0.25)
    s.line([(9, 28), (29, 6)], (1.4, 2.6), RGOLD, lo=4, hi=7)
    s.poly([(28, 4), (31, 2), (30, 6)], STEEL)


# ---------------------------------------------------------------- CINDER BURST (Arcanist, level 6, fire area)
@piece("Cinder Burst", "A", "a burst of cinders flying out from a violet core on a dark ground")
def _(s):
    ground(s, AVIOLET, lo=0, hi=2)
    rays(s, 16, 16, 4, 14, 10, EMBER, w=2.0)
    s.ell(16, 16, 4.6, 4.6, AVIOLET, lo=4, hi=7)
    s.ell(15, 15, 2, 2, SPARK, tone=7)


@piece("Cinder Burst", "B", "an open hand from below, an ember orb above it breaking apart into cinders")
def _(s):
    ground(s, AVIOLET, lo=0, hi=3)
    s.poly([(8, 32), (24, 32), (24, 26), (20, 22), (12, 22), (8, 26)], ROCK, lo=3, hi=6)
    s.ell(16, 13, 6, 6, EMBER)
    for x, y in ((5, 6), (27, 5), (4, 17), (28, 16), (10, 2), (22, 2)):
        s.ell(x, y, 1.3, 1.3, EMBER, lo=5, hi=7)


@piece("Cinder Burst", "C", "a ring of ember flames bursting outward round a violet rune")
def _(s):
    ground(s, AVIOLET, lo=0, hi=2)
    for i in range(8):
        a = math.radians(i * 45)
        x, y = 16 + 10 * math.cos(a), 16 + 10 * math.sin(a)
        s.poly([(x - 2.4, y + 2), (x + 2.4, y + 2), (x + 3 * math.cos(a), y - 3 + 3 * math.sin(a))], EMBER, lo=3, hi=7)
    s.line(circle(16, 16, 4, 6, 90, 450), 1.1, SPARK, lo=4, hi=7)


# ---------------------------------------------------------------- STATIC FIELD (Arcanist, level 49, ground that stays)
@piece("Static Field", "A", "a patch of violet ground seen at a slant, little lightning forks standing up from it")
def _(s):
    ground(s, AVIOLET, lo=0, hi=2)
    s.poly([(2, 22), (16, 15), (30, 22), (16, 30)], AVIOLET, lo=3, hi=6)
    for x, y in ((9, 21), (16, 18), (23, 21), (16, 25)):
        s.line([(x, y), (x + 1.5, y - 5), (x - 1, y - 8), (x + 1, y - 12)], 0.9, SPARK, lo=5, hi=7, thresh=0.3)


@piece("Static Field", "B", "a glowing rune circle laid on the ground, sparks jumping between its marks")
def _(s):
    ground(s, AVIOLET, lo=0, hi=2)
    s.line(circle(16, 18, 12, 30), 1.2, SPARK, lo=3, hi=7)
    for i in range(5):
        a = math.radians(i * 72 - 90)
        s.ell(16 + 12 * math.cos(a), 18 + 12 * math.sin(a), 1.6, 1.6, EMBER, lo=5, hi=7)
    s.line([(9, 14), (14, 20), (18, 13), (23, 20)], 0.9, SPARK, lo=6, hi=7, thresh=0.3)


@piece("Static Field", "C", "the ground cracked into tiles, violet crackle running along every crack, ember glow underneath")
def _(s):
    ground(s, EMBER, lo=0, hi=3)
    for p in ([(0, 10), (12, 13), (20, 8), (32, 12)], [(0, 22), (10, 20), (22, 24), (32, 21)],
              [(12, 13), (10, 20)], [(20, 8), (22, 24)], [(6, 0), (12, 13)], [(26, 32), (22, 24)]):
        s.line(p, 1.6, AVIOLET, lo=4, hi=7)


# ---------------------------------------------------------------- SPRINGTIDE (Mystic, level 17, heals the party)
@piece("Springtide", "A", "a ring of spring water rising round a sprouting leaf, frost-blue light")
def _(s):
    ground(s, MFROST, lo=0, hi=3)
    s.line(circle(16, 22, 11, 26, 180, 360), (1.0, 3.0), WATER)
    for x in (6, 11, 16, 21, 26):
        s.line([(x, 22), (x, 13 + abs(x - 16) * 0.4)], (1.6, 0.6), WATER, lo=4, hi=7)
    s.poly([(16, 24), (12, 15), (16, 8), (20, 15)], LEAF)


@piece("Springtide", "B", "a small spring welling up from stones, three drops thrown high, two leaves either side")
def _(s):
    ground(s, MFROST, lo=0, hi=3)
    s.ell(16, 27, 11, 4, ROCK, lo=2, hi=5)
    s.ell(16, 26, 7, 2.6, WATER)
    s.line([(16, 25), (16, 12)], (3, 1), WATER, lo=4, hi=7)
    for x, y in ((10, 9), (16, 5), (22, 9)):
        s.ell(x, y, 1.5, 2, WATER, lo=5, hi=7)
    s.poly([(4, 24), (6, 17), (10, 22)], LEAF)
    s.poly([(28, 24), (26, 17), (22, 22)], LEAF)


@piece("Springtide", "C", "a curling wave rolling round a green sprout, the sprout lit from inside")
def _(s):
    ground(s, MFROST, lo=0, hi=3)
    s.line(bez((4, 28), (2, 4), (24, 6)) + bez((24, 6), (30, 12), (22, 14)), (3.4, 1.2), WATER)
    s.line([(16, 30), (16, 18)], 1.4, LEAF)
    s.poly([(16, 19), (10, 14), (15, 12)], LEAF, lo=4, hi=7)
    s.poly([(16, 18), (22, 13), (17, 11)], LEAF, lo=4, hi=7)


# ---------------------------------------------------------------- sheet
STOCK = {"Crescent Cut": 24, "Earthsplitter": 24, "Tremor Stomp": 24, "Lance Shot": 24, "Cinder Burst": 43,
         "Static Field": 40, "Springtide": 8}
INFO = {"Crescent Cut": "Vanguard, level 12, hits all round", "Earthsplitter": "Vanguard, level 32, area",
        "Tremor Stomp": "Vanguard, level 45, area, pushes back", "Lance Shot": "Ranger, level 47, a line of seven",
        "Cinder Burst": "Arcanist, level 6, fire area", "Static Field": "Arcanist, level 49, ground that hurts for six seconds",
        "Springtide": "Mystic, level 17, heals you and the party"}


def draw(name, letter):
    s = Sketch()
    PIECES[name][letter][0](s)
    return s.render(outline=False)


def stock(i):
    f = ROOT / ".local" / "client" / "data" / "images" / "game" / "spells" / "spell-icons-32x32.png"
    if not f.exists():
        return None
    return Image.open(f).convert("RGBA").crop((i * 32, 0, i * 32 + 32, 32))


def wrap(d, xy, text, width, fill):
    line, y = "", xy[1]
    for w in text.split():
        if d.textlength(line + " " + w) > width and line:
            d.text((xy[0], y), line, fill=fill)
            line, y = w, y + 12
        else:
            line = (line + " " + w).strip()
    d.text((xy[0], y), line, fill=fill)


def sheet(lead):
    Z = 5
    cw, rh = 32 * Z + 30, 32 * Z + 32 + 64
    names = list(PIECES)
    img = Image.new("RGB", (20 + 3 * cw + (32 * 4 + 40 if lead else 0), 30 + len(names) * rh), BG)
    d = ImageDraw.Draw(img)
    d.text((10, 8), "PL7 sketches: icons for SP2's seven new spells. A / B / C at 5x, real size underneath."
           + ("  LEAD ONLY: the stock icon each uses today, at the right." if lead else ""), fill=(20, 20, 20))
    for r, name in enumerate(names):
        y = 26 + r * rh
        d.text((10, y), f"{name}  ({INFO[name]})", fill=(10, 10, 60))
        for c, letter in enumerate("ABC"):
            im = draw(name, letter)
            x = 10 + c * cw
            img.paste(big(im, Z), (x, y + 16), big(im, Z))
            img.paste(im, (x + 2, y + 20 + 32 * Z), im)
            d.text((x + 40, y + 18 + 32 * Z), letter, fill=(0, 0, 0))
            wrap(d, (x + 52, y + 18 + 32 * Z), PIECES[name][letter][1], cw - 58, (30, 30, 30))
        if lead:
            sp = stock(STOCK[name])
            if sp:
                x = 20 + 3 * cw + 10
                img.paste(big(sp, 4), (x, y + 16), big(sp, 4))
                d.text((x, y + 22 + 32 * 4), f"stock {STOCK[name]}", fill=(90, 30, 20))
    OUT.mkdir(parents=True, exist_ok=True)
    f = OUT / ("spells_lead_compare.png" if lead else "spells_sketches.png")
    img.save(f)
    print("wrote", f.relative_to(ROOT))


if __name__ == "__main__":
    sheet(False)
    sheet(True)
