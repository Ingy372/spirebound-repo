"""Women's Ranger addon 1, redesigned (DRAFT, not approved): the ranger_n1 cloak on the ranger_f figure.

The same parts and colours as art/models/ranger_n1.py; only the figure under it changes (rules A1-A9).
"""
from __future__ import annotations

import ranger_f as G
import ranger_n1 as A

A.V = G                       # the addon now dresses this figure
from ranger_n1 import *  # noqa: E402,F401,F403

NAME = "ranger_f_n1"
BASE = "ranger_f"
PALETTE = G.PALETTE                     # the same colours as the figure under it, or the overlay repaints the hair
# literal values: check_creature.py reads these lines without importing the model
SIGNATURE = ["greatcloak", "gilt"]                # the addon itself must show
HEAD_PARTS = ["skin", "hair", "strand", "eye", "brow", "nose", "hood"]
LEG_PARTS = ["leg_a", "leg_b", "boot_a", "boot_b"]
CHECK = {"size": (0.85, 1.75), "head": 0.06, "legs_side": 0.03, "eye": 1}
