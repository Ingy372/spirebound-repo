"""Crowned Aurochs (Floor 2's floor boss, in its hall beyond the labyrinth in the Highrest Highlands): the old king of
the highland herds, the Horn Brute's bigger and grander relative (roadmap HL9). It sweeps its horns, charges with
its crown lowered, calls two Herd Bulls to shield it, and when the crown cracks it goes wild
(server/data-spirebound/scripts/spirebound/bosses_floor2.lua). Built on art/models/quadruped.py.

Identity (art/QUADRUPED_RULES.md step 1; the look is Claude's call, the lead and Jay can veto):
  Coat:      near-black with an ox-blood red sheen (the real aurochs bull was black; the red keeps it apart from
             Tibia's grey-brown buffalo), a cream stripe the length of the spine
             and a pale ring round the muzzle. Nothing like the Horn Brute's dusty slate and rust, the herd bull's
             russet or Tibia's grey-brown water buffalo.
  Signature: THE CROWN: a ring of old bone on the brow with seven honey-amber horn tines rising from it in an arc
             between the ivory horns (a middle value: never lost in the ivory horns or the dark coat), the tips pale, a dark bronze band round the ring, one tine already cracked short (the crown that breaks in
             the fight's last phase). Under it two great lyre horns sweep out, forward and up.
  Attitude:  a king, not a brawler: where the Horn Brute charges head-down, the Aurochs stands tall with its head
             carried level and high, chest out; walking, the head dips a little under the weight of the crown.

Detail (art/DETAIL_RULES.md): an aurochs bull: a tall deep chest and a muscled shoulder hump (lower than a bison's),
a dewlap under the throat, a long straight back falling to a smaller rump, long strong legs with dark lower legs and
black hooves, a long face with a pale muzzle ring, nostrils and a mouth line, a short dark curly forelock between the
horns and a curly crest down the neck, a tufted tail. Marks in three sizes: the crown and horns (big), the cream
spine stripe, the muzzle ring and the bronze band (medium), the growth rings on the horns, the crack in the broken
tine, old pale scars on the shoulders (small).
Real proportion: an aurochs bull stood about 1.8 m at the shoulder and was about as long as it was tall, with legs
longer than a modern bull's; its horns curved out, forward and up, each about as long as the head.
"""
from __future__ import annotations

import math

from mathutils import Euler, Vector

import quadruped as Q

NAME = "crowned_aurochs"
WALK_FRAMES = 8
PALETTE = "crowned_aurochs"
HEIGHT_SHEAR = 0.30
LEAN = 13.0
REFERENCE = "look_523.png"    # Tibia's Water Buffalo, the closest bovine (comparison only, never shipped)
SIZE = 2.32
GROUND_STRETCH = 0.30
AUTO_PLACE = (1, 1)
HEAD_PARTS = ["head", "snout", "nose", "muzzle", "band"]
SIGNATURE = ["crown", "horn"]
# The floor boss fills the 64 px cell like the Horn Brute and Tibia's mammoth; Tibia's buffalo is 46 px.
CHECK = {"size": (1.15, 1.65)}

PARTS = Q.PARTS + ["hump", "curl", "stripe", "muzzle", "horn", "ring", "crown", "tip", "band", "crack", "line",
                   "scar"]
PIXEL_RULES = Q.pixel_rules(
    dark=True,
    weight={"hump": 1.2, "curl": 1.8, "stripe": 3.0, "muzzle": 2.0, "horn": 5.0, "ring": 4.0, "crown": 5.0,
            "tip": 6.0, "band": 4.0, "crack": 3.5, "line": 3.0, "scar": 3.5, "nose": 2.0},
    thin={"horn": 2, "ring": 2, "crown": 2, "tip": 2, "band": 2, "crack": 2, "line": 2, "scar": 2, "stripe": 2},
    soft=[["body", "belly", "hump", "stripe", "scar"], ["head", "muzzle", "eye", "line"], ["horn", "ring"],
          ["crown", "tip", "crack"], ["curl"]],
    texture={"body": [0.45, 0.10], "hump": [0.45, 0.10], "head": [0.35, 0.08], "curl": [1.0, 0.30],
             "horn": [0.4, 0.0], "crown": [0.4, 0.0]},
)

SPEC = Q.spec(
    hip=(-0.120, 0.300), hip_r=(0.098, 0.094, 0.096),             # a smaller rump
    chest=(0.050, 0.322), chest_r=(0.150, 0.112, 0.150),          # a tall deep chest
    belly_r=(0.150, 0.100, 0.070), belly_drop=0.066,
    head=(0.250, 0.460), head_r=(0.110, 0.094, 0.098),           # carried level, high: a king
    snout_tip=(0.392, 0.388), snout_r=(0.082, 0.070), snout_blunt=True,
    nose_r=(0.020, 0.048, 0.022),
    eye=(0.058, 0.080, 0.004), eye_r=0.014,
    ear_root=(-0.040, 0.080, 0.010), ear_tip=(-0.070, 0.130, 0.004), ear_r=0.020,     # ears out to the sides
    front_x=0.072, hind_x=-0.138, leg_top_z=0.200,
    front_y=0.096, hind_y=0.084, front_feet_y=0.128, hind_feet_y=0.108,
    upper=0.110, lower=0.104, leg_r=0.036, paw_r=(0.038, 0.032, 0.020),
    shoulder_r=(0.076, 0.052, 0.104), haunch_r=(0.066, 0.044, 0.090),
    stride=0.074, lift=0.050, stance=0.58, bob=0.014, nod=0.016,  # a heavy, unhurried walk
    tail_len=0.170, tail_r=(0.014, 0.020), tail_raise=0.30, tail_curl=0.02, tail_split=0.66,
)
HEAD_GROUP = ["head", "snout", "nose", "eye_l", "eye_r", "ear_l", "ear_r"]
HORN_N = 10
TINES = 7          # the crown's tines, in an arc between the horns
BROKEN = 5         # the cracked tine (shorter, with a dark crack)
CURLS = 9          # the short curly crest from the poll down the neck, and the forelock


def build(model_cls, facing):
    m = Q.build(model_cls, facing, SPEC, PARTS)
    m.ellipsoid("hump", "hump", radii=(0.128, 0.112, 0.096), segments=16, rings=8)
    m.ellipsoid("dewlap", "belly", radii=(0.070, 0.058, 0.080), segments=12, rings=8)
    m.ellipsoid("muzzle", "muzzle", radii=(0.060, 0.074, 0.058), segments=12, rings=8)
    for k in ("l", "r"):
        m.capsule(f"mouth_{k}", "line", segments=6)
        m.tube(f"horn_{k}", "horn", points=HORN_N)
        for i in range(2):
            m.ellipsoid(f"ring{i}_{k}", "ring", radii=(0.036, 0.036, 0.010), segments=10, rings=4)
    m.ellipsoid("crown_ring", "crown", radii=(0.060, 0.090, 0.020), segments=14, rings=5)
    m.ellipsoid("band", "band", radii=(0.064, 0.094, 0.010), segments=14, rings=4)
    for i in range(TINES):
        m.cone(f"tine{i}", "crown", segments=6)
        m.ellipsoid(f"tip{i}", "tip", radii=(0.010, 0.010, 0.012), segments=6, rings=4)
    m.capsule("crack", "crack", segments=5)
    for i in range(CURLS):
        m.ellipsoid(f"curl{i}", "curl", radii=(0.030, 0.034, 0.026), segments=8, rings=6)
    for i in range(3):
        m.capsule(f"stripe{i}", "stripe", segments=6)
    for i in range(4):
        m.capsule(f"scar{i}", "scar", segments=6)
    return m


def _facing(m):
    """"N", "E", "S" or "W": which way the rig turns the creature (read as art/models/glasswing.py does)."""
    o = m.facing
    while o is not None and not o.name.startswith("Facing"):
        o = o.parent
    if o is None:
        return "S"
    c, sn = math.cos(o.rotation_euler.z), math.sin(o.rotation_euler.z)
    return "N" if sn > 0.7 else ("E" if c > 0.7 else ("W" if c < -0.7 else "S"))


def _horn(root, side, spread, reach, rise):
    """A lyre horn: out sideways from the brow, then forward, the tip turning up and a little in."""
    pts, radii = [], []
    for i in range(HORN_N):
        u = i / (HORN_N - 1)
        x = reach * u ** 1.6
        y = side * (spread * math.sin(math.pi * 0.5 * min(1.0, u * 1.5)) - 0.030 * u ** 3)
        z = 0.020 * math.sin(math.pi * u) + rise * u ** 2.0
        pts.append(tuple(root + Vector((x, y, z))))
        radii.append(0.030 * (1 - 0.85 * u) + 0.003)
    return pts, radii


def pose(m, t):
    p = Q.pose(m, t)
    walking, a = p["walking"], p["a"]
    view = _facing(m)
    # walking, the head dips a little under the weight of the crown; facing north it is drawn down behind the
    # shoulders (DETAIL_RULES lessons 8 and 18), or the crown climbs off the top of the canvas
    shift = Vector((0.0, 0, -0.012 - 0.006 * math.sin(2 * a))) if walking else Vector((0, 0, 0))
    if view == "N":
        shift = shift + Vector((-0.070, 0, -0.110))
    for n in HEAD_GROUP:
        m.objects[n].location = m.objects[n].location + shift
    head, chest, hip = p["head"] + shift, p["chest"], p["hip"]
    hr = SPEC["head_r"]
    m.objects["hump"].location = chest + Vector((-0.060, 0, 0.080))
    m.objects["dewlap"].location = chest + Vector((0.120, 0, -0.100)) + shift * 0.4
    nose = m.objects["nose"].location
    m.objects["muzzle"].location = nose + Vector((-0.030, 0, -0.002))
    for sign, k in ((1, "l"), (-1, "r")):
        m.put_segment(f"mouth_{k}", nose + Vector((-0.024, sign * 0.056, -0.040)),
                      nose + Vector((-0.100, sign * 0.068, -0.034)), 0.008)
    # the two lyre horns. Side views: the near horn's sweep lands on the face, so there both horns keep closer to the
    # head and lift higher (a per-view pose, as the Horn Brute's); facing north they are shorter to stay on canvas.
    spread, reach, rise = {"E": (0.070, 0.110, 0.170), "W": (0.060, 0.070, 0.160),
                           "N": (0.110, 0.060, 0.090)}.get(view, (0.110, 0.020, 0.200))
    for sign, k in ((1, "l"), (-1, "r")):
        root = head + Vector((-0.010, sign * 0.074, hr[2] * 0.70))
        pts, radii = _horn(root, sign, spread, reach, rise)
        m.set_tube(f"horn_{k}", pts, radii)
        for i in range(2):
            q = Vector(pts[1 + i])
            r = m.objects[f"ring{i}_{k}"]
            d = Vector(pts[2 + i]) - Vector(pts[i])
            r.rotation_mode = "QUATERNION"
            r.rotation_quaternion = d.to_track_quat("Z", "Y")
            r.location = q
            r.scale = (radii[1 + i] * 1.12, radii[1 + i] * 1.12, 0.010)
    # the crown: a ring of old bone on the brow, a dark bronze band round it, seven tines rising in an arc between the
    # horns (taller in the middle), pale tips; one tine cracked short
    crown_c = head + Vector((-0.020, 0, hr[2] * 0.92))
    for n in ("crown_ring", "band"):
        o = m.objects[n]
        o.location = crown_c + (Vector((0, 0, -0.006)) if n == "band" else Vector((0, 0, 0)))
        o.rotation_mode = "XYZ"
        o.rotation_euler = Euler((0.0, 0.25, 0.0))
    for i in range(TINES):
        u = i / (TINES - 1) - 0.5                       # -0.5 .. 0.5 across the arc
        base = crown_c + Vector((0.020 * math.cos(u * math.pi) - 0.010, 0.150 * u, 0.008))
        h = (0.100 - 0.050 * abs(u) * 2 * 0.6) * (0.55 if i == BROKEN else 1.0)
        tip = base + Vector((0.010 - 0.008 * abs(u), 0.050 * u, h))
        m.put_segment(f"tine{i}", base, tip, 0.016, 0.012)
        m.objects[f"tip{i}"].location = tip
        if i == BROKEN:
            m.put_segment("crack", base + Vector((0.004, 0, 0.012)), tip + Vector((0.002, 0.004, -0.004)), 0.0045)
    # the short dark curly forelock between the horns and a curly crest from the poll down the neck
    poll = head + Vector((-0.060, 0, hr[2] * 0.75))
    withers = chest + Vector((-0.020, 0, SPEC["chest_r"][2] * 0.95))
    for i in range(CURLS):
        if i < 3:
            q = head + Vector((0.030, (i - 1) * 0.034, hr[2] * 0.80))
        else:
            u = (i - 3) / (CURLS - 4)
            q = poll.lerp(withers, u) + Vector((0, 0.020 * ((i % 2) * 2 - 1), 0.034 * math.sin(math.pi * u) + 0.010))
        m.objects[f"curl{i}"].location = q
    # the cream stripe along the spine, from the withers over the hump to the root of the tail
    back = [withers + Vector((0, 0, 0.022)), m.objects["hump"].location + Vector((-0.030, 0, 0.098)),
            chest.lerp(hip, 0.8) + Vector((0, 0, SPEC["hip_r"][2] * 1.04)),
            hip + Vector((-SPEC["hip_r"][0] * 0.80, 0, SPEC["hip_r"][2] * 0.45))]
    for i in range(3):
        m.put_segment(f"stripe{i}", back[i], back[i + 1], 0.016, 0.010)
    # old pale scars on the shoulders: a king who has fought for the herd
    for i in range(4):
        sign = 1 if i < 2 else -1
        s = chest + Vector((0.020 + 0.030 * (i % 2), sign * 0.140, 0.060 - 0.015 * (i % 2)))
        m.put_segment(f"scar{i}", s, s + Vector((0.040, sign * 0.006, -0.060)), 0.007)


def assign_depth_parts(m, depth_of):
    Q.assign_depth_parts(m, depth_of)
