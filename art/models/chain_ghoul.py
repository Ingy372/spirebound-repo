"""Chain Ghoul: the Underkeep's chained dead, in its deeper wing (gen_monsters.py: undead, 900 health, 470 experience,
a melee bite and a thrown chain at range 3; "Skrrrk"-style voices). Until now it wore Tibia's knight outfit, tinted.
Built on art/models/quadruped.py: it crawls on all fours.

One body (art/DETAIL_RULES.md rule 2): a starved prisoner of the old gaol, dead and still shackled, who walks on its
knuckles. Not a dog and not a man: long arms for front legs, bent human legs behind, a hunched back.

Identity (art/QUADRUPED_RULES.md step 1):
  Coat:      grey-violet corpse skin, paler on the belly and jaw, ribs and spine showing; lank grey-white hair
             hanging from a low skull. (Tibia's Ghoul stands upright and is mud-brown; ours crawls and is grey-violet.)
  Signature: the chains: an iron collar with a broken chain, manacles on both wrists with links trailing on the floor,
             a chain wound twice round its ribs, and a long chain dragging behind it from a shackle at the hip.
             Ghost-green eyes.
  Attitude:  low and hungry: the head thrust forward under hunched shoulders, the jaw hanging open, the long arms
             reaching ahead, the chains scraping after it.
Look-alike: Tibia's Ghoul (an upright brown corpse) and its Skeleton.

Detail (art/DETAIL_RULES.md):
  1. A crawling corpse: a skull-like head with brow ridge, hollow cheeks, a hanging jaw with teeth, glowing eyes,
     lank hair; hunched shoulders over a narrow waist; ribs and a row of spine knobs; long arms ending in clawed hands
     (three claws each); bent human legs with bony feet; the chains, collar and manacles.
  3. No smooth balls: chest and hips are separate lumps, the shoulder blades and spine knobs break the back.
  4. Lines: three ribs on each flank, the jaw line.
  5. Marks in three sizes: big chain loops, medium manacles and collar, small spine knobs, claws, teeth, links.
  7. Rims: the collar and manacles are rimmed iron bands.
"""
from __future__ import annotations

import math

from mathutils import Euler, Vector

import quadruped as Q

NAME = "chain_ghoul"
WALK_FRAMES = 8
PALETTE = "chain_ghoul"
HEIGHT_SHEAR = 0.30
LEAN = 14.0
REFERENCE = "look_18.png"     # Tibia's Ghoul (comparison only, never shipped)
SIZE = 2.00
GROUND_STRETCH = 1.0
AUTO_PLACE = (1, 1)
SIGNATURE = ["chain", "iron"]
LEG_PARTS = ["leg_near", "leg_far", "paw_near", "paw_far", "claw"]
HEAD_PARTS = ["head", "snout", "nose", "eye", "teeth", "hair"]
CHECK = {"size": (0.85, 1.60), "legs_updown": 0.025, "head": 0.07}

PARTS = Q.PARTS + ["bone", "rib", "chain", "iron", "claw", "teeth", "hair"]
PIXEL_RULES = Q.pixel_rules(
    weight={"chain": 2.6, "iron": 3.0, "bone": 2.6, "rib": 3.0, "claw": 3.0, "teeth": 3.4, "hair": 2.0,
            "tail_base": 2.6, "tail_tip": 2.6},
    thin={"chain": 2, "iron": 2, "bone": 2, "rib": 2, "claw": 2, "teeth": 2, "hair": 2},
    soft=[["body", "belly", "rib", "bone"], ["head", "hair"], ["chain", "iron"]],
    texture={"body": [0.45, 0.25], "head": [0.35, 0.15], "chain": [0.0, 0.0], "tail_base": [0.0, 0.0]},
    selout=["body", "head", "chain"],
)
PIXEL_RULES["fur"] = []        # skin, not fur

SPEC = Q.spec(
    hip=(-0.120, 0.230), hip_r=(0.090, 0.075, 0.075),               # narrow starved hips, lower than the shoulders
    chest=(0.045, 0.320), chest_r=(0.115, 0.105, 0.110),            # hunched shoulders
    belly_r=(0.120, 0.060, 0.040), belly_drop=0.040,
    head=(0.285, 0.255), head_r=(0.086, 0.080, 0.084),              # a long low skull thrust forward
    snout_tip=(0.355, 0.165), snout_r=(0.034, 0.048), snout_blunt=True,   # the jaw hanging open
    nose_r=(0.012, 0.014, 0.012),
    eye=(0.055, 0.032, 0.020), eye_r=0.016,
    ear_root=(-0.030, 0.040, 0.040), ear_tip=(-0.060, 0.060, -0.060), ear_r=0.016,   # "ears": lank hair locks
    front_x=0.140, hind_x=-0.150, leg_top_z=0.270,
    front_y=0.095, hind_y=0.065, front_feet_y=0.150, hind_feet_y=0.100,       # long arms planted wide
    upper=0.170, lower=0.165, leg_r=0.024, paw_r=(0.034, 0.026, 0.014),
    shoulder_r=(0.060, 0.045, 0.070), haunch_r=(0.055, 0.040, 0.060),
    stride=0.090, lift=0.050, bob=0.014, nod=0.018,
    tail_len=0.34, tail_r=(0.018, 0.016), tail_raise=0.0, tail_curl=0.05, tail_split=0.5,   # the dragging chain
)
KNOBS = 6
LINKS = 4


def build(model_cls, facing):
    m = Q.build(model_cls, facing, SPEC, PARTS)
    for k in ("l", "r"):
        m.set_part(f"ear_{k}", "hair")
        m.ellipsoid(f"blade_{k}", "body", radii=(0.050, 0.036, 0.024), segments=10, rings=6)   # shoulder blades
        m.frustum(f"manacle_{k}", "iron", top_ratio=1.0, segments=10)
        for j in range(3):
            m.cone(f"claw_{k}{j}", "claw", segments=4)
        for j in range(LINKS):
            m.ellipsoid(f"link_{k}{j}", "chain", radii=(0.022, 0.011, 0.016), segments=6, rings=4)
        for j in range(3):
            m.tube(f"rib_{k}{j}", "rib", points=3)
        m.tube(f"lock_{k}", "hair", points=4)
    m.ellipsoid("brow", "head", radii=(0.034, 0.074, 0.022), segments=10, rings=6)
    m.box("jaw", "snout", size=(0.090, 0.070, 0.026))                 # the lower jaw, hanging open
    m.ellipsoid("mouth", "nose", radii=(0.040, 0.040, 0.026), segments=8, rings=5)   # the dark gap of the open mouth
    for i in range(8):
        m.cone(f"tooth{i}", "teeth", segments=4)
    for i in range(KNOBS):
        m.ellipsoid(f"knob{i}", "bone", radii=(0.022, 0.018, 0.022), segments=6, rings=4)
    m.frustum("collar", "iron", top_ratio=1.0, segments=12)
    m.capsule("neckbone", "body", segments=8)              # a thin stretched neck, so the head stands apart
    m.tube("collar_chain", "chain", points=4)
    for i in range(2):
        m.tube(f"wrap{i}", "chain", points=9)
    m.frustum("hip_shackle", "iron", top_ratio=1.0, segments=10)
    for i in range(5):
        m.ellipsoid(f"dlink{i}", "chain", radii=(0.024, 0.012, 0.017), segments=6, rings=4)
    return m


def _far_side(m):
    """+1 facing east (its left side is away from the camera), -1 facing west, 2 facing north, 0 facing south."""
    o = m.facing
    while o is not None and not o.name.startswith("Facing"):
        o = o.parent
    if o is None:
        return 0
    c, sn = math.cos(o.rotation_euler.z), math.sin(o.rotation_euler.z)
    if sn > 0.7:
        return 2
    return 1 if c > 0.7 else (-1 if c < -0.7 else 0)


def _band(m, name, centre, axis, r, h):
    o = m.objects[name]
    o.location = centre
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = axis.normalized().to_track_quat("Z", "Y")
    o.scale = (r, r, h)


def pose(m, t):
    p = Q.pose(m, t)
    chest, hip, head, a, walking = p["chest"], p["hip"], p["head"], p["a"], p["walking"]
    s = SPEC
    m.objects["brow"].location = head + Vector((0.048, 0, 0.034))
    # the muzzle is short: the face is the skull, a dark open mouth and a jaw hanging down and forward
    m.put_segment("snout", head + Vector((0.040, 0, -0.010)), head + Vector((0.085, 0, -0.012)), 0.030, 0.050)
    m.objects["nose"].location = head + Vector((0.086, 0, -0.006))
    hinge = head + Vector((0.020, 0, -0.050))
    gape = 0.55 + (0.12 * math.sin(2 * a) if walking else 0.0)
    jr = Euler((0.0, gape, 0.0))
    jo = m.objects["jaw"]
    jo.location = hinge + jr.to_matrix() @ Vector((0.050, 0, -0.006))
    jo.rotation_mode = "XYZ"
    jo.rotation_euler = jr
    m.objects["mouth"].location = hinge + Vector((0.050, 0, -0.012))
    for i in range(4):
        y = -0.027 + 0.018 * i
        up = head + Vector((0.074, y, -0.030))
        m.put_segment(f"tooth{i}", up, up + Vector((0.004, 0, -0.026 if i % 2 else -0.018)), 0.010)
        lo = hinge + jr.to_matrix() @ Vector((0.088, y, 0.004))
        m.put_segment(f"tooth{i + 4}", lo, lo + jr.to_matrix() @ Vector((-0.002, 0, 0.024 if i % 2 else 0.018)), 0.010)
    # the far eye would sit on the outline facing E or W (DETAIL_RULES lesson 9)
    side = _far_side(m)
    for sign, k in ((1, "l"), (-1, "r")):
        far = side == sign or side == 2
        m.objects[f"eye_{k}"].scale = (0.0005,) * 3 if far else (s["eye_r"],) * 3
    # shoulder blades and a row of spine knobs along the hunched back
    for sign, k in ((1, "l"), (-1, "r")):
        m.objects[f"blade_{k}"].location = chest + Vector((-0.030, 0.055 * sign, s["chest_r"][2] * 0.80))
    for i in range(KNOBS):
        u = i / (KNOBS - 1)
        q = chest + (hip - chest) * u
        top = (s["chest_r"][2] * (1 - u) + s["hip_r"][2] * u) * 0.98
        m.objects[f"knob{i}"].location = q + Vector((0, 0, top))
    # ribs on both flanks
    for sign, k in ((1, "l"), (-1, "r")):
        for j in range(3):
            x = chest.x - 0.020 - 0.035 * j
            c = Vector((x, 0, chest.z - 0.010))
            pts = [c + Vector((0.010, sign * s["chest_r"][1] * 0.80, 0.050)), c + Vector((0.0, sign * s["chest_r"][1] * 1.0, 0.0)),
                   c + Vector((0.012, sign * s["chest_r"][1] * 0.75, -0.060))]
            m.set_tube(f"rib_{k}{j}", [tuple(q) for q in pts], [0.008] * 3)
        # lank hair hanging from the back of the skull
        h0 = head + Vector((-0.010, 0.062 * sign, 0.050))           # lank hair down both sides of the skull
        sw = 0.012 * math.sin(a - 0.8) if walking else 0.0
        m.set_tube(f"lock_{k}", [tuple(h0), tuple(h0 + Vector((0.006, 0.020 * sign, -0.040))),
                                 tuple(h0 + Vector((0.010 + sw, 0.026 * sign, -0.090))),
                                 tuple(h0 + Vector((0.012 + sw * 1.5, 0.028 * sign, -0.135)))], [0.016, 0.014, 0.012, 0.009])
    # clawed hands: three claws on each front paw; manacles on the wrists with trailing links
    for sign, k in ((1, "l"), (-1, "r")):
        leg = "fl" if k == "l" else "fr"
        paw = m.objects[f"{leg}_paw"].location.copy()
        lo0 = m.objects[f"{leg}_lo"].location.copy()
        for j in range(3):
            spread = (j - 1) * 0.020
            m.put_segment(f"claw_{k}{j}", paw + Vector((0.020, spread, -0.004)), paw + Vector((0.050, spread * 1.3, -0.012)), 0.008)
        d = (paw - lo0)
        wrist = paw - d.normalized() * 0.040
        _band(m, f"manacle_{k}", wrist - d.normalized() * 0.012, d, 0.030, 0.026)
        for j in range(LINKS):
            q = wrist + Vector((-0.030 * (j + 1), 0.012 * sign * j, -0.012 * j))
            q.z = max(q.z, 0.010)
            o = m.objects[f"link_{k}{j}"]
            o.location = q
            o.rotation_mode = "XYZ"
            o.rotation_euler = Euler((0.0, 0.5 * (1 if j % 2 else -1), 0.3))
    # the iron collar with a broken chain end hanging from it
    neck = chest + (head - chest) * 0.62 + Vector((0, 0, 0.004))
    _band(m, "collar", neck, head - chest, 0.050, 0.030)
    m.put_segment("neckbone", chest + Vector((0.060, 0, 0.030)), head - Vector((0.040, 0, 0.010)), 0.036)
    sw = 0.020 * math.sin(a + 0.4) if walking else 0.0
    c0 = neck + Vector((0.010, 0, -0.050))
    m.set_tube("collar_chain", [tuple(c0), tuple(c0 + Vector((0.006 + sw, 0, -0.040))), tuple(c0 + Vector((0.010 + sw * 1.4, 0.006, -0.080))),
                                tuple(c0 + Vector((0.014 + sw * 1.8, 0.010, -0.110)))], [0.016] * 4)
    # a chain wound twice round the ribs
    for i in range(2):
        cx = chest.x - 0.030 - 0.060 * i
        pts = []
        for j in range(9):
            ang = 2 * math.pi * j / 8
            pts.append((cx + 0.020 * math.sin(ang), 1.12 * s["chest_r"][1] * math.cos(ang),
                        chest.z - 0.005 + 1.10 * s["chest_r"][2] * math.sin(ang)))
        m.set_tube(f"wrap{i}", pts, [0.016] * 9)
    # the shackle at the hip; the "tail" is the long chain dragging behind it, with link knobs along it
    _band(m, "hip_shackle", hip + Vector((-s["hip_r"][0] * 0.80, 0, s["hip_r"][2] * 0.20)), Vector((1, 0, 0)), 0.030, 0.020)
    tail = m.objects["tail_a"].data.splines[0].points
    tail2 = m.objects["tail_b"].data.splines[0].points
    pts = [Vector(pt.co[:3]) for pt in tail] + [Vector(pt.co[:3]) for pt in tail2]
    for i in range(5):
        q = pts[min(len(pts) - 1, 2 + i * 3)]
        o = m.objects[f"dlink{i}"]
        o.location = q
        o.rotation_mode = "XYZ"
        o.rotation_euler = Euler((0.0, 0.6 * (1 if i % 2 else -1), 0.2))


def assign_depth_parts(m, depth_of):
    return Q.assign_depth_parts(m, depth_of)
