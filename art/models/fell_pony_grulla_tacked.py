"""Fell Pony, grulla coat, TACKED: the mount as a player rides it (a herder's deep green blanket with a cream border, a
dark leather girth and a rope halter; the lead, 2026-12-08). The untacked fell_pony_grulla is the wild herd animal.
Body, walk and markings: art/models/fell_pony.py."""
from __future__ import annotations

import fell_pony as _base

_base.TACK = True                      # build() and pose() read the base module's TACK
from fell_pony import *  # noqa: F401,F403,E402
from fell_pony import build, pose, assign_depth_parts  # noqa: F401,E402

NAME = "fell_pony_grulla_tacked"
PALETTE = "fell_pony_grulla"
# literal values: check_creature.py reads these lines without importing the model
SIGNATURE = ["mane", "stripe"]
CHECK = {"eye": 1, "size": (0.75, 1.15)}
HEAD_PARTS = ["head", "snout", "nose", "muzzle", "eye", "ear"]
LEG_PARTS = ["leg_near", "leg_far", "paw_near", "paw_far", "sock_near", "sock_far", "sock_mid"]
