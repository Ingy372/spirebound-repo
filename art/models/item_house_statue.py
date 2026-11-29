"""Keeper's statue (the first custom house set, art/HOUSE_SET.md): the grand estate's garden and the manor's forecourt.

  Silhouette: a tall robed figure (about two tiles high) on a square plinth, hood down on the shoulders, holding a
              small tower upright in both hands against the chest. Not a warrior, not a beast, no wings.
  Colours:    pale weathered stone; ONE bright accent, the gilded tower in its hands; a line of moss at the plinth.
  Details:    the robe falls in a wide bell to the plinth with a belt cord, the hood lies in a roll round the neck,
              the head is bowed a little, the plinth has a stepped top.
Look-alike: Tibia's statues are heroes with weapons, monsters or winged angels; ours is a robed keeper with a gold tower.
"""
from __future__ import annotations

from item_kit import *  # noqa: F401,F403
from item_kit import STANDING, BANDS, place, torus

NAME = "item_house_statue"
PALETTE = NAME
globals().update(STANDING)
SIZE = 1.25
PARTS = ["none", "plinth", "moss", "robe", "hood", "skin", "tower"]
PIXEL_RULES = {
    "weight": {"tower": 3.5, "moss": 2.0, "skin": 1.5},
    "thin": {"moss": 2},
    "soft": [["robe", "hood"]],
    "selout": ["robe", "plinth"],
    "texture": {"plinth": [0.20, 0.10], "robe": [0.10, 0.08]},
    "bands": BANDS,
}


def build(model_cls, facing):
    m = model_cls(facing, PARTS)
    m.box("plinth", "plinth", size=(0.62, 0.62, 0.30))
    m.box("step", "plinth", size=(0.52, 0.52, 0.08))
    m.box("moss", "moss", size=(0.64, 0.64, 0.04))
    m.frustum("skirt", "robe", top_ratio=0.45, segments=20)
    m.frustum("chest", "robe", top_ratio=0.80, segments=16)
    torus(m, "cord", "hood", major=0.12, minor=0.018, segments=20, rings=6)
    torus(m, "hood", "hood", major=0.085, minor=0.045, segments=20, rings=8)
    m.ellipsoid("head", "skin", radii=(1, 1, 1), segments=14, rings=10)
    for side in ("l", "r"):
        m.capsule(f"arm_{side}", "robe", segments=10)
        m.ellipsoid(f"hand_{side}", "skin", radii=(1, 1, 1), segments=10, rings=8)
    m.box("tower", "tower", size=(0.07, 0.07, 0.24))
    m.cone("roof", "tower", segments=8)
    m.box("tower_base", "tower", size=(0.10, 0.10, 0.04))
    return m


def pose(m, t):
    o = m.objects
    place(o["plinth"], (0, 0, 0.15))
    place(o["step"], (0, 0, 0.34))
    place(o["moss"], (0, 0, 0.02))
    place(o["skirt"], (0, 0, 0.38), scale=(0.24, 0.20, 0.62))
    place(o["chest"], (0, 0, 0.98), scale=(0.13, 0.11, 0.30))
    place(o["cord"], (0, 0, 0.88), scale=(1.0, 0.9, 1.0))
    place(o["hood"], (0, 0.01, 1.30), scale=(1.4, 1.2, 0.9))
    place(o["head"], (0, -0.02, 1.38), scale=(0.075, 0.075, 0.09))
    place(o["arm_l"], (-0.12, -0.06, 1.18), (60, 0, -30), scale=(0.04, 0.04, 0.20))
    place(o["arm_r"], (0.12, -0.06, 1.18), (60, 0, 30), scale=(0.04, 0.04, 0.20))
    place(o["hand_l"], (-0.05, -0.17, 1.06), scale=(0.035, 0.03, 0.03))
    place(o["hand_r"], (0.05, -0.17, 1.06), scale=(0.035, 0.03, 0.03))
    place(o["tower"], (0, -0.18, 1.12))
    place(o["roof"], (0, -0.18, 1.24), scale=(0.055, 0.055, 0.09))
    place(o["tower_base"], (0, -0.18, 0.99))
