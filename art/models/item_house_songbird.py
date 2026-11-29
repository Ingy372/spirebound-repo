"""Songbird stand (the first custom house set, art/HOUSE_SET.md): the grand estate and the manor.

  Silhouette: a thin brass perch on three splayed legs, a cross-bar at the top with a tiny water dish hung from it,
              and a round little songbird sitting out on the bar (no cage). The bird hops and turns: 4 frames.
  Colours:    warm brass; ONE bright accent, the bird: yellow body, teal wings, an orange beak.
  Details:    the tripod feet, a ring at the top of the pole, the dish's blue water, the bird's eye and tail.
Look-alike: Tibia's birdcage is a closed cage; ours is an open perch with the bird out on it.
"""
from __future__ import annotations

import math

from item_kit import *  # noqa: F401,F403
from item_kit import STANDING, BANDS, lathe, place, torus

NAME = "item_house_songbird"
PALETTE = NAME
globals().update(STANDING)
WALK_FRAMES = 4
SIZE = 1.5
PARTS = ["none", "brass", "dish", "bird", "wing", "beak", "eye"]
PIXEL_RULES = {
    "weight": {"bird": 3.0, "wing": 3.0, "beak": 3.0, "eye": 6.0, "dish": 2.0},
    "thin": {"beak": 2, "eye": 1},
    "soft": [["bird", "wing"]],
    "selout": ["bird"],
    "bands": BANDS,
}
POLE = 0.95


def build(model_cls, facing):
    m = model_cls(facing, PARTS)
    m.capsule("pole", "brass", segments=8)
    for i in range(3):
        m.capsule(f"leg{i}", "brass", segments=6)
    m.capsule("bar", "brass", segments=8)
    torus(m, "ring", "brass", major=0.04, minor=0.012, segments=14, rings=6)
    lathe(m, "dish", "dish", [(0, 0), (0.05, 0), (0.07, 0.03), (0, 0.03)], segments=14)
    m.ellipsoid("body", "bird", radii=(1, 1, 1), segments=14, rings=10)
    m.ellipsoid("head", "bird", radii=(1, 1, 1), segments=12, rings=8)
    for side in ("l", "r"):
        m.ellipsoid(f"wing_{side}", "wing", radii=(1, 1, 1), segments=10, rings=8)
    m.cone("tail", "wing", segments=8)
    m.cone("beak", "beak", segments=8)
    m.ellipsoid("eye", "eye", radii=(1, 1, 1), segments=8, rings=6)
    return m


def pose(m, t):
    o = m.objects
    f = 0.0 if t is None else t
    place(o["pole"], (0, 0, 0.05), scale=(0.018, 0.018, POLE))
    for i in range(3):
        a = 2 * math.pi * i / 3 + 0.3
        place(o[f"leg{i}"], (0, 0, 0.18), (0, 140, math.degrees(a)), scale=(0.014, 0.014, 0.22))
    place(o["bar"], (-0.20, 0, POLE), (0, 90, 0), scale=(0.016, 0.016, 0.40))
    place(o["ring"], (0, 0, POLE + 0.04), (90, 0, 0))
    place(o["dish"], (-0.17, 0, POLE - 0.12))
    hop = 0.05 * max(0.0, math.sin(2 * math.pi * f))          # a little hop, and a turn of the head
    turn = 25 * math.sin(2 * math.pi * f)
    bx, bz = 0.10, POLE + 0.07 + hop
    place(o["body"], (bx, 0, bz), scale=(0.119, 0.102, 0.102))
    place(o["head"], (bx + 0.10, -0.02, bz + 0.10), (0, 0, turn), scale=(0.076, 0.076, 0.076))
    place(o["wing_l"], (bx - 0.02, 0.07, bz + 0.02), (10, 0, 0), scale=(0.093, 0.034, 0.068))
    place(o["wing_r"], (bx - 0.02, -0.075, bz + 0.02), (-10, 0, 0), scale=(0.093, 0.034, 0.068))
    place(o["tail"], (bx - 0.10, 0, bz + 0.02), (0, -100, 0), scale=(0.043, 0.034, 0.119))
    place(o["beak"], (bx + 0.17, -0.02, bz + 0.095), (0, 90, turn), scale=(0.024, 0.024, 0.051))
    place(o["eye"], (bx + 0.13, -0.065, bz + 0.12), scale=(0.017, 0.017, 0.017))
