"""The Gilded Duelist (Spire Shop outfit, base look), built on art/models/humanoid.py. Every part is ours.

Identity (art/OUTFIT_RULES.md step 1):
  Silhouette: slim: a long coat flaring to the knee, a rapier held out ahead with a round basket hilt, a tied queue
              of pale hair down the back, tall boots with wide tops.
  Colours:    deep teal coat, gold piping, cream linen (cravat, gauntlet gloves, breeches); black boots; pale hair.
  Details:    gold epaulettes, a cravat at the throat, gold front edge and hem on the coat, a black belt with a gold
              buckle, wide cream gauntlet cuffs, a gold basket hilt and pommel, a black ribbon on the queue.
"""
from __future__ import annotations

import math

from mathutils import Euler, Vector

import humanoid as H

NAME = "shop_gilded_duelist"
WALK_FRAMES = 8
PALETTE = "shop_gilded_duelist"
REFERENCE = "outfit_128.png"
PROJECTION = "oblique"
CANVAS_OFFSET = H.CANVAS_OFFSET
SIGNATURE = ["coat", "gilt"]
HEAD_PARTS = ["skin", "hair", "strand", "eye", "brow", "nose"]
LEG_PARTS = ["leg_a", "leg_b", "boot_a", "boot_b"]
CHECK = {"size": (0.85, 1.45), "head": 0.08, "legs_side": 0.04, "eye": 1}
PERSON_CHECK = {"motion_report_only": True}

PARTS = H.PARTS + ["coat", "gilt", "linen", "ribbon", "blade"]
PIXEL_RULES = H.pixel_rules(
    weight={"gilt": 2.6, "linen": 2.2, "blade": 3.0, "ribbon": 2.0},
    thin={"gilt": 2, "blade": 2, "ribbon": 2},
    soft=[["coat", "torso"], ["coat", "gilt"], ["blade", "gilt"]],
    texture={"coat": [0.35, 0.15]},
    selout=["coat"],
)

SPEC = H.spec(torso_r=(0.092, 0.138, 0.182), arm_r=0.042, leg_r=0.046, shoulder_y=0.150, boot_h=0.215, boot_r=0.056,
              strands=(-1.2, -0.2, 0.9))


def build(model_cls, facing):
    m = H.build(model_cls, facing, SPEC, PARTS)
    m.ellipsoid("fringe", "hair", radii=(0.036, 0.085, 0.024), segments=12, rings=6)
    m.ellipsoid("nape", "hair", radii=(0.050, 0.086, 0.056), segments=12, rings=6)
    m.capsule("queue", "hair")
    m.ellipsoid("bow", "ribbon", radii=(0.026, 0.060, 0.026), segments=10, rings=6)
    m.frustum("skirt", "coat", top_ratio=0.60, segments=18)
    m.frustum("hem", "gilt", top_ratio=1.0, segments=18)
    m.box("edge", "gilt", size=(0.022, 0.030, 0.520))
    m.frustum("collar", "coat", top_ratio=1.15, segments=14)
    m.ellipsoid("cravat", "linen", radii=(0.044, 0.060, 0.056), segments=10, rings=8)
    m.ellipsoid("epaulette_r", "gilt", radii=(0.064, 0.066, 0.030), segments=12, rings=6)
    for k in ("l", "r"):
        m.frustum(f"gauntlet_{k}", "linen", top_ratio=1.55, segments=12)
        m.frustum(f"boottop_{k}", "cuff", top_ratio=1.30, segments=12)
    m.capsule("blade", "blade")
    m.capsule("grip", "gilt")
    m.ellipsoid("basket", "gilt", radii=(0.046, 0.040, 0.046), segments=10, rings=8)
    m.ellipsoid("pommel", "gilt", radii=(0.018, 0.018, 0.018), segments=8, rings=6)
    return m


def _sword_hand(sh, a, walking):
    return sh + Vector((0.135, 0.012, -0.135)) + (Vector((0.05 * math.sin(a) - 0.04, 0, 0.01 * abs(math.sin(a)))) if walking else Vector())


def _hip_hand(sh, a, walking):
    return sh + Vector((-0.020, 0.030, -0.300))


def pose(m, t):
    p = H.pose(m, t, hands={"r": _sword_hand, "l": _hip_hand})
    up, head, a, walking = p["up"], p["head"], p["a"], p["walking"]
    al = p["lagged"]
    m.objects["fringe"].location = head + Vector((0.050, 0, 0.116))
    m.objects["nape"].location = head + Vector((-0.085, 0, -0.030))
    sw = 0.03 * math.sin(al) if walking else 0.0
    m.put_segment("queue", head + Vector((-0.125, -0.02, -0.060)), head + Vector((-0.230, -0.03 + sw, -0.400)), 0.036, 0.020)
    m.objects["bow"].location = head + Vector((-0.140, -0.02, -0.100))
    H.frustum(m, "skirt", Vector((-0.012, 0, 0.300)) + up, (0.170, 0.200), 0.275)
    H.frustum(m, "hem", Vector((-0.012, 0, 0.292)) + up, (0.176, 0.206), 0.030)
    m.objects["edge"].location = Vector((0.112, 0, 0.610)) + up
    H.frustum(m, "collar", Vector((-0.012, 0, 0.840)) + up, (0.074, 0.100), 0.060)
    m.objects["cravat"].location = Vector((0.086, 0, 0.810)) + up
    for sign, k in ((1, "l"), (-1, "r")):
        if k == "r":
            m.objects["epaulette_r"].location = p["shoulder_r"] + Vector((0.0, 0.020 * sign, 0.040))
        d = p[f"arm_dir_{k}"]
        g = m.objects[f"gauntlet_{k}"]
        g.location = p[f"hand_{k}"] - d * 0.040
        g.rotation_mode = "QUATERNION"
        g.rotation_quaternion = (-d).to_track_quat("Z", "Y")
        g.scale = (0.001, 0.001, 0.001)
        ankle = p[f"ankle_{k}"]
        H.frustum(m, f"boottop_{k}", ankle + Vector((0, 0, SPEC["boot_h"] - 0.035)), (0.060, 0.060), 0.060)
    hand = p["hand_r"]
    fwd = Vector((1.0, 0.10, 0.22)).normalized()
    m.put_segment("grip", hand - fwd * 0.050, hand + fwd * 0.050, 0.013)
    m.objects["pommel"].location = hand - fwd * 0.064
    m.objects["basket"].location = hand + fwd * 0.030
    m.put_segment("blade", hand + fwd * 0.060, hand + fwd * 0.470, 0.015, 0.007)


def assign_depth_parts(m, depth_of):
    return None
