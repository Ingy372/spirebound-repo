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

_base.SPEC.update(
    head_r=(0.108, 0.078, 0.094), snout_r=(0.074, 0.066),          # a bigger head and face
    leg_r=0.044, paw_r=(0.040, 0.034, 0.022),                       # sturdy legs and big hooves
    tail_len=0.300, tail_r=(0.050, 0.064), tail_raise=0.24,         # a full tail to the ground
)
_base.PIXEL_RULES["texture"] = {}                                   # no grain in the light: the hand draws the hair

from fell_pony import *  # noqa: F401,F403,E402
from fell_pony import build, pose, assign_depth_parts  # noqa: F401,E402

NAME = "fell_pony_cam"
PALETTE = "fell_pony"
# literal values: check_creature.py reads these lines without importing the model
SIGNATURE = ["mane", "stripe"]
CHECK = {"eye": 1, "size": (0.75, 1.15)}
HEAD_PARTS = ["head", "snout", "nose", "muzzle", "eye", "ear"]
LEG_PARTS = ["leg_near", "leg_far", "paw_near", "paw_far", "sock_near", "sock_far", "sock_mid"]
