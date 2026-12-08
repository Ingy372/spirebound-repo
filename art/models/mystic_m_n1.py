"""Men's Mystic addon 1, redesigned (DRAFT, not approved): the mystic_n1 stole on the mystic_m figure.

The same parts and colours as art/models/mystic_n1.py; only the figure under it changes (rules A1-A9).
"""
from __future__ import annotations

import mystic_m as G
import mystic_n1 as A

A.V = G                       # the addon now dresses this figure
from mystic_n1 import *  # noqa: E402,F401,F403

NAME = "mystic_m_n1"
BASE = "mystic_m"
PALETTE = G.PALETTE                     # the same colours as the figure under it, or the overlay repaints the hair
# literal values: check_creature.py reads these lines without importing the model
SIGNATURE = ["stole", "gilt"]              # the addon itself must show
HEAD_PARTS = ["skin", "hair", "strand", "eye", "brow", "nose"]
LEG_PARTS = ["boot_a", "boot_b", "sole"]
CHECK = {"size": (0.85, 1.75), "head": 0.06, "legs_side": 0.0, "legs_updown": 0.0, "eye": 1}
