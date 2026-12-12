"""The hand finish of the Fell Pony's south and north views, drawn on each view's own standing frame (draw.build_sn).

FINISH[view] = [(layer, the part group it rides on, {row: (first column, letters)})]; letters from draw_E.PAL, "."
leaves a pixel alone, "_" clears it. TACK[view] = [(group, rows)] with the tack's letters (R cloth, G gold, S strap).
"""
S_FINISH = [
    # the lids and eyes, high on the face; the mealy nose patch and nostrils at the end of the muzzle
    ("head", "head", {30: (32, "eK"), 31: (32, "KW"), 32: (37, "eK"), 33: (37, "WK"),
                      38: (30, "uy"), 39: (29, "yYy"), 40: (29, "YKyK"), 41: (30, "yuy")}),
    ("far_ear", "head", {22: (33, "K"), 23: (32, "KcK"), 24: (32, "KdcK"), 25: (32, "KdcK")}),
    ("near_ear", "head", {23: (41, "K"), 24: (40, "KbK"), 25: (40, "KcbK"), 26: (40, "KdcK")}),
    # the forelock falls between the ears onto the forehead
    ("forelock", "head", {24: (36, "MmM"), 25: (35, "MmgmM"), 26: (35, "mgTgm"), 27: (36, "mgTm"), 28: (36, "MgmM"),
                          29: (37, "mM")}),
    # the mane lies over the crest of the neck, toward the viewer's right
    ("mane", "neck", {25: (47, "mgm"), 26: (46, "mgTm"), 27: (46, "MgTgm"), 28: (47, "mgTm"), 29: (47, "MmgM"),
                      30: (48, "mM")}),
]
S_TACK = [
    ("head", {36: (31, "R"), 37: (31, "RR"), 38: (32, "RG"), 39: (33, "RR"), 40: (34, "RR"), 41: (35, "R")}),   # noseband
    ("body", {40: (39, "SSSSGSSSSS"), 41: (39, "SSSGGGSSSS"),                                                    # breast strap
              26: (51, "GGGGG"), 27: (50, "GRRRRRG"), 28: (50, "GRRRRRG"), 29: (50, "GRRGRRG"), 30: (50, "GRGGGRG"),
              31: (50, "GRRGRRG"), 32: (51, "GRRRRG"), 33: (51, "GGGGGG"),                                       # the cloth
              34: (55, "SS"), 35: (55, "SS"), 36: (56, "SS"), 37: (56, "SS")}),                                  # the girth
]
FINISH = {"S": S_FINISH, "N": []}
TACK = {"S": S_TACK, "N": []}
