"""Horn Brute (Floor 2 boss, guards the Pass in the Highrest Highlands): a huge four-legged bull-beast built on
art/models/quadruped.py (roadmap HL9). It charges down a marked lane, dazes itself on walls, stamps and calls the
herd (server/data-spirebound/scripts/spirebound/bosses_floor2.lua). A party should know it from across the Pass.

Identity (art/QUADRUPED_RULES.md step 1):
  Coat:      dusty blue-slate hide (Tibia's water buffalo is warm dark grey-brown, its mammoth orange-brown; our
             herd bull is russet, the Floor 1 boar charcoal), a rust-red shaggy mane over neck and hump, pale bone
             plates, ivory horn, pale gold eyes.
  Signature: ONE enormous horn swept forward like a lance from the right side of the brow, the left one snapped to a
             stump; a pale bone plate over the brow, cracked from the walls it has hit, and bone plates over both
             shoulders (its battering rams). The rust mane rides the hump.
  Attitude:  always about to charge: head carried BELOW the shoulders, weight forward on huge front quarters over
             small hindquarters; walking, the head drops lower still and the horn levels like a lance (the charge
             is shown inside the normal walk, no new animation).

Detail (art/DETAIL_RULES.md): a real bull's anatomy, heavier: a hump of muscle over the shoulders, a deep chest and
a dewlap, a narrow waist and lean haunches (three lumps plus the hump); a broad blunt muzzle with nostrils and a
mouth line; small eyes set under the plate; short ears pinned back; two-part legs with cloven dark hooves; a
tufted tail that lashes. Marks in three sizes: the mane and plates (big), the pale scars on the flanks (medium),
the cracks, growth rings on the horn and the broken stump's end (small).
Real proportion: a bison-like body is about 1.5x as long as it is tall at the hump, the hump the highest point,
the head held at or below the knee line of the hump when charging; the great horn is longer than the head.
"""
from __future__ import annotations

import math

from mathutils import Euler, Vector

import quadruped as Q

NAME = "horn_brute"
WALK_FRAMES = 8
PALETTE = "horn_brute"
HEIGHT_SHEAR = 0.30
LEAN = 13.0
REFERENCE = "look_523.png"    # Tibia's Water Buffalo, the closest bull (comparison only, never shipped)
SIZE = 2.46
GROUND_STRETCH = 0.12
AUTO_PLACE = (1, 1)
HEAD_PARTS = ["head", "snout", "nose", "plate"]   # the brow plate is part of the head
SIGNATURE = ["horn", "mane"]             # the brow plate is seen from S/E/W; from behind the hump hides it
# A floor boss, far bigger than Tibia's buffalo (46 px): 1.4x would need more than the 64 px canvas (Old Tusk: 1.15).
CHECK = {"size": (1.15, 1.60)}

PARTS = Q.PARTS + ["hump", "mane", "plate", "horn", "stump", "ring", "crack", "line", "scar"]
PIXEL_RULES = Q.pixel_rules(
    bands=[0.38, 0.50, 0.60, 0.69, 0.78, 0.86, 0.93],
    weight={"hump": 1.2, "mane": 1.5, "plate": 3.0, "horn": 5.0, "stump": 5.0, "ring": 4.0, "crack": 3.5,
            "line": 3.0, "scar": 3.5, "nose": 2.0},
    thin={"plate": 3, "horn": 2, "stump": 2, "ring": 2, "crack": 2, "line": 2, "scar": 2},
    soft=[["body", "belly", "hump", "scar"], ["head", "eye", "line"], ["plate", "crack"], ["horn", "ring"]],
    texture={"body": [0.85, 0.20], "hump": [0.85, 0.20], "mane": [1.1, 0.40], "plate": [0.6, 0.15],
             "horn": [0.5, 0.0]},
    selout=["mane"],          # horn and plates keep a full dark outline (no open outline, they read against the face)
)

SPEC = Q.spec(
    hip=(-0.130, 0.252), hip_r=(0.108, 0.100, 0.094),            # small, lean hindquarters
    chest=(0.045, 0.318), chest_r=(0.160, 0.146, 0.152),         # huge front quarters
    belly_r=(0.172, 0.100, 0.060), belly_drop=0.078,
    head=(0.238, 0.214), head_r=(0.112, 0.104, 0.098),           # carried below the shoulders
    snout_tip=(0.368, 0.160), snout_r=(0.074, 0.066), snout_blunt=True,
    nose_r=(0.022, 0.050, 0.026),
    eye=(0.056, 0.082, 0.024), eye_r=0.013,
    ear_root=(-0.035, 0.082, 0.032), ear_tip=(-0.085, 0.132, 0.036), ear_r=0.022,   # pinned back
    front_x=0.080, hind_x=-0.150, leg_top_z=0.212,
    front_y=0.098, hind_y=0.078, front_feet_y=0.140, hind_feet_y=0.104,
    upper=0.112, lower=0.104, leg_r=0.041, paw_r=(0.040, 0.032, 0.020),
    shoulder_r=(0.076, 0.052, 0.098), haunch_r=(0.064, 0.044, 0.078),
    stride=0.074, lift=0.054, bob=0.014, nod=0.022,
    tail_len=0.150, tail_r=(0.014, 0.020), tail_raise=0.55, tail_curl=0.02, tail_split=0.62,
)
HEAD_GROUP = ["head", "snout", "nose", "eye_l", "eye_r", "ear_l", "ear_r"]
CHARGE = Vector((0.016, 0.0, -0.030))     # walking: the head drops and the horn levels
HORN_N = 10
MANE = 9
SHAG = 12


def build(model_cls, facing):
    m = Q.build(model_cls, facing, SPEC, PARTS)
    m.ellipsoid("hump", "hump", radii=(0.120, 0.108, 0.090), segments=16, rings=8)
    m.ellipsoid("dewlap", "belly", radii=(0.060, 0.050, 0.060), segments=12, rings=8)
    for i in range(MANE):
        m.ellipsoid(f"mane{i}", "mane", radii=(0.062, 0.086 - 0.003 * i, 0.058), segments=10, rings=6)
    for i in range(SHAG):
        m.cone(f"shag{i}", "mane", segments=6)
    m.box("brow_plate", "plate", size=(0.070, 0.120, 0.026))
    for k in ("l", "r"):
        m.capsule(f"mouth_{k}", "line", segments=6)
    m.tube("horn", "horn", points=HORN_N)
    m.cone("stump", "stump", segments=7)
    m.ellipsoid("stump_end", "plate", radii=(0.022, 0.022, 0.008), segments=8, rings=4)
    for i in range(2):
        m.ellipsoid(f"ring{i}", "ring", radii=(0.036, 0.036, 0.010), segments=10, rings=4)
    for i in range(4):
        m.capsule(f"crack{i}", "crack", segments=6)
    for i in range(4):
        m.capsule(f"scar{i}", "scar", segments=6)
    return m


def _horn_points(root, out, charge, spread=0.110, rise=0.140, reach=0.165):
    """The great horn: out sideways from the brow, then swept forward like a lance, the tip hooking up a little."""
    pts, radii = [], []
    for i in range(HORN_N):
        u = i / (HORN_N - 1)
        x = reach * u ** 1.3
        y = out * (spread * math.sin(math.pi * 0.5 * min(1.0, u * 1.7)) - 0.015 * u)
        z = 0.060 * math.sin(math.pi * u * 0.7) + (rise - 0.070 * charge) * u ** 2.2
        pts.append(tuple(root + Vector((x, y, z))))
        radii.append(0.036 * (1 - 0.86 * u) + 0.003)
    return pts, radii


def _facing(m):
    """"N", "E", "S" or "W": which way the rig turns the creature (read as art/models/glasswing.py does)."""
    o = m.facing
    while o is not None and not o.name.startswith("Facing"):
        o = o.parent
    if o is None:
        return "S"
    c, sn = math.cos(o.rotation_euler.z), math.sin(o.rotation_euler.z)
    return "N" if sn > 0.7 else ("E" if c > 0.7 else ("W" if c < -0.7 else "S"))


def pose(m, t):
    p = Q.pose(m, t)
    walking, a = p["walking"], p["a"]
    # Facing north the head is always down behind the hump (DETAIL_RULES lesson 18): a raised horn seen from
    # behind climbs straight off the top of the canvas.
    view = _facing(m)
    north = view == "N"
    charge = 2.0 if north else (1.0 if walking else 0.0)
    shift = CHARGE * charge
    if walking:
        shift = shift + Vector((0, 0, -0.006 * math.sin(2 * a)))      # a heavy head that sinks on each step
    for n in HEAD_GROUP:
        m.objects[n].location = m.objects[n].location + shift
    head, chest, hip = p["head"] + shift, p["chest"], p["hip"]
    hr = SPEC["head_r"]
    # the hump of muscle over the shoulders, and the dewlap under the throat
    m.objects["hump"].location = chest + Vector((-0.010, 0, 0.112))
    m.objects["dewlap"].location = chest + Vector((0.120, 0, -0.085)) + shift * 0.4
    # the rust mane: from the back of the skull over the hump, shaggy tufts hanging off the sides of the neck
    nape = head + Vector((-0.050, 0, hr[2] * 0.85))
    top = chest + Vector((-0.050, 0, 0.212))
    for i in range(MANE):
        u = i / (MANE - 1)
        q = nape.lerp(top, u) + Vector((0, 0, 0.040 * math.sin(math.pi * u)))
        wob = 0.006 * math.sin(a * 2 + i) if walking else 0.0
        m.objects[f"mane{i}"].location = q + Vector((wob, 0.014 * (1 if i % 2 else -1), 0))
    for i in range(SHAG):
        # shaggy locks: down the sides of the neck and shoulders, and a few standing up along the ridge
        sign = 1 if i % 2 else -1
        u = 0.05 + 0.9 * (i // 2) / (SHAG // 2 - 1)
        q = nape.lerp(top, u) + Vector((0, 0, 0.040 * math.sin(math.pi * u)))
        flick = 0.012 * math.sin(a * 2 + i * 1.3) if walking else 0.0
        if i % 4 == 3:
            q2 = q + Vector((-0.060 + flick, sign * 0.012, 0.045))          # a lock tossed up off the ridge
            m.put_segment(f"shag{i}", q, q2, 0.022, 0.010)
        else:
            q = q + Vector((0, sign * 0.078, -0.012))
            m.put_segment(f"shag{i}", q, q + Vector((-0.035 + flick, sign * 0.045, -0.070 - 0.020 * (1 - u))), 0.024, 0.010)
    # bone plates: one over the brow (tipped forward, the battering face), one down the nose ridge
    brow = m.objects["brow_plate"]
    brow.rotation_mode = "XYZ"
    brow.rotation_euler = Euler((0.0, 0.70 + 0.20 * charge, 0.0))
    brow.location = head + Vector((0.020, 0, hr[2] * 0.92))
    for sign, k in ((1, "l"), (-1, "r")):
        # mouth line along the side of the muzzle
        tip = m.objects["nose"].location
        m.put_segment(f"mouth_{k}", tip + Vector((-0.020, sign * 0.050, -0.034)),
                      tip + Vector((-0.095, sign * 0.062, -0.028)), 0.008)
    # cracks across the brow plate (where it hit the walls)
    c0 = brow.location
    for i, (dx, dy, ex, ey) in enumerate(((0.010, -0.050, -0.020, 0.020), (-0.012, 0.030, 0.022, 0.060),
                                           (0.020, 0.000, -0.006, -0.030), (-0.020, -0.020, -0.030, 0.010))):
        s0 = c0 + Vector((dx, dy, 0.020))
        m.put_segment(f"crack{i}", s0, s0 + Vector((ex * 0.8, ey, ex * -0.6)), 0.006)
    # the great horn, out of the right side of the brow, swept wide and forward, the tip hooking up.
    # Facing east that side faces the camera, and a wide sweep lands on the face: there the horn keeps close to the
    # head and lifts higher, so it shows as a lance over the muzzle (a per-view pose, as the Glasswing's eyes do).
    root = head + Vector((0.000, -0.078, hr[2] * 0.72))
    if view == "E":
        pts, radii = _horn_points(root, -1.0, charge, spread=0.040, rise=0.120, reach=0.225)
    elif view == "W":       # far side: the sweep climbs up-left, a little less reach keeps it on the canvas
        pts, radii = _horn_points(root, -1.0, charge, spread=0.075, reach=0.115)
    else:
        pts, radii = _horn_points(root, -1.0, charge)
    m.set_tube("horn", pts, radii)
    for i in range(2):
        q = Vector(pts[1 + i])
        r = m.objects[f"ring{i}"]
        d = Vector(pts[2 + i]) - Vector(pts[i])
        r.rotation_mode = "QUATERNION"
        r.rotation_quaternion = d.to_track_quat("Z", "Y")
        r.location = q
        r.scale = (radii[1 + i] * 1.12, radii[1 + i] * 1.12, 0.010)
    # the left horn, snapped off: a short thick stub with a pale broken end
    s0 = head + Vector((0.000, 0.078, hr[2] * 0.72))
    s1 = s0 + Vector((0.018, 0.052, 0.012))
    m.put_segment("stump", s0, s1, 0.034, 0.026)
    m.objects["stump_end"].location = s1
    d = s1 - s0
    m.objects["stump_end"].rotation_mode = "QUATERNION"
    m.objects["stump_end"].rotation_quaternion = d.to_track_quat("Z", "Y")
    # old pale scars raked across both shoulders
    for i in range(4):
        sign = 1 if i < 2 else -1
        j = i % 2
        s = chest + Vector((-0.050 + 0.045 * j, sign * 0.150, 0.075 - 0.020 * j))
        m.put_segment(f"scar{i}", s, s + Vector((0.036, sign * 0.004, -0.062)), 0.007)


def assign_depth_parts(m, depth_of):
    Q.assign_depth_parts(m, depth_of)
