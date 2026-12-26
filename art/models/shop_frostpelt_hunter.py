"""The Frostpelt Hunter (Spire Shop outfit, base look), built on art/models/humanoid.py. Every part is ours.

Identity (art/OUTFIT_RULES.md step 1):
  Silhouette: bulky at the top: a white pelt hanging down the back to the knee, a thick fur ruff and shoulder cape, a hide coat with a deep fur hem, fur-topped
              boots, and a bone-headed spear carried ahead, slanting up the way he faces.
  Colours:    layered white furs with blue-grey shadow from collar to hem; brown only on belt and boots; a grey flint spear head; one red cord under the spear head. Dark hair.
  Details:    fur ruff, fur shoulder cape, fur hem, fur cuffs and boot tops, bone toggles down the coat front, a belt
              with a bone buckle, a braid, the red cord.
"""
from __future__ import annotations

import math

from mathutils import Euler, Vector

import humanoid as H

NAME = "shop_frostpelt_hunter"
WALK_FRAMES = 8
PALETTE = "shop_frostpelt_hunter"
REFERENCE = "outfit_128.png"
PROJECTION = "oblique"
CANVAS_OFFSET = H.CANVAS_OFFSET
SIGNATURE = ["fur", "antler"]
HEAD_PARTS = ["skin", "hair", "strand", "eye", "brow", "nose", "hoodfur", "antler"]
LEG_PARTS = ["leg_a", "leg_b", "boot_a", "boot_b"]
CHECK = {"size": (0.85, 1.6), "head": 0.08, "legs_side": 0.02, "legs_updown": 0.02, "eye": 1}   # the great pelt hangs over the legs from behind, as a cloak does
PERSON_CHECK = {"motion_report_only": True}

PARTS = H.PARTS + ["fur", "hide", "bone", "wood", "cord", "hoodfur", "antler", "mark"]
PIXEL_RULES = H.pixel_rules(
    weight={"bone": 3.0, "wood": 3.0, "cord": 4.0, "fur": 1.6, "antler": 4.0, "mark": 1.4},
    thin={"bone": 2, "wood": 2, "cord": 2, "antler": 2},
    soft=[["wood", "bone"]],
    texture={"hide": [0.60, 0.40], "fur": [0.60, 0.40], "torso": [0.60, 0.40], "arm_a": [0.55, 0.35], "arm_b": [0.55, 0.35]},
    fur=["fur", "cuff"],
    selout=[],
)

SPEC = H.spec(torso_r=(0.104, 0.156, 0.186), arm_r=0.052, leg_r=0.050, shoulder_y=0.164, boot_r=0.064, boot_h=0.16,
              strands=(-1.2, -0.2, 0.9))


def build(model_cls, facing):
    m = H.build(model_cls, facing, SPEC, PARTS)
    m.ellipsoid("fringe", "hair", radii=(0.036, 0.085, 0.024), segments=12, rings=6)
    m.ellipsoid("nape", "hair", radii=(0.052, 0.092, 0.064), segments=12, rings=6)
    m.capsule("braid", "hair")
    m.ellipsoid("ruff", "fur", radii=(0.150, 0.200, 0.078), segments=16, rings=8)
    m.ellipsoid("cape", "fur", radii=(0.120, 0.200, 0.060), segments=16, rings=8)
    m.ellipsoid("pelt", "fur", radii=(0.150, 0.280, 0.310), segments=18, rings=12)      # addon 2: the great white pelt
    m.ellipsoid("peltmark", "mark", radii=(0.070, 0.100, 0.250), segments=12, rings=10)
    m.ellipsoid("hood", "hoodfur", radii=(0.130, 0.134, 0.118), segments=18, rings=10)   # addon 1: the antlered fur hood
    for k in ("f", "b"):
        m.tube(f"beam_{k}", "antler", points=3)
        m.capsule(f"tine1_{k}", "antler")
        m.capsule(f"tine2_{k}", "antler")
    m.frustum("skirt", "hide", top_ratio=0.66, segments=18)
    m.frustum("hem", "fur", top_ratio=0.94, segments=18)
    for i in range(3):
        m.ellipsoid(f"toggle{i}", "bone", radii=(0.014, 0.030, 0.014), segments=8, rings=6)
    for k in ("l", "r"):
        m.frustum(f"furcuff_{k}", "fur", top_ratio=1.0, segments=12)
        m.frustum(f"furtop_{k}", "fur", top_ratio=1.0, segments=12)
    m.capsule("shaft", "wood")
    m.cone("spearhead", "bone", segments=8)
    m.ellipsoid("cord", "cord", radii=(0.026, 0.026, 0.030), segments=8, rings=6)
    m.capsule("tail", "cord")
    return m


def _spear_hand(sh, a, walking):
    return sh + Vector((0.135, -0.010, -0.150)) + (Vector((0.03 * math.sin(a), 0, 0.01 * abs(math.sin(a)))) if walking else Vector())


def pose(m, t):
    p = H.pose(m, t, hands={"r": _spear_hand})
    up, head, a, walking = p["up"], p["head"], p["a"], p["walking"]
    al = p["lagged"]
    m.objects["fringe"].location = head + Vector((0.050, 0, 0.116))
    m.objects["nape"].location = head + Vector((-0.085, 0, -0.030))
    sw = 0.03 * math.sin(al) if walking else 0.0
    m.put_segment("braid", head + Vector((-0.125, -0.02, -0.060)), head + Vector((-0.215, -0.03 + sw, -0.330)), 0.030, 0.018)
    m.objects["pelt"].location = Vector((-0.215, 0, 0.640)) + up
    m.objects["peltmark"].location = Vector((-0.330, 0, 0.640)) + up
    m.objects["hood"].location = p["cap"] + Vector((-0.048, 0, 0.000))
    m.objects["fringe"].scale = (0.001, 0.001, 0.001)
    for k, lean, side in (("f", 0.45, 0.09), ("b", -0.75, -0.09)):       # one antler leans forward, one back, so both show
        base = head + Vector((-0.050 + 0.030 * lean, side, 0.105))
        mid = base + Vector((0.070 * lean - 0.02, side * 0.5, 0.170))
        tip = mid + Vector((-0.030 * lean - 0.02, side * 0.3, 0.170))
        m.set_tube(f"beam_{k}", [tuple(base), tuple(mid), tuple(tip)], [0.036, 0.030, 0.018])
        m.put_segment(f"tine1_{k}", mid, mid + Vector((0.150 * (1 if lean > 0 else -1), 0, 0.070)), 0.026, 0.012)
        m.put_segment(f"tine2_{k}", mid + (tip - mid) * 0.55, mid + (tip - mid) * 0.55 + Vector((-0.120 * (1 if lean > 0 else -1), 0, 0.060)), 0.022, 0.010)
    m.objects["ruff"].location = Vector((0.0, 0, 0.858)) + up
    m.objects["cape"].location = Vector((-0.030, 0, 0.815)) + up
    H.frustum(m, "skirt", Vector((-0.006, 0, 0.410)) + up, (0.160, 0.190), 0.180)
    H.frustum(m, "hem", Vector((-0.006, 0, 0.385)) + up, (0.178, 0.206), 0.060)
    for i in range(3):
        m.objects[f"toggle{i}"].location = Vector((0.118 + 0.014 * i, 0, 0.690 - 0.075 * i)) + up
        m.objects[f"toggle{i}"].scale = (0.001, 0.001, 0.001)
    for sign, k in ((1, "l"), (-1, "r")):
        d = p[f"arm_dir_{k}"]
        c = m.objects[f"furcuff_{k}"]
        c.location = p[f"hand_{k}"] - d * 0.085
        c.rotation_mode = "QUATERNION"
        c.rotation_quaternion = d.to_track_quat("Z", "Y")
        c.scale = (0.064, 0.064, 0.050)
        H.frustum(m, f"furtop_{k}", p[f"ankle_{k}"] + Vector((0, 0, SPEC["boot_h"] - 0.030)), (0.076, 0.076), 0.060)
    hand = p["hand_r"]
    fwd = Vector((1.0, 0.05, 0.36)).normalized()      # carried ahead, point up, the way he faces
    m.put_segment("shaft", hand - fwd * 0.300, hand + fwd * 0.330, 0.017)
    m.put_segment("spearhead", hand + fwd * 0.330, hand + fwd * 0.560, 0.044)
    m.objects["cord"].location = hand + fwd * 0.310
    m.put_segment("tail", hand + fwd * 0.305, hand + fwd * 0.305 + Vector((-0.02, 0, -0.11)), 0.014, 0.008)


def assign_depth_parts(m, depth_of):
    return None
