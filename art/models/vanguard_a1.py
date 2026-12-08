"""Vanguard addon 1: the Commander's Cape, an overlay on the approved Vanguard.

Jay, 2026-12-08: the old addons "looks kinda dumb or silly. it should be a nice a style upgrade that people chase
after or are excited about." This cape and the great helm (addon 2, drawn by hand: art/addons/vanguard_helm)
replaced them; Jay, 2026-12-08: "Love it." Brief: docs/superpowers/specs/2026-12-08-class-addons-redesign.md (addon 1 is worn on
the body and changes the outline from every side).
  Addon:   a full-length heavy cape in the class blue, hanging in deep folds to the calves and flaring wider than the
           shoulders, with a gold border, a thick pale fur collar over the shoulders, a gold chain across the chest
           between two gold lion clasps, gold lion bosses on the pauldrons, and a gold three-spire mark embroidered
           on the back.
  Details: folds (separate hanging tubes, so the light draws them), gold hem and gold front edges (lines, O7), fur
           tufts, chain, two clasps, two pauldron bosses, the three-spire mark.
  Richer material the base does not have: fur, and gold embroidery.
"""
from __future__ import annotations

import math

from mathutils import Vector

import humanoid as H
import vanguard as V
from vanguard import WALK_FRAMES, PALETTE, REFERENCE, PROJECTION, CANVAS_OFFSET, SPEC, assign_depth_parts  # noqa: F401

NAME = "vanguard_a1"
BASE = "vanguard"
# literal values: check_creature.py reads these lines without importing the model
SIGNATURE = ["mantle", "fur"]                 # the addon itself must show
HEAD_PARTS = ["skin", "hair", "strand", "eye", "brow", "nose"]
LEG_PARTS = ["leg_a", "leg_b", "boot_a", "boot_b", "knee"]
CHECK = {"size": (0.85, 1.75), "head": 0.06, "legs_side": 0.03, "eye": 1}
PARTS = V.PARTS + ["mantle", "fur", "tuft", "seam"]
PIXEL_RULES = {**V.PIXEL_RULES,
               "weight": {**V.PIXEL_RULES["weight"], "fur": 1.8, "tuft": 2.6, "seam": 2.0},
               "thin": {**V.PIXEL_RULES["thin"], "tuft": 2, "seam": 2},
               "soft": V.PIXEL_RULES["soft"] + [["mantle", "trim"], ["fur", "tuft"], ["mantle", "seam"]],
               "texture": {**V.PIXEL_RULES["texture"], "mantle": [0.35, 0.18], "fur": [0.6, 0.3]},
               "selout": V.PIXEL_RULES["selout"] + ["mantle", "fur"]}

FOLDS = 9                       # hanging folds from one shoulder round the back to the other
ARC = 1.50                      # how far round the body the cape reaches (radians each side of straight back)
TOP_Z, LOW_Z = 0.850, 0.250     # from the shoulders to the calves
N_PTS = 6


def build(model_cls, facing):
    m = V.build(model_cls, facing)
    m.parts = PARTS                      # the base parts first, so their numbers do not change
    for i in range(FOLDS):
        m.tube(f"fold{i}", "mantle", points=N_PTS)
    for i in range(FOLDS - 1):
        m.tube(f"crease{i}", "seam", points=N_PTS)        # the dark line in the valley between two folds
    m.tube("cape_hem", "trim", points=FOLDS * 2 - 1)
    for k in ("l", "r"):
        m.tube(f"cape_edge_{k}", "trim", points=N_PTS)
        m.ellipsoid(f"lion_{k}", "trim", radii=(0.040, 0.030, 0.040), segments=10, rings=8)
        m.ellipsoid(f"clasp_{k}", "trim", radii=(0.024, 0.024, 0.024), segments=8, rings=6)
    m.tube("chain", "trim", points=5)
    m.tube("fur", "fur", points=9)
    for i in range(9):
        m.ellipsoid(f"tuft{i}", "tuft", radii=(0.024, 0.024, 0.018), segments=6, rings=4)
    for k in ("c", "l", "r"):
        m.cone(f"spire_{k}", "trim", segments=8)
    m.box("spire_base", "trim", size=(0.012, 0.150, 0.016))
    return m


def _fold_point(theta, k, sway):
    """A point of the cape: theta round the back (0 = straight behind, + toward the figure's left), k from the
    shoulders (0) to the hem (1). The cape flares toward the hem and swings from the top like cloth."""
    rx = 0.082 + 0.030 * k ** 1.3
    ry = 0.170 + 0.038 * k ** 1.2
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
    al = a - s["lag"]                                   # the cape follows a frame late (OA2)
    sway = (-0.022 * abs(math.sin(al)), 0.022 * math.sin(al), 0.014 * abs(math.sin(al))) if walking else (0.0, 0.0, 0.0)
    ks = [i / (N_PTS - 1) for i in range(N_PTS)]
    hem = []
    for i in range(FOLDS):
        theta = -ARC + 2 * ARC * i / (FOLDS - 1)
        big = 1.0 if i % 2 == 0 else 0.82               # every other fold stands prouder: pleats
        pts = [_fold_point(theta, k, sway) + up * (1 - k) for k in ks]
        m.set_tube(f"fold{i}", [tuple(p) for p in pts], [(0.032 + 0.020 * k) * big for k in ks])
        hem.append(_fold_point(theta, 1.0, sway) + Vector((-0.018 * math.cos(theta) * big, 0.018 * math.sin(theta) * big, -0.004)))
        if i < FOLDS - 1:
            th2 = theta + ARC / (FOLDS - 1)
            hem.append(_fold_point(th2, 1.0, sway) + Vector((0.0, 0.0, 0.004)))
            cr = [_fold_point(th2, k, sway) + up * (1 - k) + Vector((-0.024 * math.cos(th2), 0.024 * math.sin(th2), 0)) * (0.6 + 0.4 * k)
                  for k in ks]
            m.set_tube(f"crease{i}", [tuple(p) for p in cr], [0.0045] * N_PTS)
    m.set_tube("cape_hem", [tuple(p) for p in hem], [0.013] * len(hem))
    for sign, k in ((1, "l"), (-1, "r")):
        theta = sign * (ARC + 0.10)
        pts = [_fold_point(theta, kk, sway) + up * (1 - kk) + Vector((0.030 + 0.012 * kk, 0.012 * sign, 0)) for kk in ks]
        m.set_tube(f"cape_edge_{k}", [tuple(p) for p in pts], [0.012] * N_PTS)
        pd = m.objects[f"pauldron_{k}"].location
        m.objects[f"lion_{k}"].location = pd + Vector((0.030, 0.062 * sign, 0.010))
        m.objects[f"clasp_{k}"].location = Vector((0.098, 0.080 * sign, 0.842)) + up
    m.set_tube("chain", [tuple(Vector((0.112 + 0.004 * math.cos(q * 1.5), 0.080 * q, 0.842 - 0.030 * (1 - q * q))) + up)
                         for q in (-1.0, -0.5, 0.0, 0.5, 1.0)], [0.008] * 5)
    # the fur collar: over both shoulders and round the back of the neck, open at the throat
    fur = []
    for i in range(9):
        ang = -2.15 + 4.30 * i / 8                     # 0 = straight behind
        fur.append(Vector((-0.030 - 0.118 * math.cos(ang), 0.196 * math.sin(ang), 0.880 - 0.012 * abs(math.sin(ang)))) + up)
    m.set_tube("fur", [tuple(p) for p in fur], [0.034, 0.046, 0.054, 0.058, 0.060, 0.058, 0.054, 0.046, 0.034])
    for i, p in enumerate(fur):
        out = Vector((p.x + 0.030, p.y, 0)).normalized() if (abs(p.x + 0.030) + abs(p.y)) > 1e-6 else Vector((-1, 0, 0))
        m.objects[f"tuft{i}"].location = p + out * 0.040 + Vector((0, 0, 0.030 if i % 2 else 0.014))
    # the three-spire mark on the back, lying on the cloth
    mid = _fold_point(0.0, 0.50, sway) + up * 0.5
    back = mid.x - 0.044
    for k, dy, h, w in (("c", 0.0, 0.230, 0.034), ("l", 0.062, 0.150, 0.028), ("r", -0.062, 0.150, 0.028)):
        base = Vector((back, mid.y + dy, mid.z - 0.090))
        m.put_segment(f"spire_{k}", base, base + Vector((0, 0, h)), w, 0.014)
    m.objects["spire_base"].location = Vector((back, mid.y, mid.z - 0.100))
