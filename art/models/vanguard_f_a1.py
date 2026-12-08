"""Women's Vanguard addon 1: the vanguard_a1 cape on the vanguard_f figure.

The same parts and colours as art/models/vanguard_a1.py; only the figure under it changes (rules A1-A9).
"""
from __future__ import annotations

import vanguard_f as G
import vanguard_a1 as A

A.V = G                       # the addon now dresses this figure
from vanguard_a1 import *  # noqa: E402,F401,F403

NAME = "vanguard_f_a1"
BASE = "vanguard_f"
PALETTE = G.PALETTE                     # the same colours as the figure under it, or the overlay repaints the hair
# literal values: check_creature.py reads these lines without importing the model
SIGNATURE = ["mantle", "fur"]                 # the addon itself must show
HEAD_PARTS = ["skin", "hair", "strand", "eye", "brow", "nose"]
LEG_PARTS = ["leg_a", "leg_b", "boot_a", "boot_b", "knee"]
CHECK = {"size": (0.85, 1.75), "head": 0.06, "legs_side": 0.03, "eye": 1}
