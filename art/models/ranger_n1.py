"""Ranger addon 1, redesigned (DRAFT, not approved): the Greenwarden's Cloak, an overlay on the approved Ranger.

Jay, 2026-12-08: the old addons "looks kinda dumb or silly. it should be a nice a style upgrade that people chase
after or are excited about." Brief: docs/superpowers/specs/2026-12-08-class-addons-redesign.md; rules A10 to A13 in
art/OUTFIT_RULES.md (worked example: vanguard_a1.py).
  Addon:   a long pine-green forester's cloak to below the knee, cut into leaf points at the hem with a gilt tip on
           each point, under a short pine shoulder cape with a gilt edge and a gilt leaf drop at each scallop, held by
           a large gilt oak-leaf clasp at the throat; the quiver is worn over the cloak, gilt-banded.
  Details: hanging folds with a dark crease between them, leaf-point hem, gilt tips, the shoulder cape's gilt edge
           and leaf drops, the leaf clasp, quiver bands, the fletchings.
  Richer material the base does not have: gilt leaf work.
  Unlike the Vanguard's cape: no fur and no straight gold border; a ragged leaf hem and a gilt-leafed shoulder cape.
  Round 2 (the lead): the brown feather mantle read as mud over the chest and was dropped for the shoulder cape.
"""
from __future__ import annotations

import math

from mathutils import Vector

import humanoid as H
import ranger as V
from ranger import WALK_FRAMES, PALETTE, REFERENCE, PROJECTION, CANVAS_OFFSET, SPEC, assign_depth_parts  # noqa: F401

NAME = "ranger_n1"
BASE = "ranger"
# literal values: check_creature.py reads these lines without importing the model
SIGNATURE = ["greatcloak", "gilt"]            # the addon itself must show
HEAD_PARTS = ["skin", "hair", "strand", "eye", "brow", "nose", "hood"]
LEG_PARTS = ["leg_a", "leg_b", "boot_a", "boot_b"]
CHECK = {"size": (0.85, 1.75), "head": 0.06, "legs_side": 0.03, "eye": 1}
PARTS = V.PARTS + ["greatcloak", "barring", "gilt"]
PIXEL_RULES = {**V.PIXEL_RULES,
               "weight": {**V.PIXEL_RULES["weight"], "barring": 2.4, "gilt": 4.0},
               "thin": {**V.PIXEL_RULES["thin"], "barring": 2, "gilt": 2},
               "soft": V.PIXEL_RULES["soft"] + [["greatcloak", "barring"], ["greatcloak", "gilt"]],
               "texture": {**V.PIXEL_RULES["texture"], "greatcloak": [0.35, 0.18]},
               "selout": V.PIXEL_RULES["selout"] + ["greatcloak"]}

FOLDS = 9                       # hanging folds from one shoulder round the back to the other
ARC = 1.45                      # how far round the body the cloak reaches (radians each side of straight back)
TOP_Z, LOW_Z = 0.850, 0.330     # from the shoulders to below the knee: the boots show from behind (checker)
N_PTS = 6
PINIONS = 11                    # points round the shoulder cape
ARROWS = 3


def build(model_cls, facing):
    m = V.build(model_cls, facing)
    m.parts = PARTS                      # the base parts first, so their numbers do not change
    for i in range(FOLDS):
        m.tube(f"fold{i}", "greatcloak", points=N_PTS)
        m.cone(f"point{i}", "greatcloak", segments=8)       # the leaf point each fold ends in
        m.ellipsoid(f"tip{i}", "gilt", radii=(0.016, 0.016, 0.020), segments=6, rings=4)
    for i in range(FOLDS - 1):
        m.tube(f"crease{i}", "barring", points=N_PTS)
    m.tube("cape", "greatcloak", points=PINIONS)            # the shoulder cape: one pine ring round the shoulders
    m.tube("cape_edge", "gilt", points=PINIONS)
    for i in range(PINIONS):
        m.ellipsoid(f"drop{i}", "gilt", radii=(0.018, 0.018, 0.024), segments=8, rings=5)   # a gilt leaf drop on its rim
    m.ellipsoid("leaf", "gilt", radii=(0.024, 0.040, 0.046), segments=8, rings=6)
    m.ellipsoid("leaf_b", "gilt", radii=(0.018, 0.026, 0.030), segments=8, rings=6)
    m.capsule("quiver2", "quiver", segments=10)
    for i in range(2):
        m.capsule(f"qband{i}", "gilt", segments=10)
    for i in range(ARROWS):
        m.cone(f"fletch2_{i}", "fletch", segments=5)
    return m


def _fold_point(theta, k, sway):
    """A point of the cloak: theta round the back (0 = straight behind, + toward the figure's left), k from the
    shoulders (0) to the hem (1). It flares toward the hem and swings from the top like cloth."""
    rx = 0.074 + 0.030 * k ** 1.3
    ry = 0.150 + 0.044 * k ** 1.2
    x = -0.050 - rx * math.cos(theta)
    y = ry * math.sin(theta)
    z = TOP_Z + (LOW_Z - TOP_Z) * k
    return Vector((x + sway[0] * k * k, y + sway[1] * k * k, z + sway[2] * k * k))


def pose(m, t):
    V.pose(m, t)
    s = m.spec
    up = m.objects["torso"].location - Vector((0, 0, s["torso_z"]))
    walking = t is not None
    a = 0.0 if t is None else 2 * math.pi * t
    al = a - s["lag"]                                   # the cloak follows a frame late (OA2)
    sway = (-0.022 * abs(math.sin(al)), 0.022 * math.sin(al), 0.014 * abs(math.sin(al))) if walking else (0.0, 0.0, 0.0)
    ks = [i / (N_PTS - 1) for i in range(N_PTS)]
    for i in range(FOLDS):
        theta = -ARC + 2 * ARC * i / (FOLDS - 1)
        long = 1.0 if i % 2 == 0 else 0.86              # every other fold is shorter: a ragged, leaf-cut hem
        pts = [_fold_point(theta, k * long, sway) + up * (1 - k) for k in ks]
        m.set_tube(f"fold{i}", [tuple(p) for p in pts], [(0.030 + 0.020 * k) for k in ks])
        end = _fold_point(theta, long, sway)
        tip = end + Vector((-0.012 * math.cos(theta), 0.012 * math.sin(theta), -0.085))
        m.put_segment(f"point{i}", end + Vector((0, 0, 0.010)), tip, 0.048, 0.008)
        m.objects[f"tip{i}"].location = tip + Vector((0, 0, 0.006))
        if i < FOLDS - 1:
            th2 = theta + ARC / (FOLDS - 1)
            cr = [_fold_point(th2, k * 0.86, sway) + up * (1 - k) + Vector((-0.022 * math.cos(th2), 0.022 * math.sin(th2), 0)) * (0.6 + 0.4 * k)
                  for k in ks]
            m.set_tube(f"crease{i}", [tuple(p) for p in cr], [0.0045] * N_PTS)
    # the shoulder cape: a pine ring round the neck over both shoulders and the back, open at the throat
    c = Vector((-0.020, 0, 0.870)) + up
    lift = 0.008 * math.sin(al) if walking else 0.0
    ring, rim = [], []
    for i in range(PINIONS):
        ang = -2.30 + 4.60 * i / (PINIONS - 1)          # 0 = straight behind; open at the throat
        out = Vector((-math.cos(ang), math.sin(ang), 0))
        droop = 0.026 * abs(math.sin(ang)) ** 2          # it dips over each shoulder
        ring.append(c + Vector((out.x * 0.118, out.y * 0.188, 0.014 - droop)))
        edge = c + Vector((out.x * 0.166, out.y * 0.244, -0.040 - droop))
        rim.append(edge)
        m.objects[f"drop{i}"].location = edge + Vector((out.x * 0.006, out.y * 0.006, -0.030 + lift * (1 if i % 2 else -1)))
    m.set_tube("cape", [tuple(q) for q in ring], [0.034] + [0.054] * (PINIONS - 2) + [0.034])
    m.set_tube("cape_edge", [tuple(q) for q in rim], [0.011] * PINIONS)
    m.objects["leaf"].location = Vector((0.108, 0.0, 0.852)) + up
    m.objects["leaf_b"].location = Vector((0.114, 0.0, 0.800)) + up
    # the quiver, worn over the cloak
    q0 = Vector((-0.215, 0.080, 0.540)) + up + Vector((sway[0], sway[1], 0)) * 0.5
    q1 = Vector((-0.185, -0.095, 0.930)) + up
    m.put_segment("quiver2", q0, q1, 0.050)
    axis = (q1 - q0).normalized()
    for i, f in enumerate((0.22, 0.82)):
        cpt = q0.lerp(q1, f)
        m.put_segment(f"qband{i}", cpt - axis * 0.016, cpt + axis * 0.016, 0.056)
    for i in range(ARROWS):
        base = q1 + Vector((0.016 * (i - 1), 0.022 * (i - 1), 0.0))
        m.put_segment(f"fletch2_{i}", base + axis * 0.105, base + axis * 0.010, 0.024, 0.012)
