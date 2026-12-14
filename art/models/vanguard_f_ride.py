"""The women's Vanguard's riding pose (art/OUTFIT_RULES.md "Riding"): art/models/vanguard_ride.py's seated pose on the
women's figure (art/models/vanguard_f.py, untouched). A source for art/studio riding work, never shipped by itself.
"""
from __future__ import annotations

from mathutils import Vector

import vanguard as V
import vanguard_f as F
import vanguard_ride as R

NAME = "vanguard_f_ride"
WALK_FRAMES = 1
PALETTE = F.PALETTE
REFERENCE = F.REFERENCE
PROJECTION = F.PROJECTION
CANVAS_OFFSET = R.CANVAS_OFFSET
SIGNATURE = F.SIGNATURE
HEAD_PARTS = F.HEAD_PARTS
LEG_PARTS = F.LEG_PARTS
CHECK = F.CHECK
PARTS = F.PARTS
PIXEL_RULES = F.PIXEL_RULES
SPEC = {**F.SPEC, "ride": R.RIDE}
assign_depth_parts = F.assign_depth_parts


def build(model_cls, facing):
    V.SPEC = SPEC                     # vanguard.build reads its module's SPEC
    return F.build(model_cls, facing)


def pose(m, t):
    R.pose(m, None)                   # the seated Vanguard: hands raised, blade upright
    head = m.objects["head"].location.copy()
    root = head + Vector((-0.112, 0, 0.020))                 # the ponytail down the back, as vanguard_f.pose, at rest
    pts = [root + Vector((-0.014 * k, 0, -0.058 * k)) for k in range(6)]
    m.set_tube("ponytail", [tuple(p) for p in pts], [0.030, 0.034, 0.032, 0.028, 0.022, 0.014])
    m.objects["tie"].location = root + Vector((-0.012, 0, -0.006))
    for sign, k in ((1, "l"), (-1, "r")):
        m.objects[f"sidelock_{k}"].location = head + Vector((0.044, 0.104 * sign, -0.046))
