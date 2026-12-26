"""The Snowman Suit (Spire Shop outfit, base look; the funny one), built on art/models/humanoid.py. Every part is ours.

Identity (art/OUTFIT_RULES.md step 1):
  Silhouette: three snowballs stacked, the lowest as wide as a barrel, with a black top hat on top, a carrot standing
              out in front of the face, a red scarf flying behind and two twig arms sticking out. Only boots show below.
  Colours:    snow white with blue shadow; black hat with a red band; orange carrot; red scarf; coal eyes and buttons.
  Details:    two coal eyes, three coal buttons, a hat band, the scarf's long tail, twig fingers.
"""
from __future__ import annotations

import math

from mathutils import Vector

import humanoid as H

NAME = "shop_snowman_suit"
WALK_FRAMES = 8
PALETTE = "shop_snowman_suit"
REFERENCE = "outfit_128.png"
PROJECTION = "oblique"
CANVAS_OFFSET = H.CANVAS_OFFSET
SIGNATURE = ["snow", "carrot"]
HEAD_PARTS = ["skin", "hair", "strand", "eye", "brow", "nose", "snowhead", "tophat", "carrot", "coal"]
LEG_PARTS = ["leg_a", "leg_b", "boot_a", "boot_b"]
CHECK = {"size": (0.85, 1.8), "head": 0.08, "legs_side": 0.0, "legs_updown": 0.0, "eye": 1}   # a snowman has no legs: only the boots show
PERSON_CHECK = {"motion_report_only": True}

PARTS = H.PARTS + ["snow", "snowhead", "coal", "carrot", "scarf", "tophat", "twig"]
PIXEL_RULES = H.pixel_rules(
    weight={"coal": 5.0, "carrot": 5.0, "scarf": 3.0, "tophat": 2.0, "twig": 4.0},
    thin={"coal": 2, "carrot": 2, "twig": 2, "scarf": 2},
    selout=[],
)

SPEC = H.spec(torso_r=(0.110, 0.160, 0.186), arm_r=0.026, leg_r=0.040, shoulder_y=0.190, boot_r=0.070, boot_h=0.11,
              strands=(-1.2, -0.2, 0.9))


def build(model_cls, facing):
    m = H.build(model_cls, facing, SPEC, PARTS)
    m.ellipsoid("ball_low", "snow", radii=(0.235, 0.245, 0.215), segments=22, rings=14)
    m.ellipsoid("ball_mid", "snow", radii=(0.172, 0.182, 0.158), segments=20, rings=12)
    m.ellipsoid("ball_head", "snowhead", radii=(0.140, 0.140, 0.130), segments=18, rings=12)
    for i in range(2):
        m.ellipsoid(f"eye{i}", "eye", radii=(0.032, 0.032, 0.034), segments=8, rings=6)
    for i in range(3):
        m.ellipsoid(f"button{i}", "coal", radii=(0.030, 0.030, 0.030), segments=8, rings=6)
    m.cone("carrot", "carrot", segments=8)
    m.frustum("hatbrim", "tophat", top_ratio=1.0, segments=18)
    m.frustum("hatcrown", "tophat", top_ratio=1.0, segments=18)
    m.frustum("hatband", "scarf", top_ratio=1.0, segments=18)
    m.frustum("scarf", "scarf", top_ratio=1.0, segments=18)
    m.tube("scarftail", "scarf", points=4)
    for k in ("l", "r"):
        m.capsule(f"twig1_{k}", "twig")
        m.capsule(f"twig2_{k}", "twig")
    return m


def _out(side):
    def hand(sh, a, walking):
        if side < 0:                                              # the far arm stays low against the body
            return sh + Vector((0.150, -0.040, -0.200))
        return sh + Vector((0.210, 0.010, -0.400 + (0.03 * math.sin(a) if walking else 0.0)))   # the near arm reaches forward, low
    return hand


def pose(m, t):
    p = H.pose(m, t, hands={"l": _out(1), "r": _out(-1)})
    up, head, a, walking = p["up"], p["head"], p["a"], p["walking"]
    wob = 0.012 * math.sin(2 * a) if walking else 0.0
    m.objects["ball_low"].location = Vector((0.0, 0, 0.370)) + up
    m.objects["ball_mid"].location = Vector((0.0, 0, 0.690 + wob)) + up
    m.objects["ball_head"].location = head + Vector((0.0, 0, 0.020 + wob))
    for i, s in enumerate((1, -1)):
        m.objects[f"eye{i}"].location = head + Vector((0.100, 0.080 * s, 0.050 + wob))
    for i in range(3):
        m.objects[f"button{i}"].location = Vector((0.158 - 0.010 * abs(i - 1), 0, 0.760 - 0.070 * i + wob)) + up
    m.put_segment("carrot", head + Vector((0.115, 0, 0.010 + wob)), head + Vector((0.310, 0, -0.005 + wob)), 0.042)
    top = head + Vector((-0.050, 0, 0.112 + wob))
    H.frustum(m, "hatbrim", top, (0.112, 0.112), 0.024)
    H.frustum(m, "hatband", top + Vector((0, 0, 0.026)), (0.078, 0.078), 0.034)
    H.frustum(m, "hatcrown", top + Vector((0, 0, 0.058)), (0.074, 0.074), 0.130)
    H.frustum(m, "scarf", Vector((0.0, 0, 0.860 + wob)) + up, (0.118, 0.118), 0.050)
    fl = 0.05 * math.sin(a) if walking else 0.0
    m.set_tube("scarftail", [tuple(Vector(q) + up) for q in ((-0.110, 0.05, 0.820), (-0.200, 0.08, 0.700 + fl), (-0.270, 0.06, 0.560 - fl), (-0.340, 0.08, 0.440 + fl))],
               [0.040, 0.048, 0.050, 0.042])
    for sign, k in ((1, "l"), (-1, "r")):
        h = p[f"hand_{k}"]
        m.put_segment(f"twig1_{k}", h, h + Vector((0.080, 0.010 * sign, 0.030)), 0.018, 0.010)
        m.put_segment(f"twig2_{k}", h, h + Vector((0.050, 0.010 * sign, -0.060)), 0.018, 0.010)


def assign_depth_parts(m, depth_of):
    return None
