"""Riding poses for the class outfits (art/OUTFIT_RULES.md "Riding"; roadmap HL17): the Vanguard's approved seat
(art/models/vanguard_ride.py, untouched) carried to another outfit. `make(globals(), outfit, lift)` in a thin
art/models/<outfit>_ride.py gives that file everything the render pipeline reads: the outfit's own model and pose with
the legs astride (the same ankle place as the Vanguard's) and its carrying hand raised by `lift` so the weapon is held
up at the body and not down past the mount's belly. A source for art/studio riding work, never shipped by itself.
"""
from __future__ import annotations

import importlib

RIDE = (0.20, 0.11, 0.42)          # vanguard_ride.RIDE: each ankle forward, out to the side, above the ground point


def make(g, outfit, lift=None):
    import humanoid as H
    X = importlib.import_module(outfit)
    base = getattr(X, "V", X)                      # a second-sex outfit builds on its frozen base's module
    spec = {**X.SPEC, "ride": RIDE}
    for k in ("PALETTE", "REFERENCE", "PROJECTION", "SIGNATURE", "HEAD_PARTS", "LEG_PARTS", "CHECK", "PARTS", "PIXEL_RULES",
              "assign_depth_parts"):
        if hasattr(X, k):
            g[k] = getattr(X, k)
    g.update(NAME=f"{outfit}_ride", WALK_FRAMES=1, CANVAS_OFFSET=(0, 0), SPEC=spec)

    def build(model_cls, facing):
        base.SPEC = spec
        X.SPEC = spec
        return X.build(model_cls, facing)

    def pose(m, t):
        from mathutils import Vector
        orig = H.pose

        def seated(m_, t_, hands=None):
            hs = dict(hands or {})
            for k, up in (lift or {}).items():
                f = hs.get(k)
                hs[k] = (lambda sh, a, w, f=f, up=up: (f(sh, a, w) if f else sh + Vector((0.0, 0.0, -0.30))) + Vector(up))
            return orig(m_, t_, hands=hs)
        H.pose = seated
        try:
            X.pose(m, None)
        finally:
            H.pose = orig
    g.update(build=build, pose=pose)
