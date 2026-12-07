"""The Unfinished: the hidden boss of the Sealed Cut under the Old Quarry (secret s15; adventure design: "a half-carved
stone giant"; trophy "Unfinished Hand"). A money monster (ART_REQUESTS.md Batch 15 / roadmap N6). Until now it wore
the Granite Warden's look. Built on humanoid.py at the Underkeeper's 2x2 boss size.

Story in the stone: the old masons began a guardian giant, sealed the cut before it was done, and it woke anyway.
Its right half is finished statue work; its left half is still the raw block it was cut from, with the mason's chisel
still driven into the rough shoulder and the hoisting rope still slung round it.

Identity (art/OUTFIT_RULES.md step 1; a monster, so no class-outfit signature):
  Silhouette: a broad, heavy giant leaning forward; the right arm a carved, muscled statue arm with an open hand,
              the left arm a lumpy uncut boulder ending in a huge rough fist that hangs near the knee; a raw rock
              hump over the left shoulder with an iron chisel sticking out of it; the back of the head still block.
  Colours:    pale cream dressed limestone (finished half), raw ochre quarry rock (unfinished half), rough-hewn tan
              legs, molten-amber glowing mason's marks and eyes, black iron chisel and wedges, a hemp rope.
              (Tibia's Stone Golem is grey-brown lumps; our Granite Warden is pink-grey with gold.)
  Signature:  the glowing mason's marks (the three marks the players rubbed to open the cut) and the raw rough half.
  Attitude:   slow, heavy, lopsided: the boulder fist drags its shoulder down and swings late.
Look-alike: Tibia's Behemoth for a 2x2 giant's size, its Stone Golem for "living stone": ours is a man-shaped
statue caught half-made, not a lump of rock or a beast.

Detail (art/DETAIL_RULES.md):
  1. A statue giant: a carved face (brow ridge, nose, jaw, glowing eyes), carved chest and shoulder with chisel-line
     seams, a raw boulder half in 3-4 lumps, two-part limbs with block feet, tools left in the stone, a rope.
  3. No smooth balls: the torso has a chest plate, a belly and a raw flank; the fist is three lumps; the head has a
     jaw and a rough block behind it.
  4. Lines: the chest's centre seam and a pectoral line, a crack down the raw flank, chisel grooves on the block head.
  5. Marks in three sizes: big raw lumps, a medium rope band, small glowing marks, iron wedges and the chisel.
  7. Rims: the carved cuff at the right wrist, the rope edge, the chisel's flared striking head.
"""
from __future__ import annotations

import math

from mathutils import Euler, Vector

import humanoid as H

NAME = "the_unfinished"
WALK_FRAMES = 8
PALETTE = "the_unfinished"
REFERENCE = "look_55.png"     # Tibia's Behemoth: the size bar for a 2x2 boss (comparison only, never shipped)
HEIGHT_SHEAR = 0.30
LEAN = 0.0
AUTO_PLACE = (1, 1)
SIZE = 1.06                   # a giant: broader and heavier than the Underkeeper, near the Behemoth's bulk
SIGNATURE = ["mark", "rough"]
HEAD_PARTS = ["skin", "eye", "brow", "nose", "hair"]
LEG_PARTS = ["leg_a", "leg_b", "boot_a", "boot_b"]
CHECK = {"size": (0.80, 1.35), "head": 0.05, "legs_side": 0.04, "legs_updown": 0.02, "eye": 1}

PARTS = H.PARTS + ["rough", "seam", "mark", "tool", "haft"]
PIXEL_RULES = H.pixel_rules(
    weight={"eye": 9.0, "mark": 5.0, "seam": 2.6, "tool": 3.0, "haft": 2.4, "rough": 1.2, "belt": 2.4, "buckle": 3.0},
    thin={"mark": 2, "seam": 2, "tool": 2, "haft": 2, "belt": 2},
    soft=[["torso", "seam", "mark"], ["rough", "seam"], ["arm_a", "rough"], ["skin", "hair", "strand"],
          ["tool", "haft"]],
    texture={"torso": [0.30, 0.20], "skin": [0.25, 0.10], "arm_b": [0.30, 0.15], "rough": [0.65, 0.45],
             "arm_a": [0.65, 0.45], "hair": [0.65, 0.45], "leg_a": [0.55, 0.35], "leg_b": [0.55, 0.35],
             "boot_a": [0.6, 0.4], "boot_b": [0.6, 0.4]},
    selout=["rough", "arm_a", "torso"],
    no_outline=["mark"],
)

SPEC = H.spec(
    body_scale=(1.48, 1.50, 1.36), beast=True,
    hip_z=0.44, hip_y=0.100, thigh=0.22, shin=0.22, leg_r=0.066,
    torso_z=0.72, torso_r=(0.165, 0.235, 0.215),
    shoulder_y=0.255, shoulder_z=0.875, upper_arm=0.22, forearm=0.22, arm_r=0.060,
    head_z=1.000, head_r=(0.114, 0.106, 0.120),
    eye=(0.058, 0.030), eye_r=(0.018, 0.018, 0.014),
    cap=(-0.075, 0.000), cap_r=(0.072, 0.094, 0.096), strands=(-1.1, 0.0, 1.1),     # the uncut block behind the head
    boot_h=0.06, boot_r=0.070, foot_r=(0.095, 0.064, 0.046),
    stride=0.10, lift=0.034, bob=0.026, arm_swing=0.07, belt_z=0.540,
)
MARKS = [  # three mason's marks on the carved chest: (y, z) centre on the chest, glyph as strokes in (dy, dz)
    (-0.105, 0.070, [((-0.025, -0.022), (0.0, 0.026)), ((0.0, 0.026), (0.025, -0.022))]),      # an arrowhead
    (-0.020, 0.000, [((-0.024, 0.0), (0.024, 0.0)), ((0.0, -0.026), (0.0, 0.026))]),           # a cross
    (-0.100, -0.075, [((-0.022, 0.020), (0.022, 0.020)), ((0.022, 0.020), (0.0, -0.022)), ((0.0, -0.022), (-0.022, 0.020))]),
    (0.0, 0.0, [((-0.030, -0.028), (0.0, 0.030)), ((0.0, 0.030), (0.030, -0.028)), ((-0.018, -0.004), (0.018, -0.004))]),  # the raw block's mark
    (0.0, 0.0, [((-0.026, 0.0), (0.026, 0.0)), ((0.0, -0.028), (0.0, 0.028))]),                  # the back
]
WEDGES = 2


def build(model_cls, facing):
    m = H.build(model_cls, facing, SPEC, PARTS)
    m.set_part("neck", "skin")
    m.set_part("hand_l", "rough")                   # no hand on the uncut side: the fist lumps replace it
    m.set_part("cuff_l", "rough")
    m.ellipsoid("jaw", "skin", radii=(0.070, 0.082, 0.040), segments=12, rings=6)
    m.ellipsoid("browridge", "brow", radii=(0.040, 0.090, 0.020), segments=12, rings=6)
    # the finished half: a carved chest plate and a squared belly over the torso
    m.ellipsoid("chest", "torso", radii=(0.070, 0.150, 0.110), segments=16, rings=8)
    m.ellipsoid("belly", "torso", radii=(0.120, 0.170, 0.090), segments=16, rings=8)
    m.ellipsoid("pec_r", "torso", radii=(0.060, 0.090, 0.060), segments=12, rings=6)
    m.ellipsoid("delt_r", "arm_b", radii=(0.062, 0.066, 0.058), segments=12, rings=8)
    # the unfinished half: raw lumps over the left flank and shoulder, and the boulder fist
    m.ellipsoid("flank", "rough", radii=(0.150, 0.130, 0.200), segments=14, rings=8)
    m.ellipsoid("hump", "rough", radii=(0.105, 0.115, 0.090), segments=12, rings=8)
    m.ellipsoid("hump2", "rough", radii=(0.070, 0.075, 0.060), segments=10, rings=6)
    for i in range(3):
        m.ellipsoid(f"fist{i}", "rough", radii=(0.080, 0.070, 0.075), segments=12, rings=6)
    m.ellipsoid("hip_lump", "rough", radii=(0.080, 0.090, 0.070), segments=10, rings=6)
    # lines: the chest seam, a pectoral line, a crack down the raw flank
    m.tube("seam_mid", "seam", points=4)
    m.tube("seam_pec", "seam", points=4)
    m.tube("crack", "seam", points=5)
    for i, (_y, _z, strokes) in enumerate(MARKS):
        for j in range(len(strokes)):
            m.capsule(f"mark{i}_{j}", "mark", segments=6)
    # the mason's chisel driven into the hump, iron wedges in the left thigh, the rope, a mallet at the right hip
    m.capsule("chisel", "tool", segments=6)
    m.frustum("chisel_head", "tool", top_ratio=1.25, segments=8)
    for i in range(WEDGES):
        m.cone(f"wedge{i}", "tool", segments=4)
    m.tube("rope", "belt", points=6)
    m.frustum("rope_knot", "buckle", top_ratio=1.0, segments=10)
    m.capsule("mallet_haft", "haft", segments=6)
    m.box("mallet_head", "haft", size=(0.080, 0.050, 0.050))
    return m


def _fist_hand(sh, a, walking):
    """The boulder fist hangs low and a little forward, swinging late and short (it is heavy)."""
    swing = 0.035 * math.sin(a + math.pi - 0.6) if walking else 0.0
    return sh + Vector((0.050 + swing, 0.070, -0.420))


def pose(m, t):
    p = H.pose(m, t, hands={"l": _fist_hand})
    up, head, torso, a, walking = p["up"], p["head"], p["torso"], p["a"], p["walking"]
    hr, tr = SPEC["head_r"], SPEC["torso_r"]
    # the head pushed forward a little and set low between the shoulders (a giant's neck)
    fwd = Vector((0.040, 0, -0.020))
    for name in ("head", "cap", "nose", "eye_l", "eye_r", "brow_l", "brow_r"):
        m.objects[name].location = m.objects[name].location + fwd
    for i in range(len(SPEC["strands"])):
        sp = m.objects[f"strand{i}"].data.splines[0]
        for pt in sp.points:
            pt.co = (pt.co[0] + fwd.x, pt.co[1], pt.co[2] + fwd.z, 1.0)
    head = head + fwd
    m.put_segment("neck", torso + Vector((0.020, 0, tr[2] * 0.70)), head - Vector((0.010, 0, 0.040)), 0.062)
    m.objects["jaw"].location = head + Vector((0.040, 0, -0.080))
    m.objects["browridge"].location = head + Vector((hr[0] * 0.80, 0, 0.040))
    # carved chest, belly and the right shoulder's muscle
    m.objects["chest"].location = torso + Vector((tr[0] * 0.62, -0.040, 0.070))
    m.objects["belly"].location = torso + Vector((tr[0] * 0.30, -0.010, -0.110))
    m.objects["pec_r"].location = torso + Vector((tr[0] * 0.70, -0.110, 0.080))
    m.objects["delt_r"].location = p["shoulder_r"] + Vector((0.0, -0.010, 0.010))
    # the raw half: flank, hump over the shoulder, a lump at the left hip
    m.objects["flank"].location = torso + Vector((-0.010, 0.140, 0.000))
    m.objects["flank"].rotation_mode = "XYZ"
    m.objects["flank"].rotation_euler = Euler((0.25, 0.10, 0.0))
    m.objects["hump"].location = p["shoulder_l"] + Vector((-0.020, 0.030, 0.010))
    m.objects["hump2"].location = p["shoulder_l"] + Vector((-0.100, -0.020, 0.020))
    m.objects["hip_lump"].location = Vector((0.010, 0.150, SPEC["hip_z"] + 0.040)) + up
    # the boulder fist: three lumps round the hand
    hand, d = p["hand_l"], p["arm_dir_l"]
    for i, off in enumerate((Vector((0.0, 0.0, 0.0)), Vector((0.040, 0.020, -0.040)), Vector((-0.030, -0.030, -0.030)))):
        m.objects[f"fist{i}"].location = hand + d * 0.040 + off
    # lines
    c = torso + Vector((tr[0] * 1.04, -0.020, 0.0))
    m.set_tube("seam_mid", [tuple(c + Vector((0.006 * (1 - k / 3), 0, 0.150 - 0.100 * k))) for k in range(4)], [0.007] * 4)
    m.set_tube("seam_pec", [tuple(torso + Vector((tr[0] * 1.02 - 0.010 * abs(k - 1.5), -0.050 - 0.040 * k, 0.040 - 0.008 * k)))
                            for k in range(4)], [0.007] * 4)
    m.set_tube("crack", [tuple(torso + Vector((tr[0] * 0.90, 0.120 + 0.020 * (k % 2), 0.130 - 0.070 * k))) for k in range(5)],
               [0.008] * 5)
    # the glowing mason's marks: three on the carved chest, one on the raw block, one on the back
    hump = m.objects["hump"].location
    places = [torso + Vector((tr[0] * 1.10, y, z)) for y, z, _s in MARKS[:3]]
    places += [hump + Vector((-0.010, 0.112, 0.000)), torso + Vector((-tr[0] * 1.06, -0.110, 0.080))]
    for i, (_y, _z, strokes) in enumerate(MARKS):
        base = places[i]
        if i == 3:                                      # on the hump's outer side: strokes lie in x-z
            for j, ((y0, z0), (y1, z1)) in enumerate(strokes):
                m.put_segment(f"mark{i}_{j}", base + Vector((y0, 0, z0)), base + Vector((y1, 0, z1)), 0.012)
            continue
        for j, ((y0, z0), (y1, z1)) in enumerate(strokes):
            m.put_segment(f"mark{i}_{j}", base + Vector((0, y0, z0)), base + Vector((0, y1, z1)), 0.011)
    # the chisel driven into the hump, pointing up, out and back, its striking end mushroomed from the mallet
    tip = hump + Vector((-0.010, 0.050, 0.030))
    out = tip + Vector((-0.120, 0.060, 0.010))
    m.put_segment("chisel", tip, out, 0.014)
    H.frustum(m, "chisel_head", out, (0.020, 0.020), 0.030, rot=(-0.95, -0.55, 0.0))
    # iron wedges driven into the left thigh's crack
    knee, hip = p["knee_l"], p["hip_l"]
    for i in range(WEDGES):
        q = hip + (knee - hip) * (0.35 + 0.30 * i) + Vector((0.050, 0.030, 0.0))
        m.put_segment(f"wedge{i}", q, q + Vector((0.050, 0.012, 0.010)), 0.020, 0.004)
    # the hoisting rope: slung from the right shoulder across the chest to the raw left hip
    s0 = p["shoulder_r"] + Vector((0.040, 0.020, 0.040))
    s1 = Vector((tr[0] * 1.05, 0.120, SPEC["belt_z"] + 0.010)) + up
    pts = [s0 + (s1 - s0) * (k / 5) + Vector((0.030 * math.sin(math.pi * k / 5), 0, 0)) for k in range(6)]
    m.set_tube("rope", [tuple(q) for q in pts], [0.018] * 6)
    H.frustum(m, "rope_knot", s1 + Vector((0.010, 0.020, -0.012)), (0.030, 0.030), 0.024, rot=(0.0, 1.57, 0.0))
    # a mason's mallet hanging from the rope at the right hip, swinging a little behind the step
    sw = 0.020 * math.sin(p["lagged"]) if walking else 0.0
    top = Vector((0.050, -0.205, SPEC["belt_z"] - 0.010)) + up
    low = top + Vector((sw, -0.010, -0.150))
    m.put_segment("mallet_haft", top, low, 0.012)
    mh = m.objects["mallet_head"]
    mh.location = low + Vector((0, 0, -0.020))
    mh.rotation_mode = "XYZ"
    mh.rotation_euler = Euler((0.0, 0.0, 0.0))


def assign_depth_parts(m, depth_of):
    return None
