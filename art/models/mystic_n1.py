"""Mystic addon 1, redesigned (DRAFT, not approved): the Moonkeeper's Stole, an overlay on the approved Mystic.

Jay, 2026-12-08: the old addons "looks kinda dumb or silly. it should be a nice a style upgrade that people chase
after or are excited about." Brief: docs/superpowers/specs/2026-12-08-class-addons-redesign.md; rules A10 to A13 in
art/OUTFIT_RULES.md (worked example: vanguard_a1.py).
  Addon:   a short shoulder cape of jade silk lying over the shoulder leaves, with a gilt edge and a row of hanging pearls, and over it a long
           ceremonial stole: two bands down the front to the knees and a broad panel down the back to the calves,
           each gilt-edged, crossed by gilt bars and ending in a gilt point with a pearl.
  Details: the gilt edge of the cape, the pearls on its rim, the two front bands and their ends, the back panel,
           its three gilt bars, its gilt edges, the point and pearl at its foot.
  Richer material the base does not have: silk with gilt thread, and pearls.
  Unlike the Vanguard's cape, the Ranger's cloak and the Arcanist's mantle: a round pearl-hung shoulder cape and
  flat bands; nothing pointed and nothing furred or feathered.
"""
from __future__ import annotations

import math

from mathutils import Vector

import humanoid as H
import mystic as V
from mystic import WALK_FRAMES, PALETTE, REFERENCE, PROJECTION, CANVAS_OFFSET, SPEC, assign_depth_parts  # noqa: F401

NAME = "mystic_n1"
BASE = "mystic"
# literal values: check_creature.py reads these lines without importing the model
SIGNATURE = ["stole", "gilt"]                 # the addon itself must show
HEAD_PARTS = ["skin", "hair", "strand", "eye", "brow", "nose"]
LEG_PARTS = ["boot_a", "boot_b", "sole"]
CHECK = {"size": (0.85, 1.75), "head": 0.06, "legs_side": 0.0, "legs_updown": 0.0, "eye": 1}
PERSON_CHECK = {"motion_report_only": True}
PARTS = V.PARTS + ["stole", "gilt", "pearl"]
PIXEL_RULES = {**V.PIXEL_RULES,
               "weight": {**V.PIXEL_RULES["weight"], "gilt": 3.0, "pearl": 5.0},
               "thin": {**V.PIXEL_RULES["thin"], "gilt": 2, "pearl": 2},
               "soft": V.PIXEL_RULES["soft"] + [["stole", "gilt"], ["stole", "pearl"], ["gilt", "pearl"]],
               "texture": {**V.PIXEL_RULES["texture"], "stole": [0.35, 0.18]},
               "selout": V.PIXEL_RULES["selout"] + ["stole"]}

RIM = 11
N_PTS = 6
TOP_Z, LOW_Z = 0.820, 0.260


def build(model_cls, facing):
    m = V.build(model_cls, facing)
    m.parts = PARTS                      # the base parts first, so their numbers do not change
    m.tube("cape", "stole", points=RIM)
    m.tube("cape_edge", "gilt", points=RIM)
    for i in range(RIM):
        m.ellipsoid(f"drop{i}", "pearl", radii=(0.020, 0.020, 0.026), segments=8, rings=6)
    m.tube("panel", "stole", points=N_PTS)
    for k in ("l", "r"):
        m.tube(f"panel_edge_{k}", "gilt", points=N_PTS)
        m.tube(f"band_{k}", "stole", points=4)
        m.capsule(f"band_end_{k}", "gilt", segments=8)
        m.ellipsoid(f"band_pearl_{k}", "pearl", radii=(0.018, 0.018, 0.022), segments=8, rings=6)
    for i in range(3):
        m.tube(f"bar{i}", "gilt", points=3)
    m.cone("panel_point", "gilt", segments=8)
    m.ellipsoid("panel_pearl", "pearl", radii=(0.020, 0.020, 0.024), segments=8, rings=6)
    return m


def pose(m, t):
    V.pose(m, t)
    s = m.spec
    up = m.objects["torso"].location - Vector((0, 0, s["torso_z"]))
    walking = t is not None
    a = 0.0 if t is None else 2 * math.pi * t
    al = a - s["lag"]                                   # silk follows a frame late (OA2)
    sw = math.sin(al) if walking else 0.0
    ring, edge = [], []
    for i in range(RIM):
        ang = -2.45 + 4.90 * i / (RIM - 1)              # 0 = straight behind; open at the throat
        out = Vector((-math.cos(ang), math.sin(ang), 0))
        c = Vector((-0.006, 0, 0.892)) + up            # high enough to lie over the base's shoulder leaves (the lead)
        ring.append(c + Vector((out.x * 0.122, out.y * 0.196, 0)))
        rim = c + Vector((out.x * 0.176, out.y * 0.256, -0.046))
        edge.append(rim)
        m.objects[f"drop{i}"].location = rim + Vector((out.x * 0.006, out.y * 0.006, -0.036 + (0.008 * sw if i % 2 else -0.008 * sw)))
    m.set_tube("cape", [tuple(q) for q in ring], [0.042] + [0.064] * (RIM - 2) + [0.042])
    m.set_tube("cape_edge", [tuple(q) for q in edge], [0.011] * RIM)
    # the broad panel down the back, swinging from the top
    pts = []
    for i in range(N_PTS):
        q = i / (N_PTS - 1)
        pts.append(Vector((-0.128 - 0.080 * q ** 1.2 - 0.022 * abs(sw) * q * q, 0.024 * sw * q * q, TOP_Z + (LOW_Z - TOP_Z) * q)) + up * (1 - q))
    m.set_tube("panel", [tuple(p) for p in pts], [0.070 + 0.014 * i / (N_PTS - 1) for i in range(N_PTS)])
    for sign, k in ((1, "l"), (-1, "r")):
        m.set_tube(f"panel_edge_{k}", [tuple(p + Vector((-0.016, (0.066 + 0.014 * i / (N_PTS - 1)) * sign, 0))) for i, p in enumerate(pts)], [0.010] * N_PTS)
        f = [Vector((0.094, 0.066 * sign, 0.830)) + up, Vector((0.116, 0.070 * sign, 0.700)) + up, Vector((0.122 + 0.010 * abs(sw), 0.074 * sign, 0.560)) + up * 0.6,
             Vector((0.124 + 0.016 * abs(sw), 0.076 * sign, 0.440)) + up * 0.3]
        m.set_tube(f"band_{k}", [tuple(p) for p in f], [0.032] * 4)
        m.put_segment(f"band_end_{k}", f[-1] + Vector((0.004, 0, 0.012)), f[-1] + Vector((0.004, 0, -0.022)), 0.034)
        m.objects[f"band_pearl_{k}"].location = f[-1] + Vector((0.006, 0, -0.052))
    for i, q in enumerate((0.34, 0.56, 0.78)):
        j = q * (N_PTS - 1)
        p = pts[int(j)].lerp(pts[min(N_PTS - 1, int(j) + 1)], j - int(j)) + Vector((-0.070, 0, 0))
        m.set_tube(f"bar{i}", [tuple(p + Vector((0.012, 0.062, 0))), tuple(p), tuple(p + Vector((0.012, -0.062, 0)))], [0.010] * 3)
    end = pts[-1]
    tip = end + Vector((-0.014, 0, -0.100))
    m.put_segment("panel_point", end + Vector((0, 0, 0.010)), tip, 0.080, 0.012)
    m.objects["panel_pearl"].location = tip + Vector((0, 0, -0.016))
