"""The Ashen Knight (Spire Shop outfit, base look), built on art/models/humanoid.py. Every part is ours.

Identity (art/OUTFIT_RULES.md step 1):
  Silhouette: a horned helm; heavy: a long scorched cloak with a glowing hem trailing behind, one big layered shoulder plate each side, a greatsword held upright ahead of him with its blade
              standing over his head, armoured feet.
  Colours:    blackened plate with grey steel rims; seams and the sword's fuller glow like banked coals; ash-pale hair.
  Details:    glowing seams round the shoulder plates, waist, knees and wrists, a glowing crack down the breastplate,
              a gorget, a wide crossguard, a coal in the pommel.
"""
from __future__ import annotations

import math
import os

from mathutils import Euler, Vector

import humanoid as H

NAME = "shop_ashen_knight"
WALK_FRAMES = 8
PALETTE = "shop_ashen_knight"
REFERENCE = "outfit_128.png"
PROJECTION = "oblique"
CANVAS_OFFSET = H.CANVAS_OFFSET
SIGNATURE = ["plate", "coal"]
HEAD_PARTS = ["skin", "hair", "strand", "eye", "brow", "nose", "helm", "horn"]
LEG_PARTS = ["leg_a", "leg_b", "boot_a", "boot_b"]
CHECK = {"size": (0.85, 1.6), "head": 0.08, "legs_side": 0.04, "eye": 1}
PERSON_CHECK = {"motion_report_only": True}

PARTS = H.PARTS + ["plate", "rim", "coal", "blade", "cloak", "horn", "helm"]
PIXEL_RULES = H.pixel_rules(
    weight={"coal": 5.0, "rim": 2.0, "blade": 2.4, "plate": 1.4},
    thin={"coal": 2, "rim": 2},
    soft=[["blade", "rim"]],
    selout=["plate", "blade", "cloak"],
    texture={"cloak": [0.45, 0.25]},
    no_outline=["coal"],
)

SPEC = H.spec(torso_r=(0.112, 0.164, 0.190), arm_r=0.052, leg_r=0.056, shoulder_y=0.172, boot_r=0.062,
              strands=(-1.2, -0.2, 0.9),
              # The walk, night of 2026-12-26 (the lead: "stride about Tibia 131's, planted feet stay put"). Measured
              # beside Tibia's knight, never drawn over: its boots travel about 6 px and a standing boot drifts about
              # 1 px a frame, the step showing in how high the foot lifts. Ours travelled 9 px and slid 2.3 px a frame;
              # a first try at a tile-long step (16 px, 4 px a frame) was the wrong way. So: a short step, a high lift.
              # The standing frames do not use these.
              stride=0.085, lift=0.12)


def build(model_cls, facing):
    m = H.build(model_cls, facing, SPEC, PARTS)
    m.ellipsoid("fringe", "hair", radii=(0.036, 0.085, 0.024), segments=12, rings=6)
    m.ellipsoid("nape", "hair", radii=(0.050, 0.090, 0.060), segments=12, rings=6)
    m.ellipsoid("gorget", "rim", radii=(0.084, 0.118, 0.042), segments=14, rings=8)
    m.tube("crack", "coal", points=5)
    m.frustum("waist", "coal", top_ratio=1.0, segments=18)
    for k in ("l", "r"):
        m.ellipsoid(f"pauldron_{k}", "plate", radii=(0.104, 0.100, 0.076), segments=14, rings=8)
        m.ellipsoid(f"lame_{k}", "plate", radii=(0.082, 0.082, 0.060), segments=14, rings=8)
        m.frustum(f"seam_{k}", "coal", top_ratio=1.0, segments=14)
        m.ellipsoid(f"knee_{k}", "plate", radii=(0.052, 0.054, 0.050), segments=10, rings=6)
        m.frustum(f"kneeseam_{k}", "coal", top_ratio=1.0, segments=12)
        m.frustum(f"wrist_{k}", "coal", top_ratio=1.0, segments=10)
    m.box("cloak", "cloak", size=(0.030, 0.420, 0.600))
    m.box("cloakhem", "coal", size=(0.034, 0.428, 0.030))
    # Jay, 2026-12-26: "approve. i like the one with the closed helmet the best." The closed great helm he approved as a
    # hand drawing on the east frame is now part of the model, so every view and the walk wear it: one round helm over
    # the whole head, no horns, a ridge along the crown, and a slit down the face lit from within.
    m.ellipsoid("helm", "helm", radii=(0.150, 0.146, 0.158), segments=18, rings=12)
    m.ellipsoid("ridge", "plate", radii=(0.140, 0.014, 0.024), segments=12, rings=6)
    m.box("slit", "coal", size=(0.040, 0.026, 0.130))
    for k in ("l", "r"):
        m.cone(f"horn_{k}", "horn", segments=8)
    m.capsule("blade", "blade")
    m.capsule("fuller", "coal")
    m.capsule("guard", "rim")
    m.capsule("grip", "plate")
    m.ellipsoid("pommel", "coal", radii=(0.024, 0.024, 0.024), segments=8, rings=6)
    return m


UPRIGHT = Vector((1.0, 0.0, 0.50)).normalized()      # carried ahead, point up, the way he faces


def _sword_hand(sh, a, walking):
    return sh + Vector((0.120, -0.060, -0.150)) + (Vector((0.03 * math.sin(a), 0, 0.01 * abs(math.sin(a)))) if walking else Vector())


def _off_hand(sh, a, walking):
    return sh + Vector((0.050, -0.030, -0.300))


def pose(m, t):
    p = H.pose(m, t, hands={"r": _sword_hand, "l": _off_hand})
    up, head, a, walking = p["up"], p["head"], p["a"], p["walking"]
    m.objects["fringe"].location = head + Vector((0.050, 0, 0.116))
    m.objects["nape"].location = head + Vector((-0.085, 0, -0.030))
    m.objects["gorget"].location = Vector((0.010, 0, 0.862)) + up
    m.objects["helm"].location = head + Vector((0.0, 0, 0.010))
    m.objects["ridge"].location = head + Vector((-0.010, 0, 0.100))    # inside the helm: the ridge is drawn by hand per view
    m.objects["ridge"].scale = (0.001, 0.001, 0.001)
    m.objects["slit"].location = head + Vector((0.140, 0, -0.005))
    m.objects["nape"].scale = (0.001, 0.001, 0.001)
    m.objects["fringe"].scale = (0.001, 0.001, 0.001)
    for sign, k in ((1, "l"), (-1, "r")):
        m.put_segment(f"horn_{k}", head + Vector((-0.030, 0.020 * sign, 0.020)), head + Vector((-0.030, 0.021 * sign, 0.021)), 0.001)
    m.set_tube("crack", [tuple(Vector(q) + up) for q in ((0.118, -0.050, 0.800), (0.126, -0.020, 0.750), (0.124, -0.045, 0.700),
                                                        (0.120, -0.015, 0.650), (0.112, -0.040, 0.600))], [0.001] * 5)
    H.frustum(m, "waist", Vector((0, 0, 0.548)) + up, (0.122, 0.170), 0.030)
    for sign, k in ((1, "l"), (-1, "r")):
        sh = p[f"shoulder_{k}"]
        m.objects[f"pauldron_{k}"].location = sh + Vector((0.0, 0.030 * sign, 0.030))
        if k == "l":
            m.objects["pauldron_l"].scale = (0.066, 0.064, 0.048)
        m.objects[f"lame_{k}"].location = sh + Vector((0.0, 0.046 * sign, -0.050))
        m.objects[f"lame_{k}"].scale = (0.001, 0.001, 0.001)
        H.frustum(m, f"seam_{k}", sh + Vector((0.0, 0.034 * sign, -0.012)), (0.100, 0.096), 0.022)
        m.objects[f"knee_{k}"].location = p[f"knee_{k}"] + Vector((0.030, 0, 0.0))
        H.frustum(m, f"kneeseam_{k}", p[f"knee_{k}"] + Vector((0.006, 0, -0.060)), (0.001, 0.001), 0.001)
        d = p[f"arm_dir_{k}"]
        w = m.objects[f"wrist_{k}"]
        w.location = p[f"hand_{k}"] - d * 0.075
        w.rotation_mode = "QUATERNION"
        w.rotation_quaternion = d.to_track_quat("Z", "Y")
        w.scale = (0.001, 0.001, 0.001)
    for name, z in (("cloak", 0.560), ("cloakhem", 0.292)):
        o = m.objects[name]
        o.rotation_mode = "XYZ"
        o.rotation_euler = Euler((0.0, 0.36, 0.0))
        o.location = Vector((-0.215 - (0.095 if name == "cloakhem" else 0.0), 0, z)) + up
        if os.environ.get("ASHEN_NO_CLOAK"):                         # the body alone, for the views whose cloak is drawn by hand
            o.scale = (0.001, 0.001, 0.001)
    hand = p["hand_r"]
    fwd = UPRIGHT
    side = Vector((0.0, 1.0, 0.0))
    m.put_segment("grip", hand - fwd * 0.070, hand + fwd * 0.050, 0.016)
    m.objects["pommel"].location = hand - fwd * 0.085
    m.put_segment("guard", hand + fwd * 0.055 - Vector((-0.060, 0, 0.120)), hand + fwd * 0.055 + Vector((-0.060, 0, 0.120)), 0.020)
    m.put_segment("blade", hand + fwd * 0.075, hand + fwd * 0.520, 0.034, 0.016)
    m.put_segment("fuller", hand + fwd * 0.085 - side * 0.034, hand + fwd * 0.460 - side * 0.020, 0.012, 0.008)


def assign_depth_parts(m, depth_of):
    return None
