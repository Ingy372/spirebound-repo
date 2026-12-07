"""The Unfinished: the hidden boss of the Sealed Cut under the Old Quarry (secret s15; adventure design: "a half-carved
stone giant"; trophy "Unfinished Hand"). A money monster (ART_REQUESTS.md Batch 15 / roadmap N6). Until now it wore
the Granite Warden's look. Built on humanoid.py at the Underkeeper's 2x2 boss size.

Story in the stone: the old masons began a guardian giant in the likeness of an armoured warden, sealed the cut before
it was done, and it woke anyway. Its right half is finished statue armour, its left half still the raw block, and the
masons' props, cramps and rods are still in it.

Identity (art/OUTFIT_RULES.md step 1; a monster, so no class-outfit signature):
  Silhouette: a broad, heavy armoured giant leaning forward; a carved empty helm with ONE lit eye and a crooked jaw
              plate that does not fit; a layered stone pauldron on the right; on the left a raw rock hump with two
              iron armature rods sticking out of it and the mason's chisel still driven in; a raw arm with sinews and
              a huge rough hand; a timber prop where the left shin was never carved; a loose plate hanging off the
              left hip on an iron strap.
  Colours:    grey-white dressed limestone plates with pale rim highlights, raw rust-ochre rock, dark grey-brown
              rough-hewn legs, black iron cramps, rivets, rods and bands, a pale timber prop, a hemp rope, molten-amber
              glowing eye and mason's marks. (Tibia's Stone Golem is grey-brown lumps; our Granite Warden pink-grey.)
  Signature:  the glowing mason's marks and the raw half (with its rods and the timber prop).
  Attitude:   lopsided and relentless: it drags the propped leg, the whole body dips onto the prop at every step.
Look-alike: Tibia's Behemoth for a 2x2 giant's size and surface detail, its Stone Golem for "living stone": ours is a
statue warden caught half-made, not a lump of rock or a beast.

Detail (art/DETAIL_RULES.md):
  1. An armoured statue: helm with visor slit, brow ridge, one lit eye and an ember in a cracked socket, a jaw plate;
     chest plate, pauldron and tasset plates with rims; iron cramps and rivets at every plate join; a raw arm with
     sinews and a hand (palm, four knuckles, thumb); legs with knee plates; the timber prop with iron bands.
  3. No smooth balls: plates are boxes and flattened shapes laid over the body; the hand is ten pieces.
  4. Lines: the visor slit, a crack across the helm, plate seams, three sinews down the raw arm, a crack on the flank.
  5. Marks in three sizes: big plates and raw lumps, medium rope and straps, small rivets, cramps and glowing marks.
  7. Rims: a pale rim along the top edge of the chest plate and pauldron, the helm crest, the hanging plate's edge.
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
LEG_PARTS = ["leg_a", "leg_b", "boot_a", "boot_b", "haft"]   # haft: the timber prop shin
CHECK = {"size": (0.80, 1.35), "head": 0.05, "legs_side": 0.04, "legs_updown": 0.02, "eye": 1}

PARTS = H.PARTS + ["rough", "seam", "mark", "tool", "haft", "plate", "rim"]
PIXEL_RULES = H.pixel_rules(
    weight={"eye": 9.0, "mark": 5.0, "seam": 2.8, "tool": 3.2, "haft": 2.2, "rough": 1.2, "belt": 2.4, "buckle": 3.0,
            "plate": 1.6, "rim": 3.5},
    thin={"mark": 2, "seam": 2, "tool": 2, "haft": 2, "belt": 2, "rim": 2},
    soft=[["torso", "seam", "mark"], ["plate", "rim", "seam", "mark"], ["rough", "seam"], ["arm_a", "rough", "seam"],
          ["skin", "hair", "strand", "seam"], ["tool", "haft"]],
    texture={"torso": [0.30, 0.15], "plate": [0.25, 0.12], "skin": [0.22, 0.10], "arm_b": [0.30, 0.15],
             "rough": [0.60, 0.40], "arm_a": [0.55, 0.35], "hair": [0.60, 0.40], "leg_a": [0.55, 0.40],
             "leg_b": [0.55, 0.40], "boot_a": [0.6, 0.4], "boot_b": [0.6, 0.4], "haft": [0.5, 0.0]},
    selout=["rough", "arm_a", "torso", "plate"],
    no_outline=["mark"],
)

SPEC = H.spec(
    body_scale=(1.48, 1.50, 1.36), beast=True,
    hip_z=0.44, hip_y=0.100, thigh=0.22, shin=0.22, leg_r=0.066,
    torso_z=0.72, torso_r=(0.165, 0.235, 0.215),
    shoulder_y=0.255, shoulder_z=0.875, upper_arm=0.22, forearm=0.22, arm_r=0.060,
    head_z=1.000, head_r=(0.114, 0.106, 0.120),
    eye=(0.058, 0.030), eye_r=(0.026, 0.026, 0.019),
    cap=(-0.085, -0.010), cap_r=(0.060, 0.086, 0.086), strands=(-1.1, 0.0, 1.1),     # the uncut block behind the helm
    boot_h=0.06, boot_r=0.070, foot_r=(0.095, 0.064, 0.046),
    stride=0.10, lift=0.040, bob=0.020, arm_swing=0.07, belt_z=0.540,
)
MARKS = [  # mason's marks: (y, z) on the chest plate, strokes in (dy, dz)
    (-0.090, 0.040, [((-0.022, -0.020), (0.0, 0.024)), ((0.0, 0.024), (0.022, -0.020))]),      # an arrowhead
    (-0.030, -0.060, [((-0.022, 0.0), (0.022, 0.0)), ((0.0, -0.024), (0.0, 0.024))]),          # a cross
    (0.0, 0.0, [((-0.030, -0.028), (0.0, 0.030)), ((0.0, 0.030), (0.030, -0.028)), ((-0.018, -0.004), (0.018, -0.004))]),  # raw block
    (0.0, 0.0, [((-0.026, 0.0), (0.026, 0.0)), ((0.0, -0.028), (0.0, 0.028))]),                  # the back
]
RIVETS = 7
LEGS = {"thigh_l", "shin_l", "bootleg_l", "bootcuff_l", "foot_l", "sole_l", "thigh_r", "shin_r", "bootleg_r",
        "bootcuff_r", "foot_r", "sole_r", "kneeplate_r", "kneeplate_l", "prop_band0", "prop_band1", "prop_foot"}


def build(model_cls, facing):
    m = H.build(model_cls, facing, SPEC, PARTS)
    m.set_part("neck", "seam")                      # a dark gap under the helm
    m.set_part("shin_l", "haft")                    # the shin never carved: a timber prop
    m.set_part("hand_l", "arm_a")
    m.set_part("cuff_l", "tool")                    # an iron band where raw wrist meets hand
    m.set_part("nose", "skin")
    # the helm: brow ridge, visor slit, crest, a crack, the crooked jaw plate
    m.ellipsoid("browridge", "plate", radii=(0.034, 0.096, 0.018), segments=12, rings=6)
    m.tube("visor", "seam", points=4)
    m.tube("crest", "rim", points=5)
    m.tube("helmcrack", "seam", points=4)
    m.box("jaw", "plate", size=(0.090, 0.150, 0.050))
    # the finished half: chest plate with a rim, a layered pauldron, a tasset over the right hip
    m.box("chestplate", "plate", size=(0.090, 0.300, 0.200))
    m.tube("chestrim", "rim", points=4)
    m.box("pauldron", "plate", size=(0.150, 0.110, 0.034))           # two layered lames: flat planes catch light
    m.box("pauldron2", "plate", size=(0.130, 0.100, 0.030))
    m.tube("pauldronrim", "rim", points=5)
    m.box("tasset", "plate", size=(0.110, 0.120, 0.120))
    m.frustum("bracer_r", "plate", top_ratio=0.85, segments=8)
    m.box("kneeplate_r", "plate", size=(0.060, 0.090, 0.080))
    m.box("kneeplate_l", "rough", size=(0.070, 0.095, 0.080))
    for i in range(RIVETS):
        m.ellipsoid(f"rivet{i}", "tool", radii=(0.014, 0.014, 0.014), segments=6, rings=4)
    for i in range(2):
        m.box(f"cramp{i}", "tool", size=(0.020, 0.060, 0.018))      # dovetail cramps bridging the plate seams
    m.tube("seam_mid", "seam", points=4)
    # the unfinished half: raw flank, hump, rods, the chisel, a raw hip and a plate hanging off on a strap
    m.ellipsoid("flank", "rough", radii=(0.150, 0.130, 0.200), segments=14, rings=8)
    m.ellipsoid("hump", "rough", radii=(0.105, 0.115, 0.090), segments=12, rings=8)
    m.ellipsoid("hump2", "rough", radii=(0.070, 0.075, 0.060), segments=10, rings=6)
    m.ellipsoid("hip_lump", "rough", radii=(0.080, 0.090, 0.070), segments=10, rings=6)
    m.tube("crack", "seam", points=5)
    for i in range(2):
        m.tube(f"rod{i}", "tool", points=3)
    m.capsule("chisel", "tool", segments=6)
    m.frustum("chisel_head", "tool", top_ratio=1.25, segments=8)
    m.box("hangplate", "plate", size=(0.020, 0.110, 0.130))
    m.tube("hangrim", "rim", points=3)
    m.capsule("strap", "tool", segments=6)
    # the raw arm: sinews, and a hand of palm, four knuckles and a thumb
    for i in range(3):
        m.tube(f"sinew{i}", "seam", points=4)
    m.ellipsoid("palm", "arm_a", radii=(0.070, 0.060, 0.075), segments=12, rings=6)
    for i in range(4):
        m.ellipsoid(f"knuckle{i}", "arm_a", radii=(0.030, 0.026, 0.030), segments=8, rings=6)
        m.capsule(f"finger{i}", "arm_a", segments=6)
    m.capsule("thumb", "arm_a", segments=6)
    # the prop's iron bands and its block foot
    for i in range(2):
        m.frustum(f"prop_band{i}", "tool", top_ratio=1.0, segments=10)
    m.box("prop_foot", "haft", size=(0.090, 0.080, 0.030))
    for i, (_y, _z, strokes) in enumerate(MARKS):
        for j in range(len(strokes)):
            m.capsule(f"mark{i}_{j}", "mark", segments=6)
    m.tube("rope", "belt", points=6)
    m.frustum("rope_knot", "buckle", top_ratio=1.0, segments=10)
    return m


def _raw_hand(sh, a, walking):
    """The raw hand hangs low and a little forward, swinging late and short (it is heavy)."""
    swing = 0.035 * math.sin(a + math.pi - 0.6) if walking else 0.0
    return sh + Vector((0.060 + swing, 0.080, -0.400))


def _drag_left_leg(m, p, walking):
    """The propped leg: it hardly lifts and scrapes along (rebuilt after humanoid.pose placed it)."""
    s = SPEC
    hip, ankle = p["hip_l"], p["ankle_l"]
    ankle = Vector((ankle.x * 0.85, ankle.y, 0.058 + (ankle.z - 0.058) * 0.30))
    knee, ankle = H.two_bone(hip, ankle, s["thigh"], s["shin"], Vector((1, 0, 0)))
    m.put_segment("thigh_l", hip, knee, s["leg_r"] * 1.08)
    m.put_segment("shin_l", knee, ankle, s["leg_r"] * 0.62)        # the timber prop: thin and straight
    m.put_segment("bootleg_l", ankle, ankle + Vector((0, 0, 0.010)), 0.001)
    H.frustum(m, "bootcuff_l", ankle, (0.001, 0.001), 0.001)
    m.objects["foot_l"].location = ankle + Vector((0.020, 0, -0.030))
    m.objects["foot_l"].scale = (0.070, 0.055, 0.030)
    m.objects["sole_l"].location = ankle + Vector((0.020, 0, -0.050))
    for i in range(2):
        q = knee + (ankle - knee) * (0.25 + 0.45 * i)
        d = (ankle - knee).normalized()
        b = m.objects[f"prop_band{i}"]
        b.location = q
        b.rotation_mode = "QUATERNION"
        b.rotation_quaternion = d.to_track_quat("Z", "Y")
        b.scale = (s["leg_r"] * 0.62, s["leg_r"] * 0.62, 0.022)
    m.objects["prop_foot"].location = ankle + Vector((0.010, 0, -0.030))
    p["knee_l"], p["ankle_l"] = knee, ankle


def pose(m, t):
    p = H.pose(m, t, hands={"l": _raw_hand})
    up, head, torso, a, walking = p["up"], p["head"], p["torso"], p["a"], p["walking"]
    hr, tr = SPEC["head_r"], SPEC["torso_r"]
    _drag_left_leg(m, p, walking)
    # the helm pushed forward and set low between the shoulders
    fwd = Vector((0.040, 0, -0.020))
    for name in ("head", "cap", "nose", "eye_l", "eye_r", "brow_l", "brow_r"):
        m.objects[name].location = m.objects[name].location + fwd
    for i in range(len(SPEC["strands"])):
        sp = m.objects[f"strand{i}"].data.splines[0]
        for pt in sp.points:
            pt.co = (pt.co[0] + fwd.x, pt.co[1], pt.co[2] + fwd.z, 1.0)
    head = head + fwd
    m.put_segment("neck", torso + Vector((0.020, 0, tr[2] * 0.70)), head - Vector((0.010, 0, 0.040)), 0.055)
    # one lit eye (its right) and a dim ember in a cracked socket (its left)
    m.objects["eye_l"].scale = (0.017, 0.018, 0.013)
    for k in ("l", "r"):                                            # set into the helm, but standing out of its surface
        e = m.objects[f"eye_{k}"]
        e.location = head + (e.location - head) * 1.07
    for k in ("l", "r"):
        m.objects[f"brow_{k}"].scale = (0.001, 0.001, 0.001)       # the brow ridge plate replaces the brows
    m.objects["nose"].scale = (0.020, 0.010, 0.030)                 # the helm's nasal ridge
    m.objects["browridge"].location = head + Vector((hr[0] * 0.70, 0, 0.062))
    slit = head + Vector((hr[0] * 0.94, 0, -0.040))      # the mouth-guard slit under the eyes
    m.set_tube("visor", [tuple(slit + Vector((-0.020 * abs(u), u * 0.085, -0.004 * abs(u)))) for u in (-1, -0.35, 0.35, 1)],
               [0.008] * 4)
    m.set_tube("crest", [tuple(head + Vector((hr[0] * (0.9 - 0.45 * k), 0, hr[2] * (0.86 + 0.20 * math.sin(k * 0.8)))))
                         for k in range(5)], [0.017] * 5)
    m.set_tube("helmcrack", [tuple(head + Vector((hr[0] * 0.92, 0.045 + 0.012 * k, 0.080 - 0.040 * k + 0.010 * (k % 2))))
                             for k in range(4)], [0.009] * 4)
    jaw = m.objects["jaw"]
    jaw.location = head + Vector((0.050, -0.026, -0.092))              # pushed to one side: it does not fit
    jaw.rotation_mode = "XYZ"
    jaw.rotation_euler = Euler((0.28, -0.10, 0.12))
    # chest plate with a pale rim, cramps and rivets; a layered pauldron; a tasset; a bracer and knee plates
    cp = torso + Vector((tr[0] * 0.78, -0.030, 0.050))
    o = m.objects["chestplate"]
    o.location = cp
    o.rotation_mode = "XYZ"
    o.rotation_euler = Euler((0.0, -0.18, 0.0))
    m.set_tube("chestrim", [tuple(cp + Vector((0.068, y, 0.102))) for y in (-0.150, -0.050, 0.050, 0.140)], [0.009] * 4)
    m.set_tube("seam_mid", [tuple(cp + Vector((0.050, 0.010, 0.090 - 0.060 * k))) for k in range(4)], [0.007] * 4)
    shr = p["shoulder_r"]
    m.objects["pauldron"].location = shr + Vector((0.000, -0.005, -0.012))
    m.objects["pauldron2"].location = shr + Vector((0.008, -0.030, -0.048))
    for nm, rx in (("pauldron", -0.35), ("pauldron2", -0.60)):
        m.objects[nm].rotation_mode = "XYZ"
        m.objects[nm].rotation_euler = Euler((rx, 0.0, 0.0))
    m.set_tube("pauldronrim", [tuple(shr + Vector((0.075 * math.sin(u), -0.005 - 0.040 * math.cos(u), 0.008)))
                               for u in (-1.2, -0.6, 0.0, 0.6, 1.2)], [0.009] * 5)
    tas = m.objects["tasset"]
    tas.location = Vector((0.110, -0.130, SPEC["hip_z"] + 0.030)) + up
    tas.rotation_mode = "XYZ"
    tas.rotation_euler = Euler((0.0, -0.25, 0.0))
    hr_, dr = p["hand_r"], p["arm_dir_r"]
    br = m.objects["bracer_r"]
    br.location = hr_ - dr * 0.130
    br.rotation_mode = "QUATERNION"
    br.rotation_quaternion = dr.to_track_quat("Z", "Y")
    br.scale = (0.064, 0.064, 0.080)
    m.objects["kneeplate_r"].location = p["knee_r"] + Vector((0.045, 0, 0.010))
    m.objects["kneeplate_l"].location = p["knee_l"] + Vector((0.045, 0, 0.010))
    rivets = [cp + Vector((0.070, -0.135, 0.075)), cp + Vector((0.070, 0.120, 0.075)), cp + Vector((0.068, -0.135, -0.080)),
              cp + Vector((0.068, 0.120, -0.080)), shr + Vector((0.080, -0.030, 0.050)), tas.location + Vector((0.065, 0.0, 0.040)),
              head + Vector((hr[0] * 0.90, -0.060, 0.040))]
    for i, q in enumerate(rivets):
        m.objects[f"rivet{i}"].location = q
    for i, q in enumerate((cp + Vector((0.075, 0.010, 0.020)), cp + Vector((0.040, 0.160, 0.040)))):
        c = m.objects[f"cramp{i}"]
        c.location = q
        c.rotation_mode = "XYZ"
        c.rotation_euler = Euler((0.0, 0.0, 0.0 if i == 0 else 0.9))
    # the raw half
    m.objects["flank"].location = torso + Vector((-0.010, 0.140, 0.000))
    m.objects["flank"].rotation_mode = "XYZ"
    m.objects["flank"].rotation_euler = Euler((0.25, 0.10, 0.0))
    shl = p["shoulder_l"]
    hump = shl + Vector((-0.020, 0.030, 0.010))
    m.objects["hump"].location = hump
    m.objects["hump2"].location = shl + Vector((-0.100, -0.020, 0.020))
    m.objects["hip_lump"].location = Vector((0.010, 0.150, SPEC["hip_z"] + 0.040)) + up
    m.set_tube("crack", [tuple(torso + Vector((tr[0] * 0.90, 0.120 + 0.020 * (k % 2), 0.130 - 0.070 * k))) for k in range(5)],
               [0.008] * 5)
    # two bent armature rods out of the hump, and the chisel driven in pointing back
    for i, (d0, d1) in enumerate(((Vector((-0.050, 0.030, 0.050)), Vector((-0.060, 0.010, -0.010))),
                                   (Vector((-0.030, 0.070, 0.020)), Vector((-0.050, 0.050, -0.030))))):
        a0 = hump + Vector((0.0, 0.010 * i, 0.040))
        a1 = a0 + d0
        m.set_tube(f"rod{i}", [tuple(a0), tuple(a1), tuple(a1 + d1)], [0.008, 0.008, 0.007])
    tip = hump + Vector((-0.010, 0.050, 0.030))
    out = tip + Vector((-0.120, 0.060, 0.010))
    m.put_segment("chisel", tip, out, 0.014)
    H.frustum(m, "chisel_head", out, (0.020, 0.020), 0.030, rot=(-0.95, -0.55, 0.0))
    # a plate hanging off the raw left hip by one iron strap, swinging behind the step
    sw = 0.030 * math.sin(p["lagged"]) if walking else 0.0
    top = Vector((-0.060, 0.230, SPEC["belt_z"] - 0.010)) + up
    hp = top + Vector((sw, 0.020, -0.120))
    m.put_segment("strap", top, hp + Vector((0, 0, 0.060)), 0.010)
    hpo = m.objects["hangplate"]
    hpo.location = hp
    hpo.rotation_mode = "XYZ"
    hpo.rotation_euler = Euler((0.35, 0.0, 0.20 + sw * 3))
    m.set_tube("hangrim", [tuple(hp + Vector((0.012, y, 0.062))) for y in (-0.050, 0.0, 0.050)], [0.007] * 3)
    # the raw arm: three sinews down it, and the hand
    el, hl, dl = p["elbow_l"], p["hand_l"], p["arm_dir_l"]
    for i in range(3):
        off = Vector((0.040 * (i - 1), 0.040, 0.010 * i))
        pts = [shl + Vector((0.020, 0.030, -0.040)) + off * 0.7, el + off, el + (hl - el) * 0.5 + off * 0.8, hl - dl * 0.040 + off * 0.6]
        m.set_tube(f"sinew{i}", [tuple(q) for q in pts], [0.007] * 4)
    palm = hl + dl * 0.030
    m.objects["palm"].location = palm
    side = Vector((0, 1, 0))
    for i in range(4):
        k = palm + dl * 0.050 + Vector((0.045 - 0.026 * i, 0.010, 0.0)) + side * 0.020
        m.objects[f"knuckle{i}"].location = k
        m.put_segment(f"finger{i}", k, k + dl * 0.050 + Vector((0.012, 0.0, -0.010)), 0.022)
    m.put_segment("thumb", palm + Vector((0.040, -0.040, 0.010)), palm + Vector((0.075, -0.050, -0.030)), 0.022)
    # mason's marks: two on the chest plate, one on the raw hump, one on the back
    places = [cp + Vector((0.074, y, z)) for y, z, _s in MARKS[:2]]
    places += [hump + Vector((-0.010, 0.112, 0.000)), torso + Vector((-tr[0] * 1.06, -0.110, 0.080))]
    for i, (_y, _z, strokes) in enumerate(MARKS):
        base = places[i]
        for j, ((y0, z0), (y1, z1)) in enumerate(strokes):
            d0 = Vector((y0, 0, z0)) if i == 2 else Vector((0, y0, z0))
            d1 = Vector((y1, 0, z1)) if i == 2 else Vector((0, y1, z1))
            m.put_segment(f"mark{i}_{j}", base + d0, base + d1, 0.011)
    # the hoisting rope: slung from the right shoulder across the chest to the raw left hip
    s0 = shr + Vector((0.040, 0.020, 0.040))
    s1 = Vector((tr[0] * 1.05, 0.120, SPEC["belt_z"] + 0.010)) + up
    pts = [s0 + (s1 - s0) * (k / 5) + Vector((0.075 + 0.020 * math.sin(math.pi * k / 5), 0, 0)) for k in range(6)]
    m.set_tube("rope", [tuple(q) for q in pts], [0.016] * 6)
    H.frustum(m, "rope_knot", s1 + Vector((0.075, 0.020, -0.012)), (0.028, 0.028), 0.022, rot=(0.0, 1.57, 0.0))
    # the uneven step: the whole body dips onto the prop while the left foot carries the weight
    if walking:
        u = t % 1.0                                   # the left foot is planted for the first half of the cycle
        dip = Vector((0.0, 0.010, -0.018 * math.sin(math.pi * u / 0.5))) if u < 0.5 else Vector((0, 0, 0))
        for name, ob in m.objects.items():
            if name not in LEGS:
                ob.location = ob.location + dip


def assign_depth_parts(m, depth_of):
    return None
