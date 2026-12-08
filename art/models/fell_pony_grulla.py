"""Fell Pony, the grulla coat (one of the three herds' coats; the body, walk and markings are art/models/fell_pony.py's).
Colours: art/pipeline/boss_palettes.py MOUNTS["fell_pony_grulla"]."""
from __future__ import annotations

from fell_pony import *  # noqa: F401,F403
from fell_pony import build, pose, assign_depth_parts  # noqa: F401

NAME = "fell_pony_grulla"
PALETTE = "fell_pony_grulla"
# literal values: check_creature.py reads these lines without importing the model
SIGNATURE = ["mane", "stripe"]
CHECK = {"eye": 1, "size": (0.75, 1.15)}
HEAD_PARTS = ["head", "snout", "nose", "muzzle", "eye", "ear"]
LEG_PARTS = ["leg_near", "leg_far", "paw_near", "paw_far", "sock_near", "sock_far", "sock_mid"]   # the stockings are legs too
