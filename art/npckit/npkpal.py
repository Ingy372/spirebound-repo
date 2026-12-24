"""PL5 NPC kit: colours (pure Python, no Blender). Rough-sketch stage only; nothing here is approved.

A colour is a (dark, light, mid) anchor triple, turned into an 8-tone ramp by art/pipeline/outfit_palette.ramp.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "art" / "pipeline"))
from outfit_palette import SKIN, base, ramp  # noqa: E402

C = {
    # cloth
    "linen": ((120, 110, 92), (250, 246, 232), (214, 204, 182)),
    "oat": ((90, 74, 46), (236, 216, 170), (176, 152, 104)),
    "mustard": ((70, 50, 10), (236, 200, 96), (176, 136, 40)),
    "rust": ((60, 20, 10), (226, 120, 76), (150, 58, 30)),
    "wine": ((40, 8, 18), (200, 80, 96), (120, 30, 48)),
    "red": ((60, 8, 10), (236, 96, 76), (170, 30, 30)),
    "teal": ((8, 40, 44), (110, 200, 196), (36, 116, 118)),
    "ink": ((10, 14, 40), (110, 140, 210), (40, 60, 130)),
    "slate": ((24, 30, 40), (150, 166, 186), (74, 86, 104)),
    # Hesta's apron (round 13): a lighter tan leather, still mid-tone, so it stands apart from her dark trousers
    "tan_leather": ((96, 62, 34), (214, 162, 104), (160, 110, 64)),
    # the Unrelieved Watchman (AI2i2): a ghost's cold, pale tones, and his faded tabard
    "ghost": ((44, 58, 78), (222, 236, 244), (138, 160, 182)),
    "ghost_dim": ((30, 38, 54), (170, 188, 206), (92, 108, 130)),
    "ghost_wine": ((44, 30, 46), (196, 168, 188), (112, 84, 108)),
    "ghost_green": ((26, 54, 48), (206, 242, 224), (114, 166, 148)),
    "ghost_green_dim": ((18, 38, 36), (150, 194, 178), (70, 112, 100)),
    "grey": ((40, 40, 44), (200, 200, 204), (112, 112, 118)),
    "moss": ((18, 40, 16), (150, 196, 96), (66, 112, 44)),
    "olive": ((34, 36, 12), (176, 180, 100), (96, 100, 44)),
    "plum": ((30, 10, 34), (176, 110, 190), (90, 44, 106)),
    "sky": ((20, 50, 90), (176, 216, 250), (80, 136, 200)),
    "brown": ((36, 22, 12), (176, 130, 86), (100, 66, 38)),
    "cocoa": ((24, 14, 8), (130, 96, 70), (66, 44, 28)),
    "charcoal": ((14, 14, 18), (110, 110, 120), (46, 46, 54)),
    "cream": ((150, 140, 118), (255, 254, 246), (236, 230, 212)),
    # leather, wood, metal
    "leather": ((36, 20, 12), (170, 116, 70), (100, 62, 36)),
    "dark_leather": ((18, 10, 6), (120, 82, 50), (56, 36, 20)),
    "wood": ((40, 22, 10), (200, 150, 96), (124, 82, 44)),
    "pale_wood": ((80, 56, 30), (240, 214, 160), (176, 136, 84)),
    "steel": ((24, 28, 42), (210, 218, 232), (100, 110, 134)),
    "iron": ((16, 15, 22), (158, 164, 182), (64, 66, 82)),
    "brass": ((90, 56, 10), (255, 230, 140), (200, 150, 40)),
    "gold": ((120, 76, 10), (255, 236, 150), (226, 170, 40)),
    "paper": ((140, 126, 96), (255, 250, 230), (226, 214, 180)),
    "feather": ((150, 140, 120), (252, 250, 240), (220, 212, 196)),
    "fire": ((230, 110, 20), (255, 250, 200), (255, 196, 70)),
    "sack": ((70, 56, 32), (220, 196, 140), (150, 124, 80)),
    "bone": ((110, 96, 70), (250, 244, 220), (214, 202, 170)),
    "bronze": ((60, 30, 8), (250, 196, 110), (176, 110, 40)),
    "black_plate": ((8, 8, 14), (120, 116, 140), (36, 34, 48)),
    "ox_red": ((44, 8, 6), (200, 80, 60), (122, 26, 18)),
    "violet": ((30, 10, 50), (190, 140, 240), (90, 50, 140)),
    "forest": ((10, 30, 16), (120, 170, 110), (40, 84, 46)),
    # hair
    "h_black": ((10, 8, 8), (90, 76, 72), (34, 28, 28)),
    "h_brown": ((36, 20, 12), (176, 118, 72), (96, 60, 32)),
    "h_chestnut": ((50, 20, 10), (210, 130, 80), (130, 64, 34)),
    "h_red": ((60, 16, 6), (240, 130, 60), (170, 60, 20)),
    "h_blond": ((90, 60, 24), (236, 204, 130), (170, 130, 64)),
    "h_grey": ((60, 60, 64), (176, 176, 180), (116, 116, 120)),       # salt and pepper (O16), never steel-light
    "h_white": ((90, 88, 90), (200, 198, 196), (150, 148, 148)),
}
TAN_SKIN = ((70, 34, 20), (240, 180, 130), (170, 100, 60))
DEEP_SKIN = ((40, 20, 12), (190, 130, 90), (110, 66, 40))


def palette(colours: dict) -> dict:
    """colours: {part: colour name}. Base parts: hair torso arms legs boots cuff belt buckle (+ skin: tan/deep)."""
    g = lambda k, d: C[colours.get(k, d)]
    skin = {"tan": ramp(*TAN_SKIN), "deep": ramp(*DEEP_SKIN)}.get(colours.get("skin"))
    pal = base(hair=g("hair", "h_brown"), arms=g("arms", colours.get("torso", "linen")), legs=g("legs", "brown"),
               boots=g("boots", "dark_leather"), torso=g("torso", "linen"), cuff=g("cuff", "leather"),
               belt=g("belt", "leather"), buckle=g("buckle", "brass"), skin=skin)
    for part, name in colours.items():
        if part in ("hair", "torso", "arms", "legs", "boots", "cuff", "belt", "buckle", "skin"):
            continue
        if name == "glow":
            pal[part] = [[255, 236, 150]] * 8
        elif name == "glow_violet":
            pal[part] = [list(c) for c in ramp((90, 30, 160), (250, 210, 255), (190, 110, 250))]
        elif name == "glow_spark":
            pal[part] = [list(c) for c in ramp((90, 140, 255), (255, 255, 255), (190, 220, 255))]
        else:
            pal[part] = ramp(*C[name])
    hair = ramp(*g("hair", "h_brown"))
    pal.setdefault("beard", hair)
    return pal
