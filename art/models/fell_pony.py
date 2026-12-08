"""Fell Pony (Floor 2's first mount, "The First Saddle"; design docs/superpowers/specs/2026-12-07-floor2-mounts-design.md
sections 5, 6 and 8): a small, stocky highland pony that grazes the Downs in herds with the roe and the wethers.
Built on art/models/quadruped.py. No saddle or rider here: the riding pose comes later from the outfit session.

Identity (art/QUADRUPED_RULES.md step 1):
  Coat:      three coats, one per herd (the herd you gentle decides): dun (sand with black points), grulla (mouse-slate
             with black points) and red dun (copper with liver points). Tibia's horses are bay, brown or dappled grey
             with flaxen manes; ours are duns with "primitive" markings.
  Signature: a short UPRIGHT brush mane, dark, standing up off the neck like a scrubbing brush (Tibia's horses have a
             long flowing pale mane and forelock), and a dark stripe running the length of the spine into the tail.
  Attitude:  a sturdy, sure-footed hill pony: deep barrel, short thick neck carried level, head low and alert, ears up.

Detail (art/DETAIL_RULES.md): what a child draws for a pony: a deep round barrel, a short thick neck with an
upright brush mane and a forelock, a big blocky head with a jaw, nostrils, a mouth line and small pricked ears, four
short jointed legs (knee, hock, fetlock) on round hooves, and a full tail. Here: a lit back and croup over a shadowed
belly, shoulder and haunch muscles a touch lighter than the hide, a pale mealy muzzle, dark eyes with a catch-light,
dark ear rims; the upper legs a little darker than the coat into dark stockings and darker hooves. Marks in three
sizes: the dark points, mane and tail (big), the dorsal stripe and the mealy muzzle (medium), the faint zebra bars on
the upper legs, the nostrils, the ear rims and the catch-lights (small).
Real proportion: a fell pony stands about as tall at the withers as it is long from chest to rump; its legs are
about as long as the barrel is deep (short-legged); the head is nearly as long as the neck.
"""
from __future__ import annotations

import math

from mathutils import Vector

import quadruped as Q

NAME = "fell_pony"
WALK_FRAMES = 8
PALETTE = "fell_pony"
HEIGHT_SHEAR = 0.30
LEAN = 14.0
REFERENCE = "look_392.png"    # Tibia's War Horse, the closest mount (size and walk only; never shipped)
SIZE = 2.32
GROUND_STRETCH = 0.50
AUTO_PLACE = (1, 1)
# South is east turned about the diagonal and north is west, as in every Tibia sprite (QUADRUPED_RULES "How Tibia
# builds a horse"); only the side views are modelled.
DIAGONAL_VIEWS = True
SIGNATURE = ["mane", "stripe"]
CHECK = {"eye": 1, "size": (0.75, 1.15)}   # a pony: a little smaller than Tibia's war horse, never bigger
HEAD_PARTS = ["head", "snout", "nose", "muzzle", "eye", "ear"]
LEG_PARTS = ["leg_near", "leg_far", "paw_near", "paw_far", "sock_near", "sock_far", "sock_mid"]   # the stockings are legs too

PARTS = Q.PARTS + ["neck", "mane", "stripe", "muzzle", "rim", "muscle", "sock_near", "sock_far", "glint", "jaw", "line", "bar",
                   "mane_hi", "sock_mid", "pad", "pad_rim", "strap", "rope"]
PIXEL_RULES = Q.pixel_rules(
    weight={"mane": 2.6, "stripe": 3.0, "muzzle": 2.0, "rim": 4.0, "eye": 9.0, "glint": 12.0, "sock_near": 1.8,
            "sock_far": 1.4, "muscle": 1.1, "jaw": 1.3, "tail_base": 2.4, "tail_tip": 2.4, "line": 3.0, "bar": 3.0,
            "mane_hi": 3.0, "sock_mid": 1.8, "pad": 1.6, "pad_rim": 3.5, "strap": 3.5, "rope": 4.0},
    thin={"mane": 2, "stripe": 2, "rim": 2, "eye": 2, "glint": 1, "sock_near": 3, "sock_far": 3, "line": 2, "bar": 2,
          "mane_hi": 2, "pad_rim": 2, "strap": 2, "rope": 2},
    # one hide: body, belly, neck and the shoulder/haunch muscles shade into each other (form, not outlines)
    soft=[["body", "belly", "neck", "stripe", "muscle"], ["head", "snout", "nose", "ear", "jaw", "muzzle", "eye", "rim", "glint", "line"], ["mane", "mane_hi"],
          ["leg_near", "sock_mid", "sock_near", "paw_near", "bar"], ["pad", "pad_rim"], ["strap"], ["rope"], ["leg_far", "sock_far", "paw_far"]],
    # Tibia's horses: clean tone steps, no grain, a solid dark outline all round (no coloured lit-side outline)
    texture={"body": [0.06, 0.0], "neck": [0.06, 0.0], "muscle": [0.06, 0.0], "belly": [0.06, 0.0],
             "head": [0.06, 0.0], "jaw": [0.06, 0.0], "snout": [0.0, 0.0], "leg_near": [0.0, 0.0], "leg_far": [0.0, 0.0],
             "mane": [0.6, 0.15], "tail_base": [0.6, 0.15], "tail_tip": [0.6, 0.15]},
)
PIXEL_RULES["selout"] = []
PIXEL_RULES["fur"] = []

# Round 4 (the lead and Jay, 2026-12-08: "the back legs come too close to the front"): built to Tibia's horse
# construction, measured on its Horse 435 east view in the 64 px cell: a barrel about 40 px long and 17 deep, about
# 14 px of leg showing under it, the hind feet under the rump and the front feet under the chest at the two ends of the
# barrel, the neck rising steeply from the withers so the head (about 0.4 of the barrel) sits above the front legs with
# its top about 14 px over the back line, the tail full to the ground. A pony keeps a slightly deeper barrel.
SPEC = Q.spec(
    hip=(-0.104, 0.262), hip_r=(0.106, 0.094, 0.098),               # a round croup
    chest=(0.092, 0.268), chest_r=(0.112, 0.096, 0.104),            # the chest at the front end of the barrel
    belly_r=(0.170, 0.094, 0.094), belly_drop=0.018,                # the barrel, about twice as long as deep
    head=(0.250, 0.488), head_r=(0.096, 0.070, 0.084),              # up over the front legs on a steep neck
    snout_tip=(0.392, 0.372), snout_r=(0.064, 0.058), snout_blunt=False,   # the face angled down, as a horse's
    nose_r=(0.016, 0.040, 0.018),
    eye=(0.040, 0.052, 0.024), eye_r=0.012,
    ear_root=(-0.040, 0.034, 0.048), ear_tip=(-0.040, 0.040, 0.112), ear_r=0.017,   # pricked straight up
    front_x=0.120, hind_x=-0.126, leg_top_z=0.196,                 # the feet at the two ends of the barrel
    front_y=0.066, hind_y=0.066, front_feet_y=0.090, hind_feet_y=0.090,
    upper=0.108, lower=0.100, leg_r=0.035, paw_r=(0.031, 0.027, 0.018),
    shoulder_r=(0.050, 0.030, 0.070), haunch_r=(0.060, 0.032, 0.076),
    stride=0.112, lift=0.066, stance=0.56, bob=0.040, nod=0.020, hoofed=True,    # Tibia's horse: front feet travel ~20 px, the body bobs ~4 px
    tail_len=0.240, tail_r=(0.032, 0.038), tail_raise=0.22, tail_curl=0.02, tail_split=0.25,   # full, to the ground
)
FAR_E = "l"        # which eye is on the far side facing east
TACK = False       # the tacked mount sets this (fell_pony_tacked.py); the wild herd animal has none
TAIL_STRANDS = 4   # hair strands down the tail, alternating light and dark
MANE_N = 16        # bristle tufts along the whole crest, poll to withers: the upright brush
FORELOCK = 3       # the forelock, falling over the forehead between the ears
STRIPE_N = 3       # the dorsal stripe in three pieces, following the back's curve
LEGS = ("fl", "fr", "hl", "hr")
HEAD_GROUP = ["head", "snout", "nose", "eye_l", "eye_r", "ear_l", "ear_r"]


def build(model_cls, facing):
    m = Q.build(model_cls, facing, SPEC, PARTS)
    m.capsule("neck", "neck", segments=12)
    m.capsule("neck2", "neck", segments=12)
    m.capsule("mane_base", "mane", segments=8)
    for i in range(MANE_N):
        m.cone(f"mane{i}", "mane_hi" if i % 3 == 1 else "mane", segments=6)     # hair: a light strand every third
    for i in range(TAIL_STRANDS):
        for j in range(2):
            m.capsule(f"tstrand{i}_{j}", "mane_hi" if i % 2 == 0 else "mane", segments=5)
    for i in range(FORELOCK):
        m.cone(f"forelock{i}", "mane", segments=5)
    for i in range(STRIPE_N):
        m.capsule(f"stripe{i}", "stripe", segments=6)
    m.ellipsoid("jaw", "jaw", radii=(0.064, 0.064, 0.054), segments=12, rings=8)        # the round cheek and jaw
    m.ellipsoid("muzzle", "muzzle", radii=(0.040, 0.044, 0.036), segments=12, rings=8)
    for k in ("l", "r"):
        m.cone(f"rim_{k}", "rim", segments=6)
        m.ellipsoid(f"glint_{k}", "glint", radii=(0.0065, 0.0065, 0.0065), segments=6, rings=4)
        m.ellipsoid(f"nostril_{k}", "nose", radii=(0.008, 0.008, 0.009), segments=6, rings=4)
    for leg in LEGS:
        front = leg[0] == "f"
        m.ellipsoid(f"{leg}_joint", "leg_near", radii=(0.031, 0.030, 0.032) if front else (0.036, 0.030, 0.036),
                    segments=8, rings=6)                     # knee (front) or hock (hind)
        m.ellipsoid(f"{leg}_fetlock", "sock_near", radii=(0.026, 0.025, 0.022), segments=8, rings=6)
        for j in range(2):                                   # faint "zebra" bars: a dun's primitive leg barring
            m.ellipsoid(f"{leg}_bar{j}", "bar", radii=(0.036, 0.036, 0.0055), segments=10, rings=4)
    for k in ("l", "r"):
        m.capsule(f"mouth_{k}", "line", segments=6)          # the mouth line back from the muzzle
    if TACK:
        # the herder's tack (round 5, the lead): a blanket in one strong colour with a border, a girth, a rope halter
        m.ellipsoid("pad_rim", "pad_rim", radii=(0.090, 0.120, 0.052), segments=18, rings=8)
        m.ellipsoid("pad", "pad", radii=(0.082, 0.114, 0.056), segments=18, rings=8)
        m.ellipsoid("girth", "strap", radii=(0.013, 0.106, 0.124), segments=18, rings=8)
        m.ellipsoid("noseband", "rope", radii=(0.009, 0.062, 0.058), segments=14, rings=6)
        for k in ("l", "r"):
            m.capsule(f"cheek_{k}", "rope", segments=5)
        m.capsule("lead", "rope", segments=5)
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


def pose(m, t):
    p = Q.pose(m, t)
    view = _facing(m)
    # north and south are made from west and east (DIAGONAL_VIEWS): no per-view poses
    chest, hip, head = p["chest"], p["hip"], p["head"]
    if not p["walking"]:
        # standing, each pair is staggered as Tibia's horse stands (left fore a step forward, left hind a step back),
        # so the far legs show beside the near ones instead of hiding exactly behind them
        s = SPEC
        for leg, dx in (("fl", 0.034), ("fr", -0.006), ("hl", -0.030), ("hr", 0.012)):
            front, sign = leg[0] == "f", (-1 if leg[1] == "l" else 1)
            body = chest if front else hip
            x = s["front_x"] if front else s["hind_x"]
            top = Vector((x + (body.x - (s["chest"][0] if front else s["hip"][0])), sign * (s["front_y"] if front else s["hind_y"]),
                          s["leg_top_z"] + (body.z - (s["chest"][1] if front else s["hip"][1]))))
            foot = Vector((x + (0.012 if front else -0.004) + dx, sign * (s["front_feet_y"] if front else s["hind_feet_y"]),
                           s["paw_r"][2]))
            Q._leg(m, s, leg, top, foot, front)
    hr, cr = SPEC["head_r"], SPEC["chest_r"]
    a, walking = p["a"], p["walking"]
    # a short thick neck from the top of the chest to the back of the skull
    withers = chest + Vector((-0.030, 0, cr[2] * 0.88))
    poll = head + Vector((-0.020, 0, hr[2] * 0.96))
    # an arched neck in two pieces: up from the chest, then curving forward into the back of the skull
    n0, n1 = chest + Vector((0.040, 0, 0.040)), head + Vector((-0.040, 0, -0.016))
    nm = n0.lerp(n1, 0.5) + Vector((-0.034, 0, 0.026))
    m.put_segment("neck", n0, nm, 0.078, 0.070)
    m.put_segment("neck2", nm, n1, 0.070, 0.062)
    # the jaw and cheek under the back of the head, the mealy muzzle and the nostrils
    m.objects["jaw"].location = head + Vector((-0.012, 0, -0.036))
    nose = m.objects["nose"].location
    m.objects["muzzle"].location = nose + Vector((-0.026, 0, -0.002))
    for sign, k in ((1, "l"), (-1, "r")):
        m.objects[f"nostril_{k}"].location = nose + Vector((0.010, sign * 0.020, 0.004))
        e = m.objects[f"eye_{k}"].location
        m.objects[f"glint_{k}"].location = e + Vector((0.005, sign * 0.007, 0.004))      # the catch-light
        # in a side view the far eye would sit on the skyline as a stray dot (DETAIL_RULES lesson 9): tuck it away
        if (view == "E" and k == FAR_E) or (view == "W" and k != FAR_E):
            m.objects[f"eye_{k}"].location = head
            m.objects[f"glint_{k}"].location = head
        er = m.objects[f"ear_{k}"].location
        m.put_segment(f"rim_{k}", er + Vector((0, 0, 0.018)), er + Vector((0.002, sign * 0.004, 0.064)), 0.012, 0.007)
    # the upright brush mane along the whole crest, poll to withers, uneven bristle tips; the forelock
    # the crest: withers to poll, arched over the thick neck (a straight line runs inside it and hides the tufts)
    arch = nm + Vector((-0.030, 0, 0.066))                 # the top of the arched crest
    crest = lambda u: (withers * (1 - u) ** 2 + arch * 2 * u * (1 - u) + poll * u * u) + Vector((0, 0, 0.010))
    m.put_segment("mane_base", crest(0.0), crest(1.0) + Vector((0.004, 0, 0.010)), 0.024, 0.018)
    sway = 0.003 * math.sin(a * 2) if walking else 0.0
    for i in range(MANE_N):
        u = i / (MANE_N - 1)
        base = crest(u) + Vector((0, 0, 0.008))
        h = 0.046 + 0.012 * math.sin(u * math.pi) + 0.010 * ((i * 7) % 3 - 1)
        up = Vector((-0.25 + sway * 10, 0, 1.0)).normalized()
        m.put_segment(f"mane{i}", base, base + up * h, 0.016, 0.009)
    for i in range(FORELOCK):
        side = (i - 1) * 0.016
        f0 = head + Vector((-0.036, side, hr[2] * 1.00))      # falls forward over the brow to the eyes
        m.put_segment(f"forelock{i}", f0, f0 + Vector((0.070 + 0.012 * (i == 1), side * 0.8, -0.050 - 0.010 * (i == 1))),
                      0.017, 0.012)
    # the dorsal stripe: from the withers along the top of the back to the root of the tail, a little proud of the
    # hide so it shows on the back line facing east and west
    back = [withers + Vector((-0.010, 0, 0.004)), chest.lerp(hip, 0.5) + Vector((0, 0, cr[2] * 0.98)),
            hip + Vector((0.000, 0, SPEC["hip_r"][2] * 1.00)), hip + Vector((-SPEC["hip_r"][0] * 0.80, 0, SPEC["hip_r"][2] * 0.40))]
    for i in range(STRIPE_N):
        m.put_segment(f"stripe{i}", back[i], back[i + 1], 0.017, 0.010)
    # leg joints: the knee or hock where the upper leg meets the lower, the fetlock just above the hoof
    for leg in LEGS:
        knee = m.objects[f"{leg}_lo"].location.copy()
        foot = m.objects[f"{leg}_paw"].location - Vector((0.012, 0, 0))
        m.objects[f"{leg}_joint"].location = knee
        m.objects[f"{leg}_fetlock"].location = knee.lerp(foot, 0.80)
        top = m.objects[f"{leg}_up"].location.copy()
        d = (knee - top).normalized()
        for j, u in enumerate((0.55, 0.80)):
            b = m.objects[f"{leg}_bar{j}"]
            b.rotation_mode = "QUATERNION"
            b.rotation_quaternion = d.to_track_quat("Z", "Y")
            b.location = top.lerp(knee, u)
    for sign, k in ((1, "l"), (-1, "r")):
        m.put_segment(f"mouth_{k}", nose + Vector((-0.012, sign * 0.030, -0.026)),
                      nose + Vector((-0.060, sign * 0.036, -0.022)), 0.006)
    # the tail: a full dark tail from the croup, hanging back and down, swinging side to side in the walk
    tb = hip + Vector((-SPEC["hip_r"][0] * 0.88, 0, SPEC["hip_r"][2] * 0.35))
    ang = (SPEC["tail_raise"] - 1.0) * (math.pi / 2)
    swing = 0.050 * math.sin(a) if walking else 0.0
    pts, radii = [], []
    for i in range(Q.TAIL_N + 1):
        u = i / Q.TAIL_N
        bend = ang - 0.55 * u
        q = tb + Vector((-math.cos(bend) * SPEC["tail_len"] * u, 0, math.sin(bend) * SPEC["tail_len"] * u))
        q.y = SPEC["tail_curl"] * math.sin(math.pi * u * 0.7) + swing * u * u
        q.z = max(q.z, 0.020)
        pts.append(tuple(q))
        radii.append(SPEC["tail_r"][0] + (SPEC["tail_r"][1] - SPEC["tail_r"][0]) * u + 0.010 * math.sin(math.pi * u))
    split = int(Q.TAIL_N * SPEC["tail_split"])
    m.set_tube("tail_a", pts[:split + 1], radii[:split + 1])
    m.set_tube("tail_b", pts[split:], radii[split:])
    # hair strands down the tail: light and dark locks on its surface, so it reads as hair, not a dark tube
    for i in range(TAIL_STRANDS):
        side = (i - 1.5) * 0.016
        q0, q1, q2 = (Vector(pts[k]) + Vector((0.004 * (i % 2), side, 0.006)) for k in (2, 7, Q.TAIL_N))
        m.put_segment(f"tstrand{i}_0", q0, q1, 0.010, 0.008)
        m.put_segment(f"tstrand{i}_1", q1, q2 + Vector((0, side * 0.6, 0)), 0.009, 0.006)
    if TACK:
        bm = chest.lerp(hip, 0.40)
        for n, dz in (("pad", 0.068), ("pad_rim", 0.060)):
            o = m.objects[n]
            o.location = bm + Vector((0, 0, dz))
        m.objects["girth"].location = chest.lerp(hip, 0.24) + Vector((0, 0, -0.004))
        tip = m.objects["nose"].location
        nb = head.lerp(tip, 0.62)
        d = (tip - head).normalized()
        o = m.objects["noseband"]
        o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = d.to_track_quat("Z", "Y") @ Vector((1, 0, 0)).rotation_difference(Vector((0, 0, 1)))
        o.location = nb
        for sign, k in ((1, "l"), (-1, "r")):
            m.put_segment(f"cheek_{k}", nb + Vector((-0.010, sign * 0.058, 0.010)), poll + Vector((0.010, sign * 0.050, -0.010)), 0.006)
        m.put_segment("lead", nb + Vector((0.000, 0, -0.052)), nb + Vector((-0.070, 0.020, -0.150)), 0.006)

def assign_depth_parts(m, depth_of):
    """Near and far legs (Q), then the stockings and joints follow their leg; the shoulder and haunch muscles
    get their own lighter hide ramp so they read as forms."""
    Q.assign_depth_parts(m, depth_of)
    body_depth = (depth_of(m.objects["chest"].matrix_world.translation) +
                  depth_of(m.objects["hip"].matrix_world.translation)) / 2
    for leg in LEGS:
        far = depth_of(m.objects[f"{leg}_up"].matrix_world.translation) > body_depth + 0.005
        m.set_part(f"{leg}_lo", "sock_far" if far else "sock_mid")     # the stocking blends up into the coat
        m.set_part(f"{leg}_fetlock", "sock_far" if far else "sock_near")
        m.set_part(f"{leg}_joint", "leg_far" if far else "leg_near")
        for j in range(2):
            m.set_part(f"{leg}_bar{j}", "sock_far" if far else "bar")
        m.set_part(f"{leg}_muscle", "muscle")
