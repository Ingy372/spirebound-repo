#!/usr/bin/env python3
"""HL9: Floor 2's four creatures drawn as pixel art with art/sketches/pixkit.py (the east view drawn once, the south
view turned about the diagonal as in Tibia). Used by hl9_fable.py for the sketch sheets.

  python art/sketches/hl9_pix.py <creature> [letter]     # a 6x preview -> .local/review/hl9/fable/work/
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pixkit as K  # noqa: E402
from pixkit import H, Pix  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent.parent

ASH = H("#1e1e20 #353435 #4c4b4a #64625f #7f7d78 #9e9b94 #bdb9b0 #dcd8cc")
ASH_D = H("#101012 #1d1d1e #2b2a2b #393737 #494746 #5c5957 #6f6b68 #827e7a")
SADDLE = H("#787468 #8d897b #a39e8e #b9b3a2 #cbc5b4 #d9d4c4 #e7e3d4 #f6f2e4")
BLACKH = H("#0a0a0c #141315 #1f1d1e #2a2727 #3a3534 #4e4946 #635c58 #78706a")
BONE = H("#585042 #766e5f #958d7c #b4ac99 #cbc4b1 #dbd4c3 #eae5d5 #faf6e8")
MUZZLE = H("#3c2822 #543d34 #6d5246 #856758 #9c7d6d #b19583 #c6ac99 #dcc4b0")
HOOF = H("#0a0808 #120f0e #1b1614 #231e1a #2f2823 #3d352f #4b423a #5a5046")
FLEECE = H("#3c3630 #554e45 #6f665a #897e6f #a09484 #b4aa9a #c9c0b0 #ded6c6")
FACE_T = H("#28180e #3e2919 #553a24 #6c4b30 #825e3f #987452 #ae8a65 #c4a078")
CREAM = H("#6e5e42 #8b7a5a #a99772 #c7b38a #dbc9a0 #e7d9b4 #f3e8c9 #fff8de")
RED = H("#50100c #6b1811 #862017 #a2281d #b83629 #c94c3b #da624d #ec7860")
GOLD = H("#563006 #7b500f #a06f18 #c59021 #ddac39 #e8c45f #f3dd85 #fff6ac")
SAND = H("#462c0e #6a4a1e #8f682e #b3863e #cda051 #ddb668 #eccc7f #fce296")
SAND_D = H("#281808 #3e2910 #553a18 #6c4b1f #825c2a #966e36 #aa8043 #be9250")
FRILL = H("#4a0c08 #6b140c #8c1d12 #ad2a18 #c83c22 #dc5533 #ec7248 #fa9060")
RUST = H("#46120a #621f10 #7f2d17 #9b3b1e #b44c2a #c8613c #dc764e #f08c60")
PALE = H("#826846 #9d855f #b8a279 #d4bf93 #e6d4a8 #eee0ba #f6eccc #fff8de")
SUNGOLD = H("#5a3406 #80560f #a77819 #ce9a23 #e6b73d #eecd68 #f6e393 #fffabe")
SUNGOLD_D = H("#321c04 #4e3008 #6b440d #875811 #a06b18 #b47e20 #c79129 #dca432")
AMBER = H("#461e04 #6e3708 #96510d #be6b11 #d88420 #e59e3a #f2b854 #ffd26e")
WHITEGOLD = H("#826c3c #a08c5b #bead7a #dccd9a #eee2b4 #f4ecc9 #f9f5de #fffff4")


def horn(p, name, pts, w, rmp=BONE, tip=None, sep="all", lo=2, hi=7):
    """A horn or tine: a tapered tube, light along its upper edge, with a dark tip if asked."""
    p.part(name, Pix.m_tube(pts, w), rmp, lo=lo, hi=hi, r=1, sep=sep)
    if tip:
        p.paint(Pix.m_ell(pts[-1][0], pts[-1][1], tip, tip), BLACKH, d=-2, on=[name])
    return p


POSE = {}                          # a walk frame: {part name: (px forward at its end, px lifted at its end)}; empty = standing


def posed(name, pts):
    """A limb or tail's points for the walk frame in POSE: its root stays, its end moves the most. With no pose the
    points come back untouched, so the standing frame is drawn exactly as it was approved."""
    dx, up = POSE.get(name, (0, 0))
    if not dx and not up:
        return pts
    n = len(pts) - 1
    return [(x + dx * i / n, y - up * i / n) for i, (x, y) in enumerate(pts)]


def foot(name, x, y):
    dx, up = POSE.get(name, (0, 0))
    return round(x + dx), round(y - up)


def leg(p, name, pts, w, rmp, hoof=HOOF, under=False, lo=1, hi=5, split=True):
    """A leg down to a hoof on its last point; the hoof is the last 3 rows."""
    pts = posed(name, pts)
    m = Pix.m_tube(pts, w)
    p.part(name, m, rmp, lo=lo, hi=hi, r=2, under=under, sep="all")
    fx, fy = pts[-1]
    hm = m & (np_rows() >= fy - 1.5)
    p.paint(hm, hoof, d=-0.5, on=[name])
    return p


def np_rows():
    import numpy as np
    return np.arange(K.N)[:, None] * np.ones((1, K.N))


# =====================================================================================================================
def spike(p, name, x, y, h, w=4.0, lean=(-0.5, -0.87), rmp=BONE, along=(0.87, -0.48)):
    """A cone of bone standing on (x, y): a triangle whose base lies along `along`, apex h away along `lean`."""
    ax, ay = along
    tri = [(x - ax * w / 2, y - ay * w / 2 + 1), (x + ax * w / 2, y + ay * w / 2 + 1), (x + lean[0] * h, y + lean[1] * h)]
    p.part(name, Pix.m_poly(tri, 0.4), rmp, lo=2, hi=7, r=1, sep="all")
    return p


def aurochs(horns="wide", crown="tines", spikes=4, mask=False, saddle=True):
    import numpy as np
    p = Pix()
    # far hind leg first (under the body), then the tail; the far foreleg is hidden behind the head, as on Tibia's
    leg(p, "hind_far", [(24, 50), (23, 54), (23, 57)], (5, 3.6), BLACKH, lo=1, hi=4)
    if "fore_far" in POSE:                                 # walking, it swings out ahead under the head, as the mammoth's does
        leg(p, "fore_far", [(49, 48), (50, 53), (51, 58)], (5.6, 4), BLACKH, lo=1, hi=4)
    tl = posed("tail", [(7, 32), (4, 38), (4, 45)])
    sw = tl[-1][0] - 4
    p.part("tail", Pix.m_tube(tl, (2.4, 1.6)), ASH_D, lo=1, hi=4, r=1)
    p.part("tuft", Pix.m_tube([(4 + sw, 45), (3.5 + sw * 1.4, 49), (4.5 + sw * 1.8, 53)], (3.2, 1.4)), BLACKH, lo=1, hi=4, r=1)
    # the body: a towering shoulder hump falling to a lower rump; the back is seen from above
    body = [(6, 38), (9, 29), (18, 23), (28, 16), (37, 11), (44, 14), (48, 23), (49, 35), (47, 47), (40, 55),
            (28, 56), (17, 55), (9, 50)]
    p.part("body", Pix.m_blob(body), ASH, lo=1.2, hi=6.6, r=5, top=0.6)
    # the spine: where the top of the back turns into the flank; the flank is a tone down, the belly two
    spine = [(8, 34), (18, 29), (28, 23), (37, 19), (45, 22)]
    flank = Pix.m_poly(K.spline(spine) + [(52, 40), (48, 58), (5, 58), (4, 38)])
    p.shade(flank, -0.6, on=["body"])
    if K.FLIP:                                             # facing west the light falls on the head end, so the back's
        p.shade(~flank, 0.8, on=["body"])                  # top plane is lifted to stay the lit band it is facing east
    p.shade(Pix.m_blob([(8, 46), (20, 49), (34, 50), (46, 46), (46, 58), (8, 58)]), -1.0, on=["body"])
    if saddle:                                             # the pale saddle over the withers
        sad = Pix.m_blob([(24, 17), (31, 12.5), (35, 13), (37, 25), (35, 38), (31, 45), (26, 43), (24, 30)])
        p.paint(sad, SADDLE, d=-1.0, on=["body"])
    # shag: locks run back along the back above the spine and hang down the flank below it
    sp = np.interp(np.arange(64), [q[0] for q in spine], [q[1] for q in spine])
    p.fur(["body"], lambda x, y: 200 if y < sp[min(63, max(0, x))] else 108, gap=3, length=(4, 7), seed=3,
          dark=0.5, deep=0.2)
    # the mane: a black shag collar round the neck, in front of the hump
    mn = [(40, 18), (45, 16), (50, 22), (51, 32), (50, 44), (46, 52), (41, 50), (39, 38), (38, 27)]
    p.part("mane", Pix.m_blob(mn), BLACKH, lo=1.5, hi=6, r=3, sep="all")
    p.fur(["mane"], lambda x, y: 150 if y < 30 else 110, gap=3, length=(3, 6), seed=9, dark=0.45, deep=0.1)
    # near legs: short and dark under the shag, a split hoof
    leg(p, "hind_near", [(13, 52), (12, 56), (12, 60)], (7, 5), ASH_D, lo=1, hi=5)
    leg(p, "fore_near", [(40, 53), (40, 57), (41, 60)], (6.5, 5), ASH_D, lo=1, hi=5)
    for nm, x in (("hind_near", 12), ("fore_near", 41)):
        fx, fy = foot(nm, x, 60)
        p.set([(fx, fy - 1), (fx, fy)], HOOF, 0)
    # spikes of bone along the ridge of the hump
    ridge = ([(37.5, 15), (31, 18), (24.5, 22), (18, 26)] if spikes <= 4 else
             [(31, 18.5), (25, 22), (19, 25.5), (13.5, 29), (9, 32.5)])[:spikes]
    for i, (x, y) in enumerate(ridge):
        h = (9, 8, 7, 6)[i] if spikes <= 4 else (7, 6.5, 6, 5, 4.5)[i]
        horn(p, f"spike{i}", [(x, y + 1), (x - h * 0.3, y - h * 0.45), (x - h * 0.6, y - h * 0.85)], (3.6 if spikes <= 4 else 3.2, 1.0), BONE)
    # the far horn (it spreads away from us: up the screen), drawn before the head
    if horns == "wide":
        horn(p, "horn_far", [(49, 32), (47, 26), (47, 19), (51, 13), (57, 10)], (4.4, 1.2), BONE, tip=1.6)
    elif horns == "lyre":
        horn(p, "horn_far", [(49, 32), (47, 25), (44, 18), (43, 10), (46, 4)], (4.4, 1.2), BONE, tip=1.6)
        for i, (x, y, dx, dy) in enumerate(((45, 20, 5, -3), (43.2, 12, 5, -2))):
            horn(p, f"tinef{i}", [(x, y), (x + dx, y + dy)], (2.6, 1.0), BONE)
    else:
        horn(p, "horn_far", [(49, 32), (50, 28), (54, 26), (59, 28)], (4.6, 1.4), BONE, tip=1.6)
    # the crown, behind the head and in front of the black mane
    if crown == "tines":                       # four tines spraying back from the poll, the middle pair tallest
        for i, (x, y, dx, dy, h) in enumerate(((48, 33, 0.0, -1, 9), (47, 35, -0.5, -0.87, 13), (46.5, 38, -0.87, -0.5, 13),
                                               (47, 41, -1, 0.05, 9))):
            horn(p, f"tine{i}", [(x, y), (x + dx * h, y + dy * h)], (3.6, 1.2), BONE, sep=None)
    elif crown == "fan":                       # six tines fanned out from the plate
        for i, (dx, dy, h) in enumerate(((0.2, -1, 9), (-0.3, -0.95, 12), (-0.7, -0.7, 13), (-0.95, -0.3, 13),
                                         (-0.97, 0.2, 11), (-0.75, 0.6, 8))):
            horn(p, f"tine{i}", [(48 + dx * 2, 37.5 + dy * 3), (48 + dx * h, 37.5 + dy * h)], (3.0, 1.2), BONE, sep=None)
    # the head: black, heavy, hung low and forward; we look down on the forehead
    head = [(46, 34), (51, 31), (56, 34), (60, 42), (62, 49), (60, 54), (55, 54), (50, 50), (46, 43)]
    p.part("head", Pix.m_blob(head), BLACKH, lo=1, hi=5.5, r=3, top=0.3, sep="all")
    p.stroke([(50, 35), (55, 40), (58, 47)], 1.5, on=["head"])                 # the ridge of the nose
    p.paint(Pix.m_blob([(57, 48), (61, 47), (62, 51), (60, 54), (56, 53)]), MUZZLE, d=1.5, on=["head"])
    p.set([(60, 50)], BLACKH, 0)                                                # nostril
    if mask:                                                                    # a plate of bone over the face
        pl = Pix.m_blob([(48, 33), (52, 31.5), (56, 34.5), (59, 41), (58, 45), (54, 41), (50, 38)])
        p.paint(pl, BONE, d=1.5, on=["head"])
        p.stroke([(51, 34), (55, 38), (57, 43)], -3, on=["head"])
    p.set([(52, 43), (53, 43)], BLACKH, 0)
    p.colour([(52, 42), (53, 42)], (255, 210, 60))                              # the amber eye
    p.part("beard", Pix.m_tube([(53, 52), (52, 55), (52.5, 57.5)], (5, 1.8)), BLACKH, lo=1, hi=4, r=1, sep=None)
    p.fur(["beard"], 95, gap=2, length=(2, 4), seed=5)
    # the near horn (toward us: down the screen), over the head and leg
    if horns == "wide":
        horn(p, "horn_near", [(49, 41), (45, 44), (43, 50), (46, 56), (51, 58)], (4.6, 1.2), BONE, tip=1.6)
    elif horns == "lyre":
        horn(p, "horn_near", [(49, 40), (43, 38), (38, 32), (34, 24), (34, 15)], (4.6, 1.2), BONE, tip=1.6)
        for i, (x, y, dx, dy) in enumerate(((37, 30, -5, 0), (34.5, 22, -5, -1))):
            horn(p, f"tine{i}", [(x, y), (x + dx, y + dy)], (2.6, 1.0), BONE)
    else:
        horn(p, "horn_near", [(48, 42), (46, 47), (49, 52), (55, 56)], (4.8, 1.4), BONE, tip=1.6)
    return p


def fan(p, name, c, r, a0, a1, ribs, rmp, scallop=0.16, lo=2, hi=6, sep="all", rib=-2.0, rr=None):
    """A ribbed membrane fanned out from c between screen angles a0 and a1 (degrees: 0 right, 90 down, 180 left).
    r: radius, or fn(t) for t in 0..1 along the fan. The rim dips between the ribs."""
    import math
    rf = r if callable(r) else (lambda t: r)
    pts = [c]
    steps = (ribs - 1) * 6
    for k in range(steps + 1):
        t = k / steps
        a = math.radians(a0 + (a1 - a0) * t)
        dip = 1 - scallop * abs(math.sin(math.pi * t * (ribs - 1)))
        pts.append((c[0] + math.cos(a) * rf(t) * dip, c[1] + math.sin(a) * rf(t) * dip))
    p.part(name, Pix.m_poly(pts), rmp, lo=lo, hi=hi, r=3, sep=sep)
    for k in range(ribs):
        t = k / (ribs - 1)
        a = math.radians(a0 + (a1 - a0) * t)
        p.stroke([c, (c[0] + math.cos(a) * rf(t), c[1] + math.sin(a) * rf(t))], rib, on=[name])
    return p


def sail(p, name, base, heights, lean, rmp, lo=2, hi=6.5, scallop=2.0):
    """A sail standing on the line `base` (points along the spine): each rib rises heights[i] along `lean`; the top
    edge dips between the ribs."""
    tops = [(x + lean[0] * h, y + lean[1] * h) for (x, y), h in zip(base, heights)]
    edge = []
    for i in range(len(tops) - 1):
        (x0, y0), (x1, y1) = tops[i], tops[i + 1]
        edge += [tops[i], ((x0 + x1) / 2 - lean[0] * scallop, (y0 + y1) / 2 - lean[1] * scallop)]
    edge.append(tops[-1])
    p.part(name, Pix.m_poly(list(base) + edge[::-1]), rmp, lo=lo, hi=hi, r=4, sep="all")
    for b, t in zip(base, tops):
        p.stroke([b, t], -2.0, on=[name])
    return p


def claws(p, x, y, rmp=PALE, n=3, d=(1, 0)):
    for k in range(n):
        p.colour([(x + k * 2 * (1 if d[0] else 0) + (1 if d[1] else 0) * 0, y + k * 2 * (1 if d[1] else 0))], rmp[6])
    return p


# =====================================================================================================================
def wether(horns="spiral", fleece="deep"):
    import numpy as np
    p = Pix()
    ground = 61
    # the far legs stand beside the near ones and two pixels higher, as the Sheep's do (the leg check, 2026-12-23:
    # "no far foot shows beside a near foot ... reads as a flat side view")
    leg(p, "hind_far", [(34, 53), (34, 56), (33.6, ground - 2)], (3.6, 2.8), FACE_T, lo=1, hi=4.4)
    leg(p, "fore_far", [(42, 53), (42, 56), (42.2, ground - 2)], (3.6, 2.8), FACE_T, lo=1, hi=4.4)
    p.part("tail", Pix.m_ell(24.5, 45, 2, 2.6), FLEECE, lo=1, hi=4, r=1)
    if fleece == "ground":
        body = [(24, 47), (26, 38), (33, 33), (43, 32), (50, 35), (53, 43), (52, 53), (47, 58), (36, 59), (27, 57)]
    else:
        body = [(24, 46), (26, 38), (33, 33), (43, 32), (50, 35), (53, 42), (52, 50), (46, 56), (36, 57), (27, 54)]
    bm = Pix.m_blob(body)
    edge = K.spline(body, closed=True, n=6)
    for k in range(0, len(edge), 5):                        # a lumpy woollen outline: soft rounds, never a saw edge
        bm |= Pix.m_ell(edge[k][0], edge[k][1], 3.0, 3.0)
    p.part("body", bm, FLEECE, lo=1.5, hi=6.6, r=4, top=0.7)
    spine = [(25, 42), (33, 38), (43, 36.5), (51, 39)]
    p.shade(Pix.m_poly(K.spline(spine) + [(56, 45), (54, 63), (22, 63), (22, 46)]), -1.0, on=["body"])
    if fleece == "mantle":                                  # shorn behind: tan hide on the hindquarters
        shorn = Pix.m_blob([(18, 48), (20, 30), (33, 28), (37, 33), (36, 45), (38, 62), (22, 62)])
        p.paint(shorn, FACE_T, d=1.0, on=["body"])
        p.fixed |= shorn & p.of("body")
        p.stroke([(37, 31), (36, 40), (37, 48), (38, 60)], -2, on=["body"])
    p.clumps(["body"], gap=6, seed=4)
    # near legs
    if fleece == "ground":
        for nm, x in (("hind_near", 30), ("fore_near", 46)):
            p.part(nm, Pix.m_tube([(x, 59), (x, ground)], 3.0), HOOF, lo=0, hi=3, r=1)
    else:
        leg(p, "hind_near", [(30, 53), (29.5, 57), (30, ground)], (4.2, 2.8), FACE_T, lo=1, hi=5)
        leg(p, "fore_near", [(46, 54), (46, 58), (46.5, ground)], (4.0, 2.8), FACE_T, lo=1, hi=5)
    # far horn first, then the head over it
    if horns == "spiral":
        horn(p, "horn_far", [(53, 38), (49, 37), (46, 33), (47, 28), (51, 26), (55, 28), (56, 32)], (5.0, 1.6), CREAM)
    elif horns == "wide":
        horn(p, "horn_far", [(53, 38), (51, 32), (52, 26), (55, 22)], (5.4, 1.6), CREAM)
    else:
        horn(p, "horn_far", [(53, 38), (48, 33), (42, 30), (36, 31)], (5.0, 1.4), CREAM)
    # the red collar, then the head: tan, a Roman nose, hung low
    p.part("collar", Pix.m_tube([(51, 36), (49.5, 42), (51, 49)], 3.0), RED, lo=2, hi=6, r=1)
    head = [(51, 39), (54, 36.5), (58, 38.5), (61, 44), (62, 49), (60, 52), (56, 50), (52, 46)]
    p.part("head", Pix.m_blob(head), FACE_T, lo=1.5, hi=6.5, r=2, top=0.4)
    p.stroke([(54, 38), (58, 42), (60, 47)], 1.0, on=["head"])
    p.paint(Pix.m_ell(60.5, 50, 2, 2), FACE_T, d=-2.5, on=["head"])
    p.set([(55, 43), (56, 43)], HOOF, 0)
    p.set([(55, 42)], CREAM, 7)
    if fleece == "ground":                                  # a beard
        p.part("beard", Pix.m_tube([(56, 50), (55, 54), (56, 58)], (3.4, 1.2)), FLEECE, lo=1, hi=5, r=1, sep=None)
    # the bell on its strap under the throat
    p.part("strap", Pix.m_tube([(51, 48), (52.5, 51)], 2.0), RED, lo=2, hi=5, r=1, sep=None)
    bx = POSE.get("bell", (0, 0))[0]                        # a walk frame: the bell swings on its strap
    p.part("bell", Pix.m_ell(53 + bx, 53.5, 2.4, 2.6), GOLD, lo=2, hi=7, r=1)
    p.set([(53 + bx, 55)], GOLD, 0)
    # the near horn over head and neck
    if horns == "spiral":
        horn(p, "horn_near", [(52, 41), (47, 40), (43, 43), (42, 48), (45, 52), (50, 52), (52, 49)], (5.6, 1.6), CREAM)
        for nm, cuts in (("horn_near", ((47, 38, 46, 41), (42, 42, 44, 44), (41, 49, 43, 48), (46, 54, 46, 51))),
                         ("horn_far", ((49, 35, 50, 38), (45, 33, 47, 34), (46, 27, 48, 29), (52, 24, 52, 27)))):
            for x0, y0, x1, y1 in cuts:                     # growth ridges across the horn
                p.stroke([(x0, y0), (x1, y1)], -1.5, on=[nm])
    elif horns == "wide":
        horn(p, "horn_near", [(52, 41), (48, 46), (48, 52), (51, 57)], (5.6, 1.6), CREAM)
    else:
        horn(p, "horn_near", [(52, 41), (46, 40), (40, 42), (35, 46)], (5.4, 1.4), CREAM)
    return p


# =====================================================================================================================
def wyrmling(frill="fan", tail="drag", flat=False):
    p = Pix()
    # the tail and its club
    if tail == "drag":
        # the tail lies curled round to the near side on the ground, as a basker's does (a tail trailing straight
        # back stood up "like a pole" in the south view, which is this drawing turned about the diagonal)
        tp = [(30, 51), (24.6, 50), (20.6, 46.6), (20, 42), (22.6, 38.6)]
        club = (25.4, 37)
        tp = posed("tail", tp)
        club = foot("tail", *club) if "tail" in POSE else club
    else:                                                   # arched over the back, the club held high
        tp = [(29, 49), (24, 44), (23, 37), (27, 31), (34, 29)]
        club = (38, 29.5)
    if tail == "drag":
        p.part("tail", Pix.m_tube(tp, (6, 2.6)), SAND, lo=1.5, hi=6, r=2)
    # far legs, splayed away from us (up the screen)
    p.part("hind_far", Pix.m_tube(posed("hind_far", [(32, 46), (29, 42), (30, 38)]), (4, 2.6)), SAND_D, lo=1, hi=5, r=1)
    p.part("fore_far", Pix.m_tube(posed("fore_far", [(45, 44), (46, 39), (49, 36)]), (4, 2.6)), SAND_D, lo=1, hi=5, r=1)
    for nm, x, y in (("hind_far", 30, 36), ("fore_far", 50, 34)):
        x, y = foot(nm, x, y)
        p.colour([(x - 1, y + 1), (x + 1, y), (x + 3, y + 1)], PALE[6])
    w = 1.25 if flat else 1.0
    cy = 49
    body = [(27, cy + 1), (30, cy - 4 * w), (38, cy - 6 * w), (46, cy - 6 * w), (52, cy - 3), (51, cy + 3 * w), (45, cy + 6 * w),
            (36, cy + 7 * w), (29, cy + 5 * w)]
    p.part("body", Pix.m_blob(body), SAND, lo=1.5, hi=6.5, r=4, top=0.6)
    p.shade(Pix.m_poly([(26, cy + 1), (38, cy - 1), (52, cy), (54, 62), (26, 62)]), -1.0, on=["body"])
    p.paint(Pix.m_poly([(28, cy + 4 * w), (38, cy + 5.5 * w), (50, cy + 3 * w), (52, 62), (28, 62)]), PALE, d=1.0, on=["body"])
    p.scales(["body"], gap=3, seed=2)
    # the stubby folded wings lying on the back
    p.part("wing", Pix.m_blob([(33, cy - 4), (41, cy - 5.5), (47, cy - 3), (42, cy + 0.5), (34, cy)]), SAND_D, lo=2, hi=6, r=2)
    p.stroke([(46, cy - 3), (39, cy - 3.5), (34, cy - 2.5)], -2, on=["wing"])
    p.stroke([(46, cy - 3), (40, cy - 1)], -2, on=["wing"])
    if flat:                                                # side spines along both flanks
        for i, x in enumerate((31, 35, 39, 43, 47)):
            horn(p, f"sf{i}", [(x, cy - 6.5), (x - 1.5, cy - 10.5)], (2.4, 1.0), PALE)
            horn(p, f"sn{i}", [(x, cy + 7.5), (x - 1.5, cy + 11)], (2.4, 1.0), PALE)
    if tail != "drag":
        p.part("tail", Pix.m_tube(tp, (6, 2.6)), SAND, lo=1.5, hi=6, r=2)
    p.scales(["tail"], gap=3, seed=5)
    for i, (dx, dy) in enumerate(((3.4, -3.6), (5.2, 0.6), (-1, -4.8)) if tail == "drag" else ((0, -5.5), (5.5, -1), (2, 5))):
        horn(p, f"cs{i}", [club, (club[0] + dx, club[1] + dy)], (3.4, 1.2), PALE, sep=None)
    p.part("club", Pix.m_ell(club[0], club[1], 3.2, 3.2), PALE, lo=2, hi=7, r=2, sep=None)
    # near legs, splayed toward us (down the screen)
    p.part("hind_near", Pix.m_tube(posed("hind_near", [(33, 54), (30, 57), (32, 60)]), (4.6, 3)), SAND, lo=1.5, hi=6, r=1)
    p.part("fore_near", Pix.m_tube(posed("fore_near", [(46, 53), (45, 57), (48, 60)]), (4.4, 3)), SAND, lo=1.5, hi=6, r=1)
    for nm, x, y in (("hind_near", 32, 61), ("fore_near", 48, 61)):
        x, y = foot(nm, x, y)
        p.colour([(x - 1, y), (x + 1, y), (x + 3, y)], PALE[6])
    # the frill behind the head
    c = (53, 47)
    if frill == "fan":
        w = POSE.get("frill", (0, 0))                       # a walk frame: degrees the frill's two ends open
        fan(p, "frill", c, lambda t: 10.5 + 2.5 * (1 - abs(2 * t - 1)), 95 - w[0], 275 + w[0], 8, FRILL)
    elif frill == "double":
        fan(p, "frill", c, lambda t: 13 + 2.5 * (1 - abs(2 * t - 1)), 85, 285, 9, FRILL)
        fan(p, "frill2", c, 8.5, 95, 275, 6, GOLD, sep="all")
    else:                                                   # loose quills
        import math
        for i in range(9):
            a = math.radians(95 + i * 22.5)
            h = 9 + 3 * (1 - abs(i - 4) / 4)
            horn(p, f"q{i}", [(c[0] + math.cos(a) * 3, c[1] + math.sin(a) * 3), (c[0] + math.cos(a) * h, c[1] + math.sin(a) * h)],
                 (2.6, 1.0), FRILL if i % 2 else PALE)
    # the head: a wedge, a little upturned at the snout
    head = [(51, 44), (55, 42.5), (59, 44), (62, 47.5), (62.5, 50.5), (59.5, 52.5), (55, 51.5), (51.5, 49)]
    p.part("head", Pix.m_blob(head), SAND, lo=1.5, hi=6.5, r=2, top=0.4)
    p.stroke([(54, 44), (58, 46), (61, 49)], 1.0, on=["head"])
    p.set([(61, 51)], SAND_D, 0)
    p.colour([(56, 47), (57, 47)], PALE[7])
    p.colour([(57, 48)], (20, 12, 8))
    p.colour([(56, 48)], (20, 12, 8))
    return p


# =====================================================================================================================
def sunscale(sail_kind="full", disc=0, wings="folded", tailfan=False):
    p = Pix()
    # the whip tail, curling up at its end
    tp = [(16, 45), (9, 46), (5, 41), (5, 34), (9, 30), (13, 32)]
    if "tail" in POSE:                                      # the curl's end swings; its outer bend stays inside the box
        tx, tu = POSE["tail"]
        tp = [(x + tx * (i / 5) ** 3, y - tu * (i / 5) ** 3) for i, (x, y) in enumerate(tp)]
    p.part("tail", Pix.m_tube(tp, (5.5, 1.4)), SUNGOLD, lo=1.5, hi=6, r=1)
    if tailfan:
        fan(p, "tailfan", (12, 32), 7, -80, 60, 5, AMBER)
    # far legs
    # the far legs come down under the belly beside the near ones, their feet three pixels higher, as the Wyvern's
    # stand (the leg check, 2026-12-23); they were splayed up the screen behind the back before
    p.part("hind_far", Pix.m_tube(posed("hind_far", [(28, 47), (27, 52), (30, 56)]), (5, 3.2)), SUNGOLD_D, lo=1, hi=4.6, r=1)
    p.part("fore_far", Pix.m_tube(posed("fore_far", [(48, 46), (48, 52), (51, 56)]), (5, 3.2)), SUNGOLD_D, lo=1, hi=4.6, r=1)
    for nm, x, y in (("hind_far", 30, 57), ("fore_far", 51, 57)):
        x, y = foot(nm, x, y)
        p.colour([(x - 1, y), (x + 1, y), (x + 3, y)], WHITEGOLD[5])
    if wings == "raised":                                   # the far flame wing, raised
        w = POSE.get("wing_far", (0, 0))                    # a walk frame: degrees the wing swings back, and opens
        fan(p, "wing_far", (38, 31), lambda t: 22 + 4 * (1 - abs(2 * t - 1)), 205 - w[0] - w[1], 285 - w[0], 5, AMBER, scallop=0.22)
    body = [(13, 45), (16, 37), (26, 32), (38, 30), (46, 33), (49, 40), (46, 48), (36, 52), (24, 53), (16, 50)]
    p.part("body", Pix.m_blob(body), SUNGOLD, lo=1.5, hi=6.6, r=5, top=0.6)
    spine = [(15, 41), (26, 37), (38, 35), (47, 37)]
    p.shade(Pix.m_poly(K.spline(spine) + [(52, 42), (50, 56), (12, 56), (11, 44)]), -1.0, on=["body"])
    p.paint(Pix.m_poly([(15, 49.5), (26, 51), (38, 50), (47, 46), (48, 56), (14, 56)]), WHITEGOLD, d=1.0, on=["body"])
    p.scales(["body", "tail"], gap=3, seed=6)
    # the sail along the backbone (it stands up: on the screen it leans up and back along the diagonal)
    lean = (-0.5, -0.87)
    if sail_kind == "full":
        base = [(18, 40), (22, 38.5), (26, 37.3), (30, 36.3), (34, 35.6), (38, 35.1), (42, 35.3), (46, 36.5)]
        sail(p, "sail", base, [6, 12, 17, 20, 21, 19, 14, 7], lean, AMBER)
    elif sail_kind == "lobes":
        for i, (b0, hs) in enumerate((((18, 40), (5, 10, 11, 6)), ((27, 37), (7, 14, 15, 8)), ((37, 35.2), (6, 11, 11, 5)))):
            base = [(b0[0] + k * 2.7, b0[1] - k * 0.55) for k in range(4)]
            sail(p, f"sail{i}", base, hs, lean, AMBER, scallop=1.2)
    # the wings
    if wings == "folded":
        wg = [(22, 41), (30, 38), (40, 37), (46, 40), (42, 45), (32, 48), (23, 47)]
        p.part("wing", Pix.m_blob(wg), SUNGOLD_D, lo=2, hi=6.5, r=3, sep="all")
        for q in ([(45, 40), (36, 39.5), (26, 41.5)], [(45, 40), (36, 42.5), (27, 45)], [(45, 40), (38, 45), (31, 47.5)]):
            p.stroke(q, -2, on=["wing"])
    else:                                                   # the near flame wing, raised over the back
        w = POSE.get("wing_near", (0, 0))
        fan(p, "wing_near", (36, 40), lambda t: 24 + 4 * (1 - abs(2 * t - 1)), 170 + w[0], 250 + w[0] + w[1], 5, AMBER, scallop=0.22)
        p.part("arm", Pix.m_tube(posed("arm", [(40, 41), (33, 36), (24, 30), (15, 28)]), (4, 1.6)), SUNGOLD, lo=2, hi=6, r=1)
    # near legs
    p.part("hind_near", Pix.m_tube(posed("hind_near", [(22, 49), (19, 55), (22, 60)]), (6, 3.6)), SUNGOLD, lo=1.5, hi=6, r=2)
    p.part("fore_near", Pix.m_tube(posed("fore_near", [(42, 48), (41, 55), (45, 60)]), (5.6, 3.6)), SUNGOLD, lo=1.5, hi=6, r=2)
    for nm, x, y in (("hind_near", 22, 61), ("fore_near", 45, 61)):
        x, y = foot(nm, x, y)
        p.colour([(x - 1, y), (x + 1, y), (x + 3, y)], WHITEGOLD[6])
    # neck, the disc frill if any, horns and the blunt head
    p.part("neck", Pix.m_tube([(45, 39), (51, 37), (55, 40)], (10, 8)), SUNGOLD, lo=1.5, hi=6.5, r=3, sep="dr")
    p.scales(["neck"], gap=3, seed=8)
    c = (54, 41)
    if disc:
        fan(p, "disc", c, disc, 80, 300, 9 if disc > 9 else 7, AMBER, scallop=0.2)
        p.shade(Pix.m_ell(c[0], c[1], disc * 0.55, disc * 0.55), 1.0, on=["disc"])
    else:
        horn(p, "horn_far", [(55, 36), (53, 31), (49, 27)], (5.0, 1.6), WHITEGOLD, lo=3)
        horn(p, "horn_near", [(52, 40), (48, 37), (44, 32)], (5.0, 1.6), WHITEGOLD, lo=3)
    # a boss's head: a hard wedge with a heavy bone brow, a slit eye under it, a jaw line with teeth, cheek spikes
    horn(p, "cheek_a", [(53, 46), (50, 49.6), (47.6, 51)], (3.6, 1.0), WHITEGOLD, lo=3)
    head = [(50.6, 38.6), (55, 35), (60.6, 36.6), (62.4, 41), (62.4, 46), (60.4, 50.4), (55, 49), (51, 44.6)]
    p.part("head", Pix.m_poly(head), SUNGOLD, lo=1.2, hi=6.4, r=2, top=0.3)
    p.part("brow", Pix.m_tube([(52.6, 39), (57, 39.6), (61.4, 42.6)], (3.2, 2.2)), WHITEGOLD, lo=3, hi=7, r=1, sep="dr")
    horn(p, "brow_spike", [(53, 38.6), (50, 35.6), (48.6, 32.6)], (3.2, 1.0), WHITEGOLD, lo=3)
    horn(p, "nose_horn", [(60.8, 40.6), (61.6, 37.6), (61, 35)], (2.8, 0.9), WHITEGOLD, lo=3)
    p.stroke([(54, 47), (58, 47.6), (62, 46)], -3, on=["head"])               # the mouth
    p.colour([(57, 48), (59, 48), (61, 47)], WHITEGOLD[7])                    # teeth
    p.stroke([(52, 44), (54, 46)], -1.6, on=["head"])                         # the cheek plate
    p.set([(61, 44)], SUNGOLD_D, 0)                                 # the nostril
    p.colour([(57, 42), (58, 43)], (30, 8, 2))
    p.colour([(57, 43)], (255, 70, 20))                                       # a slit eye under the brow
    p.colour([(56, 43), (58, 44)], (60, 16, 4))
    return p


CREATURES = {
    "aurochs": {"A": lambda: aurochs(),
                "B": lambda: aurochs(horns="lyre", crown=None, spikes=5, saddle=False),
                "C": lambda: aurochs(horns="forward", crown="fan", spikes=3, mask=True)},
    "wether": {"A": lambda: wether(), "B": lambda: wether("wide", "ground"), "C": lambda: wether("back", "mantle")},
    "wyrmling": {"A": lambda: wyrmling(), "B": lambda: wyrmling("double", "high"), "C": lambda: wyrmling("quills", "drag", flat=True)},
    "sunscale": {"A": lambda: sunscale(), "B": lambda: sunscale(None, disc=11, wings="raised"),
                 "C": lambda: sunscale("lobes", disc=7, tailfan=True)},
}


def preview(name, letters=None):
    from PIL import Image
    out = ROOT / ".local" / "review" / "hl9" / "fable" / "work"
    out.mkdir(parents=True, exist_ok=True)
    ls = letters or sorted(CREATURES[name])
    Z = 6
    im = Image.new("RGBA", (len(ls) * 2 * 64 * Z, 64 * Z + 70), (150, 150, 150, 255))
    for i, l in enumerate(ls):
        p = CREATURES[name][l]()
        e, s = p.render("E"), p.render("S")
        im.alpha_composite(K.big(s, Z), (i * 2 * 64 * Z, 0))
        im.alpha_composite(K.big(e, Z), (i * 2 * 64 * Z + 64 * Z, 0))
        im.alpha_composite(s, (i * 2 * 64 * Z + 100, 64 * Z + 3))
        im.alpha_composite(e, (i * 2 * 64 * Z + 64 * Z + 100, 64 * Z + 3))
        print(name, l, "box", p.box, "CLIPPED" if p.clipped else "")
    im.convert("RGB").save(out / f"{name}.png")
    print(out / f"{name}.png")


if __name__ == "__main__":
    preview(sys.argv[1], sys.argv[2:] or None)
