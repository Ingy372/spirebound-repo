"""Glasswing: the oldest shardling, the Mystic's addon-2 hunt in the Shard Fields (quests.lua: "The owls left the Shard
Fields when the oldest shardling woke"; it only stirs when its brood is thinned). A money monster (ART_REQUESTS.md
Batch 15 / roadmap N6). Until now it wore the Prism Shardling's look.

Identity (art/CRAWLER_RULES.md step 1):
  Coat:      sea-glass green and frost white (the Field Shardling is pale blue, the Prism Shardling rainbow), each glass
             pane framed in dark teal leading like a window, a warm rose-gold heart glowing in its chest.
  Signature: two pairs of great glass wings, a moth's or an owl's spread, every pane rimmed, veined and lit along its
             upper edge, with a glint that slides across the glass as it beats; owl-like ear-tufts of tall crystal,
             a hooked crystal beak and two warm eyes that catch the light.
  Attitude:  old, calm and watchful: it hangs upright in the air with its head up, wings breathing open and shut,
             crystal talons tucked under it, a trail of small tail-shards drifting below.
Look-alike: Tibia's Wisp (a floating light) and its Crystal Spider (crystal on a body): ours is a winged crystal
spirit, upright like an owl, with leaded glass wings neither of them has.

Detail (art/DETAIL_RULES.md):
  1. A winged crystal owl-spirit: a faceted head with ear-tufts, a hooked beak and lit eyes; a ruff of feather-shards
     at the neck; a body of three stacked faceted segments with rows of small feather-shards down its front and the
     glowing heart; two crystal legs with three talons each; four wings; tail shards; a ring of chips.
  3. No smooth balls: the head and segments are low-facet shapes; the feathers are small shards.
  4. Lines: three veins on each forewing, two on each hindwing (the window leading), darker than the rim.
  5. Marks in three sizes: big wing panes, medium rims, ruff and feather rows, small chips, talons, eye glints.
  7. Rims: every wing a dark teal rim with a bright edge along its leading (upper) side; the heart a soft glow.
"""
from __future__ import annotations

import math

from mathutils import Euler, Vector

NAME = "glasswing"
WALK_FRAMES = 8
PALETTE = "glasswing"
HEIGHT_SHEAR = 0.30          # the tilted monster camera of the bosses: it hangs upright, so show its front
LEAN = 0.0
REFERENCE = "look_294.png"   # Tibia's Wisp (comparison only, never shipped)
SIZE = 1.40
GROUND_STRETCH = 1.4
AUTO_PLACE = (1, 1)
LEG_PARTS = []               # it floats: no walking legs (the talons hang tucked under it)
HEAD_PARTS = ["crown", "eye", "core", "glow"]
SIGNATURE = ["wing", "rim"]
CHECK = {"size": (0.85, 2.40), "head": 0.05, "eye": 1}
PIXEL_RULES = {
    "weight": {"core": 4.0, "glow": 1.2, "eye": 9.0, "chip": 3.0, "vein": 3.2, "rim": 2.6, "crown": 2.0, "tail": 1.8,
               "body": 1.6, "wing": 1.0, "wing2": 1.0, "edge": 3.6, "glint": 7.0, "claw": 3.0},
    "thin": {"core": 3, "eye": 2, "chip": 2, "vein": 2, "rim": 2, "crown": 2, "tail": 2, "edge": 2, "glint": 2, "claw": 2},
    "soft": [["core", "glow"], ["wing", "vein", "edge", "glint"], ["wing2", "vein", "edge", "glint"]],
    "no_outline": ["glint"],
    "fur": [],
    "texture": {"body": [0.40, 0.0], "wing": [0.30, 0.0], "wing2": [0.30, 0.0], "crown": [0.4, 0.0], "tail": [0.4, 0.0]},
    "bands": [0.34, 0.45, 0.55, 0.64, 0.73, 0.82, 0.90],
    "selout": ["body", "crown", "tail"],
}

PARTS = ["none", "core", "glow", "body", "crown", "wing", "wing2", "rim", "vein", "tail", "chip", "eye", "edge",
         "glint", "claw"]

SCALE = 2.0
FLOAT_Z = 0.20
CHIPS = 6
TAILS = 3
RUFF = 7
FEATHERS = [(-0.025, 0.040), (0.025, 0.040), (0.0, 0.005), (-0.030, -0.030), (0.030, -0.030), (0.0, -0.065)]
# (name, part, chord radius, span radius, sweep, base elevation, x offset of the root, z offset of the root, veins)
WINGS = [("fore", "wing", 0.066, 0.130, 1.20, 1.00, -0.050, 0.090, [(0.45, 0.95), (0.0, 0.88), (-0.45, 0.75)]),
         ("hind", "wing2", 0.052, 0.100, 1.80, 0.70, -0.060, 0.030, [(0.30, 0.90), (-0.35, 0.75)])]
BEAT = 0.26                  # the wings breathe open and shut; the body only bobs a pixel


def build(model_cls, facing):
    import bpy
    body = bpy.data.objects.new("GlassScale", None)
    body.parent = facing
    body.scale = (SCALE, SCALE, SCALE)
    bpy.context.scene.collection.objects.link(body)
    m = model_cls(body, PARTS)
    for k in ("l", "r"):
        for name, part, *_rest, veins in WINGS:
            m.ellipsoid(f"{name}_rim_{k}", "rim", radii=(1, 1, 1), segments=18, rings=8)
            m.ellipsoid(f"{name}_{k}", part, radii=(1, 1, 1), segments=18, rings=8)
            for v in range(len(veins)):
                m.tube(f"{name}_vein{v}_{k}", "vein", points=3)
            m.tube(f"{name}_edge_{k}", "edge", points=5)
        m.ellipsoid(f"glint_{k}", "glint", radii=(0.010, 0.010, 0.006), segments=6, rings=4)
    # the body: three stacked low-facet segments, a ruff, rows of feather shards down the front
    m.ellipsoid("seg0", "body", radii=(0.060, 0.064, 0.055), segments=7, rings=5)
    m.ellipsoid("seg1", "body", radii=(0.050, 0.054, 0.045), segments=7, rings=5)
    m.ellipsoid("seg2", "body", radii=(0.034, 0.036, 0.040), segments=6, rings=4)
    for i in range(RUFF):
        m.cone(f"ruff{i}", "crown", segments=4)
    for i in range(len(FEATHERS)):
        m.cone(f"feather{i}", "tail", segments=4)
    # the head: low-facet, ear-tufts, a hooked beak, eyes that catch the light
    m.ellipsoid("head", "crown", radii=(0.060, 0.064, 0.050), segments=8, rings=5)
    m.cone("brow", "crown", segments=4)
    m.cone("beak", "claw", segments=4)
    for k in ("l", "r"):
        m.cone(f"tuft_{k}", "crown", segments=4)
        m.ellipsoid(f"eye_{k}", "eye", radii=(0.013, 0.013, 0.013), segments=6, rings=4)
        m.ellipsoid(f"eyeglint_{k}", "glint", radii=(0.005, 0.005, 0.005), segments=4, rings=3)
        # crystal legs with three talons each, tucked under the body
        m.capsule(f"leg_{k}", "body", segments=5)
        for j in range(3):
            m.cone(f"talon_{k}{j}", "claw", segments=4)
    m.ellipsoid("glow", "glow", radii=(0.040, 0.040, 0.048), segments=10, rings=6)
    m.ellipsoid("core", "core", radii=(0.024, 0.024, 0.028), segments=8, rings=6)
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


def _far_side(m):
    """+1 when the creature's left (+Y) points away from the camera (facing east), -1 facing west, 2 facing N, 0 S.
    Read from the rig's "Facing" empty, the same way humanoid.pose finds the direction."""
    o = m.facing
    while o is not None and not o.name.startswith("Facing"):
        o = o.parent
    if o is None:
        return 0
    c, sn = math.cos(o.rotation_euler.z), math.sin(o.rotation_euler.z)
    if sn > 0.7:
        return 2                                   # facing north: the face is turned away, both eyes hidden
    return 1 if c > 0.7 else (-1 if c < -0.7 else 0)


def pose(m, t):
    a = 0.0 if t is None else 2 * math.pi * t
    moving = t is not None
    bob = 0.016 * math.sin(a) if moving else 0.0                  # a pixel up and down with the beat
    centre = Vector((0.0, 0.0, FLOAT_Z + bob))
    # the body segments, the heart in front of the top one
    m.objects["seg0"].location = centre + Vector((0.000, 0, 0.060))
    m.objects["seg1"].location = centre + Vector((-0.008, 0, -0.010))
    m.objects["seg2"].location = centre + Vector((-0.020, 0, -0.070))
    heart = centre + Vector((0.040, 0, 0.040))
    pulse = 1.0 + (0.10 * math.sin(2 * a) if moving else 0.0)
    m.objects["glow"].location = heart
    m.objects["glow"].scale = (0.040 * pulse, 0.040 * pulse, 0.048 * pulse)
    m.objects["core"].location = heart + Vector((0.016, 0, 0))
    # feather shards in rows down the front of the lower segments, pointing down
    for i, (y, z) in enumerate(FEATHERS):
        q = centre + Vector((0.046 - 0.006 * abs(z) * 10, y, z - 0.005))
        m.put_segment(f"feather{i}", q, q + Vector((0.010, y * 0.2, -0.034)), 0.014, 0.007)
    # a ruff of feather-shards round the neck, pointing out and down
    neck = centre + Vector((0.004, 0, 0.115))
    for i in range(RUFF):
        ang = -2.2 + 4.4 * i / (RUFF - 1)               # round the front and sides, open at the back
        d = Vector((math.cos(ang), math.sin(ang) * 1.1, -0.55)).normalized()
        q = neck + Vector((0.040 * math.cos(ang), 0.046 * math.sin(ang), 0.0))
        m.put_segment(f"ruff{i}", q, q + d * 0.040, 0.014, 0.008)
    # the head: faceted, a brow shard, a hooked beak, eyes with a glint, two tall ear-tufts
    head = centre + Vector((0.016, 0, 0.180))
    m.objects["head"].location = head
    m.put_segment("brow", head + Vector((0.026, 0, 0.044)), head + Vector((0.066, 0, 0.036)), 0.034, 0.012)
    m.put_segment("beak", head + Vector((0.054, 0, 0.010)), head + Vector((0.080, 0, -0.026)), 0.013, 0.010)
    for sign, k in ((1, "l"), (-1, "r")):
        m.put_segment(f"tuft_{k}", head + Vector((-0.004, 0.032 * sign, 0.028)),
                      head + Vector((-0.024, 0.088 * sign, 0.140)), 0.022, 0.012)
        eye = head + Vector((0.040, 0.042 * sign, 0.026))
        m.objects[f"eye_{k}"].location = eye
        m.objects[f"eyeglint_{k}"].location = eye + Vector((0.010, 0.002 * sign, 0.006))
        # seen from the side, the far eye would sit on the skyline as a stray dot: tuck it away (one eye, F5)
        side = _far_side(m)
        far = side == sign or side == 2
        m.objects[f"eye_{k}"].scale = (0.0005,) * 3 if far else (0.013,) * 3
        m.objects[f"eyeglint_{k}"].scale = (0.001,) * 3 if far else (0.005,) * 3
    # the talons, tucked under the body, flexing a little with the beat
    flex = 0.008 * math.sin(a + 1.0) if moving else 0.0
    for sign, k in ((1, "l"), (-1, "r")):
        hip = centre + Vector((0.010, 0.026 * sign, -0.060))
        foot = hip + Vector((0.024 + flex, 0.010 * sign, -0.060))
        m.put_segment(f"leg_{k}", hip, foot, 0.011)
        for j in range(3):
            spread = (j - 1) * 0.014
            m.put_segment(f"talon_{k}{j}", foot, foot + Vector((0.020 - abs(spread) * 0.4, spread + 0.004 * sign, -0.016)), 0.008)
    # the wings breathe open and shut, the hind pair a little behind the fore pair in time
    for idx, (name, _part, chord, span, sweep, elev, rx, rz, veins) in enumerate(WINGS):
        beat = BEAT * math.sin(a - 0.5 * idx) if moving else 0.0
        for sign, k in ((1, "l"), (-1, "r")):
            root = centre + Vector((rx, 0.030 * sign, rz))
            rot, mid = _wing(m, name, k, root, chord, span, sweep, elev + beat)
            for v, (cx, reach) in enumerate(veins):
                pts = [root + rot @ Vector((cx * chord * u, sign * 2 * span * reach * u, 0.011)) for u in (0.10, 0.55, 1.0)]
                m.set_tube(f"{name}_vein{v}_{k}", [tuple(p) for p in pts], [0.006] * 3)
            # the bright edge along the leading (upper) side of the pane
            pts = []
            for u in (0.12, 0.32, 0.52, 0.72, 0.90):
                yl = 2 * span * u
                xl = chord * math.sqrt(max(0.0, 1 - (2 * u - 1) ** 2)) * 0.88
                pts.append(root + rot @ Vector((xl, sign * yl, 0.012)))
            m.set_tube(f"{name}_edge_{k}", [tuple(p) for p in pts], [0.007] * 5)
            if name == "fore":
                # a glint sliding out along the glass through the beat
                u = 0.60 if not moving else 0.20 + 0.70 * ((t + (0.0 if k == "l" else 0.5)) % 1.0)
                g = root + rot @ Vector((0.25 * chord, sign * 2 * span * u, 0.013))
                m.objects[f"glint_{k}"].location = g
    # the tail shards drift under it, swinging behind the bob and side to side
    abd = centre + Vector((-0.020, 0, -0.100))
    for i in range(TAILS):
        sw = 0.026 * math.sin(a - 0.9 - 0.5 * i) if moving else 0.0
        side = 0.012 * math.sin(a * 0.5 + i) if moving else 0.0
        top = abd + Vector((-0.020 - 0.010 * i, (i - 1) * 0.022, -0.020 - 0.012 * i))
        m.put_segment(f"tail{i}", top, top + Vector((-0.020 + sw, (i - 1) * 0.014 + side, -0.060 + 0.008 * i)), 0.012)
    # a slow ring of small white chips round the body, drifting up and down
    for i in range(CHIPS):
        ang = 2 * math.pi * i / CHIPS + a / 2
        mid = centre + Vector((0.110 * math.cos(ang), 0.110 * math.sin(ang), -0.050 + 0.018 * math.sin(a + i)))
        d = Vector((math.cos(ang + 1.6), math.sin(ang + 1.6), 0.5)).normalized()
        m.put_segment(f"chip{i}", mid - d * 0.012, mid + d * 0.016, 0.008)


def assign_depth_parts(m, depth_of):
    return None
