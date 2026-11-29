"""Hearth (the first custom house set, art/HOUSE_SET.md): every estate and the manor.

  Silhouette: a fieldstone fireplace two tiles wide and about a tile and a half tall: a broad stone chimney breast,
              a dark wooden mantel shelf across it, a deep black firebox with a fire of three tongues and two logs.
  Colours:    warm grey fieldstones in two tones, dark oak mantel; ONE bright accent, the fire and its glow.
  Details:    stones of different sizes (separate parts, ITEM_RULES I9), a candle and a little clay pot on the mantel,
              an orange glow on the hearthstone in front. The fire moves: 4 frames (HOUSE_SET H5).
Look-alike: Tibia's fireplaces and ovens are brick boxes; ours is rough fieldstone with a wooden mantel and a living fire.
"""
from __future__ import annotations

import math

from item_kit import *  # noqa: F401,F403
from item_kit import STANDING, BANDS, lathe, place

NAME = "item_house_hearth"
PALETTE = NAME
globals().update(STANDING)
WALK_FRAMES = 4                # 4 frames of fire (frame 0 = the still picture)
SIZE = 1.0
PARTS = ["none", "stone", "stone2", "mantel", "firebox", "log", "fire", "core", "glow", "candle", "flame", "pot"]
PIXEL_RULES = {
    "weight": {"fire": 3.0, "core": 3.5, "flame": 3.0, "candle": 2.0, "pot": 2.0, "log": 2.0},
    "thin": {"flame": 2, "candle": 2},
    "soft": [["fire", "core"], ["stone", "stone2"]],
    "no_outline": ["glow", "core"],
    "selout": ["stone", "stone2", "mantel"],
    "texture": {"stone": [0.25, 0.10], "stone2": [0.25, 0.10], "mantel": [0.10, 0.10]},
    "bands": BANDS,
}
W, D, H = 1.60, 0.24, 1.55      # width (x), depth (y), height (z), in tiles
FB_W, FB_H = 0.86, 0.66          # the firebox opening
STONES = [(-0.62, 0.12, 0.34, 0.24), (-0.60, 0.40, 0.30, 0.24), (-0.62, 0.68, 0.32, 0.22),
          (0.62, 0.12, 0.34, 0.24), (0.60, 0.42, 0.32, 0.24), (0.62, 0.68, 0.30, 0.22),
          (-0.40, 1.00, 0.36, 0.20), (0.00, 0.98, 0.34, 0.22), (0.40, 1.00, 0.34, 0.20),
          (-0.20, 1.22, 0.36, 0.20), (0.20, 1.24, 0.34, 0.22), (0.00, 1.44, 0.40, 0.16), (-0.52, 1.30, 0.22, 0.18)]


def build(model_cls, facing):
    m = model_cls(facing, PARTS)
    m.box("back", "stone2", size=(W, D, H))
    for i, _s in enumerate(STONES):
        m.box(f"st{i}", "stone" if i % 3 else "stone2", size=(1, 1, 1))
    m.box("firebox", "firebox", size=(FB_W, D * 0.6, FB_H))
    m.box("mantel", "mantel", size=(W + 0.12, D + 0.30, 0.07))
    for i in range(2):
        m.capsule(f"log{i}", "log", segments=10)
    for i in range(3):
        m.cone(f"fire{i}", "fire", segments=10)
    m.cone("core", "core", segments=10)
    m.ellipsoid("glow", "glow", radii=(1, 1, 1), segments=16, rings=6)
    lathe(m, "candle", "candle", [(0, 0), (0.035, 0), (0.035, 0.16), (0, 0.16)], segments=12)
    m.cone("flame", "flame", segments=8)
    lathe(m, "pot", "pot", [(0, 0), (0.06, 0), (0.08, 0.05), (0.07, 0.10), (0.05, 0.12), (0, 0.12)], segments=14)
    return m


def pose(m, t):
    o = m.objects
    f = 0.0 if t is None else t                # 0 .. 0.75: the fire's phase
    place(o["back"], (0, 0, H / 2))
    for i, (x, z, w, h) in enumerate(STONES):
        place(o[f"st{i}"], (x, -D / 2 - 0.01, z), scale=(w, 0.06, h))
    place(o["firebox"], (0, -D / 2 - 0.012, FB_H / 2 + 0.02), scale=(FB_W, 0.02, FB_H))
    place(o["mantel"], (0, -0.12, FB_H + 0.10))
    place(o["log0"], (-0.32, -0.20, 0.06), (0, 90, 8), scale=(0.06, 0.05, 0.64))
    place(o["log1"], (-0.30, -0.24, 0.12), (0, 90, -10), scale=(0.055, 0.05, 0.60))
    for i, (x, h, w) in enumerate(((-0.20, 0.42, 0.13), (0.02, 0.56, 0.17), (0.22, 0.38, 0.12))):
        sway = 0.04 * math.sin(2 * math.pi * (f + i * 0.33))
        grow = 1.0 + 0.18 * math.sin(2 * math.pi * (f * 2 + i * 0.5))
        place(o[f"fire{i}"], (x + sway, -0.19, 0.10), (sway * 60, 0, 0), scale=(w, w * 0.8, h * grow))
    place(o["core"], (0.0, -0.21, 0.09), scale=(0.22, 0.08, 0.28 * (1.0 + 0.15 * math.sin(2 * math.pi * f))))
    place(o["glow"], (0, -D / 2 - 0.10, 0.0), scale=(0.46, 0.10, 0.010))
    place(o["candle"], (-0.55, -0.20, FB_H + 0.14))
    place(o["flame"], (-0.55, -0.20, FB_H + 0.30), scale=(0.03, 0.03, 0.07 * (1.0 + 0.2 * math.sin(2 * math.pi * f * 3))))
    place(o["pot"], (0.52, -0.20, FB_H + 0.14))
