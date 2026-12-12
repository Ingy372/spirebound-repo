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
# Each ankle: forward, out to the side, above the ground point. High and forward, so the thigh lies forward along the
# saddle, the knee is bent and the lower leg is short against the mount's side (the lead, 2026-12-11: "nothing of the
# rider below the belly line"; Tibia's own rider is head and torso over a short folded leg).
RIDE = (0.20, 0.11, 0.42)
SPEC = {**V.SPEC, "ride": RIDE}
# Shield and sword are carried up at the body, not hanging to hoof height: the hands this much above where they hang
# on foot, and the blade nearly upright at the shoulder.
SHIELD_HAND = (0.090, 0.020, -0.050)
SWORD_HAND = (0.070, -0.045, -0.185)
BLADE = (0.30, -0.22, 0.93)
assign_depth_parts = V.assign_depth_parts


def build(model_cls, facing):
    V.SPEC = SPEC                     # vanguard.build reads its module's SPEC
    return V.build(model_cls, facing)


def pose(m, t):
    """A rider does not step: one seated pose, moved with the mount's back per frame."""
    from mathutils import Vector
    seen, orig = {}, H.pose

    def seated(m_, t_, hands=None):
        p = orig(m_, t_, hands={"l": lambda sh, a, w: sh + Vector(SHIELD_HAND), "r": lambda sh, a, w: sh + Vector(SWORD_HAND)})
        seen.update(p)
        return p
    H.pose = seated
    try:
        V.pose(m, None)
    finally:
        H.pose = orig
    hand, fwd = seen["hand_r"], Vector(BLADE).normalized()          # the sword again, upright in the raised hand
    side = fwd.cross(Vector((0, 0, 1))).normalized()
    m.put_segment("grip", hand - fwd * 0.050, hand + fwd * 0.040, 0.015)
    m.objects["pommel"].location = hand - fwd * 0.062
    m.put_segment("guard", hand + fwd * 0.040 - side * 0.060, hand + fwd * 0.040 + side * 0.060, 0.014)
    m.put_segment("blade", hand + fwd * 0.045, hand + fwd * 0.400, 0.022, 0.010)
