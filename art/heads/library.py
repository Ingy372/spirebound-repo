"""The NPC head library (PL5 plan B): the approved Tibia-style head once per direction, and hair and hat pieces drawn
round it by hand, each in four directions. Looked at and stamped with art/workbench/heads.py.

A cell is 20 columns by 21 rows; cell (0, 0) lies on pixel (24, 26) of a 64x64 standing frame of our "man" figure (the
Vanguard's head sits there). Letters:
  .        nothing (what is under it stays)        _   cleared (a piece that takes hair away)
  o  #     the dark outline (hair's, the face's)
  1..5     hair, dark to light (the piece's hair colour)
  a b c d  skin, dark to light
  p q r s  the hat's cloth, straw or steel, dark to light
  f g      a feather, light and dark
BASE is the approved head (art/STYLE_BOOK.md, entry vanguard_head, rules H1 to H10 and P1 to P9), read from the
Vanguard's standing frames and stored here as letters so the library stands alone; it is the piece "short".
A piece lists only the rows it changes: {row: [(first column, letters), ...]}. "on" names a piece it is drawn over.
The face rows are redrawn only by the face pieces "woman" and "elder" (a beard and a moustache cover the chin and lip,
nothing else); the eyes are never moved.
"""
ORIGIN = (24, 26)
W, H = 20, 21

BASE = {
    "S": {4: "........ooooo.......", 5: "......o4542332o.....", 6: ".....o554423321o....", 7: "....o45144323211#...",
          8: "....o44414323311#...", 9: "....o34441332211#...", 10: "....o3344313211o#...", 11: ".....o433232231#....",
          12: ".....o32cddc23o#....", 13: ".....o2acdcca2o#....", 14: "......o4#cdc#ca#....", 15: ".......#acdcca#.....",
          16: "........##ccc##.....", 17: ".........#####......"},
    "E": {4: "......ooo#..........", 5: ".....o3433#.........", 6: "....o344432###......", 7: "....o44143321##.....",
          8: "....o4441332a1#.....", 9: "....o444312bc#......", 10: "....o414332cdcb#....", 11: "....o341332ccddb#...",
          12: "....o344132ccbcb#...", 13: "....o3343232a#cb#...", 14: ".....o2332221ca#....", 15: "......o2211oaa#.....",
          16: ".......#######......"},
    "N": {4: "........ooooo.......", 5: "......o3343332o.....", 6: ".....o344343322o....", 7: "....o4441433221o#...",
          8: "....o4443143221o#...", 9: "....o4444133221o#...", 10: "....o3443413211o#...", 11: ".....o43433221o#....",
          12: ".....o34313221o#....", 13: ".....o3333221oo#....", 14: "......o322221oo#....", 15: ".......o222oooo#....",
          16: ".......#21oooo#.....", 17: ".......#######......"},
    "W": {4: "......o####.........", 5: ".....o34332##.......", 6: "....o44433221#......", 7: "....o44143321o......",
          8: "....o44413321o......", 9: "...o4443132211o#....", 10: "...o4134333221o#....", 11: "...o3324313211o#....",
          12: "...oo##4433211o#....", 13: "....#1cc433211o#....", 14: ".....abbb3321oo#....", 15: "......##a#11oo#.....",
          16: ".......########....."},
}

CAP_S = {4: [(8, "ooooo")], 5: [(7, "rsrrqqp")], 6: [(6, "rssrrqqpp")], 7: [(5, "rrsrrqqqppp")], 8: [(5, "qrrrrqqqppp")]}
CAP_E = {5: [(6, "rsrq")], 6: [(5, "rssrqq")], 7: [(5, "rrsrrqqp")]}
CAP_N = {5: [(7, "qrrqqqp")], 6: [(6, "rrsrqqqpp")], 7: [(5, "rrrsrqqqppp")], 8: [(5, "qrrrrqqqppp")], 9: [(5, "pqqqqqppppp")]}
CAP_W = {5: [(6, "rsrqq")], 6: [(5, "rrsrqqqp")], 7: [(5, "rrrsrqqp")]}

PIECES = {
    "short": {"what": "the approved hair cap (the base itself)", "S": {}, "E": {}, "N": {}, "W": {}},
    "cropped": {"what": "hair cut close: the cap two rows lower and tighter",
        "S": {4: [(8, "_____")], 5: [(6, "_________")], 6: [(5, "__ooooooo__")], 7: [(4, "_o34432321o#_")],
              8: [(4, "_o43343221o#_")], 9: [(4, "_o33432211o#_")], 10: [(4, "_o23322211o#_")]},
        "E": {4: [(6, "____")], 5: [(5, "______")], 6: [(4, "_oooooo###")], 7: [(4, "_o34323221#")], 8: [(4, "_o343")],
              9: [(4, "_o343")], 10: [(4, "_o334")], 11: [(4, "_o323")], 12: [(4, "_o332")], 13: [(4, "_o323")]},
        "N": {4: [(8, "_____")], 5: [(6, "_________")], 6: [(5, "__ooooooo__")], 7: [(4, "_o34433221o#_")],
              8: [(4, "_o43343221o#_")], 9: [(4, "_o34432211o#_")], 10: [(4, "_o33432111o#_")]},
        "W": {4: [(6, "_____")], 5: [(5, "________")], 6: [(4, "_ooooooooo")], 7: [(4, "_o3432321o")], 8: [(4, "_o4332321o")],
              9: [(3, "_o343")], 10: [(3, "_o334")], 11: [(3, "_o332")], 12: [(3, "_o")]}},
    "long": {"what": "hair to the shoulders, down both sides of the face",
        "S": {11: [(4, "o4")], 12: [(4, "o43"), (13, "221o")], 13: [(4, "o43"), (13, "221o")], 14: [(4, "o43"), (15, "21o")],
              15: [(4, "o43"), (15, "21o")], 16: [(4, "o432"), (15, "21o")], 17: [(4, "o432o"), (14, "o21o")],
              18: [(4, "o321o"), (14, "o21o")], 19: [(5, "ooo"), (15, "oo")]},
        "E": {15: [(4, "o33")], 16: [(4, "o33221")], 17: [(4, "o32221o")], 18: [(5, "o3221o")], 19: [(6, "oooo")]},
        "N": {14: [(5, "o3322221oo#")], 15: [(5, "o3322221oo#")], 16: [(5, "o33222211o#")], 17: [(5, "o3322211o#")],
              18: [(5, "o3222211o#")], 19: [(6, "oooooooo")]},
        "W": {15: [(10, "3211o#")], 16: [(9, "o3321o#")], 17: [(9, "o3221o#")], 18: [(10, "o221o")], 19: [(11, "ooo")]}},
    "bun": {"what": "hair tied up in a knot on the crown",
        "S": {1: [(9, "ooo")], 2: [(8, "o453o")], 3: [(8, "o432o")], 4: [(8, "oo3oo")]},
        "E": {2: [(4, "ooo")], 3: [(3, "o453o")], 4: [(3, "o432oo")]},
        "N": {1: [(9, "ooo")], 2: [(8, "o453o")], 3: [(8, "o432o")], 4: [(8, "oo3oo")]},
        "W": {2: [(11, "ooo")], 3: [(10, "o453o")], 4: [(10, "o432o")]}},
    "braid": {"what": "a plait with a ribbon tie near its end (the ribbon takes the feather colour): down the back, or over the shoulder from the front",
        "S": {15: [(15, "3o")], 16: [(15, "32o")], 17: [(15, "23o")], 18: [(15, "ffo")], 19: [(15, "32o")], 20: [(15, "oo")]},
        "E": {16: [(3, "o32o")], 17: [(3, "o23o")], 18: [(3, "offo")], 19: [(3, "o32o")], 20: [(4, "oo")]},
        "N": {16: [(8, "o32o")], 17: [(8, "o23o")], 18: [(8, "offo")], 19: [(8, "o32o")], 20: [(9, "oo")]},
        "W": {16: [(11, "o32o")], 17: [(11, "o23o")], 18: [(11, "offo")], 19: [(11, "o32o")], 20: [(12, "oo")]}},
    "beard": {"what": "a full beard over the chin (the eyes and cheeks stay)",
        "S": {15: [(7, "o23cc32o")], 16: [(7, "o234432o")], 17: [(8, "o2332o")], 18: [(9, "oooo")]},
        "E": {14: [(12, "233o")], 15: [(11, "2332o")], 16: [(11, "o232o")], 17: [(12, "ooo")]},
        "N": {},
        "W": {15: [(5, "o2332")], 16: [(5, "ooo")]}},
    "moustache": {"what": "a moustache under the nose: two tufts with the lip between them from the front, one tuft from the side; the chin below stays skin",
        "S": {15: [(8, "32d23")]}, "E": {14: [(14, "3")]}, "N": {}, "W": {14: [(5, "3")]}},
    "woman": {"what": "a woman's face: lighter cheeks, a small mouth, a narrower chin (a face piece: put it first, hair and hats go over it)",
        "S": {13: [(7, "bcdddb")], 15: [(8, "bdddcb")], 16: [(9, "#bmb#")]},
        "E": {12: [(11, "cddcb")], 14: [(13, "cm")]},
        "N": {},
        "W": {13: [(6, "cd")], 14: [(5, "mccb")]}},
    "elder": {"what": "an older face: a lined brow, sunken cheeks, a thinner jaw (a face piece: put it first)",
        "S": {12: [(8, "cbbc")], 13: [(7, "abdcba")], 15: [(8, "aadcaa")], 16: [(9, "#aca#")]},
        "E": {10: [(11, "cbcb")], 12: [(11, "cabca")], 14: [(13, "ba")], 15: [(12, "#a")]},
        "N": {},
        "W": {13: [(6, "bc")], 14: [(5, "aaba")]}},
    "thin": {"what": "thin hair: the hairline drawn back to a high bare forehead, a bare patch on the crown from behind; the sides and back keep their hair (best in grey or white)",
        "S": {8: [(8, "bccb")], 9: [(7, "bcddcb")], 10: [(7, "bcddcb")], 11: [(8, "cddc")]},
        "E": {6: [(9, "cc")], 7: [(8, "bcddc")], 8: [(8, "bcdcc")], 9: [(9, "bcdc")]},
        "N": {5: [(9, "bcb")], 6: [(8, "bcdcb")], 7: [(8, "bcdcb")], 8: [(9, "bcb")]},
        "W": {8: [(5, "bc")], 9: [(4, "bcdc")], 10: [(4, "bcdc")], 11: [(4, "bcc")]}},
    "low_bun": {"what": "a round knot of hair at the nape that shows under a kerchief, cap or helm (list it after the hat)",
        "S": {12: [(15, "oo")], 13: [(15, "45o")], 14: [(15, "32o")], 15: [(15, "oo")]},
        "E": {11: [(1, "ooo")], 12: [(0, "o454")], 13: [(0, "o332")], 14: [(0, "o22o")], 15: [(1, "oo")]},
        "N": {14: [(8, "ooooo")], 15: [(7, "o4543o")], 16: [(7, "o3322o")], 17: [(8, "oooo")]},
        "W": {11: [(15, "ooo")], 12: [(14, "454o")], 13: [(14, "233o")], 14: [(14, "o22o")], 15: [(15, "oo")]}},
    "kerchief": {"what": "a headscarf tied over the hair; the fringe shows",
        "S": {5: [(7, "rsrqqqp")], 6: [(6, "rssrqqqpp")], 7: [(5, "rrsrrqqqppp")], 8: [(5, "rrrsrqqqqpp")],
              9: [(5, "qrrrsqqqppp")], 10: [(5, "pqrrqqqppp")]},
        "E": {5: [(6, "rsrq")], 6: [(5, "rssrqq")], 7: [(5, "rrsrrqqp")], 8: [(5, "rrrsrqq")], 9: [(5, "rrrrqq")],
              10: [(5, "qrrrq")], 11: [(5, "pqqqp")]},
        "N": {5: [(7, "qrrqqqp")], 6: [(6, "rrsrqqqpp")], 7: [(5, "rrrsrqqqppp")], 8: [(5, "rrrrsqqqppp")],
              9: [(5, "rrrrrqqqppp")], 10: [(5, "qrrrrqqppp")], 11: [(6, "qrrrqqpp")], 12: [(6, "qqrrqqpp")],
              13: [(6, "qqqrqpp")], 14: [(7, "pqqqpp")], 15: [(8, "ppp")]},
        "W": {5: [(6, "rsrqq")], 6: [(5, "rrsrqqqp")], 7: [(5, "rrrsrqqp")], 8: [(5, "rrrrsqqp")], 9: [(4, "rrrrrqqqpp")],
              10: [(4, "qrrrrrqqpp")], 11: [(4, "pqqrrqqqpp")]}},
    "flat_cap": {"what": "a flat cloth cap with a short peak",
        "S": {**CAP_S, 9: [(4, "oqqqqqqpppppo")]},
        "E": {**CAP_E, 8: [(5, "qrrrqqqqqqqo")]},
        "N": dict(CAP_N),
        "W": {**CAP_W, 8: [(1, "oqqqqrrrsqqp")]}},
    "feathered_cap": {"what": "the flat cap with a feather laid back along the crown", "on": "flat_cap",
        "S": {3: [(11, "fg")], 4: [(12, "fgg")], 5: [(14, "fg")]},
        "E": {3: [(3, "gf")], 4: [(2, "gff")], 5: [(3, "gff")]},
        "N": {3: [(8, "gf")], 4: [(6, "gff")], 5: [(5, "gf")]},
        "W": {3: [(13, "fg")], 4: [(12, "ffg")], 5: [(13, "fg")]}},
    "hood": {"what": "a round hood: the cloth covers the crown and closes under the chin; a dark rim frames an oval opening in which the fringe and face show",
        "S": {3: [(8, "ooooo")], 4: [(6, "oorsqqpoo")], 5: [(5, "orssrqqqppo")], 6: [(4, "orssrrqqqpppo")],
              7: [(4, "orrsrrqqqpppo")], 8: [(4, "orrrsrqqqpppo")], 9: [(4, "orrqooooooppo")],
              10: [(3, "oqrqo"), (13, "oppo")], 11: [(3, "oqrqo"), (13, "oppo")], 12: [(3, "oqrqo"), (13, "oppo")],
              13: [(3, "oqrqo"), (13, "oppo")], 14: [(4, "oqqo"), (13, "oppo")], 15: [(4, "oqqo"), (13, "oppo")],
              16: [(5, "oqqo"), (13, "opo")], 17: [(6, "oqqqqqqpo")], 18: [(7, "ooooooo")]},
        "E": {3: [(6, "oooo")], 4: [(5, "orsrqo")], 5: [(4, "orssrqo")], 6: [(3, "orssrrqq")], 7: [(3, "orrsrrq")],
              8: [(3, "orrrsrq")], 9: [(3, "orrrrq")], 10: [(3, "oqrrrq")], 11: [(3, "oqrrrq")], 12: [(3, "oqqrrq")],
              13: [(3, "oqqrrq")], 14: [(3, "opqqrq")], 15: [(3, "opqqqqq")], 16: [(3, "oppqqq")], 17: [(3, "oooooo")]},
        "N": {3: [(8, "ooooo")], 4: [(6, "oorsqqpoo")], 5: [(5, "orssrqqqppo")], 6: [(4, "orssrrqqqpppo")],
              7: [(4, "orrsrrqqqpppo")], 8: [(4, "orrrsrqqqpppo")], 9: [(4, "orrrrsqqqpppo")], 10: [(3, "oqrrrrrqqqpppo")],
              11: [(3, "oqrrrrqqqqpppo")], 12: [(3, "oqqrrrqqqqpppo")], 13: [(3, "oqqrrrqqqppppo")],
              14: [(4, "oqqrrqqqppppo")], 15: [(4, "oqqqrqqpppppo")], 16: [(5, "oqqqqqppppo")], 17: [(5, "ooooooooooo")]},
        "W": {3: [(7, "oooo")], 4: [(6, "oqrsrqo")], 5: [(7, "rssrqqo")], 6: [(7, "rrssrrqpo")], 7: [(8, "rrsrrqpo")],
              8: [(8, "rrrsrqpo")], 9: [(9, "rrrrqppo")], 10: [(9, "rrrrqppo")], 11: [(9, "qrrrqppo")],
              12: [(9, "qrrrqppo")], 13: [(9, "qqrrqppo")], 14: [(9, "qqrqqppo")], 15: [(10, "qqqppo")],
              16: [(9, "oqqqpo")], 17: [(9, "oooooo")]}},
    "kettle_helm": {"what": "an open kettle helm: a steel dome with a brim, the face open",
        "S": {3: [(8, "ooooo")], 4: [(6, "oqrsrqqpo")], 5: [(5, "oqrssrqqppo")], 6: [(5, "oqrssrqqppo")],
              7: [(4, "oqrrsrrqqpppo")], 8: [(2, "oqqrrrssrrqqqpppo")], 9: [(2, "ooooooooooooooooo")]},
        "E": {3: [(6, "ooooo")], 4: [(5, "oqrsrqpo")], 5: [(4, "oqrssrqqpo")], 6: [(4, "oqrssrrqqpo")],
              7: [(2, "oqqrrssrrqqqppo")], 8: [(2, "ooooooooooooooo")]},
        "N": {3: [(8, "ooooo")], 4: [(6, "oqrsrqqpo")], 5: [(5, "oqrssrqqppo")], 6: [(5, "oqrssrqqppo")],
              7: [(4, "oqrrsrrqqpppo")], 8: [(2, "oqqrrrssrrqqqpppo")], 9: [(2, "ooooooooooooooooo")]},
        "W": {3: [(7, "ooooo")], 4: [(5, "oqrsrqqpo")], 5: [(4, "oqrssrqqppo")], 6: [(4, "oqrssrrqqpo")],
              7: [(1, "oqqrrssrrqqqpppo")], 8: [(1, "oooooooooooooooo")]}},
    "straw_hat": {"what": "a wide straw hat: a low crown, a brim wider than the shoulders",
        "S": {2: [(8, "ooooo")], 3: [(7, "orsrqpo")], 4: [(7, "orsrqpo")], 5: [(7, "opppppo")], 6: [(3, "ooorrssrrqqqooo")],
              7: [(1, "oorrrssssrrrqqqqpoo")], 8: [(1, "oqqrrrrrrrqqqqqpppo")], 9: [(2, "oooqqqqqqqqqppooo")]},
        "E": {2: [(6, "oooo")], 3: [(5, "orsrqo")], 4: [(5, "orsrqo")], 5: [(5, "oppppo")], 6: [(1, "oorrrssrrrqqqqoo")],
              7: [(0, "oqrrrssssrrrqqqqppo")], 8: [(1, "ooqqqqqqqqqqpppoo")]},
        "N": {2: [(8, "ooooo")], 3: [(7, "orsrqpo")], 4: [(7, "orsrqpo")], 5: [(7, "opppppo")], 6: [(3, "ooorrssrrqqqooo")],
              7: [(1, "oorrrssssrrrqqqqpoo")], 8: [(1, "oqqrrrrrrrqqqqqpppo")], 9: [(2, "oooqqqqqqqqqppooo")]},
        "W": {2: [(8, "oooo")], 3: [(7, "orsrqo")], 4: [(7, "orsrqo")], 5: [(7, "oppppo")], 6: [(2, "oorrrssrrrqqqqoo")],
              7: [(0, "oqrrrssssrrrqqqqppo")], 8: [(1, "ooqqqqqqqqqqpppoo")]}},
}

# colour sets: five hair tones, four skin, four hat, two feather (dark to light except the feather: light, dark)
HAIR = {
    "brown": [(56, 34, 21), (76, 48, 29), (116, 76, 46), (156, 104, 63), (176, 118, 72)],
    "black": [(18, 16, 20), (32, 30, 36), (52, 50, 58), (78, 76, 88), (104, 102, 116)],
    "fair": [(110, 72, 24), (150, 104, 38), (196, 148, 60), (228, 190, 96), (246, 220, 140)],
    "red": [(70, 20, 10), (104, 34, 14), (148, 56, 22), (188, 84, 36), (214, 116, 56)],
    "grey": [(62, 62, 66), (88, 88, 94), (124, 124, 130), (160, 160, 166), (190, 190, 196)],
    "white": [(110, 110, 118), (150, 150, 158), (190, 190, 198), (222, 222, 228), (244, 244, 248)],
}
SKIN = {"fair": [(175, 113, 84), (199, 137, 105), (216, 162, 130), (233, 187, 155)],
        "tan": [(124, 76, 50), (152, 100, 68), (176, 122, 86), (198, 146, 106)],
        "dark": [(70, 42, 28), (92, 58, 40), (116, 76, 52), (140, 96, 68)]}
HAT = {"linen": [(120, 108, 86), (168, 156, 130), (208, 198, 172), (238, 232, 212)],
       "red": [(80, 16, 12), (134, 32, 23), (184, 54, 41), (218, 98, 77)],
       "green": [(18, 50, 26), (36, 92, 48), (66, 136, 72), (120, 180, 110)],
       "blue": [(16, 26, 76), (30, 50, 128), (56, 88, 180), (110, 140, 220)],
       "brown": [(44, 26, 14), (82, 52, 30), (124, 84, 50), (168, 124, 80)],
       "teal": [(10, 52, 56), (20, 96, 98), (44, 142, 138), (104, 192, 180)],
       "mustard": [(96, 62, 10), (156, 110, 20), (204, 160, 40), (236, 204, 96)],
       "wine": [(52, 10, 26), (94, 22, 46), (136, 42, 70), (178, 82, 104)],
       "charcoal": [(22, 22, 26), (42, 42, 48), (66, 66, 74), (98, 98, 108)],
       "grey": [(64, 66, 72), (104, 106, 112), (146, 148, 154), (192, 194, 198)],
       "olive": [(40, 44, 14), (74, 82, 28), (112, 122, 48), (156, 164, 84)],
       "archive": [(12, 18, 44), (22, 34, 78), (38, 56, 112), (72, 94, 150)],
       "steel": [(46, 51, 68), (111, 122, 145), (172, 181, 199), (236, 242, 250)],
       "straw": [(120, 84, 24), (176, 136, 52), (218, 184, 90), (244, 222, 140)]}
FEATHER = {"white": [(240, 240, 232), (170, 170, 160)], "red": [(230, 70, 50), (140, 26, 20)],
           "green": [(120, 200, 90), (40, 110, 44)]}
LIPS = {"fair": (178, 82, 78), "tan": (138, 62, 54), "dark": (100, 44, 42)}
OUTLINE = {"o": (36, 20, 12), "#": (30, 20, 17)}
