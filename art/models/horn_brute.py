"""Horn Brute (Floor 2 boss, guards the Pass in the Highrest Highlands): a huge four-legged bull-beast built on
art/models/quadruped.py (roadmap HL9). It charges down a marked lane, dazes itself on walls, stamps and calls the
herd (server/data-spirebound/scripts/spirebound/bosses_floor2.lua). A party should know it from across the Pass.

Identity (art/QUADRUPED_RULES.md step 1):
  Coat:      dusty blue-slate hide (Tibia's water buffalo is warm dark grey-brown, its mammoth orange-brown; our
             herd bull is russet, the Floor 1 boar charcoal), a rust-red shaggy ruff over the hump, shoulders and neck,
             pale bone brow plate, ivory horn, pale gold eyes.
  Signature: ONE enormous horn swept forward like a lance from the right side of the brow, the left one snapped to a
             pale jagged stump; a bone plate over the brow, cracked from the walls it has hit. The rust ruff spills
             over the hump.
  Attitude:  always about to charge: head carried BELOW a towering shoulder hump, a deep chest on thick short
             forelegs, a small rump; walking, the head drops lower still, the horn levels like a lance and the legs
             gallop (front feet together, then hind feet), shown inside the normal walk, no new animation.

Detail (art/DETAIL_RULES.md): a bison-built bull: a high hump of muscle, a deep chest and a dewlap, thick forearms over
short forelegs, a narrow waist and a small rump; hide folds on the neck and behind the shoulder; a broad blunt muzzle
with nostrils and a mouth line; small eyes set under the plate; short ears pinned back; two-part legs with dark cloven
hooves; a tufted tail. Marks in three sizes: the ruff and the brow plate (big), the pale scars raked across the flanks
and the hide folds (medium), the brow cracks, growth rings on the horn and the stump's jagged end (small).
Real proportion: a bison stands about as tall at the hump as it is long from chest to rump, the hump is the highest
point, the forelegs carry most of the weight and are thicker than the hind legs; the great horn is longer than the head.

Round 2 (the lead, 2026-12-07): a third bigger to fill the 64 cell like Tibia's mammoth, the bull's mass (high hump,
deep chest, thick short forelegs, small rump), a ruff instead of a crest, a stump that reads, darker hooves, a gallop.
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
SIZE = 2.58
GROUND_STRETCH = 0.10
AUTO_PLACE = (1, 1)
HEAD_PARTS = ["head", "snout", "nose", "plate"]   # the brow plate is part of the head
SIGNATURE = ["horn", "mane"]             # the brow plate is seen from S/E/W; from behind the hump hides it
# A floor boss, far bigger than Tibia's buffalo (46 px): it fills the 64 px cell like Tibia's mammoth does.
CHECK = {"size": (1.15, 1.60)}

PARTS = Q.PARTS + ["hump", "mane", "shag", "plate", "horn", "stump", "ring", "crack", "line", "scar", "fold"]
PIXEL_RULES = Q.pixel_rules(
    bands=[0.38, 0.50, 0.60, 0.69, 0.78, 0.86, 0.93],
    weight={"hump": 1.2, "mane": 1.5, "shag": 1.8, "plate": 3.0, "horn": 5.0, "stump": 5.0, "ring": 4.0,
            "crack": 3.5, "line": 3.0, "scar": 3.5, "fold": 3.0, "nose": 2.0},
    thin={"plate": 3, "horn": 2, "stump": 2, "ring": 2, "crack": 2, "line": 2, "scar": 2, "fold": 2, "shag": 3},
    soft=[["body", "belly", "hump", "scar", "fold"], ["head", "eye", "line"], ["plate", "crack"], ["horn", "ring"],
          ["mane", "shag"]],
    texture={"body": [0.85, 0.20], "hump": [0.85, 0.20], "mane": [1.2, 0.45], "shag": [1.0, 0.3],
             "plate": [0.6, 0.15], "horn": [0.5, 0.0]},
    selout=["mane"],          # horn and plates keep a full dark outline (no open outline, they read against the face)
)

SPEC = Q.spec(
    hip=(-0.112, 0.232), hip_r=(0.094, 0.090, 0.086),            # a small rump
    chest=(0.040, 0.282), chest_r=(0.160, 0.156, 0.165),         # a deep chest
    belly_r=(0.150, 0.100, 0.064), belly_drop=0.072,
    head=(0.226, 0.196), head_r=(0.118, 0.110, 0.104),           # carried below the hump
    snout_tip=(0.348, 0.146), snout_r=(0.086, 0.074), snout_blunt=True,
    nose_r=(0.022, 0.050, 0.026),
    eye=(0.056, 0.082, 0.024), eye_r=0.013,
    ear_root=(-0.035, 0.082, 0.032), ear_tip=(-0.085, 0.132, 0.036), ear_r=0.022,   # pinned back
    front_x=0.070, hind_x=-0.130, leg_top_z=0.180,
    front_y=0.104, hind_y=0.074, front_feet_y=0.150, hind_feet_y=0.100,
    upper=0.096, lower=0.090, leg_r=0.042, paw_r=(0.042, 0.034, 0.020),
    shoulder_r=(0.086, 0.060, 0.112), haunch_r=(0.058, 0.042, 0.072),   # forearms far heavier than the haunches
    stride=0.082, lift=0.060, bob=0.016, nod=0.022,
    # a gallop: the two front feet land close together, then the two hind feet
    phase={"fl": 0.00, "fr": 0.14, "hl": 0.50, "hr": 0.64},
    tail_len=0.130, tail_r=(0.013, 0.020), tail_raise=0.60, tail_curl=0.02, tail_split=0.62,
)
HEAD_GROUP = ["head", "snout", "nose", "eye_l", "eye_r", "ear_l", "ear_r"]
CHARGE = Vector((0.014, 0.0, -0.026))     # walking: the head drops and the horn levels
HORN_N = 10
# the ruff: (along nape->hump 0..1, sideways, down, radii x, y, z) -- wider than it is long, spilling down both sides
# One wide cape over the hump (few big overlapping shapes: a row of equal lumps reads as a caterpillar), lopsided
# drapes down each shoulder, then loose locks (SHAG) to break every edge.
RUFF = [(0.05, 0.000, 0.000, 0.066, 0.090, 0.050), (0.45, 0.030, -0.012, 0.088, 0.116, 0.058),
        (0.85, -0.040, -0.008, 0.096, 0.110, 0.060), (1.22, 0.045, 0.018, 0.078, 0.094, 0.052),
        (0.40, 0.104, 0.060, 0.090, 0.050, 0.075), (0.48, -0.110, 0.070, 0.080, 0.050, 0.080),
        (0.90, 0.096, 0.072, 0.066, 0.046, 0.066), (0.86, -0.090, 0.060, 0.072, 0.046, 0.062)]
SHAG = 24
FOLDS = 4


def build(model_cls, facing):
    m = Q.build(model_cls, facing, SPEC, PARTS)
    m.ellipsoid("hump", "hump", radii=(0.135, 0.122, 0.110), segments=16, rings=8)
    m.ellipsoid("dewlap", "belly", radii=(0.066, 0.056, 0.070), segments=12, rings=8)
    for i, (_u, _s, _d, rx, ry, rz) in enumerate(RUFF):
        m.ellipsoid(f"ruff{i}", "mane", radii=(rx * 0.96, ry * 1.00, rz * 0.92), segments=12, rings=7)
    for i in range(SHAG):
        m.cone(f"shag{i}", "shag", segments=6)
    m.box("brow_plate", "plate", size=(0.074, 0.124, 0.028))
    for k in ("l", "r"):
        m.capsule(f"mouth_{k}", "line", segments=6)
    m.tube("horn", "horn", points=HORN_N)
    m.cone("stump", "stump", segments=7)
    for i in range(3):
        m.cone(f"shard{i}", "stump", segments=5)
    m.ellipsoid("stump_end", "plate", radii=(0.016, 0.016, 0.010), segments=8, rings=4)
    for i in range(2):
        m.ellipsoid(f"ring{i}", "ring", radii=(0.036, 0.036, 0.010), segments=10, rings=4)
    for i in range(6):
        m.capsule(f"crack{i}", "crack", segments=6)
    for i in range(6):
        m.capsule(f"scar{i}", "scar", segments=6)
    for i in range(FOLDS):
        m.capsule(f"fold{i}", "fold", segments=6)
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
    view = _facing(m)
    # Facing north the head is always down behind the hump (DETAIL_RULES lesson 18): a raised horn seen from
    # behind climbs straight off the top of the canvas.
    charge = 2.0 if view == "N" else (1.0 if walking else 0.0)
    shift = CHARGE * charge
    if walking:
        shift = shift + Vector((0, 0, -0.006 * math.sin(2 * a)))      # a heavy head that sinks on each stride
    for n in HEAD_GROUP:
        m.objects[n].location = m.objects[n].location + shift
    head, chest, hip = p["head"] + shift, p["chest"], p["hip"]
    hr = SPEC["head_r"]
    # the towering hump of muscle over the shoulders, and the dewlap under the throat
    m.objects["hump"].location = chest + Vector((-0.020, 0, 0.118))
    m.objects["dewlap"].location = chest + Vector((0.115, 0, -0.090)) + shift * 0.4
    # the ruff: a wide shaggy mass from the back of the skull over the hump, spilling down both shoulders
    nape = head + Vector((-0.040, 0, hr[2] * 0.85))
    top = chest + Vector((-0.050, 0, 0.215))
    for i, (u, side, down, _rx, _ry, _rz) in enumerate(RUFF):
        q = nape.lerp(top, u) + Vector((0, 0, 0.025 * math.sin(math.pi * min(u, 1.0))))
        wob = 0.006 * math.sin(a * 2 + i) if walking else 0.0
        m.objects[f"ruff{i}"].location = q + Vector((wob, side, -down))
        m.objects[f"ruff{i}"].rotation_euler = (0.30 * (1 if side > 0 else -1 if side < 0 else 0), -0.12, 0.08 * (i - 2))
    for i in range(SHAG):
        # broken edges: locks hanging down the shoulders and neck on both sides, a few tossed up off the ridge
        sign = 1 if i % 2 else -1
        u = 0.05 + 1.15 * (i // 2) / (SHAG // 2 - 1)
        q = nape.lerp(top, u) + Vector((0, 0, 0.040 * math.sin(math.pi * u)))
        flick = 0.014 * math.sin(a * 2 + i * 1.3) if walking else 0.0
        if i % 3 == 2:      # locks tossed up and back off the crown, so the top edge is broken too
            q = q + Vector((0.030 * math.sin(i), sign * 0.040 * math.cos(i * 1.9), 0.015))
            m.put_segment(f"shag{i}", q, q + Vector((-0.075 + flick, sign * 0.040, 0.012 + 0.010 * (i % 2))), 0.022, 0.008)
        else:
            q = q + Vector((0.020 * math.sin(i * 2.3), sign * (0.115 + 0.025 * math.sin(i * 1.7)), -0.050 - 0.015 * (i % 3)))
            m.put_segment(f"shag{i}", q, q + Vector((-0.025 + flick, sign * 0.035, -0.070 - 0.025 * (i % 3))),
                          0.026, 0.008)
    # bone plate over the brow, tipped forward: the battering face
    brow = m.objects["brow_plate"]
    brow.rotation_mode = "XYZ"
    brow.rotation_euler = Euler((0.0, 0.70 + 0.20 * min(charge, 1.0), 0.0))
    brow.location = head + Vector((0.020, 0, hr[2] * 0.92))
    for sign, k in ((1, "l"), (-1, "r")):
        tip = m.objects["nose"].location
        m.put_segment(f"mouth_{k}", tip + Vector((-0.020, sign * 0.050, -0.034)),
                      tip + Vector((-0.095, sign * 0.062, -0.028)), 0.008)
    # cracks across the brow plate (where it hit the walls): a star of breaks from one impact
    c0 = brow.location + Vector((0, 0, 0.018))
    for i in range(6):
        ang = i * math.pi / 3 + 0.3
        s0 = c0 + Vector((0.006 * math.cos(ang), 0.006 * math.sin(ang), 0))
        L = 0.040 + 0.016 * (i % 2)
        m.put_segment(f"crack{i}", s0, s0 + Vector((L * 0.6 * math.cos(ang), L * math.sin(ang), -0.010 * math.cos(ang))),
                      0.006)
    # the great horn, out of the right side of the brow, swept wide and forward, the tip hooking up.
    # Facing east that side faces the camera, and a wide sweep lands on the face: there the horn keeps close to the
    # head and lifts higher, so it shows as a lance over the muzzle (a per-view pose, as the Glasswing's eyes do).
    root = head + Vector((0.000, -0.078, hr[2] * 0.72))
    if view == "E":
        pts, radii = _horn_points(root, -1.0, charge, spread=0.040, rise=0.120, reach=0.185)
    elif view == "W":       # far side: the sweep climbs up-left, a little less reach keeps it on the canvas
        pts, radii = _horn_points(root, -1.0, charge, spread=0.070, reach=0.100)
    elif view == "N":       # seen from behind, forward is up the screen: a shorter reach keeps the tip on the canvas
        pts, radii = _horn_points(root, -1.0, charge, reach=0.130)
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
    # the left horn, snapped off: a thick stub, clearly shorter, standing up and out so it shows above the head
    # from every side, with a jagged pale end of three shards
    s0 = head + Vector((0.000, 0.078, hr[2] * 0.72))
    s1 = s0 + Vector((0.020, 0.040, 0.050))
    m.put_segment("stump", s0, s1, 0.036, 0.030)
    d = (s1 - s0).normalized()
    for i in range(3):
        ang = i * 2.1
        off = Vector((0.012 * math.cos(ang), 0.012 * math.sin(ang), 0))      # jagged points along the break, not a cross
        m.put_segment(f"shard{i}", s1 + off - d * 0.010, s1 + off * 1.2 + d * (0.010 + 0.012 * (i == 1)), 0.013, 0.003)
    m.objects["stump_end"].location = s1
    m.objects["stump_end"].rotation_mode = "QUATERNION"
    m.objects["stump_end"].rotation_quaternion = d.to_track_quat("Z", "Y")
    # old pale scars raked across both flanks and shoulders (three claws' worth each side)
    for i in range(6):
        sign = 1 if i < 3 else -1
        j = i % 3
        s = (chest.lerp(hip, 0.45 + 0.12 * j)) + Vector((0.020 * j, sign * 0.122, 0.070 - 0.012 * j))
        m.put_segment(f"scar{i}", s, s + Vector((0.040, sign * 0.004, -0.070)), 0.007)
    # hide folds: deep creases down the neck under the ruff and behind the shoulder
    for i in range(FOLDS):
        sign = 1 if i % 2 else -1
        if i < 2:
            s = chest + Vector((0.110, sign * 0.120, 0.040))
            m.put_segment(f"fold{i}", s, s + Vector((0.010, sign * 0.020, -0.090)), 0.006)
        else:
            s = chest + Vector((-0.080, sign * 0.150, 0.060))
            m.put_segment(f"fold{i}", s, s + Vector((0.020, sign * 0.006, -0.110)), 0.006)


def assign_depth_parts(m, depth_of):
    Q.assign_depth_parts(m, depth_of)
