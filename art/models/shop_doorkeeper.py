"""The Doorkeeper (Spire Shop house staff, base look), built on art/models/humanoid.py. Every part is ours.

Identity (art/OUTFIT_RULES.md step 1):
  Silhouette: a tall porter: a long livery coat to the knee, a round flat-topped cap, a staff of office taller than
              he is with a small lantern at its top, a big guest book held under the other arm.
  Colours:    deep green livery, brass buttons, badge and lantern, a cream sash and gloves; black boots; grey hair.
  Details:    a brass front edge and hem on the coat, brass epaulettes, a cream sash at the waist, a brass cap badge
              and band, a red guest book with a brass edge, a lit lantern.
"""
from __future__ import annotations

import math
import os

from mathutils import Euler, Vector

import humanoid as H

NAME = "shop_doorkeeper"
WALK_FRAMES = 8
PALETTE = "shop_doorkeeper"
REFERENCE = "outfit_128.png"
PROJECTION = "oblique"
CANVAS_OFFSET = H.CANVAS_OFFSET
SIGNATURE = ["coat", "gilt"]
HEAD_PARTS = ["skin", "hair", "strand", "eye", "brow", "nose", "hat"]
LEG_PARTS = ["leg_a", "leg_b", "boot_a", "boot_b"]
CHECK = {"size": (0.85, 1.9), "head": 0.08, "legs_side": 0.02, "legs_updown": 0.02, "eye": 1}   # the staff of office stands taller than he does
PERSON_CHECK = {"motion_report_only": True}

PARTS = H.PARTS + ["coat", "gilt", "linen", "hat", "wood", "book", "flame"]
PIXEL_RULES = H.pixel_rules(
    weight={"gilt": 2.6, "linen": 2.2, "wood": 2.6, "book": 2.0, "flame": 4.0, "hat": 1.6},
    thin={"gilt": 2, "wood": 2},
    soft=[["coat", "torso"], ["coat", "gilt"]],
    texture={"coat": [0.35, 0.15]},
    selout=["coat"],
    no_outline=["flame"],
)

SPEC = H.spec(torso_r=(0.098, 0.146, 0.190), arm_r=0.044, leg_r=0.048, shoulder_y=0.156, boot_h=0.150, boot_r=0.056,
              strands=(-1.2, -0.2, 0.9))


def build(model_cls, facing):
    m = H.build(model_cls, facing, SPEC, PARTS)
    m.ellipsoid("nape", "hair", radii=(0.050, 0.086, 0.056), segments=12, rings=6)
    m.frustum("skirt", "coat", top_ratio=0.62, segments=18)
    m.frustum("hem", "gilt", top_ratio=1.0, segments=18)
    m.box("edge", "gilt", size=(0.022, 0.030, 0.560))
    m.frustum("collar", "coat", top_ratio=1.15, segments=14)
    m.frustum("sash", "linen", top_ratio=1.0, segments=18)
    for k in ("l", "r"):
        m.ellipsoid(f"epaulette_{k}", "gilt", radii=(0.060, 0.062, 0.028), segments=12, rings=6)
        m.frustum(f"glove_{k}", "linen", top_ratio=1.3, segments=12)
    m.frustum("capband", "gilt", top_ratio=1.0, segments=18)
    m.frustum("cap", "hat", top_ratio=1.08, segments=18)
    m.ellipsoid("peak", "hat", radii=(0.070, 0.085, 0.014), segments=12, rings=6)
    m.ellipsoid("badge", "gilt", radii=(0.020, 0.030, 0.030), segments=8, rings=6)
    m.capsule("pole", "wood")
    m.ellipsoid("lamp", "gilt", radii=(0.050, 0.050, 0.060), segments=10, rings=8)
    m.ellipsoid("light", "flame", radii=(0.030, 0.030, 0.038), segments=8, rings=6)
    m.ellipsoid("lampcap", "gilt", radii=(0.034, 0.034, 0.018), segments=8, rings=6)
    m.box("guestbook", "book", size=(0.150, 0.050, 0.200))
    m.box("bookedge", "gilt", size=(0.156, 0.056, 0.026))
    return m


def _staff_hand(sh, a, walking):
    return sh + Vector((0.150, -0.030, -0.120)) + (Vector((0.03 * math.sin(a), 0, 0)) if walking else Vector())


def _book_hand(sh, a, walking):
    return sh + Vector((0.040, 0.020, -0.280))


def pose(m, t):
    p = H.pose(m, t, hands={"r": _staff_hand, "l": _book_hand})
    up, head = p["up"], p["head"]
    m.objects["nape"].location = head + Vector((-0.085, 0, -0.030))
    H.frustum(m, "skirt", Vector((-0.012, 0, 0.250)) + up, (0.176, 0.206), 0.330)
    H.frustum(m, "hem", Vector((-0.012, 0, 0.242)) + up, (0.182, 0.212), 0.030)
    m.objects["edge"].location = Vector((0.118, 0, 0.590)) + up
    H.frustum(m, "collar", Vector((-0.012, 0, 0.840)) + up, (0.078, 0.104), 0.060)
    H.frustum(m, "sash", Vector((-0.012, 0, 0.560)) + up, (0.150, 0.180), 0.050)
    for sign, k in ((1, "l"), (-1, "r")):
        m.objects[f"epaulette_{k}"].location = p[f"shoulder_{k}"] + Vector((0.0, 0.020 * sign, 0.040))
        m.objects[f"glove_{k}"].scale = (0.001, 0.001, 0.001)       # the cream cuffs are the model's own
    cap = p["cap"]
    H.frustum(m, "capband", cap + Vector((-0.010, 0, 0.012)), (0.100, 0.100), 0.030)
    H.frustum(m, "cap", cap + Vector((-0.010, 0, 0.040)), (0.098, 0.098), 0.085)
    m.objects["badge"].location = cap + Vector((0.092, 0, 0.066))
    m.objects["peak"].location = cap + Vector((0.110, 0, 0.022))
    hand = p["hand_r"]
    foot = Vector((hand.x + 0.010, hand.y, 0.0))
    top = Vector((hand.x, hand.y, 1.080)) + up * 0.5
    m.put_segment("pole", foot, top, 0.017, 0.015)
    m.objects["lamp"].location = top + Vector((0, 0, 0.050))
    m.objects["light"].location = top + Vector((0.012, 0, 0.050))
    m.objects["lampcap"].location = top + Vector((0, 0, 0.112))
    if os.environ.get("DOORKEEPER_NO_STAFF"):                    # facing east an upright staff falls on the line of his own body
        for name in ("pole", "lamp", "light", "lampcap"):       # (height runs up and left), so the east staff is drawn by hand
            m.objects[name].scale = (0.001, 0.001, 0.001)
    lh = p["hand_l"]
    for name, dz in (("guestbook", 0.060), ("bookedge", -0.030)):
        o = m.objects[name]
        o.rotation_mode = "XYZ"
        o.rotation_euler = Euler((0.0, 0.20, 0.0))
        o.location = lh + Vector((0.030, 0.040, dz))


def assign_depth_parts(m, depth_of):
    return None
