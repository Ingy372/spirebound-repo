"""Men's Arcanist addon 1, redesigned (DRAFT, not approved): the arcanist_n1 mantle on the arcanist_m figure.

The same parts and colours as art/models/arcanist_n1.py; only the figure under it changes (rules A1-A9).
"""
from __future__ import annotations

import arcanist_m as G
import arcanist_n1 as A

A.V = G                       # the addon now dresses this figure
from arcanist_n1 import *  # noqa: E402,F401,F403

NAME = "arcanist_m_n1"
BASE = "arcanist_m"
PALETTE = G.PALETTE                     # the same colours as the figure under it, or the overlay repaints the hair
# literal values: check_creature.py reads these lines without importing the model
SIGNATURE = ["vestment", "gilt"]              # the addon itself must show
HEAD_PARTS = ["skin", "hair", "strand", "eye", "brow", "nose"]
LEG_PARTS = ["boot_a", "boot_b", "sole"]
CHECK = {"size": (0.85, 1.75), "head": 0.06, "legs_side": 0.0, "legs_updown": 0.0, "eye": 1}
