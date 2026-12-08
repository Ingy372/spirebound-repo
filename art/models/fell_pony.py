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
SIZE = 2.42
GROUND_STRETCH = 0.50
AUTO_PLACE = (1, 1)
SIGNATURE = ["mane", "stripe"]
CHECK = {"eye": 1, "size": (0.75, 1.15)}   # a pony: a little smaller than Tibia's war horse, never bigger
HEAD_PARTS = ["head", "snout", "nose", "muzzle", "eye", "ear"]
LEG_PARTS = ["leg_near", "leg_far", "paw_near", "paw_far", "sock_near", "sock_far"]   # the stockings are legs too

PARTS = Q.PARTS + ["neck", "mane", "stripe", "muzzle", "rim", "muscle", "sock_near", "sock_far", "glint", "jaw", "line", "bar"]
PIXEL_RULES = Q.pixel_rules(
    weight={"mane": 2.6, "stripe": 3.0, "muzzle": 2.0, "rim": 4.0, "eye": 9.0, "glint": 12.0, "sock_near": 1.8,
            "sock_far": 1.4, "muscle": 1.1, "jaw": 1.3, "tail_base": 2.4, "tail_tip": 2.4, "line": 3.0, "bar": 3.0},
    thin={"mane": 2, "stripe": 2, "rim": 2, "eye": 2, "glint": 1, "sock_near": 3, "sock_far": 3, "line": 2, "bar": 2},
    # one hide: body, belly, neck and the shoulder/haunch muscles shade into each other (form, not outlines)
    soft=[["body", "belly", "neck", "stripe", "muscle"], ["head", "jaw", "muzzle", "eye", "rim", "glint", "line"], ["mane"],
          ["leg_near", "sock_near", "paw_near", "bar"], ["leg_far", "sock_far", "paw_far"]],
    texture={"body": [0.22, 0.05], "neck": [0.22, 0.05], "muscle": [0.2, 0.04], "belly": [0.2, 0.04],
             "head": [0.2, 0.04], "jaw": [0.2, 0.04], "mane": [1.1, 0.30], "tail_base": [0.9, 0.25],
             "tail_tip": [0.9, 0.25]},
    selout=["body", "neck", "muscle"],
)

# Round 2 (the lead, 2026-12-08): stocky, not lean -- a deep barrel, a short thick neck and short legs; a bigger,
# blockier head with a jaw, nostrils and pricked ears; a face that looks at the player facing south; the brush mane
# along the whole crest with a forelock; a full swinging tail; jointed legs (knee, hock, fetlock) with a lighter upper
# leg into a dark stocking and darker hooves; a walk that keeps the legs under the body.
SPEC = Q.spec(
    hip=(-0.094, 0.262), hip_r=(0.112, 0.106, 0.112),               # a round croup
    chest=(0.050, 0.270), chest_r=(0.118, 0.104, 0.122),            # a deep chest
    belly_r=(0.136, 0.108, 0.094), belly_drop=0.034,                # the barrel
    head=(0.208, 0.424), head_r=(0.074, 0.058, 0.066),              # a big head on a short thick neck
    snout_tip=(0.348, 0.330), snout_r=(0.048, 0.042), snout_blunt=True,   # the face angled down, as a horse's
    nose_r=(0.016, 0.040, 0.018),
    eye=(0.040, 0.052, 0.024), eye_r=0.012,
    ear_root=(-0.040, 0.034, 0.048), ear_tip=(-0.036, 0.040, 0.112), ear_r=0.017,   # pricked straight up
    front_x=0.066, hind_x=-0.106, leg_top_z=0.200,
    front_y=0.074, hind_y=0.076, front_feet_y=0.104, hind_feet_y=0.118,
    upper=0.104, lower=0.096, leg_r=0.031, paw_r=(0.031, 0.027, 0.018),
    shoulder_r=(0.060, 0.036, 0.088), haunch_r=(0.074, 0.038, 0.094),
    stride=0.062, lift=0.042, stance=0.60, bob=0.010, nod=0.014,    # a walk: feet under the body, never flung out
    tail_len=0.200, tail_r=(0.036, 0.028), tail_raise=0.36, tail_curl=0.02, tail_split=0.25,
)
MANE_N = 16        # bristle tufts along the whole crest, poll to withers: the upright brush
FORELOCK = 3       # the forelock, falling over the forehead between the ears
STRIPE_N = 3       # the dorsal stripe in three pieces, following the back's curve
LEGS = ("fl", "fr", "hl", "hr")
HEAD_GROUP = ["head", "snout", "nose", "eye_l", "eye_r", "ear_l", "ear_r"]


def build(model_cls, facing):
    m = Q.build(model_cls, facing, SPEC, PARTS)
    m.capsule("neck", "neck", segments=12)
    m.capsule("mane_base", "mane", segments=8)
    for i in range(MANE_N):
        m.cone(f"mane{i}", "mane", segments=6)
    for i in range(FORELOCK):
        m.cone(f"forelock{i}", "mane", segments=5)
    for i in range(STRIPE_N):
        m.capsule(f"stripe{i}", "stripe", segments=6)
    m.ellipsoid("jaw", "jaw", radii=(0.052, 0.056, 0.044), segments=12, rings=8)        # the round cheek and jaw
    m.ellipsoid("muzzle", "muzzle", radii=(0.040, 0.044, 0.036), segments=12, rings=8)
    for k in ("l", "r"):
        m.cone(f"rim_{k}", "rim", segments=6)
        m.ellipsoid(f"glint_{k}", "glint", radii=(0.0045, 0.0045, 0.0045), segments=6, rings=4)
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
    # Facing north a raised head climbs off the top of the canvas (QUADRUPED_RULES): there it is drawn back a little
    # facing south the head is lowered in front of the chest, face to the viewer (round 3, the lead: as Tibia's horse);
    # facing north it sinks behind the withers so the figure foreshortens and only the ears show over the back
    shift = {"N": Vector((-0.085, 0, -0.075)), "S": Vector((0.030, 0.035, -0.095))}.get(view, Vector((0, 0, 0)))
    for n in HEAD_GROUP:
        m.objects[n].location = m.objects[n].location + shift
    chest, hip, head = p["chest"], p["hip"], p["head"] + shift
    hr, cr = SPEC["head_r"], SPEC["chest_r"]
    a, walking = p["a"], p["walking"]
    # a short thick neck from the top of the chest to the back of the skull
    withers = chest + Vector((-0.030, 0, cr[2] * 0.88))
    poll = head + Vector((-0.012, 0, hr[2] * 1.02))
    n0, n1 = chest + Vector((0.040, 0, 0.030)), head + Vector((-0.030, 0, -0.006))
    m.put_segment("neck", n0, n1, 0.074, 0.064)
    # the jaw and cheek under the back of the head, the mealy muzzle and the nostrils
    m.objects["jaw"].location = head + Vector((-0.004, 0, -0.030))
    nose = m.objects["nose"].location
    m.objects["muzzle"].location = nose + Vector((-0.026, 0, -0.002))
    for sign, k in ((1, "l"), (-1, "r")):
        m.objects[f"nostril_{k}"].location = nose + Vector((0.010, sign * 0.020, 0.004))
        e = m.objects[f"eye_{k}"].location
        m.objects[f"glint_{k}"].location = (e + Vector((0.004, sign * 0.005, 0.004)) if view != "N"
                                            else head)        # facing north the eyes would peek over the head       # the catch-light
        er = m.objects[f"ear_{k}"].location
        m.put_segment(f"rim_{k}", er + Vector((0, 0, 0.018)), er + Vector((0.002, sign * 0.004, 0.064)), 0.012, 0.007)
    if view == "N":
        # from behind the face is out of sight: the eyes, muzzle and nostrils would peek round the head (lesson 9)
        for n in ("eye_l", "eye_r", "muzzle", "nostril_l", "nostril_r", "glint_l", "glint_r"):
            m.objects[n].location = head
    # the upright brush mane along the whole crest, poll to withers, uneven bristle tips; the forelock
    # the crest: withers to poll, arched over the thick neck (a straight line runs inside it and hides the tufts)
    crest = lambda u: withers.lerp(poll, u) + Vector((0, 0, 0.012 + 0.040 * math.sin(math.pi * min(1.0, u * 1.15))))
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
        f0 = head + Vector((-0.040, side, hr[2] * 0.95))
        m.put_segment(f"forelock{i}", f0, f0 + Vector((0.060 + 0.010 * (i == 1), side * 0.8, -0.028)), 0.016, 0.012)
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

def assign_depth_parts(m, depth_of):
    """Near and far legs (Q), then the stockings and joints follow their leg; the shoulder and haunch muscles
    get their own lighter hide ramp so they read as forms."""
    Q.assign_depth_parts(m, depth_of)
    body_depth = (depth_of(m.objects["chest"].matrix_world.translation) +
                  depth_of(m.objects["hip"].matrix_world.translation)) / 2
    for leg in LEGS:
        far = depth_of(m.objects[f"{leg}_up"].matrix_world.translation) > body_depth + 0.005
        m.set_part(f"{leg}_lo", "sock_far" if far else "sock_near")
        m.set_part(f"{leg}_fetlock", "sock_far" if far else "sock_near")
        m.set_part(f"{leg}_joint", "leg_far" if far else "leg_near")
        for j in range(2):
            m.set_part(f"{leg}_bar{j}", "sock_far" if far else "bar")
        m.set_part(f"{leg}_muscle", "muscle")
