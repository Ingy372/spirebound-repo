"""The Starweaver (Spire Shop outfit, base look), built on art/models/humanoid.py. Every part is ours.

Identity (art/OUTFIT_RULES.md step 1):
  Silhouette: a tall pointed hat with a wide brim and a star at its tip, a robe to the ground with wide sleeves, moon-pale hair falling to the waist behind, and a small star
              shining over the raised hand.
  Colours:    midnight blue robe, silver trim, moon-pale hair; white stars.
  Details:    silver hem, silver sash with a clasp, silver cuffs, a silver collar piece, constellations stitched on
              the skirt and sleeve (put in by hand), the four-pointed hand star.
"""
from __future__ import annotations

import math

from mathutils import Vector

import humanoid as H

NAME = "shop_starweaver"
WALK_FRAMES = 8
PALETTE = "shop_starweaver"
REFERENCE = "outfit_136.png"
PROJECTION = "oblique"
CANVAS_OFFSET = H.CANVAS_OFFSET
SIGNATURE = ["robe", "trim"]
HEAD_PARTS = ["skin", "hair", "strand", "eye", "brow", "nose"]
LEG_PARTS = ["boot_a", "boot_b", "sole"]
CHECK = {"size": (0.85, 1.45), "head": 0.08, "legs_side": 0.0, "legs_updown": 0.0, "eye": 1}
PERSON_CHECK = {"motion_report_only": True}

PARTS = H.PARTS + ["robe", "trim", "star", "glow"]
PIXEL_RULES = H.pixel_rules(
    weight={"trim": 2.6, "star": 6.0, "glow": 4.0},
    thin={"trim": 2, "star": 2, "glow": 2},
    soft=[["robe", "trim", "torso"]],
    texture={"robe": [0.4, 0.22]},
    selout=["robe"],
    no_outline=["star", "glow"],
)

SPEC = H.spec(robe=("robe", "trim", 0.112), torso_r=(0.094, 0.142, 0.182), arm_r=0.058, leg_r=0.044, strands=(-1.3, -0.3, 0.8))


# the constellation stitched down the near side of the skirt (forward, side, height)
STITCHED = ((0.050, -0.150, 0.470), (-0.020, -0.165, 0.380), (0.070, -0.170, 0.300), (0.000, -0.175, 0.210), (0.090, -0.165, 0.150))


def build(model_cls, facing):
    m = H.build(model_cls, facing, SPEC, PARTS)
    m.ellipsoid("fringe", "hair", radii=(0.034, 0.084, 0.024), segments=12, rings=6)
    m.ellipsoid("backhair", "hair", radii=(0.070, 0.112, 0.250), segments=14, rings=10)
    for k in ("l", "r"):
        m.ellipsoid(f"lock_{k}", "hair", radii=(0.040, 0.030, 0.120), segments=10, rings=8)
        m.frustum(f"bell_{k}", "robe", top_ratio=0.45, segments=12)
        m.frustum(f"band_{k}", "trim", top_ratio=0.94, segments=12)
    m.ellipsoid("brim", "robe", radii=(0.150, 0.170, 0.020), segments=18, rings=6)
    m.frustum("hatband", "trim", top_ratio=0.86, segments=16)
    m.cone("hat", "robe", segments=14)
    m.ellipsoid("hatstar", "star", radii=(0.024, 0.024, 0.024), segments=8, rings=6)
    m.ellipsoid("yoke", "trim", radii=(0.104, 0.156, 0.040), segments=14, rings=6)
    m.box("seam", "trim", size=(0.030, 0.060, 0.520))
    m.frustum("sash", "trim", top_ratio=1.0, segments=18)
    m.ellipsoid("star", "star", radii=(0.034, 0.034, 0.034), segments=8, rings=6)
    for i in range(len(STITCHED)):
        m.ellipsoid(f"stitch{i}", "glow", radii=(0.017, 0.017, 0.017), segments=8, rings=6)
    for i in range(4):
        m.capsule(f"ray{i}", "glow")
    return m


def _cast_hand(sh, a, walking):
    return sh + Vector((0.175, -0.050, -0.130 + (0.012 * math.sin(2 * a) if walking else 0.0)))


def pose(m, t):
    p = H.pose(m, t, hands={"r": _cast_hand})
    up, head, a, walking = p["up"], p["head"], p["a"], p["walking"]
    al = p["lagged"]
    m.objects["fringe"].location = head + Vector((0.050, 0, 0.114))
    m.objects["backhair"].location = head + Vector((-0.120, 0.04 * math.sin(al) if walking else 0.0, -0.190))
    m.objects["brim"].location = head + Vector((-0.105, 0, 0.060))
    m.objects["brim"].rotation_mode = "XYZ"
    m.objects["brim"].rotation_euler = (0.0, -0.55, 0.0)
    H.frustum(m, "hatband", head + Vector((-0.100, 0, 0.066)), (0.100, 0.104), 0.046, (0, -0.55, 0))
    tip = head + Vector((-0.235, 0, 0.250))
    m.put_segment("hat", head + Vector((-0.110, 0, 0.090)), tip, 0.098)
    m.objects["hatstar"].location = tip
    m.objects["yoke"].location = Vector((0.0, 0, 0.850)) + up
    m.objects["seam"].location = Vector((0.150, 0, 0.360)) + up
    H.frustum(m, "sash", Vector((0, 0, 0.560)) + up, (0.132, 0.176), 0.056)
    for sign, k in ((1, "l"), (-1, "r")):
        m.objects[f"lock_{k}"].location = head + Vector((0.010, 0.104 * sign, -0.070))
        d = p[f"arm_dir_{k}"]
        b = m.objects[f"bell_{k}"]
        b.location = p[f"hand_{k}"] - d * 0.020
        b.rotation_mode = "QUATERNION"
        b.rotation_quaternion = (-d).to_track_quat("Z", "Y")
        b.scale = (0.080, 0.080, 0.150)
        H.frustum(m, f"band_{k}", p[f"hand_{k}"] - d * 0.030, (0.001, 0.001), 0.001)
        g = m.objects[f"band_{k}"]
        g.rotation_mode = "QUATERNION"
        g.rotation_quaternion = (-d).to_track_quat("Z", "Y")
        g.scale = (0.088, 0.088, 0.034)
    for i, q in enumerate(STITCHED):
        m.objects[f"stitch{i}"].location = Vector(q) + up
    c = p["hand_r"] + Vector((0.030, 0.0, 0.105))
    m.objects["star"].location = c
    # the rays lie in the screen's plane facing east: up-and-down on the screen is (0.62, 0, 1), across it is +X
    for i, v in enumerate((Vector((0.62, 0, 1.0)), Vector((-0.62, 0, -1.0)), Vector((1, 0, 0)), Vector((-1, 0, 0)))):
        v = v.normalized()
        m.put_segment(f"ray{i}", c + v * 0.020, c + v * 0.090, 0.014, 0.004)


def assign_depth_parts(m, depth_of):
    return None
