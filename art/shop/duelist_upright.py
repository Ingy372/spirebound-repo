#!/usr/bin/env python3
"""The Gilded Duelist stood up: ONE east picture for Jay to say yes or no to (the lead, 2026-12-29).

Jay approved the Duelist as she is in art/shop/out/gilded_duelist_noble_2, and that drawing lies on a slant
(uprightcheck: lean -26 degrees). His rule of 2026-12-28: "all of the silly skins are on a 45 slant ... they arent
drawn with their feet to the ground". This is the same Duelist drawn again standing: straight body, both soles flat on
one ground line, facing east. Nothing is turned or copied from the approved picture; every pixel is painted here, in
the approved picture's colours: the teal hat with its gold pin and red plume, the noble face stamped from face.py,
the gold shoulder plate, the dark teal coat with gold hem and trim, the brown baldric, the rapier, the red cape, the
black boots. The approved files are not touched.

  python art/shop/duelist_upright.py   -> art/shop/out/outfit_duelist_upright/
"""
import math

import numpy as np

import outfits4 as O
from outfits4 import F, c, face

TEAL = [(8, 26, 32), (6, 34, 40), (11, 58, 65), (15, 82, 89), (20, 106, 114), (33, 131, 137)]
HAT = [(29, 65, 73), (47, 87, 94), (66, 108, 115), (96, 138, 144)]
GOLD = [(120, 76, 10), (150, 103, 19), (230, 179, 56), (238, 198, 87), (247, 217, 119), (255, 232, 140)]
RED = [(92, 14, 26), (140, 22, 36), (186, 36, 48), (222, 70, 76)]
PLUME = [(143, 17, 40), (175, 25, 49), (208, 32, 59), (228, 52, 76), (237, 85, 101), (246, 117, 125)]
STEEL = [(122, 134, 150), (195, 206, 220), (214, 222, 232), (233, 238, 243)]
BOOT = [(14, 10, 10), (22, 21, 28), (33, 31, 40), (58, 56, 68)]
STRAP = [(84, 44, 34), (122, 110, 96)]
SKIN = [(170, 112, 84), (222, 170, 128), (234, 189, 148), (246, 208, 168)]
HAIR = [(48, 30, 20), (70, 44, 30), (104, 68, 42), (140, 96, 58), (160, 112, 70)]
AT = (33, 20)                                                        # the head's corner: face at x 42 to 46, y 25 to 32


def frame():
    L = F.Layer(64, 64)
    # ---- the cape: red, hanging straight down behind her from the shoulders to the calf
    L.poly([(31.5, 36.5), (37, 35), (38.5, 44), (38, 58), (29, 58.6), (28.6, 48), (29.8, 40)], c(RED[1]))
    L.poly([(34.6, 36), (37, 35), (38.5, 44), (38, 58), (35.4, 58.2), (35.6, 44)], c(RED[2]))                 # the side the light reaches
    L.line([(30.8, 41), (30.2, 58)], c(RED[0]), 1)                                                           # folds
    L.line([(33.4, 39), (33, 58.2)], c(RED[0]), 1)
    L.line([(36.6, 38), (36.8, 57)], c(RED[3]), 1)
    L.line([(29.2, 58.4), (38, 57.8)], c(RED[0]), 1)                                                         # its hem,
    L.line([(35, 58), (38, 57.8)], c(GOLD[2]), 1)                                                            # with the gold corner
    # ---- the legs: dark hose, tall black boots flat on the ground
    L.line([(38, 50), (38.2, 54)], c(TEAL[1]), 4)                                                            # the far leg
    L.poly([(35.8, 53), (40.4, 53), (41, 59.8), (42, 62.4), (35.2, 62.4), (35.6, 59.8)], c(BOOT[1]))         # its boot
    L.line([(36, 53.2), (40.2, 53.2)], c(BOOT[2]), 1)
    L.line([(43, 50), (43.2, 54)], c(TEAL[2]), 5)                                                            # the near leg
    L.poly([(41, 53), (46, 53), (46.6, 59.6), (49.5, 60.4), (50, 62.4), (41, 62.4)], c(BOOT[2]))             # the near boot
    L.line([(41.2, 53.2), (45.8, 53.2)], c(BOOT[3]), 1)                                                      # its turned cuff
    L.line([(44.8, 54.4), (45.4, 60)], c(BOOT[3]), 1)                                                        # light down its front
    L.line([(46.6, 60.6), (49, 61)], c(BOOT[3]), 1)                                                          # and on the toe
    L.line([(41, 62.2), (49.6, 62.2)], c(BOOT[0]), 1)                                                        # the sole
    L.px(42, 58, c(GOLD[2]))                                                                                 # a gold spur buckle
    # ---- the coat: dark teal, flared to the knee, gold along the hem and down the front
    L.poly([(35, 37), (43, 34.5), (50, 38.5), (50.5, 44), (52.5, 51), (45, 52.6), (37, 51.4), (36.5, 44)], c(TEAL[1]))
    L.poly([(42, 35.5), (43, 34.5), (50, 38.5), (50.5, 44), (52.5, 51), (48, 52), (46, 44), (44, 39)], c(TEAL[2]))    # the lit front
    L.poly([(46.6, 39), (49.4, 40), (49.8, 43.4), (47.4, 43.6)], c(TEAL[3]))                                 # light on the breast
    L.line([(49.4, 39.6), (49.8, 43.6)], c(TEAL[4]), 1)
    L.line([(50.2, 46), (51.6, 50)], c(TEAL[4]), 1)                                                          # and down the skirt's front
    L.line([(38.4, 46), (39, 51)], c(TEAL[0]), 1)                                                            # folds in the skirt
    L.line([(42, 46), (42.4, 51.6)], c(TEAL[0]), 1)
    L.line([(48.6, 46.4), (49.6, 51.2)], c(TEAL[3]), 1)
    L.line([(44.4, 38.6), (46.2, 44), (47.4, 51.8)], c(GOLD[1]), 1)                                          # gold trim down the coat's opening
    L.line([(37, 51), (45, 52.2), (52.5, 50.6)], c(GOLD[2]), 2)                                              # the gold hem
    L.line([(37, 51.6), (45, 52.8), (52.5, 51.2)], c(GOLD[0]), 1)
    L.line([(46, 51.6), (51.6, 50.4)], c(GOLD[4]), 1)
    L.line([(36.6, 44.6), (43.5, 45.8), (50.5, 44.4)], c(GOLD[1]), 2)                                        # the belt
    L.line([(44, 45.2), (50.4, 44)], c(GOLD[3]), 1)
    L.px(46, 45, c(STEEL[2]))                                                                                # its jewelled buckle
    L.px(47, 45, c(TEAL[5]))
    L.line([(39.6, 36.4), (43.4, 35.2)], c(GOLD[3]), 1)                                                      # a gold collar
    L.line([(40, 37), (44.6, 41), (48.6, 44)], c(STRAP[0]), 1)                                               # the baldric across the chest
    L.px(42, 39, c(STRAP[1]))
    L.px(46, 42, c(STRAP[1]))
    # ---- the rapier, full length, held in guard: the point up and forward, clear of her face and inside the square
    L.line([(51.4, 38.4), (60.4, 21.4)], c(STEEL[0]), 2)
    L.line([(51.4, 38), (60.2, 21)], c(STEEL[3]), 1)
    L.px(60, 20, c(STEEL[3]))                                                                                # the point
    L.line([(48.4, 36.6), (53.6, 39.6)], c(GOLD[2]), 2)                                                      # the cross guard
    L.line([(48.6, 36.2), (53.4, 39)], c(GOLD[5]), 1)
    L.poly([(49.8, 38.6), (52.2, 39.8), (51.2, 42.4), (48.8, 41.4)], c(GOLD[3]))                             # the cup over the hand
    L.line([(49.2, 41.6), (51, 42.4)], c(GOLD[0]), 1)
    L.px(47, 43, c(GOLD[4]))                                                                                 # the pommel
    # ---- the near arm: down from the shoulder, forward to the hand on the hilt
    L.line([(38.4, 38.6), (41.4, 43.4), (48, 40.8)], c(TEAL[0]), 5)
    L.line([(38.4, 38.2), (41.4, 42.8), (47.6, 40.4)], c(TEAL[3]), 3)
    L.line([(39, 38), (41.6, 42)], c(TEAL[5]), 1)
    L.line([(42.4, 41.6), (46, 40)], c(TEAL[4]), 1)                                                          # light along the forearm
    L.line([(46.6, 39), (46.6, 42.4)], c(GOLD[2]), 2)                                                        # the gold cuff
    L.px(46, 39, c(GOLD[5]))
    L.px(48, 40, c(SKIN[2]))                                                                                 # the hand
    L.px(49, 40, c(SKIN[3]))
    L.px(48, 41, c(SKIN[1]))
    L.px(49, 41, c(SKIN[2]))
    # ---- the gold shoulder plate
    for y in range(34, 42):
        for x in range(32, 43):
            d = ((x - 37.2) / 4.2) ** 2 + ((y - 37.6) / 3.2) ** 2
            if d <= 1:
                t = (x - 37.2) * -0.5 + (y - 37.6) * 0.9
                L.px(x, y, c(GOLD[5] if t < -2.2 else GOLD[4] if t < -0.8 else GOLD[2] if t < 1.4 else GOLD[0]))
    a = L.a
    # ---- the noble head, then the hat on her hair (never over the face, which begins at row 25)
    O.head(a, "noble", AT, SKIN, HAIR)
    H = F.Layer(64, 64)
    H.poly([(29.6, 23.6), (30.4, 19.4), (34.6, 16.8), (40.4, 17.6), (43.4, 21), (44.4, 23.6)], c(HAT[1]))     # the crown
    H.poly([(29.6, 23.6), (30.4, 19.4), (33, 17.8), (32.6, 23.6)], c(HAT[0]))                                # its back, in shade
    H.poly([(36, 17.4), (40.4, 17.6), (43.4, 21), (41, 21), (38.4, 18.8)], c(HAT[2]))                        # light on its front
    H.line([(38.6, 18.2), (40.6, 18.6)], c(HAT[3]), 1)
    H.line([(30, 22.4), (44, 22.4)], c(GOLD[1]), 1)                                                          # the gold band
    H.line([(37, 22.4), (43.6, 22.4)], c(GOLD[3]), 1)
    H.line([(27.4, 24), (47, 23.6)], c(HAT[0]), 2)                                                           # the brim, out past her brow
    H.line([(36, 23.4), (47, 23.2)], c(HAT[2]), 1)
    for dx, dy, g in ((0, 0, 4), (1, 0, 5), (0, 1, 2), (1, 1, 3)):                                           # the gold pin that holds the plume
        H.px(33 + dx, 20 + dy, c(GOLD[g]))
    H.a = np.roll(H.a, 5, 1)                                         # hat and plume ride on the head, five columns east of where they were drawn
    a = F.over(a, H.a)
    # ---- the plume (the lead, 2026-12-29: "the long clean sweep he approved, one smooth feather curving back and down
    # behind the hat, wide in the middle with a soft tip, light on top and dark below. No ragged tufts"). One feather:
    # a smooth curve from the pin, up a little, then back and down behind her head; a solid vane, widest in the
    # middle, light above the quill and dark below it, ending in a soft point.
    P = F.Layer(64, 64)
    pts = [(33.5, 20.5), (32, 16.6), (28.4, 14.2), (23.6, 14.4), (19.6, 17.4), (17.2, 22), (16.4, 27.4)]
    for _ in range(4):                                               # corners cut four times: a smooth curve
        q = [pts[0]]
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            q += [(x0 * 0.75 + x1 * 0.25, y0 * 0.75 + y1 * 0.25), (x0 * 0.25 + x1 * 0.75, y0 * 0.25 + y1 * 0.75)]
        pts = q + [pts[-1]]
    m = len(pts) - 1
    for i in range(1, m):
        t = i / m
        (x0, y0), (x1, y1) = pts[i - 1], pts[i + 1]
        ln = max(1e-6, math.hypot(x1 - x0, y1 - y0))
        nx, ny = (y1 - y0) / ln, -(x1 - x0) / ln                     # toward the feather's under side
        wide = 3.7 * math.sin(math.pi * min(1.0, 0.04 + t * 0.96)) ** 0.6 * (1.0 if t < 0.8 else 0.55 + 0.45 * (1 - t) / 0.2)
        d = -wide
        while d <= wide:
            col = PLUME[3] if abs(d) < 0.5 else (PLUME[5] if d < -wide * 0.62 else PLUME[4]) if d < 0 else (PLUME[1] if d > wide * 0.62 else PLUME[2])
            P.px(int(round(pts[i][0] + nx * d)), int(round(pts[i][1] + ny * d)), c(col))
            d += 0.4
    pl = np.roll(P.a, 5, 1)
    pl[a[..., 3] > 0] = 0                                            # the plume passes behind her hat, head and shoulder
    a = F.over(a, pl)
    return O.outline(a)


if __name__ == "__main__":
    a = frame()
    print(O.write("duelist_upright", "The Gilded Duelist, standing", [a], 130, "noble", AT, O.bare_north("noble", AT, SKIN, HAIR)))
