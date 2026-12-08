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

Detail (art/DETAIL_RULES.md): a deep barrel on short strong legs with dark lower legs and dark round hooves; a short
thick neck; a broad forehead tapering to a pale "mealy" muzzle with dark nostrils; small ears with dark rims; a pale
belly and inner thighs; a long dark tail hanging straight; the dorsal stripe from the mane to the tail. Marks in
three sizes: the mane and the tail (big), the stripe, the pale belly and the muzzle (medium), the nostrils, the ear
rims and the hooves (small).
Real proportion: a fell pony stands about as tall at the withers as it is long from chest to rump; the legs are
about as long as the barrel is deep; the head is about two thirds of the neck's length.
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
GROUND_STRETCH = 0.9
AUTO_PLACE = (1, 1)
SIGNATURE = ["mane", "stripe"]
CHECK = {"eye": 1, "size": (0.75, 1.15)}   # a pony: a little smaller than Tibia's war horse, never bigger
HEAD_PARTS = ["head", "snout", "nose", "muzzle", "eye", "ear"]

PARTS = Q.PARTS + ["neck", "mane", "stripe", "muzzle", "rim"]
PIXEL_RULES = Q.pixel_rules(
    weight={"mane": 2.4, "stripe": 3.0, "muzzle": 1.8, "rim": 4.0, "eye": 9.0},
    thin={"mane": 2, "stripe": 2, "rim": 2, "eye": 2},
    soft=[["body", "belly", "neck", "stripe"], ["head", "muzzle", "eye", "rim"], ["mane"]],
    texture={"body": [0.35, 0.08], "neck": [0.35, 0.08], "head": [0.35, 0.08], "mane": [1.1, 0.30],
             "tail_tip": [1.0, 0.25]},
    selout=["body", "neck"],
)

SPEC = Q.spec(
    hip=(-0.112, 0.306), hip_r=(0.110, 0.076, 0.104),               # a round rump
    chest=(0.060, 0.318), chest_r=(0.112, 0.078, 0.114),            # a deep chest
    belly_r=(0.140, 0.077, 0.084), belly_drop=0.046,                # the barrel
    head=(0.222, 0.495), head_r=(0.056, 0.048, 0.056),              # carried up on an arched neck, alert
    snout_tip=(0.322, 0.405), snout_r=(0.036, 0.032), snout_blunt=True,   # the face angled down, as a horse's
    nose_r=(0.012, 0.026, 0.014),
    eye=(0.020, 0.046, 0.020), eye_r=0.010,
    ear_root=(-0.034, 0.028, 0.040), ear_tip=(-0.040, 0.036, 0.096), ear_r=0.014,   # small ears, pricked up
    front_x=0.074, hind_x=-0.124, leg_top_z=0.262,
    front_y=0.058, hind_y=0.058, front_feet_y=0.084, hind_feet_y=0.082,
    upper=0.140, lower=0.124, leg_r=0.025, paw_r=(0.029, 0.025, 0.017),
    shoulder_r=(0.054, 0.040, 0.086), haunch_r=(0.070, 0.044, 0.096),
    stride=0.120, lift=0.080, bob=0.014, nod=0.016,
    tail_len=0.180, tail_r=(0.030, 0.022), tail_raise=0.18, tail_curl=0.0, tail_split=0.30,
)
MANE_N = 9         # bristle tufts along the neck's crest: the upright brush
STRIPE_N = 3       # the dorsal stripe in three pieces, following the back's curve


def build(model_cls, facing):
    m = Q.build(model_cls, facing, SPEC, PARTS)
    m.capsule("neck", "neck", segments=12)
    for i in range(MANE_N):
        m.cone(f"mane{i}", "mane", segments=6)
    m.capsule("mane_base", "mane", segments=8)
    for i in range(STRIPE_N):
        m.capsule(f"stripe{i}", "stripe", segments=6)
    m.ellipsoid("muzzle", "muzzle", radii=(0.030, 0.034, 0.028), segments=12, rings=8)
    for k in ("l", "r"):
        m.cone(f"rim_{k}", "rim", segments=6)
    return m


HEAD_GROUP = ["head", "snout", "nose", "eye_l", "eye_r", "ear_l", "ear_r"]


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
    # Facing north a raised head climbs straight off the top of the canvas (QUADRUPED_RULES): there it grazes lower
    shift = Vector((-0.070, 0, -0.100)) if _facing(m) == "N" else Vector((0, 0, 0))
    for n in HEAD_GROUP:
        m.objects[n].location = m.objects[n].location + shift
    chest, hip, head = p["chest"], p["hip"], p["head"] + shift
    hr = SPEC["head_r"]
    # a short thick neck from the withers to the back of the skull
    withers = chest + Vector((-0.020, 0, 0.080))
    poll = head + Vector((-0.036, 0, 0.026))
    m.put_segment("neck", chest + Vector((0.030, 0, 0.010)), head + Vector((-0.020, 0, -0.010)), 0.068, 0.058)
    # the upright brush mane: short stiff tufts standing straight up off the crest, a little taller mid-neck, the
    # tips uneven so the top edge reads as bristle
    m.put_segment("mane_base", withers + Vector((0.000, 0, 0.010)), poll + Vector((0.000, 0, 0.022)), 0.022, 0.016)
    sway = 0.004 * math.sin(p["a"] * 2) if p["walking"] else 0.0
    for i in range(MANE_N):
        u = i / (MANE_N - 1)
        base = withers.lerp(poll, u) + Vector((0, 0, 0.018 + 0.006 * math.sin(u * math.pi)))
        h = 0.036 + 0.016 * math.sin(u * math.pi) + 0.008 * ((i * 7) % 3 - 1)
        up = Vector((-0.45 + sway * 10, 0, 1.0)).normalized()          # straight up off the crest, a little back
        m.put_segment(f"mane{i}", base, base + up * h, 0.020, 0.012)
    # the dorsal stripe: from the withers along the back to the root of the tail
    back = [withers + Vector((-0.020, 0, 0.002)), chest.lerp(hip, 0.5) + Vector((0, 0, SPEC["chest_r"][2] * 0.86)),
            hip + Vector((-0.010, 0, SPEC["hip_r"][2] * 0.98)), hip + Vector((-0.085, 0, 0.060))]
    for i in range(STRIPE_N):
        m.put_segment(f"stripe{i}", back[i], back[i + 1], 0.013, 0.007)
    # the pale mealy muzzle over the snout
    m.objects["muzzle"].location = m.objects["nose"].location + Vector((-0.024, 0, -0.004))
    # dark ear rims
    for sign, k in ((1, "l"), (-1, "r")):
        e = m.objects[f"ear_{k}"].location
        m.put_segment(f"rim_{k}", e + Vector((0, 0, 0.010)), e + Vector((-0.004, sign * 0.004, 0.034)), 0.010, 0.006)
    _ = hr


def assign_depth_parts(m, depth_of):
    Q.assign_depth_parts(m, depth_of)
