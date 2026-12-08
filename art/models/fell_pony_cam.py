"""Fell Pony camera underlay for the drawn parts (art/puppets/fell_pony_cam/draw.py): the round 6 model
(art/models/fell_pony.py) in Tibia's camera, with fuller shapes where the drawn finish needs them, rendered only for its
part-ID footprints and its light. Never shipped.

The lead, 2026-12-08: "the model gives the camera, the hand gives the finish". Round 6's footprints were right in
camera but weak in shape (a small head, a stub of a tail, thin legs: Jay found the legs, tail and face "weak"), and its
light carried the coat's grain. Here: a bigger head and face, sturdier legs and hooves, a full tail to the ground, no
grain in the light.
"""
from __future__ import annotations

import fell_pony as _base

# Round 2 of the underlay (the lead: pose it until its silhouette lies over Horse 435's): the forehand stands tall,
# neck arched up and forward with the head high and the nose tucked; a deep chest; a high round croup; a full tail
# to the hocks; longer legs; the near foreleg lifted; about a fifth taller overall.
_base.SPEC.update(
    head=(0.300, 0.548), head_r=(0.108, 0.078, 0.094),             # high, over the chest
    snout_tip=(0.402, 0.452), snout_r=(0.074, 0.066),              # the nose tucked down
    chest=(0.092, 0.290), chest_r=(0.116, 0.096, 0.122),           # a deep chest, a heavy forehand
    hip=(-0.104, 0.278), hip_r=(0.110, 0.096, 0.104),              # a high, round croup
    front_x=0.148, leg_top_z=0.214, upper=0.120, lower=0.112,                     # longer legs
    leg_r=0.044, paw_r=(0.040, 0.034, 0.022),                       # sturdy legs and big hooves
    tail_len=0.330, tail_r=(0.052, 0.066), tail_raise=0.14, tail_curl=0.05,   # a full tail hanging to the hocks
)
_base.PIXEL_RULES["texture"] = {}                                   # no grain in the light: the hand draws the hair

from fell_pony import *  # noqa: F401,F403,E402
from fell_pony import build, assign_depth_parts  # noqa: F401,E402
import quadruped as Q  # noqa: E402
from mathutils import Vector  # noqa: E402

SIZE = 2.42                                                         # about a fifth taller: Horse 435 is 51x49


FORE_NEAR_X, FORE_FAR_X, FORE_FAR_Y = 0.075, -0.040, -0.055


def pose(m, t):
    _base.pose(m, t)
    if t is not None:
        return
    # standing: the near foreleg planted a step forward of the far one (the lead, 2026-12-08: lifted, it crossed the
    # far foreleg into one dark knot under the chest; planted, the two forelegs are two legs with background between).
    # In this camera +y (the far side) climbs the screen steeply, so the far fore's foot is set in under the body to
    # land a little above and behind the near one, as Horse 435's far feet do.
    s = _base.SPEC
    chest = m.objects["chest"].location
    for leg, sign, fx, fy in (("fl", -1, FORE_NEAR_X, s["front_feet_y"]), ("fr", 1, FORE_FAR_X, FORE_FAR_Y)):
        top = Vector((s["front_x"] + (chest.x - s["chest"][0]), sign * s["front_y"],
                      s["leg_top_z"] + (chest.z - s["chest"][1])))
        foot = Vector((s["front_x"] + fx, sign * fy, s["paw_r"][2]))
        Q._leg(m, s, leg, top, foot, True)
    # the far hind stands a step forward of the near one, so both hind legs show
    hip = m.objects["hip"].location
    top = Vector((s["hind_x"] + (hip.x - s["hip"][0]), -s["hind_y"], s["leg_top_z"] + (hip.z - s["hip"][1])))
    foot = Vector((s["hind_x"] + 0.050, -s["hind_feet_y"], s["paw_r"][2]))
    Q._leg(m, s, "hl", top, foot, False)

NAME = "fell_pony_cam"
PALETTE = "fell_pony"
# literal values: check_creature.py reads these lines without importing the model
SIGNATURE = ["mane", "stripe"]
CHECK = {"eye": 1, "size": (0.75, 1.15)}
HEAD_PARTS = ["head", "snout", "nose", "muzzle", "eye", "ear"]
LEG_PARTS = ["leg_near", "leg_far", "paw_near", "paw_far", "sock_near", "sock_far", "sock_mid"]
