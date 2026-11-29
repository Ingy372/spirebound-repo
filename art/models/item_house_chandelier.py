"""Ring chandelier (the first custom house set, art/HOUSE_SET.md): town and grand estates, the manor.

  Silhouette: a wrought-iron ring hanging on three chains that rise out of the top of the picture, eight lit candles
              round the ring, a gold boss under its middle. It hangs above the floor: the sprite floats in the upper
              half of its canvas, its tile is the floor spot under it.
  Colours:    black iron and dark chains; ONE bright accent, the candle flames (and the small gold boss).
  Details:    the ring's band, a candle cup under each candle, the chains meeting at a hook above.
Look-alike: Tibia's candelabra stand on the floor; ours hangs from the ceiling.
"""
from __future__ import annotations

import math

from item_kit import *  # noqa: F401,F403
from item_kit import STANDING, BANDS, lathe, place, torus

NAME = "item_house_chandelier"
PALETTE = NAME
globals().update(STANDING)
WALK_FRAMES = 4                # the flames flicker
SIZE = 1.25                   # refined 2026-11-28: the first one read as a hanging hoop; the lit candles lead now
PARTS = ["none", "iron", "chain", "boss", "candle", "flame", "halo"]
PIXEL_RULES = {
    "weight": {"flame": 4.0, "halo": 2.5, "candle": 2.5, "boss": 2.5, "chain": 1.5},
    "thin": {"flame": 2, "chain": 2, "candle": 2},
    "no_outline": ["flame", "halo"],
    "selout": ["iron"],
    "bands": BANDS,
}
R, Z = 0.36, 0.95              # ring radius and height above the floor (it hangs)


def build(model_cls, facing):
    m = model_cls(facing, PARTS)
    torus(m, "ring", "iron", major=R, minor=0.018, segments=32, rings=8)
    for i in range(3):
        m.capsule(f"chain{i}", "chain", segments=6)
    lathe(m, "boss", "boss", [(0, 0), (0.06, 0.02), (0.05, 0.08), (0, 0.10)], segments=14)
    for i in range(8):
        lathe(m, f"candle{i}", "candle", [(0, 0), (0.042, 0), (0.042, 0.20), (0, 0.20)], segments=10)
        m.cone(f"flame{i}", "flame", segments=8)
        m.ellipsoid(f"halo{i}", "halo", radii=(1, 1, 1), segments=10, rings=6)
    return m


def pose(m, t):
    o = m.objects
    f = 0.0 if t is None else t
    place(o["ring"], (0, 0, Z))
    for i in range(3):
        a = 2 * math.pi * i / 3 + 0.5
        x, y = R * math.cos(a), R * math.sin(a)
        top = (0, 0, Z + 0.75)
        mid = ((x + top[0]) / 2, (y + top[1]) / 2, (Z + top[2]) / 2)
        length = math.dist((x, y, Z), top)
        tilt = math.degrees(math.atan2(math.hypot(x, y), top[2] - Z))
        place(o[f"chain{i}"], (x, y, Z), (0, -tilt, math.degrees(a) + 180), scale=(0.012, 0.012, length))
    place(o["boss"], (0, 0, Z - 0.12))
    for i in range(8):
        a = 2 * math.pi * i / 8
        x, y = R * math.cos(a), R * math.sin(a)
        place(o[f"candle{i}"], (x, y, Z + 0.01))
        flick = 1.0 + 0.25 * math.sin(2 * math.pi * (f * 2 + i * 0.37))
        place(o[f"flame{i}"], (x, y, Z + 0.22), scale=(0.045, 0.045, 0.13 * flick))
        place(o[f"halo{i}"], (x, y, Z + 0.27), scale=(0.07 * flick, 0.07 * flick, 0.07 * flick))
