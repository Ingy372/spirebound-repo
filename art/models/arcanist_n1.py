"""Arcanist addon 1, redesigned (DRAFT, not approved): the Magister's Mantle, an overlay on the approved Arcanist.

Jay, 2026-12-08: the old addons "looks kinda dumb or silly. it should be a nice a style upgrade that people chase
after or are excited about." Brief: docs/superpowers/specs/2026-12-08-class-addons-redesign.md; rules A10 to A13 in
art/OUTFIT_RULES.md (worked example: vanguard_a1.py).
  Addon:   a stiff mantle of wine-black velvet over the shoulders, rising to a gilt-tipped point at each shoulder,
           edged in gilt, with a gilt chain of office across the chest, and a long two-tailed train down the back,
           each tail gilt-edged and gilt-tipped, with a glowing sigil where the tails part.
  Details: the two shoulder points and their gilt tips, the gilt edge of the mantle, the chain and its pendant, the
           two tails, their gilt edges and tips, the sigil.
  Richer material the base does not have: dark velvet with gilt embroidery.
  Unlike the Vanguard's cape (hanging folds, fur) and the Ranger's cloak (feathers, a leaf hem): stiff pointed
  shoulders and a split train.
"""
from __future__ import annotations

import math

from mathutils import Vector

import humanoid as H
import arcanist as V
from arcanist import WALK_FRAMES, PALETTE, REFERENCE, PROJECTION, CANVAS_OFFSET, SPEC, assign_depth_parts  # noqa: F401

NAME = "arcanist_n1"
BASE = "arcanist"
# literal values: check_creature.py reads these lines without importing the model
SIGNATURE = ["vestment", "gilt"]              # the addon itself must show
HEAD_PARTS = ["skin", "hair", "strand", "eye", "brow", "nose"]
LEG_PARTS = ["boot_a", "boot_b", "sole"]
CHECK = {"size": (0.85, 1.75), "head": 0.06, "legs_side": 0.0, "legs_updown": 0.0, "eye": 1}
PERSON_CHECK = {"motion_report_only": True}
PARTS = V.PARTS + ["vestment", "gilt", "sigil", "emberstone"]
PIXEL_RULES = {**V.PIXEL_RULES,
               "weight": {**V.PIXEL_RULES["weight"], "gilt": 3.0, "sigil": 6.0},
               "thin": {**V.PIXEL_RULES["thin"], "gilt": 2, "sigil": 2},
               "soft": V.PIXEL_RULES["soft"] + [["vestment", "gilt"], ["vestment", "sigil"]],
               "texture": {**V.PIXEL_RULES["texture"], "vestment": [0.35, 0.18]},
               "selout": V.PIXEL_RULES["selout"] + ["vestment"]}

N_PTS = 6
TOP_Z, LOW_Z = 0.840, 0.240


def build(model_cls, facing):
    m = V.build(model_cls, facing)
    m.parts = PARTS                      # the base parts first, so their numbers do not change
    m.ellipsoid("yoke", "vestment", radii=(0.130, 0.215, 0.062), segments=18, rings=8)
    m.tube("yoke_edge", "gilt", points=11)
    for k in ("l", "r"):
        m.cone(f"point_{k}", "vestment", segments=10)
        m.ellipsoid(f"ptip_{k}", "gilt", radii=(0.022, 0.022, 0.026), segments=8, rings=6)
        m.tube(f"pedge_{k}", "gilt", points=3)
        m.tube(f"tail_{k}", "vestment", points=N_PTS)
        m.tube(f"tedge_{k}", "gilt", points=N_PTS)
        m.cone(f"tend_{k}", "vestment", segments=8)
        m.ellipsoid(f"ttip_{k}", "gilt", radii=(0.020, 0.020, 0.024), segments=8, rings=6)
    m.tube("chain", "gilt", points=5)
    m.ellipsoid("pendant", "gilt", radii=(0.022, 0.026, 0.030), segments=8, rings=6)
    m.ellipsoid("pendant_gem", "emberstone", radii=(0.012, 0.016, 0.018), segments=8, rings=6)
    for i in range(3):
        m.ellipsoid(f"sigil{i}", "sigil", radii=(0.012, 0.018, 0.018), segments=8, rings=6)
    return m


def pose(m, t):
    V.pose(m, t)
    s = m.spec
    up = m.objects["torso"].location - Vector((0, 0, s["torso_z"]))
    walking = t is not None
    a = 0.0 if t is None else 2 * math.pi * t
    al = a - s["lag"]                                   # the train follows a frame late (OA2)
    sw = math.sin(al) if walking else 0.0
    m.objects["yoke"].location = Vector((-0.012, 0, 0.850)) + up
    ring = []
    for i in range(11):
        ang = -2.35 + 4.70 * i / 10                     # 0 = straight behind; open at the throat
        ring.append(Vector((-0.012 - 0.132 * math.cos(ang), 0.218 * math.sin(ang), 0.826)) + up)
    m.set_tube("yoke_edge", [tuple(q) for q in ring], [0.012] * 11)
    for sign, k in ((1, "l"), (-1, "r")):
        root = Vector((-0.010, 0.150 * sign, 0.846)) + up
        tip = Vector((-0.050, 0.305 * sign, 0.868)) + up          # out, not up: a raised point stood behind the head facing east (the lead)
        m.put_segment(f"point_{k}", root, tip, 0.088, 0.016)
        m.objects[f"ptip_{k}"].location = tip
        m.set_tube(f"pedge_{k}", [tuple(root + Vector((0.050, 0.030 * sign, -0.030))), tuple(root.lerp(tip, 0.55) + Vector((0.040, 0, -0.020))),
                                  tuple(tip + Vector((0.010, 0, -0.010)))], [0.010] * 3)
        # one tail of the train: from between the shoulders, out and down to the calves, swinging from the top
        pts, edge = [], []
        for i in range(N_PTS):
            q = i / (N_PTS - 1)
            p = Vector((-0.120 - 0.085 * q ** 1.2 - 0.024 * abs(sw) * q * q, (0.060 + 0.070 * q) * sign + 0.024 * sw * q * q,
                        TOP_Z + (LOW_Z - TOP_Z) * q)) + up * (1 - q)
            pts.append(p)
            edge.append(p + Vector((-0.020, (0.052 + 0.014 * q) * sign, 0)))
        m.set_tube(f"tail_{k}", [tuple(p) for p in pts], [0.058 + 0.012 * i / (N_PTS - 1) for i in range(N_PTS)])
        m.set_tube(f"tedge_{k}", [tuple(p) for p in edge], [0.011] * N_PTS)
        end = pts[-1]
        tipv = end + Vector((-0.016, 0.014 * sign, -0.105))
        m.put_segment(f"tend_{k}", end + Vector((0, 0, 0.012)), tipv, 0.066, 0.010)
        m.objects[f"ttip_{k}"].location = tipv + Vector((0, 0, 0.008))
    m.set_tube("chain", [tuple(Vector((0.108 + 0.004 * math.cos(q * 1.5), 0.092 * q, 0.836 - 0.040 * (1 - q * q))) + up)
                         for q in (-1.0, -0.5, 0.0, 0.5, 1.0)], [0.009] * 5)
    m.objects["pendant"].location = Vector((0.118, 0, 0.782)) + up
    m.objects["pendant_gem"].location = Vector((0.134, 0, 0.782)) + up
    for i in range(3):                                   # the sigil between the tails, on the back
        m.objects[f"sigil{i}"].location = Vector((-0.176 - 0.012 * i, 0, 0.740 - 0.062 * i)) + up * (1 - 0.15 * i)
