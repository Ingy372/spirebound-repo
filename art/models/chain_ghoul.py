"""Chain Ghoul: the Underkeep's chained dead, in its deeper wing (gen_monsters.py: undead, 900 health, 470 experience,
a melee bite and a thrown chain at range 3). Until now it wore Tibia's knight outfit, tinted. Built on
art/models/quadruped.py's walk, with its own gaunt body: it crawls on all fours.

One body (art/DETAIL_RULES.md rule 2): a starved prisoner of the old gaol, dead and still shackled, who walks on its
knuckles. Not a dog and not a man: long thin arms for front legs, bent human legs behind, a stooped back.

Identity (art/QUADRUPED_RULES.md step 1):
  Coat:      grey-violet corpse skin stretched over bone: a narrow ribcage with every rib standing out pale, a spine
             ridge of knobs, shoulder blades, a thin pelvis; lank grey-white hair. (Tibia's Ghoul stands upright and
             is mud-brown; ours crawls and is grey-violet and bone.)
  Signature: the chains, in cold light iron with a highlight on every link: an iron collar with a broken chain
             swinging under it, manacles on both wrists, a chain wound round the ribs, and a long chain dragging on
             the floor behind it from a shackle at the hip, its broken end trailing a frame late. Ghost-green eyes deep
             in black sockets, the brightest thing on it.
  Attitude:  stooped and dragging: the skull held low and forward on a thin neck, jaw hanging, the long arms
             reaching, the hind legs scraping along, the chains following late.
Look-alike: Tibia's Ghoul (an upright brown corpse) and its Skeleton.

Detail (art/DETAIL_RULES.md):
  1. A crawling corpse: a skull with brow ridge, black sockets, green eyes, cheekbones, a hanging jaw with teeth;
     a thin neck of vertebrae; a narrow ribcage with eight ribs, a spine of knobs, shoulder blades, a pelvis; long
     thin limbs with knobbly elbows and knees; clawed hands (three claws) and bony feet; the chains.
  3. No round lumps: the torso is a narrow cage of ribs over a slim core; every joint is a small bone knob.
  4. Lines: the ribs, the spine, the jaw line.
  5. Marks in three sizes: big chain runs, medium collar and manacles, small links, knobs, claws, teeth.
  7. Rims: the collar and manacles are pale-rimmed iron bands; each link has its own highlight.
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
GROUND_STRETCH = 0.25     # shorter front-to-back so it stays low and crawling seen from behind or in front
AUTO_PLACE = (1, 1)
SIGNATURE = ["chain", "rib"]
LEG_PARTS = ["leg_near", "leg_far", "paw_near", "paw_far", "claw"]
HEAD_PARTS = ["head", "snout", "socket", "eye", "teeth", "hair"]
CHECK = {"size": (0.85, 1.70), "legs_updown": 0.025, "head": 0.05}

PARTS = Q.PARTS + ["bone", "rib", "chain", "iron", "claw", "teeth", "hair", "socket"]
PIXEL_RULES = Q.pixel_rules(
    weight={"eye": 10.0, "chain": 3.0, "iron": 3.0, "bone": 2.6, "rib": 3.2, "claw": 3.0, "teeth": 3.4, "hair": 2.0,
            "socket": 4.0, "leg_near": 2.0, "leg_far": 1.6},
    thin={"chain": 2, "iron": 2, "bone": 2, "rib": 2, "claw": 2, "teeth": 2, "hair": 2, "socket": 2, "leg_near": 2,
          "leg_far": 2},
    soft=[["body", "belly", "rib", "bone"], ["head", "hair", "snout"], ["chain", "iron"]],
    texture={"body": [0.40, 0.20], "head": [0.30, 0.10], "chain": [0.0, 0.0], "leg_near": [0.2, 0.0], "leg_far": [0.2, 0.0]},
    selout=["body", "head", "chain", "rib"],
)
PIXEL_RULES["fur"] = []        # skin, not fur

SPEC = Q.spec(
    hip=(-0.120, 0.230), hip_r=(0.060, 0.070, 0.050),
    chest=(0.045, 0.300), chest_r=(0.105, 0.072, 0.085),            # only for the leg tops and the spec checks
    belly_r=(0.010, 0.010, 0.010), belly_drop=0.0,
    head=(0.280, 0.205), head_r=(0.070, 0.062, 0.068),              # the skull held low and forward
    snout_tip=(0.330, 0.190), snout_r=(0.001, 0.001), snout_blunt=True,
    nose_r=(0.001, 0.001, 0.001),
    eye=(0.050, 0.026, 0.012), eye_r=0.013,
    ear_root=(0.0, 0.0, 0.0), ear_tip=(0.0, 0.0, 0.001), ear_r=0.001,
    front_x=0.140, hind_x=-0.150, leg_top_z=0.280,
    front_y=0.075, hind_y=0.060, front_feet_y=0.140, hind_feet_y=0.095,
    upper=0.170, lower=0.165, leg_r=0.016, paw_r=(0.032, 0.024, 0.012),
    shoulder_r=(0.030, 0.026, 0.034), haunch_r=(0.030, 0.026, 0.034),
    stride=0.090, lift=0.050, bob=0.012, nod=0.022,
    tail_len=0.05, tail_r=(0.001, 0.001), tail_raise=0.0, tail_curl=0.0, tail_split=0.5,
)
RIBS = 4
KNOBS = 8
WRAP = 9
DRAG = 6
COLLAR_LINKS = 5
WRIST_LINKS = 3


def build(model_cls, facing):
    m = Q.build(model_cls, facing, SPEC, PARTS)
    m.ellipsoid("core", "body", radii=(0.100, 0.052, 0.070), segments=10, rings=6)     # the slim body under the ribs
    m.ellipsoid("pelvis", "bone", radii=(0.040, 0.060, 0.030), segments=8, rings=5)
    for k in ("l", "r"):
        m.box(f"blade_{k}", "bone", size=(0.070, 0.040, 0.012))                        # shoulder blades
        for j in range(RIBS):
            m.tube(f"rib_{k}{j}", "rib", points=4)
        m.ellipsoid(f"socket_{k}", "socket", radii=(0.020, 0.020, 0.018), segments=6, rings=4)
        m.ellipsoid(f"cheek_{k}", "head", radii=(0.020, 0.016, 0.014), segments=6, rings=4)
        m.tube(f"lock_{k}", "hair", points=4)
        m.frustum(f"manacle_{k}", "iron", top_ratio=1.0, segments=10)
        for j in range(3):
            m.cone(f"claw_{k}{j}", "claw", segments=4)
        for j in range(WRIST_LINKS):
            m.ellipsoid(f"wlink_{k}{j}", "chain", radii=(0.023, 0.010, 0.016), segments=6, rings=4)
    for leg in Q.LEG_PHASE:
        m.ellipsoid(f"{leg}_joint", "bone", radii=(0.016, 0.015, 0.016), segments=6, rings=4)
        m.cone(f"{leg}_spur", "bone", segments=5)                                     # sharp bone point at shoulder/hip
    m.tube("spine", "bone", points=6)
    for i in range(KNOBS):
        m.ellipsoid(f"knob{i}", "bone", radii=(0.016, 0.014, 0.018), segments=6, rings=4)
    m.capsule("neck", "bone", segments=6)
    m.ellipsoid("brow", "head", radii=(0.026, 0.066, 0.016), segments=8, rings=5)
    m.box("jaw", "head", size=(0.070, 0.056, 0.020))
    m.ellipsoid("mouth", "socket", radii=(0.030, 0.034, 0.018), segments=6, rings=4)
    for i in range(6):
        m.cone(f"tooth{i}", "teeth", segments=4)
    m.frustum("collar", "iron", top_ratio=1.0, segments=12)
    m.frustum("hip_shackle", "iron", top_ratio=1.0, segments=10)
    for i in range(COLLAR_LINKS):
        m.ellipsoid(f"clink{i}", "chain", radii=(0.029, 0.010, 0.022), segments=10, rings=6)   # flat rings, spaced apart
    for i in range(WRAP):
        m.ellipsoid(f"wrap{i}", "chain", radii=(0.024, 0.011, 0.016), segments=6, rings=4)
    for i in range(DRAG):
        m.ellipsoid(f"drag{i}", "chain", radii=(0.027, 0.012, 0.018), segments=6, rings=4)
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


def _link(m, name, q, along, i):
    """A chain link at q, lying along `along`, every other one turned a quarter so the run reads as links."""
    o = m.objects[name]
    o.location = q
    o.rotation_mode = "QUATERNION"
    quat = along.normalized().to_track_quat("X", "Z")
    if i % 2:
        quat = quat @ Euler((math.pi / 2, 0, 0)).to_quaternion()
    o.rotation_quaternion = quat


def _legs(m, t, chest, hip):
    """quadruped.pose's legs again, with the hind feet dragging (they lift a third as high) and the joints returned."""
    s = SPEC
    joints = {}
    for leg, phase in Q.LEG_PHASE.items():
        front, sign = leg[0] == "f", (-1 if leg[1] == "l" else 1)
        body = chest if front else hip
        x = s["front_x"] if front else s["hind_x"]
        top = Vector((x + (body.x - (s["chest"][0] if front else s["hip"][0])), sign * (s["front_y"] if front else s["hind_y"]),
                      s["leg_top_z"] + (body.z - (s["chest"][1] if front else s["hip"][1]))))
        fx, fz = Q._foot(s, t, phase, x + (0.012 if front else -0.004))
        if not front:
            fz *= 0.30                                    # the hind feet scrape along
        foot = Vector((fx, sign * (s["front_feet_y"] if front else s["hind_feet_y"]), s["paw_r"][2] + fz))
        d = foot - top
        dist = min(d.length, s["upper"] + s["lower"] - 1e-4)
        d.normalize()
        side = Vector((0, 0, 1)).cross(d) if abs(d.z) < 0.99 else Vector((0, 1, 0))
        bend = d.cross(side).normalized()
        if bend.x * (-1 if front else 1) < 0:
            bend = -bend
        a_ = (s["upper"] ** 2 + dist ** 2 - s["lower"] ** 2) / (2 * dist)
        h = math.sqrt(max(s["upper"] ** 2 - a_ ** 2, 0.0))
        knee = top + d * a_ + bend * h
        m.put_segment(f"{leg}_up", top, knee, s["leg_r"] * 1.15)
        m.put_segment(f"{leg}_lo", knee, foot, s["leg_r"] * 0.85)
        m.objects[f"{leg}_paw"].location = foot + Vector((0.012, 0, 0))
        m.objects[f"{leg}_muscle"].location = top + Vector((0, sign * 0.004, 0.010))
        mr = s["shoulder_r"] if front else s["haunch_r"]
        m.objects[f"{leg}_muscle"].scale = tuple(r * 0.45 for r in mr)    # no loose balls: the bone spur shows the joint
        tip = top + Vector((-0.030 if front else -0.034, sign * 0.012, 0.050 if front else 0.040))
        m.put_segment(f"{leg}_spur", top + Vector((0, 0, 0.004)), tip, 0.014)
        m.objects[f"{leg}_joint"].location = knee
        joints[leg] = (top, knee, foot)
    return joints


def pose(m, t):
    p = Q.pose(m, t)
    chest, hip, head, a, walking = p["chest"], p["hip"], p["head"], p["a"], p["walking"]
    s = SPEC
    side = _far_side(m)
    # Seen end-on the long low body foreshortens into a column. Facing away, the skull sinks behind the shoulders so the
    # back and hips are nearest; facing us, it comes up into the shoulders between the planted forelegs.
    shift = {2: Vector((-0.130, 0, -0.035)), 0: Vector((-0.120, 0, 0.120))}.get(side)
    if shift is not None:
        for nm in ("head", "snout", "nose", "eye_l", "eye_r", "ear_l", "ear_r"):
            m.objects[nm].location = m.objects[nm].location + shift
        head = head + shift
    # the quadruped's round body is replaced by a slim core, a rib cage and a pelvis
    for nm in ("chest", "hip", "belly"):
        m.objects[nm].scale = (0.001, 0.001, 0.001)
    m.objects["core"].location = (chest + hip) / 2 + Vector((0.030, 0, 0.020))
    m.objects["core"].rotation_mode = "XYZ"
    m.objects["core"].rotation_euler = Euler((0, -0.25, 0))
    m.objects["pelvis"].location = hip + Vector((0, 0, 0.010))
    joints = _legs(m, t, chest, hip)
    # the spine ridge from the neck over the stooped back to the pelvis, with knobs
    back = [chest + Vector((0.060, 0, 0.075)), chest + Vector((0.010, 0, 0.098)), chest + Vector((-0.050, 0, 0.092)),
            (chest + hip) / 2 + Vector((-0.010, 0, 0.070)), hip + Vector((0.020, 0, 0.055)), hip + Vector((-0.040, 0, 0.040))]
    m.set_tube("spine", [tuple(q) for q in back], [0.012] * 6)
    for i in range(KNOBS):
        u = i / (KNOBS - 1) * (len(back) - 1)
        k = min(int(u), len(back) - 2)
        q = back[k] + (back[k + 1] - back[k]) * (u - k)
        m.objects[f"knob{i}"].location = q + Vector((0, 0, 0.008))
    # ribs: pale, standing proud of the slim core, four on each side
    for sign, k in ((1, "l"), (-1, "r")):
        o = m.objects[f"blade_{k}"]
        o.location = chest + Vector((-0.010, 0.040 * sign, 0.085))
        o.rotation_mode = "XYZ"
        o.rotation_euler = Euler((0.35 * sign, 0.10, 0.0))
        for j in range(RIBS):
            x = chest.x + 0.030 - 0.038 * j
            top = Vector((x, 0.012 * sign, chest.z + 0.090 - 0.006 * j))
            pts = [top, Vector((x + 0.006, 0.060 * sign, chest.z + 0.060)), Vector((x + 0.014, 0.074 * sign, chest.z + 0.005)),
                   Vector((x + 0.028, 0.050 * sign, chest.z - 0.045 + 0.008 * j))]
            m.set_tube(f"rib_{k}{j}", [tuple(q) for q in pts], [0.009] * 4)
    # the skull: brow ridge over black sockets with the green eyes deep in them, cheekbones, the hanging jaw
    m.put_segment("neck", chest + Vector((0.080, 0, 0.060)), head - Vector((0.040, 0, -0.004)), 0.018)
    m.objects["brow"].location = head + Vector((0.042, 0, 0.050))
    for sign, k in ((1, "l"), (-1, "r")):
        far = side == sign or side == 2
        sock = head + Vector((0.050, 0.027 * sign, 0.026))
        m.objects[f"socket_{k}"].location = sock
        m.objects[f"socket_{k}"].scale = (0.0005,) * 3 if side == 2 else (0.024, 0.024, 0.021)
        m.objects[f"eye_{k}"].location = sock + Vector((0.017, 0.004 * sign, 0.0))
        m.objects[f"eye_{k}"].scale = (0.0005,) * 3 if far else (s["eye_r"],) * 3
        m.objects[f"cheek_{k}"].location = head + Vector((0.040, 0.046 * sign, -0.020))
    hinge = head + Vector((0.010, 0, -0.045))
    gape = 0.50 + (0.10 * math.sin(2 * a) if walking else 0.0)
    jr = Euler((0.0, gape, 0.0)).to_matrix()
    jo = m.objects["jaw"]
    jo.location = hinge + jr @ Vector((0.045, 0, -0.004))
    jo.rotation_mode = "XYZ"
    jo.rotation_euler = Euler((0.0, gape, 0.0))
    m.objects["mouth"].location = hinge + Vector((0.044, 0, -0.008))
    for i in range(3):
        y = -0.020 + 0.020 * i
        up = head + Vector((0.064, y, -0.028))
        m.put_segment(f"tooth{i}", up, up + Vector((0.004, 0, -0.022)), 0.009)
        lo = hinge + jr @ Vector((0.074, y, 0.006))
        m.put_segment(f"tooth{i + 3}", lo, lo + jr @ Vector((0.0, 0, 0.020)), 0.009)
    # lank hair down both sides of the skull, swinging late
    lag = a - 0.8
    for sign, k in ((1, "l"), (-1, "r")):
        h0 = head + Vector((-0.010, 0.052 * sign, 0.040))
        sw = 0.012 * math.sin(lag) if walking else 0.0
        m.set_tube(f"lock_{k}", [tuple(h0), tuple(h0 + Vector((0.004, 0.016 * sign, -0.040))),
                                 tuple(h0 + Vector((0.008 + sw, 0.022 * sign, -0.090))),
                                 tuple(h0 + Vector((0.010 + sw * 1.5, 0.024 * sign, -0.130)))], [0.014, 0.012, 0.010, 0.008])
    # clawed hands; manacles on the wrists with a few links hanging
    for sign, k in ((1, "l"), (-1, "r")):
        leg = "fl" if k == "l" else "fr"
        top, knee, foot = joints[leg]
        paw = m.objects[f"{leg}_paw"].location.copy()
        for j in range(3):
            spread = (j - 1) * 0.020
            m.put_segment(f"claw_{k}{j}", paw + Vector((0.018, spread, -0.004)), paw + Vector((0.054, spread * 1.3, -0.012)), 0.008)
        d = foot - knee
        wrist = foot - d.normalized() * 0.050
        _band(m, f"manacle_{k}", wrist, d, 0.026, 0.026)
        for j in range(WRIST_LINKS):
            q = wrist + Vector((-0.024 * (j + 1), 0.010 * sign * j, -0.014 * (j + 1)))
            q.z = max(q.z, 0.010)
            _link(m, f"wlink_{k}{j}", q, Vector((-1, 0.2 * sign, -0.4)), j)
    # the collar, and its broken chain: down from the neck to the floor, then trailing back along the ground beside the
    # forelegs on the side nearest the viewer, a frame late. Big flat links spaced apart, each turned to face the camera,
    # so every one reads as a dark ring with a light pixel, not as a line or more dark leg.
    neck = chest + (head - chest) * 0.62 + Vector((0, 0, 0.012))
    _band(m, "collar", neck, head - chest, 0.044, 0.042)
    late = 2 * math.pi * ((t or 0.0) - 0.125)
    sw = 0.020 * math.sin(late) if walking else 0.0
    ny = {1: -1.0, -1: 1.0}.get(side, 1.0)                                # the near side (end views: one side)
    floor = 0.020
    drop = neck + Vector((0.030, 0.020 * ny, -0.040))
    if side == 0:      # facing us: hangs from under the jaw toward the viewer, then lies on the floor to one side
        path = [drop, Vector((neck.x + 0.110 + sw, 0.050 * ny, floor + 0.020)), Vector((neck.x + 0.150 + sw, 0.200 * ny, floor))]
    else:              # side views and from behind: down in front of the near foreleg, then back along the floor outside it
        path = [drop, Vector((drop.x + 0.020 + sw * 0.5, 0.170 * ny, floor + 0.010)),
                Vector((chest.x - 0.220 + sw * 1.5, 0.230 * ny, floor))]
    segs = [(path[j], path[j + 1]) for j in range(len(path) - 1)]
    total = sum((b - a_).length for a_, b in segs)
    for i in range(COLLAR_LINKS):
        dist = min(total, 0.020 + 0.100 * i)                               # a fixed step: clear gaps between the links
        for a_, b in segs:
            L = (b - a_).length
            if dist <= L:
                break
            dist -= L
        q = a_ + (b - a_) * (dist / L)
        q.z = max(q.z, floor)
        d = (b - a_).normalized()
        thin = Vector((0, 1, 0)) if side in (1, -1) else Vector((1, 0, 0))
        if abs(d.dot(thin)) > 0.8:
            thin = Vector((0, 0, 1))
        thin = (thin - d * d.dot(thin)).normalized()
        from mathutils import Matrix
        rot = Matrix((d, thin, d.cross(thin))).transposed()
        o = m.objects[f"clink{i}"]
        o.location = q
        o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = rot.to_quaternion()
    # a chain wound round the ribcage, link by link
    for i in range(WRAP):
        ang = 2 * math.pi * i / WRAP
        cx = chest.x - 0.030 + 0.050 * (i / WRAP)
        q = Vector((cx, 0.084 * math.cos(ang), chest.z + 0.010 + 0.094 * math.sin(ang)))
        tangent = Vector((0.004, -math.sin(ang), math.cos(ang)))
        _link(m, f"wrap{i}", q, tangent, i)
    # the hip shackle and the long chain dragging on the floor behind it, the broken end a frame late
    shackle = hip + Vector((-0.050, 0, 0.020))
    _band(m, "hip_shackle", shackle, Vector((1, 0, 0)), 0.026, 0.020)
    prev = shackle
    for i in range(DRAG):
        u = (i + 1) / DRAG
        wob = 0.030 * math.sin(late - 0.5 * i) * u if walking else 0.0
        q = shackle + Vector((-0.030 - 0.140 * u, 0.020 * math.sin(u * 3.0) + wob, 0.0))
        q.z = max(0.012, shackle.z * (1 - u * 1.8))
        _link(m, f"drag{i}", q, q - prev, i)
        prev = q


def assign_depth_parts(m, depth_of):
    return Q.assign_depth_parts(m, depth_of)
