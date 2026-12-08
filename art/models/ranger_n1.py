"""Ranger addon 1, redesigned (DRAFT, not approved): the Greenwarden's Cloak, an overlay on the approved Ranger.

Jay, 2026-12-08: the old addons "looks kinda dumb or silly. it should be a nice a style upgrade that people chase
after or are excited about." Brief: docs/superpowers/specs/2026-12-08-class-addons-redesign.md; rules A10 to A13 in
art/OUTFIT_RULES.md (worked example: vanguard_a1.py).
  Addon:   a long pine-green forester's cloak to the calves, cut into leaf points at the hem with a gilt tip on each
           point, under a two-tier feather mantle over the shoulders (russet pheasant pinions over pale down), held
           by a gilt oak-leaf clasp; the quiver is worn over the cloak, gilt-banded.
  Details: hanging folds with a dark crease between them, leaf-point hem, gilt tips, two feather tiers, dark barring
           on the pinions, the leaf clasp, quiver bands, the fletchings.
  Richer material the base does not have: feathers, and gilt work.
  Unlike the Vanguard's cape: no fur and no straight gold border; a ragged leaf hem and feathered shoulders.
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
SIGNATURE = ["greatcloak", "pinion"]          # the addon itself must show
HEAD_PARTS = ["skin", "hair", "strand", "eye", "brow", "nose", "hood"]
LEG_PARTS = ["leg_a", "leg_b", "boot_a", "boot_b"]
CHECK = {"size": (0.85, 1.75), "head": 0.06, "legs_side": 0.03, "eye": 1}
PARTS = V.PARTS + ["greatcloak", "pinion", "barring", "gilt", "down"]
PIXEL_RULES = {**V.PIXEL_RULES,
               "weight": {**V.PIXEL_RULES["weight"], "pinion": 2.2, "down": 2.0, "barring": 2.4, "gilt": 4.0},
               "thin": {**V.PIXEL_RULES["thin"], "barring": 2, "gilt": 2},
               "soft": V.PIXEL_RULES["soft"] + [["greatcloak", "barring"], ["pinion", "down"], ["pinion", "barring"], ["down", "barring"], ["greatcloak", "gilt"]],
               "texture": {**V.PIXEL_RULES["texture"], "greatcloak": [0.35, 0.18], "pinion": [0.5, 0.25]},
               "selout": V.PIXEL_RULES["selout"] + ["greatcloak", "pinion", "down"]}

FOLDS = 9                       # hanging folds from one shoulder round the back to the other
ARC = 1.45                      # how far round the body the cloak reaches (radians each side of straight back)
TOP_Z, LOW_Z = 0.850, 0.270     # from the shoulders to the calves
N_PTS = 6
PINIONS, DOWN = 11, 9           # feathers in the outer and the inner tier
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
    m.tube("pinions", "pinion", points=PINIONS)             # the outer tier, one ring (thin single feathers turn to mush)
    m.tube("downs", "down", points=DOWN)                    # the inner, paler tier
    for i in range(PINIONS):
        m.ellipsoid(f"ptip{i}", "down", radii=(0.026, 0.026, 0.018), segments=8, rings=5)       # pale feather tips: a scalloped edge
    for i in range(DOWN):
        m.ellipsoid(f"dtip{i}", "barring", radii=(0.016, 0.016, 0.012), segments=6, rings=4)     # dark tips on the pale tier
    m.tube("tierline", "barring", points=PINIONS)
    m.ellipsoid("leaf", "gilt", radii=(0.020, 0.030, 0.036), segments=8, rings=6)
    m.ellipsoid("leaf_b", "gilt", radii=(0.016, 0.022, 0.022), segments=8, rings=6)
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
    # the feather mantle: an outer tier of russet pinions and an inner tier of pale down, radiating from the neck
    # over both shoulders and the back, open at the throat
    c = Vector((-0.020, 0, 0.870)) + up
    lift = 0.008 * math.sin(al) if walking else 0.0
    ring = []
    for i in range(PINIONS):
        ang = -2.25 + 4.50 * i / (PINIONS - 1)          # 0 = straight behind
        out = Vector((-math.cos(ang), math.sin(ang), 0))
        droop = 0.030 * abs(math.sin(ang)) ** 2          # the tier dips over each shoulder
        pt = c + Vector((out.x * 0.135, out.y * 0.205, 0.004 - droop))
        ring.append(pt)
        m.objects[f"ptip{i}"].location = c + Vector((out.x * 0.178, out.y * 0.262, -0.030 - droop + lift * (1 if i % 2 else -1)))
    m.set_tube("tierline", [tuple(q + Vector((0, 0, 0.046))) for q in ring], [0.006] * PINIONS)
    m.set_tube("pinions", [tuple(q) for q in ring], [0.034] + [0.050] * (PINIONS - 2) + [0.034])
    inner = []
    for i in range(DOWN):
        ang = -2.05 + 4.10 * i / (DOWN - 1)
        out = Vector((-math.cos(ang), math.sin(ang), 0))
        inner.append(c + Vector((out.x * 0.085, out.y * 0.140, 0.040)))
        m.objects[f"dtip{i}"].location = c + Vector((out.x * 0.118, out.y * 0.176, 0.046))
    m.set_tube("downs", [tuple(q) for q in inner], [0.026] + [0.038] * (DOWN - 2) + [0.026])
    m.objects["leaf"].location = Vector((0.100, 0.0, 0.858)) + up
    m.objects["leaf_b"].location = Vector((0.104, 0.0, 0.822)) + up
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
