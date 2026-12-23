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
    s.px([(16, 18), (16, 19), (16, 20), (18, 18), (18, 19), (18, 20), (20, 18), (20, 19), (20, 20), (22, 19), (22, 20)], STONE, 3)   # tally
    s.px(bres((15, 21), (21, 17)), STONE, 4)
    s.px([(17, 23), (17, 24), (19, 23), (19, 24)], STONE, 2)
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
BATCHES = {   # batch -> (title, [names], backpack row: names of ours and the Tibia ids they sit with)
    "batch15": ("Batch 15: the rare roamers' keepsakes and the dug treasure",
                ["goldback's crown", "frenzied tusk", "pale antlers", "paymaster's strongbox",
                 "bandit banner", "ruin idol", "old climber's compass", "wardwright tablet"],
                [3011, "goldback's crown", 3044, "frenzied tusk", 12544, "pale antlers", 35571, "paymaster's strongbox",
                 10415, "bandit banner", 8146, "ruin idol", 10302, "old climber's compass", 28538, "wardwright tablet"]),
}
BORROWS = {"goldback's crown": 5799, "frenzied tusk": 3044, "pale antlers": 12544, "paymaster's strongbox": 35571,
           "bandit banner": 10415, "ruin idol": 8146, "old climber's compass": 10302, "wardwright tablet": 28538}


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
    img = Image.new("RGB", (20 + cols * cw, 34 + nrows * rh + (160 if lead else 0)), BG)
    d = ImageDraw.Draw(img)
    d.text((10, 8), f"PL6 finished, {title}. Each: finished (4x, real size under), the rough it came from"
           + (", the Tibia item it borrows today.  LEAD ONLY." if lead else "."), fill=(20, 20, 20))
    for n, name in enumerate(names):
        x, y = 10 + (n % cols) * cw, 30 + (n // cols) * rh
        slug, letter, _ = FIN[name]
        d.text((x, y), name, fill=(10, 10, 60))
        ims = [draw(name), SK.draw(name, letter)] + ([refs[BORROWS[name]][1]] if lead and BORROWS.get(name) in refs else [])
        for c, im in enumerate(ims):
            xx = x + c * (32 * Z + 12)
            img.paste(big(im, Z), (xx, y + 14), big(im, Z))
            img.paste(im, (xx + 2, y + 18 + 32 * Z), im)
            d.text((xx + 40, y + 22 + 32 * Z), ("finished", "rough " + letter, "Tibia")[c], fill=((0, 0, 0), (0, 0, 0), (90, 30, 20))[c])
    if lead:
        y = 34 + nrows * rh
        d.text((10, y), "As a backpack shows them (real size, then 3x): each of ours after the Tibia item it sits with", fill=(20, 20, 20))
        cells = [(draw(i) if isinstance(i, str) else refs.get(i, (None, None))[1]) for i in row]
        for z, yy in ((1, y + 16), (3, y + 16 + 38)):
            for k, im in enumerate(c for c in cells if c is not None):
                xx = 10 + k * (34 * z + 2)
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
