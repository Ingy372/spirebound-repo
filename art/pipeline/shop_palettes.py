"""The Spire Shop outfits' colours (roadmap SH5), read by outfit_palettes.py. Our own colours, chosen by eye."""
from outfit_palette import base, ramp

GOLD = ((120, 76, 10), (255, 236, 150), (226, 170, 40))
BLACK_LEATHER = ((12, 11, 16), (112, 110, 126), (48, 46, 58))
TEAL = ((6, 34, 40), (96, 208, 204), (22, 118, 126))
LINEN = ((122, 110, 96), (255, 252, 240), (228, 218, 196))

SOOT = ((12, 12, 20), (164, 170, 186), (60, 63, 80))
COALS = ((120, 26, 6), (255, 226, 110), (255, 122, 20))
MIDNIGHT = ((10, 12, 52), (120, 146, 236), (44, 58, 150))
SILVER = ((80, 88, 116), (246, 248, 255), (168, 178, 206))
FUR = ((84, 96, 122), (255, 255, 255), (222, 230, 242))
HIDE = ((50, 32, 18), (196, 156, 108), (124, 88, 54))
BONE = ((120, 106, 80), (250, 242, 222), (206, 190, 158))
WHITE = ((110, 124, 156), (255, 255, 255), (230, 238, 250))
COALB = ((6, 6, 10), (90, 92, 110), (28, 28, 38))
TWIG = ((40, 24, 12), (170, 120, 72), (98, 62, 34))

SLATE = ((22, 28, 44), (132, 150, 184), (58, 72, 104))

LIVERY = ((8, 34, 22), (110, 196, 136), (28, 104, 62))

SHOP = {
    "shop_snowman_suit": {
        **base(hair=WHITE, arms=TWIG, legs=COALB, boots=COALB, torso=WHITE, cuff=TWIG, belt=WHITE, buckle=WHITE),
        "snow": ramp(*WHITE), "snowhead": ramp(*WHITE), "coal": ramp(*COALB), "carrot": ramp((140, 50, 4), (255, 190, 80), (246, 126, 20)), "scarf": ramp((100, 8, 20), (255, 120, 110), (220, 30, 48)),
        "tophat": ramp(*COALB), "twig": ramp(*TWIG),
    },
    "shop_gilded_duelist": {
        **base(hair=((96, 72, 36), (250, 236, 184), (196, 164, 96)), arms=TEAL, legs=((8, 26, 32), (70, 150, 150), (20, 78, 86)), boots=BLACK_LEATHER,
               torso=TEAL, cuff=LINEN, belt=BLACK_LEATHER, buckle=GOLD),
        "coat": ramp(*TEAL), "gilt": ramp(*GOLD), "linen": ramp(*LINEN), "ribbon": ramp(*BLACK_LEATHER),
        "blade": ramp((70, 80, 100), (252, 254, 255), (186, 198, 214)),
        "hat": ramp((6, 16, 22), (84, 130, 136), (20, 54, 62)), "plume": ramp((110, 10, 30), (255, 150, 150), (224, 36, 64)), "cape": ramp((60, 6, 20), (214, 70, 90), (136, 20, 42)),
    },
    "shop_doorkeeper": {      # house staff (SH5): deep green livery, brass, cream sash and gloves, a red guest book
        **base(hair=((70, 72, 80), (236, 238, 244), (160, 164, 176)), arms=LIVERY, legs=((10, 22, 16), (84, 130, 100), (26, 62, 42)), boots=BLACK_LEATHER,
               torso=LIVERY, cuff=LINEN, belt=LINEN, buckle=GOLD),
        "coat": ramp(*LIVERY), "gilt": ramp(*GOLD), "linen": ramp(*LINEN), "hat": ramp((6, 26, 16), (96, 160, 116), (20, 76, 46)),
        "wood": ramp(*TWIG), "book": ramp((70, 8, 14), (232, 96, 88), (150, 26, 34)), "flame": [[255, 240, 170]] * 8,
    },
    "shop_ashen_knight": {
        **base(hair=((90, 84, 76), (250, 246, 236), (188, 180, 166)), arms=SOOT, legs=SOOT, boots=((8, 8, 12), (104, 108, 122), (36, 38, 48)),
               torso=SOOT, cuff=SOOT, belt=COALS, buckle=COALS),
        "plate": ramp((20, 21, 32), (196, 202, 216), (84, 88, 108)), "rim": ramp((120, 76, 10), (255, 236, 150), (226, 170, 40)), "coal": ramp(*COALS), "cloak": ramp((40, 8, 6), (200, 70, 40), (110, 26, 16)), "hand": ramp((60, 64, 84), (240, 244, 250), (150, 158, 180)),
        "blade": ramp((30, 32, 44), (206, 212, 226), (104, 108, 126)), "horn": ramp((70, 60, 50), (240, 230, 206), (170, 156, 130)), "helm": ramp((20, 21, 32), (196, 202, 216), (84, 88, 108)),
    },
    "shop_starweaver": {
        **base(hair=((98, 84, 134), (244, 238, 255), (190, 176, 222)), arms=MIDNIGHT, legs=MIDNIGHT, boots=((8, 8, 20), (70, 76, 120)),
               torso=MIDNIGHT, cuff=SILVER, belt=SILVER, buckle=((150, 160, 190), (255, 255, 255))),
        "robe": ramp(*MIDNIGHT), "cloth": ramp((6, 8, 36), (58, 74, 170), (22, 30, 96)), "trim": ramp(*SILVER), "star": [[255, 255, 255]] * 8, "glow": [[188, 208, 255]] * 8, "moon": ramp((190, 170, 90), (255, 255, 236), (255, 240, 170)),
    },
    "shop_frostpelt_hunter": {
        **base(hair=((30, 18, 10), (140, 96, 56), (72, 46, 26)), arms=SLATE, legs=SLATE, boots=((40, 24, 14), (176, 136, 92), (104, 72, 44)),
               torso=SLATE, cuff=FUR, belt=((30, 18, 12), (150, 104, 62)), buckle=BONE),
        "fur": ramp(*FUR), "hide": ramp(*SLATE), "bone": ramp((34, 38, 52), (236, 242, 250), (120, 132, 156)), "wood": ramp((40, 24, 12), (170, 120, 72), (98, 62, 34)),
        "cord": ramp((90, 14, 22), (236, 70, 70), (176, 28, 40)),
        "hoodfur": ramp(*FUR), "snout": ramp((8, 8, 14), (90, 96, 120), (30, 32, 44)), "ice": [[120, 220, 255]] * 8, "mark": ramp((50, 58, 80), (176, 190, 212), (108, 122, 150)),
    },
}
