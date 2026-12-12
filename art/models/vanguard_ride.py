"""The Vanguard's riding pose (the frames the client draws when the outfit is on a mount; art/OUTFIT_RULES.md
"Riding"). The same model as art/models/vanguard.py, posed as standing above the hips, the legs astride. It is a
source for art/studio riding work, never shipped by itself: the approved outfit's own pixels go back on top.
"""
from __future__ import annotations

import humanoid as H
import vanguard as V

NAME = "vanguard_ride"
WALK_FRAMES = 1
PALETTE = V.PALETTE
REFERENCE = V.REFERENCE
PROJECTION = V.PROJECTION
CANVAS_OFFSET = (0, 0)             # 8 px up-left of the standing figure, so the spread legs are not cut by the canvas
SIGNATURE = V.SIGNATURE
HEAD_PARTS = V.HEAD_PARTS
LEG_PARTS = V.LEG_PARTS
CHECK = V.CHECK
PARTS = V.PARTS
PIXEL_RULES = V.PIXEL_RULES
RIDE = (0.10, 0.215, 0.215)          # each ankle: forward, out to the side, above the ground point
SPEC = {**V.SPEC, "ride": RIDE}
assign_depth_parts = V.assign_depth_parts


def build(model_cls, facing):
    V.SPEC = SPEC                     # vanguard.build reads its module's SPEC
    return V.build(model_cls, facing)


def pose(m, t):
    return V.pose(m, None)            # a rider does not step: one seated pose, moved with the mount's back per frame
