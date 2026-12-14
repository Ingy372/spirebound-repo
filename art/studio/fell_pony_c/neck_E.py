"""The east standing frame's head, neck, chest front and mane, drawn by hand as one shape (2026-12-14).

Jay sent back the throat stamp ("a big bubble ... where the neck was slimmed but nothing else was moved to match"),
so this replaces it: a flat jaw line, one concave underline from jaw to chest, the crest brought in a pixel, the chest
front brought in to meet it. It is NOT wired into draw.py yet: one frame only until Jay says yes, then THROAT comes
out of draw.py and west and the walk follow. Rows are (first column, letters) in draw.py's palette; "_" clears.
They go on the exported east frame 0 as it is without THROAT (after lowered, grounded and HAND).
"""
NECK = {
 24: (46, "ccbbbb"),
 25: (33, "_KTgmm"),
 26: (33, "_KggmX"),
 27: (32, "_KTgmX"),
 28: (32, "_KgmMX" + "cbbcccdde" + "K" * 9),
 29: (32, "_KTmMX" + "cbcccdde" + "K" + "_" * 5),
 30: (32, "_KgmMX" + "ccccdde" + "K__"),
 31: (37, "ccccdde" + "K__"),
 32: (37, "ccccdde" + "K__"),
 33: (36, "cccccde" + "K___"),
 34: (35, "ccccccde" + "K___"),
 35: (35, "ccccccde" + "K___"),
 36: (35, "ccccccdde" + "K__"),
 37: (35, "ccccccdde" + "K__"),
 38: (41, "ddde" + "K__"),
 39: (45, "K__"),
 40: (46, "K_"), 41: (46, "K_"), 42: (46, "K_"),
}
CHEEK = {25: (46, "cbbbbbbc"), 26: (47, "cbbbbcddd"), 27: (46, "c" + "d" * 7 + "ee")}
# the neck shaded as a round column (the lead, 2026-12-14: the light sat in a flat patch that read as a pale band under
# the jaw): one light ridge beside the mane following the crest, the mid tone, then two steps of dark to the underline
SHADE = {
 22: (42, "b"),
 23: (41, "bbcccc"),
 24: (40, "bbcccccccbbc"),
 25: (39, "bbcccccccbbbcc"),
 26: (39, "bbccccccccccc"),
 27: (38, "bbccccccdd"),
 28: (38, "bbcccddde"),
 29: (38, "bcccddde"),
 30: (38, "bcccdde"),
 31: (37, "bcccdde"),
 32: (37, "bcccdde"),
 33: (36, "bcccdde"),
 34: (35, "bccccdde"),
 35: (35, "bccccdde"),
}
# Jay, 2026-12-14, on the frame above: "now it is a few pixel to skinny." The underline moved back out, per row, by this
# many pixels (the old line becomes the dark step, the old dark step the next tone); C is the frame as drawn above.
WIDER = {
 "A": {28: 1, 29: 1, 30: 1, 31: 1, 32: 1, 33: 1, 34: 1, 35: 1, 36: 0, 37: 1, 38: 0, 39: 1},
 "B": {28: 2, 29: 2, 30: 2, 31: 2, 32: 2, 33: 2, 34: 2, 35: 2, 36: 1, 37: 2, 38: 1, 39: 1},
 "C": {},
}
