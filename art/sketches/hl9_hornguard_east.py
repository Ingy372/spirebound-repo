#!/usr/bin/env python3
"""HL9, the Hornguard's first picture: standing, facing east (Jay, 2026-12-25, Q197: "Let Opus try one").

Jay's words it is drawn to: "For color and concept I like C" (bronze great helm with wide bone horns, ox-red tabard, an
iron shield with the herd's skull and a pair of horns over its rim, a flanged mace), and "The design is cool but it's all
broken" from the side: so he reads as a person first. The body, legs and helm are turned east like the wardens Jay
approved; the shield is on the far arm, held ahead and seen from its edge; the mace stands upright in the near hand.

  python art/sketches/hl9_hornguard_east.py     # frame, sheet and zoom -> .local/review/hl9/hornguard/
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pl4_finish as P  # noqa: E402
from pl4_finish import IRON, LEATHER, STEEL, WOOD, Pix, box, line, spl, tr  # noqa: E402
from pl4_east import near_pauldron  # noqa: E402
from hl9_fable import BONE, BRONZE, OXRED  # noqa: E402

OUT = P.ROOT / ".local" / "review" / "hl9" / "hornguard"
S = 0.74
T = tr(S, 22, 61)
R = lambda q: tuple(round(v) for v in T(q))                                        # noqa: E731
MX = 36                                             # the mace's upright shaft
SH = [(43, 27), (50, 25), (50.8, 33), (50.6, 43), (49.4, 51), (46.2, 56), (43, 47)]        # the shield, a little open to us


def draw():
    p = Pix()
    # behind everything: the far horn, and the shield with its own horns on the far arm
    p.part("horn_far", Pix.m_tube(spl(T((36, 6), (42, 3), (46, -3), (48.6, -10))), (3.4, 1.0)), BONE, lo=1.5, hi=5, r=1)
    p.part("arm_far", Pix.m_tube([T((38, 24)), T((44, 30)), (43, 38)], (4.6, 4.0)), BRONZE, lo=0.8, hi=4)
    p.part("shorn_b", Pix.m_tube(spl([(49.4, 27), (52, 23.6), (52.8, 19.6), (51.8, 16)]), (2.8, 0.9)), BONE, lo=2, hi=5.6, r=1)
    p.part("shield_rim", Pix.m_poly(SH), BRONZE, lo=1.6, hi=5.6, r=1)
    p.part("shield", Pix.m_poly([(44.6, 28.6), (48.6, 27.4), (49.8, 41), (48.4, 50), (46.2, 53.4), (44.6, 46.6)]), IRON, lo=2.4, hi=5.6, r=1, sep=None)
    p.part("shorn_a", Pix.m_tube(spl([(44.4, 28.4), (43.6, 24.6), (44.4, 20.6), (46.8, 17.6)]), (3.0, 0.9)), BONE, lo=3, hi=7, r=1)
    # legs: leather breeches, bronze greaves and dark boots, one behind the other
    s = S
    p.part("leg_far", Pix.m_tube(T((35, 44), (36.4, 50), (36.6, 54)), (7 * s, 6 * s)), LEATHER, lo=0.8, hi=3.8)
    p.part("greave_far", Pix.m_tube(T((36.6, 50.6), (36.8, 55)), (6.4 * s, 6 * s)), BRONZE, lo=0.8, hi=4)
    p.part("boot_far", Pix.m_blob(T((33.6, 54), (39, 53.4), (45, 56), (45, 58.4), (33.6, 58.4))), LEATHER, lo=0.6, hi=3.6, r=1)
    p.part("leg_near", Pix.m_tube(T((27, 44), (27.4, 51), (27.4, 57)), (8.4 * s, 7 * s)), LEATHER, lo=1.2, hi=5)
    p.part("greave_near", Pix.m_tube(T((27.8, 51), (27.6, 57.4)), (8 * s, 7 * s)), BRONZE, lo=1.6, hi=6.2)
    p.part("boot_near", Pix.m_blob(T((23.4, 56.6), (30, 56), (37, 59), (37, 61.6), (23.4, 61.6))), LEATHER, lo=1, hi=5, r=1)
    # the body turned east under the ox-red tabard
    p.part("pauldron_far", Pix.m_ell(*T((38.4, 21.6)), 3.4 * s, 3.4 * s), BRONZE, lo=1.4, hi=4.6, r=1)
    p.part("torso", Pix.m_blob(T((23, 20), (30, 17), (37.6, 19.6), (40, 29), (38.4, 41), (31, 44), (24, 42), (21.4, 31))), IRON, lo=1.4, hi=5, r=3)
    p.part("fur", Pix.m_blob(T((22, 40), (30, 43), (39.6, 40), (41, 46), (32, 49), (21, 46.4))), LEATHER, lo=1.4, hi=5, r=2)
    p.part("tabard", Pix.m_blob(T((26, 20), (31, 19.6), (39.6, 20.6), (41, 30), (39.8, 46), (38.6, 49), (32, 51), (25.4, 49), (24.6, 32))), OXRED,
           lo=1.2, hi=6, r=3, sep=None)
    # the great helm in profile, round, its near horn sweeping forward and up like a bull's
    p.part("helm", Pix.m_blob(T((24, 6), (31, 2.2), (38, 5.4), (40.6, 12), (38.8, 18), (31.6, 20.4), (25, 18.4), (23.2, 12))), BRONZE, lo=1.6, hi=7, r=3)
    p.part("horn_near", Pix.m_tube(spl(T((26.4, 8.2), (21.6, 6.2), (18.2, -1), (20.6, -9), (26.6, -14))), (4.6, 1.0)), BONE, lo=2.4, hi=7, r=2)
    p.part("horn_cuff", Pix.m_tube(T((26.4, 5.6), (26.0, 10.6)), (2.0, 2.0), smooth=False), IRON, lo=2.6, hi=6, r=1)
    near_pauldron(p, T, s, IRON, lo=2.6)                  # iron, so it stands clear of the bronze helm
    # the mace upright, ahead of him; the near arm bent to it
    p.part("mace_shaft", Pix.m_tube([(MX, 47.4), (MX, 30)], (2.2, 2.2), smooth=False), WOOD, lo=2.4, hi=6.4, r=1)
    p.part("mace_bit", Pix.m_ell(MX, 28.4, 4.2, 4.4), IRON, lo=2.6, hi=7, r=2)
    p.part("mace_tip", Pix.m_tube([(MX, 24.4), (MX, 22)], (2.0, 0.8), smooth=False), IRON, lo=3, hi=7, r=1)
    p.part("arm_near", Pix.m_tube([T((21, 28)), T((24, 36.4)), (MX - 4.6, 42.4)], (6.6 * s, 5.4 * s)), IRON, lo=1.8, hi=5.6)
    p.part("cuff", Pix.m_tube([(MX - 8.6, 41.6), (MX - 4, 42.6)], (4.6, 4.4), smooth=False), BRONZE, lo=2, hi=6.4, r=1)
    p.part("hand_near", Pix.m_ell(MX - 0.8, 42.8, 2.4, 2.4), LEATHER, lo=3, hi=6.6, r=1)
    return p


def fix(p):
    # the helm: the face plate turned from the light, a T visor on its east edge, a riveted brow band, a ridge
    hx, hy = R((36.8, 11))
    p.shade(box(hx - 2, hy - 6, hx + 5, hy + 8), -0.8, on=["helm"])
    line(p, T((24, 16.6), (31, 18.4), (38, 16.4)), BRONZE, 1.6, on=["helm"])
    p.stroke(T((36, 5), (36.6, 11), (35.8, 18)), 1.2, on=["helm"])
    p.set([(hx - 1, hy), (hx, hy), (hx + 1, hy), (hx, hy + 1), (hx, hy + 2), (hx, hy + 3)], IRON, 0)
    p.set([(hx + 1, hy + 2), (hx + 1, hy + 1), (hx + 1, hy - 1), (hx, hy - 1)], BRONZE, 6)
    p.set([R((27.6, 14.4)), R((31.6, 15))], BRONZE, 7)
    p.stroke(T((24.4, 18.4), (31, 20.2), (38, 18.2)), 0, on=["helm"], absolute=0.4)      # the helm's lower edge, dark over the shoulders
    # the horns: rings at the root, the dark tip
    for a in ((22.6, 6.6), (19.8, 3)):
        x, y = R(a)
        p.set([(x, y), (x, y + 1), (x + 1, y - 1)], BONE, 1.6)
    for n, q in (("horn_near", (26, -13.4)), ("horn_near", (24.4, -12.4)), ("horn_far", (48.4, -9.4)), ("horn_far", (47.8, -7.8))):
        p.set([R(q)], BONE, 0.6)
    # the tabard: hung cloth in folds, a bone hem, a bone-stitched collar and breast seam, a studded belt
    p.stroke(T((35.6, 22), (36.4, 33), (35.8, 47)), -1.0, on=["tabard"])
    p.stroke(T((29.6, 38), (29, 49)), -1.6, on=["tabard"])
    p.stroke(T((33, 39), (33.2, 47)), -1.2, on=["tabard"])
    line(p, T((24.6, 47.2), (32, 49.2), (39.4, 47)), BONE, 5, on=["tabard"])
    line(p, T((26, 22), (31, 24.4), (37.6, 22.6)), BONE, 5, on=["tabard"])              # the bone-stitched collar
    line(p, T((36, 25), (36.8, 36)), BONE, 4.4, on=["tabard"])                         # and seam down the breast, which is to the east
    line(p, T((23, 37.6), (31, 40), (39.6, 37.6)), LEATHER, 1.4, on=["tabard", "torso"])
    for q in ((25, 38.4), (29, 39.6), (37, 38.6)):
        p.set([R(q)], BRONZE, 6.6)
    x, y = R((33, 39.4))
    p.set([(x, y - 1), (x + 1, y - 1), (x, y), (x + 1, y)], BRONZE, 6)
    p.set([(x + 1, y)], BRONZE, 3)
    for a in ((22.6, 42), (24, 44), (39.6, 43)):                                    # the hide skirt's shag
        x, y = R(a)
        p.set([(x, y), (x, y + 1)], LEATHER, 0.8)
    # the pauldron's two lames and rivets
    p.stroke(T((16, 22), (21, 20), (26, 21)), -1.8, on=["pauldron"])
    p.stroke(T((15, 24.6), (21, 23.6), (27, 24.6)), -1.8, on=["pauldron"])
    line(p, T((15, 26), (17, 28), (20, 29), (24, 29), (27, 28)), BRONZE, 6.4, on=["pauldron"])
    p.set([R((18, 26.4)), R((23, 26.6))], BRONZE, 7)
    # greaves and boots
    p.stroke(T((29.6, 51), (29.4, 57)), 1.2, on=["greave_near"])
    line(p, T((24, 51), (27.6, 50), (31, 51)), BRONZE, 6.6, on=["greave_near"])
    p.stroke(T((23.4, 60), (37, 60)), -1.4, on=["boot_near"])
    # the shield: the rim's lit edge, a rib, rivets, half the herd's skull seen across it
    p.stroke([(43, 28), (43.4, 40), (44, 49)], 1.4, on=["shield_rim"])
    p.set([(45, 33), (49, 33), (45, 34), (49, 34), (46, 35), (47, 35), (48, 35), (46, 36), (48, 36), (46, 37), (47, 37), (48, 37), (47, 38), (47, 39)], BONE, 6)
    p.set([(46, 36), (48, 36)], IRON, 0)
    p.set([(47, 36)], BONE, 5)
    for q in ((46, 30), (48, 30), (47, 44), (47, 49)):
        p.set([q], BRONZE, 6.6)
    # the mace: cuts between lit flanges, bone studs, a leather grip
    for k in (-2.2, 0, 2.2):
        p.stroke([(MX - 4, 28.4 + k), (MX + 4, 28.4 + k)], -2.4, on=["mace_bit"])
    p.stroke([(MX - 1, 25), (MX - 1, 32)], 1.2, on=["mace_bit"])
    p.set([(MX, 45), (MX, 47)], WOOD, 1)
    p.stroke([(18, 39), (24, 42)], 1.0, on=["arm_near"])
    return p


def build(lean=0.34):
    p = fix(draw())
    over = P.lean(p, lean, ["helm", "horn_near", "horn_far", "horn_cuff", "mace_bit", "mace_shaft", "mace_tip", "hand_near",
                            "shield", "shield_rim", "shorn_a", "shorn_b"])
    img = np.array(p.render("E"))
    r = P.tidy(img)
    img = r[0] if isinstance(r, tuple) else r
    print("too wide by", over, "| tidy:", r[1:] if isinstance(r, tuple) else "")
    return img


P.RIGID_WITH.update({"horn_near": "helm", "horn_far": "helm", "horn_cuff": "helm", "shield": "shield_rim", "shorn_a": "shield_rim",
                     "shorn_b": "shield_rim", "mace_bit": "mace_shaft", "mace_tip": "mace_shaft", "hand_near": "mace_shaft"})

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    im = Image.fromarray(build())
    im.save(OUT / "hornguard_E.png")
    ref = Image.open(P.ROOT / ".local/review/pl4/walk/looks/art/output/drowned_warden/frames/E_0.png").convert("RGBA")
    pl = Image.open(P.ROOT / "art/output/vanguard/frames/E_0.png").convert("RGBA")
    z = Image.new("RGBA", (704 + 250, 704), (150, 150, 150, 255))
    z.alpha_composite(im.resize((704, 704), 0), (0, 0))
    for i, q in enumerate((im, ref, pl)):
        z.alpha_composite(q, (715 + i * 70, 40))
        z.alpha_composite(q.resize((q.width * 3, q.height * 3), 0), (730, 120 + i * 194))
    z.convert("RGB").save(OUT / "zoom.png")
    print(im.getbbox())
