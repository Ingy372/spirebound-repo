"""Glasswing: the oldest shardling, the Mystic's addon-2 hunt in the Shard Fields (quests.lua: "The owls left the Shard
Fields when the oldest shardling woke"; it only stirs when its brood is thinned). A money monster (ART_REQUESTS.md
Batch 15 / roadmap N6). Until now it wore the Prism Shardling's look.

Identity (art/CRAWLER_RULES.md step 1):
  Coat:      sea-glass green and frost white (the Field Shardling is pale blue, the Prism Shardling rainbow), each glass
             pane framed in dark teal leading like a window, a warm rose-gold heart glowing in its chest.
  Signature: two pairs of great glass wings, a moth's or an owl's spread, every pane rimmed and veined; owl-like
             ear-tufts of tall crystal on its head (the owls it drove out), two small warm eye-glints.
  Attitude:  old, calm and watchful: it hangs upright in the air with its head up, wings beating slowly, a trail of
             small crystal tail-shards swinging under it.
Look-alike: Tibia's Wisp (a floating light) and its Crystal Spider (crystal on a body): ours is a winged crystal
spirit, upright like an owl, with leaded glass wings neither of them has.

Detail (art/DETAIL_RULES.md):
  1. A winged crystal spirit: a faceted head with ear-tufts and eye-glints, a crystal chest (two cones base to base)
     with the glowing heart, a narrower abdomen below, four wings (fore and hind), tail shards, a ring of chips.
  3. No smooth balls: chest and abdomen are double cones; the head is a faceted, flattened ellipsoid with a brow shard.
  4. Lines: two veins on each forewing, one on each hindwing (the window leading).
  5. Marks in three sizes: big wing panes, a medium rim on every wing, small chips and eye-glints.
  7. Rims: every wing has a dark teal rim, the heart a soft glow round it.
"""
from __future__ import annotations

import math

from mathutils import Euler, Matrix, Vector

NAME = "glasswing"
WALK_FRAMES = 8
PALETTE = "glasswing"
HEIGHT_SHEAR = 0.30          # the tilted monster camera of the bosses: it hangs upright, so show its front
LEAN = 0.0
REFERENCE = "look_294.png"   # Tibia's Wisp (comparison only, never shipped)
SIZE = 1.40
GROUND_STRETCH = 1.4
AUTO_PLACE = (1, 1)
LEG_PARTS = []               # it floats: no legs
HEAD_PARTS = ["crown", "eye", "core", "glow"]
SIGNATURE = ["wing", "rim"]
CHECK = {"size": (0.85, 2.40), "head": 0.05, "eye": 1}
PIXEL_RULES = {
    "weight": {"core": 4.0, "glow": 1.2, "eye": 9.0, "chip": 3.0, "vein": 3.0, "rim": 2.6, "crown": 2.0, "tail": 1.8,
               "body": 1.6, "wing": 1.0, "wing2": 1.0},
    "thin": {"core": 3, "eye": 2, "chip": 2, "vein": 2, "rim": 2, "crown": 2, "tail": 2},
    "soft": [["core", "glow"], ["wing", "vein"], ["wing2", "vein"]],
    "no_outline": [],
    "fur": [],
    "texture": {"body": [0.45, 0.0], "wing": [0.30, 0.0], "wing2": [0.30, 0.0], "crown": [0.4, 0.0], "tail": [0.4, 0.0]},
    "bands": [0.34, 0.45, 0.55, 0.64, 0.73, 0.82, 0.90],
    "selout": ["body", "crown", "tail"],
}

PARTS = ["none", "core", "glow", "body", "crown", "wing", "wing2", "rim", "vein", "tail", "chip", "eye"]

SCALE = 2.0
FLOAT_Z = 0.20
CHIPS = 6
RIBS = 6
HEIGHT_RIBS = [0.15, 0.12, 0.10, 0.12, 0.15, 0.13]
TAILS = 3
# (name, part, chord radius, span radius, sweep, base elevation, x offset of the root, z offset of the root)
WINGS = [("fore", "wing", 0.066, 0.130, 1.20, 1.00, -0.050, 0.090),
         ("hind", "wing2", 0.052, 0.100, 1.80, 0.70, -0.060, 0.030)]
BEAT = 0.17                  # wing beat in radians (a slow, calm beat: the wings move, the body barely does)


def build(model_cls, facing):
    import bpy
    body = bpy.data.objects.new("GlassScale", None)
    body.parent = facing
    body.scale = (SCALE, SCALE, SCALE)
    bpy.context.scene.collection.objects.link(body)
    m = model_cls(body, PARTS)
    # wings first in the list so the body is drawn over their roots (the renderer sorts by depth anyway)
    for k in ("l", "r"):
        for name, part, *_ in WINGS:
            m.ellipsoid(f"{name}_rim_{k}", "rim", radii=(1, 1, 1), segments=18, rings=8)
            m.ellipsoid(f"{name}_{k}", part, radii=(1, 1, 1), segments=18, rings=8)
            for v in range(2 if name == "fore" else 1):
                m.tube(f"{name}_vein{v}_{k}", "vein", points=3)
    for i in range(RIBS):                         # the crystal ribcage: upright shards round the heart
        m.cone(f"rib_up{i}", "body", segments=5)
        m.cone(f"rib_dn{i}", "body", segments=5)
    m.cone("abd_up", "body", segments=5)
    m.cone("abd_dn", "body", segments=5)
    m.ellipsoid("head", "crown", radii=(0.052, 0.056, 0.044), segments=8, rings=5)    # faceted: few segments
    m.cone("brow", "crown", segments=4)
    for k in ("l", "r"):
        m.cone(f"tuft_{k}", "crown", segments=4)
        m.ellipsoid(f"eye_{k}", "eye", radii=(0.008, 0.008, 0.008), segments=6, rings=4)
    m.ellipsoid("glow", "glow", radii=(0.048, 0.048, 0.056), segments=10, rings=6)
    m.ellipsoid("core", "core", radii=(0.026, 0.026, 0.030), segments=8, rings=6)
    for i in range(TAILS):
        m.cone(f"tail{i}", "tail", segments=4)
    for i in range(CHIPS):
        m.cone(f"chip{i}", "chip", segments=4)
    return m


def _wing(m, name, k, centre, chord, span, sweep, elev):
    """Place one flat wing pane and its rim: the root at `centre`, spreading out to the side (+Y left, -Y right)."""
    sign = 1 if k == "l" else -1
    rot = Euler((sign * elev, 0.0, sign * sweep * 0.5)).to_matrix()
    mid = centre + rot @ Vector((0.0, sign * span, 0.0))
    for obj, grow, thick in ((f"{name}_rim_{k}", 0.014, 0.006), (f"{name}_{k}", 0.0, 0.010)):
        o = m.objects[obj]
        o.location = mid
        o.rotation_mode = "XYZ"
        o.rotation_euler = Euler((sign * elev, 0.0, sign * sweep * 0.5))
        o.scale = (chord + grow, span + grow, thick)
    return rot, mid


def pose(m, t):
    a = 0.0 if t is None else 2 * math.pi * t
    moving = t is not None
    bob = 0.010 * math.sin(a) if moving else 0.0
    centre = Vector((0.0, 0.0, FLOAT_Z + bob))
    # the body: chest (two cones base to base), a narrower abdomen below and behind it
    for i in range(RIBS):
        ang = 2 * math.pi * (i + 0.5) / RIBS
        base = centre + Vector((0.050 * math.cos(ang), 0.056 * math.sin(ang), 0.0))
        lean = Vector((0.30 * math.cos(ang), 0.30 * math.sin(ang), 1.0)).normalized()
        h = HEIGHT_RIBS[i]
        m.put_segment(f"rib_up{i}", base, base + lean * h, 0.026)
        m.put_segment(f"rib_dn{i}", base, base - lean * h * 0.55, 0.026)
    abd = centre + Vector((-0.010, 0, -0.080))
    m.put_segment("abd_up", abd, abd + Vector((0.004, 0, 0.040)), 0.034)
    m.put_segment("abd_dn", abd, abd + Vector((-0.024, 0, -0.080)), 0.034)
    # the head: faceted, a brow shard over the eyes, two tall crystal ear-tufts
    head = centre + Vector((0.016, 0, 0.170))
    m.objects["head"].location = head
    m.put_segment("brow", head + Vector((0.024, 0, 0.016)), head + Vector((0.066, 0, 0.006)), 0.028, 0.014)
    for sign, k in ((1, "l"), (-1, "r")):
        m.put_segment(f"tuft_{k}", head + Vector((-0.004, 0.030 * sign, 0.026)),
                      head + Vector((-0.024, 0.085 * sign, 0.135)), 0.020, 0.012)
        m.objects[f"eye_{k}"].location = head + Vector((0.044, 0.024 * sign, 0.012))
    # the heart, glowing through the front of the chest
    heart = centre + Vector((0.012, 0, 0.040))
    pulse = 1.0 + (0.10 * math.sin(2 * a) if moving else 0.0)
    m.objects["glow"].location = heart
    m.objects["glow"].scale = (0.048 * pulse, 0.048 * pulse, 0.056 * pulse)
    m.objects["core"].location = heart + Vector((0.020, 0, 0))
    # the wings: a slow beat, the hind pair a little behind the fore pair in time
    for idx, (name, _part, chord, span, sweep, elev, rx, rz) in enumerate(WINGS):
        beat = BEAT * math.sin(a - 0.5 * idx) if moving else 0.0
        for sign, k in ((1, "l"), (-1, "r")):
            root = centre + Vector((rx, 0.030 * sign, rz))
            rot, mid = _wing(m, name, k, root, chord, span, sweep, elev + beat)
            # the leading: veins from the root out across the pane
            veins = [(0.30, 0.95), (-0.35, 0.80)] if name == "fore" else [(0.0, 0.90)]
            for v, (cx, reach) in enumerate(veins):
                pts = [root + rot @ Vector((cx * chord * u, sign * 2 * span * reach * u, 0.011)) for u in (0.10, 0.55, 1.0)]
                m.set_tube(f"{name}_vein{v}_{k}", [tuple(p) for p in pts], [0.006] * 3)
    # the tail shards trail under it, swinging behind the bob
    for i in range(TAILS):
        sw = 0.016 * math.sin(a - 0.9 - 0.4 * i) if moving else 0.0
        top = abd + Vector((-0.020 - 0.010 * i, (i - 1) * 0.020, -0.050 - 0.012 * i))
        m.put_segment(f"tail{i}", top, top + Vector((-0.020 + sw, (i - 1) * 0.012, -0.055 + 0.008 * i)), 0.012)
    # a slow ring of small white chips round the chest
    for i in range(CHIPS):
        ang = 2 * math.pi * i / CHIPS + a / 2
        mid = centre + Vector((0.105 * math.cos(ang), 0.105 * math.sin(ang), -0.050 + 0.012 * math.sin(a + i)))
        d = Vector((math.cos(ang + 1.6), math.sin(ang + 1.6), 0.5)).normalized()
        m.put_segment(f"chip{i}", mid - d * 0.012, mid + d * 0.016, 0.008)


def assign_depth_parts(m, depth_of):
    return None
