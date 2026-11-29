"""House cat (the first custom house set, art/HOUSE_SET.md): wanders the rooms of the grand estate and the manor.
A four-legged creature built on art/models/quadruped.py (from the Ridge Cat, much smaller and at home).

Identity (art/QUADRUPED_RULES.md step 1):
  Coat:      ginger tabby: warm orange with darker stripes over the back, a white chest, muzzle and paws (Tibia's cat
             is plain).
  Signature: a short blue collar with a round gold bell under the chin, and the tail held straight up with a curl at
             the tip; both show from every direction (rule 8).
  Attitude:  unhurried: head a little up, short soft steps, tail up: a cat at home, not a hunter.

Detail (art/DETAIL_RULES.md, refinement pass 2026-11-28): (1) a cat: round head, short muzzle with whisker pads, small
set-in green eyes, upright ears with pink insides, a long ringed tail, white bib and paws; (4) a mouth line under the
muzzle; (5) marks in three sizes: back stripes and tail rings (big), the white bib (medium), the forehead "M" (small);
(6) a house cat stands about a third of a wolf's height, its tail as long as its body; (7) the collar is the rim.
Look-alike: Tibia's cat; ours is a ginger tabby with a belled collar and the tail-up walk.
"""
from __future__ import annotations

from mathutils import Vector

import quadruped as Q

NAME = "house_cat"
WALK_FRAMES = 8
PALETTE = "house_cat"
HEIGHT_SHEAR = 0.30
LEAN = 10.0
REFERENCE = None
SIZE = 1.35                    # refined 2026-11-28: the first pass was too small to read (a cat is about two thirds of a wolf)
GROUND_STRETCH = 1.25
AUTO_PLACE = (1, 1)
SIGNATURE = ["collar"]           # the bell is a detail under the chin; the collar shows from every side
CHECK = {"eye": 1}

PARTS = Q.PARTS + ["stripe", "pad", "collar", "bell", "bib", "ring", "mark", "line", "earin"]
PIXEL_RULES = Q.pixel_rules(
    weight={"stripe": 2.2, "pad": 1.6, "collar": 3.5, "bell": 5.0, "bib": 2.0, "eye": 9.0, "ring": 2.4, "mark": 3.0, "line": 3.0, "earin": 2.5},
    thin={"stripe": 2, "collar": 2, "bell": 2, "eye": 2, "ring": 2, "mark": 2, "line": 2, "earin": 2},
    soft=[["body", "stripe", "belly", "bib"], ["head", "pad", "eye", "mark", "line"], ["tail_base", "tail_tip", "ring"], ["ear", "earin"]],
    texture={"body": [0.7, 0.2], "head": [0.5, 0.12]},
    selout=["body"],
)

SPEC = Q.spec(
    hip=(-0.100, 0.250), hip_r=(0.100, 0.076, 0.068),
    chest=(0.040, 0.262), chest_r=(0.100, 0.080, 0.080),
    belly_r=(0.140, 0.060, 0.038), belly_drop=0.040,
    head=(0.190, 0.300), head_r=(0.092, 0.090, 0.082),              # round head, a little up
    snout_tip=(0.290, 0.282), snout_r=(0.040, 0.034), snout_blunt=True,
    nose_r=(0.013, 0.014, 0.011),
    eye=(0.050, 0.044, 0.028), eye_r=0.011,
    ear_root=(-0.010, 0.050, 0.056), ear_tip=(-0.012, 0.060, 0.120), ear_r=0.030,
    front_x=0.070, hind_x=-0.125, leg_top_z=0.222,
    front_y=0.058, hind_y=0.056, front_feet_y=0.080, hind_feet_y=0.078,
    upper=0.120, lower=0.112, leg_r=0.024, paw_r=(0.030, 0.024, 0.014),
    shoulder_r=(0.050, 0.032, 0.060), haunch_r=(0.056, 0.034, 0.066),
    stride=0.090, lift=0.040, bob=0.005, nod=0.004,
    tail_len=0.300, tail_r=(0.024, 0.018), tail_raise=1.35, tail_curl=0.30, tail_split=0.82,   # straight up, curled tip
)
STRIPES = [(0.08, 0.0), (0.03, 0.0), (-0.02, 0.0), (-0.07, 0.0), (-0.12, 0.0)]
RINGS = 4


def build(model_cls, facing):
    m = Q.build(model_cls, facing, SPEC, PARTS)
    for i in range(len(STRIPES)):
        m.ellipsoid(f"stripe{i}", "stripe", radii=(0.012, 0.070, 0.012), segments=8, rings=5)
    for k in ("l", "r"):
        m.ellipsoid(f"pad_{k}", "pad", radii=(0.020, 0.018, 0.016), segments=8, rings=6)
    m.ellipsoid("collar", "collar", radii=(0.050, 0.086, 0.030), segments=14, rings=6)
    m.ellipsoid("bell", "bell", radii=(0.022, 0.022, 0.022), segments=10, rings=8)
    m.ellipsoid("bib", "bib", radii=(0.040, 0.050, 0.050), segments=10, rings=8)
    for i in range(RINGS):
        m.ellipsoid(f"ring{i}", "ring", radii=(0.016, 0.026, 0.026), segments=10, rings=6)
    for k in ("l", "r"):
        m.capsule(f"mark_{k}", "mark", segments=6)
        m.cone(f"earin_{k}", "earin", segments=5)
    m.capsule("line", "line", segments=6)
    return m


def pose(m, t):
    p = Q.pose(m, t)
    chest, hip, head, tip = p["chest"], p["hip"], p["head"], p["snout_tip"]
    s = SPEC
    mid = (chest + hip) / 2
    for i, (x, y) in enumerate(STRIPES):
        m.objects[f"stripe{i}"].location = mid + Vector((x, y, s["chest_r"][2] * 0.95 - abs(x) * 0.10))
    for sign, k in ((1, "l"), (-1, "r")):
        m.objects[f"pad_{k}"].location = tip + Vector((-0.018, 0.020 * sign, -0.006))
    neck = chest + (head - chest) * 0.55
    m.objects["collar"].location = neck + Vector((0, 0, 0.022))
    m.objects["bell"].location = neck + Vector((0.050, 0, -0.030))
    m.objects["bib"].location = chest + Vector((0.060, 0, -0.010))
    pts = m.objects["tail_a"].data.splines[0].points            # tail rings, as on the Ridge Cat
    n = len(pts)
    for i in range(RINGS):
        co = pts[int(n * (0.30 + 0.15 * i))].co
        m.objects[f"ring{i}"].location = Vector((co[0], co[1], co[2] + 0.004))
    for sign, k in ((1, "l"), (-1, "r")):                         # the forehead "M" and the pink inside of each ear
        m.put_segment(f"mark_{k}", head + Vector((0.040, 0.004 * sign, s["head_r"][2] * 0.85)),
                      head + Vector((0.000, 0.028 * sign, s["head_r"][2] * 0.95)), 0.007)
        r1 = s["ear_tip"]
        ear = head + Vector((r1[0] + 0.006, r1[1] * sign * 0.9, r1[2] * 0.75))
        m.put_segment(f"earin_{k}", ear - Vector((0, 0, 0.030)), ear + Vector((0, 0, 0.020)), 0.014, 0.0)
    m.put_segment("line", tip + Vector((-0.010, 0.014, -0.022)), tip + Vector((-0.010, -0.014, -0.022)), 0.006)


def assign_depth_parts(m, depth_of):
    Q.assign_depth_parts(m, depth_of)
